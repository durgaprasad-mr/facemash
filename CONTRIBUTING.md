# Contributing to facemash

Thanks for helping improve facemash. Everything runs locally — please keep it that way: no change should send video, frames, or detection data off the user's computer.

## Setup

```sh
git clone https://github.com/durgaprasad-mr/facemash.git
cd facemash
pip install -e .
```

Python 3.9 to 3.12 is supported. Camera features need macOS or Windows; the geometry and config logic can be developed and tested headlessly.

## Tests

```sh
python -m pytest tests/
```

Add or update a test in `tests/` for any change to detection geometry, config handling, or nudge timing. Headless tests only — do not require a real camera or MediaPipe model download in CI.

## Pull requests

- Keep changes small and focused; one fix or feature per pull request.
- Describe what changed and how you tested it. For detection changes, note the sensitivity and hold-time settings you used.
- Never commit recordings, photos, or other personal data, even as test fixtures.
- Match the existing code style and keep platform-specific code in the platform modules.

## Issues

Bug reports are welcome. Include your OS, Python version, facemash version, and steps to reproduce. Do not attach webcam footage.
