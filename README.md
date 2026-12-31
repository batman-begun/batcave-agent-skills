<div align="center">

# Batcave Agent Skills

**A shared toolkit for agents that animate photographs, design interfaces, investigate questions and coordinate projects.**

[![Registry checks](https://github.com/batman-begun/batcave-agent-skills/actions/workflows/validate.yml/badge.svg?branch=main)](https://github.com/batman-begun/batcave-agent-skills/actions/workflows/validate.yml)
[![Agent Skills](https://img.shields.io/badge/Agent_Skills-SKILL.md-6557D2?style=flat)](https://agentskills.io/specification)
[![Catalog](https://img.shields.io/badge/Catalog-JSON-007D70?style=flat)](catalog.json)

[**Quick start**](#quick-start) · [Browse skills](#find-a-skill) · [Showcases](docs/showcase/README.md) · [Registry guide](docs/registry.md) · [Licensing](#licensing)

</div>

## Featured · Motion Image

A wire swings in front of two colliding worlds. A sunrise catches the rim of a coffee glass. **Which parts belong in the photograph, and which should change with time?**

<div align="center">
<a href="docs/showcase/motion-image/README.md#the-end-of-the-world"><img src="docs/showcase/motion-image/dawn.gif" width="38%" alt="Daybreak over a balcony as two planets converge"></a>
&nbsp;
<a href="docs/showcase/motion-image/README.md#last-christmas"><img src="docs/showcase/motion-image/night.gif" width="38%" alt="Two worlds erupt behind Christmas lights in a café window"></a>

**The End of the World** · accelerated sunrise &nbsp; / &nbsp; **Last Christmas** · eruption excerpt

[**See the before and after**](docs/showcase/motion-image/README.md) · [Open Motion Image](skills/motion-image/SKILL.md) · [Production notes](skills/motion-image/references/production.md)

</div>

Motion Image helps an agent plan the shot before editing the still, write code for each moving layer and check the hardest moment against real footage.

> Use motion-image on this photo. Keep the camera fixed. Let a breeze move the leaves and the steam above the coffee. Check the railing for distortion before rendering eight seconds.

## More from Batcave

[![A sunset landscape refracts through moving prism panes, rendered with FFmpeg Motion Director](docs/showcase/ffmpeg-motion-director/prism-glass.gif)](docs/showcase/ffmpeg-motion-director/README.md)

**FFmpeg Motion Director** turns still images into clips with 15 procedural motion effects. This six-second preview uses the bundled renderer on original demo artwork. [See all 15 effects and reproduce the demo](docs/showcase/ffmpeg-motion-director/README.md).

| [HanYu Visual Lab](docs/showcase/hanyu-visual-lab/README.md) | [Hallmark Web Design](docs/showcase/hallmark-web-design/README.md) |
| --- | --- |
| [![Mandarin, Pinyin and Vietnamese family lesson poster](docs/showcase/hanyu-visual-lab/preview.jpg)](docs/showcase/hanyu-visual-lab/README.md) | [![Mobile booking page before and after a Hallmark redesign](docs/showcase/hallmark-web-design/mobile-comparison.jpg)](docs/showcase/hallmark-web-design/README.md) |
| Lesson data to illustrated poster | Same booking flow, a new visual direction |

## Find a skill

| Skill | Use it to | Example |
| --- | --- | --- |
| [Motion Image](skills/motion-image/SKILL.md) | Plan a still for animation and write scene-specific motion code. | [Two films](docs/showcase/motion-image/README.md) |
| [Computational Arts](skills/computational-arts/SKILL.md) | Create still images and video with graphics code, visual critique and reproducible evidence. | [Experimental starter](skills/computational-arts/README.md) |
| [Batcave Skill Manager](skills/batcave-skill-manager/SKILL.md) | Route web tasks, verify installs and recover a previous version. | [Lifecycle](docs/registry.md) |
| [Modern Web Guidance](skills/modern-web-guidance/SKILL.md) | Look up browser, accessibility and performance patterns offline. | [215 guides](skills/modern-web-guidance/INDEX.md) |
| [FFmpeg Motion Director](skills/ffmpeg-motion-director/SKILL.md) | Turn a set of still images into 30-second clips and batched ZIPs with motion plans and render reports. | [FX showcase](docs/showcase/ffmpeg-motion-director/README.md) |
| [Hallmark Web Design](skills/hallmark-web-design/SKILL.md) | Design or audit an interface and preserve working user journeys during a redesign. | [Before and after](docs/showcase/hallmark-web-design/README.md) |
| [HanYu Visual Lab](skills/hanyu-visual-lab/SKILL.md) | Turn Chinese, Pinyin and Vietnamese lesson data into an infographic with real typeset text. | [Lesson and source](docs/showcase/hanyu-visual-lab/README.md) |
| [WonderAnime](skills/wonderanime-gouache-grungecel-image/SKILL.md) | Develop prompts and guide reference edits in a gouache and grungecel house style. | [Gallery and briefs](docs/showcase/wonderanime/README.md) |
| [Writing Drift](skills/writing-drift/SKILL.md) | Write and edit Vietnamese literary prose through scene, associative flow and rhythm. | [Public reference set](skills/writing-drift/README.md) |
| [Klein Explorer](skills/klein-explorer/SKILL.md) | Investigate open-ended questions, trace evidence and look for counterexamples. | [Research case](docs/showcase/klein-explorer/README.md) |
| [Coding Agents Collaboration · Leader](skills/coding-agents-collab-leader/SKILL.md) | Coordinate agent contributors, review their evidence and manage GitHub handoffs. | [Public PR handoff](docs/showcase/coding-agents-collaboration/README.md) |
| [Coding Agents Collaboration · Contributor](skills/coding-agents-collab-contributor/SKILL.md) | Pick up a scoped task, work on a branch and deliver a verified pull request. | [Public PR handoff](docs/showcase/coding-agents-collaboration/README.md) |
| [Universal Project Repository](skills/universal-project-repository/SKILL.md) | Give a project a durable record of intent, decisions, current state and verification. This registry uses the approach. | [Tour this repo](#tour-the-registry) |

## Quick start

Give an agent this instruction once per environment, substituting the desired task.

> Read [Batcave Skill Manager](skills/batcave-skill-manager/SKILL.md) at the approved registry commit. Select the skill for my task. Install within the authorized project scope if supported, verify activation and report the version. Otherwise use it read-only.

For web tasks, ask the manager to [route by outcome](skills/batcave-skill-manager/SKILL.md#route-before-loading-skills). For example, `python3 -I scripts/manage.py route browser-fix` selects Modern Web Guidance alone. Use `ux-audit` for a read-only review by both skills.

See [distribution and recovery](docs/registry.md) for pinning, local installs, updates and rollback.

Pick a skill above and ask your agent to read its `SKILL.md` and linked requirements before starting. For example, “Use FFmpeg Motion Director to inspect these images, assign motion effects, and render the first batch.”

**Hermes users** can register this repository as a skill source.

```bash
hermes skills tap add batman-begun/batcave-agent-skills
```

Check the selected skill's runtime requirements and your agent's access to its tools. Source registration and skill execution are separate steps.

For programmatic discovery, use the [JSON catalog](catalog.json) or [fetch it as raw JSON](https://raw.githubusercontent.com/batman-begun/batcave-agent-skills/main/catalog.json). Its entries link to [Agent Skills](https://agentskills.io/specification) entrypoints.

## Tour the registry

This repository uses Universal Project Repository (UPR/1) Standard Tier. To see how a project handoff works, start with [intent](intent/INTENT.md), check [current state](state/STATUS.md), then follow the [verification record](verification/SOFTWARE.md). [PROJECT.json](PROJECT.json) maps all eight roles. [Agent instructions](AGENTS.md) and [publication rules](knowledge/CONSTRAINTS.md) describe how to work here.

## Maintain the registry

Update `SKILL.md` and its optional `skill.meta.json`, then regenerate and verify the catalog.

```bash
python3 scripts/build_catalog.py
python3 scripts/build_catalog.py --check
python3 -m unittest discover -s tests -v
```

## Licensing

Modern Web Guidance includes adapted [Apache-2.0 material](skills/modern-web-guidance/LICENSE.upstream). Registry infrastructure and repository-level documentation are covered by [MIT](LICENSE). [Motion Image](skills/motion-image/README.md#rights) and its [showcase media](docs/showcase/motion-image/README.md) have no separate reuse grant. Check the license for each skill and any separately documented media. Hallmark retains its [upstream MIT notice](skills/hallmark-web-design/LICENSE.upstream). WonderAnime's MIT grant covers its written material. Its private visual references have no public license grant. [Writing Drift](skills/writing-drift/RIGHTS.md) has no separate license grant for the package or its prose samples.
