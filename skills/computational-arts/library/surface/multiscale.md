# Scale and surface history

Keep the same material on a close detail, a middle distance and the actual wide shot. Use a known length parallel to the feature on the same face at similar depth. Measure its span in delivered pixels per view.

    python -B tools/surface_scale.py 9 1000 624 144 6
    python -B tools/material_review.py --intent "dense cast wall" close.png medium.png wide.png > review.json

A 9 mm feature in the example spans 5.616, 1.296 and 0.054 pixels. Below two pixels compare a filtered variant with less bump and adjusted roughness. The calculator flags a test, never rewrites the shader. Recheck at oblique angles and after encoding. For independently rotated surfaces measure each axis separately.

| Layer | Example | Treatment |
| --- | --- | --- |
| Structure | Pour breaks, footing, chipped silhouette | Geometry where profile or cast shadow matters |
| Visible relief | Formwork, streaks, joints | Metric fields tied to the surface |
| Fine detail | Pores, crystals, scratches | Inspect projection and motion before adding contrast |
| Unresolved detail | Microfacet variation | Compare highlight width under fixed source extent |

For fur and vegetation, measure strand or blade spacing and test clumping at distance. For sand, compare grains near camera and larger moisture patterns farther away. For skin, distinguish visible pores from unresolved scattering. The calculator estimates projection only and does not implement these response models.

## History before randomness

Trace a mark back to fabrication, exposure, contact or repair. Identify where it should start, where it should stop and which areas would be sheltered. Use stable object coordinates and a fixed seed. For rigid upright walls local Z can suggest gravity. For tilted pieces author runoff in the installed orientation. Avoid streaks through covered joints. On horizontal faces consider pooling instead. Use separate slots or authored masks for exposed and protected regions.

The four [recipes](techniques.json) are artistic starting points. cast_concrete and rain_concrete share a base. The latter adds two elongated noise fields, a proxy without drainage simulation or automatic shelter detection. split_granite adds mineral-scale relief. Use real mesh breaks for major fractures. aged_bronze mixes conductive bronze with a rough dielectric patina using a noise mask. It cannot infer handling, edge wear or age. Compare bare metal by overriding breakthrough with null. Preserve the control and review whether the intended history remains credible.
