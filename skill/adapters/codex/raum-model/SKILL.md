---
name: raum-model
description: "Use when working on the geometry, models, UVs, lightmap UVs, PBR textures, materials, scale, light baking or reflection probes of a RAUM location, scene, model or symbol built with the Creator SDK (modellieren, Modell, Textur, Material, UV, Lightmap, Licht, Bake, Maßstab, Treppe einbauen, Wand, Boden). Not for: placing tool spawners, audio or voice zones -> raum-location-setup; buttons, doors, grabbing, state -> raum-interaction; checking -> raum-verify; building or uploading bundles -> raum-build. Call raum first when the bundle type is unclear."
---

> Codex adapter. Markdown-Links unten sind relativ zu dieser SKILL.md; die Skill-Wurzel (Ordner `skill/`) ist `../../..` von hier. Befehle benutzen `${RAUM_SKILL_ROOT}` und laufen im Projektordner, nie relativ zu dieser SKILL.md. Vor dem ersten Befehl (und in jedem neuen Shell-Aufruf) setzen, mit dem **absoluten** Pfad des Ordners dieser SKILL.md:
>
> `export RAUM_SKILL_ROOT="$(cd "<absoluter Ordner dieser SKILL.md>/../../.." && pwd)"`

# RAUM Segment: Modell (Geometrie, Textur, Licht)

**Gate-First** (erst prüfen, dann melden)**:** Bevor du fertig meldest: Abschluss-Gate unten ausführen und die Ausgabe zitieren; ohne Ausgabe ist die Aufgabe nicht fertig. Die Prüfskripte enden mit Exit 0 = bestanden, 1 = Fehler (beheben, neu laufen lassen), 2 = Eingabedatei unbrauchbar, 3 = zu prüfen (der Nutzer entscheidet).

## Wann dieses Segment

Für alles, was Geometrie, Maßstab, UVs, Material, Textur, Licht-Bake und Reflexion betrifft: ein Model, ein Symbol, eine Szene oder eine Location, als Neubau wie als Änderung. Ziel ist ein sauberes Asset in RAUM-Qualität (saubere Meshes, PBR, richtige Maße, Lightmap-UVs, klare Unity-Ordner), kein RAUM-Look: Form, Farbe und Stil kommen aus deinem Auftrag. Nicht hier: Spawner, Audio- und Voice-Zonen (`raum-location-setup`), Buttons, Türen, Zustand (`raum-interaction`), Prüfen (`raum-verify`), Build und Upload (`raum-build`).

## Modus bestimmen

`RAUM_MODE.md` im Projekt-Root lesen: Bundle-Typ (Location, Szene, Model oder Symbol) und Zielplattformen. Ein Bundle hat genau einen Typ; mische keine Typen in einem Bundle. Fehlt die Datei, zuerst `raum` ausführen. Bei einer Änderung nur den betroffenen Teil bearbeiten und danach die Abnahme unten für das ganze Asset wiederholen, denn eine Treppe verschiebt Collider, Lightmap-UVs und Bake.

## Pflicht-Lesen je Modus

Lies zuerst die Importdatei ([model-import.sdk.md](../../../skills/locations/setup/reference/model-import.sdk.md)) und die Maß- und Szenenregeln ([model-scene-rules.md](../../../skills/shared/core/reference/model-scene-rules.md)), dann je Bundle-Typ:

| Bundle-Typ | Lies zusätzlich |
|---|---|
| Location | [location-requirements.md](../../../skills/locations/architecture/reference/location-requirements.md) (Lieferumfang, Budgets, Lightmap-Grenzen), [location-rules.md](../../../skills/locations/architecture/reference/location-rules.md) (Boden, Polygon Count, Static, Prefab), [modelling.md](../../../skills/locations/architecture/reference/modelling.md), [visual-quality.md](../../../skills/locations/lookdev/reference/visual-quality.md), [licht-und-material.sdk.md](../../../skills/locations/lookdev/reference/licht-und-material.sdk.md) |
| Szene (auch Display Scene) | [model-scene-rules.md](../../../skills/shared/core/reference/model-scene-rules.md), [visual-quality.md](../../../skills/locations/lookdev/reference/visual-quality.md), [licht-und-material.sdk.md](../../../skills/locations/lookdev/reference/licht-und-material.sdk.md), [dimensions.md](../../../skills/locations/architecture/reference/dimensions.md) |
| Model | [model-scene-rules.md](../../../skills/shared/core/reference/model-scene-rules.md) (ein Prefab je platzierbarem Modell), [visual-quality.md](../../../skills/locations/lookdev/reference/visual-quality.md), [material-light-geometry-rules.md](../../../skills/locations/lookdev/reference/material-light-geometry-rules.md), [avatar-standard.md](../../../skills/shared/core/reference/avatar-standard.md) für Maße rund um den Menschen |
| Symbol | [visual-quality.md](../../../skills/locations/lookdev/reference/visual-quality.md) für PBR-Set und Texel, [model-import.sdk.md](../../../skills/locations/setup/reference/model-import.sdk.md); Symbol-Anforderungen der Plattform stehen im [RAUM Help Center](../../../skills/shared/core/reference/raum-help-center.md) |

