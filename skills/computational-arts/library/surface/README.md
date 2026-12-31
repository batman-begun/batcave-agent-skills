# Surface Fidelity & Material Laboratory

Version 0.4.0 • experimental • original code and recipes under the package MIT license. The numbers are editable starting points. They have no measured BRDF or camera calibration behind them. No third-party textures are embedded.

For daylight use the [physical sky study](../lighting/daylight.md). See [scale and surface history](multiscale.md) for the four new finishes. The studio rig matrix replaces daylight when present.

## Controlled comparison

From the skill root with the [Cycles prerequisites](../../engines/cycles/README.md), start with the six-cell test. Use fresh output directories outside the skill. The second command runs 30 independent still jobs. Each job renders three passes.

    python -B tools/material_lab.py examples/surface.json /tmp/isolated --matrix examples/isolate.json
    python -B tools/material_lab.py examples/surface.json /tmp/finishes
    python -B tools/plate.py /tmp/isolated/r2-c1.json /tmp/inspect --passes
    python -B tools/plate.py /tmp/isolated/r2-c1.json /tmp/spin --motion

Read sheet.png by rows for material changes and by columns for light changes. The isolate matrix exaggerates relief to test the signal at preview size. Its columns vary area at fixed power. The full grid changes several variables per column and supports scouting only. Use a single override to attribute a change. Compare equal crops at the final display size and at 100%. Reject fine detail that appears only as noise or crawls in motion.

Pass any compatible scene and select a named material with `--slot NAME`. The tool replaces that entire slot wherever used, including the floor if shared. Give control surfaces their own slots. It inherits the source rig parameters, replaces explicit environment, lights and ambient with each column's rig, and renders frame zero without a plate. For instance, to isolate anisotropy, save this matrix locally and use it with --matrix.

```json
{
  "rows": {
    "off": {"finish":"brushed","anisotropy":0},
    "on": {"finish":"brushed","anisotropy":0.68}
  },
  "columns": {
    "across": {"name":"grazing","yaw":0},
    "along": {"name":"grazing","yaw":90}
  }
}
```

Keep matrix.json, cell source JSON, manifests and a review. Each cell is a normal scene, with zero-based row and column indices. Move the chosen settings to an independent shot and repeat the tests. An attractive sphere alone tells little about the target shot.

## Build a finish

[Recipes](techniques.json) → [resolver](../../tools/surface_rules.py) → [Cycles nodes](../../engines/cycles/surface.py). A material is a name with overrides or an inline definition. Overrides replace whole keys, including arrays and the entire breakthrough block. The resolver copies settings before use. The same slot can bind to any mesh. No mesh names or camera values belong in a finish.

```json
{
  "finish":"clearcoat",
  "rgb":[0.032,0.105,0.19],
  "rough":0.31,
  "fields":["mottle",{"period_mm":[6,6,6],"rough_delta":0.08,"height_mm":0.025}],
  "breakthrough":{"period_mm":25,"threshold":0.68,"width":0.03,"substrate":"brushed"}
}
```

| Decision | Implementation and test |
| --- | --- |
| Base response | Linear RGB reflectance, rough and metal in [0,1]. Use metal 0 for intact paint, 1 for bare conductor. Use a separate substrate where both appear. Match roughness by highlight width after fixing source extent. |
| Top layer | coat and coat_rough control the second lobe. ior sets dielectric base IOR (1–4). Check highlights at grazing incidence. A thick clear shell, refraction and absorption need other models. |
| Scale | Multiply local coordinates by the lengths of the transformed basis axes. Divide each component by its field size in metres. period_mm is a characteristic noise size in XYZ, not a repeating wavelength. Rigid rotation carries fields with the surface. Avoid shear, deforming meshes, disconnected seams and mirrored tangent assumptions. |
| Direction | Stretch period_mm along local X for long streaks, vary anisotropy from 0 to 1 for directional reflections. Orient the mesh basis deliberately. Tangent projection degenerates on faces normal to X. Curved flow requires a custom tangent field. |
| Microstructure | Each field uses one noise value n. Add (2n−1) × rough_delta to roughness, multiply base tint by 1 + (2n−1) × tint_delta and chain bump from n using height_mm. Clamp final roughness and reflectance. Bump changes shading only. Avoid silhouette-scale relief. |
| Coating loss | Smoothly mix two complete BSDFs across a noise threshold with a linear transition width. Set breakthrough to null to remove it. One substrate level only. There is no geometric edge or contact history in this mask. Use it only where random exposure makes sense. |
| Sampling | Estimate projected field size as visible span in pixels × field mm / real span in mm. If a field projects below about two pixels, test removing it and folding its effect into roughness. Inspect at higher samples with a second seed before adding stronger bump. |

