"""Mouse actions: cursor movement, pinch clicks and scrolling.

PyAutoGUI is imported lazily inside :class:`MouseController` (and can be
injected), so importing this module — and unit-testing the controller
with a fake backend — works on headless machines with no display.
"""

import time

import config
from gesture_logic import ClickGate, ScrollTracker, map_to_screen, smooth_point


class MouseController:
    def __init__(self, backend=None, screen_size=None, clock=time.time):
        if backend is None:
            import pyautogui

            backend = pyautogui
            # The cursor is driven to screen edges on purpose; PyAutoGUI's
            # corner failsafe would abort the app during normal use.
            # Press q in the preview window to quit instead.
            backend.FAILSAFE = False
        self._backend = backend
        self._clock = clock
        self.screen_w, self.screen_h = screen_size or backend.size()
        self.prev_x, self.prev_y = self.screen_w // 2, self.screen_h // 2
        self._left_gate = ClickGate(config.CLICK_COOLDOWN_SECONDS)
        self._right_gate = ClickGate(config.CLICK_COOLDOWN_SECONDS)
        self._scroller = ScrollTracker(config.SCROLL_SENSITIVITY)

    def move_to(self, cam_x, cam_y, frame_w, frame_h):
        target = map_to_screen(cam_x, cam_y, frame_w, frame_h,
                               self.screen_w, self.screen_h,
                               config.FRAME_MARGIN)
        smooth_x, smooth_y = smooth_point((self.prev_x, self.prev_y), target,
                                          config.SMOOTHING)
        self._backend.moveTo(smooth_x, smooth_y)
        self.prev_x, self.prev_y = smooth_x, smooth_y

    def update_clicks(self, left_pinched, right_pinched):
        """Feed both pinch states for this frame.

        Returns ``"left"``, ``"right"`` or ``None``. A held pinch clicks
        once (release and pinch again for another click); if both
        pinches register together, left wins and the right pinch is
        consumed so it cannot fire late when the left one releases.
        """
        now = self._clock()
        left_clicked = self._left_gate.update(left_pinched, now)
        right_clicked = self._right_gate.update(right_pinched, now)
        if left_clicked:
            self._backend.click()
            return "left"
        if right_clicked and not left_pinched:
            self._backend.rightClick()
            return "right"
        return None

    def try_left_click(self):
        """Backward-compatible helper: register a left pinch this frame."""
        return self.update_clicks(True, False) == "left"

    def try_right_click(self):
        """Backward-compatible helper: register a right pinch this frame."""
        return self.update_clicks(False, True) == "right"

    def reset_clicks(self):
        """Forget pinch state (call when the hand leaves the frame)."""
        self._left_gate.reset()
        self._right_gate.reset()

    def scroll(self, current_y):
        """Scroll according to vertical hand movement; returns steps."""
        steps = self._scroller.update(current_y)
        if steps:
            self._backend.scroll(steps)
        return steps

    def reset_scroll(self):
        self._scroller.reset()
