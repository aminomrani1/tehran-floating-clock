"""Headless tests: the calendar, holidays, timers, world clock, schedule, colours and all the renderers.
Run:   python -m unittest discover -s tests -v          (Python 3.9+; no window is opened)"""
import datetime
import importlib.machinery
import importlib.util
import os
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["APPDATA"] = tempfile.mkdtemp()           # keep the tests away from the real settings files


def load():
    path = os.path.join(ROOT, "floating_clock.pyw")
    loader = importlib.machinery.SourceFileLoader("floating_clock", path)
    spec = importlib.util.spec_from_loader("floating_clock", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


clock = load()
TEHRAN = datetime.timezone(datetime.timedelta(minutes=210))


class CalendarTests(unittest.TestCase):
    def test_round_trip_over_two_centuries(self):
        d = datetime.date(1921, 3, 21)
        while d < datetime.date(2121, 3, 21):
            j = clock.gregorian_to_jalali(d.year, d.month, d.day)
            self.assertEqual(clock.jalali_to_gregorian(*j), (d.year, d.month, d.day))
            d += datetime.timedelta(days=11)

    def test_known_dates(self):
        self.assertEqual(clock.gregorian_to_jalali(2026, 12, 10), (1405, 9, 19))
        self.assertEqual(clock.jalali_to_gregorian(1405, 9, 1), (2026, 11, 22))

    def test_month_lengths(self):
        self.assertEqual([clock.jalali_month_length(1405, m) for m in (1, 6, 7, 11)], [31, 31, 30, 30])
        self.assertEqual(clock.jalali_month_length(1405, 12), 29)
        self.assertEqual(clock.jalali_month_length(1403, 12), 30)       # a leap year


class HolidayTests(unittest.TestCase):
    def count(self, jy, start):
        total = fridays = 0
        d = start
        while clock.gregorian_to_jalali(d.year, d.month, d.day)[0] == jy:
            info = clock.day_info(datetime.datetime(d.year, d.month, d.day, 12))
            if info["names"]:
                total += 1
                fridays += info["friday"]
            d += datetime.timedelta(days=1)
        return total, fridays

    def test_official_totals_1405(self):          # 25 official days, 3 of them on Fridays
        self.assertEqual(self.count(1405, datetime.date(2026, 3, 21)), (25, 3))

    def test_official_totals_1406(self):          # 27 official days, 4 of them on Fridays
        self.assertEqual(self.count(1406, datetime.date(2027, 3, 21)), (27, 4))

    def test_single_days(self):
        day = lambda y, m, d: clock.day_info(datetime.datetime(y, m, d, 12))
        self.assertEqual(day(2027, 2, 11)["names"], ["پیروزی انقلاب"])
        self.assertTrue(day(2026, 12, 11)["friday"] and not day(2026, 12, 11)["names"])
        self.assertFalse(day(2026, 12, 13)["off"])


class TimerTests(unittest.TestCase):
    def test_parse_duration(self):
        cases = {"25": 1500, "1:30": 90, "90s": 90, "2h": 7200, "۵": 300, "1:00:00": 3600,
                 "0": None, "abc": None, "": None, "99999": None}
        for text, want in cases.items():
            self.assertEqual(clock.parse_duration(text), want, text)

    def test_formats(self):
        self.assertEqual(clock.fmt_clock(65), "01:05")
        self.assertEqual(clock.fmt_clock(3700), "1:01:40")
        self.assertEqual(clock.dur_fa(1500), "۲۵ دقیقه")
        self.assertEqual(clock.dur_fa(5400), "۱ ساعت و ۳۰ دقیقه")


class WorldClockTests(unittest.TestCase):
    def test_against_the_time_zone_database(self):
        try:
            import zoneinfo
            zones = {"london": "Europe/London", "new_york": "America/New_York", "sydney": "Australia/Sydney",
                     "auckland": "Pacific/Auckland", "paris": "Europe/Paris", "tokyo": "Asia/Tokyo",
                     "dubai": "Asia/Dubai", "istanbul": "Europe/Istanbul", "los_angeles": "America/Los_Angeles"}
            zi = {k: zoneinfo.ZoneInfo(v) for k, v in zones.items()}
        except Exception:
            self.skipTest("no time-zone database on this machine (pip install tzdata)")
        start = datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc)
        for hours in range(0, 24 * 366 * 2, 3):
            utc = start + datetime.timedelta(hours=hours)
            now = utc.astimezone(TEHRAN)
            for key, zone in zi.items():
                self.assertEqual(clock.city_time(key, now), utc.astimezone(zone).replace(tzinfo=None), (key, utc))

    def test_world_lines(self):
        old = list(clock.WORLD_CLOCKS)
        clock.WORLD_CLOCKS[:] = ["dubai", "nowhere"]
        try:
            self.assertEqual(clock.world_lines(datetime.datetime(2026, 12, 11, 15, 30, tzinfo=TEHRAN)), ["دبی 16:00"])
        finally:
            clock.WORLD_CLOCKS[:] = old


