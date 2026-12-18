# Abnahme vor dem Upload

- **Wofür:** Die kurze Abnahme, die vor jedem Upload eines AssetBundles läuft: fünf Prüfpunkte, je mit Handgriff und erwartetem Ergebnis.
- **Wer liest das:** Alle, die eine Location, ein Location Add-on, eine Display Scene, ein Model oder Symbol im Creator-SDK-Projekt liefern, am Ende des Auftrags.

Die Abnahme gilt als bestanden, wenn alle fünf Punkte ihr erwartetes Ergebnis haben. Fehlt eines, ist es keine Lieferung: beheben und die Punkte ab dem betroffenen noch einmal prüfen. Der Beleg ist je Punkt die Ausgabedatei oder die Zeile im Bericht, kein Bauchgefühl.

**Reihenfolge:** Die Punkte 1 und 5 prüfen den Inhalt und laufen **vor dem Build**. Die Punkte 2, 3 und 4 setzen die gebauten Bundles voraus und laufen **nach dem Build**. Das Versions-Gate (Punkt 4) prüft zusätzlich vor dem Build, dass die Versionsnummer neu ist; nach dem Build prüft es den Lieferordner.

## Vorbereitung

- **Unity-Version:** genau die Unity-Version, die die SDK-README des verwendeten SDK-Stands nennt, nicht eine neuere und keine andere Patch-Version ([build-practice.sdk.md](../../../locations/setup/reference/build-practice.sdk.md)).
- **Editor und Batch:** Ein Batch-Lauf (Check, Build) läuft nie parallel zu einem offenen Editor desselben Projekts ([sdk-doctor.sdk.md](../../../locations/setup/reference/sdk-doctor.sdk.md)). Szene vorher speichern.
- **XR-Setup des Projekts:** OpenXR und XR Plug-in Management sind je Plattform eingerichtet; sonst fehlen den Bundles die VR-Shader-Varianten, und der SDK Doctor meldet `xr-setup-missing` (Fehler, README `#check-findings`). Bedingungen und Abhilfe: [build-practice.sdk.md](../../../locations/setup/reference/build-practice.sdk.md#xr-setup-je-plattform).

## Die fünf Prüfpunkte

| Nr. | Wann | Prüfpunkt | Handgriff oder Befehl | Erwartet | Quelle |
|---|---|---|---|---|---|
| 1 | vor dem Build | SDK Doctor | `RAUM -> Building Blocks -> Check`, im Batch `Raum.Sdk.Editor.SdkCheck.RunBatch` mit `-raumCheckOutput "$LOGS/sdk_check.txt"` | `errors = 0` (auch `xr-setup-missing`); jede Warnung behoben oder begründet erlaubt | [sdk-doctor.sdk.md](../../../locations/setup/reference/sdk-doctor.sdk.md), [testing-and-delivery.sdk.md](testing-and-delivery.sdk.md) |
| 2 | nach dem Build | Ein Bundle = ein Typ | Upload-Liste mit Typ je Bundle: `python3 {{SKILL_ROOT}}/skills/shared/delivery/scripts/bundle_type_check.py` | Jede Definition trägt genau einen Typ (Location, Location Add-on, Display Scene, Model, Symbol); keine kombinierte Experience | [Bundle-Typ](../../../locations/setup/reference/object-assetbundle.sdk.md#bundle-typ) |
| 3 | nach dem Build | Plattformen gebaut | Build mit `addPlatformToFilename` und `useAssetBundleExtension` für alle Plattformen aus `RAUM_MODE.md`; Ordner und Namen mit `python3 {{SKILL_ROOT}}/skills/shared/delivery/scripts/delivery_layout_check.py` prüfen | Je Plattform eine `.assetbundle`-Datei im Upload-Ordner, Namen und Ordner stimmen; Pflicht sind Android (Quest) und Windows (Pixel Stream), bei einem WIP oder MVP genügt eine Plattform | [testing-and-delivery.sdk.md](testing-and-delivery.sdk.md), [build-practice.sdk.md](../../../locations/setup/reference/build-practice.sdk.md) |
| 4 | vor und nach dem Build | Versions-Gate | `python3 {{SKILL_ROOT}}/skills/shared/delivery/scripts/version_gate.py --version "$V" --scene "$SCENE" --definition "$DEFINITION" --bundle-name "$B" --upload "Upload/$LOC/$V" --logs "$LOGS" --public` | Exit 0; Szene, Definition, `bundleName` und Lieferordner tragen dieselbe Version, und sie wurde noch nie geliefert | [version_gate.py](../scripts/version_gate.py) |
| 5 | vor dem Build | Mindestteile je Typ | siehe unten | alle Teile des Typs vorhanden | siehe unten |

## Punkt 5: Mindestteile je Typ

**Location**

| Teil | Prüfung | Quelle |
|---|---|---|
| Spawnpunkt | Mindestens ein `Spawner_SpawnPoint`, auf der Lauffläche; ohne ihn meldet der Check `no-spawn-point` | [unity-audit-snippets.sdk.md](../../../locations/setup/reference/unity-audit-snippets.sdk.md), README `#check-findings` |
| Boden mit Collider | Ebener Boden mit festem Collider; Strahlprobe von 1,2 m über dem Spawnpunkt trifft ihn (Check: `spawn-no-floor`, Trigger-Zonen zählen nicht als Boden) | [unity-audit-snippets.sdk.md](../../../locations/setup/reference/unity-audit-snippets.sdk.md), README `#check-findings` |
| Keine Kamera, kein EventSystem | Die Location-Szene enthält keine aktive Kamera (die *Main Camera* einer neuen Szene löschen) und kein aktives EventSystem; RAUM bringt beides mit. Check: `camera-in-location`, `event-system-in-location` (Kameras, die in eine Render Texture zeichnen, zählen nicht) | README `#check-findings`, [Quick start](../../../../sdk/README.md#quick-start) |
| Voice-Zone | Eine Voice Zone deckt den begehbaren Bereich ab (`RAUM -> Voice Check`); ohne sie meldet der Check `no-voice-zone` | [audio-voice-zones.sdk.md](../../../locations/setup/reference/audio-voice-zones.sdk.md) |
| Audio-Zone | Töne über Sound Group und Sound Zone; `RAUM -> Sound Check` ohne Lücke | [audio-voice-zones.sdk.md](../../../locations/setup/reference/audio-voice-zones.sdk.md) |
| Id des Werkzeug-Panels | Jedes Werkzeug-Panel (`Spawner_ToolSpawner`) hat eine Id, und keine Id kommt zweimal vor; Fehler `tool-selector-no-id` und `tool-selector-duplicate-id` im Check (Abhilfe dort: *Use name* beziehungsweise *Make unique*) | [placeholders-and-zones.sdk.md](../../../locations/setup/reference/placeholders-and-zones.sdk.md), README `#check-findings` |
| Lightmap | Licht gebacken, Light Probe Group und Reflection Probe vorhanden, Szene nach dem Backen gespeichert; Lightmap 2048 px als Standard, 4096 px nur mit Begründung, wo 2048 nicht reicht | [licht-und-material.sdk.md](../../../locations/lookdev/reference/licht-und-material.sdk.md), [model-scene-rules.md](../../core/reference/model-scene-rules.md) |

**Location Add-on:** nur die Teile prüfen, die das Add-on selbst mitbringt; Spawnpunkt, Wasser, Himmel und Sonne gehören der vorhandenen Location (die Warnung `no-spawn-point` ist dann gewollt). Collider, Maße, Dreiecke, Materialien und Lightmap wie bei Model oder Location, je nach Inhalt.

**Display Scene:** 8,3 × 8,3 m, ein Root-Objekt bei 0, 0, 0 ohne Rotation, keine RAUM-Werkzeuge (Spawner, Grabbable Spawner), Licht gebacken oder emissiv ([model-scene-rules.sdk.md](../../core/reference/model-scene-rules.sdk.md#7-display-scene)).

**Model:** Collider vorhanden und passend zur Form; Maße in Metern im richtigen Maßstab; Dreiecke, Materialien und Texturgrößen im Budget ([model-scene-rules.sdk.md](../../core/reference/model-scene-rules.sdk.md), [model-scene-rules.md](../../core/reference/model-scene-rules.md)).

**Symbol:** Größe und Format nach den Anforderungen an ein Symbol ([Help Center, Symbol](../../core/reference/raum-help-center.md#hc-08-asset-preparation-symbol-requirements)).

## Vor dem Upload zusätzlich

- **Aus Augenhöhe ansehen:** Die Vorschau in der Szene aus der Position stehender Personen ansehen, nicht nur aus der Editor-Kamera ([model-scene-rules.sdk.md](../../core/reference/model-scene-rules.sdk.md)).
- **Bundle nach dem Export öffnen:** Jedes Bundle je Plattform im Editor öffnen und prüfen, dass es die erwartete Szene enthält; Größe und Datum je Bundle notieren ([content.md](../content.md)).
- **Abnahme in RAUM:** Das hochgeladene Bundle in einem Test-Workspace auf dem Zielgerät öffnen ([testing-and-delivery.sdk.md](testing-and-delivery.sdk.md)).
