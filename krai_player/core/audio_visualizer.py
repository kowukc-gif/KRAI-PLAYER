import numpy as np
from PySide6.QtCore import QThread, Signal


class AudioSpectrumWorker(QThread):
    """Capture Windows speaker loopback and emit a smoothed 32-band FFT spectrum."""

    spectrum_ready = Signal(list)
    capture_error = Signal(str)

    SAMPLE_RATE = 48000
    BLOCK_SIZE = 2048
    BAND_COUNT = 32

    def __init__(self, parent=None):
        super().__init__(parent)
        self._active = True

    def set_active(self, active: bool):
        self._active = bool(active)

    def run(self):
        try:
            import soundcard as sc

            speaker = sc.default_speaker()
            if speaker is None:
                raise RuntimeError("Windows не сообщил устройство вывода звука.")
            loopback = sc.get_microphone(id=str(speaker.name), include_loopback=True)
            if loopback is None:
                raise RuntimeError("Не найден WASAPI loopback для устройства вывода.")
            self._capture(loopback)
        except Exception as exc:
            self.capture_error.emit(
                f"Не удалось получить частотный спектр Windows WASAPI: {exc}"
            )

    def _capture(self, loopback):
        window = np.hanning(self.BLOCK_SIZE).astype(np.float32)
        frequencies = np.fft.rfftfreq(self.BLOCK_SIZE, d=1.0 / self.SAMPLE_RATE)
        edges = np.geomspace(35.0, 17000.0, self.BAND_COUNT + 1)
        smooth = np.full(self.BAND_COUNT, 0.015, dtype=np.float32)
        window_gain = max(float(window.sum()) / 2.0, 1.0)

        with loopback.recorder(
            samplerate=self.SAMPLE_RATE,
            channels=2,
            blocksize=self.BLOCK_SIZE,
        ) as recorder:
            while not self.isInterruptionRequested():
                samples = recorder.record(numframes=self.BLOCK_SIZE)
                if samples is None or len(samples) == 0:
                    continue

                if not self._active:
                    smooth *= 0.72
                    self.spectrum_ready.emit([float(v) for v in smooth])
                    continue

                audio = np.asarray(samples, dtype=np.float32)
                mono = audio.mean(axis=1) if audio.ndim > 1 else audio
                if mono.size < self.BLOCK_SIZE:
                    mono = np.pad(mono, (0, self.BLOCK_SIZE - mono.size))
                elif mono.size > self.BLOCK_SIZE:
                    mono = mono[-self.BLOCK_SIZE:]

                fft = np.abs(np.fft.rfft(mono * window)) / window_gain
                for index in range(self.BAND_COUNT):
                    first = int(np.searchsorted(frequencies, edges[index], side="left"))
                    last = int(np.searchsorted(frequencies, edges[index + 1], side="right"))
                    first = min(max(first, 0), len(fft) - 1)
                    last = min(max(last, first + 1), len(fft))
                    band = fft[first:last]
                    level = float(np.sqrt(np.mean(np.square(band)))) if band.size else 0.0
                    decibels = 20.0 * np.log10(max(level, 1e-7))
                    normalized = np.clip((decibels + 72.0) / 54.0, 0.0, 1.0)
                    target = float(normalized ** 0.72)
                    smoothing = 0.66 if target > smooth[index] else 0.23
                    smooth[index] += (target - smooth[index]) * smoothing

                self.spectrum_ready.emit([float(v) for v in smooth])
