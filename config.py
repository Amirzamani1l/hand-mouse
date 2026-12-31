CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# margin (0-1) trimmed off each edge of the camera frame before mapping
# to screen coords — makes it so you don't need to reach to the physical
# edge of the frame to hit the edge of the screen
FRAME_MARGIN = 0.15

# smoothing factor for cursor movement, higher = smoother but laggier
SMOOTHING = 0.6

# distance (in pixels, at camera resolution) below which two fingertips
# count as "pinched"
PINCH_THRESHOLD = 35

CLICK_COOLDOWN_SECONDS = 0.4
SCROLL_SENSITIVITY = 4


def validate_config(camera_index=CAMERA_INDEX, frame_width=FRAME_WIDTH,
                    frame_height=FRAME_HEIGHT, frame_margin=FRAME_MARGIN,
                    smoothing=SMOOTHING, pinch_threshold=PINCH_THRESHOLD,
                    click_cooldown_seconds=CLICK_COOLDOWN_SECONDS,
                    scroll_sensitivity=SCROLL_SENSITIVITY):
    """Raise ValueError with a clear message if a setting is unusable.

    Called at startup so a bad edit to this file fails fast with an
    explanation instead of a division by zero mid-gesture.
    """
    problems = []
    if camera_index < 0:
        problems.append("CAMERA_INDEX must be >= 0")
    if frame_width <= 0 or frame_height <= 0:
        problems.append("FRAME_WIDTH and FRAME_HEIGHT must be positive")
    if not 0 <= frame_margin < 0.5:
        problems.append("FRAME_MARGIN must be in [0, 0.5)")
    if not 0 <= smoothing <= 1:
        problems.append("SMOOTHING must be in [0, 1]")
    if pinch_threshold <= 0:
        problems.append("PINCH_THRESHOLD must be positive")
    if click_cooldown_seconds < 0:
        problems.append("CLICK_COOLDOWN_SECONDS must be >= 0")
    if scroll_sensitivity <= 0:
        problems.append("SCROLL_SENSITIVITY must be positive")
    if problems:
        raise ValueError("Invalid config.py settings: " + "; ".join(problems))
