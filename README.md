# Tehran Floating Clock · ساعت شناور تهران

[فارسی](README.fa.md)

A small, always-on-top desktop clock for Windows with Tehran time, the **Persian (Shamsi) date**, official **holidays**,
a mini **calendar**, **timers**, a **world clock** and **14 designs** — written in a single Python file that needs
nothing but the standard library (Tkinter). Everything on the clock is drawn anti-aliased by the program itself.

![Round designs](docs/designs-round.png)
![Digital designs](docs/designs-digital.png)

![The Flip design folds its tiles](docs/flip.gif)

*(Preview pictures: the real clock uses Segoe UI for the time of the text-based designs; the Persian text is drawn in the bundled Shabnam font.)*

## Features

* **Two styles, seven designs each** — digital: Midnight, Aurora, Paper, LED, Neon, Flip (tiles really fold over),
  Wallpaper; round: Midnight, Swiss, Royal, Emerald, Diver, Classic, Wallpaper. Smooth, sweeping second hand.
* **Persian date** with the weekday, in the Shabnam font; the clock hops to another corner when the mouse comes near
  (hold **Ctrl** to keep it still, or switch that off in Settings).
* **Fridays and official holidays** are marked (red dot, red date line, the occasion's name now and then).
* **Mini Shamsi calendar** — month grid with holidays, Gregorian date and occasion of the day you point at.
* **Timer, stopwatch, Pomodoro** (progress bar / ring on the clock, chime, pop-up message) and an
  **eye-break reminder** (20 seconds every 20 minutes by default).
* **World clock** — 38 cities with their daylight-saving rules; optional peek on the date line.
* **Automatic designs** by time of day (e.g. light by day, dark in the evening, neon at night; follows sunrise/sunset in Tehran)
  and **Wallpaper designs** that take their accent colour from your desktop wallpaper.
* **Settings window**, **tray icon**, **start with Windows** (on by default, switchable), **hides itself in full-screen** videos/games,
  per-monitor DPI aware.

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
  **1405 and 1406**; for later years it *estimates* them (they can be a day off) until you add the official dates —
  see `OFFICIAL_LUNAR` in the script and [CONTRIBUTING](CONTRIBUTING.md). `EXTRA_HOLIDAYS` adds your own days.

## Build the .exe

```text
build_exe.bat            single file  →  FloatingClock.exe
build_exe.bat folder     a folder (starts faster, fewer antivirus complaints)
```
It installs PyInstaller (needs Python 3 on that computer, once) and bundles the Shabnam font and the icon.
Pushing a tag such as `v1.0.0` to GitHub also builds the exe automatically and attaches it to a Release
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

## Credits and licence

MIT licence (`LICENSE`). Font: **Shabnam** by Saber Rastikerdar (SIL OFL 1.1; its Latin glyphs come from Roboto, Apache 2.0).
Details in [NOTICE.md](NOTICE.md).
