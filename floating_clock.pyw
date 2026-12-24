"""
Floating Tehran Clock  (Windows)  -  MIT licence, see LICENSE

- Borderless, always-on-top clock set to Tehran time
- Under the time it shows the weekday and the Shamsi (Jalali) date, in the Shabnam font
  (keep Shabnam.ttf next to this file, or install the font in Windows)
- Appears at the top-right corner when it starts
- Hover over it and it glides to the next corner (clockwise):
  top-right -> bottom-right -> bottom-left -> top-left -> top-right ...
- Hold Ctrl while hovering and it stays put, so you can click / right-click it
- Two styles: digital (time + weekday + Shamsi date) and a round analog clock
  Switch with:  Ctrl + left-click on the clock,  or  Ctrl + Alt + C (works anywhere),
  or right-click -> Switch style.  The last style is remembered.
  (the round clock is drawn anti-aliased, with a smoothly sweeping second hand)
- Seven designs for each style (the chosen ones are remembered)
    digital: Midnight, Aurora, Paper, LED, Neon, Flip, Wallpaper
    analog : Midnight, Swiss, Royal, Emerald, Diver, Classic, Wallpaper
  Next design of the style you are looking at:  Ctrl + Alt + V (works anywhere)  or
  Ctrl + Shift + click on the clock.  Or pick one: right-click -> Digital / Analog design.
- "Wallpaper" design (digital and round): its colours are taken from your desktop wallpaper and
  follow it when you change the wallpaper
- The Flip design really flips: each tile folds over when its digit changes
- Automatic design by the time of day (right-click -> "Auto design"): for example a light design
  by day, a dark one in the evening and neon late at night - the schedule is AUTO_SCHEDULE below
- World clock (right-click -> World clock, or Ctrl + Alt + W): the time in cities you pick
- Settings window (right-click -> Settings, Ctrl + Alt + S, or the tray icon) for the options below
- Mini Shamsi calendar: Ctrl + double-click on the clock, or Ctrl + Alt + K, or right-click -> Calendar.
  Holidays are marked; point at a day to see its Gregorian date and the occasion.
- Fridays and official holidays are marked: a small red dot, a red date line and, now and then,
  the name of the occasion (right-click -> "Mark holidays" switches this off)
- Timer, stopwatch and Pomodoro (right-click -> Timer / Stopwatch / Pomodoro), with a progress
  bar / ring on the clock, a chime and a pop-up message when time is up.
  Ctrl + Alt + T starts / cancels the timer, Ctrl + Alt + P starts / stops the Pomodoro.
  Optional eye-break reminder (look away for 20 s every 20 min).
- Hides itself while a full-screen video, game or slideshow is on, and comes back afterwards
  (right-click -> "Hide in full screen" switches this on / off)
- Right-click it -> Exit

Run:         double-click this file (or: pythonw floating_clock.pyw)
Autostart:   on by default (it adds itself to Windows startup the first time it runs);
             switch it off: right-click -> "Start with Windows", or in Settings
Trouble:     floating_clock.pyw --diagnose  (a report to copy into a bug report; the log is in %APPDATA%)
Single .exe: run build_exe.bat  (needs Python once, to build; the .exe then runs anywhere)
"""
import base64
import colorsys
import copy
import ctypes
import ctypes.wintypes
import json
import math
import os
import platform
import queue
import sys
import threading
import time
import traceback
import zlib
import tkinter as tk
from datetime import datetime, timedelta, timezone
from tkinter import font as tkfont

# ------------------------- Settings -------------------------
MARGIN = 18            # distance from the screen edge (px)
SHOW_SECONDS = True
SLIDE_MS = 350         # duration of the glide animation
ALPHA = 0.94           # window opacity (1.0 = solid)
PERSIAN_DIGITS = True  # show the day of the month as ۱۹ instead of 19
SUB_FONT = "Shabnam"   # font of the weekday/date line (falls back to Segoe UI if missing)
SUB_FONT_SIZE = 12     # size of the weekday/date line (it was 9)
PAD_X = 12             # empty space left/right of the text  (smaller = narrower box)
PAD_Y = 18             # empty space above/below the text    (bigger  = taller box)
LINE_GAP = 10          # extra space between the time and the date line
START_MODE = "digital" # first run only: "digital" or "analog" (afterwards the last style is remembered)
START_DESIGN = "midnight"  # first run only, round clock: midnight / swiss / royal / emerald / diver / classic
START_DIGITAL_DESIGN = "midnight"  # first run only, digital: midnight / aurora / paper / led / neon / flip
ANALOG_SIZE = 170      # diameter of the round clock (px at 100% display scaling)
TOGGLE_KEY = "C"       # shortcut Ctrl + Alt + <key> switches digital / analog from anywhere (None = off)
DESIGN_KEY = "V"       # shortcut Ctrl + Alt + <key> shows the next design of the current style (None = off)
ACCENT = "#ff7a59"     # colour of the second hand
ANALOG_SHOW_DATE = False  # True = also write the weekday + Shamsi date on the round clock
HIDE_IN_FULLSCREEN = True # hide while a full-screen video / game / slideshow is on (first run; then the menu decides)
SMOOTH_SECOND_HAND = True # True = the second hand sweeps smoothly, False = ticks once a second
TIMER_KEY = "T"            # Ctrl + Alt + <key> starts / cancels the timer (None = off)
POMODORO_KEY = "P"         # Ctrl + Alt + <key> starts / stops the Pomodoro (None = off)
POMODORO_WORK = 25         # minutes of focus
POMODORO_SHORT = 5         # minutes of short break
POMODORO_LONG = 15         # minutes of long break (after the last round)
POMODORO_ROUNDS = 4        # focus rounds before the long break
EYE_BREAK_MINUTES = 20     # eye-break reminder: every this many minutes ...
EYE_BREAK_SECONDS = 20     # ... look at something far away for this many seconds
TIMER_SOUND = True         # play a chime with the pop-up messages
TOAST_SECONDS = 10         # how long a pop-up message stays (click it to close it)
SESSION_DATE_PEEK = True   # while a timer runs, show the date 3 seconds out of every 10
START_WITH_WINDOWS = True  # the first time it runs, add itself to Windows startup (the "Start with Windows"
                           # tick in the menu / Settings then decides; unticking it is remembered)
VERSION = "1.1.0"
FLEE_ON_HOVER = True       # the clock hops to the next corner when the mouse comes near (Ctrl holds it still)
TRAY_ICON = True           # an icon in the notification area (near the Windows clock) with a menu
WORLD_CLOCKS = ["dubai", "istanbul", "london", "new_york"]   # cities of the world clock (keys of CITIES below)
WORLD_PEEK = False         # now and then show a city's time on the date line of the digital clock
WORLD_KEY = "W"            # Ctrl + Alt + <key> opens / closes the world clock (None = off)
SETTINGS_KEY = "S"         # Ctrl + Alt + <key> opens the Settings window (None = off)
FLIP_ANIMATION = True      # the Flip design folds its tiles over when a digit changes
FLIP_MS = 420              # how long one flip takes (milliseconds)
FLIP_STEPS = 8             # pictures per flip (more = smoother, a little more work)
AUTO_DESIGN = False        # switch the designs by the time of day (first run; then the menu decides)
AUTO_SCHEDULE = [          # (from when, round-clock design, digital design); None = leave that one alone
    ("sunrise", "swiss",    "paper"),     # day:     light designs
    ("sunset",  "midnight", "midnight"),  # evening: dark designs
    ("22:00",   "diver",    "neon"),      # night:   neon, until sunrise
]                          # "from when" = "HH:MM", "sunrise" or "sunset" (optionally "sunset+30", "sunrise-15" minutes)
CALENDAR_KEY = "K"         # Ctrl + Alt + <key> opens / closes the calendar (None = off)
DOUBLE_CLICK_MS = 350      # Ctrl + click switches the style; a second click within this time opens the calendar
SHOW_HOLIDAYS = True       # mark Fridays and official holidays (first run; then the menu decides)
HIJRI_OFFSET = 0           # moves the ESTIMATED lunar holidays by -1, 0 or +1 day (only for years that have
                           # no official table below, i.e. after 1406)
EXTRA_HOLIDAYS = {}        # your own days off, e.g. {(7, 1): "اول مهر"}  ->  (Shamsi month, day): name
SMOOTH_FPS = 12           # frames per second of the sweep (higher = smoother, a bit more CPU)

BG = "#14171f"         # pill background
BORDER = "#2a3040"
TIME_COLOR = "#f2f4f8"
SUB_COLOR = "#7f8aa3"
# ------------------------------------------------------------

CORNERS = ["top-right", "bottom-right", "bottom-left", "top-left"]  # clockwise
KEY = "#010101"        # transparent key colour (for the rounded corners)

# Make the window DPI-aware so it stays sharp on scaled displays
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def get_tehran_tz():
    try:
        from zoneinfo import ZoneInfo
        return ZoneInfo("Asia/Tehran")
    except Exception:
        # Iran no longer observes DST: fixed UTC+03:30
        return timezone(timedelta(hours=3, minutes=30))


TEHRAN = get_tehran_tz()

def shortcut_text(key):
    """The text shown beside a menu entry ("" when that shortcut is switched off)."""
    return f"Ctrl+Alt+{key}" if key else ""


