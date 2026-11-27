"""Central simulation parameters.

All tunable ecology and presentation values live here.  Core simulation code
must read from these objects instead of hard-coding numbers so experiments can
be reproduced and adjusted from one place.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class WorldConfig:
    width: int = 60
    height: int = 40
    cell_size: int = 14
    fps: int = 60

    @property
    def pixel_size(self) -> tuple[int, int]:
        return self.width * self.cell_size, self.height * self.cell_size


@dataclass(slots=True)
class GrassConfig:
    initial_count: int = 150
    max_per_cell: int = 1
    max_growth: float = 100.0
    initial_growth: float = 60.0
    growth_rate: float = 4.0
    min_growth_to_eat: float = 20.0
    bite_size: float = 25.0


@dataclass(slots=True)
class RabbitConfig:
    initial_count: int = 30
    max_energy: float = 100.0
    initial_energy: float = 60.0
    energy_decay: float = 0.8
    movement_energy_cost: float = 0.2
    grass_energy_gain: float = 18.0
    reproduction_threshold: float = 75.0
    reproduction_cost: float = 35.0
    reproduction_probability: float = 0.25
    reproduction_cooldown: int = 30
    min_reproduction_age: int = 10
    offspring_energy: float = 40.0
    max_population: int = 300
    max_age: int = 800
    vision_radius: int = 3


@dataclass(slots=True)
class WolfConfig:
    initial_count: int = 8
    max_energy: float = 140.0
    initial_energy: float = 90.0
    energy_decay: float = 1.2
    movement_energy_cost: float = 0.3
    rabbit_energy_gain: float = 45.0
    hunt_success_probability: float = 0.7
    reproduction_threshold: float = 110.0
    reproduction_cost: float = 55.0
    reproduction_probability: float = 0.2
    reproduction_cooldown: int = 60
    min_reproduction_age: int = 15
    offspring_energy: float = 70.0
    max_population: int = 80
    max_age: int = 1000
    vision_radius: int = 5


@dataclass(slots=True)
class SimulationConfig:
    title: str = "我的虚拟科学世界：生态系统模拟器"
    seed: int = 42
    base_ticks_per_second: float = 10.0
    speed_multiplier: float = 1.0
    speed_levels: tuple[float, ...] = (0.5, 1.0, 2.0, 5.0, 10.0)
    reproduction_speed_multiplier: float = 1.0
    max_steps_per_frame: int = 5
    history_sample_interval: int = 5
    max_history_points: int = 2000
    world: WorldConfig = field(default_factory=WorldConfig)
    grass: GrassConfig = field(default_factory=GrassConfig)
    rabbit: RabbitConfig = field(default_factory=RabbitConfig)
    wolf: WolfConfig = field(default_factory=WolfConfig)

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        if not self.title.strip():
            raise ValueError("title must not be empty")
        if self.seed < 0:
            raise ValueError("seed must be >= 0")
        if self.base_ticks_per_second <= 0:
            raise ValueError("base_ticks_per_second must be > 0")
        if self.speed_multiplier <= 0:
            raise ValueError("speed_multiplier must be > 0")
        if not self.speed_levels or any(level <= 0 for level in self.speed_levels):
            raise ValueError("speed_levels must contain positive values")
        if self.reproduction_speed_multiplier <= 0:
            raise ValueError("reproduction_speed_multiplier must be > 0")
        if self.max_steps_per_frame < 1:
            raise ValueError("max_steps_per_frame must be >= 1")
        if self.history_sample_interval <= 0:
            raise ValueError("history_sample_interval must be > 0")
        if self.max_history_points <= 0:
            raise ValueError("max_history_points must be > 0")

        if self.world.width < 1 or self.world.height < 1:
            raise ValueError("world dimensions must be >= 1")
        if self.world.cell_size < 1:
            raise ValueError("world.cell_size must be >= 1")
        if self.world.fps <= 0:
            raise ValueError("world.fps must be > 0")

        if self.grass.initial_count < 0:
            raise ValueError("grass.initial_count must be >= 0")
        if self.grass.max_per_cell < 1:
            raise ValueError("grass.max_per_cell must be >= 1")
        if self.grass.max_growth <= 0:
            raise ValueError("grass.max_growth must be > 0")
        if not 0 <= self.grass.initial_growth <= self.grass.max_growth:
            raise ValueError("grass.initial_growth must be in [0, max_growth]")
        if self.grass.growth_rate < 0:
            raise ValueError("grass.growth_rate must be >= 0")
        if not 0 <= self.grass.min_growth_to_eat <= self.grass.max_growth:
            raise ValueError("grass.min_growth_to_eat must be in [0, max_growth]")
        if self.grass.bite_size <= 0:
            raise ValueError("grass.bite_size must be > 0")

        self._validate_animal(
            "rabbit",
            self.rabbit.initial_count,
            self.rabbit.max_energy,
            self.rabbit.initial_energy,
            self.rabbit.energy_decay,
            self.rabbit.movement_energy_cost,
            self.rabbit.grass_energy_gain,
            self.rabbit.reproduction_threshold,
            self.rabbit.reproduction_cost,
            self.rabbit.reproduction_probability,
            self.rabbit.reproduction_cooldown,
            self.rabbit.min_reproduction_age,
            self.rabbit.offspring_energy,
            self.rabbit.max_population,
            self.rabbit.max_age,
            self.rabbit.vision_radius,
        )
        self._validate_animal(
            "wolf",
            self.wolf.initial_count,
            self.wolf.max_energy,
            self.wolf.initial_energy,
            self.wolf.energy_decay,
            self.wolf.movement_energy_cost,
            self.wolf.rabbit_energy_gain,
            self.wolf.reproduction_threshold,
            self.wolf.reproduction_cost,
            self.wolf.reproduction_probability,
            self.wolf.reproduction_cooldown,
            self.wolf.min_reproduction_age,
            self.wolf.offspring_energy,
            self.wolf.max_population,
            self.wolf.max_age,
            self.wolf.vision_radius,
        )

        capacity = self.world.width * self.world.height
        if self.grass.initial_count > capacity * self.grass.max_per_cell:
            raise ValueError("grass.initial_count exceeds world capacity")

    @staticmethod
    def _validate_animal(
        name: str,
        initial_count: int,
        max_energy: float,
        initial_energy: float,
        energy_decay: float,
        movement_energy_cost: float,
        food_energy_gain: float,
        reproduction_threshold: float,
        reproduction_cost: float,
        reproduction_probability: float,
        reproduction_cooldown: int,
        min_reproduction_age: int,
        offspring_energy: float,
        max_population: int,
        max_age: int,
        vision_radius: int,
    ) -> None:
        if initial_count < 0:
            raise ValueError(f"{name}.initial_count must be >= 0")
        if max_energy <= 0:
            raise ValueError(f"{name}.max_energy must be > 0")
        if not 0 <= initial_energy <= max_energy:
            raise ValueError(f"{name}.initial_energy must be in [0, max_energy]")
        if energy_decay < 0:
            raise ValueError(f"{name}.energy_decay must be >= 0")
        if movement_energy_cost < 0:
            raise ValueError(f"{name}.movement_energy_cost must be >= 0")
        if food_energy_gain <= 0:
            raise ValueError(f"{name}.food_energy_gain must be > 0")
        if not 0 < reproduction_threshold <= max_energy:
            raise ValueError(
                f"{name}.reproduction_threshold must be in (0, max_energy]"
            )
        if not 0 <= reproduction_cost < reproduction_threshold:
            raise ValueError(
                f"{name}.reproduction_cost must be in [0, reproduction_threshold)"
            )
        if not 0 <= reproduction_probability <= 1:
            raise ValueError(f"{name}.reproduction_probability must be in [0, 1]")
        if reproduction_cooldown < 0:
            raise ValueError(f"{name}.reproduction_cooldown must be >= 0")
        if min_reproduction_age < 0:
            raise ValueError(f"{name}.min_reproduction_age must be >= 0")
        if not 0 <= offspring_energy <= max_energy:
            raise ValueError(f"{name}.offspring_energy must be in [0, max_energy]")
        if max_population < 0:
            raise ValueError(f"{name}.max_population must be >= 0")
        if max_age < 1:
            raise ValueError(f"{name}.max_age must be >= 1")
        if vision_radius < 0:
            raise ValueError(f"{name}.vision_radius must be >= 0")

    def effective_cooldown(self, base_ticks: int) -> int:
        """Scale a cooldown by the user-facing reproduction speed multiplier."""
        return max(1, int(round(base_ticks / self.reproduction_speed_multiplier)))
