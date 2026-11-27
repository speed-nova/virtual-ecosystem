from ecosystem.config import SimulationConfig
from ecosystem.rng import make_rng
from ecosystem.world import World


def make_world(seed: int = 42) -> World:
    config = SimulationConfig(seed=seed)
    return World(config, make_rng(seed))


def test_world_spawns_configured_counts() -> None:
    world = make_world()

    assert len(world.grass) == world.config.grass.initial_count
    assert len(world.rabbits) == world.config.rabbit.initial_count
    assert len(world.wolves) == world.config.wolf.initial_count


def test_world_layout_is_reproducible_with_same_seed() -> None:
    first = make_world(123)
    second = make_world(123)

    assert [(g.x, g.y) for g in first.grass] == [
        (g.x, g.y) for g in second.grass
    ]
    assert [(r.x, r.y) for r in first.rabbits] == [
        (r.x, r.y) for r in second.rabbits
    ]
    assert [(w.x, w.y) for w in first.wolves] == [
        (w.x, w.y) for w in second.wolves
    ]


def test_world_layout_changes_with_different_seed() -> None:
    first = make_world(1)
    second = make_world(2)

    assert [(g.x, g.y) for g in first.grass] != [
        (g.x, g.y) for g in second.grass
    ]


def test_entities_stay_inside_world_bounds() -> None:
    world = make_world()
    width = world.config.world.width
    height = world.config.world.height

    for entity in [*world.grass, *world.rabbits, *world.wolves]:
        assert 0 <= entity.x < width
        assert 0 <= entity.y < height


def test_grass_uses_unique_cells_by_default() -> None:
    world = make_world()

    cells = {(grass.x, grass.y) for grass in world.grass}
    assert len(cells) == len(world.grass)
