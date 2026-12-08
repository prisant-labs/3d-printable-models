# Repository standards

These rules apply to every model in this repository. They exist so that each model can be opened, verified and printed the same way, and so that nothing private is ever published.

## 1. Layout

```
3d-printable-models/
├── README.md          collection overview and model index
├── CONTRIBUTING.md    how to contribute
├── AGENTS.md          rules for coding agents; CLAUDE.md imports it
├── LICENSE            MIT, for docs/, tools/, templates/ and root files
├── .pre-commit-config.yaml
├── .github/workflows/ CI
├── docs/              standards and guides for every model
├── tools/             scripts shared by every model
├── templates/         starting points for a new model
├── models/
│   └── <slug>/        one self-contained folder per model
└── _local/            gitignored: private plans, notes and workbenches
```

Each published model folder looks like this. Folders marked "optional" appear only when the model needs them.

```
models/<slug>/
├── README.md          the entry point for users
├── LICENSE            governs everything in this folder
├── CHANGELOG.md       optional, after the first release tag
├── <stem>.scad        the model, and the source of truth
├── <stem>.json        Customizer presets, if any
├── library/           optional: ready-made sizes (see 6)
├── docs/              README images, curated photos, long guides
└── tools/             verify.py and other scripts for this model
```

A script starts in its model's own `tools/` folder. When a second model needs it, either the script moves into the root `tools/` folder, or the second model keeps its own copy. A copy keeps each model folder self-contained, which is why the two ground stakes each carry their own `tools/verify.py`.

## 2. Model lifecycle

| Stage | Meaning | Where it lives |
|---|---|---|
| Workbench | A draft or reconstruction exists. Nothing has been printed. | Private workbench |
| Prototype | At least one print exists, and the print log records it. | Private workbench |
| Fit-verified | A print log entry records a passing fit on the real target part. | Private workbench |
| Published | It passed the promotion checklist and is listed in the root README. | `models/<slug>/` |

**Promotion checklist.** A model moves to `models/<slug>/` only when every item holds:

1. The model is one `.scad` file, with a same-stem `.json` if it has presets.
2. The `.scad` follows the Customizer house style in section 4.
3. It renders on OpenSCAD 2021.01, or its README says why it cannot.
4. A script verifies at least one measured property (see section 5).
5. The README has the standard sections (see section 6), and a script generates its images.
6. A `LICENSE` file is in place, and the README records provenance (see section 7).
7. No meshes are committed.
8. The root README lists the model with an image of its variations and a short summary (see section 6).
9. The model's scripts point at the published file and run from the published folder.
10. Nothing in the folder fails the privacy rules in section 8.

## 3. Naming

| Thing | Convention | Example |
|---|---|---|
| Model slug | kebab-case, naming the object rather than the technique. When two models make the same object, a suffix says how they differ. | `ground-stake-print-vertical` |
| Model family | When several models belong to one modular system, each slug starts with a prefix that names the system. A part that joins two systems leads with the system it mounts on. | `<system>-<object>` |
| Model file stem | `<slug>`. A stem that has shipped in a release or a listing stays unchanged, because OpenSCAD finds saved presets by the stem. | `ground-stake-print-vertical.scad` |
| Branch | `<slug>/<topic>`, or `repo/<topic>` for repository-wide work | `repo/scaffold` |
| Commit subject | Starts with the slug and a colon, or `repo:` | `ground-stake-print-vertical: fix preset sizes` |
| Release tag | `<slug>/v<major>.<minor>.<patch>` | `ground-stake-print-vertical/v5.0.0` |
| Library preset | kebab-case, naming what the size is for | `half-inch-pvc` |

Tags carry the slug because each model is versioned on its own. `git tag -l 'ground-stake-print-vertical/*'` then lists one model's releases.

A family stays flat in `models/`, with no folder per system. Branch names, commit subjects, release tags and script paths all assume `models/<slug>/`, so a nested folder would break them. A shared prefix still groups the family in every listing. A new object gets a new model, while a variant of the same object, such as another height or brace style, gets a parameter.

## 4. OpenSCAD standards

**Toolchain.** OpenSCAD 2021.01 is the compatibility target, because some online customizers have run that release. A recent development snapshot is used for iteration, because its Manifold backend renders far faster. The details and command-line gotchas are in [`toolchain.md`](toolchain.md). Use BOSL2 only when it earns its place, and pin the commit a model is tested against.

**Geometry.**

- Units are millimetres.
- The part comes out of OpenSCAD in its print orientation, so a slicer needs no rotation.
- Joined solids overlap slightly instead of touching on one plane. Touching faces can leave a zero-thickness sliver, which produces a multi-volume mesh.
- Cutters extend past the faces they cut by a small fixed overcut. They must not change the size of the hole they cut.

**Customizer house style.**

- Group parameters in `/* [Group] */` tabs, and put constants under `/* [Hidden] */`.
- Name visible parameters in Sentence_case, such as `Connector_size`, which the Customizer shows as "Connector size". Name hidden constants in UPPER_SNAKE.
- Put a one-line comment above each parameter. The Customizer shows it as help text.
- Give every parameter that is not a count a `[min:step:max]` range with a fractional step. OpenSCAD chooses between integer and decimal fields from the step, so a bare whole-number step gives a whole-numbers-only field. Counts keep an integer step.
- For a choice between named options, use a dropdown of plain string values, such as `// ["Box only", "Lid only", "Box and lid"]`. Labelled values (`// [value:Label]`) are not confirmed on 2021.01.
- When `0` means "work it out automatically", say so in the comment.

