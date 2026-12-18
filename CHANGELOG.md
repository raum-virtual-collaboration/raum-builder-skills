# Changelog

All notable changes to the **RAUM Builder Skills** (public package) are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses Semantic Versioning.

## [0.5.1-beta.1] - 2026-12-18

### Changed
- Bundled SDK reference updated to the RAUM Creator Kit state of 2026-12-18 (API level 8). The SDK README is now a pure function reference; application knowledge lives in this skill.
- RAUM tool facts updated: the Tool Box holds Pen, Bebber Block, Laser Pointer and Camera; Canvas Board with 15 method templates; how tools enter a location.
- The SDK Showroom is no longer referenced; the Creator Kit's example scene is treated as a wiring reference only.
- README restyled with banner, badges, "What you can build" and "Quick start".

### Added
- Build tip: set the position before adding a TextMeshPro component by script.

## [0.5.0-beta.1] - 2026-12-18

First public beta.

### Added
- Six router skills: `raum` (entry point), `raum-model`, `raum-location-setup`, `raum-interaction`, `raum-verify` and `raum-build`.
- Workflow to build a Location, Location Add-on, Display Scene (3D Scene), 3D Model or 3D Symbol with the RAUM Creator Kit and export it as AssetBundles. Android (Quest) and Windows (Pixel Stream) are required platforms; all platforms are recommended.
- Acceptance check before upload: SDK Doctor, bundle type, platforms, minimum parts of a Location, exported bundle check.
- Interaction patterns for the Creator Kit's Interactive Building Blocks, written as neutral wiring patterns.
- Location requirements: dimensions, budgets, scene rules, audio zone, clear height, avatar dimensions and the placement heights of RAUM tools.
- Python gate scripts (standard library only) and `build/validate.py` integrity check.
- Adapters for Claude Code (plugin marketplace) and OpenAI Codex.

### Notes
- Operating RAUM itself (upload, workspaces, app tools, devices) is documented only in the RAUM Help Center: https://beta.raum.app/academy/help
- The skill instructions inside `skill/` are written in German.
