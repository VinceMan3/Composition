# motion: how each lift is done, written down

The plan is in `notes/video-plan.md`. This folder is the part you can read and edit: what each
lift is, who is doing it, and the papers behind every number. Later milestones add the programs
that turn these into motion (`solve.py`, `retarget.py`, `check.py`, `report.py`).

- `exercises/squat.toml`, `bench.toml`, `deadlift.toml`: one lift each. Every number either names
  a source in `evidence/sources.toml` or says plainly that it is a choice (`# choice:`).
- `bodies/default.toml`: the figure in the app, measured from `model/figure.json`.
  `bodies/range.toml`: the bodies every check must also pass for (milestone 3).
- `evidence/sources.toml`: every paper and rule book used, with its DOI or address.

Today (milestone 1) the app's own lifts (`app/figure/lifts.js`) follow these numbers by hand,
and the checks in `tools/test/run.py` measure them on his skin. From milestone 2 on, OpenSim
solves the motion from these files and the app reads the result.

Files here are TOML: plain `name = value` lines, `#` starts a note. Python reads them with
nothing to install.
