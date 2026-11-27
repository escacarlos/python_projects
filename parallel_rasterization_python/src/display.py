import pygame

SCREEN_WIDTH = 128
SCREEN_HEIGHT = 128
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 800
FPS = 30


class Display:
    def __init__(self) -> None:
        pygame.init()
        self.window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Triangle rasterization")
        self.framebuffer = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()

    def clear(self, color: tuple[int, int, int, int]) -> None:
        self.framebuffer.fill(color)

    def draw_pixel(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < SCREEN_WIDTH and 0 <= y < SCREEN_HEIGHT:
            self.framebuffer.set_at((x, y), color)

    def present(self) -> None:
        scaled = pygame.transform.scale(
            self.framebuffer,
            (WINDOW_WIDTH, WINDOW_HEIGHT),
        )
        self.window.blit(scaled, (0, 0))
        pygame.display.flip()
        self.clock.tick(FPS)

    def close(self) -> None:
        pygame.quit()
