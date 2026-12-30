# Surface lab validation • 0.3.0

The original procedural studies run offline in Blender 4.3.2 Cycles CPU with seed 17. The [laboratory instructions](README.md) describe the commands. The comparison images are generated locally. Manifests carry per-cell hashes. No photographic inputs are required.

| Study | Observed | Limit |
| --- | --- | --- |
| Full matrix, 18 cells, 480 × 280 per cell, 36 samples | Brushed reflections stretch across the sphere. The clear layer reflects source shape. Warm and blue sources separate across the two forms. | Several alloy and glaze highlights clip without a shoulder. Preview grain remains in dark areas. A change across columns cannot be attributed to one light property. |
| Isolate matrix, 6 cells, scene size overridden to 384 × 224, 24 samples, shoulder 0.6 | A first trial using the default fine finish was hard to distinguish at this size. With the exaggerated test field, the highlight breaks up on the curved face. The same exposed patches change brightness with source extent. | The broad source also changes illumination over the floor. The mask lacks edge bias. This is a diagnostic exaggeration. |
| Unit transfer | Render the same custom mesh with local vertices doubled and parent scale halved. Mean difference in the central crop must stay below 1 code value in 8-bit RGB. Halving the field size instead must change the crop by more than 3 on average. | Tests a rigid mesh and one coordinate change. |
| Environment and motion | A synthetic Radiance map, two finishes and an opaque generated plate run through still and motion paths. The matching PNG is byte-identical before video encoding. | This checks reproducibility and wiring. A constant map cannot test azimuth alignment. |

Run `CA_INTEGRATION=1 python -B -m unittest discover -s tests -v` from the skill root for the numerical checks, including legacy scenes. Re-evaluate visual quality per shot. There is no claim of automatic photographic matching.

## 0.4 daylight study

The procedural pier study was inspected at 320 × 240 per cell, 48 samples, seed 17, with the Blender 4.3 Python module. At 35 degrees the front sits in shade. At 100 the return catches direct light. At 260 the buttress casts a diagonal shadow across the wall. The second row shows vertical streaks most distinctly on illuminated faces. Shadow noise remains visible. These are static observations for this camera only.

The opt-in daylight regression checks that the two extreme directions produce substantially different pixel values. It cannot decide which direction conveys weight or establish temporal stability.
