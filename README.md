# Tehran Floating Clock · ساعت شناور تهران

[فارسی](README.fa.md)

![Windows](https://img.shields.io/badge/platform-Windows-0078D6) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776AB) ![No dependencies](https://img.shields.io/badge/dependencies-none-2ea44f) ![MIT](https://img.shields.io/badge/license-MIT-blue)

**Tehran time and the Persian (Shamsi) date, always on top of your Windows desktop.** Holidays, a mini calendar, timers,
a world clock and 14 designs, all in one Python file that uses only the standard library.

![Tehran Floating Clock: round and digital designs](docs/social-preview.png)

**[Download FloatingClock.exe](../../releases/latest)** · [Run from source](#install) · [Controls](#using-it) · [Privacy](#privacy)

## Features

* **Persian date** with the weekday, drawn in the bundled Shabnam font.
* **Holidays:** Fridays and official holidays get a red dot and a red date line, with the occasion's name now and then.
* **Mini Shamsi calendar** with holidays, plus the Gregorian date and occasion of the day you point at.
* **Stays out of your way:** hops to another corner when the mouse comes near (hold **Ctrl** to keep it still, or turn
  this off), and hides during full-screen videos, games and slideshows.
* **Timer, stopwatch, Pomodoro** (progress on the clock, chime, pop-up) and an optional **20-20 eye-break reminder**.
* **World clock:** 38 cities with their daylight-saving rules.
* **14 designs**, switchable by hand or automatically by time of day; *Wallpaper* designs take their accent colour
  from your desktop picture.
* **Settings window**, **tray icon**, **start with Windows** (on by default, switchable), per-monitor DPI aware.

## Designs

**Round:** Midnight, Swiss, Royal, Emerald, Diver, Classic, Wallpaper

![The seven round designs](docs/designs-round.png)

**Digital:** Midnight, Aurora, Paper, LED, Neon, Flip, Wallpaper

![The seven digital designs](docs/designs-digital.png)

![The Flip design folds its tiles](docs/flip.gif)

*(Preview pictures: the real clock uses Segoe UI for the time of the text-based designs.)*

## Install

**Windows, no Python needed:** download `FloatingClock.exe` from the *Releases* page and run it.
It is a single file; the first run adds it to Windows startup (switch off in Settings).
Windows SmartScreen or an antivirus may warn about an unsigned program — see *Build the .exe* below to build it yourself.

**From source** (Python 3.9+ with Tkinter, which the python.org installer includes):

```text
pythonw floating_clock.pyw            (or double-click the file)
python  floating_clock.pyw --install    add to Windows startup  (--uninstall removes it, --version prints the version)
```

Keep the `fonts/` and `assets/` folders next to the script (or put `Shabnam.ttf` and `clock_dark.ico` beside it).

## Using it

The clock moves away from the mouse. **Hold Ctrl** to work with it:

| Action | What it does |
|---|---|
| Ctrl + click | switch digital ⇄ round |
| Ctrl + double-click | open the calendar |
| Ctrl + Shift + click | next design |
| Ctrl + right-click | menu: style, designs, calendar, world clock, settings, timer, stopwatch, Pomodoro, options, exit |
| Tray icon | same menu without Ctrl |

Shortcuts that work anywhere (**Ctrl + Alt +** key): `C` switch style · `V` next design · `K` calendar · `W` world clock ·
`S` settings · `T` start/cancel timer · `P` start/stop Pomodoro.

Options you may want to change live at the top of `floating_clock.pyw` (sizes, shortcuts, Pomodoro lengths, the
automatic-design schedule, your own holidays …) — or use the Settings window, which saves to
`%APPDATA%\TehranFloatingClock_settings.json`.

## Holidays

* Fixed Shamsi holidays (Nowruz, 12–13 Farvardin, 14–15 Khordad, 22 Bahman, 29 Esfand) are always right.
* The **lunar (Hijri) holidays move every year**. The program contains the dates of the official calendar for
  **1405 and 1406**. A government announcement or the sighting of the moon can still move a day.
  For later years it *estimates* them (they can be a day off) until you add the official dates —
  see `OFFICIAL_LUNAR` in the script and [CONTRIBUTING](CONTRIBUTING.md). `EXTRA_HOLIDAYS` adds your own days.

## Privacy

The clock makes **no network connections** and collects nothing. It keeps small settings and log files named
`TehranFloatingClock_*` in `%APPDATA%` and, unless you switch it off, adds itself to Windows startup.
To remove it: untick *Start with Windows*, exit, then delete the program and those files.

## Troubleshooting

Something does not work (no tray icon, wrong colours, a missing font …)? Open **Settings → About → Diagnostics**
(or right-click menu → *Diagnostics…*, or run `FloatingClock.exe --diagnose` / `python floating_clock.pyw --diagnose`).
It checks the fonts, the tray icon, wallpaper colours, full-screen detection, autostart and every design and shows a
report you can copy into a bug report. Errors are also written to `%APPDATA%\TehranFloatingClock_log.txt`.

## Build the .exe

```text
build_exe.bat            single file  →  FloatingClock.exe
build_exe.bat folder     a folder (starts faster, fewer antivirus complaints)
```
It installs PyInstaller (needs Python 3 on that computer, once) and bundles the Shabnam font and the icon.
Pushing a tag such as `v1.1.0` to GitHub also builds the exe automatically and attaches it to a Release
(`.github/workflows/build-exe.yml`).

## Tests

```text
python -m unittest discover -s tests -v
```
They run without a window: calendar maths, official holiday totals, timers, world-clock rules against the time-zone
database, sunrise/sunset, wallpaper colours and every design's renderer.

## Status

Developed and checked in a headless Linux environment. The Windows-specific parts — tray icon, wallpaper colours (GDI+),
full-screen detection, registry autostart — follow the Win32 documentation but need real-world testing:
please open an issue with your Windows version if something misbehaves.

## Contributing

Bug reports and pull requests are welcome, especially next year's holiday dates: see [CONTRIBUTING](CONTRIBUTING.md).

## Credits and licence

MIT licence (`LICENSE`). Font: **Shabnam** by Saber Rastikerdar (SIL OFL 1.1; its Latin glyphs come from Roboto, Apache 2.0).
Details in [NOTICE.md](NOTICE.md).
