"""Command-line entrypoint for the simulator."""

from __future__ import annotations

import argparse

from .config import SimulationConfig
from .rng import make_rng
from .simulation import Simulation
from .ui.app import App
from .world import World


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ecosystem",
        description="Virtual forest ecosystem simulator",
    )
    parser.add_argument("--seed", type=int, default=None, help="RNG seed")
    parser.add_argument("--width", type=int, default=None, help="world width")
    parser.add_argument("--height", type=int, default=None, help="world height")
    parser.add_argument(
        "--cell-size",
        type=int,
        default=None,
        dest="cell_size",
        help="pixels per world cell",
    )
    parser.add_argument(
        "--frames",
        type=int,
        default=0,
        help="exit after N frames (0 means run until quit)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.frames < 0:
        parser.error("--frames must be >= 0")

    config = SimulationConfig()
    if args.seed is not None:
        config.seed = args.seed
    if args.width is not None:
        config.world.width = args.width
    if args.height is not None:
        config.world.height = args.height
    if args.cell_size is not None:
        config.world.cell_size = args.cell_size

    config.validate()
    rng = make_rng(config.seed)
    world = World(config, rng)
    simulation = Simulation(config, world, rng)
    max_frames = args.frames if args.frames > 0 else None
    return App(config, simulation, max_frames=max_frames).run()


if __name__ == "__main__":
    raise SystemExit(main())
