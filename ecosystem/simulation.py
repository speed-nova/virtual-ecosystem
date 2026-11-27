"""Discrete-time ecosystem engine.

One call to ``step`` advances the simulation by one day.  Rendering and input
remain in the UI layer; this module only advances ecology state.
"""

from __future__ import annotations

from .config import SimulationConfig
from .rules import grow_grass, remove_dead, update_rabbits, update_wolves
from .rng import Rng
from .world import World


class Simulation:
    def __init__(
        self,
        config: SimulationConfig,
        world: World,
        rng: Rng | None = None,
    ) -> None:
        self.config = config
        self.world = world
        self.rng = rng if rng is not None else world.rng
        self.day = 0

    def step(self) -> None:
        """Advance the ecosystem by one day."""
        grow_grass(self.world)
        update_rabbits(self.world, self.rng)
        update_wolves(self.world, self.rng)
        remove_dead(self.world)
        self.day += 1
