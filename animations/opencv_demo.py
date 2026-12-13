import math
import random

try:
    import cv2
    import numpy as np
except ImportError as exc:
    raise SystemExit(
        "OpenCV is missing. Install dependencies with: "
        "C:/Users/Art/AppData/Local/Programs/Python/Python314/python.exe "
        "-m pip install -r requirements.txt"
    ) from exc


def run(width: int = 960, height: int = 540, duration: float = 8.0) -> None:
    random.seed(42)
    particle_count = 900

    particles = [
        (
            random.randint(-width, width * 2),
            random.randint(-height, height * 2),
        )
        for _ in range(particle_count)
    ]

    cv2.namedWindow("OpenCV - Particle Assembly", cv2.WINDOW_NORMAL)
    cv2.resizeWindow("OpenCV - Particle Assembly", width, height)
    fps = 60
    frame_count = int(duration * fps)

    for frame in range(frame_count):
        progress = frame / max(frame_count - 1, 1)
        eased = 1 - (1 - progress) ** 3
        canvas = np.zeros((height, width, 3), dtype=np.uint8)

        for index, (start_x, start_y) in enumerate(particles):
            angle = index * 2.399963
            radius = 18 + 185 * math.sqrt((index + 1) / particle_count)
            target_x = width / 2 + math.cos(angle) * radius
            target_y = height / 2 + math.sin(angle) * radius * 0.72

            wobble = math.sin(progress * math.tau + index * 0.03) * 5
            x = int(start_x + (target_x - start_x) * eased + wobble)
            y = int(start_y + (target_y - start_y) * eased)

            if 0 <= x < width and 0 <= y < height:
                hue = index / particle_count
                color = (
                    int(255 * (0.25 + 0.75 * hue)),
                    int(90 + 165 * (1 - hue)),
                    int(255 * (1 - 0.45 * hue)),
                )
                cv2.circle(canvas, (x, y), 2, color, -1, cv2.LINE_AA)

        cv2.putText(
            canvas,
            "PARTICLE ASSEMBLY",
            (24, 48),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.9,
            (220, 220, 255),
            2,
            cv2.LINE_AA,
        )
        cv2.imshow("OpenCV - Particle Assembly", canvas)

        if cv2.waitKey(1000 // fps) & 0xFF in (27, ord("q")):
            break

    cv2.destroyAllWindows()
