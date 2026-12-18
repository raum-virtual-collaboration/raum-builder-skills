# RAUM Builder Skills (Public Beta)

> **Status:** Public Beta · **Companion:** RAUM Creator Kit (`raum-creator-kit`)

Guided authoring workflows, quality checklists, and automated validation scripts for building **RAUM** Locations, Location Add-ons, Spawnable Objects (3D Model / 3D Symbol) and Display Scenes (3D Scene), including their interactions, with AI coding assistants.

> **Language note:** This repository's setup guide and the companion **RAUM Creator Kit** documentation are in English. The skill instructions and checklist reports inside `skill/` are currently authored in German; both English and German completion phrases are supported by the validation gates.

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
