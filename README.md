<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.png">
    <img alt="RAUM Builder Skills: guided workflows and checks for AI agents that build RAUM content in Unity and ship it as AssetBundles" src=".github/assets/banner-light.png" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/raum-virtual-collaboration/raum-builder-skills/tags"><img alt="Version" src="https://img.shields.io/github/v/tag/raum-virtual-collaboration/raum-builder-skills?label=version&amp;color=C49A82&amp;style=flat-square"></a>
  <a href="LICENSE"><img alt="License: Apache 2.0" src="https://img.shields.io/badge/license-Apache%202.0-2E2C34?style=flat-square"></a>
  <img alt="Platforms: Windows and Android required" src="https://img.shields.io/badge/platforms-Windows%20%C2%B7%20Android-6FA088?style=flat-square">
  <img alt="Agents: Claude Code, Codex, Cursor" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor-8FB6D8?style=flat-square">
</p>

<p align="center">
  <a href="#installation"><b>Install</b></a> &nbsp;&middot;&nbsp;
  <a href="#what-you-can-build"><b>What you can build</b></a> &nbsp;&middot;&nbsp;
  <a href="https://beta.raum.app/academy/help"><b>RAUM Help Center</b></a> &nbsp;&middot;&nbsp;
  <a href="CHANGELOG.md"><b>Changelog</b></a>
</p>

# RAUM Builder Skills

Guided authoring workflows, quality checklists, and automated validation scripts for building **RAUM** content with AI coding assistants and the **RAUM Creator Kit** (`raum-creator-kit`).

> **Status:** Public Beta. The setup guide is in English; the skill instructions inside `skill/` are currently authored in German. English and German completion phrases are both supported by the validation gates.

---

## What you can build

| Content | What it is | Delivered as |
|---|---|---|
| **Location** | A whole world people meet in: floors, walls, light, RAUM tool places, voice and audio zones | its own AssetBundle |
| **Location Add-on** | A scene or prefab added to a location, e.g. extra furniture or an exhibition stand | its own AssetBundle, loads with the location |
| **Display Scene** | A scene shown on the 3D Stage (the RAUM 3D Display) | its own AssetBundle |
| **3D Model** | A prefab people place from the media library, optionally interactive | its own AssetBundle |
| **3D Symbol** | A prefab people place from the media library as a symbol | its own AssetBundle |

One content kind per bundle. **Android (Quest)** and **Windows (Pixel Stream)** are required platforms; all platforms are recommended.

## Quick start

1. Install the plugin (see [Installation](#installation)) and open your RAUM Creator Kit project.
2. Ask your agent to start with **`raum`** and describe what you want to build.
3. The skill asks for the content kind and mode, guides the build, runs the checks, and prepares the AssetBundles.
4. Upload in RAUM as described in the [RAUM Help Center](https://beta.raum.app/academy/help).

---

## Included Skills (6 Routers)

| Skill | Purpose |
|---|---|
| `raum` | Master router: detects the kind (Location, Location Add-on, Spawnable Object, Display Scene), the workflow and the mode; writes `RAUM_MODE.md`; runs the SDK stand check |
| `raum-model` | 3D models, UVs, textures, materials, lighting, and lightmap baking |
| `raum-location-setup` | Location setup: RAUM tool placeholders, voice/audio zones, teleport destinations |
| `raum-interaction` | Interactive Building Blocks: buttons, doors, slides, grabbable objects, snap zones, timers, scores, formulas |
| `raum-verify` | Verification catalogue and evidence-backed checklist |
| `raum-build` | AssetBundle build and delivery checks (run only when explicitly requested) |

If you are unsure where to start, invoke **`raum`**.

---

## Prerequisites

- **Python 3.9+** (standard library only — no `pip install` required):
  - **Windows:** `py -3` (avoid the bare Microsoft Store `python3` alias)
  - **macOS / Linux:** `python3`
- **RAUM Creator Kit** (`raum-creator-kit`) with exactly the Unity version named in the README of the SDK state you use — clone or download it from the Creator Kit repository.
  - The skill also bundles a stamped copy of the SDK reference (`skill/sdk/README.md`) as an automatic fallback when no local SDK clone is located above the skill directory (`--source auto` falls back cleanly to `--source plugin`).

---

## Installation

### Claude Code (Recommended — Plugin Marketplace)

Add this repository as a marketplace and install the plugin (works on Windows and macOS):

```text
/plugin marketplace add <URL of this repository>
/plugin install raum-builder-skill-public@raum
```

Restart Claude Code afterward. Skills appear as `/raum-builder-skill-public:<name>` (for example `/raum-builder-skill-public:raum`).

To update after a new release:

```text
/plugin marketplace update raum
```

To test locally without installing:

```bash
claude --plugin-dir ./skill
```

> Keep this repository **outside** your Unity project's `Assets/` folder so Unity does not try to import Python scripts or Markdown files.

### OpenAI Codex

Codex-formatted skills (including the agent metadata file) live under `skill/adapters/codex/<name>/`:

- Point Codex at `skill/adapters/codex/` (keeping the sibling `skill/skills/` and `skill/sdk/` directories intact so relative links resolve). Each `SKILL.md` states at the top how to set `RAUM_SKILL_ROOT` to the absolute `skill/` folder; script commands use it.

### Cursor & Antigravity

- Load the six router skills from `skill/adapters/codex/<name>/SKILL.md` (or read `skill/skills/segments/<name>/content.md` directly) with the full `skill/` folder available alongside them so relative reference links and Python gate scripts resolve.
- Do not copy a single skill file in isolation without the rest of `skill/`.

---

## Unity Editor Checks (Built-In Creator Kit Tools — No Extra Packages Required)

- **Built-in workflow (zero extra packages):** The public **RAUM Creator Kit** ships everything needed out of the box:
  - **`RAUM > Building Blocks`** (**Check** tab / SDK Doctor, batch CLI `Raum.Sdk.Editor.SdkCheck.RunBatch`)
  - **`RAUM > Scene Audit`** (writes `Logs/scene_audit.json` in schema `raum-scene-audit/1` for `mesh_qa.py scene` and `host_prereq_check.py`; batch CLI `Raum.Sdk.Editor.SdkAudit.RunBatch` — no `com.unity.pipeline` required!)
  - **`RAUM > Voice Check`** and **`RAUM > Sound Check`**
- **Optional live bridge:** Only optional collider/walkthrough eval snippets (`unity-audit-snippets.sdk.md`) use a live Unity bridge (`com.unity.pipeline` or Unity MCP) when Blender is not used; scene audits, SDK checks, and bundle builds all run natively via Unity menus or `-batchmode`. Without a bridge the two gate scripts are skipped and acceptance does not depend on them (editor output and screenshots serve as evidence).

---

## Integrity Check

From the repository root, verify all file hashes, local links, anchors, and routing rules:

- **Windows:** `py -3 -B build/validate.py`
- **macOS / Linux:** `python3 -B build/validate.py`

---

## License

Licensed under the Apache License, Version 2.0. See the LICENSE file.
