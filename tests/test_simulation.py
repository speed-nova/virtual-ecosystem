import pytest

from ecosystem.config import SimulationConfig
from ecosystem.rng import make_rng
from ecosystem.simulation import Simulation
from ecosystem.world import World


def make_config(
    width: int = 5,
    height: int = 5,
    seed: int = 123,
    grass_count: int = 0,
    rabbit_count: int = 0,
    wolf_count: int = 0,
) -> SimulationConfig:
    config = SimulationConfig(seed=seed)
    config.world.width = width
    config.world.height = height
    config.grass.initial_count = grass_count
    config.rabbit.initial_count = rabbit_count
    config.wolf.initial_count = wolf_count
    config.validate()
    return config


def build_sim(config: SimulationConfig) -> tuple[Simulation, World]:
    rng = make_rng(config.seed)
    world = World(config, rng)
    return Simulation(config, world, rng), world


def make_reproduction_config() -> SimulationConfig:
    config = make_config(width=1, height=1)
    config.rabbit.energy_decay = 0.0
    config.rabbit.movement_energy_cost = 0.0
    config.rabbit.reproduction_probability = 1.0
    config.rabbit.min_reproduction_age = 0
    config.rabbit.max_population = 10
    config.validate()
    return config


def test_step_advances_one_day() -> None:
    sim, _ = build_sim(make_config())

    assert sim.day == 0
    sim.step()
    assert sim.day == 1


def test_grass_grows_and_caps() -> None:
    config = make_config()
    config.grass.growth_rate = 10.0
    config.grass.max_growth = 100.0
    config.validate()
    sim, world = build_sim(config)

    grass = world.factory.grass(0, 0, config.grass)
    grass.growth = 0.0
    world.grass.append(grass)

    sim.step()
    assert grass.growth == 10.0

    grass.growth = 95.0
    sim.step()
    assert grass.growth == 100.0


def test_rabbit_eats_grass_and_gains_energy() -> None:
    config = make_config()
    config.grass.growth_rate = 0.0
    config.grass.min_growth_to_eat = 10.0
    config.grass.bite_size = 20.0
    config.rabbit.energy_decay = 0.0
    config.rabbit.movement_energy_cost = 0.0
    config.rabbit.grass_energy_gain = 10.0
    config.validate()
    sim, world = build_sim(config)

    grass = world.factory.grass(0, 0, config.grass)
    grass.growth = 100.0
    world.grass.append(grass)
    rabbit = world.factory.rabbit(0, 0, config.rabbit, energy=50.0)
    world.rabbits.append(rabbit)

    sim.step()

    assert grass.growth == 80.0
    assert rabbit.energy == 60.0


def test_rabbit_moves_toward_nearby_grass() -> None:
    config = make_config(width=3, height=3)
    config.grass.growth_rate = 0.0
    config.grass.min_growth_to_eat = 10.0
    config.grass.bite_size = 20.0
    config.rabbit.energy_decay = 0.0
    config.rabbit.movement_energy_cost = 0.0
    config.rabbit.grass_energy_gain = 10.0
    config.validate()
    sim, world = build_sim(config)

    grass = world.factory.grass(2, 1, config.grass)
    grass.growth = 100.0
    world.grass.append(grass)
    rabbit = world.factory.rabbit(1, 1, config.rabbit, energy=50.0)
    world.rabbits.append(rabbit)

    sim.step()

    assert (rabbit.x, rabbit.y) == (2, 1)
    assert grass.growth == 80.0
    assert rabbit.energy == 60.0


def test_rabbit_does_not_eat_immature_grass() -> None:
    config = make_config(width=1, height=1)
    config.grass.growth_rate = 0.0
    config.grass.min_growth_to_eat = 50.0
    config.rabbit.energy_decay = 0.0
    config.rabbit.movement_energy_cost = 0.0
    config.validate()
    sim, world = build_sim(config)

    grass = world.factory.grass(0, 0, config.grass)
    grass.growth = 10.0
    world.grass.append(grass)
    rabbit = world.factory.rabbit(0, 0, config.rabbit, energy=50.0)
    world.rabbits.append(rabbit)

    sim.step()

    assert grass.growth == 10.0
    assert rabbit.energy == 50.0


def test_rabbit_dies_when_energy_runs_out() -> None:
    config = make_config()
    config.rabbit.energy_decay = 5.0
    config.validate()
    sim, world = build_sim(config)

    rabbit = world.factory.rabbit(0, 0, config.rabbit, energy=1.0)
    world.rabbits.append(rabbit)

    sim.step()

    assert world.rabbits == []


def test_wolf_hunts_rabbit_and_gains_energy() -> None:
    config = make_config(width=1, height=1)
    config.rabbit.energy_decay = 0.0
    config.rabbit.movement_energy_cost = 0.0
    config.wolf.energy_decay = 0.0
    config.wolf.movement_energy_cost = 0.0
    config.wolf.hunt_success_probability = 1.0
    config.wolf.rabbit_energy_gain = 20.0
    config.validate()
    sim, world = build_sim(config)

    rabbit = world.factory.rabbit(0, 0, config.rabbit, energy=50.0)
    wolf = world.factory.wolf(0, 0, config.wolf, energy=50.0)
    world.rabbits.append(rabbit)
    world.wolves.append(wolf)

    sim.step()

    assert rabbit not in world.rabbits
    assert wolf.energy == 70.0


