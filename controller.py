import time

import pyautogui

import config

pyautogui.FAILSAFE = False
SCREEN_W, SCREEN_H = pyautogui.size()


class MouseController:
    def __init__(self):
        self.prev_x, self.prev_y = SCREEN_W // 2, SCREEN_H // 2
        self.last_left_click = 0
        self.last_right_click = 0
        self.scroll_anchor_y = None

    def move_to(self, cam_x, cam_y, frame_w, frame_h):
        margin_x = int(frame_w * config.FRAME_MARGIN)
        margin_y = int(frame_h * config.FRAME_MARGIN)

        usable_w = frame_w - 2 * margin_x
        usable_h = frame_h - 2 * margin_y

        rel_x = min(max(cam_x - margin_x, 0), usable_w) / usable_w
        rel_y = min(max(cam_y - margin_y, 0), usable_h) / usable_h

        target_x = int(rel_x * SCREEN_W)
        target_y = int(rel_y * SCREEN_H)

        smooth_x = self.prev_x + (target_x - self.prev_x) * (1 - config.SMOOTHING)
        smooth_y = self.prev_y + (target_y - self.prev_y) * (1 - config.SMOOTHING)

        pyautogui.moveTo(smooth_x, smooth_y)
        self.prev_x, self.prev_y = smooth_x, smooth_y

    def try_left_click(self):
        now = time.time()
        if now - self.last_left_click > config.CLICK_COOLDOWN_SECONDS:
            pyautogui.click()
            self.last_left_click = now
            return True
        return False

    def try_right_click(self):
        now = time.time()
        if now - self.last_right_click > config.CLICK_COOLDOWN_SECONDS:
            pyautogui.rightClick()
            self.last_right_click = now
            return True
        return False

    def scroll(self, current_y):
        if self.scroll_anchor_y is None:
            self.scroll_anchor_y = current_y
            return

        delta = self.scroll_anchor_y - current_y
        pyautogui.scroll(int(delta / config.SCROLL_SENSITIVITY))

    def reset_scroll(self):
        self.scroll_anchor_y = None
