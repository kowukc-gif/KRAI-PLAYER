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
- Three selectable color themes: Black Neon, Ocean Neon and Crimson Neon.
- Additional 10-band equalizer presets.
- Expanded recognized audio and video file extensions (actual playback depends on the bundled LibVLC codecs).
- Fullscreen video surface and improved button contrast; fullscreen playback still requires Windows runtime testing.

This preview is not yet a stable release. Use the installer artifact from the latest successful workflow run for this branch only after checking its commit and testing playback.
