"""Entity state for grass, rabbits and wolves.

Each organism owns its own energy, age and reproduction cooldown.  Movement and
interactions belong in ecology rules, not in these data containers.
"""

from __future__ import annotations

from dataclasses import dataclass

from .config import GrassConfig, RabbitConfig, WolfConfig


@dataclass(slots=True)
class Entity:
    entity_id: int
    x: int
    y: int
    alive: bool = True

    def kill(self) -> None:
        self.alive = False


@dataclass(slots=True)
class Organism(Entity):
    energy: float = 0.0
    age: int = 0


@dataclass(slots=True)
class Grass(Entity):
    """A grass patch occupying one world cell."""

    growth: float = 0.0


@dataclass(slots=True)
class Animal(Organism):
    reproduction_cooldown: int = 0


@dataclass(slots=True)
class Rabbit(Animal):
    """Herbivore that eats grass."""


@dataclass(slots=True)
class Wolf(Animal):
    """Carnivore that hunts rabbits."""


class EntityIdAllocator:
    """Monotonic id source shared by all entities in one simulation."""

    def __init__(self, start: int = 1) -> None:
        if start < 1:
            raise ValueError("start must be >= 1")
        self._next_id = start

    def next(self) -> int:
        value = self._next_id
        self._next_id += 1
        return value


class EntityFactory:
    """Create entities with unique ids and configured initial state."""

    def __init__(self, ids: EntityIdAllocator | None = None) -> None:
        self.ids = ids if ids is not None else EntityIdAllocator()

    def grass(self, x: int, y: int, config: GrassConfig) -> Grass:
        return Grass(
            entity_id=self.ids.next(),
            x=x,
            y=y,
            growth=config.initial_growth,
        )

    def rabbit(
        self,
        x: int,
        y: int,
        config: RabbitConfig,
        energy: float | None = None,
    ) -> Rabbit:
        return Rabbit(
            entity_id=self.ids.next(),
            x=x,
            y=y,
            energy=config.initial_energy if energy is None else energy,
        )

    def wolf(
        self,
        x: int,
        y: int,
        config: WolfConfig,
        energy: float | None = None,
    ) -> Wolf:
        return Wolf(
            entity_id=self.ids.next(),
            x=x,
            y=y,
            energy=config.initial_energy if energy is None else energy,
        )
