---
name: raum-location-setup
description: "Use when setting up a RAUM location or scene in the Creator SDK project after its model: spawn point, floor and colliders, audio and voice zones, teleport targets, snap zones and the placement of the RAUM tools at their heights and distances (Location einrichten, Spawner, Voice-Zone, Audio, Teleportziel, Collider, Setup). Locations and scenes only. Not for: modelling, textures, light -> raum-model; buttons, doors, state -> raum-interaction; checking -> raum-verify; building or uploading bundles -> raum-build. Call raum first when the bundle type is unclear."
---

> Codex adapter. Markdown-Links unten sind relativ zu dieser SKILL.md; die Skill-Wurzel (Ordner `skill/`) ist `../../..` von hier. Befehle benutzen `${RAUM_SKILL_ROOT}` und laufen im Projektordner, nie relativ zu dieser SKILL.md. Vor dem ersten Befehl (und in jedem neuen Shell-Aufruf) setzen, mit dem **absoluten** Pfad des Ordners dieser SKILL.md:
>
> `export RAUM_SKILL_ROOT="$(cd "<absoluter Ordner dieser SKILL.md>/../../.." && pwd)"`

# RAUM Segment: Location einrichten (SDK-Mindestteile, Tools, Zonen)

**Gate-First** (erst prüfen, dann melden)**:** Bevor du fertig meldest: Abschluss-Gate unten ausführen und die Ausgabe zitieren; ohne Ausgabe ist die Aufgabe nicht fertig. Die Prüfskripte enden mit Exit 0 = bestanden, 1 = Fehler (beheben, neu laufen lassen), 2 = Eingabedatei unbrauchbar, 3 = zu prüfen (der Nutzer entscheidet).

## Wann dieses Segment

Für das Einrichten einer Location oder Szene im Creator-SDK-Projekt, nachdem das Modell steht: Spawnpunkt, begehbarer Boden mit Collider, Voice- und Audio-Zonen, Teleportziele, Snap-Zonen und die Platzhalter für RAUM-Tools. Du baust das Nötige, damit die Location in RAUM funktioniert und bedienbar ist. Welche und wie viele Tools du platzierst, entscheidet dein Auftrag; du musst keine Tools platzieren, die nicht gebraucht werden. Nicht hier: Modell, Textur, Licht (`raum-model`), Buttons, Türen, Zustand (`raum-interaction`), Prüfen (`raum-verify`), Build und Upload (`raum-build`).

## Modus bestimmen

`RAUM_MODE.md` im Projekt-Root lesen: Bundle-Typ (Location, Szene oder Location Add-on) und Zielplattformen. Fehlt die Datei, zuerst `raum` ausführen. Das Segment gilt nur für Locations und Szenen; für ein einzelnes Model oder Symbol gibt es nichts einzurichten. Ist der Bundle-Typ unklar, kläre ihn mit dem Auftraggeber, bevor du Zonen baust, denn ein Bundle hat genau einen Typ.

## Mindestteile einer Location im SDK-Weg

