# Contributing to hand-mouse

Thanks for your interest! This is a small project, so contributing is
mostly: try it, report what breaks, and keep changes focused.

## Getting set up

Use Python 3.10 or 3.11 (the pinned MediaPipe needs it).

```bash
git clone https://github.com/Amirzamani1l/hand-mouse.git
cd hand-mouse
python -m venv venv
# Windows (PowerShell): .\venv\Scripts\activate
# macOS / Linux:        source venv/bin/activate
pip install -r requirements.txt
python main.py
```

You will need a webcam. Press `q` in the preview window to quit. If
MediaPipe fails to import on Windows, check the Troubleshooting section of
the README first — the pinned versions in `requirements.txt` matter.

## Tests

The gesture logic in `gesture_logic.py` is pure Python, so its tests run
anywhere — no webcam, display, OpenCV or MediaPipe needed:

```bash
python -m unittest discover -s tests -v
```

Please run them before opening a pull request. If you change mapping,
smoothing, click or scroll behaviour, add or update a test.
The tests do not cover the live camera pipeline, so also do the webcam
check below.

## Reporting bugs

Please use the bug report template and include:

- your operating system and Python version
- the exact error message or a description of what the cursor did
- your lighting/camera setup if it is a tracking problem (gestures not
  registering, jitter, wrong clicks)

## Making changes

- Keep the module split: `main.py` (camera loop and gesture routing),
  `tracker.py` (MediaPipe wrapper), `controller.py` (PyAutoGUI actions),
  `gesture_logic.py` (pure, tested logic), `config.py` (all tunables,
  validated at startup). New settings belong in `config.py`, not
  hard-coded in the logic.
- Test with a real webcam before opening a pull request, and say in the PR
  what you tested (OS, gesture, before/after behaviour) — and what you
  could not test.
- New gestures are welcome — describe the gesture, what it should do, and
  how it avoids conflicting with the existing pinch gestures.
- No linter is configured; please match the existing code style.

## Pull requests

Small, single-purpose PRs are easiest to review. Explain the change and
how you verified it in the PR description.
