# Contributing to hand-mouse

Thanks for your interest! This is a small project — four Python files — so
contributing is mostly: try it, report what breaks, and keep changes focused.

## Getting set up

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

## Reporting bugs

Please open an issue with:

- your operating system and Python version
- the exact error message or a description of what the cursor did
- your lighting/camera setup if it is a tracking problem (gestures not
  registering, jitter, wrong clicks)

## Making changes

- Keep the four-module split: `main.py` (camera loop and gesture routing),
  `tracker.py` (MediaPipe wrapper), `controller.py` (cursor/click/scroll),
  `config.py` (all tunables). New settings belong in `config.py`, not
  hard-coded in the logic.
- Test with a real webcam before opening a pull request, and say in the PR
  what you tested (OS, gesture, before/after behaviour).
- New gestures are welcome — describe the gesture, what it should do, and
  how it avoids conflicting with the existing pinch gestures.
- There is no test suite or linter configured yet; please match the
  existing code style.

## Pull requests

Small, single-purpose PRs are easiest to review. Explain the change and
how you verified it in the PR description.
