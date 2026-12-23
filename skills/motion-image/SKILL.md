---
name: motion-image
description: "Plan, animate or critique a still photograph or artwork as a short film or cinemagraph. Use for scene-specific motion, preparing an image for later animation, compositing and realism checks. Skip simple photo edits and transcoding."
---

# Motion Image

Aim for a photograph that quietly comes alive. Preserve the strongest evidence of the original scene. Even a spectacular imaginary subject can move very little. A good result survives comparison with footage under matching conditions.

## Scope and direction
- Respect the current request. Discuss ideas, diagnose, preview or deliver a finished film as requested. Never treat an example as a render order. If asked to produce, execute through delivery without unnecessary approval gates. Answer in the user's language. See [runtime and privacy](README.md) before running tools.
- Inspect actual source pixels full-frame and at detail scale. Read [the production guide](references/production.md) for the shot sheet and reference protocol before production. Keep project-specific facts in the project. Never inherit duration, subjects, crop, soundtrack or pixel amplitudes from a previous shot.
- Identify the focal point, features to protect, depth order, supports, camera, material and existing light. Separate visible evidence from inference. Default to original framing, locked camera, silent unless sound is requested or supplied for use, 24 fps and a short 8 s testable shot if unspecified. Honor overrides. Preserve borders, writing and anatomy. Do not add plot twists unsolicited.
- For each visible change decide its cause, what follows it, what stays still, and what would be exposed. Use L1 small local changes and L2 atmospheric or rigid motion first. Admit L3 coupled relighting, parallax or interaction only after testing the hardest moment. Avoid L4 articulation or opening surfaces and L5 transformations or deep camera travel by default. If central to the brief, explain missing geometry and propose a feasible treatment, e.g. a prepared keyframe plus subtle internal motion. Do not silently replace a requested event.

## Plan motion before making the baseline
Apply this even when the current deliverable is only a still for a future clip. Read section 2B of references/production.md before writing the image prompt. Plan the opening, largest change and ending together. Trace what moves, what it reveals, what occludes it and where its light lands. Check available rendering tools and identify missing views before choosing the composition. Keep these notes internal unless a plan is requested.

- Keep a usable photograph or approved baseline intact. When a new prop or scene edit is requested, use image generation to resolve its appearance, scale, perspective, contact, materials and initial lighting in context. Protect exact details with original pixels or separate layers. Avoid reconstructing an ordinary stationary prop procedurally.
- Reserve time-dependent changes for code. Design a quiet starting state with room for motion, light and sound. Separate moving elements from the background where necessary. Prepare clean backgrounds or extra views for visible gaps. Use geometry when a change of view requires it.
- Before committing to the baseline, check the intended crop, neutral state and hardest instant. Fix missing image information at the source while the composition is still flexible. Once approved, preserve it and correct local layers first. A still-only request ends with the prepared still. For a film proceed through the tests and render.

## Evidence before implementation
For every new scene requiring motion design, search online and inspect real motion before committing to animation parameters. Use generic descriptions, never upload private inputs for search. Apply section 2A of references/production.md. A link, single frame, memory, transcript or thumbnail cannot pass. Record actual intervals observed, scene differences, a behavioral constraint and failure cue per motion. For invented events separate artistic assumptions from observed components. Respect a user ban on browsing and report the resulting limit. When access fails try another source or supplied recording. If a key motion remains unsupported, request the missing reference or explicit permission for an exploratory approximation. Do not certify it as grounded. For a critique of supplied versions alone, distinguish visual comparisons from physical claims.

## Build the shot
- Probe available tools. Choose code and assets to fit the scene. Create shot-specific algorithms when needed. Prefer real geometry for meaningful viewpoint change. Use masks, clean plates and layered occlusion for small displacements. Never move a baked-in background along with the subject. Keep masks and timing editable, shared causes coherent, individual responses distinct. Use camera-relative measurements. Never invent exact frequencies or speeds.
- Preserve source and approved layers. Store inputs, masks, settings, seed, evidence notes, renderer and repeatable commands in the project working area. Use original or authorized assets. External examples inform behavior only. For new stills or edits use available image generation per host rules. Render with code and FFmpeg. Do not auto-install dependencies or modify this skill during production.
- Test neutral pose, extreme positions and transitions at final detail, then preview full timing cheaply. Use scripts/probe.py on local footage to sample an interval and inspect metadata. Open the resulting frames. It cannot judge realism. Compare with the source reference at similar scale and playback speed, inspect dense sequences if playback is unavailable, and state limitations.

## Acceptance
Read [the review checklist](references/realism.md) before signing off. Fix the most visible contradiction and retest previously good moments. Simplify secondary effects when added detail looks fake. Keep the requested core event intact. Check actual duration, frames, size, colors, sound and decode. Deliver the requested media with concise limitations and assumptions. Do not call a plan a render, claim an unheard track was heard, or convert a subjective preference into a numerical realism score.

Run python3 scripts/probe.py INPUT.mp4 NEW_DIR --start 2 --seconds 1 --step 2 with Python 3, ffmpeg and ffprobe. Step counts decoded frames. Check pts_time in frames.log. Max 120 samples per run. Use another interval for later frames. Keep metadata private.
