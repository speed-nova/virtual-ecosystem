"""Pygame window, event loop and fixed-timestep simulation driver."""

from __future__ import annotations

import pygame

from ..config import SimulationConfig
from ..simulation import Simulation
from .render import Renderer


class App:
    def __init__(
        self,
        config: SimulationConfig,
        simulation: Simulation,
        max_frames: int | None = None,
    ) -> None:
        self.config = config
        self.simulation = simulation
        self.world = simulation.world
        self.max_frames = max_frames
        self.running = True
        self.frame_count = 0
        self.accumulator = 0.0
        self.screen: pygame.Surface | None = None
        self.clock: pygame.time.Clock | None = None
        self.renderer: Renderer | None = None

    def run(self) -> int:
        pygame.init()
        try:
            self.screen = pygame.display.set_mode(self.config.world.pixel_size)
            pygame.display.set_caption(self.config.title)
            self.clock = pygame.time.Clock()
            self.renderer = Renderer(self.config, self.world)

            while self.running:
                dt = self.clock.tick(self.config.world.fps) / 1000.0
                self._handle_events()
                self._advance_simulation(dt)
                self._draw()
                pygame.display.flip()

                self.frame_count += 1
                if (
                    self.max_frames is not None
                    and self.frame_count >= self.max_frames
                ):
                    break
        finally:
            pygame.quit()
        return 0

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False

    def _advance_simulation(self, dt: float) -> None:
        ticks_per_second = (
            self.config.base_ticks_per_second * self.config.speed_multiplier
        )
        if ticks_per_second <= 0:
            return

        interval = 1.0 / ticks_per_second
        self.accumulator += dt
        steps = 0
        while (
            self.accumulator >= interval
            and steps < self.config.max_steps_per_frame
        ):
            self.simulation.step()
            self.accumulator -= interval
            steps += 1

        if steps >= self.config.max_steps_per_frame and self.accumulator >= interval:
            self.accumulator = 0.0

    def _draw(self) -> None:
        assert self.screen is not None
        assert self.clock is not None
        assert self.renderer is not None
        self.renderer.draw(
            self.screen,
            self.clock.get_fps(),
            self.simulation.day,
        )
