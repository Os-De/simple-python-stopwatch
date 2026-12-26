import time
import tkinter as tk
import unittest

import main


class AppTest(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.app = main.App(self.root)
        self.root.update()
        self.root.focus_force()
        self.root.update()

    def tearDown(self):
        self.app.close()

    def pump(self, seconds=0.2):
        end = time.time() + seconds
        while time.time() < end:
            self.root.update()
            time.sleep(0.005)

    def test_formats(self):
        self.assertEqual(self.app._format_stopwatch(61.5), "01:01.500")
        self.assertEqual(self.app._format_stopwatch(3600), "01:00:00.000")
        self.assertEqual(self.app._format_timer(3661), "01:01:01")
        self.assertEqual(self.app._format_timer(0.4), "00:00:01")
        self.assertEqual(self.app._format_timer(0), "00:00:00")

    def test_dialling_after_a_preset_uses_the_dialled_time(self):
        self.app.set_timer_preset(300)
        self.app.timer_minutes.set("10")
        self.app.toggle_timer()
        self.assertEqual(self.app.timer_total, 600)

    def test_timer_pause_resumes_where_it_stopped(self):
        self.app.set_timer_preset(60)
        self.app.toggle_timer()
        self.pump()
        self.app.toggle_timer()
        left = self.app.timer_remaining
        self.assertLess(left, 60)
        self.app.toggle_timer()
        self.assertAlmostEqual(self.app.timer_end_time - time.perf_counter(), left, delta=0.1)

    def test_timer_finishes_and_can_start_again(self):
        self.app.timer_minutes.set("0")
        self.app.timer_seconds.set("1")
        self.app.toggle_timer()
        self.pump(1.3)
        self.assertFalse(self.app.timer_running)
        self.assertEqual(self.app.timer_status.cget("text"), "Time's up.")
        self.app.toggle_timer()
        self.assertTrue(self.app.timer_running)

    def test_preset_does_not_disturb_a_running_timer(self):
        self.app.set_timer_preset(60)
        self.app.toggle_timer()
        self.app.set_timer_preset(300)
        self.assertEqual(self.app.timer_total, 60)

    def test_invalid_duration_does_not_start(self):
        self.app.timer_minutes.set("abc")
        self.app.toggle_timer()
        self.assertFalse(self.app.timer_running)

    def test_space_toggles_once_even_with_a_button_focused(self):
        for widget in (self.root, self.app.sw_start_btn):
            with self.subTest(widget=str(widget)):
                widget.focus_force()
                self.root.update()
                widget.event_generate("<space>")
                widget.event_generate("<KeyRelease-space>")
                self.pump()
                self.assertTrue(self.app.sw_running)
                self.app.reset_stopwatch()

    def test_shortcuts_ignore_caps_lock(self):
        self.app.toggle_stopwatch()
        self.root.event_generate("<Key-L>")
        self.root.update()
        self.assertEqual(len(self.app.sw_laps), 1)
        self.root.event_generate("<Key-R>")
        self.root.update()
        self.assertEqual(self.app.sw_laps, [])
        self.assertFalse(self.app.sw_running)

    def test_lap_splits_add_up(self):
        self.app.toggle_stopwatch()
        for _ in range(3):
            self.pump(0.05)
            self.app.record_lap()
        self.assertEqual(self.app.sw_laps, sorted(self.app.sw_laps))
        self.assertEqual(self.app.lap_list.size(), 3)

    def test_counter(self):
        self.app.bump_counter(3)
        self.app.counter_step.set("oops")
        self.app.add_step()
        self.assertEqual(self.app.counter_value, 4)
        self.app.reset_counter()
        self.assertEqual(self.app.counter_value, 0)


if __name__ == "__main__":
    unittest.main()