Die Szene einer Location braucht diese Teile (Ablauf: [Quick start](../../../sdk/README.md#quick-start), Befund-Codes: README `#check-findings`):

- **Keine Main Camera und kein EventSystem** in der Szene; RAUM bringt beides mit, ein zweites EventSystem stört Zeigen und Klicken (Check `camera-in-location`, `event-system-in-location`).
- **Ein `Spawner_SpawnPoint` auf einem Boden mit Collider** (Check `no-spawn-point`, `spawn-no-floor`).
- **Eine Voice Zone** über der ganzen begehbaren Fläche, *Priority* Low (Check `no-voice-zone`).
- **Jedes Werkzeug-Panel (`Spawner_ToolSpawner`) mit eigener Id**, keine Id doppelt (Check `tool-selector-no-id`, `tool-selector-duplicate-id`; beide sind Fehler).

Ein Location Add-on bringt nur seine eigenen Teile mit (Spawnpunkt und Voice Zone gehören der vorhandenen Location).

## Pflicht-Lesen je Modus

| Auftrag | Lies |
|---|---|
| Location oder Szene einrichten | [placeholders-and-zones.sdk.md](../../../skills/locations/setup/reference/placeholders-and-zones.sdk.md) (Platzhalter, Host-Collider, Audio und Voice im SDK), [location-requirements.md](../../../skills/locations/architecture/reference/location-requirements.md) (Mindestumfang, Grenzen), [setup-checklist.sdk.md](../../../skills/locations/setup/reference/setup-checklist.sdk.md) |
| Spawnpunkt, Boden, Collider prüfen | [unity-audit-snippets.sdk.md](../../../skills/locations/setup/reference/unity-audit-snippets.sdk.md), [placeholders-and-zones.sdk.md](../../../skills/locations/setup/reference/placeholders-and-zones.sdk.md) |
| Voice- und Audio-Zonen | [audio-voice-zones.sdk.md](../../../skills/locations/setup/reference/audio-voice-zones.sdk.md), [audio-voice-zones.md](../../../skills/locations/setup/reference/audio-voice-zones.md) |
| RAUM-Tools platzieren | [tool-placement-and-behavior-rules.md](../../../skills/locations/setup/reference/tool-placement-and-behavior-rules.md) (Höhen, Abstände, Ausrichtung), [tool-placement-and-behavior-rules.sdk.md](../../../skills/locations/setup/reference/tool-placement-and-behavior-rules.sdk.md) (Bauteil im SDK), [placement-decision-rules.md](../../../skills/locations/setup/reference/placement-decision-rules.md) |
| Teleportziele, Snap-Zonen, Tags | [recipes-persistence-teleport-snap-tags.sdk.md](../../../skills/locations/setup/reference/recipes-persistence-teleport-snap-tags.sdk.md) |

Die verbindlichen Höhen der RAUM-Tools über dem Boden (Wand-Spawner, Boden-Spawner, Toolbox und weitere) stehen in [tool-placement-and-behavior-rules.md](../../../skills/locations/setup/reference/tool-placement-and-behavior-rules.md) unter „Maße“. Platzhalter und Tools verschiebst und drehst du nur (Position und Y-Rotation); du benennst sie nicht um, dupliziest sie nicht und skalierst sie nicht.

## Bei Bedarf

| Thema | Datei |
|---|---|
| Welche SDK-Datei trägt welches Thema | [sdk-reference-index.sdk.md](../../../skills/locations/setup/reference/sdk-reference-index.sdk.md) |
| Bausteine kombinieren, Geltungsbereich, Prefabs und Varianten | [combining-blocks.sdk.md](../../../skills/locations/setup/reference/combining-blocks.sdk.md) |
| Komponenten für Türen, Lifte, Operator-Bereiche | [components-experience.sdk.md](../../../skills/locations/setup/reference/components-experience.sdk.md) |
| Zustände, Türen und Sprachzonen, Audio, Glas und Wasser | [tool-placement-and-behavior-rules.md](../../../skills/locations/setup/reference/tool-placement-and-behavior-rules.md) (Abschnitt „Wie Dinge funktionieren müssen“) |
| Entscheidungsregeln zur Platzierung (Orientierung, Abstand, Toolprofile) | [placement-decision-rules.md](../../../skills/locations/setup/reference/placement-decision-rules.md) |
| Editor-Prüfungen der Szene (Zählungen, Zonen, Collider) | [editor-audit-snippets.sdk.md](../../../skills/locations/setup/reference/editor-audit-snippets.sdk.md), [unity-audit-snippets.sdk.md](../../../skills/locations/setup/reference/unity-audit-snippets.sdk.md) |
| Begehung und Schritt-/Teleportgrenzen, Treppenmaße | [dimensions.md](../../../skills/locations/architecture/reference/dimensions.md) |
| Grenzen der Bausteine, Unity-Bordmittel | [limits.sdk.md](../../../skills/locations/setup/reference/limits.sdk.md) |
| SDK-Stand prüfen, Fähigkeit im SDK suchen | [sdk-doctor.sdk.md](../../../skills/locations/setup/reference/sdk-doctor.sdk.md), [sdk-working-rules.sdk.md](../../../skills/locations/setup/reference/sdk-working-rules.sdk.md) |
| Beispielszene des SDK als Funktionsnachweis (keine Vorlage für deinen Look) | [sdk-beispielszene.sdk.md](../../../skills/locations/setup/reference/sdk-beispielszene.sdk.md) |
| Fehlersuche, wenn nichts reagiert | [fehlersuche.sdk.md](../../../skills/shared/delivery/reference/fehlersuche.sdk.md) |
| Bedienung von RAUM (Upload-Dialog, Menüs, Workspace) | [RAUM Help Center](../../../skills/shared/core/reference/raum-help-center.md) |

## Abschluss-Gate

Führe die Editor-Prüfung aus und zitiere die Ausgaben: SDK Doctor ohne Fehler und die Mindestteile je Typ aus [abnahme-vor-upload.sdk.md](../../../skills/shared/delivery/reference/abnahme-vor-upload.sdk.md) (Punkte 1 und 5). Die vollständige Abnahme läuft erst nach dem Export der Bundles (`raum-verify`, nach `raum-build`).

Optional, nur mit installierter Unity-Bridge: `collider_audit.json` und `walkthrough.json` entstehen mit den Methodenrümpfen in [unity-audit-snippets.sdk.md](../../../skills/locations/setup/reference/unity-audit-snippets.sdk.md) aus der gespeicherten Szene und werden so geprüft. Ohne Bridge entfallen die beiden Skripte; die Abnahme hängt nicht daran, die Zeilen der Tabelle belegst du dann mit Editor-Ausgaben und Bildern (Scene Audit, Voice Check, Sound Check, Begehung im Editor).

```bash
python3 ${RAUM_SKILL_ROOT}/skills/locations/setup/scripts/collider_audit_check.py collider_audit.json --logs <Logs>
python3 ${RAUM_SKILL_ROOT}/skills/locations/architecture/scripts/walkthrough_check.py walkthrough.json --logs <Logs>
```

| Prüfpunkt | Beleg |
|---|---|
| Keine Main Camera, kein EventSystem; jedes Werkzeug-Panel mit eindeutiger Id | Ausgabedatei von `SdkCheck` ohne `camera-in-location`, `event-system-in-location`, `tool-selector-no-id`, `tool-selector-duplicate-id` |
| Spawnpunkt vorhanden, auf begehbarem Boden; alle Räume und Teleportziele erreichbar, keine Absturzkante ohne Barriere | Ausgabe `walkthrough_check.py` (mit Bridge) oder Begehung im Editor mit Bild |
| Boden mit Collider, keine unsichtbaren Blocker, keine Trigger auf der Default-Ebene | Ausgabe `collider_audit_check.py` (mit Bridge) oder Collider-Ansicht im Editor mit Bild |
| Voice-Zone und Audio-Zone vorhanden, Türen und Räume sauber getrennt | Ausgabe von Voice Check und Sound Check im Editor |
| Snap-Zonen und Teleport-Platzhalter vollständig gezählt | Ausgabe des Editor-Audits |
| Tools stehen nach Höhen und Abständen aus „Maße“, nur Position und Y-Rotation geändert | Auszug der Transformwerte der Platzhalter |
| Genau ein Bundle-Typ je Definition | Zeile aus dem Editor (`bundle_type_check.py` prüft das nach dem Export) |
