import sys

import cv2

import config
from controller import MouseController
from gesture_logic import is_pinch
from tracker import HandTracker


def main():
    try:
        config.validate_config()
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1

    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)

    if not cap.isOpened():
        print("could not open camera, check CAMERA_INDEX in config.py")
        return 1

    tracker = HandTracker()
    mouse = MouseController()

    print("hand mouse is running. show your hand to the camera.")
    print("index finger  -> move cursor")
    print("thumb + index pinch  -> left click")
    print("thumb + middle pinch -> right click")
    print("thumb + ring pinch, then move up/down -> scroll")
    print("press q to quit")

    scrolling = False

    try:
        while True:
            ok, frame = cap.read()
            if not ok or frame is None:
                print("camera stopped returning frames; exiting",
                      file=sys.stderr)
                break

            frame = cv2.flip(frame, 1)
            hand = tracker.process(frame)

            if hand is None:
                # Hand left the frame: clear gesture state so a stale
                # scroll anchor or held pinch cannot fire on re-entry.
                if scrolling:
                    mouse.reset_scroll()
                    scrolling = False
                mouse.reset_clicks()
            else:
                frame = tracker.draw(frame, hand)
                h, w = frame.shape[:2]

                thumb = tracker.get_landmark_px(hand, tracker.TIP_THUMB, frame.shape)
                index = tracker.get_landmark_px(hand, tracker.TIP_INDEX, frame.shape)
                middle = tracker.get_landmark_px(hand, tracker.TIP_MIDDLE, frame.shape)
                ring = tracker.get_landmark_px(hand, tracker.TIP_RING, frame.shape)

                if is_pinch(thumb, ring, config.PINCH_THRESHOLD):
                    scrolling = True
                    mouse.update_clicks(False, False)
                    mouse.scroll(index[1])
                    cv2.putText(frame, "SCROLLING", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 200, 255), 2)
                else:
                    if scrolling:
                        mouse.reset_scroll()
                        scrolling = False

                    mouse.move_to(index[0], index[1], w, h)

                    clicked = mouse.update_clicks(
                        is_pinch(thumb, index, config.PINCH_THRESHOLD),
                        is_pinch(thumb, middle, config.PINCH_THRESHOLD),
                    )
                    if clicked == "left":
                        cv2.putText(frame, "LEFT CLICK", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                    elif clicked == "right":
                        cv2.putText(frame, "RIGHT CLICK", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

            cv2.imshow("hand mouse", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    except KeyboardInterrupt:
        pass
    finally:
        cap.release()
        cv2.destroyAllWindows()
        tracker.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
