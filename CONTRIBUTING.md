# Contributing

* Run the tests before sending a change: `python -m unittest discover -s tests -v` (Python 3.9+, no window opens).
* The program is one file on purpose (`floating_clock.pyw`) so that it is easy to copy and to build; the settings you
  may want to change are at the top of it.
* **Holidays:** the lunar holidays (Hijri) are decided every year. Once the official calendar of a new Shamsi year is
  published, add a block to `OFFICIAL_LUNAR` in `floating_clock.pyw`
  (`Shamsi (month, day) -> Hijri (month, day)`; copy the 1405 / 1406 blocks) and add a test next to the 1405 / 1406 ones.
  A pull request with the new year is the most useful contribution.
* **Designs** are plain dictionaries (`STYLES` for the round clock, `DSTYLES` for the digital one): copy one and
  change colours, sizes and hand shapes.
* Windows-only parts (tray icon, wallpaper colours through GDI+, full-screen detection, registry autostart) cannot be
  exercised by the headless tests — bug reports with your Windows version are very welcome
  (please paste the report of `--diagnose`).
