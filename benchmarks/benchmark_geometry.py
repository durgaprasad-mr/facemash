"""Headless micro-benchmarks for facemash's non-model work.

Measures only the parts that can run without a camera or MediaPipe:

1. Touch geometry -- ``hands_touch_face`` / ``touch_region`` for each
   sensitivity profile (low / medium / high), with 2 hands x 21 landmarks,
   with and without the chin/beard exclusion. The synthetic hands sit
   outside the face region, so every selected landmark is scanned (the
   worst case; a real touch exits early on the first hit).
2. Frame preprocessing -- a synthetic 640x480 BGR frame put through the
   same steps the capture loop applies before inference: downscale to
   ``PROCESS_WIDTH``, horizontal flip, BGR -> RGB. This uses numpy
   nearest-neighbour sampling instead of OpenCV's bilinear resize, so it
   is indicative of the preprocessing cost, not identical to it.

It does NOT measure MediaPipe face/hand inference or camera capture,
which dominate real runtime, and it makes no CPU-percentage claim.

Run with:  python -m benchmarks.benchmark_geometry
"""

from __future__ import annotations

import platform
import statistics
import time

import numpy as np

from facemash.detector import (
    PROCESS_WIDTH,
    SENSITIVITY_PROFILES,
    BBox,
    hands_touch_face,
)

REPEATS = 5
GEOMETRY_CALLS = 20_000
FRAME_CALLS = 200


def _synthetic_hands() -> list[list[tuple[float, float]]]:
    """Two 21-landmark hands flanking (but outside) the face box."""
    rng = np.random.default_rng(42)
    hands = []
    for x_lo, x_hi in ((0.05, 0.25), (0.75, 0.95)):
        xs = rng.uniform(x_lo, x_hi, size=21)
        ys = rng.uniform(0.2, 0.8, size=21)
        hands.append([(float(x), float(y)) for x, y in zip(xs, ys)])
    return hands


def _time_median(fn, calls: int) -> float:
    """Median seconds per call over REPEATS timed batches."""
    fn()  # warm-up
    per_call = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        for _ in range(calls):
            fn()
        per_call.append((time.perf_counter() - start) / calls)
    return statistics.median(per_call)


def benchmark_geometry() -> list[tuple[str, bool, float]]:
    face = BBox(0.4, 0.3, 0.2, 0.3)
    hands = _synthetic_hands()
    # Fallback chin line used when no mouth landmark is available.
    chin_limit = face.y + face.h * 0.72
    rows = []
    for name, (margin, indices) in SENSITIVITY_PROFILES.items():
        for ignore_chin in (False, True):
            bottom = chin_limit if ignore_chin else None
            assert not hands_touch_face(face, hands, margin, indices, bottom)
            seconds = _time_median(
                lambda m=margin, i=indices, b=bottom: hands_touch_face(
                    face, hands, m, i, b
                ),
                GEOMETRY_CALLS,
            )
            rows.append((name, ignore_chin, seconds * 1e6))  # microseconds
    return rows


def _preprocess(frame: np.ndarray) -> np.ndarray:
    """Downscale to PROCESS_WIDTH, flip, BGR -> RGB (numpy stand-in for cv2)."""
    h, w = frame.shape[:2]
    if w > PROCESS_WIDTH:
        scale = PROCESS_WIDTH / w
        new_h = int(round(h * scale))
        rows = (np.arange(new_h) * h / new_h).astype(int)
        cols = (np.arange(PROCESS_WIDTH) * w / PROCESS_WIDTH).astype(int)
        frame = frame[rows][:, cols]
    frame = frame[:, ::-1]  # mirror flip
    return np.ascontiguousarray(frame[:, :, ::-1])  # BGR -> RGB


def benchmark_preprocessing() -> float:
    rng = np.random.default_rng(42)
    frame = rng.integers(0, 256, size=(480, 640, 3), dtype=np.uint8)
    out = _preprocess(frame)
    assert out.shape == (360, PROCESS_WIDTH, 3)
    return _time_median(lambda: _preprocess(frame), FRAME_CALLS) * 1e3  # ms


def main() -> None:
    print(
        f"facemash headless benchmark | Python {platform.python_version()} "
        f"| numpy {np.__version__} | {platform.system()} {platform.machine()}"
    )
    print("Excludes MediaPipe inference and camera capture; no CPU% claim.\n")
    print("| Sensitivity | Ignore chin | Geometry (us/call, 2 hands x 21 landmarks) |")
    print("| --- | --- | ---: |")
    for name, ignore_chin, micros in benchmark_geometry():
        print(f"| {name} | {'yes' if ignore_chin else 'no'} | {micros:.2f} |")
    ms = benchmark_preprocessing()
    print(
        f"\nFrame preprocessing (640x480 -> {PROCESS_WIDTH}x360, flip, "
        f"BGR->RGB, numpy): {ms:.3f} ms/frame "
        f"(~{1000.0 / ms:.0f} frames/s for this step alone)"
    )


if __name__ == "__main__":
    main()