# ------------------------- Shamsi (Jalali) date -------------------------
WEEKDAYS_FA = [            # datetime.weekday(): Monday = 0
    "دوشنبه", "سه\u200cشنبه", "چهارشنبه", "پنجشنبه", "جمعه", "شنبه", "یکشنبه",
]
MONTHS_FA = [
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
]
_FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def gregorian_to_jalali(gy, gm, gd):
    """Convert a Gregorian date to (year, month, day) in the Shamsi calendar."""
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = (355666 + 365 * gy + (gy2 + 3) // 4 - (gy2 + 99) // 100
            + (gy2 + 399) // 400 + gd + g_d_m[gm - 1])
    jy = -1595 + 33 * (days // 12053)
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + days // 31
        jd = 1 + days % 31
    else:
        jm = 7 + (days - 186) // 30
        jd = 1 + (days - 186) % 30
    return jy, jm, jd


def jalali_to_gregorian(jy, jm, jd):
    """Shamsi (Jalali) date -> Gregorian (year, month, day)."""
    jy += 1595
    days = -355668 + (365 * jy) + ((jy // 33) * 8) + (((jy % 33) + 3) // 4) + jd
    days += (jm - 1) * 31 if jm < 7 else ((jm - 7) * 30) + 186
    gy = 400 * (days // 146097)
    days %= 146097
    if days > 36524:
        days -= 1
        gy += 100 * (days // 36524)
        days %= 36524
        if days >= 365:
            days += 1
    gy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        gy += (days - 1) // 365
        days = (days - 1) % 365
    gd = days + 1
    leap = (gy % 4 == 0 and gy % 100 != 0) or gy % 400 == 0
    sal = [0, 31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    gm = 0
    while gm < 13 and gd > sal[gm]:
        gd -= sal[gm]
        gm += 1
    return gy, gm, gd


def jalali_month_length(jy, jm):
    if jm <= 6:
        return 31
    if jm <= 11:
        return 30
    return datetime(*jalali_to_gregorian(jy + 1, 1, 1)).toordinal() - datetime(*jalali_to_gregorian(jy, 12, 1)).toordinal()


GREG_MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def shamsi_parts(now):
    """(weekday, day, month) e.g. ('پنجشنبه', '۱۹', 'آذر')."""
    _, jm, jd = gregorian_to_jalali(now.year, now.month, now.day)
    day = str(jd)
    if PERSIAN_DIGITS:
        day = day.translate(_FA_DIGITS)
    return WEEKDAYS_FA[now.weekday()], day, MONTHS_FA[jm - 1]


def shamsi_line(now):
    """'پنجشنبه ۱۹ آذر' in reading order; Windows draws it right-to-left,
    so on screen the weekday is at the right edge and the month at the left."""
    weekday, day, month = shamsi_parts(now)
    return f"{weekday} {day} {month}"


def widest_sub_line(font):
    """Width of the longest line the date row can ever show (longest month + day + weekday)."""
    days = [str(d).translate(_FA_DIGITS) if PERSIAN_DIGITS else str(d) for d in range(1, 32)]
    return (max(font.measure(w) for w in WEEKDAYS_FA) + font.measure(" ")
            + max(font.measure(d) for d in days) + font.measure(" ")
            + max(font.measure(m) for m in MONTHS_FA))

_MUTEX = None


def acquire_single_instance():
    """Return False if another copy of the clock is already running."""
    global _MUTEX
    try:
        _MUTEX = ctypes.windll.kernel32.CreateMutexW(None, False, "TehranFloatingClock")
        return ctypes.windll.kernel32.GetLastError() != 183  # ERROR_ALREADY_EXISTS
    except Exception:
        return True


def resource_dirs():
    """Folders that may hold Shabnam*.ttf: inside the .exe bundle, next to the .exe, next to the script."""
    dirs = []
    if getattr(sys, "frozen", False):                       # running as a PyInstaller .exe
        if getattr(sys, "_MEIPASS", None):
            dirs.append(sys._MEIPASS)
        dirs.append(os.path.dirname(os.path.abspath(sys.executable)))
    dirs.append(os.path.dirname(os.path.abspath(__file__)))
    seen, out = set(), []
    for d in dirs:
        for cand in (d, os.path.join(d, "fonts"), os.path.join(d, "assets")):   # flat folder or the repo layout
            if cand not in seen and os.path.isdir(cand):
                seen.add(cand)
                out.append(cand)
    return out


LOG_FILE = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "TehranFloatingClock_log.txt")
_LOG_SEEN = {}


def log(msg):
    """Add a line to the log file (%APPDATA%\\TehranFloatingClock_log.txt); the same line is not repeated within a minute."""
    now = time.monotonic()
    if now - _LOG_SEEN.get(msg, -999.0) < 60:
        return
    _LOG_SEEN[msg] = now
    try:
        if os.path.exists(LOG_FILE) and os.path.getsize(LOG_FILE) > 200000:        # keep it small: drop the older half
            with open(LOG_FILE, "rb") as f:
                f.seek(-100000, 2)
                tail = f.read()
            with open(LOG_FILE, "wb") as f:
                f.write(tail[tail.find(b"\n") + 1:])
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{datetime.now():%Y-%m-%d %H:%M:%S}  {msg}\n")
    except Exception:
        pass


def log_exc(where):
    """Log the exception that is being handled right now."""
    log(f"{where}: " + traceback.format_exc().strip().replace("\n", " | ")[:1500])


def log_tail(n=12):
    try:
        with open(LOG_FILE, encoding="utf-8", errors="replace") as f:
            return f.read().splitlines()[-n:]
    except Exception:
        return []


FONT_LOAD = []                     # (file, number of fonts Windows loaded from it) - see the diagnostics


def load_local_fonts():
    """Load Shabnam*.ttf files found in resource_dirs() (for this program only,
    nothing is installed in Windows)."""
    loaded = set()
    del FONT_LOAD[:]
    for folder in resource_dirs():
        try:
            for name in os.listdir(folder):
                if name.lower().startswith("shabnam") and name.lower().endswith(".ttf") and name.lower() not in loaded:
                    loaded.add(name.lower())
                    path = os.path.join(folder, name)
                    count = ctypes.windll.gdi32.AddFontResourceExW(path, 0x10, 0)   # FR_PRIVATE
                    FONT_LOAD.append((path, count))
                    if not count:
                        log(f"font: Windows refused {path}")
        except Exception:
            log_exc("font loading")


def find_icon():
    """Path of clock_dark.ico (next to the program, in assets\\ or inside the .exe), or None."""
    for d in resource_dirs():
        p = os.path.join(d, "clock_dark.ico")
        if os.path.exists(p):
            return p
    return None


def make_sub_font(size=None):
    """Shabnam if available, otherwise Segoe UI."""
    size = size or SUB_FONT_SIZE
    f = tkfont.Font(family=SUB_FONT, size=size)
    if f.actual("family").lower().startswith(SUB_FONT.lower()):
        return f
    return tkfont.Font(family="Segoe UI", size=size)


def ctrl_pressed():
    """True while the Ctrl key is held down (works even if our window has no focus)."""
    try:
        return bool(ctypes.windll.user32.GetAsyncKeyState(0x11) & 0x8000)  # VK_CONTROL
    except Exception:
        return False


# ------------------------- Fridays, holidays and occasions -------------------------
SOLAR_HOLIDAYS = {          # fixed Shamsi dates: (month, day) -> name
    (1, 1): "عید نوروز", (1, 2): "عید نوروز", (1, 3): "عید نوروز", (1, 4): "عید نوروز",
    (1, 12): "روز جمهوری اسلامی", (1, 13): "روز طبیعت",
    (3, 14): "رحلت امام خمینی", (3, 15): "قیام ۱۵ خرداد",
    (11, 22): "پیروزی انقلاب", (12, 29): "ملی شدن صنعت نفت",
}
LUNAR_HOLIDAYS = {          # Hijri dates: (month, day) -> name
    (1, 9): "تاسوعا", (1, 10): "عاشورا", (2, 20): "اربعین", (2, 28): "رحلت پیامبر (ص)",
    (2, 30): "شهادت امام رضا (ع)", (3, 8): "شهادت امام عسکری (ع)", (3, 17): "میلاد پیامبر (ص)",
    (6, 3): "شهادت حضرت زهرا (س)", (7, 13): "میلاد امام علی (ع)", (7, 27): "مبعث پیامبر (ص)",
    (8, 15): "نیمه شعبان", (9, 21): "شهادت امام علی (ع)", (10, 1): "عید فطر", (10, 2): "تعطیل عید فطر",
    (10, 25): "شهادت امام صادق (ع)", (12, 10): "عید قربان", (12, 18): "عید غدیر",
}
# The lunar holidays depend on the moon, so the exact days are decided each year: these are the
# dates of the official calendar (Shamsi (month, day) -> Hijri (month, day)).  For any other year
# the script estimates them (can be a day off).  To add next year, copy a line and set the dates.
OFFICIAL_LUNAR = {
    1405: {(1, 1): (10, 1), (3, 6): (12, 10), (3, 14): (12, 18), (4, 3): (1, 9), (4, 4): (1, 10),
           (5, 13): (2, 20), (5, 21): (2, 28), (5, 22): (2, 30), (5, 30): (3, 8), (6, 8): (3, 17),
           (8, 22): (6, 3), (10, 2): (7, 13), (10, 16): (7, 27), (11, 4): (8, 15), (12, 9): (9, 21),
           (12, 19): (10, 1), (12, 20): (10, 2)},
    1406: {(1, 14): (10, 25), (2, 27): (12, 10), (3, 4): (12, 18), (3, 24): (1, 9), (3, 25): (1, 10),
           (5, 3): (2, 20), (5, 11): (2, 28), (5, 12): (2, 30), (5, 20): (3, 8), (5, 29): (3, 17),
           (8, 11): (6, 3), (9, 21): (7, 13), (10, 5): (7, 27), (10, 23): (8, 15), (11, 28): (9, 21),
           (12, 8): (10, 1), (12, 9): (10, 2)},
}


def _hijri(jdn):
    """Tabular (arithmetic) Hijri calendar: Julian day number -> (year, month, day)."""
    l = jdn - 1948440 + 10632
    n = (l - 1) // 10631
    l = l - 10631 * n + 354
    j = ((10985 - l) // 5316) * ((50 * l) // 17719) + (l // 5670) * ((43 * l) // 15238)
    l = l - ((30 - j) // 15) * ((17719 * j) // 50) - (j // 16) * ((15238 * j) // 43) + 29
    m = (24 * l) // 709
    return 30 * n + j - 30, m, l - (709 * m) // 24


def lunar_holiday(d, jy, jm, jd):
    """Name of the lunar (Hijri) holiday on date d, or None."""
    table = OFFICIAL_LUNAR.get(jy)
    if table is not None:
        key = table.get((jm, jd))
        return LUNAR_HOLIDAYS.get(key) if key else None
    jdn = d.toordinal() + 1721425 + HIJRI_OFFSET
    _, m, dd = _hijri(jdn)
    if (m, dd) == (2, 29) and _hijri(jdn + 1)[1] == 3:   # a Safar of 29 days: its last day counts as the 30th
        dd = 30
    return LUNAR_HOLIDAYS.get((m, dd))


def day_info(now):
    """{'off': Friday or holiday, 'friday': bool, 'names': [occasion names]} for the date of `now`."""
    jy, jm, jd = gregorian_to_jalali(now.year, now.month, now.day)
    names = []
    for n in (SOLAR_HOLIDAYS.get((jm, jd)), lunar_holiday(now.date(), jy, jm, jd), EXTRA_HOLIDAYS.get((jm, jd))):
        if n and n not in names:
            names.append(n)
    friday = now.weekday() == 4
    return dict(off=friday or bool(names), friday=friday, names=names)


def sun_times(d, lat=35.6892, lon=51.3890, tz_hours=3.5):
    """(sunrise, sunset) as minutes after local midnight for date d - Tehran unless told otherwise."""
    n = d.timetuple().tm_yday
    g = 2 * math.pi / 365.0 * (n - 1)
    eq = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g)
                   - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    dec = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
           + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    la = math.radians(lat)
    cosha = math.cos(math.radians(90.833)) / (math.cos(la) * math.cos(dec)) - math.tan(la) * math.tan(dec)
    ha = math.degrees(math.acos(max(-1.0, min(1.0, cosha))))
    return (720 - 4 * (lon + ha) - eq + tz_hours * 60,
            720 - 4 * (lon - ha) - eq + tz_hours * 60)


def auto_minute(spec, rise, sset):
    """'07:30', 'sunrise', 'sunset+30' -> minutes after midnight (None if it makes no sense)."""
    t = str(spec).strip().lower().replace(" ", "")
    for name, base in (("sunrise", rise), ("sunset", sset)):
        if t.startswith(name):
            rest = t[len(name):]
            try:
                return base + (int(rest) if rest else 0)
            except ValueError:
                return None
    try:
        hh, mm = t.split(":")
        return int(hh) * 60 + int(mm)
    except ValueError:
        return None


def auto_slot(now):
    """(schedule index, round-clock design, digital design) in force at `now`, or None."""
    rise, sset = sun_times(now)
    entries = []
    for i, (when, analog, digital) in enumerate(AUTO_SCHEDULE):
        mn = auto_minute(when, rise, sset)
        if mn is not None:
            entries.append((mn % 1440, i, analog, digital))
    if not entries:
        return None
    entries.sort()
    cur = now.hour * 60 + now.minute
    pick = entries[-1]                       # before the first entry of the day: yesterday's last one
    for e in entries:
        if e[0] <= cur:
            pick = e
    return pick[1:]


# ------------------------- colours from the desktop wallpaper -------------------------
DEFAULT_PALETTE = dict(accent=(64, 196, 190), dark=(15, 41, 46), darker=(8, 24, 28), soft=(190, 236, 232))


def wallpaper_signature():
    """(path, last-modified time) of the current wallpaper, or None (solid colour / not Windows)."""
    try:
        buf = ctypes.create_unicode_buffer(520)
        ctypes.windll.user32.SystemParametersInfoW(0x0073, 520, buf, 0)      # SPI_GETDESKWALLPAPER
        path = buf.value
        return (path, os.path.getmtime(path)) if path and os.path.exists(path) else None
    except Exception:
        return None


def wallpaper_pixels(path, nx=24, ny=14):
    """nx * ny (r, g, b) samples spread over the picture at `path`, read through Windows' GDI+ (it opens
    JPEG, PNG, BMP ...).  None when that is not possible."""
    try:
        gp = ctypes.windll.gdiplus
        vp, u32, ci = ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int

        class StartupInput(ctypes.Structure):
            _fields_ = [("GdiplusVersion", u32), ("DebugEventCallback", vp),
                        ("SuppressBackgroundThread", ci), ("SuppressExternalCodecs", ci)]
        gp.GdiplusStartup.argtypes = [ctypes.POINTER(ctypes.c_size_t), ctypes.POINTER(StartupInput), vp]
        gp.GdiplusShutdown.argtypes = [ctypes.c_size_t]
        gp.GdipCreateBitmapFromFile.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(vp)]
        gp.GdipGetImageWidth.argtypes = [vp, ctypes.POINTER(ctypes.c_uint)]
        gp.GdipGetImageHeight.argtypes = [vp, ctypes.POINTER(ctypes.c_uint)]
        gp.GdipBitmapGetPixel.argtypes = [vp, ci, ci, ctypes.POINTER(u32)]
        gp.GdipDisposeImage.argtypes = [vp]
        token = ctypes.c_size_t()
        if gp.GdiplusStartup(ctypes.byref(token), ctypes.byref(StartupInput(1, None, 0, 0)), None) != 0:
            return None
        try:
            bmp = vp()
            if gp.GdipCreateBitmapFromFile(path, ctypes.byref(bmp)) != 0:
                return None
            try:
                w, h = ctypes.c_uint(), ctypes.c_uint()
                gp.GdipGetImageWidth(bmp, ctypes.byref(w))
                gp.GdipGetImageHeight(bmp, ctypes.byref(h))
                if w.value < 2 or h.value < 2:
                    return None
                out, argb = [], u32()
                for j in range(ny):
                    for i in range(nx):
                        x, y = int((i + 0.5) * w.value / nx), int((j + 0.5) * h.value / ny)
                        if gp.GdipBitmapGetPixel(bmp, x, y, ctypes.byref(argb)) == 0:
                            v = argb.value
                            out.append(((v >> 16) & 255, (v >> 8) & 255, v & 255))
                return out or None
            finally:
                gp.GdipDisposeImage(bmp)
        finally:
            gp.GdiplusShutdown(token)
    except Exception:
        return None


def palette_from_pixels(px):
    """Accent colour and tints from picture samples: the most vivid, brightest hue wins."""
    bins = [[0.0, 0.0, 0.0, 0.0] for _ in range(12)]                      # weight, r, g, b per hue
    for r, g, b in px:
        hh, ss, vv = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
        wgt = ss * ss * vv
        bn = bins[int(hh * 12) % 12]
        bn[0] += wgt
        bn[1] += r * wgt
        bn[2] += g * wgt
        bn[3] += b * wgt
    score = [bins[i][0] + 0.5 * (bins[i - 1][0] + bins[(i + 1) % 12][0]) for i in range(12)]
    best = max(range(12), key=score.__getitem__)
    wt = bins[best][0]
    if not px or sum(b[0] for b in bins) / len(px) < 0.012 or wt <= 0:    # grey / dull picture
        return dict(DEFAULT_PALETTE)
    hh, ss, vv = colorsys.rgb_to_hsv(bins[best][1] / wt / 255.0, bins[best][2] / wt / 255.0, bins[best][3] / wt / 255.0)

    def hsv(h_, s_, v_):
        return tuple(int(round(c * 255)) for c in colorsys.hsv_to_rgb(h_, s_, v_))
    tint = min(0.55, max(0.25, ss * 0.6))
    return dict(accent=hsv(hh, min(0.85, max(0.55, ss * 1.15)), max(0.85, min(1.0, vv * 1.2))),
                dark=hsv(hh, tint, 0.20), darker=hsv(hh, tint, 0.11), soft=hsv(hh, 0.16, 0.95))


def make_wallpaper_styles(pal):
    """(Re)build the 'wallpaper' designs of both styles from a palette."""
    acc, dark, darker, soft = pal["accent"], pal["dark"], pal["darker"], pal["soft"]
    d = copy.deepcopy(DSTYLES["midnight"])
    d.update(title="Wallpaper  |  والپیپر", date=rgb_hex(soft), accent=rgb_hex(acc),
             track=rgb_hex(_mix(darker, soft, 0.18)), hol="#ff7b6b")
    d["panel"] = dict(radius=18, top=dark, bottom=darker, gloss=0.08, border=[(acc, 1.1, 0.55)])
    DSTYLES["wallpaper"] = d
    a = copy.deepcopy(STYLES["midnight"])
    a.update(title="Wallpaper  |  والپیپر", date=rgb_hex(soft))
    a["face"] = dict(kind="radial", centre=dark, edge=darker)
    a["rim"] = [(acc, 1.3)]
    a["minute"]["color"] = tuple(int(v) for v in _mix(darker, soft, 0.55))
    a["hands"]["second"]["color"] = acc
    a["hands"]["hub"].update(color=acc, hole_color=dark)
    STYLES["wallpaper"] = a


def widest_holiday_name(font):
    names = set(SOLAR_HOLIDAYS.values()) | set(LUNAR_HOLIDAYS.values()) | set(EXTRA_HOLIDAYS.values())
    return max(font.measure(n) for n in names)


def draw_holiday_dot(buf, w, h, cx, cy, k):
    """Small red indicator light with a soft glow."""
    draw_disk(buf, w, h, cx, cy, 5.6 * k, (255, 72, 60), 0.22)
    draw_disk(buf, w, h, cx, cy, 3.4 * k, (255, 86, 72))
    draw_disk(buf, w, h, cx - 0.7 * k, cy - 0.9 * k, 1.2 * k, (255, 196, 188), 0.85)


_TO_LATIN = {**{0x06F0 + i: 0x30 + i for i in range(10)}, **{0x0660 + i: 0x30 + i for i in range(10)}}


def fa_num(n):
    """123 -> ۱۲۳"""
    return str(n).translate(_FA_DIGITS)


def fmt_clock(secs):
    """65 -> '01:05', 3700 -> '1:01:40'"""
    secs = int(secs)
    h, rem = divmod(secs, 3600)
    m, sec = divmod(rem, 60)
    return f"{h}:{m:02d}:{sec:02d}" if h else f"{m:02d}:{sec:02d}"


def dur_fa(secs):
    """1500 -> '۲۵ دقیقه', 5400 -> '۱ ساعت و ۳۰ دقیقه'"""
    secs = int(round(secs))
    h, rem = divmod(secs, 3600)
    m, sec = divmod(rem, 60)
    parts = []
    if h:
        parts.append(f"{fa_num(h)} ساعت")
    if m:
        parts.append(f"{fa_num(m)} دقیقه")
    if sec or not parts:
        parts.append(f"{fa_num(sec)} ثانیه")
    return " و ".join(parts)


def parse_duration(text):
    """'25' = minutes, '1:30' = 1 min 30 s, '1:00:00' = 1 hour, '90s', '5m', '2h' -> seconds (or None)."""
    t = text.strip().lower().translate(_TO_LATIN)
    try:
        if ":" in t:
            parts = [float(x) for x in t.split(":")]
            if len(parts) == 2:
                secs = parts[0] * 60 + parts[1]
            elif len(parts) == 3:
                secs = parts[0] * 3600 + parts[1] * 60 + parts[2]
            else:
                return None
        elif t.endswith("h"):
            secs = float(t[:-1]) * 3600
        elif t.endswith("m"):
            secs = float(t[:-1]) * 60
        elif t.endswith("s"):
            secs = float(t[:-1])
        else:
            secs = float(t) * 60
    except ValueError:
        return None
    return int(round(secs)) if 0 < secs <= 24 * 3600 else None


_CHIMES = {
    "done": [(880, 140), (1175, 140), (1568, 320)],   # time is up: rising
    "back": [(1568, 140), (1175, 140), (880, 320)],   # back to work: falling
    "eye": [(988, 120), (1319, 240)],                 # eye break: soft two-note
}


def play_chime(kind):
    """Short beeps on the default sound device, in a thread so the clock never waits."""
    if not TIMER_SOUND:
        return

    def run():
        try:
            import winsound
            for freq, ms in _CHIMES.get(kind, _CHIMES["done"]):
                winsound.Beep(freq, ms)
        except Exception:
            pass
    threading.Thread(target=run, daemon=True).start()


def fullscreen_app_active():
    """True while Windows says a full-screen app (video, game, slideshow) or presentation mode is on."""
    try:
        state = ctypes.c_int(0)
        if ctypes.windll.shell32.SHQueryUserNotificationState(ctypes.byref(state)) == 0:
            return state.value in (2, 3, 4)  # BUSY (full-screen app), D3D full screen, presentation mode
    except Exception:
        pass
    return False


def shift_pressed():
    try:
        return bool(ctypes.windll.user32.GetAsyncKeyState(0x10) & 0x8000)  # VK_SHIFT
    except Exception:
        return False


def hotkey_pressed(key):
    """True while Ctrl + Alt + <key> are all held down (works in any program)."""
    if not key:
        return False
    try:
        down = ctypes.windll.user32.GetAsyncKeyState
        return all(down(vk) & 0x8000 for vk in (0x11, 0x12, ord(key.upper())))  # Ctrl, Alt, key
    except Exception:
        return False


MODE_FILE = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")),
                         "TehranFloatingClock_mode.txt")


def load_state():
    """Everything remembered between runs, as a dict (defaults come from the settings above)."""
    st = dict(mode=START_MODE if START_MODE in ("digital", "analog") else "digital",
              design=START_DESIGN if START_DESIGN in STYLES else "midnight",
              ddesign=START_DIGITAL_DESIGN if START_DIGITAL_DESIGN in DSTYLES else "midnight",
              hide_fs=bool(HIDE_IN_FULLSCREEN), timer_sec=25 * 60, eye=False, holidays=bool(SHOW_HOLIDAYS),
              auto=bool(AUTO_DESIGN), startup_asked=False)
    try:
        with open(MODE_FILE, encoding="utf-8") as f:
            lines = [ln.strip() for ln in f.read().splitlines() if ln.strip()]
        if lines and lines[0] in ("digital", "analog"):
            st["mode"] = lines[0]
        for ln in lines[1:]:
            name, _, val = ln.partition("=")
            if name == "design" and val in STYLES:
                st["design"] = val
            elif name == "digital" and val in DSTYLES:
                st["ddesign"] = val
            elif name == "hide_fullscreen":
                st["hide_fs"] = val == "1"
            elif name == "timer_sec" and val.isdigit() and 0 < int(val) <= 24 * 3600:
                st["timer_sec"] = int(val)
            elif name == "eye":
                st["eye"] = val == "1"
            elif name == "holidays":
                st["holidays"] = val == "1"
            elif name == "auto":
                st["auto"] = val == "1"
            elif name == "startup_asked":
                st["startup_asked"] = val == "1"
    except Exception:
        pass
    return st


def save_state(st):
    try:
        with open(MODE_FILE, "w", encoding="utf-8") as f:
            f.write(f"{st['mode']}\ndesign={st['design']}\ndigital={st['ddesign']}\n"
                    f"hide_fullscreen={int(bool(st['hide_fs']))}\ntimer_sec={int(st['timer_sec'])}\n"
                    f"eye={int(bool(st['eye']))}\nholidays={int(bool(st['holidays']))}\n"
                    f"auto={int(bool(st['auto']))}\nstartup_asked={int(bool(st['startup_asked']))}\n")
    except Exception:
        pass


# ------------------------- settings made in the Settings window -------------------------
SETTINGS_FILE = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "TehranFloatingClock_settings.json")
SETTING_SPECS = {                     # name: (kind, lowest, highest) - what the Settings window may change
    "ALPHA": ("float", 0.3, 1.0), "ANALOG_SIZE": ("int", 110, 340), "SHOW_SECONDS": ("bool",),
    "SMOOTH_SECOND_HAND": ("bool",), "FLIP_ANIMATION": ("bool",), "PERSIAN_DIGITS": ("bool",),
    "FLEE_ON_HOVER": ("bool",), "TRAY_ICON": ("bool",), "TIMER_SOUND": ("bool",),
    "TOAST_SECONDS": ("int", 3, 120), "SESSION_DATE_PEEK": ("bool",),
    "POMODORO_WORK": ("int", 1, 240), "POMODORO_SHORT": ("int", 1, 120), "POMODORO_LONG": ("int", 1, 240),
    "POMODORO_ROUNDS": ("int", 1, 12), "EYE_BREAK_MINUTES": ("int", 1, 240), "EYE_BREAK_SECONDS": ("int", 5, 300),
    "WORLD_CLOCKS": ("list",), "WORLD_PEEK": ("bool",),
}


SETTING_DEFAULTS = {n: (list(globals()[n]) if isinstance(globals()[n], list) else globals()[n]) for n in SETTING_SPECS}


def _coerce(name, val):
    kind = SETTING_SPECS[name][0]
    if kind == "bool":
        return bool(val)
    if kind == "int":
        return max(SETTING_SPECS[name][1], min(SETTING_SPECS[name][2], int(val)))
    if kind == "float":
        return max(SETTING_SPECS[name][1], min(SETTING_SPECS[name][2], float(val)))
    return [str(x) for x in val if str(x) in CITIES][:8]          # "list": the cities of the world clock


def _read_overrides():
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def load_overrides():
    """Apply the values saved by the Settings window on top of the ones written in this file."""
    for name, val in _read_overrides().items():
        if name in SETTING_SPECS:
            try:
                globals()[name] = _coerce(name, val)
            except Exception:
                pass


def set_override(name, val):
    """Change a setting now and remember it for the next start. Returns the value actually used."""
    val = _coerce(name, val)
    globals()[name] = val
    data = _read_overrides()
    data[name] = val
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    except Exception:
        log_exc("saving settings")
    return val


def reset_overrides():
    """Forget everything the Settings window changed: back to the values written in this file."""
    try:
        os.remove(SETTINGS_FILE)
    except Exception:
        pass
    for n, v in SETTING_DEFAULTS.items():
        globals()[n] = list(v) if isinstance(v, list) else v


# ------------------------- world clock -------------------------
# key: (name shown, UTC offset in minutes in winter / standard time, daylight-saving rule)
CITIES = {
    "tehran": ("تهران", 210, None), "dubai": ("دبی", 240, None), "doha": ("دوحه", 180, None),
    "riyadh": ("ریاض", 180, None), "baghdad": ("بغداد", 180, None), "istanbul": ("استانبول", 180, None),
    "baku": ("باکو", 240, None), "tbilisi": ("تفلیس", 240, None), "yerevan": ("ایروان", 240, None),
    "moscow": ("مسکو", 180, None), "kabul": ("کابل", 270, None), "karachi": ("کراچی", 300, None),
    "tashkent": ("تاشکند", 300, None), "delhi": ("دهلی", 330, None), "dhaka": ("داکا", 360, None),
    "bangkok": ("بانکوک", 420, None), "beijing": ("پکن", 480, None), "singapore": ("سنگاپور", 480, None),
    "tokyo": ("توکیو", 540, None), "seoul": ("سئول", 540, None),
    "sydney": ("سیدنی", 600, "au"), "auckland": ("اوکلند", 720, "nz"),
    "london": ("لندن", 0, "eu"), "paris": ("پاریس", 60, "eu"), "berlin": ("برلین", 60, "eu"),
    "rome": ("رم", 60, "eu"), "madrid": ("مادرید", 60, "eu"), "amsterdam": ("آمستردام", 60, "eu"),
    "athens": ("آتن", 120, "eu"), "kyiv": ("کیف", 120, "eu"),
    "new_york": ("نیویورک", -300, "us"), "toronto": ("تورنتو", -300, "us"), "chicago": ("شیکاگو", -360, "us"),
    "denver": ("دنور", -420, "us"), "los_angeles": ("لس‌آنجلس", -480, "us"),
    "mexico_city": ("مکزیکوسیتی", -360, None), "sao_paulo": ("سائوپائولو", -180, None),
    "buenos_aires": ("بوئنوس‌آیرس", -180, None), "utc": ("UTC", 0, None),
}


def _sunday(y, m, n):
    """Day of the month of the n-th Sunday (n = -1: the last Sunday)."""
    if n > 0:
        return 1 + (6 - datetime(y, m, 1).weekday()) % 7 + 7 * (n - 1)
    last = datetime(y + (m == 12), m % 12 + 1, 1).toordinal() - 1
    return datetime.fromordinal(last - (datetime.fromordinal(last).weekday() + 1) % 7).day


def _dst_active(rule, std, utc):
    """Is daylight-saving time on at the UTC moment `utc` (a naive datetime) under this rule?"""
    y, off = utc.year, timedelta(minutes=std)
    if rule == "eu":                      # last Sunday of March .. last Sunday of October, 01:00 UTC
        return datetime(y, 3, _sunday(y, 3, -1), 1) <= utc < datetime(y, 10, _sunday(y, 10, -1), 1)
    if rule == "us":                      # 2nd Sunday of March 02:00 .. 1st Sunday of November 02:00 (local)
        return (datetime(y, 3, _sunday(y, 3, 2), 2) - off <= utc < datetime(y, 11, _sunday(y, 11, 1), 1) - off)
    if rule == "au":                      # 1st Sunday of October .. 1st Sunday of April (southern summer)
        return utc < datetime(y, 4, _sunday(y, 4, 1), 2) - off or utc >= datetime(y, 10, _sunday(y, 10, 1), 2) - off
    if rule == "nz":                      # last Sunday of September .. 1st Sunday of April
        return utc < datetime(y, 4, _sunday(y, 4, 1), 2) - off or utc >= datetime(y, 9, _sunday(y, 9, -1), 2) - off
    return False


def city_time(key, now):
    """Local time (a naive datetime) in the city `key` at the moment `now` (a Tehran-time datetime)."""
    _, std, rule = CITIES[key]
    utc = now.replace(tzinfo=None) - (now.utcoffset() or timedelta(minutes=210))
    return utc + timedelta(minutes=std + (60 if rule and _dst_active(rule, std, utc) else 0))


def world_lines(now):
    """['دبی 12:45', ...] for the cities of the world clock."""
    return [f"{CITIES[k][0]} {city_time(k, now):%H:%M}" for k in WORLD_CLOCKS if k in CITIES]


class _POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_int32), ("y", ctypes.c_int32)]


class _MSG(ctypes.Structure):
    _fields_ = [("hwnd", ctypes.c_void_p), ("message", ctypes.c_uint32), ("wParam", ctypes.c_size_t),
                ("lParam", ctypes.c_ssize_t), ("time", ctypes.c_uint32), ("pt", _POINT)]


class _NID(ctypes.Structure):                       # NOTIFYICONDATAW (976 bytes on 64-bit Windows)
    _fields_ = [("cbSize", ctypes.c_uint32), ("hWnd", ctypes.c_void_p), ("uID", ctypes.c_uint32),
                ("uFlags", ctypes.c_uint32), ("uCallbackMessage", ctypes.c_uint32), ("hIcon", ctypes.c_void_p),
                ("szTip", ctypes.c_wchar * 128), ("dwState", ctypes.c_uint32), ("dwStateMask", ctypes.c_uint32),
                ("szInfo", ctypes.c_wchar * 256), ("uVersion", ctypes.c_uint32), ("szInfoTitle", ctypes.c_wchar * 64),
                ("dwInfoFlags", ctypes.c_uint32), ("guid", ctypes.c_ubyte * 16), ("hBalloonIcon", ctypes.c_void_p)]


class TrayIcon:
    """An icon in the notification area (next to the Windows clock).  It runs its own small message loop
    in a thread; what the user picks in its menu arrives in self.queue as the number of the menu item."""
    WM_TRAY = 0x0400 + 20

    def __init__(self, tooltip, icon_path, items):
        self.tooltip, self.icon_path, self.items = tooltip, icon_path, items   # items: (number, text) or None
        self.queue = queue.Queue()
        self.hwnd = None
        self.events = []                         # what happened, for the diagnostics
        self.ready = threading.Event()           # set when the icon was added (or failed)
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        try:
            if self.hwnd:
                ctypes.windll.user32.PostMessageW(self.hwnd, 0x0010, 0, 0)       # WM_CLOSE: removes the icon
        except Exception:
            pass

    def _run(self):
        try:
            u32, k32, sh = ctypes.windll.user32, ctypes.windll.kernel32, ctypes.windll.shell32
            vp, u32t, i32, wstr = ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int32, ctypes.c_wchar_p
            WNDPROC = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, vp, u32t, ctypes.c_size_t, ctypes.c_ssize_t)

            class WNDCLASS(ctypes.Structure):
                _fields_ = [("style", u32t), ("lpfnWndProc", WNDPROC), ("cbClsExtra", i32), ("cbWndExtra", i32),
                            ("hInstance", vp), ("hIcon", vp), ("hCursor", vp), ("hbrBackground", vp),
                            ("lpszMenuName", wstr), ("lpszClassName", wstr)]
            u32.DefWindowProcW.argtypes = [vp, u32t, ctypes.c_size_t, ctypes.c_ssize_t]
            u32.DefWindowProcW.restype = ctypes.c_ssize_t
            u32.RegisterClassW.argtypes = [ctypes.POINTER(WNDCLASS)]
            u32.CreateWindowExW.argtypes = [u32t, wstr, wstr, u32t, i32, i32, i32, i32, vp, vp, vp, vp]
            u32.CreateWindowExW.restype = vp
            u32.GetMessageW.argtypes = [ctypes.POINTER(_MSG), vp, u32t, u32t]
            u32.TranslateMessage.argtypes = [ctypes.POINTER(_MSG)]
            u32.DispatchMessageW.argtypes = [ctypes.POINTER(_MSG)]
            u32.PostMessageW.argtypes = [vp, u32t, ctypes.c_size_t, ctypes.c_ssize_t]
            u32.PostQuitMessage.argtypes = [i32]
            u32.RegisterWindowMessageW.argtypes = [wstr]
            u32.LoadImageW.argtypes = [vp, wstr, u32t, i32, i32, u32t]
            u32.LoadImageW.restype = vp
            u32.LoadIconW.argtypes = [vp, vp]
            u32.LoadIconW.restype = vp
            u32.CreatePopupMenu.restype = vp
            u32.AppendMenuW.argtypes = [vp, u32t, ctypes.c_size_t, wstr]
            u32.TrackPopupMenu.argtypes = [vp, u32t, i32, i32, i32, vp, vp]
            u32.DestroyMenu.argtypes = [vp]
            u32.GetCursorPos.argtypes = [ctypes.POINTER(_POINT)]
            u32.SetForegroundWindow.argtypes = [vp]
            k32.GetModuleHandleW.argtypes = [wstr]
            k32.GetModuleHandleW.restype = vp
            sh.Shell_NotifyIconW.argtypes = [u32t, ctypes.POINTER(_NID)]

            nid = _NID()
            created = u32.RegisterWindowMessageW("TaskbarCreated")       # Explorer restarted: put the icon back

            def show_menu(hwnd):
                menu = u32.CreatePopupMenu()
                for it in self.items:
                    if it is None:
                        u32.AppendMenuW(menu, 0x800, 0, None)            # separator
                    else:
                        u32.AppendMenuW(menu, 0, it[0], it[1])
                pt = _POINT()
                u32.GetCursorPos(ctypes.byref(pt))
                u32.SetForegroundWindow(hwnd)                            # lets the menu close when you click away
                cmd = u32.TrackPopupMenu(menu, 0x100 | 0x2 | 0x20, pt.x, pt.y, 0, hwnd, None)   # RETURNCMD
                u32.PostMessageW(hwnd, 0, 0, 0)
                u32.DestroyMenu(menu)
                if cmd:
                    self.queue.put(int(cmd))

            def wndproc(hwnd, msg, wparam, lparam):
                try:
                    if msg == self.WM_TRAY:
                        if lparam in (0x202, 0x205):                     # left or right button released
                            show_menu(hwnd)
                        return 0
                    if msg == created:
                        sh.Shell_NotifyIconW(0, ctypes.byref(nid))
                        return 0
                    if msg == 0x0002:                                    # WM_DESTROY
                        sh.Shell_NotifyIconW(2, ctypes.byref(nid))
                        u32.PostQuitMessage(0)
                        return 0
                except Exception:
                    pass
                return u32.DefWindowProcW(hwnd, msg, wparam, lparam)

            proc = WNDPROC(wndproc)                                      # keep a reference: Windows calls it later
            hinst = k32.GetModuleHandleW(None)
            wc = WNDCLASS()
            wc.lpfnWndProc, wc.hInstance, wc.lpszClassName = proc, hinst, "TehranFloatingClockTray"
            atom = u32.RegisterClassW(ctypes.byref(wc))
            self.events.append(f"window class registered ({'ok' if atom else 'failed'})")
            self.hwnd = u32.CreateWindowExW(0, "TehranFloatingClockTray", "Floating Clock", 0, 0, 0, 0, 0,
                                            None, None, hinst, None)
            self.events.append(f"message window {'created' if self.hwnd else 'NOT created'}")
            icon = None
            if self.icon_path and os.path.exists(self.icon_path):
                icon = u32.LoadImageW(None, self.icon_path, 1, 16, 16, 0x10)         # IMAGE_ICON, from file
            self.events.append(f"icon file {'loaded' if icon else 'not loaded'} ({self.icon_path or 'no file found'})")
            if not icon:
                icon = u32.LoadIconW(None, ctypes.c_void_p(32512))                   # the stock application icon
            nid.cbSize, nid.hWnd, nid.uID, nid.uFlags = ctypes.sizeof(nid), self.hwnd, 1, 1 | 2 | 4
            nid.uCallbackMessage, nid.hIcon, nid.szTip = self.WM_TRAY, icon, self.tooltip[:127]
            added = sh.Shell_NotifyIconW(0, ctypes.byref(nid))                       # NIM_ADD
            self.events.append(f"icon added to the notification area: {'yes' if added else 'NO (Shell_NotifyIconW returned 0)'}")
            if not added:
                log("tray: Shell_NotifyIconW(NIM_ADD) returned 0")
            self.ready.set()
            msg = _MSG()
            while u32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
                u32.TranslateMessage(ctypes.byref(msg))
                u32.DispatchMessageW(ctypes.byref(msg))
        except Exception as e:                                                       # no tray icon, the clock still works
            self.events.append(f"FAILED: {type(e).__name__}: {e}")
            log_exc("tray icon")
        finally:
            self.ready.set()


def work_area(root):
    """Usable screen area (excludes the taskbar)."""
    try:
        rect = ctypes.wintypes.RECT()
        ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0)
        return rect.left, rect.top, rect.right, rect.bottom
    except Exception:
        return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight()


def round_rect(canvas, x1, y1, x2, y2, r, **kw):
    pts = [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
           x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2, x2 - r, y2, x2 - r, y2,
           x1 + r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y2 - r, x1, y1 + r,
           x1, y1 + r, x1, y1]
    return canvas.create_polygon(pts, smooth=True, **kw)


