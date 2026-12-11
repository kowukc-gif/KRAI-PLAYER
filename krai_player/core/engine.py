import os
import sys
import json
from pathlib import Path
from PySide6.QtCore import QObject, Signal, QTimer
from .audio_visualizer import AudioLoopbackWorker


def setup_vlc_environment() -> str | None:
    """Locate bundled LibVLC runtime on Windows (PyInstaller frozen or local directory)."""
    candidates = []
    if getattr(sys, "frozen", False):
        base = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
        exe_dir = Path(sys.executable).parent
        candidates.extend([exe_dir / "vlc", base / "vlc", exe_dir, base])
    else:
        root = Path(__file__).resolve().parents[2]
        candidates.extend([
            root / "vlc_runtime",
            root / "vlc",
            Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "VideoLAN" / "VLC",
            Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "VideoLAN" / "VLC",
        ])

    for cand in candidates:
        libvlc = cand / "libvlc.dll"
        if libvlc.is_file():
            os.environ["PYTHON_VLC_MODULE_PATH"] = str(cand)
            os.environ["PYTHON_VLC_LIB_PATH"] = str(libvlc)
            os.environ["VLC_PLUGIN_PATH"] = str(cand / "plugins")
            if hasattr(os, "add_dll_directory"):
                try:
                    os.add_dll_directory(str(cand))
                except Exception:
                    pass
            os.environ["PATH"] = str(cand) + os.pathsep + os.environ.get("PATH", "")
            return str(cand)
    return None


EQ_FREQUENCIES = [60, 170, 310, 600, 1000, 3000, 6000, 12000, 14000, 16000]

EQ_PRESETS: dict[str, tuple[float, list[float]]] = {
    "Flat": (0.0, [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]),
    "Bass": (2.0, [8.5, 7.0, 4.5, 1.5, 0.0, -1.0, -1.5, 0.0, 1.0, 1.5]),
    "Rock": (1.5, [5.5, 4.0, -1.5, -3.0, -1.0, 2.5, 5.0, 6.5, 7.0, 7.0]),
    "Pop": (1.0, [-1.5, 2.5, 4.5, 5.0, 3.0, -1.0, -2.0, -1.5, 1.5, 2.5]),
    "Jazz": (1.5, [4.0, 3.0, 1.5, 2.0, -1.5, -1.5, 0.0, 2.0, 3.5, 4.0]),
    "Classical": (1.0, [5.0, 4.0, 3.0, 2.0, -1.5, -1.5, 0.0, 2.5, 4.0, 5.0]),
    "Electronic": (2.0, [6.5, 5.5, 1.5, 0.0, -2.0, 2.0, 1.5, 4.5, 6.0, 6.5]),
    "Hip-Hop": (2.0, [7.0, 5.5, 3.0, 1.0, -1.0, -1.0, 1.0, 2.5, 3.0, 3.5]),
    "R&B": (1.5, [4.5, 3.0, 1.0, -1.0, -1.5, 1.0, 2.5, 3.0, 2.0, 1.5]),
    "Vocal": (1.0, [-3.0, -2.0, -1.0, 1.5, 4.0, 4.5, 3.0, 1.0, 0.0, -1.0]),
    "Dance": (2.0, [5.0, 4.0, 1.5, 0.0, 0.0, 2.0, 3.5, 4.0, 4.5, 4.0]),
    "Reggae": (1.5, [4.0, 3.0, 1.5, -1.0, -1.5, -1.0, 0.5, 2.0, 2.5, 2.0]),
    "Podcast": (0.5, [-2.0, -1.0, 0.0, 2.0, 3.5, 3.0, 1.5, 0.0, -1.0, -2.0]),
}