**Guards and feedback.**

- Every value that can break the part gets an `assert()` whose message names the parameter, the value and the limit in plain language. Keep all guards together under a `// ---- guards` comment.
- `echo()` the computed values that a user cares about, such as derived angles and auto-sized thicknesses.

## 5. Verification standards

- **Verify by measurement, not by eye.** Each published model has a script, normally `tools/verify.py`, that renders its configurations and measures the meshes. Every number in a model README comes from that script, and the README names the script.
- **Clean solid.** Take the verdict from OpenSCAD's own report. On 2021.01 (CGAL), that is `Simple: yes`. On the development snapshot (Manifold), it is `Status: NoError`.
- **One piece.** Each exported STL is a single connected part, unless the model's README says it exports several parts laid out together.
- **Claims.** Any printing claim, such as "support-free", needs a measured check, such as the area of overhangs steeper than 45 degrees.
- **Regression numbers.** Record the triangle count and volume of each configuration, so that a refactor can be shown to change nothing. Compare triangle counts only on the same OpenSCAD build.
- **Lint.** `tools/lint_scad.py` runs SCA2D on every `.scad` file and fails on any error or warning. Its info messages are style notes and never fail.
- **Physical prints.** A model is Fit-verified only when a print log entry records a passing fit on the real target.

## 6. Model README, images and library

- **Two levels of README.** The root README is the collection's front page. Each model gets a heading that links to its folder, an image of its variations, a summary of two or three sentences, and one line of facts: license, OpenSCAD version, whether it has been printed, and where it is listed. The variations image shows several presets or settings side by side, with a caption under each, so a visitor sees the range of the model rather than one example; it is one of the model's own generated images, shown 720 pixels wide. The model's own README is the full guide, and it stands alone. It must make sense to someone who never sees the root README, as if the folder had been copied out as its own repository. So it explains the model from the start and does not rely on the root README for anything.
- The README sections, in order, are: what it makes, gallery, quick start, requirements, presets, parameters, printing, design notes, how it is verified, troubleshooting, contributing, license and attribution, and changelog. [`../templates/model/README.md`](../templates/model/README.md) is the template.
- **The top of a model README.** Above the sections come the title, a license badge and an OpenSCAD badge (plus a badge for any library), a tagline of one or two sentences, the hero image, and a short file tree. A contents list follows, linking every section.
- **Extra sections.** A model may add a section that the standard list does not name, such as a sizing guide. Place it next to the standard section it explains, as a section of its own or a subsection of that one, and add it to the contents list. The standard sections keep their names and their order.
- **Presets table.** It names each preset, what it fits, and its main dimensions or volume. It has no status column. Which presets have been printed is recorded under "How it is verified", in a "Physical prints" paragraph.
- **Changelog.** It lists versions newest first. Before a model's first release tag, the newest entry is headed "vX (unreleased)". After the first tag, the history moves to the model's `CHANGELOG.md`.
- README images come from a script that renders exported meshes in one colour (`#d9822b`), so that no picture can drift from the model. They live in the model's `docs/` folder.
- Real photos are curated copies, resized and stripped of metadata. They live in the model's `docs/photos/` folder.
- A guide moves out of the README into the model's `docs/` folder only when the README becomes too long to read.
- **Library.** A model with ready-made sizes keeps them in `library/<preset>/`. Each preset folder holds a `config.json` of parameter values, a `notes.md` and generated images. `library/index.json` lists every preset with what it fits, where its dimensions came from, and its verification status. The status is one of: "measured" (taken from a real part), "print-tested" (a print fitted the real part), or "listed" (taken from a product listing and not yet checked). A script generates everything in the library from the preset data. The STL and 3MF files for each preset are attached to the model's release, not committed.

## 7. Licensing and provenance

- Each model carries its own `LICENSE`, which governs everything in its folder, including its scripts. The root `LICENSE` is MIT and covers only `docs/`, `tools/`, `templates/` and the root files.
- **One license for every model.** Every model is licensed CC BY-NC 4.0, so the whole collection has one set of terms. A license binds the people who reuse a model, not its author. So the non-commercial term does not limit what Prisant Labs does with its own work. A remix is the exception, because the source's terms bind Prisant Labs as well. Check a source's license before remixing it: a share-alike or no-derivatives source cannot take these terms, so it needs a decision first.
- A remix inherits its source's terms. Record who made the starting geometry, under which license, and where the evidence is, before promotion. AI-assisted origins belong in that record too.
- **AI assistance is disclosed in the README.** Each model's "License and attribution" section ends with one line that starts "**AI assistance.**". It names the versions written with AI assistance and the tools used, or says that none was used. The line states only what the provenance record supports.
- A replacement part may name what it fits by brand and part number. It must not use the brand's logo or suggest endorsement.

## 8. Privacy

This repository is public, so every tracked file is published.

- Credit work to "Prisant Labs". Do not write personal names, personal email addresses, home folder paths or other machine-specific paths into tracked files.
- Unpublished models stay in the private workbench. Their names, target parts and part numbers do not appear in tracked files until promotion.
- Strip metadata from every image before committing it. Phone photos record the camera, the time and often the location. `python tools/check_image_metadata.py --strip IMAGE` removes it.
- Commits use a GitHub no-reply email address.
- `.pre-commit-config.yaml` enforces these rules where a pattern can: image metadata, personal paths, personal email domains, private keys and secrets (gitleaks). CI runs the same hooks. A full-history secrets scan runs before any change of repository visibility.
