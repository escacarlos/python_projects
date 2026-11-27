import math
from typing import Iterator, Tuple

from vec2 import Vec2

Color = Tuple[int, int, int]


def edge_cross(a: Vec2, b: Vec2, p: Vec2) -> float:
    ab = b - a
    ap = p - a
    return ab.x * ap.y - ab.y * ap.x


def is_top_left(start: Vec2, end: Vec2) -> bool:
    edge = end - start
    is_top_edge = edge.y == 0 and edge.x > 0
    is_left_edge = edge.y < 0
    return is_top_edge or is_left_edge


def triangle_pixels(
    v0: Vec2,
    v1: Vec2,
    v2: Vec2,
    colors: Tuple[Color, Color, Color],
) -> Iterator[Tuple[int, int, Tuple[int, int, int, int]]]:
    x_min = math.floor(min(v0.x, v1.x, v2.x))
    y_min = math.floor(min(v0.y, v1.y, v2.y))
    x_max = math.ceil(max(v0.x, v1.x, v2.x))
    y_max = math.ceil(max(v0.y, v1.y, v2.y))

    delta_w0_col = v1.y - v2.y
    delta_w1_col = v2.y - v0.y
    delta_w2_col = v0.y - v1.y
    delta_w0_row = v2.x - v1.x
    delta_w1_row = v0.x - v2.x
    delta_w2_row = v1.x - v0.x

    area = edge_cross(v0, v1, v2)
    if area == 0:
        return

    bias0 = 0.0 if is_top_left(v1, v2) else -0.0001
    bias1 = 0.0 if is_top_left(v2, v0) else -0.0001
    bias2 = 0.0 if is_top_left(v0, v1) else -0.0001

    p0 = Vec2(x_min + 0.5, y_min + 0.5)
    w0_row = edge_cross(v1, v2, p0) + bias0
    w1_row = edge_cross(v2, v0, p0) + bias1
    w2_row = edge_cross(v0, v1, p0) + bias2

    for y in range(y_min, y_max + 1):
        w0 = w0_row
        w1 = w1_row
        w2 = w2_row
        for x in range(x_min, x_max + 1):
            if w0 >= 0 and w1 >= 0 and w2 >= 0:
                alpha = w0 / area
                beta = w1 / area
                gamma = w2 / area

                red = round(alpha * colors[0][0] + beta * colors[1][0] + gamma * colors[2][0])
                green = round(alpha * colors[0][1] + beta * colors[1][1] + gamma * colors[2][1])
                blue = round(alpha * colors[0][2] + beta * colors[1][2] + gamma * colors[2][2])
                yield x, y, (red, green, blue, 255)

            w0 += delta_w0_col
            w1 += delta_w1_col
            w2 += delta_w2_col

        w0_row += delta_w0_row
        w1_row += delta_w1_row
        w2_row += delta_w2_row
