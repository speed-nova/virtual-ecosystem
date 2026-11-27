"""Ecology rules executed during one simulated day.

The functions in this module are deliberately free of Pygame and only operate
on the world, entities, configuration and injected RNG.
"""

from __future__ import annotations

from collections.abc import Iterable

from .config import RabbitConfig, SimulationConfig, WolfConfig
from .entities import Animal, Entity, Grass, Rabbit, Wolf
from .rng import Rng
from .world import World

DIRECTIONS: tuple[tuple[int, int], ...] = (
    (-1, -1),
    (0, -1),
    (1, -1),
    (-1, 0),
    (1, 0),
    (-1, 1),
    (0, 1),
    (1, 1),
)


def grow_grass(world: World) -> None:
    config = world.config.grass
    for grass in world.grass:
        grass.growth = min(
            config.max_growth,
            grass.growth + config.growth_rate,
        )


def update_rabbits(world: World, rng: Rng) -> None:
    config = world.config
    grass_by_cell = {(grass.x, grass.y): grass for grass in world.grass}

    for rabbit in list(world.rabbits):
        if not rabbit.alive:
            continue

        rabbit.age += 1
        if rabbit.reproduction_cooldown > 0:
            rabbit.reproduction_cooldown -= 1

        rabbit.energy -= config.rabbit.energy_decay
        if _is_dead(rabbit, config.rabbit.max_age):
            rabbit.kill()
            continue

        if rabbit.energy < config.rabbit.max_energy:
            target = _nearest_grass(rabbit, world)
            if target is not None:
                moved = _move_toward(rabbit, target, world)
            else:
                moved = _random_move(rabbit, world, rng)
        else:
            moved = _random_move(rabbit, world, rng)

        if moved:
            rabbit.energy -= config.rabbit.movement_energy_cost

        if rabbit.energy < config.rabbit.max_energy:
            grass = grass_by_cell.get((rabbit.x, rabbit.y))
            if grass is not None:
                _eat_grass(rabbit, grass, world.config)

        if _is_dead(rabbit, config.rabbit.max_age):
            rabbit.kill()
            continue

        _try_reproduce_rabbit(world, rabbit, rng)


def update_wolves(world: World, rng: Rng) -> None:
    config = world.config
    attempted_rabbits: set[int] = set()

    for wolf in list(world.wolves):
        if not wolf.alive:
            continue

        wolf.age += 1
        if wolf.reproduction_cooldown > 0:
            wolf.reproduction_cooldown -= 1

        wolf.energy -= config.wolf.energy_decay
        if _is_dead(wolf, config.wolf.max_age):
            wolf.kill()
            continue

        moved = False
        if wolf.energy < config.wolf.max_energy:
            target = _nearest_rabbit(wolf, world)
            if target is not None:
                if _is_adjacent(wolf, target):
                    if target.entity_id not in attempted_rabbits:
                        attempted_rabbits.add(target.entity_id)
                        if rng.random() < config.wolf.hunt_success_probability:
                            target.kill()
                            wolf.energy = min(
                                config.wolf.max_energy,
                                wolf.energy + config.wolf.rabbit_energy_gain,
                            )
                else:
                    moved = _move_toward(wolf, (target.x, target.y), world)
            else:
                moved = _random_move(wolf, world, rng)
        else:
            moved = _random_move(wolf, world, rng)

        if moved:
            wolf.energy -= config.wolf.movement_energy_cost

        if _is_dead(wolf, config.wolf.max_age):
            wolf.kill()
            continue

        _try_reproduce_wolf(world, wolf, rng)


def remove_dead(world: World) -> None:
    world.rabbits = [rabbit for rabbit in world.rabbits if rabbit.alive]
    world.wolves = [wolf for wolf in world.wolves if wolf.alive]


def _eat_grass(rabbit: Rabbit, grass: Grass, config: SimulationConfig) -> None:
    if grass.growth < config.grass.min_growth_to_eat:
        return

    eaten = min(config.grass.bite_size, grass.growth)
    grass.growth -= eaten
    gain = config.rabbit.grass_energy_gain * (eaten / config.grass.bite_size)
    rabbit.energy = min(config.rabbit.max_energy, rabbit.energy + gain)


