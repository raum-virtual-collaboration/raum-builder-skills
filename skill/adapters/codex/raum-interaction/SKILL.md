---
name: raum-interaction
description: "Use when adding or changing interactive elements with Creator SDK components on a RAUM location, scene or model: buttons, doors, trigger displays, grabbing, snap zones, moving model parts, counters, score, rankings, teams, rounds, feedback, shared state, late join, bot bodies and 3D UI (Button, Tür, Greifen, Snap, Zustand, Multiplayer, interaktiv). Not for: placing spawners or audio zones -> raum-location-setup; models, textures, light -> raum-model; checking -> raum-verify; building or uploading bundles -> raum-build. Call raum first when the bundle type is unclear."
---

> Codex adapter. Markdown-Links unten sind relativ zu dieser SKILL.md; die Skill-Wurzel (Ordner `skill/`) ist `../../..` von hier. Befehle benutzen `${RAUM_SKILL_ROOT}` und laufen im Projektordner, nie relativ zu dieser SKILL.md. Vor dem ersten Befehl (und in jedem neuen Shell-Aufruf) setzen, mit dem **absoluten** Pfad des Ordners dieser SKILL.md:
>
> `export RAUM_SKILL_ROOT="$(cd "<absoluter Ordner dieser SKILL.md>/../../.." && pwd)"`

# RAUM Segment: Interaktion (SDK-Bausteine)

**Gate-First** (erst prüfen, dann melden)**:** Bevor du fertig meldest: Abschluss-Gate unten ausführen und die Ausgabe zitieren; ohne Ausgabe ist die Aufgabe nicht fertig. Die Prüfskripte enden mit Exit 0 = bestanden, 1 = Fehler (beheben, neu laufen lassen), 2 = Eingabedatei unbrauchbar, 3 = zu prüfen (der Nutzer entscheidet).

## Wann dieses Segment

Für interaktive Elemente an einer Location, Szene oder einem Model: Buttons, Türen, Greifen, Snap-Zonen, bewegliche Teile, Zähler, Punkte und Wertung, Rückmeldung (Ton, Licht), geteilter Zustand für mehrere Personen, Bot-Körper. Du baust sie ausschließlich aus den SDK-Komponenten des Creator SDK, ohne eigene Scripts. Nicht hier: Platzhalter, Audio- und Voice-Zonen (`raum-location-setup`), Modell, Textur, Licht (`raum-model`), Prüfen (`raum-verify`), Build und Upload (`raum-build`).

## Modus bestimmen

`RAUM_MODE.md` im Projekt-Root lesen: Bundle-Typ (Location, Szene, Model oder Symbol) und Zielplattformen. Fehlt die Datei, zuerst `raum` ausführen. Die Interaktion lebt bei einer Location oder Szene in der Szene (Zonen, Wege, Stationen), bei einem Model im Prefab (Scharniere, Griffe, Bedienflächen). Fehlt dir ein Baustein, suche zuerst in [sdk-reference-index.sdk.md](../../../skills/locations/setup/reference/sdk-reference-index.sdk.md) und in den Rezepten, bevor du einen Weg außerhalb des SDK erwägst; geht es nur außerhalb, melde die Lücke dem Auftraggeber.

## Pflicht-Lesen je Modus

Immer zuerst: [interaction-principles.md](../../../skills/interactive-assets/interactions/reference/interaction-principles.md) (Funktion statt Setter, beide Peers, Späteinsteiger, Reset) und danach genau einen Einstieg:

