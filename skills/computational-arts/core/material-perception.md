# Material perception

A material should be felt before it is identified. Start with the intended sensation, the physical processes visible in this shot and a comparison that could disprove your prediction. Soft, warm, yielding, wet, porous, transparent, light and alive are valid goals alongside hard, dense and heavy.

## Choose the response model

An object may require several models. A robot combines metal, coatings, rubber and lenses. An animal combines skin, fur, eyes and moist surfaces. A beach combines granular ground, water, foam, vegetation and atmosphere. Select each response by the visible phenomenon.

| Family | Useful cues and first test | Current package support and remaining work |
| --- | --- | --- |
| Opaque solids and coatings | Highlight width, thickness, contact and wear. Hold the finish fixed and change lighting. | Shared BSDF finishes, noise fields, coating loss and area or daylight rigs. Major damage needs geometry. |
| Liquids and transparent layers | Fresnel reflection, depth, absorption, refraction and moving surface. Compare shallow and deep regions. | Lighting tools help comparisons. No dedicated fluid, foam or depth absorption recipe is bundled. Author and test a suitable shader and surface model. |
| Skin and other scattering solids | Soft light transmission, thickness and color under backlighting. Compare front and back illumination. | No calibrated skin or subsurface scattering recipe is bundled. Select a suitable scattering model and test thickness. |
| Fur, hair and fibres | Direction, clumping, density, rim transmission and compression at contact. Inspect silhouette and motion. | No groom, fibre scattering model or strand dynamics is bundled. Geometry, shader and deformation need their own tests. |
| Terrain and granular surfaces | Distribution over area, slope, grain scale, wetness and atmospheric depth. Compare near ground and horizon. | Metric fields, projection estimates and daylight are available. Terrain generation, vegetation distribution and sediment transport need additional implementations. |
| Atmosphere and volumes | Distance-dependent contrast, shafts, scattering and extinction. Compare several known depths. | Nishita supplies illumination from the sky. Local haze, clouds and participating media require separate volumes. |

These are routing guides. Unimplemented models require a documented engine choice, a small prototype and evidence before use. Do not promise realism from a recipe name.

## Transfer across subjects

| Brief | Observable prediction | First comparison |
| --- | --- | --- |
| Robot with worn joints | Polished contact zones differ from sheltered paint and rubber. | Inspect a joint under two lights with wear enabled and disabled. |
| Windy plain | Grass bends coherently while distant detail merges into larger patches. | Compare near, middle and distant ground at delivery size, then play a short wind cycle. |
| Beach at low tide | Wet sand darkens and reflects at grazing angles. Shallow water reveals depth changes. | Hold camera and sun fixed while testing dry, wet and submerged regions. |
| Soft cat | Fur follows the body and compresses beneath paws. Backlit strands transmit light. | Inspect flank, silhouette, eyes and paw contact under frontal and rear illumination. Test deformation separately. |
| Dense cast wall | The return has depth and the footing carries the wall. | Use neutral matte on the same mesh, inspect support and sweep the sun. |

1. Write the sensation and a visible failure before rendering. Fix camera, exposure, seed and display transform when attributing one change.
2. Select the relevant response models above. Check shape, contact, scale and lighting before adding detail. For deforming bodies, anatomy and pose need independent review.
3. Compare actual geometry under a second light. Inspect reflectance, transmission or scattering according to the chosen model. Use daylight_lab.py for outdoor illumination studies with opaque surfaces supported by its scene contract.
4. Test close, medium and wide views. Read [scale and surface history](../library/surface/multiscale.md). Include fibre orientation, moisture, growth or compression when relevant.
5. Review the encoded output at normal speed and size. Check parallax, deformation, occlusion and temporal stability. Inspect the loop separately.

Each example proposes a test. Only the architectural pier has bundled daylight render evidence. Other subjects require new evidence. Perceived weight, softness and vitality remain judgments. Record measured cues, optical guesses and viewer feedback separately.