class AutoDesignTests(unittest.TestCase):
    def test_sun_times_in_tehran(self):
        rise, sset = clock.sun_times(datetime.datetime(2026, 12, 21))
        self.assertTrue(6 * 60 + 50 < rise < 7 * 60 + 20, rise)
        self.assertTrue(16 * 60 + 40 < sset < 17 * 60 + 20, sset)

    def test_schedule(self):
        old = list(clock.AUTO_SCHEDULE)
        clock.AUTO_SCHEDULE[:] = [("sunrise", "swiss", "paper"), ("sunset", "midnight", "midnight"), ("22:00", "diver", "neon")]
        try:
            at = lambda h, m: clock.auto_slot(datetime.datetime(2026, 12, 11, h, m))
            self.assertEqual(at(3, 0)[1:], ("diver", "neon"))
            self.assertEqual(at(12, 0)[1:], ("swiss", "paper"))
            self.assertEqual(at(18, 0)[1:], ("midnight", "midnight"))
            self.assertEqual(at(23, 0)[1:], ("diver", "neon"))
        finally:
            clock.AUTO_SCHEDULE[:] = old


class WallpaperColourTests(unittest.TestCase):
    def test_orange_picture_gives_an_orange_accent(self):
        import colorsys
        pixels = [(240, 110, 30)] * 200 + [(60, 40, 30)] * 100
        hue = colorsys.rgb_to_hsv(*[c / 255 for c in clock.palette_from_pixels(pixels)["accent"]])[0] * 360
        self.assertTrue(10 < hue < 35, hue)

    def test_grey_picture_falls_back_to_the_default(self):
        self.assertEqual(clock.palette_from_pixels([(120, 120, 120)] * 100), clock.DEFAULT_PALETTE)


class SettingsTests(unittest.TestCase):
    def test_values_are_clamped_and_remembered(self):
        try:
            self.assertEqual(clock.set_override("ALPHA", 5), 1.0)
            self.assertEqual(clock.set_override("POMODORO_ROUNDS", "99"), 12)
            self.assertEqual(clock.set_override("WORLD_CLOCKS", ["paris", "nowhere", "tokyo"]), ["paris", "tokyo"])
            clock.ALPHA = 0.1
            clock.load_overrides()
            self.assertEqual(clock.ALPHA, 1.0)
        finally:
            clock.reset_overrides()
        self.assertEqual(clock.POMODORO_ROUNDS, 4)


class RenderingTests(unittest.TestCase):
    def test_every_round_design(self):
        k = 0.8
        d = int(round(clock.ANALOG_SIZE * k))
        key = clock.hex_rgb(clock.KEY)
        for name in clock.STYLE_ORDER:
            st = clock.STYLES[name]
            base = clock.render_face(d, k, st)
            self.assertEqual(len(base), d * d * 3, name)
            self.assertEqual(tuple(base[:3]), key, name)                   # corners stay transparent
            frame = clock.render_hands(base, d, k, st, 305, 58, 216, True)
            self.assertNotEqual(bytes(frame), bytes(base), name)

    def test_every_digital_design(self):
        k, w, h = 0.8, 200, 100
        for name in clock.DSTYLE_ORDER:
            st = clock.DSTYLES[name]
            if st["kind"] == "seg":
                face = clock.SegmentFace(w, h, k, st, 6, 14)
                self.assertEqual(len(face.frame("123456")), w * h * 3, name)
            elif st["kind"] == "flip":
                tw, th = 28, 40
                tiles = [(10 + i * (tw + 3), 12, 10 + i * (tw + 3) + tw, 12 + th) for i in range(6)]
                face = clock.FlipFace(220, h, k, st, tiles, [], int(30 * k))
                still = face.frame("100935", "100935", 0, 8)
                mid = face.frame("100935", "100936", 4, 8)
                self.assertEqual(len(still), 220 * h * 3)
                self.assertNotEqual(bytes(still), bytes(mid))
            else:
                self.assertEqual(len(clock.render_panel(w, h, k, st["panel"])), w * h * 3, name)

    def test_digit_glyphs(self):
        for ch in "0123456789":
            left, top, rows = clock.glyph_mask(ch, 30, 17.0, 40.0)
            self.assertTrue(any(any(r) for r in rows), ch)


class DiagnosticsTests(unittest.TestCase):
    def test_log_file_keeps_quiet_about_repeats(self):
        clock._LOG_SEEN.clear()
        clock.log("same message")
        clock.log("same message")
        clock.log("another message")
        text = open(clock.LOG_FILE, encoding="utf-8").read()
        self.assertEqual(text.count("same message"), 1)
        self.assertIn("another message", text)
        try:
            1 / 0
        except ZeroDivisionError:
            clock.log_exc("a test")
        self.assertIn("ZeroDivisionError", clock.log_tail(1)[0])

    def test_report(self):
        items = clock.run_diagnostics(root=None, tray_test=False, render_test=True)
        report = clock.format_report(items)
        self.assertTrue(report.startswith("Floating Tehran Clock " + clock.VERSION))
        names = [name for _, name, _ in items]
        for wanted in ("Program", "Fonts", "Time and calendar", "Wallpaper colours", "Drawing the designs"):
            self.assertIn(wanted, names)
        self.assertTrue(all(status in ("OK", "WARN", "FAIL", "INFO") for status, _, _ in items))
        self.assertEqual({n: s for s, n, _ in items}["Drawing the designs"], "OK")     # every design must draw


class StateTests(unittest.TestCase):
    def test_defaults_and_round_trip(self):
        st = clock.load_state()
        self.assertIn(st["mode"], ("digital", "analog"))
        st.update(mode="analog", design="swiss", ddesign="neon", eye=True, timer_sec=90)
        clock.save_state(st)
        again = clock.load_state()
        self.assertEqual((again["mode"], again["design"], again["ddesign"], again["eye"], again["timer_sec"]),
                         ("analog", "swiss", "neon", True, 90))

    def test_startup_command_points_at_the_script(self):
        self.assertIn("floating_clock.pyw", clock.startup_command())


if __name__ == "__main__":
    unittest.main()
