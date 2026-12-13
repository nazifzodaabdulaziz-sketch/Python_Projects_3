from pathlib import Path
from typing import Literal

import cv2
import numpy as np


def _create_default_image(path: Path, width: int = 800, height: int = 600) -> None:
    image = np.full((height, width, 3), (245, 235, 225), dtype=np.uint8)
    center_x = width // 2
    center_y = height // 2

    cv2.circle(image, (center_x, center_y), 210, (170, 95, 165), 18)
    cv2.ellipse(image, (center_x - 155, center_y - 75), (90, 48), 30, 0, 360, (145, 75, 175), -1)
    cv2.ellipse(image, (center_x + 155, center_y - 75), (90, 48), 150, 0, 360, (145, 75, 175), -1)
    cv2.ellipse(image, (center_x - 145, center_y + 90), (95, 52), -30, 0, 360, (145, 75, 175), -1)
    cv2.ellipse(image, (center_x + 145, center_y + 90), (95, 52), 30, 0, 360, (145, 75, 175), -1)

    for angle in range(0, 360, 45):
        radian = np.deg2rad(angle)
        cx = int(center_x + np.cos(radian) * 115)
        cy = int(center_y + np.sin(radian) * 115)
        cv2.circle(image, (cx, cy), 78, (205, 120, 195), -1)
        cv2.circle(image, (cx, cy), 62, (225, 150, 210), -1)

    cv2.circle(image, (center_x, center_y), 58, (185, 190, 80), -1)
    cv2.circle(image, (center_x - 15, center_y - 8), 12, (225, 215, 120), -1)
    cv2.line(image, (center_x, center_y + 50), (center_x, height - 35), (55, 130, 45), 12)
    cv2.ellipse(image, (center_x - 85, height - 120), (85, 32), 30, 0, 360, (75, 150, 70), -1)
    cv2.ellipse(image, (center_x + 85, height - 95), (85, 32), 150, 0, 360, (75, 150, 70), -1)

    cv2.imwrite(str(path), image)


def render(
    image_path: str | Path,
    output_path: str | Path,
    *,
    mode: Literal["grow", "assemble"] = "grow",
    rough: float = 0.9,
    thresh: float = 10,
    fps: int = 30,
) -> Path:
    image_path = Path(image_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not image_path.exists():
        _create_default_image(image_path)

    image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"Cannot read image: {image_path}")

    image = cv2.resize(image, (800, 600), interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    mask = cv2.GaussianBlur(gray, (5, 5), 0)
    _, mask = cv2.threshold(mask, thresh, 255, cv2.THRESH_BINARY)

    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        ys, xs = np.indices(mask.shape)
        xs = xs.ravel()
        ys = ys.ravel()

    particle_count = max(1, int(len(xs) * np.clip(rough, 0.05, 1.0)))
    if particle_count < len(xs):
        indices = np.random.default_rng(42).choice(len(xs), particle_count, replace=False)
        xs = xs[indices]
        ys = ys[indices]

    rng = np.random.default_rng(42)
    frame_count = 120
    start_x = rng.integers(0, 800, size=particle_count)
    start_y = rng.integers(0, 600, size=particle_count)

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, (800, 600))
    if not writer.isOpened():
        raise RuntimeError("Could not open MP4 writer. Check your OpenCV installation.")

    try:
        for frame_number in range(frame_count):
            progress = frame_number / (frame_count - 1)
            eased = progress * progress * (3 - 2 * progress)

            if mode == "grow":
                visible = int(particle_count * eased)
            else:
                visible = particle_count

            frame = np.full((600, 800, 3), (245, 235, 225), dtype=np.uint8)
            if visible > 0:
                current_x = (start_x[:visible] * (1 - eased) + xs[:visible] * eased).astype(np.int32)
                current_y = (start_y[:visible] * (1 - eased) + ys[:visible] * eased).astype(np.int32)
                colors = image[current_y, current_x]
                for x, y, color in zip(current_x, current_y, colors):
                    cv2.circle(frame, (int(x), int(y)), 2, tuple(map(int, color)), -1)

            writer.write(frame)
    finally:
        writer.release()

    return output_path