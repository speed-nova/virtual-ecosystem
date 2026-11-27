import pytest

from ecosystem.config import SimulationConfig


def test_default_config_is_valid() -> None:
    config = SimulationConfig()
    config.validate()


def test_default_configs_are_independent() -> None:
    first = SimulationConfig()
    second = SimulationConfig()

    first.rabbit.initial_count = 1
    first.world.width = 10

    assert second.rabbit.initial_count == 30
    assert second.world.width == 60


def test_pixel_size_uses_cell_size() -> None:
    config = SimulationConfig()
    config.world.width = 10
    config.world.height = 5
    config.world.cell_size = 8

    assert config.world.pixel_size == (80, 40)


@pytest.mark.parametrize(
    "mutate",
    [
        lambda c: setattr(c, "seed", -1),
        lambda c: setattr(c, "base_ticks_per_second", 0),
        lambda c: setattr(c, "speed_levels", ()),
        lambda c: setattr(c, "reproduction_speed_multiplier", 0),
        lambda c: setattr(c.world, "width", 0),
        lambda c: setattr(c.world, "fps", 0),
        lambda c: setattr(c, "max_steps_per_frame", 0),
        lambda c: setattr(c.grass, "growth_rate", -1),
        lambda c: setattr(c.grass, "min_growth_to_eat", 200),
        lambda c: setattr(c.rabbit, "initial_energy", 999),
        lambda c: setattr(c.rabbit, "reproduction_probability", 2),
        lambda c: setattr(
            c.wolf, "reproduction_cost", c.wolf.reproduction_threshold
        ),
        lambda c: setattr(c.wolf, "max_age", 0),
    ],
)
def test_invalid_config_raises(mutate) -> None:
    config = SimulationConfig()
    mutate(config)

    with pytest.raises(ValueError):
        config.validate()


def test_effective_cooldown_respects_reproduction_speed() -> None:
    config = SimulationConfig()
    config.reproduction_speed_multiplier = 2.0

    assert config.effective_cooldown(30) == 15
    assert config.effective_cooldown(1) == 1
