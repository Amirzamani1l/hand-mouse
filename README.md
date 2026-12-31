<div align="center">

<img width="100%" src="https://capsule-render.vercel.app/api?type=venom&color=0:000000,50:2563eb,100:22c55e&height=160&section=header&text=HAND%20MOUSE&fontSize=46&fontColor=ffffff&animation=twinkling&fontAlignY=42&desc=Control%20Your%20Desktop%20With%20Nothing%20But%20Your%20Hand&descAlignY=68&descSize=15&descColor=8fd19e" />

<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white"/>
<img src="https://img.shields.io/badge/MediaPipe-00b39f?style=for-the-badge"/>
<img src="https://img.shields.io/badge/PyAutoGUI-2563eb?style=for-the-badge"/>

</div>

## What it does

No mouse, no touchpad — just your hand in front of a webcam. Move your index finger and the cursor follows it. Pinch your thumb and index together to click. Pinch thumb and middle for a right click. Pinch thumb and ring, then move up or down, to scroll.

MediaPipe does the heavy lifting of finding 21 landmark points on your hand in real time; this project is really just the logic that turns those points into mouse behavior.

## Features

- Cursor movement, left click, right click and scrolling from four hand gestures — no extra hardware beyond a webcam
- Real-time hand tracking with MediaPipe's 21-landmark model, frames captured with OpenCV
- Cursor smoothing, plus edge-triggered clicks with a cooldown: holding a pinch clicks exactly once — release and pinch again for another click
- Every tunable (pinch threshold, smoothing, scroll sensitivity, camera) in one small `config.py`
- A live preview window showing the tracked hand landmarks and the gesture that just fired; press `q` to quit

## See it in action

<div align="center">
<img src="demo.svg" width="600"/></div>

<p align="center"><i>Concept illustration (not a screenshot): index finger drives the cursor, a pinch fires a click</i></p>

## Gestures

| Gesture | Action |
|---|---|
| 👆 Index finger extended | Moves the cursor |
| 🤏 Thumb + index pinch | Left click |
| 🤏 Thumb + middle pinch | Right click |
| 🤏 Thumb + ring pinch, then move hand up/down | Scroll |

## How it works

```
┌───────────────┐     ┌──────────────────────┐     ┌────────────────────┐
│  Webcam Feed  │────▶│  MediaPipe Hands      │────▶│  Gesture Logic      │
│  (cv2.Video   │     │  (21 landmark points)  │     │  (pinch distances)  │
│   Capture)    │     │                        │     │                    │
└───────────────┘     └──────────────────────┘     └────────────────────┘
                                                              │
                                                              ▼
                                                  ┌────────────────────┐
                                                  │  PyAutoGUI          │
                                                  │  (move / click /    │
                                                  │   scroll)           │
                                                  └────────────────────┘
```

1. Every frame gets passed to MediaPipe, which returns 21 (x, y) points per detected hand
2. The index fingertip's position gets mapped from camera space to screen space, with smoothing so the cursor doesn't jitter
3. Distances between fingertip pairs are checked each frame — cross a threshold, and that gesture fires
4. A short cooldown after every click stops one pinch from registering as five clicks

## Setup

Use **Python 3.10 or 3.11** (the pinned MediaPipe 0.10.13 ships wheels
for Python 3.9–3.12; newer Pythons will fail to install it).

```bash
git clone https://github.com/Amirzamani1l/hand-mouse.git
cd hand-mouse
python -m venv venv
```

Activate the virtual environment:

```bash
# Windows (PowerShell)
.\venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

Then install dependencies:

```bash
pip install -r requirements.txt
python main.py
```

Needs a webcam — built-in laptop cam works fine. Press `q` to quit.

## Troubleshooting (Windows)

MediaPipe on Windows has a couple of known rough edges. If you hit any of these, here's the fix:

**`ImportError: DLL load failed while importing _framework_bindings`**
Install the [Microsoft Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe), restart your machine, and try again. If it still fails, it's a known unresolved issue in newer MediaPipe builds on Windows — the version pin in `requirements.txt` (`mediapipe==0.10.13`) sidesteps it.

**`AttributeError: module 'mediapipe' has no attribute 'solutions'`**
This means a newer, incompatible MediaPipe version got installed. Current MediaPipe releases no longer ship the legacy `solutions` module this project uses. Stick to the pinned version:
```bash
pip uninstall mediapipe -y
pip install mediapipe==0.10.13
```

**`A module that was compiled using NumPy 1.x cannot be run in NumPy 2.x`**
Your NumPy is too new for MediaPipe. Fix:
```bash
pip install "numpy==1.26.4"
```

**Using Anaconda and still hitting version conflicts?**
Anaconda base environments tend to have a lot of packages fighting over shared dependencies (numpy especially). Using a clean `venv` like above, instead of installing into `(base)`, avoids this entirely.

**PowerShell won't let you activate the venv (`running scripts is disabled`)**
Run this once per terminal session, then try activating again:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Configuration

All the tunables live in `config.py`:

| Setting | What it controls |
|---|---|
| `CAMERA_INDEX` | which webcam to open (`0` is usually the built-in one) |
| `FRAME_WIDTH` / `FRAME_HEIGHT` | camera capture resolution |
| `FRAME_MARGIN` | how close to the camera's edge you need to reach to hit the screen's edge |
| `SMOOTHING` | higher = smoother cursor movement, but more lag |
| `PINCH_THRESHOLD` | how close two fingertips need to be to count as a pinch |
| `CLICK_COOLDOWN_SECONDS` | minimum time between two registered clicks |
| `SCROLL_SENSITIVITY` | how much hand movement it takes to scroll one unit |

## Project structure

```
hand-mouse/
├── main.py            camera loop, gesture routing
├── tracker.py         MediaPipe hand tracking wrapper
├── controller.py      cursor movement + click/scroll actions (PyAutoGUI)
├── gesture_logic.py   pure mapping/smoothing/click/scroll logic (tested)
├── config.py          all the settings, validated at startup
└── tests/             unit tests — no webcam or display needed
```

Run the tests with `python -m unittest discover -s tests -v`. They cover
the coordinate mapping, smoothing, pinch/click gating and scroll steps
headlessly. Note the tests do
not exercise the live camera/MediaPipe pipeline — that still needs a
real webcam check (see CONTRIBUTING.md).

## Limitations

- One hand at a time by default, and there is no drag, double-click or middle-click gesture yet
- Accuracy depends on lighting and background — MediaPipe's tracking drops off in low light
- The cursor follows your index finger whenever a hand is in frame; there is no "pause" gesture, so move your hand out of view (or press `q`) when you want it to stop
- MediaPipe is pinned to `0.10.13` (see Troubleshooting) because current releases no longer ship the legacy `solutions` API this project uses, so expect version friction on newer Python/NumPy setups; migrating to the MediaPipe Tasks API is future work
- PyAutoGUI's corner failsafe is disabled on purpose (see below)

## Notes

- Works best in decent, even lighting — MediaPipe's accuracy drops in low light
- If the cursor feels jittery, raise `SMOOTHING`; if it feels laggy, lower it
- PyAutoGUI's corner `FAILSAFE` is disabled on purpose in `controller.py` (the cursor is driven to screen edges during normal use, which would otherwise abort the script) — press `q` in the preview window to quit
- Only tracks one hand at a time by default; bump `max_hands` in `tracker.py` if you want to experiment with two

## License

MIT — see [LICENSE](LICENSE).

## Contributing

Bug reports, gesture ideas and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

If hand-mouse is useful or fun for you, a ⭐ on the repo helps other people find it.
