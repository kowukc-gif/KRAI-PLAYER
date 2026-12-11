# KRAI PLAYER — Premium Glass 2.0 implementation plan

Target branch: `feature/player-ui-upgrade`  
Base branch: `main`  
Status: implementation in progress / first feature set committed; Windows CI validation pending

## Non-negotiable safeguards

- Keep all work on `feature/player-ui-upgrade`; do not push feature work to `main`.
- Preserve existing playback, queue, shuffle/repeat, resume position, watched folders, media database, Mini Player, fullscreen video surface, drag-and-drop, and current installer workflow.
- Extend the existing PySide6 + LibVLC architecture. Do not replace the playback engine or migrate the database wholesale.
- Make database changes additive and backward-compatible. Use SQLite migrations/ALTER TABLE only when needed; keep existing settings and media rows.
- Keep the current default Premium Glass appearance. New skins must be selectable and reversible.
- Do not claim a feature or installer is complete until it passes its relevant tests and the Windows GitHub Actions build.

## Current baseline observed in the feature branch

- UI: `krai_player/ui/main_window.py`, `widgets.py`, `theme.py`; theme identifiers already include Premium Glass, Ocean Glass, and Crimson Glass.
- Playback: `krai_player/core/engine.py` uses LibVLC and already exposes playback state, seek, rate, volume, audio/subtitle track selection, external subtitle loading, video adjustments, EQ controls and a spectrum signal.
- Audio EQ: existing LibVLC equalizer has 10 bands and presets.
- Visualizer: `NeonVisualizerWidget` exists with bars/mirror/wave drawing; engine exposes `spectrum_updated`.
- Library: `krai_player/core/database.py` uses SQLite; metadata scanner in `krai_player/core/metadata.py` supports audio/video metadata, cover art and background folder scanning.
- Build: Windows installer is produced by `build_windows.ps1` and `.github/workflows/build-windows.yml`; the build bundles LibVLC.

This is a plan based on the inspected feature-branch files. Some capabilities exist partially and should be completed/integrated rather than duplicated.

## Implementation progress

Committed to this feature branch:
- Expanded shared Premium Glass styling and added Emerald Glass and Amber Glass skins; retained the legacy Premium/Ocean/Crimson theme IDs.
- Added a 10-band equalizer preamp control and persistent user-named EQ presets. The DSP remains the real 10-band LibVLC equalizer; no unsupported 20-band processing is simulated.
- Added a configurable hotkey editor with duplicate-combination validation and persistent mappings; existing default shortcuts remain the defaults.
- Added A–B segment repeat controls for video playback.
- Added favorites to media cards, a favorites-only library filter, and an additive SQLite migration that preserves existing media rows.
- Added database regression tests for favorites and legacy database migration; wired them into the Windows workflow before the installer build.

Not yet verified: GitHub Actions is still queued. These commits are not yet confirmed by a successful Windows build or interactive runtime smoke test.

## Delivery phases

### Phase 0 — Baseline and safety net
1. Record the current feature-branch commit and run the existing Windows build workflow.
2. Capture current behavior for audio/video playback, seek/time display, queue, shuffle/repeat, resume, Mini Player, fullscreen, library scan and settings persistence.
3. Add/refresh focused automated tests for database operations, settings defaults, metadata classification and non-GUI playback helpers.
4. Fix build blockers separately from feature work; in particular, verify the VLC runtime download/extraction step before treating later build results as meaningful.

Acceptance: baseline build and smoke-test results are documented; existing behavior is reproducible.

### Phase 1 — Premium Glass 2.0 and skin system
1. Refine shared QSS tokens: graphite surfaces, violet accent, glass panels, depth/highlights, typography, spacing, hover/pressed/focus/disabled states.
2. Replace remaining one-off widget styles with shared theme classes where practical; maintain visual consistency across main window, dialogs, cards, Mini Player and fullscreen overlays.
3. Implement a skin registry with stable IDs, display names, accent/surface tokens and stylesheet generation.
4. Ship Premium Glass as default and retain Ocean Glass / Crimson Glass identifiers. Persist the selected skin using the existing settings table.
5. Add a settings preview/apply/reset flow; changing skins must not restart playback or reset the queue.

Acceptance: all main screens use the selected theme; skin choice survives restart; no loss of contrast, focus visibility or existing controls.

