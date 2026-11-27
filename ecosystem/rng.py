"""Seeded random-number helpers.

Simulation code must receive an explicit ``random.Random`` instance instead of
using the global ``random`` module.  This keeps runs reproducible when the same
seed is supplied.
"""

from __future__ import annotations

import random
from typing import TypeAlias

Rng: TypeAlias = random.Random


def make_rng(seed: int | None = None) -> Rng:
    """Create an independent random source, optionally seeded."""
    return random.Random(seed)


def derive_seed(rng: Rng) -> int:
    """Derive a reproducible child seed from an existing random source."""
    return rng.getrandbits(64)