# ------------------------- anti-aliased drawing (pure Python, no extra libraries) -------------------------
def hex_rgb(h):
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def polar(cx, cy, radius, deg):
    """Point `radius` away from (cx, cy), `deg` degrees clockwise from 12 o'clock."""
    a = math.radians(deg)
    return cx + radius * math.sin(a), cy - radius * math.cos(a)


def rgb_hex(c):
    return "#%02x%02x%02x" % (int(c[0]), int(c[1]), int(c[2]))


def _mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _put(buf, i, col, a):
    """Blend colour `col` over the RGB pixel at byte offset i, with opacity a (0..1)."""
    if a >= 0.999:
        buf[i], buf[i + 1], buf[i + 2] = int(col[0] + 0.5), int(col[1] + 0.5), int(col[2] + 0.5)
    elif a > 0.001:
        b = 1.0 - a
        buf[i] = int(buf[i] * b + col[0] * a + 0.5)
        buf[i + 1] = int(buf[i + 1] * b + col[1] * a + 0.5)
        buf[i + 2] = int(buf[i + 2] * b + col[2] * a + 0.5)


def draw_disk(buf, w, h, cx, cy, r, col, alpha=1.0):
    for y in range(max(0, int(cy - r - 1)), min(h, int(cy + r + 2))):
        dy = y + 0.5 - cy
        for x in range(max(0, int(cx - r - 1)), min(w, int(cx + r + 2))):
            dx = x + 0.5 - cx
            cov = r + 0.5 - math.sqrt(dx * dx + dy * dy)  # 1 px soft edge = anti-aliasing
            if cov > 0.0:
                _put(buf, (y * w + x) * 3, col, alpha * (cov if cov < 1.0 else 1.0))


def draw_ring(buf, w, h, cx, cy, r, hw, col, alpha=1.0):
    """A thin circle line: centre radius r, half-thickness hw."""
    ro, ri = r + hw + 1.0, r - hw - 1.0
    for y in range(max(0, int(cy - ro - 1)), min(h, int(cy + ro + 2))):
        dy = y + 0.5 - cy
        if abs(dy) > ro:
            continue
        ho = math.sqrt(ro * ro - dy * dy)
        spans = [(cx - ho, cx + ho)]
        if ri > 0 and abs(dy) < ri:
            hi_ = math.sqrt(ri * ri - dy * dy)
            spans = [(cx - ho, cx - hi_), (cx + hi_, cx + ho)]
        for lo, hi in spans:
            for x in range(max(0, int(lo) - 1), min(w, int(hi) + 2)):
                dx = x + 0.5 - cx
                cov = hw + 0.5 - abs(math.sqrt(dx * dx + dy * dy) - r)
                if cov > 0.0:
                    _put(buf, (y * w + x) * 3, col, alpha * (cov if cov < 1.0 else 1.0))


def draw_capsule(buf, w, h, x1, y1, x2, y2, hw, col, alpha=1.0):
    """A line from (x1,y1) to (x2,y2) with round ends and half-width hw, anti-aliased.
    Only the few pixels around the line are visited (row by row), so it is fast."""
    dx, dy = x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    if L2 < 1e-6:
        draw_disk(buf, w, h, x1, y1, hw, col, alpha)
        return
    L = math.sqrt(L2)
    ux, uy = dx / L, dy / L
    ro = hw + 1.0
    eps = 1e-9
    for y in range(max(0, int(math.floor(min(y1, y2) - ro))),
                   min(h - 1, int(math.ceil(max(y1, y2) + ro))) + 1):
        py = y + 0.5
        ry = py - y1
        lo, hi = 1e18, -1e18
        a_lo, a_hi, ok = -1e18, 1e18, True      # the straight part: 0 <= s <= L and |t| <= ro
        if abs(ux) > eps:
            xa, xb = x1 - uy * ry / ux, x1 + (L - uy * ry) / ux
            a_lo, a_hi = max(a_lo, min(xa, xb)), min(a_hi, max(xa, xb))
        elif not (0.0 <= uy * ry <= L):
            ok = False
        if abs(uy) > eps:
            xa, xb = x1 + (ux * ry - ro) / uy, x1 + (ux * ry + ro) / uy
            a_lo, a_hi = max(a_lo, min(xa, xb)), min(a_hi, max(xa, xb))
        elif abs(ux * ry) > ro:
            ok = False
        if ok and a_lo <= a_hi:
            lo, hi = a_lo, a_hi
        for ex, ey in ((x1, y1), (x2, y2)):     # the two round ends
            d_y = py - ey
            if abs(d_y) <= ro:
                half = math.sqrt(ro * ro - d_y * d_y)
                lo, hi = min(lo, ex - half), max(hi, ex + half)
        if lo > hi:
            continue
        row = y * w
        for x in range(max(0, int(math.floor(lo))), min(w - 1, int(math.ceil(hi))) + 1):
            px = x + 0.5
            t = ((px - x1) * dx + (py - y1) * dy) / L2
            t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
            qx, qy = px - (x1 + t * dx), py - (y1 + t * dy)
            cov = hw + 0.5 - math.sqrt(qx * qx + qy * qy)
            if cov > 0.0:
                _put(buf, (row + x) * 3, col, alpha * (cov if cov < 1.0 else 1.0))


def draw_poly(buf, w, h, pts, col, alpha=1.0):
    """A filled convex polygon (bars, kite-shaped hands), anti-aliased."""
    n = len(pts)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    edges = []                                   # (a, b, c): a*x + b*y - c = distance outside the edge
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        ex, ey = x2 - x1, y2 - y1
        ln = math.hypot(ex, ey)
        if ln < 1e-9:
            continue
        a, b = ey / ln, -ex / ln
        c = a * x1 + b * y1
        if a * mx + b * my - c > 0:
            a, b, c = -a, -b, -c
        edges.append((a, b, c))
    ys = [p[1] for p in pts]
    for y in range(max(0, int(math.floor(min(ys) - 1))), min(h - 1, int(math.ceil(max(ys) + 1))) + 1):
        py = y + 0.5
        lo, hi = -1e18, 1e18
        for a, b, c in edges:                    # row span = every edge pushed 1 px outwards
            rhs = c + 1.0 - b * py
            if abs(a) > 1e-9:
                xv = rhs / a
                if a > 0:
                    hi = min(hi, xv)
                else:
                    lo = max(lo, xv)
            elif rhs < 0:
                lo, hi = 1.0, 0.0
                break
        if lo > hi:
            continue
        row = y * w
        for x in range(max(0, int(math.floor(lo))), min(w - 1, int(math.ceil(hi))) + 1):
            px = x + 0.5
            sd = max(a * px + b * py - c for a, b, c in edges)
            cov = 0.5 - sd
            if cov > 0.0:
                _put(buf, (row + x) * 3, col, alpha * (cov if cov < 1.0 else 1.0))


def draw_bar(buf, w, h, x1, y1, x2, y2, hw, col, alpha=1.0):
    """Like draw_capsule but with square ends."""
    L = math.hypot(x2 - x1, y2 - y1)
    if L < 1e-6:
        return
    nx, ny = -(y2 - y1) / L * hw, (x2 - x1) / L * hw
    draw_poly(buf, w, h, [(x1 + nx, y1 + ny), (x2 + nx, y2 + ny), (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)],
              col, alpha)


_RING_CACHE = {}


def draw_progress_ring(buf, d, k, R, r_frac, frac, col, track, track_alpha):
    """Thin ring just inside the rim: a faint full circle plus an arc (clockwise from 12 o'clock)
    covering `frac` of it - used for the timer / Pomodoro countdown."""
    c = d / 2.0
    r, hw = r_frac * R, 1.0 * k
    key = (d, round(r * 100), round(hw * 100))
    if key not in _RING_CACHE:                    # pixel list of the ring, computed once per size
        px = []
        ro = r + hw + 1.0
        for y in range(max(0, int(c - ro - 1)), min(d, int(c + ro + 2))):
            for x in range(max(0, int(c - ro - 1)), min(d, int(c + ro + 2))):
                dx, dy = x + 0.5 - c, y + 0.5 - c
                cov = hw + 0.5 - abs(math.sqrt(dx * dx + dy * dy) - r)
                if cov > 0.0:
                    px.append(((y * d + x) * 3, math.degrees(math.atan2(dx, -dy)) % 360.0, min(cov, 1.0)))
        _RING_CACHE[key] = px
    span = 361.0 if frac >= 0.9999 else 360.0 * frac
    rr = r * 0.0174533
    for i, ang, cov in _RING_CACHE[key]:
        _put(buf, i, track, track_alpha * cov)
        e = (span - ang) * rr + 0.5               # soft end of the arc
        if e > 0.0:
            _put(buf, i, col, cov * (1.0 if e > 1.0 else e))


def draw_roman(buf, w, h, cx, cy, text, hgt, hw, col):
    """Upright Roman numerals (I, V, X) built from strokes: thick and thin strokes, small serifs."""
    thick, thin = hw, hw * 0.48
    wid = {"I": 0.0, "V": 0.62 * hgt, "X": 0.66 * hgt}
    gap = 0.36 * hgt
    serif = 0.14 * hgt
    total = sum(wid[ch] for ch in text) + gap * (len(text) - 1)
    x = cx - total / 2.0
    top, bot = cy - hgt / 2.0, cy + hgt / 2.0

    def stroke(xa, ya, xb, yb, wd, caps=()):
        draw_capsule(buf, w, h, xa, ya, xb, yb, wd, col)
        for (sx, sy) in caps:                   # a small horizontal serif at a stroke end
            draw_capsule(buf, w, h, sx - serif, sy, sx + serif, sy, thin * 0.9, col)

    for ch in text:
        if ch == "I":
            stroke(x, top, x, bot, thick, [(x, top), (x, bot)])
        elif ch == "V":
            stroke(x, top, x + wid[ch] / 2, bot, thick, [(x, top)])
            stroke(x + wid[ch], top, x + wid[ch] / 2, bot, thin, [(x + wid[ch], top)])
        else:
            stroke(x, top, x + wid[ch], bot, thick, [(x, top), (x + wid[ch], bot)])
            stroke(x + wid[ch], top, x, bot, thin, [(x + wid[ch], top), (x, bot)])
        x += wid[ch] + gap