### Phase 2 — Professional equalizer
1. Expand the EQ UI to 20 user-facing bands only if LibVLC exposes a reliable 20-band API for the bundled version; otherwise keep the real 10-band engine and provide a clearly labelled 10-band control rather than fake processing.
2. Add preamp, reset/flat, presets, custom preset save/rename/delete and per-track/global preference policy.
3. Persist preset data in SQLite settings (versioned JSON); validate/clamp values and recover safely from malformed settings.
4. Add optional bass enhancement only where supported by the engine/DSP path; avoid clipping and document any limitations.
5. Confirm that settings apply after loading a new track and do not interrupt video/audio playback.

Acceptance: audible EQ changes verified with test audio; presets persist; no crashes when switching media or when LibVLC is unavailable.

### Phase 3 — Visualizer
1. Connect `spectrum_updated` to the existing `NeonVisualizerWidget` and ensure values are generated from actual audio data, not random animation.
2. Add bars, mirrored bars and waveform modes; add sensitivity/peak decay and enable/disable controls.
3. Make visualizer refresh rate bounded and pause updates when hidden or disabled to reduce CPU usage.
4. Offer a fullscreen visualization view and theme-aware colors.

Acceptance: visualization responds to audio, remains stable on long playback, and does not materially increase idle CPU usage.

### Phase 4 — Enhanced video player and subtitles
1. Build on existing LibVLC transport and fullscreen surface: frame-step where supported, playback speed, aspect ratio, crop, snapshot, A–B loop, brightness/contrast/saturation and audio delay.
2. Complete subtitle workflow: load external SRT/ASS/SSA/VTT, auto-detect sidecar subtitles, select embedded/external tracks, subtitle delay, encoding/size/position controls where LibVLC supports them.
3. Keep audio-track selection and subtitle selection distinct; refresh track lists after media load and external subtitle attachment.
4. Add clear error messages for unsupported codecs/operations; avoid silently pretending unsupported features work.
5. Preserve existing keyboard shortcuts and provide discoverable tooltips/menus.

Acceptance: test with representative MP4/MKV/AVI/WebM files, multiple audio tracks, embedded subtitles and external SRT/ASS/VTT; verify fullscreen exit and seek behavior.

### Phase 5 — Smart media library
1. Improve library views and filters for audio/video, artist, album, genre/year when metadata is available, file type, recently added, recently played and most played.
2. Add favorites and play history with additive SQLite schema changes and indexes.
3. Improve search, sorting, duplicate detection and missing-file handling without deleting library records automatically.
4. Keep folder scanning in a worker thread; add progress, cancellation and safe handling of inaccessible folders.
5. Preserve playlists, watched folders, cover art and playback resume data.

Acceptance: existing library opens without migration loss; scanning remains responsive; favorites/history/search/sort persist after restart.

### Phase 6 — Global hotkeys
1. Centralize shortcut definitions and actions; retain current shortcuts and avoid duplicate bindings.
2. Support configurable play/pause, stop, previous/next, seek ±5/10 seconds, volume, mute, fullscreen and Mini Player actions.
3. Add conflict detection, reset-to-default and persistence.
4. Use Qt application shortcuts for in-app behavior; add true system-wide hotkeys only if a reliable Windows implementation and packaging dependency are validated.

Acceptance: shortcuts work in expected focus states, conflicts are explained, and the default key map is documented.

### Phase 7 — Integration, QA and release candidate
1. Run unit tests, static/import checks and GUI smoke tests.
2. Run Windows GitHub Actions build from the feature branch and install the produced installer on a clean Windows 11 x64 environment.
3. Regression-test all existing playback and library workflows plus each approved feature.
4. Check startup time, memory/CPU use, DPI scaling, multi-monitor behavior and missing VLC runtime/error paths.
5. Update README with supported formats/features, shortcut reference, skin selection and known limitations.
6. Open a draft PR from `feature/player-ui-upgrade` to `main` only after the release candidate passes; do not merge without explicit approval.

Acceptance: green CI, installer launches on clean Windows 11 x64, regression checklist passes, and known limitations are documented.

## Suggested implementation order

1. Phase 0 baseline / build reliability
2. Phase 1 Premium Glass 2.0 + skin system
3. Phase 2 equalizer
4. Phase 3 visualizer
5. Phase 4 video + subtitles
6. Phase 5 smart library
7. Phase 6 hotkeys
8. Phase 7 regression, installer and draft PR

## Definition of done

A feature is done only when it is implemented in the branch, persisted where appropriate, tested, included in the Windows installer, and verified not to regress existing functionality. A GitHub commit or successful source edit alone is not proof of a working Windows build.
