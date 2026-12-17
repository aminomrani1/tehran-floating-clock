# Third-party material

The code of this project is under the MIT licence (see `LICENSE`). It ships with, and embeds, the following
third-party material:

## Shabnam font — `fonts/Shabnam.ttf`
* © 2015 Saber Rastikerdar. The Arabic-script glyphs are under the **SIL Open Font License 1.1**.
* The Latin glyphs of Shabnam come from the **Roboto** font (© Google), under the **Apache License 2.0**
  (`licenses/Apache-2.0.txt`), and parts descend from DejaVu / Bitstream Vera (their licence text is stored inside the font file).
* The complete licence text is in `fonts/Shabnam-OFL-License.txt`.
* Source: <https://github.com/rastikerdar/shabnam-font>

## Digit outlines inside `floating_clock.pyw`
The Flip design draws its digits itself. The outlines of the ten digits `0`–`9` (compressed text called `_DIGITS_BLOB`)
were taken from **Shabnam Bold**, i.e. from Roboto Bold's digits (Apache License 2.0, `licenses/Apache-2.0.txt`).
Change made: the curves were flattened into short straight segments and the numbers were rounded to whole font units.

## The Windows `.exe` (built with PyInstaller)
The single-file build bundles the Python interpreter (PSF licence) and Tcl/Tk (BSD-style licence) and the files above.
PyInstaller's bootloader exception allows distributing such an executable under the licence of your own program.

## Holiday and calendar data
The Persian public-holiday dates for 1405 and 1406 follow the official calendar published by the Public Culture Council
(as reported by Iranian news agencies). They are facts, not a copyrighted work, but please check them against the
official calendar before relying on them — see the README, section *Holidays*.
