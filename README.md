# KRAI PLAYER — готовый установщик для Windows 11 x64

## Облачная сборка (без установки Python и инструментов на вашем ПК)

1. Загрузите содержимое этой папки в новый GitHub-репозиторий.
2. Откройте вкладку **Actions** и запустите workflow **Build KRAI PLAYER for Windows 11** кнопкой **Run workflow**.
3. Дождитесь зелёной отметки успешной сборки.
4. Откройте завершённый запуск workflow, внизу раздел **Artifacts**, скачайте `KRAI_Setup_Windows11_x64`.
5. Распакуйте скачанный архив и запустите `KRAI_Setup.exe`.

Для облачной сборки GitHub использует Windows runner. Python, VLC runtime, зависимости, PyInstaller, Inno Setup и Microsoft Visual C++ Redistributable автоматически включаются в процесс сборки. На целевом компьютере не нужно отдельно устанавливать Python, VLC или библиотеки; установщик включает VC++ Redistributable и устанавливает его при необходимости.

## Важно
- Для сборки требуется интернет на стороне GitHub Actions.
- Этот проектный ZIP — ещё не готовый EXE. Сам EXE появляется как Artifact после успешной облачной сборки.
- Архив предназначен для 64-разрядной Windows 11.


## Player upgrade preview

The `feature/player-ui-upgrade` branch contains an in-progress UI and playback update:
- Five coordinated Apple Glass accent themes: Silver, Blue, Purple, Red and Emerald.
- Three selectable visualizer modes: Spectrum, Bass Pulse and Liquid Waves, plus a fullscreen IMMERSIVE window.
- A 10-band equalizer, presets, playlists, queue, mini-player and elapsed/remaining time toggle.
- Video controls including fullscreen surface, subtitle loading, track selection, frame stepping, snapshots, A–B loop and picture adjustments.
- Per-file playback-position storage for audio and video. When a saved position is available, the player offers **Continue** or **From start**; progress is periodically saved for crash recovery.
- Expanded recognized audio and video file extensions (actual playback depends on the bundled LibVLC codecs).

The interface and playback upgrade are still in progress. The visualizer's current signal generation and some video context-menu options still need further implementation. Do not treat this preview as a stable release until the latest Windows workflow, installer and real-device playback tests have passed.


### Library safety

Folder rescans do not delete media records when a file is temporarily unavailable. This preserves favorites, playback history, and playlist entries when external drives or network folders are disconnected. Missing-file status is counted for diagnostics; the library record remains available until the file is found again or the user explicitly removes it.
