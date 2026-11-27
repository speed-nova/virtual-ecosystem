# AGENTS.md

## Current state
- Stage 2 is implemented: grass growth/grazing, rabbit foraging, wolf hunting, energy costs, starvation/age death, and gated reproduction. UI controls, population chart and scientific challenges are not yet implemented.
- `.git/` exists but is empty; run `git init` before any git command.
- Do not delete implemented features when adding the next stage.

## Layout
- `ecosystem/config.py` — all tunable parameters; nested dataclasses; call `config.validate()` after mutating.
- `ecosystem/entities.py` — per-organism state (`Grass` growth, animal energy/age/cooldown), `EntityFactory`, `EntityIdAllocator`.
- `ecosystem/rng.py` — seeded `random.Random`; pass an `Rng` explicitly, never use global `random`.
- `ecosystem/world.py` — owns entity lists and seeded initial spawning; no Pygame imports.
- `ecosystem/rules.py` — one-day ecology rules (grass growth, movement, grazing, hunting, reproduction, cleanup); no Pygame imports.
- `ecosystem/simulation.py` — `Simulation.step()` advances exactly one day and increments `simulation.day`.
- `ecosystem/ui/` — Pygame only (`app.py` event loop/fixed timestep, `render.py` primitives). Keep ecology out of UI and `pygame` out of core modules.
- `ecosystem/main.py` / `ecosystem/__main__.py` — CLI/composition root: builds config, RNG, world and simulation.
- `tests/` — pytest.

## Commands
- Test: `.venv/bin/pytest`
- Run: `.venv/bin/python -m ecosystem`
- Headless smoke: `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy .venv/bin/python -m ecosystem --frames 180`
- Install deps: `.venv/bin/pip install -e ".[dev]"`
- CLI overrides: `--seed`, `--width`, `--height`, `--cell-size`, `--frames`.

## Conventions
- One `Simulation.step()` equals one ecological day; render FPS (`world.fps`) is separate from simulation speed (`base_ticks_per_second * speed_multiplier`).
- A fixed seed must reproduce a run; all stochastic choices take an injected RNG.
- Grass patches persist and regrow via `grass.growth`; eating reduces growth rather than deleting the patch.
- Reproduction requires energy, age, cooldown, probability and `max_population` checks; never add offspring from speed alone.
- Wolves track attempted rabbit ids per day so one rabbit cannot be hunted twice in the same update.
- Draw with Pygame primitives, not external image assets.
- Develop one stage at a time: run program + tests, fix first, then continue.
