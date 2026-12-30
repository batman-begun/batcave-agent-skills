# Physical sky study

Use the [Cycles runtime](../../engines/cycles/README.md) from the skill root, in a fresh output directory.

    python -B tools/daylight_lab.py examples/architectural-material-study/pier.json /tmp/pier
    python -B tools/daylight_lab.py examples/architectural-material-study/pier.json /tmp/metal --finishes aged_bronze brushed --rotations 45 135
    python -B tools/plate.py /tmp/pier/r1-c1.json /tmp/detail --passes

The default sheet has six cells. Compare across a row to see a change in sun direction. Compare down a column to see the finish difference. Inspect the buttress shadow, the wall return and the darkest contact. The local sky rotates with its sun. The illuminance of any particular face may change. Pick a direction for this composition and retry on a second shot. No universal angle is preferred.

Set daylight in scene JSON instead of rig, ambient or environment. The Cycles world uses Nishita with a visible sun disc in the light model. The existing plate compositor keeps the world transparent to camera. Frame the floor to fill the patch or provide a plate. A black uncovered region in studio output is not a sky backdrop.

| Parameter | Default | Unit and range |
| --- | --- | --- |
| rotation | 0 | Blender sky rotation in degrees, 0 to 360 |
| elevation | 30 | degrees above horizon, 0 to 90 |
| diameter | 0.53 | angular diameter in degrees, 0.1 to 10 |
| strength | 0.2 | world multiplier, 0 to 100 |
| dust | 1 | Nishita dust density control, 0 to 10 |

Hold diameter, dust, strength and camera exposure fixed when studying direction. Check penumbra against blocker distance. If the shape still floats, inspect contact geometry and indirect fill. Additional area lights remain fixed across columns. Avoid double lighting. No HDRI with this mode. Dust affects the sky model only. Local haze, translucent solids and water absorption require separate geometry and shaders.

The tool replaces the entire selected material slot. Use a dedicated slot on the subject. Camera and objects stay fixed across cells. Reuse individual JSON files with the plate driver. The sample is static.
