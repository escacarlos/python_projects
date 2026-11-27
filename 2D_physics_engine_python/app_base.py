from __future__ import annotations

from pathlib import Path
import pygame

from engine import Vec2


ROOT = Path(__file__).resolve().parent
BACKGROUND = (15, 7, 33)


class Application:
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.running = True
        self.clock = pygame.time.Clock()
        self._textures: dict[str, pygame.Surface] = {}
        self._scaled_textures: dict[tuple[str, int, int], pygame.Surface] = {}

    def texture(self, asset: str) -> pygame.Surface:
        if asset not in self._textures:
            path = ROOT / "assets" / asset
            self._textures[asset] = pygame.image.load(path).convert_alpha()
        return self._textures[asset]

    def events(self) -> None:
        raise NotImplementedError

    def update(self, dt: float) -> None:
        raise NotImplementedError

    def render(self) -> None:
        raise NotImplementedError

    def run(self, max_frames: int | None = None) -> None:
        self.setup()
        frames = 0
        while self.running and (max_frames is None or frames < max_frames):
            elapsed = self.clock.tick(60) / 1000.0
            self.events()
            self.update(min(elapsed, 0.016))
            self.render()
            pygame.display.flip()
            frames += 1

    def setup(self) -> None:
        raise NotImplementedError

    def draw_line(self, start: Vec2, end: Vec2, color: tuple[int, int, int], width: int = 1) -> None:
        pygame.draw.line(self.screen, color, (round(start.x), round(start.y)), (round(end.x), round(end.y)), width)

    def draw_circle(self, position: Vec2, radius: float, color: tuple[int, int, int], width: int = 0) -> None:
        pygame.draw.circle(self.screen, color, (round(position.x), round(position.y)), max(1, round(radius)), width)

    def draw_texture(self, asset: str, position: Vec2, size: tuple[float, float], rotation: float = 0.0) -> None:
        width, height = max(1, round(size[0])), max(1, round(size[1]))
        key = (asset, width, height)
        if key not in self._scaled_textures:
            self._scaled_textures[key] = pygame.transform.smoothscale(self.texture(asset), (width, height))
        image = self._scaled_textures[key]
        image = pygame.transform.rotate(image, -rotation * 57.2958)
        self.screen.blit(image, image.get_rect(center=(round(position.x), round(position.y))))
