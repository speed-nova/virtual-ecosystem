"""World container and initial population generation.

The world owns all entities and the seeded RNG used to place them.  It has no
Pygame dependency; rendering reads from this object through the UI layer.
"""

from __future__ import annotations

from .config import SimulationConfig
from .entities import EntityFactory, Grass, Rabbit, Wolf
from .rng import Rng


class World:
    def __init__(self, config: SimulationConfig, rng: Rng) -> None:
        self.config = config
        self.rng = rng
        self.factory = EntityFactory()
        self.grass: list[Grass] = []
        self.rabbits: list[Rabbit] = []
        self.wolves: list[Wolf] = []
        self._spawn_initial_population()

    @property
    def width(self) -> int:
        return self.config.world.width

    @property
    def height(self) -> int:
        return self.config.world.height

    def _random_cell(self) -> tuple[int, int]:
        return self.rng.randrange(self.width), self.rng.randrange(self.height)

    def _spawn_initial_population(self) -> None:
        self._spawn_grass()
        self.rabbits = [
            self.factory.rabbit(*self._random_cell(), self.config.rabbit)
            for _ in range(self.config.rabbit.initial_count)
        ]
        self.wolves = [
            self.factory.wolf(*self._random_cell(), self.config.wolf)
            for _ in range(self.config.wolf.initial_count)
        ]

    def _spawn_grass(self) -> None:
        cells = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            for _ in range(self.config.grass.max_per_cell)
        ]
        self.rng.shuffle(cells)
        for x, y in cells[: self.config.grass.initial_count]:
            self.grass.append(self.factory.grass(x, y, self.config.grass))
