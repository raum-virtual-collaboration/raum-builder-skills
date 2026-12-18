# AGENTS.md

Instructions for AI coding agents (Codex, Cursor, Antigravity and others) working with this repository.

## What this is

The public **RAUM Builder Skills**: guided workflows and gate scripts for building RAUM content with the **RAUM Creator Kit** (`raum-creator-kit`) and exporting it as AssetBundles. Content kinds: Location, Location Add-on, Display Scene (3D Scene), 3D Model, 3D Symbol.

## Where to start

- Start every job with the router skill `raum`: `skill/adapters/codex/raum/SKILL.md` (or `skill/skills/segments/raum/content.md`). It asks for the content kind and the mode and hands over to the other five routers.
- Set `RAUM_SKILL_ROOT` to the absolute path of the `skill/` folder as described at the top of each `SKILL.md`.

## Rules

- Keep the `skill/` folder complete. Relative links, `skill/sdk/` and the Python gate scripts depend on each other; do not copy single skill files.
- Build one content kind per AssetBundle. Do not combine a Location, Scene, Model and Symbol into one experience bundle.
- The SDK Showroom of the Creator Kit is a wiring reference, not a visual template. Design every station from the brief.
- `skill/sdk/README.md` is the Creator Kit's function reference. Use it for components, fields and events.
- How to operate RAUM itself (upload, workspaces, app tools, devices) is in the RAUM Help Center only: https://beta.raum.app/academy/help
- Do not edit generated files under `skill/adapters/` or `PackageManifest.json`; run `python3 -B build/validate.py` (Windows: `py -3 -B build/validate.py`) after any change.