def test_rabbit_cannot_be_hunted_twice_in_one_day() -> None:
    config = make_config(width=1, height=1)
    config.rabbit.energy_decay = 0.0
    config.rabbit.movement_energy_cost = 0.0
    config.wolf.energy_decay = 0.0
    config.wolf.movement_energy_cost = 0.0
    config.wolf.hunt_success_probability = 1.0
    config.wolf.rabbit_energy_gain = 20.0
    config.validate()
    sim, world = build_sim(config)

    rabbit = world.factory.rabbit(0, 0, config.rabbit, energy=50.0)
    first_wolf = world.factory.wolf(0, 0, config.wolf, energy=50.0)
    second_wolf = world.factory.wolf(0, 0, config.wolf, energy=50.0)
    world.rabbits.append(rabbit)
    world.wolves.extend([first_wolf, second_wolf])

    sim.step()

    assert rabbit not in world.rabbits
    assert sorted(wolf.energy for wolf in world.wolves) == [50.0, 70.0]


def test_wolf_loses_energy_without_food() -> None:
    config = make_config(width=1, height=1)
    config.wolf.energy_decay = 2.0
    config.wolf.movement_energy_cost = 0.0
    config.validate()
    sim, world = build_sim(config)

    wolf = world.factory.wolf(0, 0, config.wolf, energy=50.0)
    world.wolves.append(wolf)

    sim.step()

    assert wolf.energy == 48.0


def test_rabbit_reproduces_when_conditions_allow() -> None:
    config = make_reproduction_config()
    sim, world = build_sim(config)

    rabbit = world.factory.rabbit(
        0,
        0,
        config.rabbit,
        energy=config.rabbit.reproduction_threshold,
    )
    world.rabbits.append(rabbit)

    sim.step()

    assert len(world.rabbits) == 2
    assert rabbit.energy == (
        config.rabbit.reproduction_threshold - config.rabbit.reproduction_cost
    )
    assert rabbit.reproduction_cooldown == config.effective_cooldown(
        config.rabbit.reproduction_cooldown
    )
    assert world.rabbits[1].energy == config.rabbit.offspring_energy
    assert world.rabbits[1].age == 0


def test_wolf_reproduces_when_conditions_allow() -> None:
    config = make_config(width=1, height=1)
    config.wolf.energy_decay = 0.0
    config.wolf.movement_energy_cost = 0.0
    config.wolf.reproduction_probability = 1.0
    config.wolf.min_reproduction_age = 0
    config.wolf.max_population = 10
    config.validate()
    sim, world = build_sim(config)

    wolf = world.factory.wolf(
        0,
        0,
        config.wolf,
        energy=config.wolf.reproduction_threshold,
    )
    world.wolves.append(wolf)

    sim.step()

    assert len(world.wolves) == 2
    assert wolf.energy == (
        config.wolf.reproduction_threshold - config.wolf.reproduction_cost
    )
    assert world.wolves[1].energy == config.wolf.offspring_energy


@pytest.mark.parametrize(
    "block",
    [
        lambda config, rabbit: setattr(
            config.rabbit, "reproduction_probability", 0.0
        ),
        lambda config, rabbit: setattr(
            config.rabbit, "min_reproduction_age", 100
        ),
        lambda config, rabbit: setattr(config.rabbit, "max_population", 1),
        lambda config, rabbit: setattr(
            rabbit, "energy", config.rabbit.reproduction_threshold - 1
        ),
        lambda config, rabbit: setattr(rabbit, "reproduction_cooldown", 5),
    ],
)
def test_rabbit_reproduction_blocked_by_limits(block) -> None:
    config = make_reproduction_config()
    sim, world = build_sim(config)

    rabbit = world.factory.rabbit(
        0,
        0,
        config.rabbit,
        energy=config.rabbit.reproduction_threshold,
    )
    world.rabbits.append(rabbit)
    block(config, rabbit)
    config.validate()

    sim.step()

    assert len(world.rabbits) == 1


def run_simulation(seed: int, days: int = 20) -> list[tuple]:
    config = SimulationConfig(seed=seed)
    config.world.width = 20
    config.world.height = 15
    config.grass.initial_count = 40
    config.rabbit.initial_count = 10
    config.wolf.initial_count = 3
    config.validate()

    rng = make_rng(seed)
    world = World(config, rng)
    sim = Simulation(config, world, rng)
    for _ in range(days):
        sim.step()

    return [
        ("grass", grass.entity_id, grass.x, grass.y, round(grass.growth, 6))
        for grass in world.grass
    ] + [
        (
            "rabbit",
            rabbit.entity_id,
            rabbit.x,
            rabbit.y,
            round(rabbit.energy, 6),
            rabbit.age,
            rabbit.reproduction_cooldown,
        )
        for rabbit in world.rabbits
    ] + [
        (
            "wolf",
            wolf.entity_id,
            wolf.x,
            wolf.y,
            round(wolf.energy, 6),
            wolf.age,
            wolf.reproduction_cooldown,
        )
        for wolf in world.wolves
    ]


def test_simulation_is_reproducible_with_same_seed() -> None:
    assert run_simulation(99) == run_simulation(99)


def test_simulation_differs_with_different_seed() -> None:
    assert run_simulation(99) != run_simulation(100)
