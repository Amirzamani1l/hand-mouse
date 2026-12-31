"""Unit tests for the pure gesture logic (no webcam/display needed)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import config  # noqa: E402
from controller import MouseController  # noqa: E402
from gesture_logic import (  # noqa: E402
    ClickGate,
    ScrollTracker,
    distance,
    is_pinch,
    map_to_screen,
    smooth_point,
)


class TestDistanceAndPinch(unittest.TestCase):
    def test_distance(self):
        self.assertEqual(distance((0, 0), (3, 4)), 5)
        self.assertEqual(distance((10, 10), (10, 10)), 0)

    def test_is_pinch(self):
        self.assertTrue(is_pinch((0, 0), (10, 0), 35))
        self.assertFalse(is_pinch((0, 0), (40, 0), 35))
        with self.assertRaises(ValueError):
            is_pinch((0, 0), (1, 1), 0)


class TestMapToScreen(unittest.TestCase):
    def test_center_maps_to_center(self):
        x, y = map_to_screen(320, 240, 640, 480, 1920, 1080, 0.15)
        self.assertAlmostEqual(x, 960)
        self.assertAlmostEqual(y, 540)

    def test_margin_edges_reach_screen_edges(self):
        # At the margin boundary the cursor is already at the screen edge.
        x, _ = map_to_screen(640 * 0.15, 240, 640, 480, 1920, 1080, 0.15)
        self.assertAlmostEqual(x, 0)
        x, _ = map_to_screen(640 * 0.85, 240, 640, 480, 1920, 1080, 0.15)
        self.assertAlmostEqual(x, 1920)

    def test_inside_margin_clamps(self):
        x, y = map_to_screen(0, 0, 640, 480, 1920, 1080, 0.15)
        self.assertEqual((x, y), (0, 0))
        x, y = map_to_screen(640, 480, 640, 480, 1920, 1080, 0.15)
        self.assertEqual((x, y), (1920, 1080))

    def test_rejects_bad_margin_and_sizes(self):
        with self.assertRaises(ValueError):
            map_to_screen(0, 0, 640, 480, 1920, 1080, 0.5)
        with self.assertRaises(ValueError):
            map_to_screen(0, 0, 0, 480, 1920, 1080, 0.15)


class TestSmoothPoint(unittest.TestCase):
    def test_no_smoothing_jumps_to_target(self):
        self.assertEqual(smooth_point((0, 0), (100, 50), 0), (100, 50))

    def test_smoothing_moves_partway(self):
        x, y = smooth_point((0, 0), (100, 50), 0.6)
        self.assertAlmostEqual(x, 40)
        self.assertAlmostEqual(y, 20)

    def test_rejects_out_of_range(self):
        with self.assertRaises(ValueError):
            smooth_point((0, 0), (1, 1), 1.5)


class TestClickGate(unittest.TestCase):
    def test_held_pinch_clicks_once(self):
        gate = ClickGate(cooldown_seconds=0.4)
        self.assertTrue(gate.update(True, now=0.0))
        self.assertFalse(gate.update(True, now=0.5))
        self.assertFalse(gate.update(True, now=5.0))

    def test_release_and_repinch_clicks_again(self):
        gate = ClickGate(cooldown_seconds=0.4)
        self.assertTrue(gate.update(True, now=0.0))
        self.assertFalse(gate.update(False, now=0.5))
        self.assertTrue(gate.update(True, now=1.0))

    def test_cooldown_blocks_fast_repinch(self):
        gate = ClickGate(cooldown_seconds=0.4)
        self.assertTrue(gate.update(True, now=0.0))
        gate.update(False, now=0.1)
        self.assertFalse(gate.update(True, now=0.2))

    def test_reset_allows_click_after_hand_returns(self):
        gate = ClickGate(cooldown_seconds=0.0)
        self.assertTrue(gate.update(True, now=0.0))
        gate.reset()
        self.assertTrue(gate.update(True, now=1.0))


class TestScrollTracker(unittest.TestCase):
    def test_first_sample_sets_anchor(self):
        tracker = ScrollTracker(sensitivity=4)
        self.assertEqual(tracker.update(100), 0)

    def test_move_up_scrolls_up_in_steps(self):
        tracker = ScrollTracker(sensitivity=4)
        tracker.update(100)
        self.assertEqual(tracker.update(92), 2)   # 8px up / 4 = 2 steps
        self.assertEqual(tracker.update(92), 0)   # steady hand: no repeat
        self.assertEqual(tracker.update(88), 1)

    def test_move_down_scrolls_down(self):
        tracker = ScrollTracker(sensitivity=4)
        tracker.update(100)
        self.assertEqual(tracker.update(108), -2)

    def test_small_movements_accumulate(self):
        tracker = ScrollTracker(sensitivity=4)
        tracker.update(100)
        self.assertEqual(tracker.update(98), 0)
        self.assertEqual(tracker.update(96), 1)

    def test_reset_reanchors(self):
        tracker = ScrollTracker(sensitivity=4)
        tracker.update(100)
        tracker.reset()
        self.assertEqual(tracker.update(0), 0)


class FakeBackend:
    def __init__(self):
        self.moves = []
        self.clicks = 0
        self.right_clicks = 0
        self.scrolls = []

    def size(self):
        return (1920, 1080)

    def moveTo(self, x, y):
        self.moves.append((x, y))

    def click(self):
        self.clicks += 1

    def rightClick(self):
        self.right_clicks += 1

    def scroll(self, steps):
        self.scrolls.append(steps)


class TestMouseController(unittest.TestCase):
    def make_controller(self):
        backend = FakeBackend()
        clock = [0.0]
        controller = MouseController(backend=backend,
                                     clock=lambda: clock[0])
        return controller, backend, clock

    def test_move_to_smoothing(self):
        controller, backend, _ = self.make_controller()
        controller.move_to(320, 240, 640, 480)  # frame center
        # Starts at screen center (960, 540), target is also center.
        self.assertEqual(backend.moves[-1], (960, 540))

    def test_held_left_pinch_clicks_once(self):
        controller, backend, clock = self.make_controller()
        self.assertEqual(controller.update_clicks(True, False), "left")
        clock[0] += 2.0
        self.assertIsNone(controller.update_clicks(True, False))
        self.assertEqual(backend.clicks, 1)

    def test_right_click(self):
        controller, backend, _ = self.make_controller()
        self.assertEqual(controller.update_clicks(False, True), "right")
        self.assertEqual(backend.right_clicks, 1)

    def test_both_pinched_left_wins_and_right_is_consumed(self):
        controller, backend, clock = self.make_controller()
        self.assertEqual(controller.update_clicks(True, True), "left")
        clock[0] += 2.0
        # Left releases, middle still pinched: no late right click.
        self.assertIsNone(controller.update_clicks(False, True))
        self.assertEqual(backend.right_clicks, 0)

    def test_scroll_steps_reach_backend(self):
        controller, backend, _ = self.make_controller()
        controller.scroll(100)
        controller.scroll(92)
        controller.scroll(92)
        self.assertEqual(backend.scrolls, [2])


class TestConfigValidation(unittest.TestCase):
    def test_defaults_are_valid(self):
        config.validate_config()  # must not raise

    def test_bad_values_raise_with_message(self):
        with self.assertRaises(ValueError):
            config.validate_config(frame_margin=0.5)
        with self.assertRaises(ValueError):
            config.validate_config(smoothing=2)
        with self.assertRaises(ValueError):
            config.validate_config(pinch_threshold=0)
        with self.assertRaises(ValueError):
            config.validate_config(scroll_sensitivity=0)


if __name__ == "__main__":
    unittest.main()
