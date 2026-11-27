import time

import pygame

from display import Display, SCREEN_HEIGHT, SCREEN_WIDTH
from rasterizer import triangle_pixels
from vec2 import Vec2


VERTICES = (
    Vec2(40, 40),
    Vec2(80, 40),
    Vec2(40, 80),
    Vec2(90, 90),
)

COLORS = (
    (255, 0, 0),
    (0, 255, 0),
    (0, 0, 255),
)


def process_input() -> bool:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return False
    return True


def main() -> int:
    display = Display()
    is_running = True

    try:
        while is_running:
            is_running = process_input()
            if not is_running:
                break

            display.clear((0, 0, 0, 255))
            angle = (time.monotonic() * 0.1)
            center = Vec2(SCREEN_WIDTH / 2.0, SCREEN_HEIGHT / 2.0)
            rotated = tuple(vertex.rotate(center, angle) for vertex in VERTICES)

            for triangle in ((rotated[0], rotated[1], rotated[2]),
                             (rotated[3], rotated[2], rotated[1])):
                for x, y, color in triangle_pixels(triangle[0], triangle[1], triangle[2], COLORS):
                    display.draw_pixel(x, y, color)

            display.present()
    finally:
        display.close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