| Auftrag | Einstieg |
|---|---|
| Erstes interaktives Objekt, Neuling im SDK | [erstes-interaktives-objekt.sdk.md](../../../skills/interactive-assets/interactions/reference/erstes-interaktives-objekt.sdk.md) |
| Ziel bekannt („ich will …"), Baustein gesucht | [absicht-zu-baustein.sdk.md](../../../skills/interactive-assets/interactions/reference/absicht-zu-baustein.sdk.md) |
| Baustein gewählt, Einstellung und Verdrahtung nachschlagen | [anwendungsfaelle.sdk.md](../../../skills/interactive-assets/interactions/reference/anwendungsfaelle.sdk.md) |
| Fertige Verdrahtung als Ausgangspunkt (Steuerung, Abläufe, Quiz, Punkte, Ton und Anzeige) | [Rezepte-Index](../../../skills/interactive-assets/interactions/reference/rezepte/index.sdk.md) |
| Mehrere Bausteine zusammen (Rechnen, Wertung, Rangliste, Team, Runden) | [combining-blocks.sdk.md](../../../skills/locations/setup/reference/combining-blocks.sdk.md) |
| Eigener Bot als Körper einer Bot Conversation | [bot-body-praxis.sdk.md](../../../skills/interactive-assets/interactions/reference/bot-body-praxis.sdk.md) |
| Mehrbenutzer, Auswahl, Phasen, Late Join | [README, Zustand und Momente](../../../sdk/README.md#state-and-moments), [README, Späteinsteiger](../../../sdk/README.md#late-joiners), [testing-and-delivery.sdk.md](../../../skills/shared/delivery/reference/testing-and-delivery.sdk.md) |
| Bedienelemente, Panels, Anzeigen in 3D | [ui-design-baseline.md](../../../skills/shared/core/reference/ui-design-baseline.md) (Maße, Material, Zustände, Abnahme-Checkliste) |

Ein Rezept ist eine Vorlage für die Verdrahtung, kein Plan für deine Szene: Aussehen und Aufbau kommen aus deinem Auftrag.

## Bei Bedarf

| Thema | Datei |
|---|---|
| Alle Komponenten im Überblick, was wo funktioniert | [README, Komponenten](../../../sdk/README.md#component-index), [README, was wo funktioniert](../../../sdk/README.md#what-works-where) |
| Tür, Lift, Button-Events, Unter-Interactables im platzierten Model | [interaction-components.sdk.md](../../../skills/interactive-assets/interactions/reference/interaction-components.sdk.md) |
| Ein Objekt als AssetBundle bauen | [object-assetbundle.sdk.md](../../../skills/locations/setup/reference/object-assetbundle.sdk.md) |
| Rezepte nach Thema: Steuerung, Abläufe | [steuerung.sdk.md](../../../skills/interactive-assets/interactions/reference/rezepte/steuerung.sdk.md), [ablaeufe.sdk.md](../../../skills/interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md) |
| Rezepte nach Thema: Quiz, Punkte, Teams, Ton und Anzeige | [quiz-und-abfragen.sdk.md](../../../skills/interactive-assets/interactions/reference/rezepte/quiz-und-abfragen.sdk.md), [punkte-und-teams.sdk.md](../../../skills/interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md), [raum-ton-anzeige.sdk.md](../../../skills/interactive-assets/interactions/reference/rezepte/raum-ton-anzeige.sdk.md) |
| Rezepte im SDK-Projekt: Treffer, Wert, Rangliste, Persistenz, Teleport, Snap | [recipes-hits.sdk.md](../../../skills/locations/setup/reference/recipes-hits.sdk.md), [recipes-formula-ranking-feedback.sdk.md](../../../skills/locations/setup/reference/recipes-formula-ranking-feedback.sdk.md), [recipes-per-person.sdk.md](../../../skills/locations/setup/reference/recipes-per-person.sdk.md), [recipes-wiring-scoring.sdk.md](../../../skills/locations/setup/reference/recipes-wiring-scoring.sdk.md), [recipes-persistence-teleport-snap-tags.sdk.md](../../../skills/locations/setup/reference/recipes-persistence-teleport-snap-tags.sdk.md) |
| Komponenten für Erlebnisse (Türen, Lifte, sprechende Figuren, Operator-Bereiche) | [components-experience.sdk.md](../../../skills/locations/setup/reference/components-experience.sdk.md) |
| Buttons, Text, Schatten und Licht an interaktiven Objekten | [content-guide.sdk.md](../../../skills/shared/core/reference/content-guide.sdk.md), [content-guide.md](../../../skills/shared/core/reference/content-guide.md) |
| Grenzen, Unity-Bordmittel, wenn ein Baustein fehlt | [limits.sdk.md](../../../skills/locations/setup/reference/limits.sdk.md) |
| Beispielszene des SDK (Funktionsnachweis, keine Gestaltungsvorlage) | [sdk-beispielszene.sdk.md](../../../skills/locations/setup/reference/sdk-beispielszene.sdk.md) |
| Es passiert nichts | [fehlersuche.sdk.md](../../../skills/shared/delivery/reference/fehlersuche.sdk.md) |
| Bedienung von RAUM (Upload-Dialog, Workspace, Test mit zwei Geräten) | [RAUM Help Center](../../../skills/shared/core/reference/raum-help-center.md) |

## Abschluss-Gate

Teste die Interaktion so, wie [testing-and-delivery.sdk.md](../../../skills/shared/delivery/reference/testing-and-delivery.sdk.md) es beschreibt (Test-Workspace, zwei Geräte bei Mehrbenutzer), arbeite [fehlersuche.sdk.md](../../../skills/shared/delivery/reference/fehlersuche.sdk.md) ab und zitiere die Ausgaben. Das ist die Editor-Prüfung (SDK Doctor ohne Fehler, Mindestteile je Typ; [abnahme-vor-upload.sdk.md](../../../skills/shared/delivery/reference/abnahme-vor-upload.sdk.md), Punkte 1 und 5). Die vollständige Abnahme läuft erst nach dem Export der Bundles (`raum-verify`, nach `raum-build`).

Optional, nur mit installierter Unity-Bridge: `collider_audit.json` entsteht mit dem Methodenrumpf in [unity-audit-snippets.sdk.md](../../../skills/locations/setup/reference/unity-audit-snippets.sdk.md) aus der gespeicherten Szene. Ohne Bridge entfällt das Skript; die Abnahme hängt nicht daran, belege die Zeile dann mit der Collider-Ansicht im Editor und einem Bild.

```bash
python3 ${RAUM_SKILL_ROOT}/skills/locations/setup/scripts/collider_audit_check.py collider_audit.json --logs <Logs>
```

| Prüfpunkt | Beleg |
|---|---|
| Jede Interaktion nur aus SDK-Komponenten, SDK Doctor mit `errors == 0` | Ausgabe SDK Doctor |
| Jede Bedienung ausgelöst und die Wirkung beobachtet (auch Reset und Späteinsteiger) | Testprotokoll je Baustein |
| Interaktive Teile erreichbar, keine unsichtbaren Blocker | Ausgabe `collider_audit_check.py` (mit Bridge) oder Collider-Ansicht im Editor mit Bild |
| 3D-UI nach der Abnahme-Checkliste von [ui-design-baseline.md](../../../skills/shared/core/reference/ui-design-baseline.md) | Checkliste mit Befund je Punkt |
| Genau ein Bundle-Typ je Definition | Zeile aus dem Editor (`bundle_type_check.py` prüft das nach dem Export) |
