"""MediaPipe hand-tracking wrapper.

The pure geometry helpers live in ``gesture_logic.py`` so they can be
tested without MediaPipe installed.
"""

import mediapipe as mp

from gesture_logic import distance


class HandTracker:
    TIP_THUMB = 4
    TIP_INDEX = 8
    TIP_MIDDLE = 12
    TIP_RING = 16

    def __init__(self, max_hands=1, detection_confidence=0.7, tracking_confidence=0.7):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )
        self.mp_draw = mp.solutions.drawing_utils

    def process(self, frame):
        # MediaPipe expects RGB; OpenCV frames are BGR. Copy so the array
        # is contiguous (a bare channel-flip view has negative strides).
        rgb = frame[:, :, ::-1].copy()
        results = self.hands.process(rgb)

        if not results.multi_hand_landmarks:
            return None

        return results.multi_hand_landmarks[0]

    def get_landmark_px(self, hand_landmarks, index, frame_shape):
        h, w = frame_shape[:2]
        lm = hand_landmarks.landmark[index]
        return int(lm.x * w), int(lm.y * h)

    def draw(self, frame, hand_landmarks):
        self.mp_draw.draw_landmarks(frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
        return frame

    def close(self):
        self.hands.close()

    @staticmethod
    def distance(p1, p2):
        return distance(p1, p2)
