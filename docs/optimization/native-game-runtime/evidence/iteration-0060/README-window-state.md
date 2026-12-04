Run from the server repository after Sky has returned the actual game HWND and
the corresponding private launcher report says `running`. Substitute the actual
HWND; do not use an example handle or a title match. Use a fresh output filename.

```powershell
python -B build/native-campaign-runtime/e0062/read_window_state.py --report build/native-campaign-runtime/e0062-original/report.json --hwnd 0xACTUAL --out build/native-campaign-runtime/e0062/original-window-001.json
python -B build/native-campaign-runtime/e0062/read_window_state.py --report build/native-campaign-runtime/ACTUAL-PORT-TRIAL/report.json --hwnd 0xACTUAL --out build/native-campaign-runtime/e0062/port-window-001.json
```

The helper validates the launcher PID, creation time, actual private image path,
runtime-copy SHA256 and staged-source SHA256 before querying the supplied HWND.
It rechecks process identity and the HWND's owner/thread around the snapshot.
It imports the pinned client observer's WindowsObserver class. The process
handle has only PROCESS_QUERY_LIMITED_INFORMATION (0x1000), with no memory-read
right. Original and port use the same window-only query path; no game symbols
are used. No window text, screenshot pixels, input, authentication or session
changes are collected or performed.

Compare client_rect_screen, clip_rect_screen, clip_matches_client,
capture_matches_target, foreground_matches_target, cursor_screen and minimized
at corresponding observed menu/load/gameplay milestones. Geometry/capture is
not proof that game simulation consumed input. Snapshots are non-atomic. The
launcher_report pin identifies the exact report bytes parsed for this query,
even if the launcher subsequently updates its live report.