def _nearest_grass(rabbit: Rabbit, world: World) -> tuple[int, int] | None:
    config = world.config
    best: tuple[int, int] | None = None
    best_distance = config.rabbit.vision_radius + 1

    for grass in world.grass:
        if grass.growth < config.grass.min_growth_to_eat:
            continue
        distance = max(abs(grass.x - rabbit.x), abs(grass.y - rabbit.y))
        if distance <= config.rabbit.vision_radius and distance < best_distance:
            best = grass.x, grass.y
            best_distance = distance

    return best


def _nearest_rabbit(wolf: Wolf, world: World) -> Rabbit | None:
    config = world.config
    best: Rabbit | None = None
    best_distance = config.wolf.vision_radius + 1

    for rabbit in world.rabbits:
        if not rabbit.alive:
            continue
        distance = max(abs(rabbit.x - wolf.x), abs(rabbit.y - wolf.y))
        if distance <= config.wolf.vision_radius and distance < best_distance:
            best = rabbit
            best_distance = distance

    return best


def _is_adjacent(first: Entity, second: Entity) -> bool:
    return max(abs(first.x - second.x), abs(first.y - second.y)) <= 1


def _random_move(entity: Animal, world: World, rng: Rng) -> bool:
    dx, dy = rng.choice(DIRECTIONS)
    return _apply_move(entity, dx, dy, world)


def _move_toward(
    entity: Animal,
    target: tuple[int, int],
    world: World,
) -> bool:
    dx = (target[0] > entity.x) - (target[0] < entity.x)
    dy = (target[1] > entity.y) - (target[1] < entity.y)
    return _apply_move(entity, dx, dy, world)


def _apply_move(entity: Animal, dx: int, dy: int, world: World) -> bool:
    new_x = min(max(entity.x + dx, 0), world.width - 1)
    new_y = min(max(entity.y + dy, 0), world.height - 1)

    if (new_x, new_y) == (entity.x, entity.y):
        return False

    entity.x = new_x
    entity.y = new_y
    return True


def _is_dead(entity: Animal, max_age: int) -> bool:
    return entity.energy <= 0 or entity.age > max_age


def _alive_count(entities: Iterable[Entity]) -> int:
    return sum(1 for entity in entities if entity.alive)


def _can_reproduce(
    parent: Animal,
    animal_config: RabbitConfig | WolfConfig,
    alive_count: int,
) -> bool:
    return (
        parent.alive
        and parent.age >= animal_config.min_reproduction_age
        and parent.energy >= animal_config.reproduction_threshold
        and parent.reproduction_cooldown == 0
        and alive_count < animal_config.max_population
    )


def _try_reproduce_rabbit(world: World, rabbit: Rabbit, rng: Rng) -> None:
    config = world.config
    if not _can_reproduce(
        rabbit,
        config.rabbit,
        _alive_count(world.rabbits),
    ):
        return
    if rng.random() >= config.rabbit.reproduction_probability:
        return

    rabbit.energy -= config.rabbit.reproduction_cost
    rabbit.reproduction_cooldown = config.effective_cooldown(
        config.rabbit.reproduction_cooldown
    )
    world.rabbits.append(
        world.factory.rabbit(
            rabbit.x,
            rabbit.y,
            config.rabbit,
            energy=config.rabbit.offspring_energy,
        )
    )


def _try_reproduce_wolf(world: World, wolf: Wolf, rng: Rng) -> None:
    config = world.config
    if not _can_reproduce(wolf, config.wolf, _alive_count(world.wolves)):
        return
    if rng.random() >= config.wolf.reproduction_probability:
        return

    wolf.energy -= config.wolf.reproduction_cost
    wolf.reproduction_cooldown = config.effective_cooldown(
        config.wolf.reproduction_cooldown
    )
    world.wolves.append(
        world.factory.wolf(
            wolf.x,
            wolf.y,
            config.wolf,
            energy=config.wolf.offspring_energy,
        )
    )
