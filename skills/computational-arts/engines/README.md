# Engine routing
| Engine | Appropriate task | Status |
|---|---|---|
| Cairo / cairocffi | 2D illustration, compositing, paths | executable demo |
| Skia | accelerated 2D, vector effects | candidate |
| Blender / Cycles | offline 3D stills, locked-camera motion | [executable plate adapter](cycles/README.md) |
| Houdini / Karma | simulations, procedural film pipelines | candidate; license/runtime required |
| GLSL/WGSL | procedural fields, raymarching | candidate; GPU/runtime dependent |
| Remotion/Manim | motion design and mathematical animation | candidate |
| FFmpeg | video encoding, assembly, audio mux | executable demo |

For any new adapter declare input contract, engine version, command, expected artifact, deterministic controls, fallback, resource costs and verification. Never automatically install a paid engine or download assets. Prefer the simplest engine capable of the requested aesthetic. Probe capabilities before planning. An available executable does not guarantee GPU access.