class KraiPlaybackEngine(QObject):
    state_changed = Signal(str)          # playing, paused, stopped, ended
    position_changed = Signal(int, int)  # current_ms, duration_ms
    media_loaded = Signal(dict)          # metadata / track info
    tracks_updated = Signal(list, list)  # audio_tracks [(id, name)], sub_tracks [(id, name)]
    error_occurred = Signal(str)
    spectrum_updated = Signal(list)      # 32 visualizer bars [0.0..1.0]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.vlc_dir = setup_vlc_environment()
        self.vlc = None
        self.instance = None
        self.player = None
        self.equalizer = None
        self.current_path: str = ""
        self.current_media_info: dict = {}
        self.video_widget_id: int | None = None
        self._pending_seek_ms: int = 0
        self._last_state: str = "stopped"
        self._eq_preamp: float = 0.0
        self._eq_bands: list[float] = [0.0] * 10
        self._audio_capture: AudioLoopbackWorker | None = None
        self._subtitle_delay_us: int = 0
        self._audio_delay_us: int = 0
        self._ab_loop_start_ms: int | None = None
        self._ab_loop_end_ms: int | None = None
        self._video_adjustments = {"brightness": 1.0, "contrast": 1.0, "saturation": 1.0}

        self._init_vlc()

        self.poll_timer = QTimer(self)
        self.poll_timer.setInterval(80)
        self.poll_timer.timeout.connect(self._on_poll)
        self.poll_timer.start()

    def _init_vlc(self):
        try:
            import vlc
            self.vlc = vlc
            args = [
                "--no-video-title-show",
                "--quiet",
                "--avcodec-hw=any",
                "--sub-autodetect-file",
                "--sub-autodetect-fuzzy=3",
                "--freetype-rel-fontsize=18",
                "--freetype-color=16777215",
                "--freetype-outline-thickness=2",
            ]
            self.instance = vlc.Instance(args)
            self.player = self.instance.media_player_new()
            self.equalizer = vlc.libvlc_audio_equalizer_new()
            self._apply_equalizer()
        except Exception as exc:
            self.error_occurred.emit(
                f"Ошибка инициализации мультимедийного движка LibVLC: {exc}. "
                "Убедитесь, что библиотеки VLC находятся в папке приложения."
            )

    def set_video_output(self, win_id: int):
        self.video_widget_id = win_id
        if self.player is not None and win_id:
            if sys.platform.startswith("win"):
                self.player.set_hwnd(int(win_id))
            elif sys.platform == "darwin":
                self.player.set_nsobject(int(win_id))
            else:
                self.player.set_xwindow(int(win_id))

    def load_and_play(self, file_path: str, media_info: dict | None = None, resume_ms: int = 0):
        if self.player is None or self.instance is None:
            self.error_occurred.emit("Движок воспроизведения не инициализирован.")
            return
        if not os.path.exists(file_path):
            self.error_occurred.emit(f"Файл не найден: {file_path}")
            return

        self.current_path = os.path.normpath(file_path)
        self.current_media_info = media_info or {"file_path": self.current_path, "title": Path(file_path).stem}
        self._pending_seek_ms = max(0, int(resume_ms))
        self.clear_ab_loop()

        if self.video_widget_id:
            self.set_video_output(self.video_widget_id)

        media = self.instance.media_new(self.current_path)
        self.player.set_media(media)
        self._apply_equalizer()
        res = self.player.play()
        if res == -1:
            self.error_occurred.emit(f"Не удалось воспроизвести файл: {os.path.basename(file_path)}")
            return

        self._last_state = "playing"
        self.state_changed.emit("playing")
        self.media_loaded.emit(self.current_media_info)

        # Auto-load external subtitle with same base name if exists
        self._autodetect_external_subtitle(self.current_path)

        # Refresh tracks shortly after playback starts
        QTimer.singleShot(450, self._refresh_tracks)
        QTimer.singleShot(1100, self._refresh_tracks)

    def _autodetect_external_subtitle(self, media_path: str):
        p = Path(media_path)
        for ext in (".srt", ".ass", ".ssa", ".sub", ".vtt"):
            sub_file = p.with_suffix(ext)
            if sub_file.is_file():
                try:
                    self.add_subtitle_file(str(sub_file))
                    break
                except Exception:
                    pass

    def toggle_play_pause(self):
        if not self.player:
            return
        state = self.player.get_state()
        if state == self.vlc.State.Playing:
            self.player.pause()
            self._last_state = "paused"
            self.state_changed.emit("paused")
        elif state in (self.vlc.State.Paused, self.vlc.State.Stopped, self.vlc.State.Ended):
            if state == self.vlc.State.Ended and self.current_path:
                self.load_and_play(self.current_path, self.current_media_info, 0)
            else:
                self.player.play()
                self._last_state = "playing"
                self.state_changed.emit("playing")

    def pause(self):
        if self.player and self.player.is_playing():
            self.player.pause()
            self._last_state = "paused"
            self.state_changed.emit("paused")

    def play(self):
        if self.player and not self.player.is_playing():
            self.player.play()
            self._last_state = "playing"
            self.state_changed.emit("playing")

    def stop(self):
        if self.player:
            self.player.stop()
            self._last_state = "stopped"
            self.state_changed.emit("stopped")
            self.position_changed.emit(0, 0)

    def seek_ms(self, target_ms: int):
        if not self.player:
            return
        dur = self.player.get_length()
        if dur > 0:
            clamped = max(0, min(int(target_ms), dur))
            self.player.set_time(clamped)
            self.position_changed.emit(clamped, dur)

    def seek_relative_ms(self, delta_ms: int):
        if not self.player:
            return
        cur = max(0, self.player.get_time())
        self.seek_ms(cur + delta_ms)

    def set_volume(self, volume: int):
        if self.player:
            self.player.audio_set_volume(max(0, min(150, int(volume))))

    def get_volume(self) -> int:
        if self.player:
            v = self.player.audio_get_volume()
            return v if v >= 0 else 80
        return 80

    def set_mute(self, muted: bool):
        if self.player:
            self.player.audio_set_mute(bool(muted))

    def is_muted(self) -> bool:
        return bool(self.player.audio_get_mute()) if self.player else False

    def set_rate(self, rate: float):
        if self.player:
            self.player.set_rate(max(0.25, min(3.0, float(rate))))

    def get_rate(self) -> float:
        return float(self.player.get_rate()) if self.player else 1.0

    # --- Audio & Subtitle Tracks ---
    def _refresh_tracks(self):
        if not self.player:
            return
        audio_list = []
        sub_list = []
        try:
            a_desc = self.player.audio_get_track_description() or []
            for tid, name in a_desc:
                label = name.decode("utf-8", errors="replace") if isinstance(name, bytes) else str(name)
                audio_list.append((tid, label))
        except Exception:
            pass

        try:
            s_desc = self.player.video_get_spu_description() or []
            for tid, name in s_desc:
                label = name.decode("utf-8", errors="replace") if isinstance(name, bytes) else str(name)
                sub_list.append((tid, label))
        except Exception:
            pass

        self.tracks_updated.emit(audio_list, sub_list)

    def get_current_audio_track(self) -> int:
        return self.player.audio_get_track() if self.player else -1

    def set_audio_track(self, track_id: int):
        if self.player:
            self.player.audio_set_track(int(track_id))

    def get_current_subtitle_track(self) -> int:
        return self.player.video_get_spu() if self.player else -1

    def set_subtitle_track(self, track_id: int):
        if self.player:
            self.player.video_set_spu(int(track_id))

    def add_subtitle_file(self, sub_path: str) -> bool:
        if not self.player or not os.path.exists(sub_path):
            return False
        uri = Path(sub_path).resolve().as_uri()
        ok = False
        try:
            ok = bool(self.player.add_slave(self.vlc.MediaSlaveType.subtitle, uri, True))
        except Exception:
            ok = bool(self.player.video_set_subtitle_file(sub_path))
        QTimer.singleShot(250, self._refresh_tracks)
        return ok

    # --- Real 10-band Hardware/DSP Equalizer via LibVLC ---
    def set_equalizer(self, preamp: float, bands: list[float]):
        self._eq_preamp = max(-20.0, min(20.0, float(preamp)))
        padded = (list(bands) + [0.0] * 10)[:10]
        self._eq_bands = [max(-20.0, min(20.0, float(b))) for b in padded]
        self._apply_equalizer()

    def _apply_equalizer(self):
        if self.vlc is None or self.player is None or self.equalizer is None:
            return
        try:
            self.vlc.libvlc_audio_equalizer_set_preamp(self.equalizer, self._eq_preamp)
            for idx, gain in enumerate(self._eq_bands):
                self.vlc.libvlc_audio_equalizer_set_amp_at_index(self.equalizer, gain, idx)
            self.player.set_equalizer(self.equalizer)
        except Exception:
            pass

    # --- A-B segment repeat ---
    def set_ab_loop_start(self) -> int:
        self._ab_loop_start_ms = self.get_position_ms()
        self._ab_loop_end_ms = None
        return self._ab_loop_start_ms

    def set_ab_loop_end(self) -> bool:
        end_ms = self.get_position_ms()
        if self._ab_loop_start_ms is None or end_ms <= self._ab_loop_start_ms:
            return False
        self._ab_loop_end_ms = end_ms
        return True

    def clear_ab_loop(self):
        self._ab_loop_start_ms = None
        self._ab_loop_end_ms = None

    # --- Video controls inspired by desktop media players ---
    def step_frame(self):
        if not self.player:
            return
        try:
            self.player.pause()
            self.player.next_frame()
            self._last_state = "paused"
            self.state_changed.emit("paused")
        except Exception:
            pass

    def set_video_aspect_ratio(self, ratio: str | None):
        if not self.player:
            return
        try:
            self.player.video_set_aspect_ratio(ratio.encode("ascii") if ratio else None)
        except Exception:
            try:
                self.player.video_set_aspect_ratio(ratio)
            except Exception:
                pass

    def set_video_scale(self, scale: float):
        if not self.player:
            return
        try:
            self.player.video_set_scale(max(0.0, min(4.0, float(scale))))
        except Exception:
            pass

    def set_video_adjustment(self, name: str, value: float):
        options = {"contrast": 1, "brightness": 2, "saturation": 3}
        if not self.player or name not in options:
            return
        value = max(0.0, min(2.0, float(value)))
        try:
            self.player.video_set_adjust_int(0, 1)
            self.player.video_set_adjust_float(options[name], value)
            self._video_adjustments[name] = value
        except Exception:
            pass

    def reset_video_adjustments(self):
        self._video_adjustments = {"brightness": 1.0, "contrast": 1.0, "saturation": 1.0}
        if self.player:
            try:
                self.player.video_set_adjust_float(2, 1.0)
                self.player.video_set_adjust_float(1, 1.0)
                self.player.video_set_adjust_float(3, 1.0)
                self.player.video_set_adjust_int(0, 0)
            except Exception:
                pass

    def adjust_subtitle_delay(self, delta_us: int):
        if not self.player:
            return
        self._subtitle_delay_us = max(-5000000, min(5000000, self._subtitle_delay_us + int(delta_us)))
        try:
            self.player.video_set_spu_delay(self._subtitle_delay_us)
        except Exception:
            pass

    def adjust_audio_delay(self, delta_us: int):
        if not self.player:
            return
        self._audio_delay_us = max(-5000000, min(5000000, self._audio_delay_us + int(delta_us)))
        try:
            self.player.audio_set_delay(self._audio_delay_us)
        except Exception:
            pass

    def take_snapshot(self, file_path: str) -> bool:
        if not self.player or not file_path:
            return False
        try:
            return self.player.video_take_snapshot(0, file_path, 0, 0) == 0
        except Exception:
            return False

    def get_position_ms(self) -> int:
        if not self.player:
            return 0
        t = self.player.get_time()
        return max(0, int(t))

    def get_duration_ms(self) -> int:
        if not self.player:
            return 0
        d = self.player.get_length()
        return max(0, int(d))

    def _on_poll(self):
        if not self.player or not self.vlc:
            return

        state = self.player.get_state()
        if state == self.vlc.State.Playing:
            if self._last_state != "playing":
                self._last_state = "playing"
                self.state_changed.emit("playing")

            dur = self.player.get_length()
            cur = self.player.get_time()
            if self._ab_loop_start_ms is not None and self._ab_loop_end_ms is not None and cur >= self._ab_loop_end_ms:
                self.player.set_time(self._ab_loop_start_ms)
                cur = self._ab_loop_start_ms
            if self._pending_seek_ms > 0 and dur > 0:
                seek_to = min(self._pending_seek_ms, max(0, dur - 2000))
                self._pending_seek_ms = 0
                self.player.set_time(seek_to)
                cur = seek_to

            if dur > 0 and cur >= 0:
                self.position_changed.emit(cur, dur)

            self._emit_visualizer_frame(active=True)

        elif state == self.vlc.State.Paused:
            if self._last_state != "paused":
                self._last_state = "paused"
                self.state_changed.emit("paused")
            self._emit_visualizer_frame(active=False)

        elif state == self.vlc.State.Ended:
            if self._last_state != "ended":
                self._last_state = "ended"
                self.state_changed.emit("ended")
                self._emit_visualizer_frame(active=False)

        elif state == self.vlc.State.Error:
            if self._last_state != "error":
                self._last_state = "error"
                self.error_occurred.emit(f"Ошибка декодирования файла: {os.path.basename(self.current_path)}")

    def _emit_visualizer_frame(self, active: bool):
        """Use actual Windows output samples; never synthesize spectrum values."""
        if active and not self.is_muted() and self.get_volume() > 0:
            if self._audio_capture is None or not self._audio_capture.isRunning():
                self._audio_capture = AudioLoopbackWorker(self)
                self._audio_capture.spectrum_ready.connect(self.spectrum_updated)
                self._audio_capture.capture_error.connect(self.error_occurred)
                self._audio_capture.finished.connect(self._audio_capture.deleteLater)
                self._audio_capture.start()
            return

        if self._audio_capture is not None:
            self._audio_capture.requestInterruption()
            self._audio_capture = None
        self.spectrum_updated.emit([0.015] * 32)

    def release(self):
        self.poll_timer.stop()
        if self._audio_capture is not None:
            self._audio_capture.requestInterruption()
            self._audio_capture.wait()
            self._audio_capture = None
        if self.player:
            self.player.stop()
            self.player.release()
        if self.equalizer and self.vlc:
            self.vlc.libvlc_audio_equalizer_release(self.equalizer)
        if self.instance:
            self.instance.release()
