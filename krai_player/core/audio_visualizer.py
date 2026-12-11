"""Real Windows output-loopback capture for the KRAI audio visualizer."""
import numpy as np
from PySide6.QtCore import QThread, Signal


class AudioLoopbackWorker(QThread):
    spectrum_ready = Signal(list)
    capture_error = Signal(str)

    def run(self):
        try:
            import soundcard as sc

            speaker = sc.default_speaker()
            if speaker is None:
                raise RuntimeError("Windows не сообщил устройство вывода звука")
            loopback = sc.get_microphone(id=str(speaker.name), include_loopback=True)
            if loopback is None:
                raise RuntimeError("Не удалось открыть WASAPI loopback")

            sample_rate = 48000
            edges = np.geomspace(35.0, 16000.0, 33)
            while not self.isInterruptionRequested():
                samples = loopback.record(samplerate=sample_rate, numframes=2048)
                if samples is None or len(samples) < 256:
                    self.spectrum_ready.emit([0.015] * 32)
                    continue
                audio = np.asarray(samples, dtype=np.float32)
                if audio.ndim > 1:
                    audio = np.mean(audio, axis=1)
                audio = audio - float(np.mean(audio))
                windowed = audio * np.hanning(len(audio))
                spectrum = np.abs(np.fft.rfft(windowed)) / max(1.0, len(audio) * 0.5)
                frequencies = np.fft.rfftfreq(len(audio), 1.0 / sample_rate)
                bands = []
                for low, high in zip(edges[:-1], edges[1:]):
                    selected = spectrum[(frequencies >= low) & (frequencies < high)]
                    magnitude = float(np.max(selected)) if selected.size else 0.0
                    dbfs = 20.0 * np.log10(max(magnitude, 1e-7))
                    bands.append(float(np.clip((dbfs + 66.0) / 54.0, 0.0, 1.0)))
                self.spectrum_ready.emit(bands)
        except Exception as exc:
            self.capture_error.emit(
                "Не удалось получить аудиосигнал Windows (WASAPI loopback): " + str(exc)
            )
            self.spectrum_ready.emit([0.015] * 32)
