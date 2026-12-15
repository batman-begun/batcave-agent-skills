# Research roadmap
1. Establish a paired baseline before changing agent instructions. Test original external skills in isolated environments after audit.
2. Run the same tasks with no skill and v0.1.0, same model/engine/time/assets. Collect actual output and blind reviews. If fusion underperforms, ablate stages instead of adding more prompts.
3. Add Blender adapter and licensed procedural asset integration only after validating available runtime. Keep Cairo for stylistic 2D tasks. Add audio/video perceptual checks, and only then extend motion complexity.
4. Publish technique evidence and regressions. Keep prompts concise; load relevant modules on demand.
