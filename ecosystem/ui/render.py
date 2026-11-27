"""Pygame drawing for the forest and its organisms.

All visuals are built from simple primitives so the project has no external
image assets.
"""

from __future__ import annotations

import pygame

from ..config import SimulationConfig
from ..entities import Grass, Rabbit, Wolf
from ..world import World

BACKGROUND_DARK = (18, 40, 24)
BACKGROUND_LIGHT = (24, 54, 30)
GRASS_BLADE = (74, 156, 70)
GRASS_SHADOW = (44, 108, 46)
RABBIT_BODY = (234, 230, 220)
RABBIT_DETAIL = (174, 164, 154)
WOLF_BODY = (96, 100, 112)
WOLF_DETAIL = (52, 54, 64)
HUD_TEXT = (232, 242, 222)
HUD_PANEL = (6, 16, 8, 150)


class Renderer:
    def __init__(self, config: SimulationConfig, world: World) -> None:
        self.config = config
        self.world = world
        self.background = self._build_background()
        self.font = pygame.font.Font(None, 22)

    def draw(self, screen: pygame.Surface, fps: float, day: int) -> None:
        screen.blit(self.background, (0, 0))
        self._draw_grass(screen)
        self._draw_rabbits(screen)
        self._draw_wolves(screen)
        self._draw_hud(screen, fps, day)

    def _build_background(self) -> pygame.Surface:
        width, height = self.config.world.pixel_size
        surface = pygame.Surface((width, height))
        surface.fill(BACKGROUND_DARK)

        cell = self.config.world.cell_size
        for y in range(self.config.world.height):
            for x in range(self.config.world.width):
                if (x + y) % 2 == 0:
                    rect = pygame.Rect(x * cell, y * cell, cell, cell)
                    surface.fill(BACKGROUND_LIGHT, rect)
        return surface

    def _cell_center(self, x: int, y: int) -> tuple[int, int]:
        cell = self.config.world.cell_size
        return x * cell + cell // 2, y * cell + cell // 2

    def _draw_grass(self, screen: pygame.Surface) -> None:
        cell = self.config.world.cell_size
        max_half = max(2, cell // 4)
        width = max(1, cell // 10)
        max_growth = self.config.grass.max_growth

        for grass in self.world.grass:
            if grass.growth <= 0:
                continue

            ratio = min(1.0, grass.growth / max_growth)
            half = max(1, int(max_half * (0.35 + 0.65 * ratio)))
            color = GRASS_BLADE if ratio >= 0.5 else GRASS_SHADOW
            cx, cy = self._cell_center(grass.x, grass.y)
            pygame.draw.line(
                screen, GRASS_SHADOW, (cx, cy + half), (cx - half, cy - half), width
            )
            pygame.draw.line(
                screen, color, (cx, cy + half), (cx, cy - half - 1), width
            )
            pygame.draw.line(
                screen, color, (cx, cy + half), (cx + half, cy - half), width
            )

    def _draw_rabbits(self, screen: pygame.Surface) -> None:
        radius = max(2, self.config.world.cell_size // 3)
        for rabbit in self.world.rabbits:
            self._draw_rabbit(screen, rabbit, radius)

    def _draw_rabbit(
        self, screen: pygame.Surface, rabbit: Rabbit, radius: int
    ) -> None:
        cx, cy = self._cell_center(rabbit.x, rabbit.y)
        pygame.draw.circle(screen, RABBIT_BODY, (cx, cy), radius)
        ear = max(2, radius)
        pygame.draw.line(
            screen,
            RABBIT_DETAIL,
            (cx - radius // 2, cy - radius),
            (cx - radius // 2, cy - radius - ear),
            1,
        )
        pygame.draw.line(
            screen,
            RABBIT_DETAIL,
            (cx + radius // 2, cy - radius),
            (cx + radius // 2, cy - radius - ear),
            1,
        )
        pygame.draw.circle(
            screen,
            RABBIT_DETAIL,
            (cx + radius // 2, cy - radius // 3),
            max(1, radius // 3),
        )

    def _draw_wolves(self, screen: pygame.Surface) -> None:
        radius = max(3, self.config.world.cell_size // 2)
        for wolf in self.world.wolves:
            self._draw_wolf(screen, wolf, radius)

    def _draw_wolf(self, screen: pygame.Surface, wolf: Wolf, radius: int) -> None:
        cx, cy = self._cell_center(wolf.x, wolf.y)
        pygame.draw.circle(screen, WOLF_BODY, (cx, cy), radius)
        pygame.draw.polygon(
            screen,
            WOLF_DETAIL,
            [
                (cx - radius, cy - radius // 2),
                (cx - radius // 2, cy - radius * 2),
                (cx - radius // 4, cy - radius // 2),
            ],
        )
        pygame.draw.polygon(
            screen,
            WOLF_DETAIL,
            [
                (cx + radius, cy - radius // 2),
                (cx + radius // 2, cy - radius * 2),
                (cx + radius // 4, cy - radius // 2),
            ],
        )
        pygame.draw.circle(
            screen,
            WOLF_DETAIL,
            (cx + radius // 2, cy - radius // 3),
            max(1, radius // 3),
        )

    def _draw_hud(self, screen: pygame.Surface, fps: float, day: int) -> None:
        edible_grass = sum(
            1
            for grass in self.world.grass
            if grass.growth >= self.config.grass.min_growth_to_eat
        )
        text = (
            "Stage 2"
            f" | day={day}"
            f" | seed={self.config.seed}"
            f" | grass={len(self.world.grass)}"
            f" (edible {edible_grass})"
            f" | rabbits={len(self.world.rabbits)}"
            f" | wolves={len(self.world.wolves)}"
            f" | FPS={fps:.0f}"
        )
        label = self.font.render(text, True, HUD_TEXT)
        panel = pygame.Surface(
            (label.get_width() + 16, label.get_height() + 10), pygame.SRCALPHA
        )
        panel.fill(HUD_PANEL)
        screen.blit(panel, (6, 6))
        screen.blit(label, (14, 11))
