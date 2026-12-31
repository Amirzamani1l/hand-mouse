"""Pure gesture/coordinate logic for hand-mouse.

No OpenCV, MediaPipe or PyAutoGUI imports here, so this module can be
unit-tested headlessly (CI, no webcam, no display). ``controller.py``
and ``tracker.py`` are thin adapters around these helpers.
"""

import math


def distance(p1, p2):
    """Euclidean distance between two (x, y) points, in pixels."""
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])


def is_pinch(p1, p2, threshold):
    """True when two fingertips are closer than ``threshold`` pixels."""
    if threshold <= 0:
        raise ValueError("threshold must be positive")
    return distance(p1, p2) < threshold


def map_to_screen(cam_x, cam_y, frame_w, frame_h, screen_w, screen_h,
                  margin):
    """Map a camera-frame point to screen coordinates.

    ``margin`` (0 <= margin < 0.5) is the fraction trimmed off each edge
    of the frame before mapping, so the screen edges are reachable
    without pushing your hand to the physical edge of the camera view.
    Points inside the margin clamp to the nearest screen edge.
    """
    if frame_w <= 0 or frame_h <= 0:
        raise ValueError("frame dimensions must be positive")
    if screen_w <= 0 or screen_h <= 0:
        raise ValueError("screen dimensions must be positive")
    if not 0 <= margin < 0.5:
        raise ValueError("margin must be in [0, 0.5)")

    margin_x = frame_w * margin
    margin_y = frame_h * margin
    usable_w = frame_w - 2 * margin_x
    usable_h = frame_h - 2 * margin_y

    rel_x = min(max(cam_x - margin_x, 0), usable_w) / usable_w
    rel_y = min(max(cam_y - margin_y, 0), usable_h) / usable_h
    return rel_x * screen_w, rel_y * screen_h


def smooth_point(previous, target, smoothing):
    """Blend ``target`` into ``previous``; higher smoothing = steadier.

    ``smoothing`` is in [0, 1]: 0 jumps straight to the target, values
    close to 1 move only a fraction of the way each frame.
    """
    if not 0 <= smoothing <= 1:
        raise ValueError("smoothing must be in [0, 1]")
    step = 1 - smoothing
    return (previous[0] + (target[0] - previous[0]) * step,
            previous[1] + (target[1] - previous[1]) * step)


class ClickGate:
    """Turn a held pinch into exactly one click.

    A click fires on the rising edge (not pinched -> pinched) only, and
    not more often than ``cooldown_seconds``. Holding a pinch therefore
    does not machine-gun clicks; you must release and pinch again.
    """

    def __init__(self, cooldown_seconds):
        if cooldown_seconds < 0:
            raise ValueError("cooldown_seconds must be >= 0")
        self.cooldown_seconds = cooldown_seconds
        self._was_pinched = False
        self._last_click_at = None

    def update(self, pinched, now):
        """Feed the current pinch state; return True if a click fires."""
        rising_edge = pinched and not self._was_pinched
        self._was_pinched = pinched
        if not rising_edge:
            return False
        if (self._last_click_at is not None
                and now - self._last_click_at <= self.cooldown_seconds):
            return False
        self._last_click_at = now
        return True

    def reset(self):
        """Forget pinch state (e.g. the hand left the frame)."""
        self._was_pinched = False


class ScrollTracker:
    """Convert vertical hand movement into discrete scroll steps.

    Movement is accumulated against an anchor that advances by the
    amount already scrolled, so a steady hand movement produces a
    steady stream of small steps instead of ever-growing jumps.
    Moving the hand up (smaller y) scrolls up (positive steps).
    """

    def __init__(self, sensitivity):
        if sensitivity <= 0:
            raise ValueError("sensitivity must be positive")
        self.sensitivity = sensitivity
        self._anchor_y = None

    def update(self, current_y):
        """Return the scroll steps to apply for this frame (may be 0)."""
        if self._anchor_y is None:
            self._anchor_y = current_y
            return 0
        delta = self._anchor_y - current_y
        steps = int(delta / self.sensitivity)  # truncates toward zero
        if steps:
            self._anchor_y -= steps * self.sensitivity
        return steps

    def reset(self):
        self._anchor_y = None
