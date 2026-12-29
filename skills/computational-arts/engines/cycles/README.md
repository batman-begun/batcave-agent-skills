# Cycles plate integration • v0.3

Local, locked camera, flat support surface. Run from the skill root in a Python venv with requirements.txt installed. Requires Blender with Cycles and bundled NumPy (tested 4.3.2 CPU). Motion also needs FFmpeg with libx264 and ffprobe. The driver invokes local binaries, never installs software or downloads assets. Use only trusted JSON, images and binaries. Budget CPU, RAM and disk before running. Use new output paths outside the registry.

    python -B tools/plate.py examples/inlay.json /tmp/look --passes
    python -B tools/plate.py examples/inlay.json /tmp/take --motion
    python -B tools/plate.py examples/inlay.json /tmp/insert --plate photo.jpg --at 120 450 --ev -1 --frame 12

For motion on a photo, replace --frame 12 with --motion. Input photos require permission to include their pixels (asset-assisted mode). The included studio scene needs no photo. Preserve the camera framing and adjust the virtual floor until its perspective matches the real support. Use reference objects to set scale. Choose lamp positions, colors and angular sizes from highlights and shadow cues. Check the closest contact and brightest specular at full size. Save a review per core/visual-gate.md. Never commit private plates or outputs.

## Scene contract
Copy examples/inlay.json. Dimensions in pixels are the entire studio frame or a local insert window. Place its upper-left corner at --at X Y in the EXIF-oriented sRGB photo. Output PNG retains full dimensions. Use an opaque sRGB source, no ICC conversion. Leave a margin around subjects and shadows. For video use even final dimensions. Exposure in stops scales the insertion, not the original shot. Camera eye and target are XYZ, 36 mm horizontal sensor, lens in mm. One world unit is one metre, Z up. Use a consistent scale throughout. Area lights have linear RGB, watts, size and optional target. Ambient is a constant world color. Seed defaults to 17. Softness is the number of small blur passes on premultiplied subject pixels to approximate lens softness.

Material slots accept linear rgb, metal and rough (0–1), optional coat, grain (bump strength and roughness variation) and noise scale. Objects specify xy floor pivot, uniform scale, material and shape (box, sphere, die with inlay, or mesh). Built-ins span one unit before scaling. For mesh, provide local XYZ vertices with minimum Z zero and counterclockwise polygon faces containing zero-based indices. No script paths in scene data. Yaw in degrees plus degrees_per_second times frame/fps rotates around local Z. Frames are zero-based. No dynamics, camera tracking, auto-calibration, HDR inference, foreground occlusion mask or automatic material fitting.

## Render and inspect
One clean floor render per job, then two per frame. The camera-hidden subject casts shadows and contributes to the floor. Subtract clean floor in linear light, soften the noisy difference and feather the patch edges. Negative change attenuates plate radiance, positive change adds reflected light. Composite the premultiplied hero over this result. This approximation is sensitive to mismatched floor materials and cannot recover off-camera scenery. Highlights clip at display white by default. Preview samples may show noise. Raise samples for finals. Check multiple frames for shimmer.

Each run writes PNG(s), log, manifest and optionally silent H.264. --passes retains linear EXRs (clean, floor with interaction, transparent hero). Intermediate arrays alone take about 40 bytes per patch pixel per frame until completion. Allow extra space for EXR and outputs. Manifest records hashes, settings, software and pending visual review. Same frame index and inputs should agree within a fixed runtime. Cross-device byte identity is not guaranteed. If unavailable, report the missing dependencies. Cairo remains available for illustration, not as an equivalent physical render.

Run the optional local end-to-end check with `CA_INTEGRATION=1 python -B -m unittest discover -s tests -v`. It renders a generated plate with a custom mesh and a die, verifies EXR outputs, compares an independently rendered still with the matching pre-encode frame and checks the video manifest.

## Surface controls in v0.3
Use the [material laboratory](../../library/surface/README.md) for finish recipes, metric fields, layered shading, lighting rigs, optional linear HDRI, receiver controls and highlight roll-off. A rig supplies lights and fill in place of explicit lights and ambient. Explicit area lights accept height for rectangular emitters. The same source JSON works with --frame and --motion. The manifest includes original and resolved settings plus hashes of the library, rules, shader code and optional environment file.
