---
name: computational-arts
description: Create or improve still images or video by writing graphics code, with visual review, reproducible artifacts and explicit quality gates. Use when the user asks for code-driven media or selects this skill.
---
# Computational Arts v0.4.0
Goal: serve the artistic brief, not merely produce runnable code. Never substitute a generated image/video model when code-only mode is required. Do not use generative media without authorization.

## Routing and execution
1. Determine deliverable, medium, aspect, style, intended emotion, references, required elements, forbidden methods, runtime and iteration budget. Infer harmless defaults and state them. Load `core/brief.md` and `core/art-direction.md`.
2. Load `atelier/WORKFLOW.md` for stills or `cinema/WORKFLOW.md` for motion. For both, share scene intent, not duplicate code. Use `core/scene.md` for nontrivial layout. Inspect available tools using `tools/probe.py` or native equivalent. Choose engine based on scene, not habit; consult `engines/README.md`.
3. Produce an intentional design and a low-cost visual prototype. Validate composition before detailed work; validate material and lighting before high-res export. For video validate timing with an animatic before full render.
4. Render, actually inspect the output visually, log findings against the brief, make targeted changes, re-render and verify each change. Use `core/visual-gate.md`. If no visual tool, mark visual gate BLOCKED, never PASS. If constrained, ship best playable output and label remaining defects. Do not count a successful exit as artistic approval.
5. Deliver media, editable source, run instructions, manifest, and limitations. Use `core/evidence.md`. Do not promote a technique until its evidence and license are recorded. No unsupported claims of quality parity.

## Materiality & Physical Light
For physical surfaces read core/material-perception.md. Define the intended sensation and route each visible phenomenon to opaque solids, coatings, liquids, scattering solids, fibres, terrain or volumes. Check the support table before choosing a model. The bundled finishes and daylight study currently cover opaque solids and coatings. Other families need suitable engine models and separate validation. Use tools/surface_scale.py for projected detail and tools/material_review.py to record close, medium and wide views. Keep design judgments separate from numerical checks.

## Surface Fidelity & Material Laboratory
For physical materials, relighting or matching a photograph, read library/surface/README.md. Define physical scale, surface response, light direction and angular size, environment and support as separate decisions. Use tools/material_lab.py with examples/isolate.json or a custom matrix to vary one factor at a time. Prefer reusable fields and lighting settings over mesh-specific shader branches. Verify contact, highlight detail and temporal stability at delivery size. Record measured cues separately from guesses.

## Shared 3D execution
For a static photograph with a local 3D insert or a procedural studio shot, read engines/cycles/README.md. Start with examples/inlay.json or supply original geometry. Set scene, camera and lighting once. Use tools/plate.py for both stills and video. Test a representative frame with --passes before --motion. Preserve the original plate unless a change is authorized. Verify contact, reflection, color, lens softness and temporal consistency. Keep generated outputs outside the skill directory. A render manifest is evidence of execution, not visual approval.

## Operating modes
- pure-code: procedural geometry, materials, animation and sound synthesis; only user-approved reference inputs, not copied into output. No pretrained generative media or third-party media assets.
- asset-assisted: licensed existing assets permitted when user authorizes; record provenance and dependencies. No generation models unless separately authorized.
- hybrid: generation models only when user explicitly permits. Never compare a hybrid run as if pure-code.
