# Computational Arts — v0.4.0 (experimental)
Experimental research starter: code-driven media creation, with Atelier (still) and Cinema (motion) sharing a small artistic and technical core. Original scaffold; upstream code is not vendored. Neither quality parity with generative models nor benchmark improvements have been established.

## Materiality & Physical Light

[Start with the perceptual brief](core/material-perception.md). [Run the daylight study](library/lighting/daylight.md) on a two-metre wall with a tapered buttress. Routes solids, liquids, scattering materials, fibres, terrain and volumes with explicit support limits. The bundled render evidence covers opaque architecture. Includes four procedural recipes, a rotation sweep, projected-scale estimates and a human review template. Uses the existing local Cycles runtime. No downloads or network access at runtime.

## Surface Fidelity & Material Laboratory
[Build and compare finishes, rigs and contact rules](library/surface/README.md). From this directory with the Cycles prerequisites installed, render a controlled study on two surfaces with one shared material slot.

    python -B tools/material_lab.py examples/surface.json /tmp/study --matrix examples/isolate.json

Inspect sheet.png and reuse a cell JSON directly for still or motion rendering. The example uses only procedural assets.

## 3D stills and motion
[Cycles quickstart and scene contract](engines/cycles/README.md). Render the included procedural inlay study or place your own geometry on a real photograph. This is an experimental first adapter with manual calibration.

## Use
Give your coding agent the root `SKILL.md` and access to the entire tree. It routes to `atelier/WORKFLOW.md` or `cinema/WORKFLOW.md` and loads relevant core documents. Run the included smoke test from this skill directory:

```sh
python -m pip install -r requirements.txt
python tools/probe.py
python examples/paper_landscape.py --output out --video
python -m unittest discover -s tests -v
```

FFmpeg and ffprobe must be on PATH for video. Cairo's native library must be installed (for example libcairo2 on Debian). The demo creates an original procedural landscape and a short animation, not a photorealism benchmark. Outputs are generated locally and are not required dependencies. Use `--no-video` (default) for still only.

## Layout
- `core/`: brief, visual theory, scene planning, critique, evidence contract.
- `atelier/`, `cinema/`: specialized production workflows.
- `engines/`: adapter guidance; Cairo and Blender/Cycles are executable. See engines/README.md for candidate integrations.
- `library/`: reusable technique records and original functions.
- `benchmarks/`: paired evaluation protocol, task examples and rubric.
- `research/`: sources, audit status, integration backlog.

## Status and boundaries
No upstream code copied. No automatic external downloads, asset acquisition, API calls, generation models or publishing. The research register documents what was inspected and what still needs audit. Do not treat the smoke test as evidence of artistic superiority. Original package code and prose are MIT-licensed; see LICENSE. Do not publish upstream assets without permission. Demo media are generated locally, not tracked in this registry snapshot; the smoke report records the original staging run.