Modell-Modus (1:1 nach Vorlage oder freie Gestaltung): [model-modes.md](../../../skills/locations/lookdev/reference/model-modes.md). Der Ablauf je Asset: Form prüfen, bevor Material und Bake kommen ([architecture content.md](../../../skills/locations/architecture/content.md)), dann UVs, Material, Licht, Abnahme.

## Bei Bedarf

| Thema | Datei |
|---|---|
| Maße, Geschosshöhen, Treppen, Türen, Begehbarkeit | [dimensions.md](../../../skills/locations/architecture/reference/dimensions.md) |
| Mesh-Workflow, Mesh-QA, Terrain, Referenzbild-Abgleich | [modelling.md](../../../skills/locations/architecture/reference/modelling.md) |
| Polygon Count, Static-Batching, Prefab statt Kopie | [location-rules.md](../../../skills/locations/architecture/reference/location-rules.md) |
| Leistung und Performance-Maßnahmen | [performance-optimizations.md](../../../skills/locations/architecture/reference/performance-optimizations.md), [model-scene-rules.md](../../../skills/shared/core/reference/model-scene-rules.md) |
| Prüfen von Meshes und Szenen per Skript | [model-qa-snippets.md](../../../skills/locations/architecture/reference/model-qa-snippets.md), [scene-audit-exporter.sdk.md](../../../skills/locations/architecture/reference/scene-audit-exporter.sdk.md) |
| Material, PBR-Set, Realscale, Texeldichte, Lightmap | [visual-quality.md](../../../skills/locations/lookdev/reference/visual-quality.md), [material.sdk.md](../../../skills/locations/lookdev/reference/material.sdk.md) |
| Licht backen, Light Probes, Reflection Probes, Quest und Windows | [content.md](../../../skills/locations/lookdev/content.md), [licht-und-material.sdk.md](../../../skills/locations/lookdev/reference/licht-und-material.sdk.md) |
| Schaltbare Teile und ihr Bake | [baking-switchable-parts.md](../../../skills/locations/lookdev/reference/baking-switchable-parts.md) |
| Schatten, Text und Licht für bewegliche Objekte | [content-guide.md](../../../skills/shared/core/reference/content-guide.md) |
| Grenzen von Unity-Bordmitteln, Bausteine des SDK | [limits.sdk.md](../../../skills/locations/setup/reference/limits.sdk.md), [sdk-reference-index.sdk.md](../../../skills/locations/setup/reference/sdk-reference-index.sdk.md) |
| Ordnerstruktur, Build-Praxis im SDK-Projekt | [build-practice.sdk.md](../../../skills/locations/setup/reference/build-practice.sdk.md) |
| Fehlersuche, wenn nichts reagiert | [fehlersuche.sdk.md](../../../skills/shared/delivery/reference/fehlersuche.sdk.md) |
| Bedienung von RAUM (Upload-Dialog, Menüs) | [RAUM Help Center](../../../skills/shared/core/reference/raum-help-center.md) |

## Abschluss-Gate

Führe die Editor-Prüfung für dein Asset aus und zitiere die Ausgaben: SDK Doctor ohne Fehler und die Mindestteile je Typ aus [abnahme-vor-upload.sdk.md](../../../skills/shared/delivery/reference/abnahme-vor-upload.sdk.md) (Punkte 1 und 5). Die vollständige Abnahme läuft erst nach dem Export der Bundles (`raum-verify`, nach `raum-build`).

```bash
python3 ${RAUM_SKILL_ROOT}/skills/locations/architecture/scripts/mesh_qa.py asset asset.json --tris-max <Budget> --name <Asset> --logs <Logs>
python3 ${RAUM_SKILL_ROOT}/skills/locations/architecture/scripts/mesh_qa.py scene audit.json --check pbr,realscale,texel,uv1 --logs <Logs>
python3 ${RAUM_SKILL_ROOT}/skills/locations/lookdev/scripts/bake_params_diff.py uniform audit.json --logs <Logs>
```

| Prüfpunkt | Beleg |
|---|---|
| Maßstab 1:1 in Metern, Y-up | Ausgabe `mesh_qa.py scene` (`realscale`) |
| Mesh sauber: keine umgedrehten oder überlappenden Flächen, Dreiecksbudget eingehalten | Ausgabe `mesh_qa.py asset` |
| UV0 mit PBR-Set, UV1 als Lightmap-UV ohne Überlappung, Texeldichte | Ausgabe `mesh_qa.py scene` (`uv1`, `texel`, `pbr`) |
| Lightmap im Rahmen von [location-requirements.md](../../../skills/locations/architecture/reference/location-requirements.md), Texeldichte der statischen Renderer gleichmäßig; bei einer Änderung auch `bake_params_diff.py alt.lighting neu.lighting` | Ausgabe `bake_params_diff.py` |
| Ansicht in Augenhöhe im Editor, Ordner aufgeräumt | Bildbeleg und Ordnerliste |
