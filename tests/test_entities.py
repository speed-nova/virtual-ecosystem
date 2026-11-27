import pytest

from ecosystem.config import GrassConfig, RabbitConfig, WolfConfig
from ecosystem.entities import (
    EntityFactory,
    EntityIdAllocator,
    Grass,
    Rabbit,
    Wolf,
)


def test_id_allocator_increments() -> None:
    allocator = EntityIdAllocator(start=10)

    assert allocator.next() == 10
    assert allocator.next() == 11


def test_id_allocator_rejects_invalid_start() -> None:
    with pytest.raises(ValueError):
        EntityIdAllocator(start=0)


def test_entities_have_independent_state() -> None:
    first = Rabbit(entity_id=1, x=0, y=0, energy=50)
    second = Rabbit(entity_id=2, x=0, y=0, energy=50)

    first.energy -= 10
    first.age += 1
    first.kill()

    assert first.energy == 40
    assert first.age == 1
    assert not first.alive
    assert second.energy == 50
    assert second.age == 0
    assert second.alive


def test_factory_creates_expected_species() -> None:
    factory = EntityFactory()
    grass_config = GrassConfig()
    rabbit_config = RabbitConfig()
    wolf_config = WolfConfig()

    grass = factory.grass(1, 2, grass_config)
    rabbit = factory.rabbit(3, 4, rabbit_config)
    wolf = factory.wolf(5, 6, wolf_config)

    assert isinstance(grass, Grass)
    assert isinstance(rabbit, Rabbit)
    assert isinstance(wolf, Wolf)
    assert grass.growth == grass_config.initial_growth
    assert rabbit.energy == rabbit_config.initial_energy
    assert wolf.energy == wolf_config.initial_energy
    assert len({grass.entity_id, rabbit.entity_id, wolf.entity_id}) == 3


def test_factory_accepts_explicit_offspring_energy() -> None:
    factory = EntityFactory()

    rabbit = factory.rabbit(0, 0, RabbitConfig(), energy=12.5)
    wolf = factory.wolf(0, 0, WolfConfig(), energy=33.0)

    assert rabbit.energy == 12.5
    assert wolf.energy == 33.0
