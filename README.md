# facemash

A cross-platform app that watches your webcam and nudges you when you touch your face, helping you break the habit for healthier skin.

Everything runs locally. No video ever leaves your computer.

![platform](https://img.shields.io/badge/platform-macOS-black)
![platform](https://img.shields.io/badge/platform-Windows-blue)
![python](https://img.shields.io/badge/python-3.9%20to%203.12-blue)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

## Install

```sh
pip install --upgrade facemash-ruben
facemash
```

On first launch, your operating system may ask for Camera permission. Approve the permission request, then relaunch facemash if needed.

## Features

- Real time face and hand tracking with MediaPipe.
- Configurable sensitivity, hold time, and minimum time between nudges.
- Ignores the chin and beard area, so resting your chin or stroking your beard while thinking does not raise a false alert. Detection is shape based, not colour based, so it works for any skin or beard colour.
- Sound and optional spoken cues, plus a desktop notification and a daily counter.
- Live preview window with on screen detection overlays for the face box, hand skeletons, and the active touch zone.
- Turns the camera off, including the indicator light, when you pause or step away from the keyboard.
- Light on resources: the capture loop slows down while idle and releases the camera when you pause or step away (see How it works and Benchmarks).

## Usage

Click the menu bar icon to open the menu.

| Section | Options |
| --- | --- |
| Top | Show camera preview, Pause or resume monitoring |
| Detection | Sensitivity, Hold time, Ignore chin and beard area |
| Alerts | Time between nudges, Alert cue (sound, voice, or both) |
| Privacy and power | Turn the camera off after a chosen period of inactivity |

Settings and your daily count are stored in the operating system’s application data directory.

## How it works

MediaPipe locates your face and hands in each frame. A touch is flagged when a hand stays inside the face region for longer than the hold time. Sensitivity adjusts that region: Low requires a clear touch, High also reacts to hands near the edge. The chin and beard zone below the mouth can be excluded to avoid common thinking poses.

To stay light, the capture loop runs at a few frames per second while idle, speeds up only when a hand is in frame, skips the hand model when no face is present, and releases the camera when you pause or step away.

## Benchmarks

Headless micro-benchmarks of the non-model work, measured 22 Dec 2026 on a Linux x86_64 VM (Python 3.12.3, numpy 1.26.4), median of 5 batches. Reproduce with `python -m benchmarks.benchmark_geometry`.

| Sensitivity | Ignore chin | Touch geometry (µs/call, 2 hands × 21 landmarks) |
| --- | --- | ---: |
| low | no | 3.62 |
| low | yes | 4.24 |
| medium | no | 6.52 |
| medium | yes | 6.47 |
| high | no | 7.45 |
| high | yes | 8.29 |

Frame preprocessing (synthetic 640×480 → 480×360 downscale, flip, BGR→RGB, numpy): 2.87 ms/frame, about 349 frames/s for that step alone.

Caveats: the synthetic hands sit outside the face region, so geometry scans every selected landmark (worst case; a real touch exits early). Preprocessing uses numpy nearest-neighbour sampling instead of OpenCV's bilinear resize. MediaPipe inference and camera capture are excluded — they dominate real runtime — so no overall CPU percentage is claimed.

## Privacy

facemash never records, stores, or transmits anything. Frames are processed in memory and discarded immediately. The only network access is a one-time download of the MediaPipe model files, about 8 MB, into facemash's local application data directory on first run.

## Development

```sh
git clone https://github.com/durgaprasad-mr/facemash.git
cd facemash
uv venv --python 3.12
uv pip install -e .
python -m tests.test_geometry   # pure logic tests, no camera needed
facemash
```

MediaPipe publishes wheels for Python 3.9 to 3.12, so facemash targets that range.

## License

MIT. See [LICENSE](LICENSE).
