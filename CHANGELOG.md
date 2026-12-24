# Changelog

## 1.1.0
* The right-click and tray menus show each entry's keyboard shortcut; new *Next design* and timer
  *Start / Cancel* entries.
* **Diagnostics:** Settings → About → Diagnostics, the menu entry, or `--diagnose` show a report on fonts, tray icon,
  wallpaper colours, full-screen detection, autostart and every design - made to be pasted into bug reports.
* A log file (`%APPDATA%\TehranFloatingClock_log.txt`) now records errors that used to be swallowed silently
  (tray icon, drawing fallbacks, wallpaper reading, window callbacks, a crash at start).

## 1.0.0
First public release.

* Digital clock with 7 designs (Midnight, Aurora, Paper, LED, Neon, Flip, Wallpaper) and a round analog clock with
  7 designs (Midnight, Swiss, Royal, Emerald, Diver, Classic, Wallpaper); everything is drawn anti-aliased.
* Persian weekday and Shamsi date, Fridays and official holidays marked, mini Shamsi calendar with holidays.
* Timer, stopwatch, Pomodoro and an eye-break reminder (chime + pop-up message).
* World clock (38 cities, daylight-saving rules built in).
* Flip design with a real tile-folding animation.
* Automatic design by time of day (sunrise / sunset aware) and designs that take their colours from the wallpaper.
* Settings window, notification-area (tray) icon, start with Windows, hide in full screen, per-monitor DPI aware.
* Build script and GitHub Actions workflow for a single-file `FloatingClock.exe`.
