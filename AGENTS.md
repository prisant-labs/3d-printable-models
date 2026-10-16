# Agent rules for this repository

This repository holds parametric OpenSCAD models from Prisant Labs. It will be public, so every tracked file must be safe to publish.

## Two tiers

- `models/<slug>/` is tracked and public. Each folder is self-contained and could be copied out as its own repository.
- `_local/` is gitignored and private. It holds plans, session logs, shared private scripts in `_local/tools/`, and one workbench per model in `_local/models/<slug>/`. Never commit anything from `_local/`, and never copy private material from it into a tracked file without checking it first.

A model moves from its workbench to `models/<slug>/` only when it passes the promotion checklist in [`docs/standards.md`](docs/standards.md).

## Privacy rules

- Never write a personal name, personal email address, home folder path or machine-specific path into a tracked file. Credit the work to "Prisant Labs" and refer to "the maintainer".
- Never name an unpublished model, its target part or its part numbers in a tracked file. Those details stay in its workbench until it is promoted.
- Strip metadata from every image before it is committed: `python tools/check_image_metadata.py --strip IMAGE`.
- Commits use the GitHub no-reply address. Check `git config user.email` before the first commit in a new clone.
- `.pre-commit-config.yaml` enforces the common cases. Run `pre-commit run --all-files` before every commit.

## Commands

| Task | Command |
|---|---|
| Run every check | `pre-commit run --all-files` |
| Lint OpenSCAD files | `python tools/lint_scad.py models/<slug>/<stem>.scad` |
| Verify a model | `python models/<slug>/tools/verify.py` |
| Strip image metadata | `python tools/check_image_metadata.py --strip IMAGE` |

The OpenSCAD versions, their install paths and the command-line gotchas are in [`docs/toolchain.md`](docs/toolchain.md).

## Never

- Never commit meshes (`.stl`, `.3mf`). They belong in releases.
- Never move or rename a model's `.scad` without its same-stem `.json`. OpenSCAD pairs presets with a model by file stem.

## Git

- Branch names are `<slug>/<topic>`, or `repo/<topic>` for repository-wide work.
- Commit subjects start with the slug and a colon, such as `ground-stake-print-vertical: fix preset sizes`, or `repo:` for repository-wide work.
- Release tags are `<slug>/v<major>.<minor>.<patch>`.
- Commit or push only when the maintainer asks.
