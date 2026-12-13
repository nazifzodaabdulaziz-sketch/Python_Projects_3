import math
import random
import time

import cv2
import numpy as np


TAU = math.pi * 2
FULLSCREEN = "Eye Animation"


def clamp(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def ease_in_out(value: float) -> float:
    value = clamp(value, 0.0, 1.0)
    if value < 0.5:
        return 4 * value * value * value
    return 1 - ((-2 * value + 2) ** 3) / 2


def bezier_eye_points(
    center_x: float,
    center_y: float,
    half_width: float,
    half_height: float,
    samples: int = 80,
) -> list[tuple[int, int]]:
    points: list[tuple[int, int]] = []

    # Upper lid: left corner -> center -> right corner.
    p0 = np.array([center_x - half_width, center_y])
    p1 = np.array([center_x, center_y - half_height])
    p2 = np.array([center_x + half_width, center_y])
    for index in range(samples + 1):
        t = index / samples
        point = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t**2 * p2
        points.append((int(round(point[0])), int(round(point[1]))))

    # Lower lid: right corner -> center -> left corner.
    p0 = np.array([center_x + half_width, center_y])
    p1 = np.array([center_x, center_y + half_height * 0.82])
    p2 = np.array([center_x - half_width, center_y])
    for index in range(1, samples + 1):
        t = index / samples
        point = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t**2 * p2
        points.append((int(round(point[0])), int(round(point[1]))))

    return points


def add_glow(
    canvas: np.ndarray,
    mask: np.ndarray,
    color: tuple[int, int, int],
    blur: int,
) -> None:
    glow = cv2.GaussianBlur(mask, (0, 0), blur)
    alpha = glow[:, :, None].astype(np.float32) / 255.0
    tint = np.array(color, dtype=np.float32)
    canvas[:] = (canvas * (1 - alpha * 0.6) + tint * alpha * 0.6).astype(np.uint8)


def create_eye_mask(
    height: int,
    width: int,
    center_x: int,
    center_y: int,
    half_width: float,
    half_height: float,
) -> tuple[np.ndarray, list[tuple[int, int]]]:
    outline = bezier_eye_points(
        center_x,
        center_y,
        half_width,
        half_height,
    )
    mask = np.zeros((height, width), dtype=np.uint8)
    cv2.fillPoly(mask, [np.array(outline, dtype=np.int32)], 255)
    return mask, outline


def cubic_bezier_points(
    start: tuple[int, int],
    control_1: tuple[int, int],
    control_2: tuple[int, int],
    end: tuple[int, int],
    samples: int = 32,
) -> list[tuple[int, int]]:
    points = []
    for index in range(samples + 1):
        t = index / samples
        point = (
            (1 - t) ** 3 * np.array(start)
            + 3 * (1 - t) ** 2 * t * np.array(control_1)
            + 3 * (1 - t) * t**2 * np.array(control_2)
            + t**3 * np.array(end)
        )
        points.append((int(round(point[0])), int(round(point[1]))))
    return points


def draw_beauty_portrait(
    canvas: np.ndarray,
    now: float,
    width: int,
    height: int,
    blink: float,
) -> None:
    center_x = width // 2
    face_top = int(height * 0.075)
    face_bottom = int(height * 0.91)
    face_half_width = int(min(width * 0.205, height * 0.39))
    face_side_y = face_top + int(height * 0.35)
    jaw_y = face_bottom - int(height * 0.13)
    face_outline = cubic_bezier_points(
        (center_x, face_top),
        (center_x + int(face_half_width * 0.76), face_top - 5),
        (center_x + face_half_width, face_top + int(height * 0.10)),
        (center_x + face_half_width, face_side_y),
    )
    face_outline += cubic_bezier_points(
        (center_x + face_half_width, face_side_y),
        (center_x + int(face_half_width * 1.06), face_top + int(height * 0.57)),
        (center_x + int(face_half_width * 0.76), jaw_y),
        (center_x, face_bottom),
    )[1:]
    face_outline += cubic_bezier_points(
        (center_x, face_bottom),
        (center_x - int(face_half_width * 0.76), jaw_y),
        (center_x - int(face_half_width * 1.06), face_top + int(height * 0.57)),
        (center_x - face_half_width, face_side_y),
    )[1:]
    face_outline += cubic_bezier_points(
        (center_x - face_half_width, face_side_y),
        (center_x - face_half_width, face_top + int(height * 0.10)),
        (center_x - int(face_half_width * 0.76), face_top - 5),
        (center_x, face_top),
    )[1:]
    face_points = np.array(face_outline, dtype=np.int32)

    # Neck and shoulders anchor the face as a portrait rather than a floating mask.
    cv2.ellipse(
        canvas,
        (center_x, int(height * 1.01)),
        (int(width * 0.34), int(height * 0.17)),
        0,
        180,
        360,
        (38, 48, 69),
        -1,
        cv2.LINE_AA,
    )
    # Hair silhouette frames a tapered face.
    cv2.ellipse(
        canvas,
        (center_x, int(height * 0.49)),
        (face_half_width + int(width * 0.13), int(height * 0.53)),
        0,
        0,
        360,
        (15, 20, 31),
        -1,
        cv2.LINE_AA,
    )
    cv2.ellipse(
        canvas,
        (center_x, face_bottom - int(height * 0.035)),
        (int(face_half_width * 0.27), int(height * 0.19)),
        0,
        0,
        360,
        (120, 165, 200),
        -1,
        cv2.LINE_AA,
    )

    hair_left = center_x - int(face_half_width * 1.02)
    hair_right = center_x + int(face_half_width * 1.02)
    cap_y = face_top + int(height * 0.20)
    cap_outline = cubic_bezier_points(
        (hair_left, cap_y),
        (hair_left - 4, face_top + 20),
        (center_x - int(face_half_width * 0.74), face_top - 18),
        (center_x - int(face_half_width * 0.48), face_top - 6),
    )
    cap_outline += cubic_bezier_points(
        cap_outline[-1],
        (center_x - int(face_half_width * 0.10), face_top - 26),
        (center_x + int(face_half_width * 0.40), face_top - 12),
        (center_x + int(face_half_width * 0.83), face_top + 22),
    )[1:]
    cap_outline += cubic_bezier_points(
        cap_outline[-1],
        (hair_right + 3, face_top + 58),
        (hair_right + 2, face_top + 92),
        (hair_right, cap_y),
    )[1:]
    cap_outline += cubic_bezier_points(
        cap_outline[-1],
        (center_x + int(face_half_width * 0.78), face_top + int(height * 0.13)),
        (center_x + int(face_half_width * 0.22), face_top + int(height * 0.11)),
        (center_x - int(face_half_width * 0.12), face_top + int(height * 0.15)),
    )[1:]
    cap_outline += cubic_bezier_points(
        cap_outline[-1],
        (center_x - int(face_half_width * 0.48), face_top + int(height * 0.18)),
        (center_x - int(face_half_width * 0.82), face_top + int(height * 0.18)),
        (hair_left, cap_y),
    )[1:]
    cap_points = np.array(cap_outline, dtype=np.int32)

    # Curved strands add shape and shine to the dark hair.
    for side in (-1, 1):
        hairline = cubic_bezier_points(
            (center_x + side * int(face_half_width * 0.78), face_top + 20),
            (center_x + side * int(face_half_width * 1.28), int(height * 0.34)),
            (center_x + side * int(face_half_width * 1.20), int(height * 0.72)),
            (center_x + side * int(face_half_width * 1.05), int(height * 0.96)),
        )
        cv2.polylines(
            canvas,
            [np.array(hairline, dtype=np.int32)],
            False,
            (42, 52, 72),
            max(2, width // 260),
            cv2.LINE_AA,
        )

    cv2.fillPoly(canvas, [face_points], (120, 165, 200), cv2.LINE_AA)
    face_mask = np.zeros((height, width), dtype=np.uint8)
    cv2.fillPoly(face_mask, [face_points], 255, cv2.LINE_AA)

    y, x = np.ogrid[:height, :width]
    light = np.clip(
        1.0 - np.abs(x - center_x) / max(face_half_width, 1) * 0.42,
        0.5,
        1.0,
    )
    light = light * np.clip(
        1.05 - np.abs(y - height * 0.39) / height * 0.45,
        0.7,
        1.0,
    )
    skin = np.empty((height, width, 3), dtype=np.uint8)
    skin[:] = (120, 165, 200)
    skin = np.clip(skin.astype(np.float32) * light[:, :, None], 0, 255).astype(
        np.uint8
    )
    canvas[:] = np.where(face_mask[:, :, None] > 0, skin, canvas)

    cv2.fillPoly(canvas, [cap_points], (17, 23, 36), cv2.LINE_AA)
    cv2.polylines(
        canvas,
        [cap_points],
        False,
        (54, 65, 82),
        max(2, width // 360),
        cv2.LINE_AA,
    )
    fringe = cubic_bezier_points(
        (center_x + int(face_half_width * 0.40), face_top + int(height * 0.03)),
        (center_x + int(face_half_width * 0.15), face_top + int(height * 0.12)),
        (center_x - int(face_half_width * 0.36), face_top + int(height * 0.20)),
        (center_x - int(face_half_width * 0.84), face_top + int(height * 0.20)),
    )
    cv2.polylines(
        canvas,
        [np.array(fringe, dtype=np.int32)],
        False,
        (47, 57, 75),
        max(2, width // 420),
        cv2.LINE_AA,
    )
    for offset in (-0.08, 0.02, 0.12):
        strand = cubic_bezier_points(
            (center_x + int(face_half_width * (0.50 + offset)), face_top + 20),
            (center_x + int(face_half_width * (0.33 + offset)), face_top + 45),
            (center_x + int(face_half_width * (0.07 + offset)), face_top + 68),
            (center_x - int(face_half_width * (0.24 - offset)), face_top + 82),
        )
        cv2.polylines(
            canvas,
            [np.array(strand, dtype=np.int32)],
            False,
            (37, 46, 64),
            1,
            cv2.LINE_AA,
        )

    # Ears peek out naturally at the sides of the face.
    ear_y = int(height * 0.49)
    for side in (-1, 1):
        ear_x = center_x + side * int(face_half_width * 0.96)
        cv2.ellipse(
            canvas,
            (ear_x, ear_y),
            (max(8, width // 90), max(18, height // 17)),
            0,
            0,
            360,
            (92, 130, 165),
            -1,
            cv2.LINE_AA,
        )
        cv2.ellipse(
            canvas,
            (ear_x, ear_y),
            (max(4, width // 180), max(10, height // 30)),
            0,
            0,
            360,
            (68, 103, 140),
            2,
            cv2.LINE_AA,
        )
        cv2.ellipse(
            canvas,
            (ear_x, ear_y + int(height * 0.065)),
            (max(5, width // 115), max(8, height // 40)),
            0,
            0,
            360,
            (56, 156, 222),
            2,
            cv2.LINE_AA,
        )

    # Gentle cheek color, clipped to the face.
    for side in (-1, 1):
        cheek = np.zeros((height, width), dtype=np.uint8)
        cheek_x = center_x + side * int(face_half_width * 0.59)
        cheek_y = int(height * 0.58)
        cv2.ellipse(
            cheek,
            (cheek_x, cheek_y),
            (max(18, width // 28), max(8, height // 34)),
            0,
            0,
            360,
            80,
            -1,
            cv2.LINE_AA,
        )
        cheek = cv2.GaussianBlur(cheek, (0, 0), max(8, width // 45))
        cheek = cv2.bitwise_and(cheek, face_mask)
        alpha = cheek[:, :, None].astype(np.float32) / 255.0 * 0.28
        canvas[:] = (
            canvas * (1 - alpha)
            + np.array((145, 155, 210), dtype=np.float32) * alpha
        ).astype(np.uint8)

    # Brows sit above, rather than merging with, the eyelids.
    eye_spacing = int(min(width * 0.12, height * 0.205))
    eye_y = int(height * 0.43)
    for side in (-1, 1):
        eye_x = center_x + side * eye_spacing
        inner_x = eye_x - side * int(width * 0.045)
        outer_x = eye_x + side * int(width * 0.065)
        brow_y = eye_y - int(height * 0.105)
        brow_points = cubic_bezier_points(
            (int(inner_x), brow_y),
            (int(eye_x - side * width * 0.025), brow_y - int(height * 0.045)),
            (int(eye_x + side * width * 0.025), brow_y - int(height * 0.040)),
            (int(outer_x), brow_y + int(height * 0.005)),
        )
        cv2.polylines(
            canvas,
            [np.array(brow_points, dtype=np.int32)],
            False,
            (42, 48, 61),
            max(4, width // 190),
            cv2.LINE_AA,
        )

    # Subtle curved nose bridge and softly shaded tip.
    nose_color = (87, 124, 160)
    nose_bridge = cubic_bezier_points(
        (center_x - 2, int(height * 0.51)),
        (center_x - 5, int(height * 0.57)),
        (center_x + 4, int(height * 0.62)),
        (center_x, int(height * 0.66)),
    )
    cv2.polylines(
        canvas,
        [np.array(nose_bridge, dtype=np.int32)],
        False,
        nose_color,
        2,
        cv2.LINE_AA,
    )
    cv2.ellipse(
        canvas,
        (center_x, int(height * 0.665)),
        (max(8, width // 45), max(3, height // 90)),
        0,
        0,
        360,
        (88, 123, 158),
        2,
        cv2.LINE_AA,
    )
    for side in (-1, 1):
        cv2.ellipse(
            canvas,
            (center_x + side * max(7, width // 110), int(height * 0.667)),
            (max(3, width // 180), max(1, height // 270)),
            0,
            0,
            360,
            (79, 111, 145),
            -1,
            cv2.LINE_AA,
        )
    lip_y = int(height * 0.735)
    lip_half_width = int(width * 0.048)
    lip_height = max(7, int(height * 0.026))
    left_corner = (center_x - lip_half_width, lip_y)
    right_corner = (center_x + lip_half_width, lip_y)
    cupid_left = (center_x - int(lip_half_width * 0.20), lip_y - lip_height // 2)
    cupid_right = (center_x + int(lip_half_width * 0.20), lip_y - lip_height // 2)
    upper_lip = cubic_bezier_points(
        left_corner,
        (center_x - int(lip_half_width * 0.68), lip_y - lip_height),
        (center_x - int(lip_half_width * 0.46), lip_y - lip_height),
        cupid_left,
    )
    upper_lip += cubic_bezier_points(
        cupid_left,
        (center_x - int(lip_half_width * 0.05), lip_y - lip_height // 3),
        (center_x + int(lip_half_width * 0.05), lip_y - lip_height // 3),
        cupid_right,
    )[1:]
    upper_lip += cubic_bezier_points(
        cupid_right,
        (center_x + int(lip_half_width * 0.46), lip_y - lip_height),
        (center_x + int(lip_half_width * 0.68), lip_y - lip_height),
        right_corner,
    )[1:]
    upper_lip += [left_corner]
    lower_lip = cubic_bezier_points(
        right_corner,
        (center_x + int(lip_half_width * 0.58), lip_y + lip_height),
        (center_x - int(lip_half_width * 0.58), lip_y + lip_height),
        left_corner,
    )
    lower_lip += [right_corner]
    cv2.fillPoly(
        canvas,
        [np.array(upper_lip, dtype=np.int32)],
        (82, 92, 152),
        cv2.LINE_AA,
    )
    cv2.fillPoly(
        canvas,
        [np.array(lower_lip, dtype=np.int32)],
        (105, 117, 184),
        cv2.LINE_AA,
    )
    cv2.polylines(
        canvas,
        [np.array(upper_lip[: len(upper_lip) - 1], dtype=np.int32)],
        False,
        (69, 78, 132),
        1,
        cv2.LINE_AA,
    )


def draw_eye(
    canvas: np.ndarray,
    now: float,
    mouse_x: int,
    mouse_y: int,
    blink: float,
    width: int,
    height: int,
    center_x: int | None = None,
) -> None:
    center_x = width // 2 if center_x is None else center_x
    center_y = int(height * 0.43)
    half_width = int(min(width * 0.105, height * 0.15))
    half_height = int(min(height * 0.075, width * 0.065) * blink)

    if half_height < 7:
        half_height = 7

    mask, outline = create_eye_mask(
        height,
        width,
        center_x,
        center_y,
        half_width,
        half_height,
    )

    upper_lid = outline[:81]
    shadow = np.zeros((height, width), dtype=np.uint8)
    cv2.polylines(
        shadow,
        [np.array(upper_lid, dtype=np.int32)],
        False,
        180,
        max(12, width // 65),
        cv2.LINE_AA,
    )
    shadow = cv2.GaussianBlur(shadow, (0, 0), 7)
    shadow_alpha = shadow[:, :, None].astype(np.float32) / 255.0 * 0.22
    canvas[:] = (
        canvas * (1 - shadow_alpha)
        + np.array((112, 128, 174), dtype=np.float32) * shadow_alpha
    ).astype(np.uint8)

    if blink <= 0.12:
        cv2.fillPoly(canvas, [np.array(outline, dtype=np.int32)], (112, 154, 190))
        cv2.polylines(
            canvas,
            [np.array(upper_lid, dtype=np.int32)],
            False,
            (35, 40, 56),
            3,
            cv2.LINE_AA,
        )
        return

    y, x = np.ogrid[:height, :width]
    dx = x - center_x
    dy = y - center_y
    radial = np.sqrt((dx / max(half_width, 1)) ** 2 + (dy / max(half_height, 1)) ** 2)
    darkness = np.clip(radial * 10 - 5, 0, 1)
    sclera = np.empty((height, width, 3), dtype=np.uint8)
    sclera[:] = (205, 210, 205)
    sclera[..., 0] = 205 - (darkness * 28).astype(np.uint8)
    sclera[..., 1] = 210 - (darkness * 31).astype(np.uint8)
    sclera[..., 2] = 205 - (darkness * 38).astype(np.uint8)
    canvas[:] = np.where(mask[..., None] > 0, sclera, canvas)

    # Constrain pupil/iris movement so it remains inside the eye.
    pointer_dx = clamp((mouse_x - center_x) / max(half_width, 1), -1.0, 1.0)
    pointer_dy = clamp((mouse_y - center_y) / max(half_height, 1), -1.0, 1.0)
    eye_dx = int(pointer_dx * half_width * 0.19)
    eye_dy = int(pointer_dy * half_height * 0.18)
    iris_x = center_x + eye_dx
    iris_y = center_y + eye_dy
    iris_radius = int(min(half_width * 0.29, half_height * 0.60, 82))
    iris_radius = max(iris_radius, 8)

    # Iris glow and soft rim.
    iris_glow = np.zeros((height, width), dtype=np.uint8)
    cv2.circle(
        iris_glow,
        (iris_x, iris_y),
        iris_radius + 8,
        255,
        -1,
        cv2.LINE_AA,
    )
    iris_glow = cv2.bitwise_and(iris_glow, mask)
    add_glow(canvas, iris_glow, (80, 120, 210), 12)

    cv2.circle(
        canvas,
        (iris_x, iris_y),
        iris_radius,
        (38, 82, 145),
        -1,
        cv2.LINE_AA,
    )
    cv2.circle(
        canvas,
        (iris_x, iris_y),
        iris_radius,
        (24, 48, 96),
        4,
        cv2.LINE_AA,
    )

    # Fine radial fibers remain visible above the iris base.
    for step in range(48):
        angle = step * TAU / 48 + math.sin(now * 0.35 + step) * 0.018
        inner = iris_radius * 0.34
        outer = iris_radius * 0.94
        start = (
            int(iris_x + math.cos(angle) * inner),
            int(iris_y + math.sin(angle) * inner),
        )
        end = (
            int(iris_x + math.cos(angle) * outer),
            int(iris_y + math.sin(angle) * outer),
        )
        color = (48, 108, 169)
        cv2.line(canvas, start, end, color, 1, cv2.LINE_AA)

    # Fine amber flecks, characteristic of brown eyes.
    fleck_random = random.Random(center_x)
    for fleck in range(24):
        angle = fleck_random.random() * TAU
        distance = fleck_random.uniform(0.44, 0.82) * iris_radius
        fleck_x = int(iris_x + math.cos(angle) * distance)
        fleck_y = int(iris_y + math.sin(angle) * distance)
        fleck_radius = fleck_random.randint(1, 3)
        cv2.circle(
            canvas,
            (fleck_x, fleck_y),
            fleck_radius,
            (90, 155, 205),
            -1,
            cv2.LINE_AA,
        )

    # Pupil with a faint animated aperture.
    pupil_radius = int(iris_radius * (0.34 + 0.025 * math.sin(now * 2.2)))
    cv2.circle(
        canvas,
        (iris_x, iris_y),
        pupil_radius + 5,
        (10, 15, 22),
        -1,
        cv2.LINE_AA,
    )
    cv2.circle(
        canvas,
        (iris_x, iris_y),
        pupil_radius,
        (0, 4, 8),
        -1,
        cv2.LINE_AA,
    )

    for spoke in range(8):
        angle = spoke * TAU / 8 + now * 0.05
        radius = pupil_radius * 0.72
        point = (
            int(iris_x + math.cos(angle) * radius),
            int(iris_y + math.sin(angle) * radius),
        )
        cv2.line(
            canvas,
            (iris_x, iris_y),
            point,
            (34, 48, 58),
            1,
            cv2.LINE_AA,
        )

    # Specular highlights.
    highlight_x = iris_x - int(iris_radius * 0.34)
    highlight_y = iris_y - int(iris_radius * 0.38)
    cv2.circle(
        canvas,
        (highlight_x, highlight_y),
        max(5, iris_radius // 9),
        (255, 255, 255),
        -1,
        cv2.LINE_AA,
    )
    cv2.circle(
        canvas,
        (highlight_x + iris_radius // 5, highlight_y + iris_radius // 6),
        max(2, iris_radius // 22),
        (200, 245, 255),
        -1,
        cv2.LINE_AA,
    )

    # Eye outline and eyelid lines.
    cv2.polylines(
        canvas,
        [np.array(outline, dtype=np.int32)],
        True,
        (55, 72, 92),
        3,
        cv2.LINE_AA,
    )
    cv2.polylines(
        canvas,
        [np.array(outline, dtype=np.int32)],
        True,
        (160, 178, 190),
        1,
        cv2.LINE_AA,
    )

    # Natural upper eyelashes follow the curve of the upper eyelid.
    cv2.polylines(
        canvas,
        [np.array(upper_lid, dtype=np.int32)],
        False,
        (25, 30, 43),
        max(2, width // 320),
        cv2.LINE_AA,
    )
    lash_count = 15
    for lash_index in range(lash_count):
        index = int(lash_index * (len(upper_lid) - 1) / (lash_count - 1))
        origin_x, origin_y = upper_lid[index]
        normalized = lash_index / (lash_count - 1)
        if normalized < 0.5:
            outward = -1
        else:
            outward = 1

        distance = lash_index / max(lash_count - 1, 1)
        lash_length = int(9 + abs(distance - 0.5) * 16)

        side_curve = outward * int(lash_length * 0.50)
        tip_x = origin_x + side_curve
        tip_y = origin_y - lash_length
        control_x = origin_x + side_curve // 2
        control_y = origin_y - lash_length // 2

        lash_points = []
        for step in range(9):
            t = step / 8
            point_x = int(
                (1 - t) ** 2 * origin_x
                + 2 * (1 - t) * t * control_x
                + t**2 * tip_x
            )
            point_y = int(
                (1 - t) ** 2 * origin_y
                + 2 * (1 - t) * t * control_y
                + t**2 * tip_y
            )
            lash_points.append((point_x, point_y))

        cv2.polylines(
            canvas,
            [np.array(lash_points, dtype=np.int32)],
            False,
            (12, 16, 22),
            1,
            cv2.LINE_AA,
        )

    # A delicate line of shorter lower lashes.
    lower_lid = outline[81:]
    for lash_index in (8, 20, 32, 44, 56, 68, 76):
        if lash_index >= len(lower_lid):
            continue
        origin_x, origin_y = lower_lid[lash_index]
        normalized = lash_index / max(len(lower_lid) - 1, 1)
        outward = -1 if normalized < 0.5 else 1
        tip_x = origin_x + outward * 5
        tip_y = origin_y + 10
        cv2.line(
            canvas,
            (origin_x, origin_y),
            (tip_x, tip_y),
            (18, 22, 27),
            1,
            cv2.LINE_AA,
        )


def calculate_blink(now: float, last_blink: list[float]) -> float:
    if now - last_blink[0] > last_blink[1]:
        last_blink[0] = now
        last_blink[1] = random.uniform(3.2, 6.5)

    elapsed = now - last_blink[0]
    blink_duration = 0.32
    if elapsed >= blink_duration:
        return 1.0

    if elapsed < blink_duration * 0.5:
        progress = elapsed / (blink_duration * 0.5)
        return 1.0 - ease_in_out(progress) * 0.92

    progress = (elapsed - blink_duration * 0.5) / (blink_duration * 0.5)
    return 0.08 + ease_in_out(progress) * 0.92


def run(width: int = 960, height: int = 540, duration: float = 20.0) -> None:
    cv2.namedWindow(FULLSCREEN, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(FULLSCREEN, width, height)

    mouse_x = width // 2
    mouse_y = int(height * 0.43)

    def on_mouse(event: int, x: int, y: int, flags: int, userdata: object) -> None:
        nonlocal mouse_x, mouse_y
        mouse_x = x
        mouse_y = y

    cv2.setMouseCallback(FULLSCREEN, on_mouse)

    y, x = np.ogrid[:height, :width]
    vignette = np.sqrt(
        ((x - width / 2) / (width / 2)) ** 2
        + ((y - height / 2) / (height / 2)) ** 2
    )
    vignette = np.clip(vignette, 0, 1)
    background = np.empty((height, width, 3), dtype=np.uint8)
    background[:] = (9 + (np.clip(1 - vignette, 0, 1) * 12)[:, :, None]).astype(
        np.uint8
    )
    cinematic_glow = np.clip(
        1
        - np.sqrt(
            ((x - width / 2) / (width * 0.48)) ** 2
            + ((y - height * 0.45) / (height * 0.72)) ** 2
        ),
        0,
        1,
    )
    warm_light = cinematic_glow[:, :, None] * np.array(
        (18, 30, 48),
        dtype=np.float32,
    )
    background[:] = np.clip(
        background.astype(np.float32) + warm_light,
        0,
        255,
    ).astype(np.uint8)

    bokeh = np.zeros((height, width), dtype=np.uint8)
    for point_x, point_y, radius in (
        (width * 0.12, height * 0.28, 16),
        (width * 0.87, height * 0.23, 12),
        (width * 0.10, height * 0.72, 10),
        (width * 0.91, height * 0.68, 18),
    ):
        cv2.circle(
            bokeh,
            (int(point_x), int(point_y)),
            radius,
            150,
            -1,
            cv2.LINE_AA,
        )
    bokeh = cv2.GaussianBlur(bokeh, (0, 0), 16)
    bokeh_alpha = bokeh[:, :, None].astype(np.float32) / 255.0 * 0.18
    background[:] = (
        background * (1 - bokeh_alpha)
        + np.array((46, 72, 112), dtype=np.float32) * bokeh_alpha
    ).astype(np.uint8)
    draw_beauty_portrait(background, 0, width, height, 1.0)
    portrait_base = background.copy()

    random.seed()
    last_blink = [time.monotonic() - 2.0, 3.8]
    start = time.monotonic()
    previous_frame = start
    gaze_x = float(mouse_x)
    gaze_y = float(mouse_y)

    while True:
        now = time.monotonic()
        delta_time = min(now - previous_frame, 0.1)
        previous_frame = now
        tracking_ease = 1 - math.exp(-8.5 * delta_time)
        gaze_x += (mouse_x - gaze_x) * tracking_ease
        gaze_y += (mouse_y - gaze_y) * tracking_ease
        elapsed = now - start
        blink = calculate_blink(elapsed, last_blink)

        canvas = portrait_base.copy()

        eye_spacing = int(min(width * 0.12, height * 0.205))
        draw_eye(
            canvas,
            elapsed,
            int(gaze_x),
            int(gaze_y),
            blink,
            width,
            height,
            center_x=width // 2 - eye_spacing,
        )
        draw_eye(
            canvas,
            elapsed,
            int(gaze_x),
            int(gaze_y),
            blink,
            width,
            height,
            center_x=width // 2 + eye_spacing,
        )

        # Cinematic top and bottom bars.
        cv2.rectangle(canvas, (0, 0), (width, 24), (4, 6, 10), -1)
        cv2.rectangle(canvas, (0, height - 24), (width, height), (4, 6, 10), -1)

        cv2.putText(
            canvas,
            "PORTRAIT  /  BROWN EYES",
            (34, height - 42),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            (150, 190, 210),
            1,
            cv2.LINE_AA,
        )

        cv2.imshow(FULLSCREEN, canvas)
        key = cv2.waitKey(16) & 0xFF
        if key in (27, ord("q")):
            break
        if elapsed >= duration:
            break

    cv2.destroyAllWindows()


if __name__ == "__main__":
    run()