Legacy grain and scale retain the v0.2 relative-coordinate behavior. Keep legacy grain separate from the metric controls. Use fields for new work.

## Fit illumination and contact to a photograph

1. **Anchor physical scale.** Set one metre per unit, determine a known span and the support plane, match perspective and place the contact footprint. Record which values were guessed. Check support first with a neutral matte finish.
2. **Match direction.** Read shadow direction, then highlight shape and color. Set rig name, origin in metres and yaw in degrees around +Z. For similar staging, multiply lamp offsets and dimensions by scale and power by scale squared. This preserves angular size and approximate irradiance at the rig origin. Keep scale consistent with subject dimensions. spread independently multiplies source dimensions at fixed power. Inspect narrowing contact shadows and widening penumbrae before tuning blur.
3. **Match fill and reflections.** Choose soft_window, grazing or mixed_night. Use rig.ev in stops for lamps and default fill. Explicit environment replaces the rig fill entirely. Use linear sky and ground triples plus strength for a smooth Z gradient. For a licensed local linear lat-long map, pass --hdri path.hdr or .exr to plate.py. It replaces gradient colors and uses strength and environment.yaw (sample direction in degrees). Keep gradient colors as fallback. An HDRI with visible sources can double-count a key. For environment alone, omit rig and use lights [] plus environment. Never infer an HDR map from a cropped plate.
4. **Match the receiver.** Use a plausible floor slot. Compare clean, affected floor and transparent hero EXRs via --passes. The signed floor difference in linear light estimates interaction. Negative channels attenuate the photo relative to clean with a 0.015 denominator floor. Positive channels add light. This separation can mix reflection, shadow and indirect light. Treat receiver.shadow [0–1] and reflection [0–4] as photo-only trims, default 1. Set each to zero in turn to inspect leakage. blur [0–64] is a count of small filter passes on both floor buffers (default 6). feather [0.001–0.5] fades interaction at patch borders as a fraction of the smaller dimension (default 0.11). Enlarge the patch if a visible shadow reaches the fade.
5. **Match the camera.** Use --ev for exposure of the insert and added light. Optional scene shoulder (try 0.6) compresses values above a linear knee per channel before sRGB encoding. It acts on straight hero color before premultiplication, studio floor and positive added light. It leaves the source photo ungraded. It may shift saturation and the sum can still clip. Review the linear EXRs. Match lens softness last.
6. **Check transfer.** Repeat under a second direction and on flat and curved surfaces. Inspect the contact crop, darkest and brightest patches, silhouette and at least three motion frames. Verify outside pixels against the original decoded plate before video encoding. Log scale, source direction, approximations and visible failures. Keep review pending until a human or visual review actually checks the output.

The present adapter assumes a flat floor and locked camera. Budget time for sample noise, real occluders, lens mismatch and illumination outside the frame. Calibration is manual. See the [validation notes](validation.md).

### Matching a cluster of small practical lights

A broad source can fit the diffuse exposure and still leave a conspicuous rectangular reflection where individual bulbs should appear. First match the broad warm bounce and cool fill on matte material. Then reproduce the number, spacing and angular size of visible highlights with separate small area sources. For example, for two warm sources about 0.9 m from the origin, add these entries to an explicit lights array.

```json
[
  {"at":[-0.22,0.39,0.80],"watts":0.48,"size":0.041,"rgb":[1,0.54,0.15]},
  {"at":[-0.11,0.34,0.82],"watts":0.38,"size":0.033,"rgb":[1,0.64,0.22]}
]
```

Use a glossy witness to check the pattern. If points merge, inspect source extent, surface roughness, then camera softness separately. Recheck the diffuse exposure and shadows after adding sources. Avoid duplicating emitters already present in an environment map.
