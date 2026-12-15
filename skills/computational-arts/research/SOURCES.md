# Source register — 2026-12-15
This is a first-pass audit, not full source review. All skill prose in this package is original synthesis; no upstream code, model weights, or assets bundled.

| Source | Evidence actually inspected | Integration decision |
|---|---|---|
| [SceneCraft](https://proceedings.mlr.press/v235/hu24g.html) | PMLR abstract describes spatial plan, code generation, render-based revisions, reusable functions | Adopt principles in core; no code import |
| [Infinigen](https://github.com/princeton-vl/infinigen) | README and repo listing, BSD-3-Clause displayed | Candidate asset adapter; pin version, audit dependency/asset licenses before import |
| [BlenderGym](https://blendergym.github.io/) | Project page, tasks and verification findings | Adapt evaluation categories, not copy dataset |
| [Blender Agent Skills](https://github.com/oh-ashen-one/blender-agent-skills) | Search-index description only; direct page unavailable during this run | staged scene and visual gate concepts; source and license audit pending |
| [Blender Animation Skill](https://github.com/aminghaseminia/blender-animation-skill) | Search-index description and indexed skill listing; direct page unavailable | motion workflow candidate; audit pending |
| [VibeVideoBench](https://arxiv.org/abs/2610.35864) | Abstract/index: code-based video tasks and audiovisual evaluation | layered evaluation; benchmark integration pending |
| [ManimCode](https://arxiv.org/abs/2611.08294) | Abstract/index: visual self-correction for educational animation | self-repair concept only; model not integrated |
| [VibeVideoAgent](https://arxiv.org/abs/2611.34237) | Abstract/index: perceptual feedback improves reported audiovisual results | inspect harness and replication conditions before adopting implementation |

Next: pin exact upstream revisions; inspect LICENSE/NOTICE, transitive dependencies and each skill; record permission and attribution; test unchanged originals under equal budget; promote only demonstrated improvements. Distinguish peer-reviewed paper evidence, preprints and repository self-description.