# ---- the designs ----------------------------------------------------------------------------------
# Distances are fractions of the dial radius; "px" values are for 100% display scaling (scaled
# automatically).  Colours are (r, g, b).  Add your own design by copying one of these entries.
_ROMAN = ["XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
_WHITE, _SUB, _ACC = hex_rgb(TIME_COLOR), hex_rgb(SUB_COLOR), hex_rgb(ACCENT)

STYLES = {
    "midnight": dict(
        title="Midnight  |  نیمه‌شب", date="#7f8aa3",
        face=dict(kind="radial", centre=(25, 29, 39), edge=(19, 22, 29)),
        rim=[(hex_rgb(BORDER), 1.2)],
        minute=dict(r1=0.875, r2=0.925, hw=0.55, color=_SUB, alpha=0.9),
        hour=dict(kind="bar", r1=0.795, r2=0.925, hw=1.4, q=(0.745, 0.925, 1.9), color=_WHITE),
        hands=dict(
            hour=dict(shape="capsule", tail=-0.12, tip=0.48, hw=2.7, color=_WHITE),
            minute=dict(shape="capsule", tail=-0.14, tip=0.73, hw=1.9, color=_WHITE),
            second=dict(shape="capsule", tail=-0.20, tip=0.86, hw=0.85, color=_ACC, weight=(-0.20, -0.07, 1.8)),
            hub=dict(r=4.6, color=_ACC, hole=1.7, hole_color=(25, 29, 39)), shadow=0.30),
    ),
    "swiss": dict(          # the Swiss railway clock: white dial, black bars, red lollipop second hand
        title="Swiss  |  ریلی", date="#555a63",
        face=dict(kind="radial", centre=(253, 253, 251), edge=(233, 233, 229)),
        rim=[((52, 56, 64), 1.0), ((196, 199, 204), 2.2)],
        minute=dict(r1=0.885, r2=0.95, hw=0.62, color=(24, 24, 27), square=True),
        hour=dict(kind="bar", square=True, r1=0.775, r2=0.95, hw=2.5, color=(20, 20, 23)),
        hands=dict(
            hour=dict(shape="bar", tail=-0.17, tip=0.50, hw=3.7, color=(20, 20, 23)),
            minute=dict(shape="bar", tail=-0.17, tip=0.78, hw=2.7, color=(20, 20, 23)),
            second=dict(shape="bar", tail=-0.24, tip=0.66, hw=0.95, color=(226, 32, 28), disc=(0.745, 6.6, (226, 32, 28))),
            hub=dict(r=4.2, color=(226, 32, 28)), shadow=0.17),
    ),
    "royal": dict(          # deep blue sunburst dial, gold hands
        title="Royal  |  سلطنتی", date="#c9d2e6",
        face=dict(kind="sunburst", centre=(40, 82, 150), edge=(7, 15, 38), rays=72, amp=0.05, broad=0.16, phase=0.9),
        rim=[((218, 182, 96), 1.7), ((60, 44, 16), 0.9)],
        minute=dict(r1=0.895, r2=0.935, hw=0.45, color=(214, 222, 238), alpha=0.85),
        hour=dict(kind="bar", r1=0.765, r2=0.93, hw=1.75, q=(0.74, 0.93, 2.35), color=(228, 234, 244), frame=(6, 14, 34)),
        hands=dict(
            hour=dict(shape="kite", tail=-0.14, tip=0.50, hw=5.0, shoulder=0.44, color=(230, 193, 110),
                      inlay=dict(color=(24, 48, 94), scale=0.52, shorten=0.08)),
            minute=dict(shape="kite", tail=-0.16, tip=0.79, hw=3.9, shoulder=0.44, color=(230, 193, 110),
                        inlay=dict(color=(24, 48, 94), scale=0.52, shorten=0.08)),
            second=dict(shape="capsule", tail=-0.20, tip=0.87, hw=0.8, color=(246, 220, 150), weight=(-0.20, -0.07, 1.7)),
            hub=dict(r=4.9, color=(230, 193, 110), hole=1.8, hole_color=(22, 44, 88)), shadow=0.42),
    ),
    "emerald": dict(        # green turned dial, champagne-gold dots and baton hands
        title="Emerald  |  زمرد", date="#cfe6dc",
        face=dict(kind="rings", centre=(18, 84, 66), edge=(4, 26, 20), pitch=3.6, amp=0.045),
        rim=[((226, 200, 140), 1.6), ((36, 30, 12), 0.9)],
        rings=[(0.745, 0.42, (226, 200, 140), 0.55)],
        minute=dict(r1=0.885, r2=0.925, hw=0.45, color=(226, 200, 140), alpha=0.85),
        hour=dict(kind="dot", r=0.835, rd=2.3, rq=3.5, color=(240, 220, 160), frame=(5, 30, 22)),
        hands=dict(
            hour=dict(shape="capsule", tail=-0.12, tip=0.46, hw=3.1, color=(232, 206, 146),
                      inlay=dict(color=(250, 245, 224), scale=0.5, shorten=0.06)),
            minute=dict(shape="capsule", tail=-0.14, tip=0.72, hw=2.5, color=(232, 206, 146),
                        inlay=dict(color=(250, 245, 224), scale=0.5, shorten=0.06)),
            second=dict(shape="capsule", tail=-0.20, tip=0.86, hw=0.75, color=(250, 244, 220), weight=(-0.20, -0.06, 1.7)),
            hub=dict(r=4.6, color=(232, 206, 146), hole=1.7, hole_color=(8, 40, 30)), shadow=0.38),
    ),
    "diver": dict(          # black dial, steel bezel with minute scale, luminous markers
        title="Diver  |  غواص", date="#b9c3d6",
        face=dict(kind="radial", centre=(15, 17, 22), edge=(5, 6, 9)),
        rim=[((176, 183, 196), 1.5), ((62, 66, 76), 1.0)],
        bezel=dict(r=0.80, inner=(46, 50, 60), outer=(24, 26, 33)),
        rings=[(0.80, 0.55, (140, 148, 162), 0.9)],
        hour=dict(kind="pill", r1=0.575, r2=0.745, hw=2.7, q=(0.575, 0.745, 3.3), color=(196, 244, 210),
                  frame=(176, 183, 196), double12=True),
        hands=dict(
            hour=dict(shape="kite", tail=-0.13, tip=0.46, hw=5.9, shoulder=0.46, color=(184, 192, 206),
                      inlay=dict(color=(196, 244, 210), scale=0.58, shorten=0.08)),
            minute=dict(shape="kite", tail=-0.15, tip=0.71, hw=4.6, shoulder=0.46, color=(184, 192, 206),
                        inlay=dict(color=(196, 244, 210), scale=0.58, shorten=0.08)),
            second=dict(shape="capsule", tail=-0.22, tip=0.78, hw=0.8, color=(255, 122, 40), disc=(-0.15, 3.3, (255, 122, 40))),
            hub=dict(r=4.4, color=(184, 192, 206), hole=1.6, hole_color=(10, 11, 14)), shadow=0.5),
    ),
    "classic": dict(        # cream dial, Roman numerals, railway minute track, black spade hands
        title="Classic  |  کلاسیک", date="#5a5040",
        face=dict(kind="radial", centre=(246, 240, 224), edge=(226, 217, 192)),
        rim=[((112, 90, 44), 1.4), ((196, 176, 128), 1.8)],
        rings=[(0.935, 0.5, (38, 32, 24), 1.0), (0.865, 0.5, (38, 32, 24), 1.0)],
        minute=dict(r1=0.867, r2=0.933, hw=0.42, color=(38, 32, 24)),
        hour=dict(kind="roman", r=0.665, h=0.150, hw=0.95, color=(30, 26, 22)),
        hands=dict(
            hour=dict(shape="kite", tail=-0.13, tip=0.47, hw=4.2, shoulder=0.36, color=(28, 25, 24)),
            minute=dict(shape="kite", tail=-0.15, tip=0.74, hw=3.1, shoulder=0.38, color=(28, 25, 24)),
            second=dict(shape="capsule", tail=-0.20, tip=0.86, hw=0.7, color=(188, 38, 30), weight=(-0.20, -0.06, 1.6)),
            hub=dict(r=4.2, color=(28, 25, 24), hole=1.9, hole_color=(188, 38, 30)), shadow=0.22),
    ),
}
STYLE_ORDER = ["midnight", "swiss", "royal", "emerald", "diver", "classic"]
STYLES["diver"]["ring_r"] = 0.775          # the countdown ring sits inside the bezel on this one


def render_face(d, k, st):
    """The static part of the round clock (dial, rim, markers) as a d x d RGB buffer.
    Everything outside the circle is exactly KEY, so the window stays transparent there."""
    key = hex_rgb(KEY)
    buf = bytearray(bytes(key) * (d * d))
    c = d / 2.0
    r0 = c - 1.0
    fc = st["face"]
    kind, centre, edge = fc["kind"], fc["centre"], fc["edge"]
    rim = [(col, wd * k) for col, wd in st["rim"]]
    bez = st.get("bezel")
    bez_r = bez["r"] * r0 if bez else 0.0
    for y in range(d):
        py = y + 0.5 - c
        if abs(py) > r0 + 1.0:
            continue
        half = math.sqrt((r0 + 1.0) ** 2 - py * py)
        for x in range(max(0, int(c - half - 1)), min(d, int(c + half + 2))):
            px = x + 0.5 - c
            dist = math.sqrt(px * px + py * py)
            cov = r0 + 0.5 - dist
            if cov <= 0.0:
                continue
            cov = 1.0 if cov > 1.0 else cov
            t = min(dist / r0, 1.0)
            if kind == "sunburst":
                base = _mix(centre, edge, t ** 1.3)
                ang = math.atan2(py, px)
                f = 1.0 + fc["broad"] * math.cos(2.0 * (ang - fc["phase"])) \
                    + fc["amp"] * math.cos(fc["rays"] * ang) * min(1.0, t * 3.0)
                rgb = (min(255.0, base[0] * f), min(255.0, base[1] * f), min(255.0, base[2] * f))
            elif kind == "rings":
                base = _mix(centre, edge, t * t)
                f = 1.0 + fc["amp"] * math.cos(6.283185307 * dist / (fc["pitch"] * k))
                rgb = (min(255.0, base[0] * f), min(255.0, base[1] * f), min(255.0, base[2] * f))
            else:
                rgb = _mix(centre, edge, t * t)
            if bez:
                e = dist - bez_r + 0.5
                if e > 0.0:
                    bt = (dist - bez_r) / (r0 - bez_r)
                    bc = _mix(bez["inner"], bez["outer"], 0.0 if bt < 0.0 else (1.0 if bt > 1.0 else bt))
                    rgb = _mix(rgb, bc, 1.0 if e > 1.0 else e)
            u = r0 - dist                                   # distance in from the edge: the rim layers
            acc = 0.0
            for col, wd in reversed(rim):
                acc += wd
            acc_out = 0.0
            layers = []
            for col, wd in rim:
                acc_out += wd
                layers.append((col, acc_out))
            for col, bound in reversed(layers):             # innermost layer first, outermost on top
                m = bound - u + 0.5
                if m > 0.0:
                    rgb = _mix(rgb, col, 1.0 if m > 1.0 else m)
            i = (y * d + x) * 3
            buf[i] = int(rgb[0] * cov + key[0] * (1.0 - cov) + 0.5)
            buf[i + 1] = int(rgb[1] * cov + key[1] * (1.0 - cov) + 0.5)
            buf[i + 2] = int(rgb[2] * cov + key[2] * (1.0 - cov) + 0.5)

    for rf, hw, col, alpha in st.get("rings", []):          # fine circle lines (railway track, bezel edge ...)
        draw_ring(buf, d, d, c, c, rf * r0, hw * k, col, alpha)

    def seg(r1, r2, deg, hw, col, alpha=1.0, square=False):
        x1, y1 = polar(c, c, r0 * r1, deg)
        x2, y2 = polar(c, c, r0 * r2, deg)
        (draw_bar if square else draw_capsule)(buf, d, d, x1, y1, x2, y2, hw, col, alpha)

    if bez:                                                 # minute scale and the pip on the bezel
        for i in range(60):
            if i % 5 == 0:
                seg(0.865, 0.965, i * 6, 1.25 * k, (238, 241, 246))
            else:
                seg(0.915, 0.965, i * 6, 0.55 * k, (200, 206, 218), 0.9)
        px_, py_ = polar(c, c, r0 * 0.905, 0.0)
        draw_disk(buf, d, d, px_, py_, 4.4 * k, (176, 183, 196))
        draw_disk(buf, d, d, px_, py_, 3.3 * k, (196, 244, 210))

    mn = st.get("minute")
    if mn:
        for i in range(60):
            if i % 5 or mn.get("all"):
                seg(mn["r1"], mn["r2"], i * 6, mn["hw"] * k, mn["color"], mn.get("alpha", 1.0), mn.get("square", False))

    hr = st.get("hour")
    if hr:
        for i in range(12):
            q = i % 3 == 0
            deg = i * 30
            if hr["kind"] in ("bar", "pill"):
                r1, r2, hw = hr["q"] if (q and "q" in hr) else (hr["r1"], hr["r2"], hr["hw"])
                sq = hr.get("square", False)
                shifts = [0.0]
                if hr.get("double12") and i == 0:           # twin markers at 12
                    shifts = [-3.4 * k, 3.4 * k]
                for sh in shifts:
                    ox, oy = sh * math.cos(math.radians(deg)), sh * math.sin(math.radians(deg))
                    x1, y1 = polar(c, c, r0 * r1, deg)
                    x2, y2 = polar(c, c, r0 * r2, deg)
                    fn = draw_bar if sq else draw_capsule
                    if "frame" in hr:
                        fn(buf, d, d, x1 + ox, y1 + oy, x2 + ox, y2 + oy, hw * k + 0.9 * k, hr["frame"])
                    fn(buf, d, d, x1 + ox, y1 + oy, x2 + ox, y2 + oy, hw * k, hr["color"])
            elif hr["kind"] == "dot":
                x1, y1 = polar(c, c, r0 * hr["r"], deg)
                rad = (hr["rq"] if q else hr["rd"]) * k
                if "frame" in hr:
                    draw_disk(buf, d, d, x1, y1, rad + 0.9 * k, hr["frame"])
                draw_disk(buf, d, d, x1, y1, rad, hr["color"])
            elif hr["kind"] == "roman":
                x1, y1 = polar(c, c, r0 * hr["r"], deg)
                draw_roman(buf, d, d, x1, y1, _ROMAN[i], hr["h"] * r0, hr["hw"] * k, hr["color"])
    return buf


def _hand(buf, d, c, R, k, deg, sp, col, alpha=1.0, dx=0.0, dy=0.0, inlay=True):
    """One hand of shape capsule / bar / kite, optionally with a lighter inlay."""
    sa, ca = math.sin(math.radians(deg)), math.cos(math.radians(deg))

    def P(s, t):                                  # s along the hand, t sideways
        return c + s * sa + t * ca + dx, c - s * ca + t * sa + dy

    def shape(tail, tip, hw, colr):
        if sp["shape"] == "capsule":
            (x1, y1), (x2, y2) = P(tail, 0), P(tip, 0)
            draw_capsule(buf, d, d, x1, y1, x2, y2, hw, colr, alpha)
        elif sp["shape"] == "bar":
            draw_poly(buf, d, d, [P(tail, -hw), P(tail, hw), P(tip, hw), P(tip, -hw)], colr, alpha)
        else:                                     # kite: widest point at `shoulder` of the way to the tip
            sh = tip * sp.get("shoulder", 0.3)
            draw_poly(buf, d, d, [P(tail, 0), P(sh, hw), P(tip, 0), P(sh, -hw)], colr, alpha)

    shape(sp["tail"] * R, sp["tip"] * R, sp["hw"] * k, col if col is not None else sp["color"])
    il = sp.get("inlay")
    if il and inlay:
        shape(0.03 * R, (sp["tip"] - il["shorten"]) * R, sp["hw"] * il["scale"] * k, il["color"])


def render_hands(base, d, k, st, hour_deg, min_deg, sec_deg, show_seconds):
    """Copy of the static dial with the hands drawn on top (soft shadows underneath)."""
    buf = bytearray(base)
    c = d / 2.0
    R = c - 1.0
    hs = st["hands"]
    parts = [("hour", hour_deg), ("minute", min_deg)]
    if show_seconds:
        parts.append(("second", sec_deg))
    sh = hs.get("shadow", 0.0)
    if sh:
        for name, deg in parts:
            _hand(buf, d, c, R, k, deg, hs[name], (0, 0, 0), sh, 1.4 * k, 1.8 * k, inlay=False)
    for name, deg in parts:
        _hand(buf, d, c, R, k, deg, hs[name], None)
    if show_seconds:
        sp = hs["second"]
        a = math.radians(sec_deg)
        sa, ca = math.sin(a), math.cos(a)
        if "weight" in sp:                        # counterweight behind the pivot
            t1, t2, hw = sp["weight"]
            draw_capsule(buf, d, d, c + t1 * R * sa, c - t1 * R * ca, c + t2 * R * sa, c - t2 * R * ca,
                         hw * k, sp["color"])
        if "disc" in sp:                          # disc on the hand (railway "lollipop") or on its tail
            pos, rad, dcol = sp["disc"]
            draw_disk(buf, d, d, c + pos * R * sa, c - pos * R * ca, rad * k, dcol)
    hub = hs["hub"]
    draw_disk(buf, d, d, c, c, hub["r"] * k, hub["color"])
    if hub.get("hole"):
        draw_disk(buf, d, d, c, c, hub["hole"] * k, hub["hole_color"])
    return buf


def ppm_bytes(buf, w, h=None):
    """Raw RGB -> binary PPM, which Tk can load directly (no compression needed)."""
    return b"P6\n%d %d\n255\n" % (w, h or w) + bytes(buf)


# ---- digital designs ----------------------------------------------------------------------------------
def pick_font(families, size, weight="normal"):
    """First installed family from the list (Segoe UI as the last resort)."""
    for fam in families:
        f = tkfont.Font(family=fam, size=size, weight=weight)
        if f.actual("family").lower() == fam.lower():
            return f
    return tkfont.Font(family="Segoe UI", size=size, weight=weight)


def render_panel(w, h, k, ps):
    """The rounded panel behind the digital clock (anti-aliased), as a w x h RGB buffer.
    Outside the rounded shape every pixel is exactly KEY (= transparent window)."""
    key = hex_rgb(KEY)
    buf = bytearray(bytes(key) * (w * h))
    r = ps["radius"] * k
    hx, hy = w / 2.0, h / 2.0
    ax, ay = hx - 1.0 - r, hy - 1.0 - r
    top, bottom, diag = ps["top"], ps["bottom"], ps.get("diag", False)
    gloss = ps.get("gloss", 0.0)
    acc, neon = ps.get("accent"), ps.get("neon")
    layers, bound = [], 0.0
    for b in ps.get("border", []):                      # outermost layer first
        bound += b[1] * k
        layers.append((b[0], bound, b[2] if len(b) > 2 else 1.0))
    layers.reverse()
    for y in range(h):
        py = y + 0.5 - hy
        qy = abs(py) - ay
        oy = qy if qy > 0.0 else 0.0
        for x in range(w):
            px = x + 0.5 - hx
            qx = abs(px) - ax
            ox = qx if qx > 0.0 else 0.0
            sd = math.sqrt(ox * ox + oy * oy) + min(max(qx, qy), 0.0) - r
            cov = 0.5 - sd
            if cov <= 0.0:
                continue
            cov = 1.0 if cov > 1.0 else cov
            u = -sd                                      # distance in from the edge
            t = ((x + 0.5) / w + (y + 0.5) / h) * 0.5 if diag else (y + 0.5) / h
            rgb = _mix(top, bottom, t)
            if gloss:                                    # soft light from above
                g = 1.0 - (y + 0.5) / (h * 0.55)
                if g > 0.0:
                    rgb = _mix(rgb, (255, 255, 255), gloss * g * g)
            if acc:                                      # coloured stripe along the bottom edge
                m = (y + 0.5) - (h - acc["thick"] * k) + 0.5
                if m > 0.0:
                    rgb = _mix(rgb, _mix(acc["left"], acc["right"], (x + 0.5) / w), 1.0 if m > 1.0 else m)
            for col, bd, al in layers:                   # rim layers, innermost first
                m = bd - u + 0.5
                if m > 0.0:
                    rgb = _mix(rgb, col, al * (1.0 if m > 1.0 else m))
            if neon:                                     # glowing tube just inside the edge
                ld = abs(u - neon["inset"] * k)
                core = neon["hw"] * k + 0.5 - ld
                core = 0.0 if core < 0.0 else (1.0 if core > 1.0 else core)
                glow = neon["glow"] * math.exp(-ld / (neon["reach"] * k))
                a = core + glow * (1.0 - core)
                if a > 0.0:
                    rgb = _mix(rgb, _mix(neon["color"], (255, 255, 255), 0.5 * core), a if a < 1.0 else 1.0)
            i = (y * w + x) * 3
            buf[i] = int(rgb[0] * cov + key[0] * (1.0 - cov) + 0.5)
            buf[i + 1] = int(rgb[1] * cov + key[1] * (1.0 - cov) + 0.5)
            buf[i + 2] = int(rgb[2] * cov + key[2] * (1.0 - cov) + 0.5)
    return buf


def fill_round_rect(buf, W, H, x0, y0, x1, y1, r, colfn, alpha=1.0):
    """Anti-aliased rounded rectangle; colfn(v) gives the colour, v = 0 (top) .. 1 (bottom)."""
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    ax, ay = (x1 - x0) / 2.0 - r, (y1 - y0) / 2.0 - r
    for y in range(max(0, int(y0 - 1)), min(H, int(y1 + 2))):
        py = y + 0.5 - cy
        qy = abs(py) - ay
        oy = qy if qy > 0.0 else 0.0
        for x in range(max(0, int(x0 - 1)), min(W, int(x1 + 2))):
            px = x + 0.5 - cx
            qx = abs(px) - ax
            ox = qx if qx > 0.0 else 0.0
            cov = 0.5 - (math.sqrt(ox * ox + oy * oy) + min(max(qx, qy), 0.0) - r)
            if cov > 0.0:
                _put(buf, (y * W + x) * 3, colfn((y + 0.5 - y0) / (y1 - y0)), alpha * (1.0 if cov > 1.0 else cov))


def _digit_lines(x0, y0, dw, dh, th, slant):
    """Centre lines of the seven segments of one digit (slightly slanted when slant > 0)."""
    xl, xr = x0 + th / 2.0, x0 + dw - th / 2.0
    yt, yb, ym = y0 + th / 2.0, y0 + dh - th / 2.0, y0 + dh / 2.0

    def S(x, y):
        return x + (ym - y) * slant, y
    return {"a": (S(xl, yt), S(xr, yt)), "b": (S(xr, yt), S(xr, ym)), "c": (S(xr, ym), S(xr, yb)),
            "d": (S(xl, yb), S(xr, yb)), "e": (S(xl, ym), S(xl, yb)), "f": (S(xl, yt), S(xl, ym)),
            "g": (S(xl, ym), S(xr, ym))}


def _hex_pts(p1, p2, th, inset):
    (x1, y1), (x2, y2) = p1, p2
    ln = math.hypot(x2 - x1, y2 - y1)
    ax, ay = (x2 - x1) / ln, (y2 - y1) / ln
    nx, ny = -ay, ax
    a1 = (x1 + ax * inset, y1 + ay * inset)
    a2 = (x2 - ax * inset, y2 - ay * inset)
    hh = th / 2.0
    return [a1, (a1[0] + ax * hh + nx * hh, a1[1] + ay * hh + ny * hh),
            (a2[0] - ax * hh + nx * hh, a2[1] - ay * hh + ny * hh), a2,
            (a2[0] - ax * hh - nx * hh, a2[1] - ay * hh - ny * hh),
            (a1[0] + ax * hh - nx * hh, a1[1] + ay * hh - ny * hh)]


_SEGS = {"0": "abcdef", "1": "bc", "2": "abdeg", "3": "abcdg", "4": "bcfg",
         "5": "acdfg", "6": "acdefg", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


class SegmentFace:
    """A seven-segment clock face (LED / neon tubes) drawn with anti-aliasing and a soft glow.
    The panel and the unlit segments are rendered once; each digit (with glow) is rendered
    once per position and then simply pasted, so a new second costs almost nothing."""

    def __init__(self, w, h, k, st, n_digits, y_top):
        self.w, self.h = w, h
        sg = st["seg"]
        self.sg = sg
        self.dw, self.dh, self.th = sg["w"] * k, sg["h"] * k, sg["t"] * k
        self.gap, self.cw = sg["gap"] * k, sg["cw"] * k
        self.slant = sg.get("slant", 0.0)
        self.y0 = y_top
        # horizontal layout: d d : d d : d d   (or d d : d d)
        n_colons = 2 if n_digits == 6 else 1
        total = n_digits * self.dw + n_colons * self.cw + (n_digits - 1 - n_colons + 2 * n_colons) * self.gap
        x = (w - total) / 2.0
        self.cells, self.colons = [], []
        for i in range(n_digits):
            self.cells.append(x)
            x += self.dw
            if i == n_digits - 1:
                break
            if i % 2 == 1:                              # after every pair: a colon
                x += self.gap
                self.colons.append(x + self.cw / 2.0)
                x += self.cw + self.gap
            else:
                x += self.gap
        base = render_panel(w, h, k, st["panel"])
        self.k = k
        for x0 in self.cells:                           # unlit segments
            for p1, p2 in _digit_lines(x0, self.y0, self.dw, self.dh, self.th, self.slant).values():
                self._seg(base, p1, p2, sg["ghost"], 1.0, 1.0)
        for cx in self.colons:                          # colons are always lit
            self._colon(base, cx)
        self.base = base
        self.cache = {}

    def _seg(self, buf, p1, p2, col, alpha, factor):
        sg, th = self.sg, self.th
        if sg["shape"] == "tube":
            ln = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
            ax, ay = (p2[0] - p1[0]) / ln, (p2[1] - p1[1]) / ln
            sh = th * 0.62
            draw_capsule(buf, self.w, self.h, p1[0] + ax * sh, p1[1] + ay * sh, p2[0] - ax * sh, p2[1] - ay * sh,
                         th * 0.5 * factor, col, alpha)
        else:
            draw_poly(buf, self.w, self.h, _hex_pts(p1, p2, th * factor, th * sg.get("inset", 0.4)), col, alpha)

    def _colon(self, buf, cx):
        sg, th = self.sg, self.th
        for yy in (self.y0 + self.dh * 0.32, self.y0 + self.dh * 0.68):
            for factor, alpha in sg["glow"]:
                draw_disk(buf, self.w, self.h, cx, yy, th * 0.62 * factor, sg["color"], alpha)
            draw_disk(buf, self.w, self.h, cx, yy, th * 0.62, sg["color"])

    def _patch(self, pos, ch):
        key = (pos, ch)
        if key not in self.cache:
            sg = self.sg
            tmp = bytearray(self.base)
            lines = _digit_lines(self.cells[pos], self.y0, self.dw, self.dh, self.th, self.slant)
            on = [lines[s] for s in _SEGS[ch]]
            for factor, alpha in sg["glow"]:            # soft glow first, cores on top
                for p1, p2 in on:
                    self._seg(tmp, p1, p2, sg["color"], alpha, factor)
            for p1, p2 in on:
                self._seg(tmp, p1, p2, sg["color"], 1.0, 1.0)
            for p1, p2 in on:                           # a brighter heart in every segment
                self._seg(tmp, p1, p2, sg["hot"], 0.55, 0.42)
            mx = int(self.gap / 2.0)
            x0 = max(0, int(self.cells[pos]) - mx)
            x1 = min(self.w, int(self.cells[pos] + self.dw) + mx + 1)
            y0 = max(0, int(self.y0 - self.th * 1.4))
            y1 = min(self.h, int(self.y0 + self.dh + self.th * 1.4) + 1)
            rows = [bytes(tmp[(y * self.w + x0) * 3:(y * self.w + x1) * 3]) for y in range(y0, y1)]
            self.cache[key] = (x0, y0, rows)
        return self.cache[key]

    def frame(self, digits):
        """RGB buffer showing `digits` (a string such as '003248')."""
        buf = bytearray(self.base)
        for pos, ch in enumerate(digits[:len(self.cells)]):
            x0, y0, rows = self._patch(pos, ch)
            for j, row in enumerate(rows):
                i = ((y0 + j) * self.w + x0) * 3
                buf[i:i + len(row)] = row
        return buf


DSTYLES = {
    "midnight": dict(
        title="Midnight  |  نیمه‌شب", kind="text", pad=None, date="#7f8aa3",
        panel=dict(radius=18, top=(22, 26, 35), bottom=(18, 21, 28), border=[(hex_rgb(BORDER), 1.0)]),
        time=dict(fonts=["Segoe UI Semibold"], size=26, color="#f2f4f8")),
    "aurora": dict(
        title="Aurora  |  شفق", kind="text", pad=(18, 20, 8), date="#d6e2ff",
        panel=dict(radius=24, top=(78, 46, 158), bottom=(8, 122, 150), diag=True, gloss=0.17,
                   border=[((255, 255, 255), 1.1, 0.26)]),
        time=dict(fonts=["Segoe UI Light", "Segoe UI"], size=30, color="#ffffff")),
    "paper": dict(
        title="Paper  |  کاغذ", kind="text", pad=(18, 17, 8), date="#7a7d88",
        panel=dict(radius=16, top=(252, 250, 246), bottom=(236, 232, 223),
                   border=[((205, 199, 186), 1.1)],
                   accent=dict(left=(255, 112, 82), right=(255, 186, 84), thick=3.6)),
        time=dict(fonts=["Bahnschrift SemiBold", "Segoe UI Semibold"], size=27, color="#23262e")),
    "led": dict(
        title="LED  |  ال‌ای‌دی", kind="seg", pad=(14, 16, 10), date="#c4483b",
        panel=dict(radius=9, top=(18, 10, 10), bottom=(6, 3, 3),
                   border=[((92, 64, 58), 1.4), ((28, 17, 16), 1.0)]),
        seg=dict(w=21, h=40, t=4.6, gap=8.5, cw=7, slant=0.09, shape="hex", inset=0.17,
                 color=(255, 66, 46), hot=(255, 196, 176), ghost=(44, 12, 10),
                 glow=[(1.9, 0.05), (1.5, 0.09), (1.2, 0.17)])),
    "neon": dict(
        title="Neon  |  نئون", kind="seg", pad=(16, 18, 10), date="#e07ad8",
        panel=dict(radius=16, top=(14, 9, 30), bottom=(6, 5, 16),
                   neon=dict(color=(0, 228, 255), hw=1.1, inset=2.4, glow=0.5, reach=3.6)),
        seg=dict(w=19, h=36, t=3.4, gap=9, cw=8, slant=0.0, shape="tube",
                 color=(70, 238, 255), hot=(230, 255, 255), ghost=(24, 28, 52),
                 glow=[(3.4, 0.06), (2.5, 0.10), (1.7, 0.20)])),
    "flip": dict(
        title="Flip  |  فلیپ", kind="flip", pad=(12, 12, 9), date="#8d93a5",
        panel=dict(radius=14, top=(15, 17, 22), bottom=(11, 12, 16), border=[((38, 42, 54), 1.0)]),
        time=dict(fonts=["Bahnschrift SemiBold", "Segoe UI Semibold"], size=27, color="#eceef4"),
        flip=dict(digit=30, tile_w=34, tile_h=50),
        tile=dict(top=((52, 56, 68), (42, 45, 55)), bottom=((30, 32, 40), (24, 26, 33)), radius=5)),
}
DSTYLE_ORDER = ["midnight", "aurora", "paper", "led", "neon", "flip"]
STYLE_ORDER.append("wallpaper")           # filled in right below (make_wallpaper_styles)
DSTYLE_ORDER.append("wallpaper")
for _name, _acc, _trk in (("midnight", ACCENT, "#262c3b"), ("aurora", "#ffe08a", "#1d6f92"),
                          ("paper", "#ff7052", "#d9d3c6"), ("led", "#ff6a4d", "#3a1a18"),
                          ("neon", "#ff4fd0", "#1b2442"), ("flip", "#ffae45", "#2a2e3b")):
    DSTYLES[_name]["accent"], DSTYLES[_name]["track"] = _acc, _trk   # timer bar colours
for _name, _hol in (("midnight", "#ff6b5f"), ("aurora", "#ffc7bd"), ("paper", "#d62828"),
                    ("led", "#ff9468"), ("neon", "#ff6f7d"), ("flip", "#ff7a6a")):
    DSTYLES[_name]["hol"] = _hol                                        # date line on holidays / Fridays
make_wallpaper_styles(DEFAULT_PALETTE)    # the Wallpaper designs start with a neutral teal until the wallpaper is read


def flip_lines(buf, w, h, k, x0, x1, ym, r, hinge_col):
    """The dark split line across a flip tile with its light edge below and the two hinge notches."""
    draw_bar(buf, w, h, x0, ym, x1, ym, 0.8 * k, (5, 6, 9), 0.95)
    draw_bar(buf, w, h, x0 + r, ym + 1.3 * k, x1 - r, ym + 1.3 * k, 0.35 * k, (255, 255, 255), 0.09)
    for sx in (x0, x1):
        draw_disk(buf, w, h, sx, ym, 1.9 * k, hinge_col)


_DIGITS_BLOB = "eNpdWVuyLblqnEt/V0foCZKn0nFH4vDcnQ+0Tttfm9CqUkmQJAn7v/9qf/3XP//801veL9r4z0ezfyuazHW+OUNmu98YF+bd6+uLv5+zvpTR2jdoZOvf353WPuf7W2sro9Zmnq9zi3HXF4fGwF4z+YHg/ovWuN8cx9//1vI3v33Sxtlbv83vXj018ut9TG0SH6ymnQd27vrIpanXJ87Sl260kteI0Fm5mjTjnreaV8+mLtq4w9EBaA67p21+bvqom6e49iCeac1XgGMPnAQbO7bvXO198rtHHqNP2qbnM3BO7EFzYYeuIGTnqt6KxE3H6DSnPp3v9GPxtT3PW11Xz3J1xeQOPA6uzn3p5tUXv8YDT166Be+BS8KtIWt9V/6jtfUOnPit0/VKfKtd7dO/ubz5+GZTyAN4CH0bz42562xD+xEao0/dImst4KYxl+678K5uvvo37C54Zq4pd+EErcuFOIHQR7fuDRf/5/urC84HMBQI4bv3F3cVuiIZm3ymHZeM2NpHWO42ud2o7IAzuc+974/dufFa6sbR95dbkUF65KVnAt46693pHHohJ7wqmCdy68pHuQEGvZFB4MhdXOxNvuaTgIUenbzITu2Jc3ZhMhCgPgSc2INh1+cZ4KFE3UhpmHTgHgKOIncmn1UyLLqibcWTEFEyTCZO17OT2QI30AyaWwmN8zoJ82esByXCsg/nKk3dv08dqlfGI2H46OhMKn1o7ENG0Dc7zrcUtZk09RoykhmqazWmcAr5+SeFz+AD8qdWxSCH/lydZ7gDq1P8c5XYlamd55lFPPKzmY8Z7ythPYgeZzlyCVzoVw8SW0QFZjty9I3+pe6MLPpS4Tuxv9Arpw0wmjIEsXkcApjRJPKmkDfvBN+JoxChspCtZyvCa4pbeGcwyzEsEIku2EwwpFyWuMHN/QOYXJpkhWYoadUI5GW7EThJG/E2BVWs590hP8YS2wj0fKCwJg4urMVbXZcPTF2YkRhdJCXqNjM1ejzNQaTStR/sekEAGG4CBo9QVrzTku66PIBdHgki9jCPYkTunAL74ANThDbohGlYE/dr+KtE0MriNIBp6gpCmy627w9tcX5oQ3Txmkhk3QfdOzq/Fjojsd32v9Bm+PCYfRsDTOAW/ZVfPOiqDNjf2A9td5iIOgDgughQ6M745TtNCYjPpc57JrDog50LLAqf4ONQ9jEJQkAgNL7ohj3Yd6frHPCxq+RJHPiB3KBipwtiPt9rreB8Uatdwi5JLysJlwn9fkIweOPv/lxaemHvWptIIXECSZ9XHwDJlQ+YnzrypWwQ8UwUH2fFN4XluefPym+GGQuKZqyqdGafpYqziwZdEMiNpsY9YOluRHbVLbC91wJ+HyOlHLBmth9YE70kTjB084Tf5nTdQi0zXljBXO7x61ZNSqTMNrB2r1BskE5I1JAOaJEglgiCYmwrsqzl/zanuQ6//7FEFUDp++tf6BIZcPzSaYNKZIltrPZgUsCgBtcn+PYfCwBQ8RE7ovjwfNulE4FK3WKQDFZR6hr/1zahSKiUCWa4zfwIqDgSIjSBBSg29fKT1ySGJLqmeuTsVSLfBtJU+l+k9ClRCc2ZBXcAO9J5h4Dv9Cq4aoVNhGje8+A+i6cBp5GVloC785wiSm5gLnbd+UJ3iHcPPiRckfe72RV4l/eTkvkRu1OAN/3bDMlfs2SWRTRRLe4C9EVMA5ShM7qM6rTkTfPeihJWYOJvnMIHtjCXMIfFeaCSZwEPFm98TsmyeM2r8ruZLFqD6nAl3yDUSpb9EmOzljlZFhMoS6e4XiQAOkR4FDdmaKWIVc45L0VwluXSCVmGpNRaAnpPAu5r6ZzwRZRydkgTqiMFoUDiugAHyDEtR/FGSnFsludfS5DWQ5OdjUQSWps4ryrENrjDMpMCChESr87XCqA/eaYUvT0T5P7RZFK2IEJKbZVbOZa1rAmBi/Wg9cdN1woMStoCAOIUuSH9ySwR53DPG3YyciPtUFjiasLvLlMxW5DzasdTO/BK1RagPI6pHh9EbyG8oNlab/WCtFyeGKaCUTCK4+XzcDeGFggpIVkkqd2rHFbpRmgthVAJo6Dw99MYTomABKyUwAXdRQKlbjYnA6deT3Si46GUmY6hCoCmymd8qBo2NDJZVmQvbZq+JTrGI43TqZdcZ66UkT6ChEXUVIaY6mO/etJd+hbZb6bzd73yH5Q4S15iXUA66s5s34gcsmo0VufxQLneDikMbfg+5TrBsz25Hjr0QlKH5QncEornxKGj3bL2cL+GVlpd5mqsj7JwYYtu1T1dfQGmYzstogr53q9zi/ZLalSnWrv9JTWuOsTKyTeOG12wlRKACTydK6CVNWyBfgR5ru25apawTQiAgesem6EwIQwmdS+c51ilQxPah4mZ1bAd9RarRKgHAu4Jk+rSjXH0f1uvHvFVFTxsd2o7CbG4v0a/dScOwnhrWaJsle45atyQfGgGVBJQko4K/EEJT18ZGjEFIrQOxU9IZgRWGQPHxXZGgV6jt6cUd7Ui0Dm7tCGV2P6NG6x5JNWmG122LaNaMc4sFKSLoAsHh6+bWUEJCmk8VfZninOeUuM4QDBDoJTA0F+fhFRnF+2OiBJoRM1p3GDBLbN6pHda1Ku6wmzvXvt3WZzGHhj4NZyEYmiuTVVxreFk9iiqUXl5sPDL8x2AdjTQzlWEoPhf2Mb9BZP6pGI81+uyu5oVj8A4D5rKv6EhkKiVJPSaVA2MPArRREmb7ZN/OtM/vULmn840/vQK6//1CvkA8DqaporB8QQHSsDq8uCNWlIUnojm1imZhVUocaEtwZLI/m2Nh2CF9R/dK3RwlBQaHmxQaq0hgFHy7Na7Cw70fuio8Y1RssHf1ZQo3gzJ5+ParKHCmymyts3mnh5wSU+OYC1/dxSV75+A+PfkaDwFnu85FvxS4GjNnwKH0PBgIiHlPGGiqEOFlAfZybXtiQsBINr3xGWOcl1NzFITM6VMiF9M8NHezDH+9LuKenXB7AVrte/3rBDyZC8nOW5FFs2IX288Paq7b/ii6YzP61WdQWo5ozawIuCu1/vjU0fH5vePShgPdWKXT4/lO3bxWkSv50Ijy1G3v/03w1q/GVbGz3k4DFnzijUFxONXoSTmrPHUuk4LQCMlYlgOVBh4o+XRD7pdVHx16ARYVPMXzfUZzJBWJhy7iVQ4KFkeCVy1zyrd0zWePXUNi+VgMYPGFyYEqbfjMsGJgEfIpLPpkcTQKMpIZq2osqk2Rtdp+WcUtX8Jv/Zb1bjOtJcaZikF2JhDuawaptdUgiKtRMXV5K7GAaTufk0DGgSWvtHIoGpFsNWeT5Odc56ZJkH2LlEDLFyqmjz279JsB7gd7daIulu2BzNbogR+r6lM1YLGRmWV5TSckdWSU8SM/drkOQweyL7p5Nss8M4nICQ8X0JVqgKPhE23x4hfusln+V9u9/CcUzw4cG0leI8hSunrZE9N7Oabz7RYvwTv7rjnQ0Tc+RzMA3fL2OjnzQU3I1dZzch5VYMhP8vB92/U3n6jds0/rcNYAlqu99+Q5tWkevci+96sJ0vvI+7HzQjKqi8N1FUjw6+nBPmGGolLHfQ//wuZneg7"   # outlines of the digits 0-9 of Shabnam Bold (SIL Open Font License)
_DIGIT_CACHE = {}


def digit_outlines():
    if not _DIGIT_CACHE:
        raw = json.loads(zlib.decompress(base64.b64decode(_DIGITS_BLOB)))
        _DIGIT_CACHE.update({ch: [[tuple(pt) for pt in c] for c in cs] for ch, cs in raw.items()})
    return _DIGIT_CACHE


def glyph_mask(ch, cap_px, cx, baseline):
    """Anti-aliased picture of the digit `ch`, `cap_px` tall, centred on x = cx and standing on y = baseline.
    Returns (left, top, rows): rows are bytes of coverage 0..255."""
    cs = digit_outlines()[ch]
    scale = cap_px / 1456.0
    xs = [pt[0] for c in cs for pt in c]
    ys = [pt[1] for c in cs for pt in c]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    left = int(math.floor(cx - (x1 - x0) * scale / 2.0)) - 1
    top = int(math.floor(baseline - y1 * scale)) - 1
    gw = int(math.ceil((x1 - x0) * scale)) + 3
    gh = int(math.ceil((y1 - y0) * scale)) + 3
    ox = cx - (x1 - x0) * scale / 2.0 - left
    edges = []
    for c in cs:
        for i in range(len(c)):
            (xa, ya), (xb, yb) = c[i], c[(i + 1) % len(c)]
            if ya != yb:
                edges.append((ox + (xa - x0) * scale, baseline - ya * scale - top,
                              ox + (xb - x0) * scale, baseline - yb * scale - top))
    SS, rows = 6, []
    for py in range(gh):
        acc = [0.0] * gw
        for sub in range(SS):
            y = py + (sub + 0.5) / SS
            hits = [(xa + (y - ya) / (yb - ya) * (xb - xa), 1 if yb > ya else -1)
                    for xa, ya, xb, yb in edges if (ya <= y < yb) or (yb <= y < ya)]
            hits.sort()
            wind = 0
            for i in range(len(hits) - 1):
                wind += hits[i][1]
                if wind:                                  # inside the glyph between these two edges
                    a, b = hits[i][0], hits[i + 1][0]
                    ia, ib = int(a), int(b)
                    if ia == ib:
                        if 0 <= ia < gw:
                            acc[ia] += b - a
                    else:
                        if 0 <= ia < gw:
                            acc[ia] += ia + 1 - a
                        for q in range(max(ia + 1, 0), min(ib, gw)):
                            acc[q] += 1.0
                        if 0 <= ib < gw:
                            acc[ib] += b - ib
        rows.append(bytes(min(255, int(v / SS * 255 + 0.5)) for v in acc))
    return left, top, rows


class FlipFace:
    """The Flip design: tiles with real digits that fold over (top half falls, bottom half unfolds).
    Every picture of a tile is made once and kept, so a flip costs very little afterwards."""

    def __init__(self, w, h, k, st, tiles, dots, cap_px):
        self.w, self.h, self.k, self.tiles = w, h, k, tiles
        self.tw, self.th = tiles[0][2] - tiles[0][0], tiles[0][3] - tiles[0][1]
        self.cap = cap_px
        self.color = hex_rgb(st["time"]["color"])
        tl = st["tile"]
        self.hinge = st["panel"]["bottom"]
        self.r = tl["radius"] * k

        def colfn(v):
            if v < 0.5:
                return _mix(tl["top"][0], tl["top"][1], v * 2.0)
            return _mix(tl["bottom"][0], tl["bottom"][1], (v - 0.5) * 2.0)
        self.colfn = colfn
        self.base = render_flip_panel(w, h, k, st, tiles, dots, lines=False)
        x0, y0 = tiles[0][0], tiles[0][1]                  # picture of an empty tile (all tiles look alike)
        self.empty = b"".join(bytes(self.base[((y0 + j) * w + x0) * 3:((y0 + j) * w + x0 + self.tw) * 3])
                              for j in range(self.th))
        tw, th, r = self.tw, self.th, self.r               # how much of each pixel is inside the rounded tile
        ax, ay = tw / 2.0 - r, th / 2.0 - r
        self.shape = []
        for y in range(th):
            qy = abs(y + 0.5 - th / 2.0) - ay
            oy = qy if qy > 0 else 0.0
            row = []
            for x in range(tw):
                qx = abs(x + 0.5 - tw / 2.0) - ax
                ox = qx if qx > 0 else 0.0
                cov = 0.5 - (math.sqrt(ox * ox + oy * oy) + min(max(qx, qy), 0.0) - r)
                row.append(0.0 if cov < 0 else (1.0 if cov > 1 else cov))
            self.shape.append(row)
        self.masks, self.imgs = {}, {}

    def mask(self, ch):
        if ch not in self.masks:
            self.masks[ch] = glyph_mask(ch, self.cap, self.tw / 2.0, self.th / 2.0 + self.cap / 2.0)
        return self.masks[ch]

    def _digit_rows(self, t, ch, y0, y1, shade):
        """Draw the rows y0..y1 of digit ch onto tile picture t."""
        left, top, rows = self.mask(ch)
        col = tuple(c * shade for c in self.color)
        tw = self.tw
        for y in range(max(y0, top), min(y1, top + len(rows))):
            row = rows[y - top]
            for j, a in enumerate(row):
                if a:
                    _put(t, (y * tw + left + j) * 3, col, a / 255.0)

    def _leaf(self, t, y_top, y_bot, src_top, src_bot, shade, ch):
        """A folding half: covers tile rows y_top..y_bot, shows source rows src_top..src_bot squashed into it."""
        tw, th = self.tw, self.th
        h = y_bot - y_top
        if h < 0.05:
            return
        left, top, rows = self.mask(ch)
        col = tuple(c * shade for c in self.color)
        for y in range(max(0, int(math.floor(y_top))), min(th, int(math.ceil(y_bot)))):
            cov_row = min(y + 1.0, y_bot) - max(float(y), y_top)
            if cov_row <= 0:
                continue
            src = src_top + (y + 0.5 - y_top) / h * (src_bot - src_top)
            face = self.colfn(src / th)
            face = (face[0] * shade, face[1] * shade, face[2] * shade)
            r_ = src - top - 0.5                                 # glyph row to sample (linear mix of two rows)
            r0 = int(math.floor(r_))
            f = r_ - r0
            row0 = rows[r0] if 0 <= r0 < len(rows) else None
            row1 = rows[r0 + 1] if 0 <= r0 + 1 < len(rows) else None
            shp = self.shape[y]
            for x in range(tw):
                a = shp[x] * cov_row
                if a <= 0:
                    continue
                gx = x - left
                ga = 0.0
                if 0 <= gx:
                    if row0 is not None and gx < len(row0):
                        ga += (1 - f) * row0[gx]
                    if row1 is not None and gx < len(row1):
                        ga += f * row1[gx]
                ga /= 255.0
                rgb = face if ga <= 0 else _mix(face, col, ga)
                _put(t, (y * tw + x) * 3, rgb, a)

    def tile_img(self, old, new, step, steps):
        """Picture of one tile: `old` -> `new` at `step` of `steps` (new is None: just show `old`)."""
        key = (old, new, step)
        if key in self.imgs:
            return self.imgs[key]
        tw, th = self.tw, self.th
        t = bytearray(self.empty)
        mid = th // 2
        if new is None:
            self._digit_rows(t, old, 0, th, 1.0)
        else:
            ang = math.pi * step / steps
            c, sn = math.cos(ang), math.sin(ang)
            self._digit_rows(t, new, 0, mid, 1.0)              # the new top half waits underneath
            self._digit_rows(t, old, mid, th, 1.0)             # the old bottom half is still there
            dark = 1.0 - 0.22 * sn                              # the falling leaf shades what it covers
            lo, hi = (mid * tw * 3, th * tw * 3) if c > 0 else (0, mid * tw * 3)
            tbl = bytes(int(v * dark) for v in range(256))
            t[lo:hi] = t[lo:hi].translate(tbl)
            shade = 1.0 - 0.5 * sn
            if c > 0:                                           # old top half folds down onto the hinge
                self._leaf(t, mid - mid * c, mid, 0.0, mid, shade, old)
            else:                                               # new bottom half unfolds from the hinge
                self._leaf(t, mid, mid + mid * (-c), mid, th, shade, new)
        flip_lines(t, tw, th, self.k, 0, tw, mid if False else th / 2.0, self.r, self.hinge)
        self.imgs[key] = bytes(t)
        return self.imgs[key]

    def frame(self, old, new, step, steps):
        """The whole picture: tiles whose digit differs between old and new are caught mid-flip."""
        buf = bytearray(self.base)
        w, tw, th = self.w, self.tw, self.th
        for pos, (x0, y0, x1, y1) in enumerate(self.tiles):
            if step and old[pos] != new[pos]:
                img = self.tile_img(old[pos], new[pos], step, steps)
            else:
                img = self.tile_img(new[pos], None, 0, steps)
            for j in range(th):
                i = ((y0 + j) * w + x0) * 3
                buf[i:i + tw * 3] = img[j * tw * 3:(j + 1) * tw * 3]
        return buf


def render_flip_panel(w, h, k, st, tiles, dots, lines=True):
    """Panel with one flip-clock tile per digit (lighter top half; split line and hinge notches if lines)."""
    buf = render_panel(w, h, k, st["panel"])
    tl = st["tile"]
    r = tl["radius"] * k

    def colfn(v):
        if v < 0.5:
            return _mix(tl["top"][0], tl["top"][1], v * 2.0)
        return _mix(tl["bottom"][0], tl["bottom"][1], (v - 0.5) * 2.0)

    for x0, y0, x1, y1 in tiles:
        fill_round_rect(buf, w, h, x0, y0, x1, y1, r, colfn)
        if lines:
            flip_lines(buf, w, h, k, x0, x1, (y0 + y1) / 2.0, r, st["panel"]["bottom"])
    for cx, cy in dots:
        draw_disk(buf, w, h, cx, cy, 1.7 * k, (134, 140, 156))
    return buf


class FloatingClock:
    def __init__(self):
        load_overrides()                       # values saved by the Settings window
        self.root = r = tk.Tk()
        r.report_callback_exception = self.on_callback_error
        r.title("Tehran Clock")
        r.overrideredirect(True)
        r.attributes("-topmost", True)
        r.configure(bg=KEY)
        try:
            r.attributes("-transparentcolor", KEY)
            r.attributes("-alpha", ALPHA)
        except tk.TclError:
            pass

        self.time_font = tkfont.Font(family="Segoe UI Semibold", size=26)
        self.sub_font = make_sub_font()
        self.date_font = make_sub_font(max(8, SUB_FONT_SIZE - 1))  # date inside the round clock
        self.scale = max(0.5, r.winfo_fpixels("1i") / 96.0)          # display scaling (1.0 = 100%)

        self.canvas = tk.Canvas(r, bg=KEY, highlightthickness=0, bd=0)
        self.canvas.pack()

        st0 = load_state()
        self.mode, self.design, self.ddesign = st0["mode"], st0["design"], st0["ddesign"]
        self.hide_fs, self.last_timer_sec, self.eye_on = st0["hide_fs"], st0["timer_sec"], st0["eye"]
        self.hide_var = tk.BooleanVar(value=self.hide_fs)
        self.eye_var = tk.BooleanVar(value=self.eye_on)
        self.hol_on = st0["holidays"]
        self.hol_var = tk.BooleanVar(value=self.hol_on)
        self.auto_on = st0["auto"]
        self.startup_asked = st0["startup_asked"]
        if START_WITH_WINDOWS and not self.startup_asked:      # first run: start with Windows by default
            self.startup_asked = True
            try:
                if not startup_enabled():
                    install_startup()
            except Exception:                                   # not Windows / no permission: just skip
                log_exc("first-run autostart")
            self.save()
        self.startup_var = tk.BooleanVar(value=startup_enabled())
        self.auto_var = tk.BooleanVar(value=self.auto_on)
        self.auto_idx = None   # schedule entry applied last (so a manual choice stays until the next one)
        self.auto_check_at = 0.0
        self.design_var = tk.StringVar(value=self.design)
        self.ddesign_var = tk.StringVar(value=self.ddesign)

        # right-click -> Switch style / Digital design / Analog design / Exit ; Ctrl + click -> switch style
        menu = tk.Menu(r, tearoff=0)
        menu.add_command(label="Switch style  |  تغییر حالت", command=self.toggle_mode,
                         accelerator=shortcut_text(TOGGLE_KEY))
        menu.add_command(label="Next design  |  طرح بعدی", command=self.next_design,
                         accelerator=shortcut_text(DESIGN_KEY))
        menu.add_command(label="Calendar  |  تقویم", command=self.toggle_calendar,
                         accelerator=shortcut_text(CALENDAR_KEY))
        menu.add_command(label="World clock  |  ساعت جهانی", command=self.toggle_world,
                         accelerator=shortcut_text(WORLD_KEY))
        menu.add_command(label="Settings…  |  تنظیمات…", command=self.open_settings,
                         accelerator=shortcut_text(SETTINGS_KEY))
        menu.add_command(label="Diagnostics…  |  عیب‌یابی…", command=lambda: show_diagnostics(self.root, self))
        ddesigns = tk.Menu(menu, tearoff=0)
        for key in DSTYLE_ORDER:
            ddesigns.add_radiobutton(label=DSTYLES[key]["title"], value=key, variable=self.ddesign_var,
                                     command=lambda kk=key: self.set_ddesign(kk))
        menu.add_cascade(label="Digital design  |  طرح دیجیتال", menu=ddesigns)
        designs = tk.Menu(menu, tearoff=0)
        for key in STYLE_ORDER:
            designs.add_radiobutton(label=STYLES[key]["title"], value=key, variable=self.design_var,
                                    command=lambda kk=key: self.set_design(kk))
        menu.add_cascade(label="Analog design  |  طرح ساعت", menu=designs)
        menu.add_separator()
        tmenu = tk.Menu(menu, tearoff=0)                 # timer
        tmenu.add_command(label="Start / Cancel  |  شروع / لغو", command=self.hotkey_timer,
                          accelerator=shortcut_text(TIMER_KEY))
        tmenu.add_separator()
        for mins in (1, 3, 5, 10, 15, 20, 25, 30, 45, 60):
            tmenu.add_command(label=f"{mins} min  |  {fa_num(mins)} دقیقه",
                              command=lambda mm=mins: self.start_timer(mm * 60))
        tmenu.add_command(label="Custom…  |  دلخواه…", command=self.ask_timer)
        tmenu.add_separator()
        tmenu.add_command(label="Cancel  |  لغو", command=self.stop_session)
        menu.add_cascade(label="Timer  |  تایمر", menu=tmenu)
        smenu = tk.Menu(menu, tearoff=0)                 # stopwatch
        smenu.add_command(label="Start / Pause  |  شروع / مکث", command=self.toggle_stopwatch)
        smenu.add_command(label="Reset  |  صفر کردن", command=self.reset_stopwatch)
        smenu.add_command(label="Stop  |  توقف", command=self.stop_session)
        menu.add_cascade(label="Stopwatch  |  کرنومتر", menu=smenu)
        pmenu = tk.Menu(menu, tearoff=0)                 # Pomodoro
        pmenu.add_command(label="Start  |  شروع", command=self.start_pomodoro, accelerator=shortcut_text(POMODORO_KEY))
        pmenu.add_command(label="Skip phase  |  رد کردن مرحله", command=self.skip_phase)
        pmenu.add_command(label="Stop  |  توقف", command=self.stop_session, accelerator=shortcut_text(POMODORO_KEY))
        menu.add_cascade(label="Pomodoro  |  پومودورو", menu=pmenu)
        menu.add_checkbutton(label="Eye-break reminder  |  یادآور استراحت چشم", variable=self.eye_var,
                             command=self.on_eye_toggle)
        menu.add_separator()
        menu.add_checkbutton(label="Auto design  |  طرح خودکار", variable=self.auto_var,
                             command=self.on_auto_toggle)
        menu.add_checkbutton(label="Mark holidays  |  علامت تعطیلی", variable=self.hol_var,
                             command=self.on_hol_toggle)
        menu.add_checkbutton(label="Hide in full screen  |  مخفی در تمام‌صفحه", variable=self.hide_var,
                             command=self.on_hide_toggle)
        menu.add_checkbutton(label="Start with Windows  |  اجرا با ویندوز", variable=self.startup_var,
                             command=self.on_startup_toggle)
        menu.add_separator()
        menu.add_command(label="Exit  |  خروج", command=self.quit_app)
        r.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))
        r.bind("<Button-1>", self.on_click)

        self.idx = 0  # start at top-right
        self.moving = False
        self.inside = False
        self.wp_sig, self.wp_pal, self.wp_check_at = None, None, 0.0      # wallpaper colours
        self.day_key, self.day_cache = None, dict(off=False, friday=False, names=[])
        self.dot_on, self.panel_buf, self.dot_item, self.dot_xy = False, None, None, (0, 0)
        self.flip_anim, self.flip_after = None, None
        self.dot_base, self.dot_base_key = None, None
        self.session = None    # the running timer / stopwatch / Pomodoro (a dict), or None
        self.pomo_round = 1
        self.eye_next = time.monotonic() + EYE_BREAK_MINUTES * 60
        self.toast = None
        self.ring_key, self.ring_base = None, None
        self.hot_down = {}
        self.hotkeys = [(TOGGLE_KEY, self.toggle_mode), (DESIGN_KEY, self.next_design),
                        (TIMER_KEY, self.hotkey_timer), (POMODORO_KEY, self.hotkey_pomodoro),
                        (CALENDAR_KEY, self.toggle_calendar), (WORLD_KEY, self.toggle_world),
                        (SETTINGS_KEY, self.open_settings)]
        self.cal = None        # the open calendar window (a dict), or None
        self.world = None      # the open world-clock window (a dict), or None
        self.settings_win = None
        self.tray = None
        self.user_hidden = False
        self.click_after = None
        self.hidden = False    # True while the clock is out of the way of a full-screen app
        self.fs_check_at = 0.0
        self.face_cache = {}   # the static part of the round clock, rendered once per design and size
        self.raster = False
        self.allow_raster = True
        self.dkind = "text"
        self.dface = None
        self.last_digits = None
        self.build()
        x, y = self.corner_xy(CORNERS[self.idx])
        r.geometry(f"{self.w}x{self.h}+{x}+{y}")

        self.tick()
        self.poll()
        self.session_tick()
        self.apply_tray()

    def on_callback_error(self, exc, val, tb):
        log("error in a window callback: " + "".join(traceback.format_exception(exc, val, tb)).strip()
            .replace("\n", " | ")[:1500])

    def save(self):
        save_state(dict(mode=self.mode, design=self.design, ddesign=self.ddesign, hide_fs=self.hide_fs,
                        timer_sec=self.last_timer_sec, eye=self.eye_on, holidays=self.hol_on, auto=self.auto_on,
                        startup_asked=self.startup_asked))

    # ---------- the two faces ----------
    def build(self):
        if self.wp_in_use():
            self.check_wallpaper(rebuild=False)       # make sure the colours match the current wallpaper
        self.canvas.delete("all")
        if self.mode == "analog":
            self.build_analog()
        else:
            self.build_digital()

    def build_digital(self):
        st = DSTYLES[self.ddesign] if (self.allow_raster and self.ddesign in DSTYLES) else DSTYLES["midnight"]
        try:
            self._build_digital(st, raster=self.allow_raster)
        except Exception:  # a drawing problem: plain canvas panel + text instead
            log_exc(f"digital design {self.ddesign}")
            self.canvas.delete("all")
            self._build_digital(DSTYLES["midnight"], raster=False)

    def _build_digital(self, st, raster):
        c, k = self.canvas, self.scale
        kind = st["kind"] if raster else "text"
        px, py, gap = (PAD_X, PAD_Y, LINE_GAP) if st.get("pad") is None else st["pad"]
        n = 6 if SHOW_SECONDS else 4
        sh = self.sub_font.metrics("linespace")
        widest = max(widest_sub_line(self.sub_font), widest_holiday_name(self.sub_font))
        sample = "88:88:88" if SHOW_SECONDS else "88:88"
        self.dkind, self.dface, self.last_digits, self.tile_items = kind, None, None, []
        self.flip_anim = None
        if self.flip_after:
            self.root.after_cancel(self.flip_after)
            self.flip_after = None
        self.dot_on, self.panel_buf, self.dot_item = False, None, None   # holiday dot starts off
        tiles, dots = [], []

        if kind == "seg":
            sg = st["seg"]
            nc = 2 if n == 6 else 1
            dh = sg["h"] * k
            total = n * sg["w"] * k + nc * sg["cw"] * k + (n - 1 + nc) * sg["gap"] * k
            self.w = int(round(max(total, widest) + 2 * px))
            self.h = int(round(py + dh + gap + sh + py))
            y_time, y_date = None, py + dh + gap + sh / 2
        else:
            fam = DSTYLES["midnight"]["time"] if not raster else st["time"]
            self.time_font = tf = pick_font(fam["fonts"], fam["size"])
            th = tf.metrics("linespace")
            if kind == "flip":
                fl = st["flip"]
                cap = int(round(fl["digit"] * k))
                tw_ = int(round(fl["tile_w"] * k))
                th_tile = int(round(fl["tile_h"] * k))
                th_tile += th_tile % 2                                  # an even height: the hinge is a row edge
                in_gap, pair_gap = int(round(3.2 * k)), int(round(11 * k))
                pairs = n // 2
                total = n * tw_ + pairs * in_gap + (pairs - 1) * pair_gap
                self.w = int(round(max(total, widest) + 2 * px))
                self.h = int(round(py + th_tile + gap + sh + py))
                x, ty = int(round((self.w - total) / 2.0)), int(round(py))
                for i in range(n):
                    tiles.append((x, ty, x + tw_, ty + th_tile))
                    x += tw_
                    if i % 2 == 0:
                        x += in_gap
                    elif i < n - 1:
                        dots += [(x + pair_gap / 2.0, ty + th_tile * 0.36), (x + pair_gap / 2.0, ty + th_tile * 0.64)]
                        x += pair_gap
                y_time, y_date = None, ty + th_tile + gap + sh / 2
            else:
                tw = max(tf.measure(sample), widest)
                self.w = int(round(tw + 2 * px))
                self.h = int(round(th + sh + 2 * py + gap))
                y_time, y_date = py + th / 2, py + th + gap + sh / 2
        c.config(width=self.w, height=self.h)
        self.dot_xy = (self.w / 2.0, max(4.5 * k, py * 0.5))              # top centre, in the padding

        if raster:                                    # smooth, anti-aliased panel (and LED / neon / flip digits)
            if kind == "flip":
                key = ("flip", self.ddesign, self.w, self.h, n)
                if key not in self.face_cache:
                    self.face_cache[key] = FlipFace(self.w, self.h, k, st, tiles, dots, cap)
                self.dface = self.face_cache[key]
                base = self.dface.base
            elif kind == "seg":
                key = ("seg", self.ddesign, self.w, self.h, n)
                if key not in self.face_cache:
                    self.face_cache[key] = SegmentFace(self.w, self.h, k, st, n, py)
                self.dface = self.face_cache[key]
                base = self.dface.base
            else:
                key = ("panel", self.ddesign, self.w, self.h, n)
                if key not in self.face_cache:
                    if kind == "flip":
                        self.face_cache[key] = render_flip_panel(self.w, self.h, k, st, tiles, dots)
                    else:
                        self.face_cache[key] = render_panel(self.w, self.h, k, st["panel"])
                base = self.face_cache[key]
            self.panel_buf = None if kind in ("seg", "flip") else base
            self.photo = tk.PhotoImage(width=self.w, height=self.h)
            self.photo.configure(data=ppm_bytes(base, self.w, self.h), format="PPM")
            c.create_image(0, 0, anchor="nw", image=self.photo)
        else:
            round_rect(c, 1, 1, self.w - 1, self.h - 1, 18, fill=BG, outline=BORDER, width=1)
            self.dot_item = c.create_oval(self.dot_xy[0] - 3.4 * k, self.dot_xy[1] - 3.4 * k,
                                          self.dot_xy[0] + 3.4 * k, self.dot_xy[1] + 3.4 * k,
                                          fill="#ff5648", outline="", state="hidden")

        if kind == "text":
            self.time_item = c.create_text(self.w / 2, y_time, text="", font=self.time_font,
                                           fill=st["time"]["color"])
        self.sub_item = c.create_text(self.w / 2, y_date, text="", font=self.sub_font, fill=st["date"])
        self.dstyle = st                              # countdown bar under the date line (timer / Pomodoro)
        bx0, bx1, by = self.w * 0.2, self.w * 0.8, self.h - max(4.5 * k, py * 0.42)
        self.bar = (bx0, bx1, by)
        lw = max(2, round(2 * k))
        self.bar_track = c.create_line(bx0, by, bx1, by, fill=st["track"], width=lw, capstyle="round",
                                       state="hidden")
        self.bar_fill = c.create_line(bx0, by, bx1, by, fill=st["accent"], width=lw, capstyle="round",
                                      state="hidden")

    def polar(self, radius, deg):
        """Point at `radius` from the centre of the round clock, `deg` clockwise from 12 o'clock."""
        return polar(self.cx, self.cy, radius, deg)

    def build_analog(self):
        c = self.canvas
        k = self.scale
        d = int(round(ANALOG_SIZE * k))
        self.w = self.h = d
        self.cx = self.cy = d / 2
        self.R = R = d / 2 - 1
        c.config(width=d, height=d)
        st = STYLES[self.design]
        self.raster = False
        if self.allow_raster:
            try:  # smooth, anti-aliased picture of the clock (drawn by render_face / render_hands)
                if (self.design, d) not in self.face_cache:
                    self.face_cache[(self.design, d)] = render_face(d, k, st)
                self.photo = tk.PhotoImage(width=d, height=d)
                c.create_image(0, 0, anchor="nw", image=self.photo)
                self.raster = True
            except Exception:
                log_exc(f"round design {self.design}")
                c.delete("all")
        if not self.raster:  # plain canvas lines (jagged edges) - only if the above ever fails
            self.build_analog_canvas()

        if ANALOG_SHOW_DATE:  # weekday + date, in the lower half of the face
            lh = self.date_font.metrics("linespace")
            y1 = self.cy + R * 0.22 + lh / 2
            self.day_item = c.create_text(self.cx, y1, text="", font=self.date_font, fill=st["date"])
            self.date_item = c.create_text(self.cx, y1 + lh, text="", font=self.date_font, fill=st["date"])
        sy = self.cy - R * 0.32 if ANALOG_SHOW_DATE else self.cy + R * 0.34
        self.sess_item = c.create_text(self.cx, sy, text="", font=self.date_font, fill=ACCENT, state="hidden")

    def build_analog_canvas(self):
        c, k, R = self.canvas, self.scale, self.R
        c.create_oval(1, 1, self.w - 1, self.h - 1, fill=BG, outline=BORDER, width=1)
        for i in range(60):
            major = i % 5 == 0
            x1, y1 = self.polar(R * 0.93, i * 6)
            x2, y2 = self.polar(R * (0.80 if major else 0.87), i * 6)
            c.create_line(x1, y1, x2, y2, fill=TIME_COLOR if major else SUB_COLOR,
                          width=max(1, round((2.2 if major else 1) * k)), capstyle="round")
        self.hour_hand = c.create_line(0, 0, 0, 0, fill=TIME_COLOR, capstyle="round",
                                       width=max(3, round(5 * k)))
        self.min_hand = c.create_line(0, 0, 0, 0, fill=TIME_COLOR, capstyle="round",
                                      width=max(2, round(3.5 * k)))
        self.sec_hand = c.create_line(0, 0, 0, 0, fill=ACCENT, capstyle="round",
                                      width=max(1, round(1.6 * k)),
                                      state="normal" if SHOW_SECONDS else "hidden")
        hub = max(3, round(4.5 * k))
        c.create_oval(self.cx - hub, self.cy - hub, self.cx + hub, self.cy + hub,
                      fill=ACCENT, outline="")

    def update_face(self, now):
        c = self.canvas
        if self.mode == "analog":
            smooth = SMOOTH_SECOND_HAND and SHOW_SECONDS
            s = now.second + (now.microsecond / 1e6 if smooth else 0.0)
            m = now.minute + s / 60.0
            h = (now.hour % 12) + m / 60.0
            info = self.session_info()
            self.dot_on = self.today_info(now)["off"]
            if self.raster:
                base = self.face_cache[(self.design, self.w)]
                if self.dot_on:                                # holiday dot below the centre
                    dk = (self.design, self.w)
                    if self.dot_base_key != dk:
                        db = bytearray(base)
                        draw_holiday_dot(db, self.w, self.w, self.cx, self.cy + 0.50 * self.R, self.scale)
                        self.dot_base, self.dot_base_key = db, dk
                    base = self.dot_base
                if info and info["frac"] is not None:          # countdown ring, redrawn once a second
                    key = (self.design, self.w, info["text"], info["phase"], self.dot_on)
                    if key != self.ring_key:
                        stl = STYLES[self.design]
                        rb = bytearray(base)
                        draw_progress_ring(rb, self.w, self.scale, self.R, stl.get("ring_r", 0.952), info["frac"],
                                           self.session_rgb(info),
                                           (0, 0, 0) if sum(stl["face"]["centre"]) > 450 else (255, 255, 255), 0.13)
                        self.ring_base, self.ring_key = rb, key
                    base = self.ring_base
                buf = render_hands(base, self.w, self.scale,
                                   STYLES[self.design], h * 30, m * 6, s * 6, SHOW_SECONDS)
                self.photo.configure(data=ppm_bytes(buf, self.w), format="PPM")
            else:
                R = self.R
                c.coords(self.hour_hand, self.cx, self.cy, *self.polar(R * 0.50, h * 30))
                c.coords(self.min_hand, self.cx, self.cy, *self.polar(R * 0.74, m * 6))
                if SHOW_SECONDS:
                    c.coords(self.sec_hand, *self.polar(-R * 0.16, s * 6), *self.polar(R * 0.84, s * 6))
            if info:
                c.itemconfig(self.sess_item, text=info["text"], fill=rgb_hex(self.session_rgb(info)), state="normal")
            else:
                c.itemconfig(self.sess_item, state="hidden")
            if ANALOG_SHOW_DATE:
                weekday, day, month = shamsi_parts(now)
                c.itemconfig(self.day_item, text=weekday)
                c.itemconfig(self.date_item, text=f"{day} {month}")
        else:
            t = now.strftime("%H:%M:%S" if SHOW_SECONDS else "%H:%M")
            hday = self.today_info(now)
            if hday["off"] != self.dot_on:                    # holiday dot on / off (changes at midnight)
                self.dot_on = hday["off"]
                self.paint_dot()
            if self.dkind == "text":
                c.itemconfig(self.time_item, text=t)
            else:
                digits = t.replace(":", "")
                if self.dkind == "flip":
                    self.flip_show(digits)
                elif digits != self.last_digits:   # LED / neon: new picture only when a digit changed
                    buf = self.dface.frame(digits)
                    if self.dot_on:
                        draw_holiday_dot(buf, self.w, self.h, self.dot_xy[0], self.dot_xy[1], self.scale)
                    self.photo.configure(data=ppm_bytes(buf, self.w, self.h), format="PPM")
                    self.last_digits = digits
            info = self.session_info()
            slot = int(time.monotonic())
            text = shamsi_line(now)
            color = self.dstyle["hol"] if hday["off"] else self.dstyle["date"]
            peeks = list(hday["names"]) + (world_lines(now) if WORLD_PEEK else [])
            if not info and peeks and slot % 10 >= 7:          # every 10 s, for 3 s: the occasion / a city's time
                text = peeks[(slot // 10) % len(peeks)]
            if info:
                col = rgb_hex(self.session_rgb(info))
                if not (SESSION_DATE_PEEK and slot % 10 >= 7):
                    text, color = f"{info['label']} {info['text']}", col
                if info["frac"] is not None:                  # countdown bar
                    bx0, bx1, by = self.bar
                    c.coords(self.bar_fill, bx0, by, bx0 + (bx1 - bx0) * info["frac"], by)
                    c.itemconfig(self.bar_fill, fill=col, state="normal")
                    c.itemconfig(self.bar_track, state="normal")
                else:
                    c.itemconfig(self.bar_fill, state="hidden")
                    c.itemconfig(self.bar_track, state="hidden")
            else:
                c.itemconfig(self.bar_fill, state="hidden")
                c.itemconfig(self.bar_track, state="hidden")
            c.itemconfig(self.sub_item, text=text, fill=color)

    # ---------- switch digital <-> analog ----------
    def refresh(self):
        """Rebuild the face after the style or the design changed, in the same corner."""
        self.save()
        self.build()
        x, y = self.corner_xy(CORNERS[self.idx])
        self.root.geometry(f"{self.w}x{self.h}+{x}+{y}")
        self.update_face(datetime.now(TEHRAN))
        self.inside = self.pointer_inside(x, y)  # don't glide away just because the box changed size

    def toggle_mode(self):
        self.mode = "digital" if self.mode == "analog" else "analog"
        self.refresh()

    def set_design(self, key):            # round clock
        if key not in STYLES:
            return
        self.design = key
        self.design_var.set(key)
        self.mode = "analog"  # a design only shows in its own style, so show it
        self.refresh()

    def set_ddesign(self, key):           # digital clock
        if key not in DSTYLES:
            return
        self.ddesign = key
        self.ddesign_var.set(key)
        self.mode = "digital"
        self.refresh()

    def next_design(self):
        """Next design of the style that is on screen."""
        if self.mode == "analog":
            order, cur, setter = STYLE_ORDER, self.design, self.set_design
        else:
            order, cur, setter = DSTYLE_ORDER, self.ddesign, self.set_ddesign
        i = order.index(cur) if cur in order else -1
        setter(order[(i + 1) % len(order)])

    def on_click(self, event):
        if not ctrl_pressed():
            return
        if shift_pressed():
            self.next_design()                           # Ctrl + Shift + click
        elif self.click_after is not None:               # a second click in time: Ctrl + double-click
            self.root.after_cancel(self.click_after)
            self.click_after = None
            self.toggle_calendar()
        else:                                            # Ctrl + click: switch style unless a 2nd click follows
            self.click_after = self.root.after(DOUBLE_CLICK_MS, self.single_click)

    def single_click(self):
        self.click_after = None
        self.toggle_mode()

    # ---------- position helpers ----------
    def corner_xy(self, corner):
        left, top, right, bottom = work_area(self.root)
        x = right - self.w - MARGIN if "right" in corner else left + MARGIN
        y = top + MARGIN if "top" in corner else bottom - self.h - MARGIN
        return x, y

    def pointer_inside(self, x=None, y=None):
        px, py = self.root.winfo_pointerxy()
        if x is None:
            x, y = self.root.winfo_x(), self.root.winfo_y()
        if self.mode == "analog":  # the round clock: only the circle counts, not its square corners
            r = self.w / 2
            return (px - (x + r)) ** 2 + (py - (y + r)) ** 2 <= r * r
        return x <= px < x + self.w and y <= py < y + self.h

    # ---------- hover -> next corner ----------
    def poll(self):
        for key, fn in self.hotkeys:               # Ctrl + Alt + <key> shortcuts
            down = hotkey_pressed(key)
            if down and not self.hot_down.get(key):
                fn()
            self.hot_down[key] = down
        if self.tray is not None:                 # what was chosen in the tray icon's menu
            try:
                while True:
                    self.handle_tray(self.tray.queue.get_nowait())
            except queue.Empty:
                pass
        t = time.monotonic()
        if t >= self.wp_check_at:                 # wallpaper changed? (only matters for the Wallpaper design)
            self.wp_check_at = t + 30
            if self.wp_in_use():
                self.check_wallpaper()
        if t >= self.auto_check_at:               # time-of-day design: look every 20 s
            self.auto_check_at = t + 20
            self.check_auto()
        if t >= self.fs_check_at:                 # ask Windows twice a second
            self.fs_check_at = t + 0.5
            self.check_fullscreen()
        if not self.moving and not self.hidden and not self.cal:
            inside = self.pointer_inside()
            if inside and not self.inside and FLEE_ON_HOVER and not ctrl_pressed():
                self.next_corner()
            self.inside = inside
        elif self.cal:
            self.inside = self.pointer_inside()          # no glide while the calendar is open
        self.root.after(40, self.poll)

    # ---------- timer / stopwatch / Pomodoro ----------
    def session_info(self):
        """What the clock should show about the running session, or None."""
        s = self.session
        if not s:
            return None
        now = time.monotonic()
        if s["kind"] == "stopwatch":
            el = s["base"] + ((now - s["start"]) if s["running"] else 0.0)
            return dict(label="کرنومتر" if s["running"] else "کرنومتر (مکث)", text=fmt_clock(el),
                        frac=None, phase="work")
        rem = max(0.0, s["end"] - now)
        if s["kind"] == "timer":
            label, phase = "تایمر", "work"
        else:
            label, phase = ("تمرکز" if s["phase"] == "work" else "استراحت"), s["phase"]
        return dict(label=label, text=fmt_clock(math.ceil(rem)), frac=rem / s["total"], phase=phase)

    def session_rgb(self, info):
        if info["phase"] != "work":
            return (111, 220, 154)                  # breaks are green
        if self.mode == "analog":
            return STYLES[self.design]["hands"]["second"]["color"]
        return hex_rgb(self.dstyle["accent"])

    def refresh_session(self):
        if not self.hidden:
            self.update_face(datetime.now(TEHRAN))

    def start_timer(self, secs):
        secs = max(1, int(secs))
        self.last_timer_sec = secs
        self.session = dict(kind="timer", total=float(secs), end=time.monotonic() + secs)
        self.save()
        self.refresh_session()

    def toggle_stopwatch(self):
        s = self.session
        if not s or s["kind"] != "stopwatch":
            self.session = dict(kind="stopwatch", base=0.0, start=time.monotonic(), running=True)
        elif s["running"]:
            s["base"] += time.monotonic() - s["start"]
            s["running"] = False
        else:
            s["start"], s["running"] = time.monotonic(), True
        self.refresh_session()

    def reset_stopwatch(self):
        if self.session and self.session["kind"] == "stopwatch":
            self.session = dict(kind="stopwatch", base=0.0, start=time.monotonic(), running=False)
            self.refresh_session()

    def start_pomodoro(self):
        self.pomo_round = 1
        self._pomo_phase("work")

    def _pomo_phase(self, phase):
        secs = {"work": POMODORO_WORK, "short": POMODORO_SHORT, "long": POMODORO_LONG}[phase] * 60
        self.session = dict(kind="pomodoro", phase=phase, round=self.pomo_round, total=float(secs),
                            end=time.monotonic() + secs)
        self.refresh_session()

    def stop_session(self):
        self.session = None
        self.refresh_session()

    def skip_phase(self):
        if self.session and self.session["kind"] == "pomodoro":
            self.finish_phase(quiet=True)

    def finish_phase(self, quiet=False):
        """Time is up (or the phase was skipped): pop-up + chime, and on to the next Pomodoro phase."""
        s = self.session
        if not s or s["kind"] == "stopwatch":
            return
        rounds = fa_num(POMODORO_ROUNDS)
        if s["kind"] == "timer":
            self.session = None
            title, msg, chime, accent = "تایمر تمام شد", f"زمان {dur_fa(s['total'])} به پایان رسید.", "done", "#ff7a59"
        elif s["phase"] == "work":
            nxt = "long" if s["round"] >= POMODORO_ROUNDS else "short"
            mins = POMODORO_LONG if nxt == "long" else POMODORO_SHORT
            title, chime, accent = "زمان استراحت!", "done", "#6fdc9a"
            msg = f"دور {fa_num(s['round'])} از {rounds} تمام شد. {fa_num(mins)} دقیقه استراحت کنید."
            self._pomo_phase(nxt)
        else:
            self.pomo_round = 1 if s["phase"] == "long" else s["round"] + 1
            title, chime, accent = "برگردیم سر کار", "back", "#ff7a59"
            msg = f"استراحت تمام شد. دور {fa_num(self.pomo_round)} از {rounds} شروع می‌شود."
            self._pomo_phase("work")
        self.refresh_session()
        if not quiet:
            self.show_toast(title, msg, accent=accent, chime=chime)

    def hotkey_timer(self):
        if self.session and self.session["kind"] == "timer":
            self.stop_session()
        else:
            self.start_timer(self.last_timer_sec)

    def hotkey_pomodoro(self):
        if self.session and self.session["kind"] == "pomodoro":
            self.stop_session()
        else:
            self.start_pomodoro()

    def on_eye_toggle(self):
        self.eye_on = bool(self.eye_var.get())
        self.eye_next = time.monotonic() + EYE_BREAK_MINUTES * 60
        self.save()

    def session_tick(self):
        """Every 0.2 s: is a timer / Pomodoro phase over?  is it time for an eye break?"""
        try:
            now = time.monotonic()
            s = self.session
            if s and s["kind"] in ("timer", "pomodoro") and now >= s["end"]:
                self.finish_phase()
            if self.eye_on and now >= self.eye_next:
                resting = s and s["kind"] == "pomodoro" and s["phase"] != "work"
                if self.hidden:                      # a full-screen app is on: ask again in a minute
                    self.eye_next = now + 60
                else:
                    self.eye_next = now + EYE_BREAK_MINUTES * 60
                    if not resting:
                        self.show_toast("استراحت چشم",
                                        f"{fa_num(EYE_BREAK_SECONDS)} ثانیه به نقطه‌ای دور نگاه کنید.",
                                        seconds=EYE_BREAK_SECONDS, accent="#5fd6c8", chime="eye")
        except Exception:
            log_exc("timers")
        self.root.after(200, self.session_tick)

    # ---------- custom timer length ----------
    def ask_timer(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("Timer  |  تایمر")
        dlg.attributes("-topmost", True)
        dlg.resizable(False, False)
        tk.Label(dlg, text="Minutes (25), m:ss (1:30), 90s, 2h\nدقیقه، m:ss، ۹۰s یا ۲h", justify="center",
                 font=("Segoe UI", 10)).pack(padx=18, pady=(14, 6))
        ent = tk.Entry(dlg, justify="center", font=("Segoe UI", 14), width=12)
        last = self.last_timer_sec
        ent.insert(0, str(last // 60) if last % 60 == 0 else fmt_clock(last))
        ent.pack(padx=18, pady=4)
        ent.select_range(0, "end")

        def ok(event=None):
            secs = parse_duration(ent.get())
            if secs is None:
                ent.configure(bg="#ffd6d6")
                return
            dlg.destroy()
            self.start_timer(secs)

        row = tk.Frame(dlg)
        row.pack(pady=(8, 14))
        tk.Button(row, text="OK", width=8, command=ok).pack(side="left", padx=4)
        tk.Button(row, text="Cancel", width=8, command=dlg.destroy).pack(side="left", padx=4)
        dlg.bind("<Return>", ok)
        dlg.bind("<Escape>", lambda e: dlg.destroy())
        dlg.update_idletasks()
        sw, sh_ = dlg.winfo_screenwidth(), dlg.winfo_screenheight()
        dlg.geometry(f"+{(sw - dlg.winfo_reqwidth()) // 2}+{(sh_ - dlg.winfo_reqheight()) // 3}")
        ent.focus_force()

    # ---------- pop-up message ("toast") next to the clock ----------
    def show_toast(self, title, message, seconds=None, accent="#ff7a59", chime=None):
        self.close_toast()
        if chime:
            play_chime(chime)
        k = self.scale
        seconds = float(seconds or TOAST_SECONDS)
        top = tk.Toplevel(self.root)
        top.withdraw()
        top.overrideredirect(True)
        top.attributes("-topmost", True)
        top.configure(bg=KEY)
        try:
            top.attributes("-transparentcolor", KEY)
            top.attributes("-alpha", 0.98)
        except tk.TclError:
            pass
        W, pad = int(round(300 * k)), int(round(16 * k))
        cv = tk.Canvas(top, bg=KEY, highlightthickness=0, bd=0, width=W, height=int(100 * k))
        cv.pack()
        tfont = tkfont.Font(family=self.sub_font.actual("family"), size=SUB_FONT_SIZE + 1, weight="bold")
        t_item = cv.create_text(W - pad, pad, text=title, font=tfont, fill="#ffffff", anchor="ne",
                                justify="right", width=W - 2 * pad)
        m_item = cv.create_text(W - pad, cv.bbox(t_item)[3] + 5 * k, text=message, font=self.sub_font,
                                fill="#c8cfdf", anchor="ne", justify="right", width=W - 2 * pad)
        H = int(round(cv.bbox(m_item)[3] + pad + 10 * k))
        cv.config(height=H)
        panel = render_panel(W, H, k, dict(radius=14, top=(36, 41, 56), bottom=(22, 25, 34), gloss=0.07,
                                           border=[((255, 255, 255), 1.0, 0.16)]))
        photo = tk.PhotoImage(width=W, height=H)
        photo.configure(data=ppm_bytes(panel, W, H), format="PPM")
        cv.tag_lower(cv.create_image(0, 0, anchor="nw", image=photo))
        bx0, bx1, by = pad, W - pad, H - pad * 0.62        # bar that runs down while the message stays
        lw = max(2, round(2 * k))
        cv.create_line(bx0, by, bx1, by, fill="#323849", width=lw, capstyle="round")
        fill = cv.create_line(bx0, by, bx1, by, fill=accent, width=lw, capstyle="round")
        corner = CORNERS[self.idx]                          # on the side of the clock that has room
        cx0, cy0 = self.corner_xy(corner)
        x = cx0 + self.w - W if "right" in corner else cx0
        y = cy0 + self.h + int(8 * k) if "top" in corner else cy0 - H - int(8 * k)
        left, top_, right, bottom = work_area(self.root)
        x, y = max(left + 4, min(x, right - W - 4)), max(top_ + 4, min(y, bottom - H - 4))
        top.geometry(f"{W}x{H}+{x}+{y}")
        top.deiconify()
        cv.bind("<Button-1>", lambda e: self.close_toast())  # click = dismiss
        self.toast = dict(win=top, cv=cv, photo=photo, fill=fill, bx0=bx0, bx1=bx1, by=by,
                          t0=time.monotonic(), seconds=seconds, after=None)
        self.toast_step()

    def toast_step(self):
        t = self.toast
        if not t:
            return
        el = time.monotonic() - t["t0"]
        if el >= t["seconds"]:
            self.close_toast()
            return
        t["cv"].coords(t["fill"], t["bx0"], t["by"],
                       t["bx0"] + (t["bx1"] - t["bx0"]) * (1.0 - el / t["seconds"]), t["by"])
        t["after"] = self.root.after(100, self.toast_step)

    def close_toast(self):
        t, self.toast = self.toast, None
        if not t:
            return
        try:
            if t["after"]:
                self.root.after_cancel(t["after"])
            t["win"].destroy()
        except tk.TclError:
            pass

    # ---------- tray icon ----------
    TRAY_ITEMS = [(1, "Settings…  |  تنظیمات…"), (2, "Show / hide the clock  |  نمایش / پنهان کردن"),
                  (3, "Switch style  |  تغییر حالت"), (4, "Next design  |  طرح بعدی"), None,
                  (5, "Calendar  |  تقویم"), (6, "World clock  |  ساعت جهانی"), (7, "Pomodoro  |  پومودورو"), None,
                  (9, "Exit  |  خروج")]

    def tray_items(self):
        keys = {1: SETTINGS_KEY, 3: TOGGLE_KEY, 4: DESIGN_KEY, 5: CALENDAR_KEY, 6: WORLD_KEY, 7: POMODORO_KEY}
        return [it if it is None or not keys.get(it[0]) else (it[0], f"{it[1]}\t{shortcut_text(keys[it[0]])}")
                for it in self.TRAY_ITEMS]

    def apply_tray(self):
        """Create or remove the notification-area icon according to the TRAY_ICON setting (Windows only)."""
        if TRAY_ICON and self.tray is None and sys.platform == "win32":
            self.tray = TrayIcon("ساعت شناور  |  Floating clock", find_icon(), self.tray_items())
        elif not TRAY_ICON and self.tray is not None:
            self.tray.stop()
            self.tray = None

    def handle_tray(self, cmd):
        action = {1: self.open_settings, 2: self.toggle_visible, 3: self.toggle_mode, 4: self.next_design,
                  5: self.toggle_calendar, 6: self.toggle_world, 7: self.hotkey_pomodoro, 9: self.quit_app}.get(cmd)
        if action:
            action()

    def toggle_visible(self):
        self.user_hidden = not self.user_hidden
        self.check_fullscreen()

    # ---------- Settings window ----------
    def set_mode(self, value):
        if value in ("digital", "analog") and value != self.mode:
            self.mode = value
            self.refresh()

    def set_option(self, name, value):
        """Change one setting of SETTING_SPECS now and remember it."""
        value = set_override(name, value)
        if name == "ALPHA":
            try:
                self.root.attributes("-alpha", value)
            except tk.TclError:
                pass
        elif name in ("ANALOG_SIZE", "SHOW_SECONDS", "PERSIAN_DIGITS"):
            self.refresh()
        elif name == "TRAY_ICON":
            self.apply_tray()
        elif name == "EYE_BREAK_MINUTES":
            self.eye_next = time.monotonic() + EYE_BREAK_MINUTES * 60
        elif name == "WORLD_CLOCKS" and self.world:
            self.close_world()
            self.open_world()
        return value

    def open_settings(self):
        win = self.settings_win
        try:
            if win is not None and win.winfo_exists():
                win.deiconify()
                win.lift()
                win.focus_force()
                return
        except tk.TclError:
            pass
        from tkinter import ttk
        win = self.settings_win = tk.Toplevel(self.root)
        win.title("تنظیمات ساعت  |  Clock settings")
        win.resizable(False, False)
        fam = self.sub_font.actual("family")
        lf = tkfont.Font(family=fam, size=10)
        ttk.Style(win).configure("TNotebook.Tab", font=(fam, 10), padding=(10, 4))
        nb = ttk.Notebook(win)
        nb.pack(fill="both", expand=True, padx=10, pady=(10, 4))

        def page(title):
            f = ttk.Frame(nb, padding=(14, 12))
            f.columnconfigure(0, weight=1)
            nb.add(f, text=title)
            return f

        def row(f, r, label):
            ttk.Label(f, text=label, font=lf, anchor="e", justify="right").grid(
                row=r, column=1, sticky="e", padx=(16, 0), pady=5)

        def check(f, r, label, var, command):
            row(f, r, label)
            ttk.Checkbutton(f, variable=var, command=command).grid(row=r, column=0, sticky="w", pady=5)

        def opt_check(f, r, label, name):
            var = tk.BooleanVar(value=bool(globals()[name]))
            check(f, r, label, var, lambda: self.set_option(name, var.get()))

        def spin(f, r, label, name):
            lo, hi = SETTING_SPECS[name][1], SETTING_SPECS[name][2]
            var = tk.StringVar(value=str(globals()[name]))
            row(f, r, label)
            sp = ttk.Spinbox(f, from_=lo, to=hi, width=6, textvariable=var, justify="center")
            sp.grid(row=r, column=0, sticky="w", pady=5)

            def apply(event=None):
                try:
                    self.set_option(name, int(var.get()))
                except ValueError:
                    pass
                var.set(str(globals()[name]))
            sp.configure(command=apply)
            sp.bind("<Return>", apply)
            sp.bind("<FocusOut>", apply)

        def slider(f, r, label, name, lo, hi, scale, fmt, live=None):
            row(f, r, label)
            box = ttk.Frame(f)
            box.grid(row=r, column=0, sticky="w", pady=5)
            val = tk.DoubleVar(value=globals()[name] * scale)
            lab = ttk.Label(box, width=7, anchor="e", text=fmt(val.get()))

            def moved(v):
                lab.config(text=fmt(float(v)))
                if live:
                    live(float(v))
            sc = ttk.Scale(box, from_=lo, to=hi, variable=val, length=170, command=moved)
            sc.pack(side="left")
            lab.pack(side="left", padx=6)
            sc.bind("<ButtonRelease-1>", lambda e: self.set_option(name, val.get() / scale))

        # --- look ---
        p1 = page("ظاهر")
        row(p1, 0, "حالت ساعت")
        mode_var = tk.StringVar(value=self.mode)
        fr = ttk.Frame(p1)
        fr.grid(row=0, column=0, sticky="w")
        for val, text in (("digital", "دیجیتال"), ("analog", "گرد")):
            ttk.Radiobutton(fr, text=text, value=val, variable=mode_var,
                            command=lambda: self.set_mode(mode_var.get())).pack(side="left", padx=6)

        def design_box(r, label, order, table, current, setter):
            row(p1, r, label)
            cb = ttk.Combobox(p1, values=[table[k]["title"] for k in order], state="readonly", width=24)
            cb.current(order.index(current))
            cb.grid(row=r, column=0, sticky="w", pady=5)
            cb.bind("<<ComboboxSelected>>", lambda e: setter(order[cb.current()]))
            return cb
        dbox = design_box(1, "طرح دیجیتال", DSTYLE_ORDER, DSTYLES, self.ddesign, lambda k: self.apply_designs(None, k))
        abox = design_box(2, "طرح ساعت گرد", STYLE_ORDER, STYLES, self.design, lambda k: self.apply_designs(k, None))
        check(p1, 3, "طرح خودکار بر اساس ساعت روز", self.auto_var, self.on_auto_toggle)
        slider(p1, 4, "شفافیت", "ALPHA", 30, 100, 100, lambda v: f"{int(v)}%",
               live=lambda v: self.root.attributes("-alpha", v / 100.0))
        slider(p1, 5, "اندازه‌ی ساعت گرد", "ANALOG_SIZE", 110, 340, 1, lambda v: f"{int(v)} px")
        opt_check(p1, 6, "نمایش ثانیه", "SHOW_SECONDS")
        opt_check(p1, 7, "عقربه‌ی ثانیه‌ی روان", "SMOOTH_SECOND_HAND")
        opt_check(p1, 8, "انیمیشن ورق‌خوردن (طرح Flip)", "FLIP_ANIMATION")
        opt_check(p1, 9, "رقم فارسی در تاریخ", "PERSIAN_DIGITS")
        check(p1, 10, "علامت‌گذاری جمعه‌ها و تعطیلات", self.hol_var, self.on_hol_toggle)

        def sync(event=None):                 # the window may be open while a design is changed with a shortcut
            try:
                mode_var.set(self.mode)
                dbox.current(DSTYLE_ORDER.index(self.ddesign))
                abox.current(STYLE_ORDER.index(self.design))
            except (tk.TclError, ValueError):
                pass
        win.bind("<FocusIn>", sync)

        # --- behaviour ---
        p2 = page("رفتار")
        opt_check(p2, 0, "ساعت وقتی موس نزدیک می‌شود کنار می‌رود", "FLEE_ON_HOVER")
        check(p2, 1, "پنهان شدن در تمام‌صفحه", self.hide_var, self.on_hide_toggle)
        check(p2, 2, "اجرا با ویندوز", self.startup_var, self.on_startup_toggle)
        opt_check(p2, 3, "آیکون کنار ساعت ویندوز (Tray)", "TRAY_ICON")
        opt_check(p2, 4, "صدای زنگ با پیام‌ها", "TIMER_SOUND")
        opt_check(p2, 5, "نمایش تاریخ در هنگام تایمر", "SESSION_DATE_PEEK")
        spin(p2, 6, "ماندن پیام‌ها (ثانیه)", "TOAST_SECONDS")

        # --- timers ---
        p3 = page("زمان‌سنج")
        spin(p3, 0, "پومودورو: تمرکز (دقیقه)", "POMODORO_WORK")
        spin(p3, 1, "پومودورو: استراحت کوتاه (دقیقه)", "POMODORO_SHORT")
        spin(p3, 2, "پومودورو: استراحت بلند (دقیقه)", "POMODORO_LONG")
        spin(p3, 3, "پومودورو: تعداد دور", "POMODORO_ROUNDS")
        check(p3, 4, "یادآور استراحت چشم", self.eye_var, self.on_eye_toggle)
        spin(p3, 5, "فاصله‌ی یادآوری (دقیقه)", "EYE_BREAK_MINUTES")
        spin(p3, 6, "مدت استراحت چشم (ثانیه)", "EYE_BREAK_SECONDS")

        # --- world clock ---
        p4 = page("ساعت جهانی")
        opt_check(p4, 0, "نمایش گاه‌به‌گاه ساعت شهرها روی خط تاریخ", "WORLD_PEEK")
        ttk.Label(p4, text="شهرها (تا ۸ شهر)", font=lf).grid(row=1, column=1, sticky="e", pady=(8, 2))
        grid = ttk.Frame(p4)
        grid.grid(row=2, column=0, columnspan=2, sticky="e")
        city_vars = {}

        def city_changed(key):
            chosen = [c for c in CITIES if city_vars[c].get()]
            if len(chosen) > 8:
                city_vars[key].set(False)
                return
            self.set_option("WORLD_CLOCKS", chosen)
        for i, key in enumerate(CITIES):
            city_vars[key] = tk.BooleanVar(value=key in WORLD_CLOCKS)
            ttk.Label(grid, text=CITIES[key][0], font=lf, anchor="e", width=11).grid(row=i // 3, column=(i % 3) * 2 + 1,
                                                                                   sticky="e", padx=(2, 0))
            ttk.Checkbutton(grid, variable=city_vars[key], command=lambda k=key: city_changed(k)).grid(
                row=i // 3, column=(i % 3) * 2, sticky="w", padx=(10, 0))

        # --- about ---
        p5 = page("درباره")
        about = (f"ساعت شناور تهران — نسخه {VERSION}\n\n"
                 "نگه داشتن Ctrl روی ساعت آن را ثابت نگه می‌دارد:\n"
                 "Ctrl + کلیک: تغییر حالت      Ctrl + دابل‌کلیک: تقویم\n"
                 "Ctrl + Shift + کلیک: طرح بعدی\n\n"
                 f"Ctrl + Alt + {TOGGLE_KEY}: تغییر حالت      {DESIGN_KEY}: طرح بعدی\n"
                 f"{CALENDAR_KEY}: تقویم      {WORLD_KEY}: ساعت جهانی      {SETTINGS_KEY}: تنظیمات\n"
                 f"{TIMER_KEY}: تایمر      {POMODORO_KEY}: پومودورو\n\n"
                 "فونت شبنم، با مجوز SIL Open Font License")
        ttk.Label(p5, text=about, font=lf, justify="right", anchor="e").grid(row=0, column=0, sticky="e")
        ttk.Button(p5, text="گزارش عیب‌یابی…", command=lambda: show_diagnostics(win, self)).grid(
            row=1, column=0, sticky="e", pady=(10, 0))

        def reset():
            reset_overrides()
            self.refresh()
            self.close_world()
            win.destroy()
            self.open_settings()
        bottom = ttk.Frame(win)
        bottom.pack(fill="x", padx=10, pady=(2, 10))
        ttk.Button(bottom, text="بستن", command=win.destroy).pack(side="right")
        ttk.Button(bottom, text="بازگشت به پیش‌فرض", command=reset).pack(side="left")
        win.update_idletasks()
        win.geometry(f"+{(win.winfo_screenwidth() - win.winfo_reqwidth()) // 2}"
                     f"+{(win.winfo_screenheight() - win.winfo_reqheight()) // 3}")

    # ---------- world clock ----------
    def toggle_world(self):
        if self.world:
            self.close_world()
        else:
            self.open_world()

    def open_world(self):
        keys = [c for c in WORLD_CLOCKS if c in CITIES] or ["utc"]
        k, th = self.scale, self.calendar_theme()
        W, pad = int(round(250 * k)), 14 * k
        head_h, row_h = 30 * k, 31 * k
        H = int(round(pad + head_h + len(keys) * row_h + pad * 0.6))
        top = tk.Toplevel(self.root)
        top.withdraw()
        top.overrideredirect(True)
        top.attributes("-topmost", True)
        top.configure(bg=KEY)
        try:
            top.attributes("-transparentcolor", KEY)
            top.attributes("-alpha", 0.98)
        except tk.TclError:
            pass
        cv = tk.Canvas(top, bg=KEY, highlightthickness=0, bd=0, width=W, height=H)
        cv.pack()
        fam = self.sub_font.actual("family")
        f_title = tkfont.Font(family=fam, size=SUB_FONT_SIZE + 1, weight="bold")
        f_time = tkfont.Font(family=fam, size=SUB_FONT_SIZE + 2, weight="bold")
        f_small = tkfont.Font(family=fam, size=max(8, SUB_FONT_SIZE - 3))
        buf = render_panel(W, H, k, th["panel"])
        for i in range(len(keys) - 1):                                   # thin lines between the rows
            y = pad + head_h + (i + 1) * row_h
            draw_bar(buf, W, H, pad, y, W - pad, y, 0.5 * k, th["dim"], 0.22)
        photo = tk.PhotoImage(width=W, height=H)
        photo.configure(data=ppm_bytes(buf, W, H), format="PPM")
        cv.create_image(0, 0, anchor="nw", image=photo)
        cv.create_text(W / 2, pad + head_h / 2 - 2 * k, text="ساعت جهانی", font=f_title, fill=rgb_hex(th["text"]))
        rows = []
        for i, key in enumerate(keys):
            y = pad + head_h + (i + 0.5) * row_h
            cv.create_text(W - pad, y, text=CITIES[key][0], font=self.sub_font, fill=rgb_hex(th["text"]), anchor="e")
            t = cv.create_text(pad, y, text="", font=f_time, fill=rgb_hex(th["accent"]), anchor="w")
            tag = cv.create_text(pad + f_time.measure("00:00") + 8 * k, y, text="", font=f_small,
                                 fill=rgb_hex(th["dim"]), anchor="w")
            rows.append((key, t, tag))
        corner = CORNERS[self.idx]
        cx0, cy0 = self.corner_xy(corner)
        x = cx0 + self.w - W if "right" in corner else cx0
        y = cy0 + self.h + int(8 * k) if "top" in corner else cy0 - H - int(8 * k)
        left, top_, right, bottom = work_area(self.root)
        top.geometry(f"{W}x{H}+{max(left + 4, min(x, right - W - 4))}+{max(top_ + 4, min(y, bottom - H - 4))}")
        top.deiconify()
        self.world = dict(win=top, cv=cv, photo=photo, rows=rows, after=None, born=time.monotonic())
        cv.bind("<Button-3>", lambda e: self.close_world())
        cv.bind("<Button-1>", lambda e: self.close_world())
        top.bind("<Escape>", lambda e: self.close_world())
        self.world_tick()

    def world_tick(self):
        w = self.world
        if not w:
            return
        now = datetime.now(TEHRAN)
        for key, t, tag in w["rows"]:
            local = city_time(key, now)
            diff = (local.date() - now.replace(tzinfo=None).date()).days
            w["cv"].itemconfig(t, text=f"{local:%H:%M}")
            w["cv"].itemconfig(tag, text="فردا" if diff > 0 else ("دیروز" if diff < 0 else ""))
        if time.monotonic() - w["born"] > 600:                 # closes itself after ten minutes
            self.close_world()
            return
        w["after"] = self.root.after(1000, self.world_tick)

    def close_world(self):
        w, self.world = self.world, None
        if not w:
            return
        try:
            if w["after"]:
                self.root.after_cancel(w["after"])
            w["win"].destroy()
        except tk.TclError:
            pass

    # ---------- leaving ----------
    def quit_app(self):
        for fn in (self.close_calendar, self.close_world, self.close_toast):
            try:
                fn()
            except Exception:
                pass
        if self.tray:
            try:
                self.tray.stop()
            except Exception:
                pass
        self.root.destroy()

    # ---------- mini Shamsi calendar ----------
    def toggle_calendar(self):
        if self.cal:
            self.close_calendar()
        else:
            self.open_calendar()

    def calendar_theme(self):
        """Colours of the calendar, taken from the design that is on screen."""
        def rgb(x):
            return hex_rgb(x) if isinstance(x, str) else tuple(x)
        if self.mode == "analog":
            stl = STYLES[self.design]
            fc = stl["face"]
            light = sum(fc["centre"]) > 450
            panel = dict(radius=16, top=fc["centre"], bottom=fc["edge"], border=[(stl["rim"][0][0], 1.2)])
            text, accent = stl["hands"]["hour"]["color"], stl["hands"]["second"]["color"]
            dim, hol = stl["date"], ("#d62828" if light else "#ff6b5f")
        else:
            stl = DSTYLES[self.ddesign]
            panel = stl["panel"]
            light = sum(panel["top"]) > 450
            text = stl["time"]["color"] if "time" in stl else stl["seg"]["color"]
            accent, dim, hol = stl["accent"], stl["date"], stl["hol"]
        accent = rgb(accent)
        lum = 0.299 * accent[0] + 0.587 * accent[1] + 0.114 * accent[2]
        return dict(panel=panel, text=rgb(text), dim=rgb(dim), hol=rgb(hol), accent=accent,
                    today_text=(24, 26, 32) if lum > 150 else (255, 255, 255))

    def open_calendar(self):
        k = self.scale
        th = self.calendar_theme()
        W = int(round(292 * k))
        pad = 14 * k
        cw, ch = (W - 2 * pad) / 7.0, 29 * k
        y_head, head_h = pad - 2 * k, 34 * k
        y_names = y_head + head_h
        y_grid = y_names + 22 * k
        y_foot = y_grid + 6 * ch + 4 * k
        H = int(round(y_foot + 46 * k + pad * 0.5))
        top = tk.Toplevel(self.root)
        top.withdraw()
        top.overrideredirect(True)
        top.attributes("-topmost", True)
        top.configure(bg=KEY)
        try:
            top.attributes("-transparentcolor", KEY)
            top.attributes("-alpha", 0.98)
        except tk.TclError:
            pass
        cv = tk.Canvas(top, bg=KEY, highlightthickness=0, bd=0, width=W, height=H)
        cv.pack()
        fam = self.sub_font.actual("family")
        f_title = tkfont.Font(family=fam, size=SUB_FONT_SIZE + 2, weight="bold")
        f_small = tkfont.Font(family=fam, size=max(8, SUB_FONT_SIZE - 2))
        base = render_panel(W, H, k, th["panel"])
        photo = tk.PhotoImage(width=W, height=H)
        photo.configure(data=ppm_bytes(base, W, H), format="PPM")
        cv.create_image(0, 0, anchor="nw", image=photo)
        now = datetime.now(TEHRAN)
        jy, jm, jd = gregorian_to_jalali(now.year, now.month, now.day)
        cal = dict(win=top, cv=cv, photo=photo, base=base, th=th, W=W, H=H, pad=pad, cw=cw, ch=ch,
                   y_head=y_head, head_h=head_h, y_names=y_names, y_grid=y_grid, y_foot=y_foot,
                   jy=jy, jm=jm, today=(jy, jm, jd), hover=None, sel=None, days=[], first=0, n=30,
                   f_day=self.sub_font, f_small=f_small, after=None)
        self.cal = cal
        cal["title"] = cv.create_text(W / 2, y_head + head_h / 2, text="", font=f_title, fill=rgb_hex(th["text"]))
        for col, letter in enumerate("شیدسچپج"):          # Saturday is the rightmost column
            cv.create_text(W - pad - (col + 0.5) * cw, y_names + 10 * k, text=letter, font=f_small,
                           fill=rgb_hex(th["hol"] if col == 6 else th["dim"]))
        lh = self.sub_font.metrics("linespace")
        cal["f_p"] = cv.create_text(W - pad, y_foot + 4 * k, text="", font=self.sub_font,
                                    fill=rgb_hex(th["text"]), anchor="ne")
        cal["f_g"] = cv.create_text(pad, y_foot + 7 * k, text="", font=f_small, fill=rgb_hex(th["dim"]), anchor="nw")
        cal["f_n"] = cv.create_text(W - pad, y_foot + 7 * k + lh, text="", font=f_small,
                                    fill=rgb_hex(th["hol"]), anchor="ne")
        corner = CORNERS[self.idx]                          # beside the clock, on the side that has room
        cx0, cy0 = self.corner_xy(corner)
        x = cx0 + self.w - W if "right" in corner else cx0
        y = cy0 + self.h + int(8 * k) if "top" in corner else cy0 - H - int(8 * k)
        left, top_, right, bottom = work_area(self.root)
        x, y = max(left + 4, min(x, right - W - 4)), max(top_ + 4, min(y, bottom - H - 4))
        top.geometry(f"{W}x{H}+{x}+{y}")
        self.cal_fill()
        self.cal_draw()
        top.deiconify()
        cv.bind("<Motion>", self.cal_motion)
        cv.bind("<Leave>", lambda e: self.cal_set_hover(None))
        cv.bind("<Button-1>", self.cal_click)
        cv.bind("<Button-3>", lambda e: self.close_calendar())
        for ev in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            cv.bind(ev, self.cal_wheel)
        top.bind("<Escape>", lambda e: self.close_calendar())
        top.bind("<Left>", lambda e: self.cal_move(1))       # in a right-to-left calendar "next" is on the left
        top.bind("<Right>", lambda e: self.cal_move(-1))
        top.bind("<Prior>", lambda e: self.cal_move(-12))
        top.bind("<Next>", lambda e: self.cal_move(12))
        top.bind("<Home>", lambda e: self.cal_today())
        top.bind("<FocusOut>", lambda e: self.root.after(150, self.cal_focus_check))
        try:
            top.focus_force()
        except tk.TclError:
            pass
        self.cal_touch()

    def cal_touch(self):
        """Close the calendar by itself after 90 s without use."""
        c = self.cal
        if not c:
            return
        if c["after"]:
            self.root.after_cancel(c["after"])
        c["after"] = self.root.after(90000, self.close_calendar)

    def cal_focus_check(self):
        c = self.cal
        if c and c["win"].focus_displayof() is None:
            self.close_calendar()

    def close_calendar(self):
        c, self.cal = self.cal, None
        if not c:
            return
        try:
            if c["after"]:
                self.root.after_cancel(c["after"])
            c["win"].destroy()
        except tk.TclError:
            pass
        self.inside = self.pointer_inside()

    def cal_fill(self):
        """(Re)build the day numbers of the month on show."""
        c, k, th = self.cal, self.scale, self.cal["th"]
        jy, jm = c["jy"], c["jm"]
        n = jalali_month_length(jy, jm)
        first = (datetime(*jalali_to_gregorian(jy, jm, 1)).weekday() + 2) % 7   # Saturday = 0
        c["first"], c["n"], c["days"] = first, n, []
        cv = c["cv"]
        cv.delete("d")
        cv.itemconfig(c["title"], text=f"{MONTHS_FA[jm - 1]} {fa_num(jy)}")
        for d in range(1, n + 1):
            idx = first + d - 1
            col, row = idx % 7, idx // 7
            g = jalali_to_gregorian(jy, jm, d)
            info = day_info(datetime(g[0], g[1], g[2], 12))
            c["days"].append(dict(d=d, col=col, row=row, info=info, greg=g))
            color = th["today_text"] if (jy, jm, d) == c["today"] else (th["hol"] if info["off"] else th["text"])
            cv.create_text(c["W"] - c["pad"] - (col + 0.5) * c["cw"], c["y_grid"] + (row + 0.5) * c["ch"] - 1 * k,
                           text=fa_num(d), font=c["f_day"], fill=rgb_hex(color), tags="d")

    def cal_draw(self):
        """Repaint the calendar picture (highlights, today, holiday dots) and the footer."""
        c, k, th = self.cal, self.scale, self.cal["th"]
        W, H, pad, cw, ch = c["W"], c["H"], c["pad"], c["cw"], c["ch"]
        buf = bytearray(c["base"])
        yl = c["y_names"] + 20 * k
        draw_bar(buf, W, H, pad, yl, W - pad, yl, 0.5 * k, th["dim"], 0.28)
        yc = c["y_head"] + c["head_h"] / 2
        for kind, cx, dirn in (("next", pad + 9 * k, -1), ("prev", W - pad - 9 * k, 1)):   # month arrows
            col = th["text"] if c["hover"] == (kind,) else th["dim"]
            draw_capsule(buf, W, H, cx - dirn * 3 * k, yc - 5.5 * k, cx + dirn * 3 * k, yc, 1.2 * k, col)
            draw_capsule(buf, W, H, cx + dirn * 3 * k, yc, cx - dirn * 3 * k, yc + 5.5 * k, 1.2 * k, col)
        for dd in c["days"]:
            d = dd["d"]
            x1 = W - pad - dd["col"] * cw
            x0 = x1 - cw
            y0 = c["y_grid"] + dd["row"] * ch
            y1 = y0 + ch
            absd = (c["jy"], c["jm"], d)
            is_sel, hov = c["sel"] == absd, c["hover"] == ("day", d)
            if is_sel or hov:
                fill_round_rect(buf, W, H, x0 + 2 * k, y0 + 2 * k, x1 - 2 * k, y1 - 2 * k, 7 * k,
                                lambda v: th["text"], 0.22 if is_sel else 0.12)
            today = absd == c["today"]
            if today:
                draw_disk(buf, W, H, (x0 + x1) / 2, (y0 + y1) / 2 - 1 * k, 0.42 * min(cw, ch), th["accent"])
            if dd["info"]["names"]:                       # a small dot under the number of a holiday
                draw_disk(buf, W, H, (x0 + x1) / 2, y0 + ch * 0.84, 1.7 * k, th["today_text"] if today else th["hol"])
        c["photo"].configure(data=ppm_bytes(buf, W, H), format="PPM")
        self.cal_footer()

    def cal_footer(self):
        c, th = self.cal, self.cal["th"]
        cv, jy, jm = c["cv"], c["jy"], c["jm"]
        target = None
        if c["hover"] and c["hover"][0] == "day":
            target = c["hover"][1]
        elif c["sel"] and c["sel"][:2] == (jy, jm):
            target = c["sel"][2]
        elif c["today"][:2] == (jy, jm):
            target = c["today"][2]
        if target:
            dd = c["days"][target - 1]
            g = dd["greg"]
            wd = datetime(g[0], g[1], g[2]).weekday()
            p = f"{WEEKDAYS_FA[wd]} {fa_num(target)} {MONTHS_FA[jm - 1]} {fa_num(jy)}"
            gtxt = f"{g[2]} {GREG_MON[g[1] - 1]} {g[0]}"
            names = "، ".join(dd["info"]["names"])
            if not names and dd["info"]["friday"]:
                names = "جمعه، تعطیل هفتگی"
        else:
            p, names = f"{MONTHS_FA[jm - 1]} {fa_num(jy)}", ""
            g1, g2 = c["days"][0]["greg"], c["days"][-1]["greg"]
            gtxt = f"{GREG_MON[g1[1] - 1]} – {GREG_MON[g2[1] - 1]} {g2[0]}"
        cv.itemconfig(c["f_p"], text=p)
        cv.itemconfig(c["f_g"], text=gtxt)
        cv.itemconfig(c["f_n"], text=names)

    def cal_hit(self, x, y):
        c, k = self.cal, self.scale
        W, pad = c["W"], c["pad"]
        if y < c["y_names"]:
            if x < pad + 30 * k:
                return ("next",)
            if x > W - pad - 30 * k:
                return ("prev",)
            return ("title",)
        if c["y_grid"] <= y < c["y_grid"] + 6 * c["ch"] and pad <= x < W - pad:
            col = int((W - pad - x) // c["cw"])
            row = int((y - c["y_grid"]) // c["ch"])
            d = row * 7 + col - c["first"] + 1
            if 0 <= col <= 6 and 1 <= d <= c["n"]:
                return ("day", d)
        return None

    def cal_set_hover(self, hit):
        if self.cal and hit != self.cal["hover"]:
            self.cal["hover"] = hit
            self.cal_draw()

    def cal_motion(self, event):
        self.cal_touch()
        self.cal_set_hover(self.cal_hit(event.x, event.y))

    def cal_click(self, event):
        self.cal_touch()
        hit = self.cal_hit(event.x, event.y)
        c = self.cal
        if not hit:
            return
        if hit[0] == "day":
            absd = (c["jy"], c["jm"], hit[1])
            c["sel"] = None if c["sel"] == absd else absd
            self.cal_draw()
        elif hit[0] == "next":
            self.cal_move(1)
        elif hit[0] == "prev":
            self.cal_move(-1)
        else:
            self.cal_today()

    def cal_wheel(self, event):
        up = getattr(event, "delta", 0) > 0 or event.num == 4
        self.cal_move(-1 if up else 1)

    def cal_move(self, delta):
        c = self.cal
        if not c:
            return
        self.cal_touch()
        idx = c["jy"] * 12 + (c["jm"] - 1) + delta
        c["jy"], c["jm"] = max(1300, min(1600, idx // 12)), idx % 12 + 1
        c["hover"] = None
        self.cal_fill()
        self.cal_draw()

    def cal_today(self):
        c = self.cal
        if c:
            c["jy"], c["jm"] = c["today"][0], c["today"][1]
            c["hover"] = None
            self.cal_fill()
            self.cal_draw()

    def check_fullscreen(self):
        """Hide the clock while a full-screen app is on, show it again afterwards."""
        full = (self.hide_fs and fullscreen_app_active()) or self.user_hidden
        if full and not self.hidden:
            self.root.withdraw()
            self.hidden = True
        elif not full and self.hidden:
            self.hidden = False
            self.root.deiconify()
            self.root.attributes("-topmost", True)
            self.update_face(datetime.now(TEHRAN))
            self.inside = self.pointer_inside()   # don't glide away just because it re-appeared

    def today_info(self, now):
        """Friday / holiday facts for today (cached per date; empty when marking is switched off)."""
        if not self.hol_on:
            return dict(off=False, friday=False, names=[])
        key = (now.year, now.month, now.day)
        if key != self.day_key:
            self.day_key, self.day_cache = key, day_info(now)
        return self.day_cache

    def flip_show(self, digits):
        """Show `digits` on the flip tiles - with the fold-over animation where a digit changed."""
        if digits == self.last_digits:
            return
        old, self.last_digits = self.last_digits, digits
        if self.flip_after:
            self.root.after_cancel(self.flip_after)
            self.flip_after = None
        if FLIP_ANIMATION and old and len(old) == len(digits) and not self.hidden:
            self.flip_anim = dict(old=old, new=digits, t0=time.monotonic())
            self.flip_step()
        else:
            self.flip_anim = None
            self.flip_paint(digits, digits, 0)

    def flip_step(self):
        a = self.flip_anim
        self.flip_after = None
        if not a:
            return
        steps = max(2, FLIP_STEPS)
        step = int((time.monotonic() - a["t0"]) / (FLIP_MS / 1000.0) * steps) + 1
        if step >= steps:
            self.flip_anim = None
            self.flip_paint(a["new"], a["new"], 0)
            return
        self.flip_paint(a["old"], a["new"], step)
        self.flip_after = self.root.after(max(8, FLIP_MS // steps // 2), self.flip_step)

    def flip_paint(self, old, new, step):
        buf = self.dface.frame(old, new, step, max(2, FLIP_STEPS))
        if self.dot_on:
            draw_holiday_dot(buf, self.w, self.h, self.dot_xy[0], self.dot_xy[1], self.scale)
        self.photo.configure(data=ppm_bytes(buf, self.w, self.h), format="PPM")

    def paint_dot(self):
        """Redraw the digital panel picture with or without the holiday dot."""
        if self.dkind in ("seg", "flip"):
            self.flip_anim = None
            self.last_digits = None                    # the next frame is built with / without the dot
            return
        if self.panel_buf is None:                     # plain canvas fallback
            if self.dot_item:
                self.canvas.itemconfig(self.dot_item, state="normal" if self.dot_on else "hidden")
            return
        buf = bytearray(self.panel_buf)
        if self.dot_on:
            draw_holiday_dot(buf, self.w, self.h, self.dot_xy[0], self.dot_xy[1], self.scale)
        self.photo.configure(data=ppm_bytes(buf, self.w, self.h), format="PPM")

    def apply_designs(self, analog, digital):
        """Set the designs of both styles without switching style; rebuild only what is on screen."""
        changed = False
        if analog in STYLES and analog != self.design:
            self.design = analog
            self.design_var.set(analog)
            changed = changed or self.mode == "analog"
        if digital in DSTYLES and digital != self.ddesign:
            self.ddesign = digital
            self.ddesign_var.set(digital)
            changed = changed or self.mode == "digital"
        if changed:
            self.refresh()
        else:
            self.save()

    def check_auto(self):
        """Apply the design of the schedule entry in force - once per entry, so a manual choice stays
        until the next entry starts."""
        if not self.auto_on:
            return
        pick = auto_slot(datetime.now(TEHRAN))
        if not pick or pick[0] == self.auto_idx:
            return
        self.auto_idx = pick[0]
        self.apply_designs(pick[1], pick[2])

    def on_auto_toggle(self):
        self.auto_on = bool(self.auto_var.get())
        self.auto_idx = None                      # apply the design of the current time right away
        self.save()
        self.check_auto()

    def wp_in_use(self):
        return (self.mode == "analog" and self.design == "wallpaper") or \
               (self.mode == "digital" and self.ddesign == "wallpaper")

    def check_wallpaper(self, rebuild=True):
        """Re-read the wallpaper colours when the wallpaper file has changed."""
        sig = wallpaper_signature()
        if sig == self.wp_sig and self.wp_pal is not None:
            return
        self.wp_sig = sig
        px = wallpaper_pixels(sig[0]) if sig else None
        if sig and not px:
            log(f"wallpaper: GDI+ could not read {sig[0]} - using the default colours")
        pal = palette_from_pixels(px) if px else dict(DEFAULT_PALETTE)
        if pal == self.wp_pal:
            return
        self.wp_pal = pal
        make_wallpaper_styles(pal)
        for key in [k for k in self.face_cache if "wallpaper" in k]:
            del self.face_cache[key]
        self.ring_key = self.dot_base_key = None
        if rebuild and self.wp_in_use():
            self.refresh()

    def on_hol_toggle(self):
        self.hol_on = bool(self.hol_var.get())
        self.day_key = None
        self.save()
        self.refresh_session()

    def on_startup_toggle(self):
        try:
            if self.startup_var.get():
                install_startup()
            else:
                uninstall_startup()
        except Exception:                                  # not possible here: show the real state again
            log_exc("start with Windows")
            self.startup_var.set(startup_enabled())

    def on_hide_toggle(self):
        self.hide_fs = bool(self.hide_var.get())
        self.save()
        self.check_fullscreen()

    def next_corner(self):
        self.idx = (self.idx + 1) % len(CORNERS)
        self.glide_to(CORNERS[self.idx])

    def glide_to(self, corner):
        self.moving = True
        x0, y0 = self.root.winfo_x(), self.root.winfo_y()
        t0 = time.perf_counter()

        def step():
            x1, y1 = self.corner_xy(corner)  # recomputed, in case the style (size) changed meanwhile
            p = min(1.0, (time.perf_counter() - t0) * 1000.0 / SLIDE_MS)
            e = 1 - (1 - p) ** 3  # ease-out
            self.root.geometry(f"+{int(x0 + (x1 - x0) * e)}+{int(y0 + (y1 - y0) * e)}")
            if p < 1.0:
                self.root.after(8, step)
            else:
                self.moving = False
                self.inside = self.pointer_inside()

        step()

    # ---------- clock ----------
    def tick(self):
        now = datetime.now(TEHRAN)
        if not self.hidden:
            try:
                self.update_face(now)
            except Exception:
                log_exc("drawing the clock")
                if (self.mode == "analog" and self.raster) or (self.mode == "digital" and self.dkind != "text"):
                    self.allow_raster = False               # drawing problem: use plain canvas drawing
                    self.build()
            self.root.attributes("-topmost", True)  # keep it above other windows
        if self.hidden:
            delay = 500                             # nothing to draw while hidden
        elif self.mode == "analog" and self.raster and SMOOTH_SECOND_HAND and SHOW_SECONDS:
            delay = max(20, 1000 // max(1, SMOOTH_FPS))
        else:
            delay = max(50, 1000 - now.microsecond // 1000)
        self.root.after(delay, self.tick)

    def run(self):
        self.root.mainloop()


# ---------- autostart helpers ----------
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "TehranFloatingClock"


def startup_vbs_path():
    """The older way (a .vbs in the Startup folder); still cleaned up when switching autostart off."""
    startup = os.path.join(os.environ["APPDATA"],
                           r"Microsoft\Windows\Start Menu\Programs\Startup")
    return os.path.join(startup, "TehranFloatingClock.vbs")


def startup_command():
    """The command Windows runs at login: the .exe itself, or pythonw + this script."""
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}"'
    exe = sys.executable
    if exe.lower().endswith("python.exe"):
        exe = exe[:-len("python.exe")] + "pythonw.exe"
    return f'"{exe}" "{os.path.abspath(__file__)}"'


def startup_enabled():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, RUN_NAME)
            return True
    except Exception:
        pass
    try:
        return os.path.exists(startup_vbs_path())
    except Exception:
        return False


def _remove_old_vbs():
    try:
        p = startup_vbs_path()
        if os.path.exists(p):
            os.remove(p)
    except Exception:
        pass


def notify(text):
    """Tell the user something even when there is no console (the windowed .exe)."""
    print(text)
    if getattr(sys, "frozen", False):
        try:
            ctypes.windll.user32.MessageBoxW(0, text, "Floating Clock", 0x40)
        except Exception:
            pass


def install_startup():
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
        winreg.SetValueEx(k, RUN_NAME, 0, winreg.REG_SZ, startup_command())
    _remove_old_vbs()


def uninstall_startup():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            winreg.DeleteValue(k, RUN_NAME)
    except Exception:
        pass
    _remove_old_vbs()


# ------------------------- diagnostics -------------------------
def _selftest_designs(k=0.7):
    """Draw every design once (small); returns a list of 'design: error' texts."""
    bad = []
    d = int(round(ANALOG_SIZE * k))
    for name in STYLE_ORDER:
        try:
            base = render_face(d, k, STYLES[name])
            render_hands(base, d, k, STYLES[name], 305, 58, 216, True)
        except Exception as e:
            bad.append(f"round/{name}: {type(e).__name__}: {e}")
    w, h = 220, 110
    for name in DSTYLE_ORDER:
        st = DSTYLES[name]
        try:
            if st["kind"] == "seg":
                SegmentFace(w, h, k, st, 6, 14).frame("101936")
            elif st["kind"] == "flip":
                tiles = [(10 + i * 34, 12, 10 + i * 34 + 30, 12 + 44) for i in range(6)]
                f = FlipFace(w + 20, h, k, st, tiles, [], int(round(30 * k)))
                f.frame("100935", "100936", 3, 8)
            else:
                render_panel(w, h, k, st["panel"])
        except Exception as e:
            bad.append(f"digital/{name}: {type(e).__name__}: {e}")
    return bad


def run_diagnostics(app=None, root=None, tray_test=True, render_test=True):
    """Collect what is needed to find out why something does not work.
    Returns [(status, check, detail), ...]; status is OK, WARN, FAIL or INFO."""
    items = []
    win = sys.platform == "win32"

    def step(name, fn):
        try:
            res = fn()
            if isinstance(res, tuple):
                items.append((res[0], name, res[1]))
            elif res is not None:
                items.append(("INFO", name, str(res)))
        except Exception as e:
            items.append(("FAIL", name, f"{type(e).__name__}: {e}"))
            log_exc(f"diagnostics: {name}")

    def program():
        how = f"exe {sys.executable}" if getattr(sys, "frozen", False) else \
            f"script {os.path.abspath(__file__)} (Python {platform.python_version()})"
        return "INFO", f"version {VERSION} - {how}"

    def system():
        return "INFO", f"{platform.platform()} - {platform.machine()} - {ctypes.sizeof(ctypes.c_void_p) * 8}-bit"

    def folder():
        d = os.path.dirname(MODE_FILE)
        probe = os.path.join(d, "_probe.tmp")
        with open(probe, "w") as f:
            f.write("x")
        os.remove(probe)
        have = lambda p: f"{os.path.getsize(p)} bytes" if os.path.exists(p) else "none yet"
        return "OK", f"{d} is writable | settings file: {have(SETTINGS_FILE)} | state file: {have(MODE_FILE)} | log: {have(LOG_FILE)}"

    def fonts():
        found = []
        for d in resource_dirs():
            try:
                found += [os.path.join(d, n) for n in sorted(os.listdir(d))
                          if n.lower().startswith("shabnam") and n.lower().endswith(".ttf")]
            except OSError:
                pass
        if not found:
            return "FAIL", "Shabnam.ttf not found in: " + ", ".join(resource_dirs())
        parts = ["found " + ", ".join(found)]
        status = "OK"
        if win:
            if not FONT_LOAD:
                load_local_fonts()
            refused = [p for p, c in FONT_LOAD if not c]
            parts.append(f"Windows loaded {sum(1 for _, c in FONT_LOAD if c)} of {len(FONT_LOAD)}")
            if refused:
                status = "FAIL"
        if root is not None:
            fams = {f.lower() for f in tkfont.families(root)}
            if "shabnam" in fams:
                parts.append("Tk can use the font 'Shabnam'")
            else:
                status = "WARN" if status == "OK" else status
                parts.append("Tk does NOT see the font 'Shabnam' (the date line falls back to Segoe UI)")
            parts.append("other fonts: " + ", ".join(f"{n}={'yes' if n.lower() in fams else 'no'}" for n in
                                                    ("Segoe UI", "Segoe UI Semibold", "Segoe UI Light", "Bahnschrift")))
        return status, " | ".join(parts)

    def display():
        if root is None:
            return "INFO", "no window available"
        left, top, right, bottom = work_area(root)
        text = [f"Tk {root.tk.call('info', 'patchlevel')}", f"screen {root.winfo_screenwidth()}x{root.winfo_screenheight()}",
                f"work area {right - left}x{bottom - top}", f"display scaling {root.winfo_fpixels('1i') / 96.0:.2f}"]
        if win:
            text.append(f"monitors {ctypes.windll.user32.GetSystemMetrics(80)}")
        return "INFO", " | ".join(text)

    def timeinfo():
        now = datetime.now(TEHRAN)
        jy, jm, jd = gregorian_to_jalali(now.year, now.month, now.day)
        zone = type(TEHRAN).__name__
        info = day_info(now)
        return "INFO", (f"{now:%Y-%m-%d %H:%M:%S} Tehran ({zone}) = {fa_num(jd)} {MONTHS_FA[jm - 1]} {fa_num(jy)}"
                        f" | Friday/holiday: {info['off']} {info['names']}")

    def wallpaper():
        if not win:
            return "INFO", "skipped (not Windows)"
        sig = wallpaper_signature()
        if not sig:
            return "WARN", "no wallpaper picture file (solid colour?) - the Wallpaper design uses its default colours"
        t0 = time.perf_counter()
        px = wallpaper_pixels(sig[0])
        ms = (time.perf_counter() - t0) * 1000
        if not px:
            return "FAIL", f"{sig[0]} - GDI+ could not read it"
        pal = palette_from_pixels(px)
        note = " (the picture is grey/dull: default colours)" if pal == DEFAULT_PALETTE else ""
        return "OK", f"{sig[0]} - {len(px)} samples in {ms:.0f} ms - accent colour {pal['accent']}{note}"

    def fullscreen():
        if not win:
            return "INFO", "skipped (not Windows)"
        state = ctypes.c_int(0)
        hr = ctypes.windll.shell32.SHQueryUserNotificationState(ctypes.byref(state))
        if hr != 0:
            return "FAIL", f"SHQueryUserNotificationState returned {hr & 0xffffffff:#x}"
        names = {1: "not present (screen saver / locked)", 2: "busy (a full-screen app is running)",
                 3: "Direct3D full screen", 4: "presentation mode", 5: "normal", 6: "quiet time", 7: "app running"}
        return "OK", f"state {state.value} = {names.get(state.value, 'unknown')} (hidden = {state.value in (2, 3, 4)})"

    def startup():
        if not win:
            return "INFO", "skipped (not Windows)"
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
                cmd = winreg.QueryValueEx(k, RUN_NAME)[0]
        except OSError:
            return "INFO", "not registered (Start with Windows is off)"
        target = cmd.strip().strip('"').split('" "')[0]
        if not os.path.exists(target):
            return "WARN", f"registered, but the program is not at {target} any more - switch it off and on again"
        return "OK", f"registered: {cmd}"

    def tray():
        if not win:
            return "INFO", "skipped (not Windows)"
        t = getattr(app, "tray", None)
        own = False
        if t is None:
            if app is not None:
                return "INFO", "the tray icon is switched off in Settings"
            if not tray_test:
                return "INFO", "not tested"
            t, own = TrayIcon("diagnostics", find_icon(), []), True
        t.ready.wait(2.5)
        good = bool(t.hwnd) and any(e.startswith("icon added") and "yes" in e for e in t.events)
        text = "; ".join(t.events) or "no events"
        if own:
            t.stop()
        return ("OK" if good else "FAIL"), text

    def keys_sound():
        if not win:
            return "INFO", "skipped (not Windows)"
        import winsound  # noqa: F401
        ctypes.windll.user32.GetAsyncKeyState(0x11)
        return "OK", "keyboard shortcuts (GetAsyncKeyState) and the chime (winsound) are available"

    def rendering():
        t0 = time.perf_counter()
        bad = _selftest_designs()
        dt = time.perf_counter() - t0
        if bad:
            return "FAIL", "; ".join(bad)
        return "OK", f"all {len(STYLE_ORDER)} round and {len(DSTYLE_ORDER)} digital designs draw fine ({dt:.1f} s)"

    def state():
        def lines(p):
            try:
                with open(p, encoding="utf-8") as f:
                    return " ".join(f.read().split())
            except OSError:
                return "(none)"
        return "INFO", f"state: {lines(MODE_FILE)} | settings: {lines(SETTINGS_FILE)}"

    def logtail():
        tail = log_tail(12)
        return ("INFO", "(empty)") if not tail else ("INFO", "\n      " + "\n      ".join(tail))

    for name, fn in (("Program", program), ("System", system), ("Settings folder", folder), ("Fonts", fonts),
                     ("Display", display), ("Time and calendar", timeinfo), ("Wallpaper colours", wallpaper),
                     ("Full-screen detection", fullscreen), ("Start with Windows", startup), ("Tray icon", tray),
                     ("Shortcuts and sound", keys_sound), ("Saved settings", state)):
        step(name, fn)
    if render_test:
        step("Drawing the designs", rendering)
    step("Log file (last lines)", logtail)
    return items


def format_report(items):
    bad = sum(1 for st, _, _ in items if st == "FAIL")
    warn = sum(1 for st, _, _ in items if st == "WARN")
    lines = [f"Floating Tehran Clock {VERSION} - diagnostics ({datetime.now():%Y-%m-%d %H:%M})",
             f"Summary: {bad} problem(s), {warn} warning(s)", ""]
    lines += [f"[{st:<4}] {name}: {detail}" for st, name, detail in items]
    return "\n".join(lines)


def show_diagnostics(parent=None, app=None):
    """A window with the diagnostics report and buttons to copy / save it."""
    own = parent is None
    win = tk.Tk() if own else tk.Toplevel(parent)
    win.title("عیب‌یابی  |  Diagnostics")
    fam = "Segoe UI"
    head = tk.Label(win, justify="right", anchor="e", font=(fam, 10),
                    text="اگر چیزی درست کار نمی‌کند، این گزارش را کپی کنید و در بخش Issues گیت‌هاب بفرستید.\n"
                         "(گزارش فقط اطلاعات فنی دارد: نسخه‌ی ویندوز، فونت‌ها، مسیر والپیپر و وضعیت امکانات.)")
    head.pack(fill="x", padx=12, pady=(10, 4))
    box = tk.Frame(win)
    box.pack(fill="both", expand=True, padx=12)
    text = tk.Text(box, width=110, height=26, wrap="word", font=("Consolas", 9))
    bar = tk.Scrollbar(box, command=text.yview)
    text.configure(yscrollcommand=bar.set)
    bar.pack(side="right", fill="y")
    text.pack(side="left", fill="both", expand=True)
    text.insert("1.0", "Collecting information ...")
    win.update()
    report = format_report(run_diagnostics(app=app, root=win, tray_test=own))
    text.delete("1.0", "end")
    text.insert("1.0", report)
    status = tk.Label(win, anchor="w", font=(fam, 9))
    status.pack(fill="x", padx=12, pady=(4, 0))

    def copy():
        win.clipboard_clear()
        win.clipboard_append(report)
        status.config(text="Copied to the clipboard.")

    def save():
        path = os.path.join(os.path.dirname(LOG_FILE), "TehranFloatingClock_diagnostics.txt")
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(report + "\n")
            status.config(text=f"Saved: {path}")
        except OSError as e:
            status.config(text=f"Could not save: {e}")

    def open_folder():
        try:
            os.startfile(os.path.dirname(LOG_FILE))
        except Exception:
            status.config(text=os.path.dirname(LOG_FILE))

    row = tk.Frame(win)
    row.pack(fill="x", padx=12, pady=10)
    tk.Button(row, text="کپی گزارش", width=14, command=copy).pack(side="left", padx=(0, 6))
    tk.Button(row, text="ذخیره در فایل", width=14, command=save).pack(side="left", padx=6)
    tk.Button(row, text="باز کردن پوشه‌ی لاگ", width=18, command=open_folder).pack(side="left", padx=6)
    tk.Button(row, text="بستن", width=10, command=win.destroy).pack(side="right")
    win.bind("<Escape>", lambda e: win.destroy())
    if own:
        win.mainloop()
    return win


def main():
    if "--version" in sys.argv:
        notify(f"Floating Tehran Clock {VERSION}")
        return
    if "--install" in sys.argv:
        install_startup()
        notify("Installed: the clock will start automatically at login.")
        return
    if "--uninstall" in sys.argv:
        uninstall_startup()
        notify("Removed from startup.")
        return
    if "--diagnose" in sys.argv:
        load_local_fonts()
        show_diagnostics()
        return
    if not acquire_single_instance():
        return
    load_local_fonts()
    try:
        FloatingClock().run()
    except Exception:
        log_exc("the clock stopped")
        notify(f"The clock stopped because of an error.\nDetails: {LOG_FILE}")


if __name__ == "__main__":
    main()
