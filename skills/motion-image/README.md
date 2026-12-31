# Motion Image · 0.3.0

Turn a photograph into a short film by deciding what moves before editing the first frame. A passing gust can tug a leaf, bend a plume of steam and leave the railing perfectly still.

[Agent instructions](SKILL.md) · [Shot planning](references/production.md) · [Review checklist](references/realism.md)

## Try it

> Use motion-image on my balcony photo. Keep the camera and railing fixed. Let a breeze move the leaves and curl the steam away from the glass. Render eight silent seconds. Check the edges behind the moving leaves.

For a still-only task, try “Prepare a portrait starting frame for a later eruption. Leave room for drifting smoke. Stop after the image.”

## Runtime and privacy

The agent writes a renderer for each shot. The bundled Python tool **samples an existing video**. It requires Python 3.9+ and recent FFmpeg and ffprobe on PATH. Use a build with the showinfo filter and -fps_mode support. Rendering dependencies depend on the chosen technique. Editing a still may require an image editor. Real motion research needs video access and, when permitted, web search.

Review commands before running them. Use trusted local video files. The sampler starts two local processes, reads the input and writes PNGs, metadata and a log to a new directory. No network or credentials are needed by the sampler. Keep logs and metadata private. Use generic queries for research and only publish assets you have permission to share.

Run from the package directory with a local video and an unused output path.

```sh
python3 scripts/probe.py input.mp4 review --start 2 --seconds 1 --step 2
```

Open the PNGs in order and check pts_time in frames.log. The step counts decoded frames. Each run saves at most 120 images. Sample another interval for longer sequences.

## Rights

This package is published for inspection. No separate license grant is declared for this release. The registry's MIT license applies to its own stated scope. The example media have separate rights.
