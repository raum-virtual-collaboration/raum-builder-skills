---
name: raum-verify
description: "Use when checking a Location, Display Scene, Model or Symbol in the editor and before the upload (prüfen, abnehmen, kontrollieren, Abnahme, vor dem Upload, review, audit): the editor check before the export, then the five-point acceptance of the exported bundles before the upload, plus the asset check for flipped faces, Z-fighting and the triangle budget, each with evidence. Produces evidence; it does not repair or build. Not for: fixing models or light -> raum-model; setup -> raum-location-setup; interaction -> raum-interaction; building or uploading bundles -> raum-build; unclear requests -> raum."
---

> Codex adapter. Markdown-Links unten sind relativ zu dieser SKILL.md; die Skill-Wurzel (Ordner `skill/`) ist `../../..` von hier. Befehle benutzen `${RAUM_SKILL_ROOT}` und laufen im Projektordner, nie relativ zu dieser SKILL.md. Vor dem ersten Befehl (und in jedem neuen Shell-Aufruf) setzen, mit dem **absoluten** Pfad des Ordners dieser SKILL.md:
>
> `export RAUM_SKILL_ROOT="$(cd "<absoluter Ordner dieser SKILL.md>/../../.." && pwd)"`

# RAUM Segment: Abnahme vor dem Upload

**Gate-First** (erst prüfen, dann melden)**:** Bevor du fertig meldest: Abschluss-Gate unten ausführen und die Ausgabe zitieren; ohne Ausgabe ist die Aufgabe nicht fertig. Die Prüfskripte enden mit Exit 0 = bestanden, 1 = Fehler (beheben, neu laufen lassen), 2 = Eingabedatei unbrauchbar, 3 = zu prüfen (der Nutzer entscheidet).

## Wann dieses Segment

Bei jedem Auftrag „prüfen“, „abnehmen“ oder „ist das fertig?“ und vor jedem Upload: die Abnahme vor dem Upload plus die Prüfung der Modelle (umgedrehte Faces, Z-Fighting, Dreiecks-Budget). Das Segment liefert Belege am Artefakt; es repariert und baut nicht. Fehler gehen zurück an `raum-model` oder `raum-location-setup`, der Bundle-Build ist `raum-build`.

Zwei Zeitpunkte in der Reihenfolge der Lieferung (bauen und im Editor prüfen, SDK Doctor, Bundles exportieren, Abnahme, Upload):

- **Editor-Prüfung, vor dem Export:** SDK Doctor (Abnahme Punkt 1), Mindestteile des Typs (Punkt 5) und die Asset-Prüfung (Teil 2). Sie braucht keine Bundles.
- **Abnahme, nach dem Export und vor dem Upload:** alle fünf Punkte, Punkte 2 bis 4 an den exportierten Bundles. Wurde nichts exportiert, stehen Punkte 2 bis 4 als offen im Bericht, nie als bestanden.

## Modus bestimmen

`RAUM_MODE.md` im Projekt-Root lesen: `Typ`, `Plattformen`, `Logs`. Fehlt die Datei, zuerst `raum` ausführen (Abschnitt „Modus bestimmen“). Der Typ entscheidet, welche Mindestteile Punkt 5 der Abnahme prüft: Location, Location Add-on, Display Scene, Model oder Symbol. Der Beleg je Punkt ist eine Ausgabedatei oder eine Berichtszeile, kein Haken ohne Datei.

## Pflicht-Lesen je Modus

- Alle Typen: [Abnahme vor dem Upload](../../../skills/shared/delivery/reference/abnahme-vor-upload.sdk.md), die fünf Prüfpunkte mit Handgriff und erwartetem Ergebnis.
- Modelle und Szenen: [Modell- und Szenenregeln](../../../skills/shared/core/reference/model-scene-rules.md) und [Leistungsbudget](../../../skills/shared/core/reference/model-scene-rules.sdk.md#quest-budget) (Dreiecke, Texturen, Lightmap).
- Asset-Prüfung: [Asset-QA erzeugter Assets](../../../skills/locations/architecture/reference/model-qa-snippets.md#asset-qa-erzeugter-assets) (Messung in Blender oder Maya, Format der Messdatei).

## Bei Bedarf

- SDK Doctor und Befunde im Editor: [SDK Doctor](../../../skills/locations/setup/reference/sdk-doctor.sdk.md).
- Mindestteile einer Location im Editor messen (Spawnpunkt, Boden-Collider, Zonen): [Audit-Snippets für Unity](../../../skills/locations/setup/reference/unity-audit-snippets.sdk.md).
- Messwerte für Platzierung, Reichweite und Größen: [Avatar-Maße](../../../skills/shared/core/reference/avatar-standard.md).
- Nichts passiert oder ein Befund ist unklar: [Fehlersuche](../../../skills/shared/delivery/reference/fehlersuche.sdk.md).
- Die Bedienung der App beim Upload (Anforderungen an Symbole, Modelle, Szenen): [RAUM Help Center](../../../skills/shared/core/reference/raum-help-center.md#hc-08-asset-preparation-symbol-requirements).

## Abschluss-Gate

Zwei Teile: die Abnahme (fünf Punkte, Spalte „Wann“ nennt den Zeitpunkt) und die Asset-Prüfung je Modell (vor dem Export).

**Teil 1: Abnahme vor dem Upload.** Die fünf Punkte stehen mit Befehl und Erwartung in [Abnahme vor dem Upload](../../../skills/shared/delivery/reference/abnahme-vor-upload.sdk.md); jeder Punkt braucht seinen Beleg:

| Nr | Prüfpunkt | Wann | Beleg |
|---|---|---|---|
| 1 | SDK Doctor ohne Fehler (`errors = 0`) | Editor, vor dem Export | Bericht `sdk_check.txt` im Logs-Ordner |
| 2 | Ein Bundle = ein Typ | nach dem Export | Ausgabe von `bundle_type_check.py` |
| 3 | Alle Plattformen aus `RAUM_MODE.md` gebaut, Namen und Ordner stimmen | nach dem Export | Ausgabe von `delivery_layout_check.py` |
| 4 | Versions-Gate | nach dem Export | Ausgabe von `version_gate.py --public` |
| 5 | Mindestteile des Typs vorhanden | Editor, vor dem Export | je Teil Messung oder Zeile aus dem Editor |

**Teil 2: Asset-Prüfung** für jedes selbst gebaute oder generierte Modell (Blender, Maya, per Generator), bevor es in die Szene kommt. Zuerst die Messdatei `asset.json` mit dem Snippet aus [Asset-QA erzeugter Assets](../../../skills/locations/architecture/reference/model-qa-snippets.md#asset-qa-erzeugter-assets) schreiben, dann auswerten:

```bash
# Windows: py -3 statt python3
mode() { sed -n "s/^$1: *//p" RAUM_MODE.md | head -1; }
LOGS=$(mode Logs); TRIS=<Dreiecks-Budget für dieses Asset>
python3 ${RAUM_SKILL_ROOT}/skills/locations/architecture/scripts/mesh_qa.py asset asset.json --tris-max "$TRIS" --logs "$LOGS"
```

| Nr | Prüfung | Erwartung |
|---|---|---|
| A1 | Umgedrehte Faces | `flippedFaces = 0` je Objekt; sonst FAIL mit Objektname und Zahl: Normalen neu berechnen |
| A2 | Z-Fighting | `overlappingFaces = 0` je Objekt (koplanare Flächen übereinander); sonst FAIL: Flächen zusammenführen oder mindestens 10 mm Abstand |
| A3 | Dreiecks-Budget | Summe unter `--tris-max`; sonst FAIL. Richtwert für die ganze Ansicht: unter 75.000 üblich, 1.000.000 Obergrenze ([Leistungsbudget](../../../skills/shared/core/reference/model-scene-rules.sdk.md#quest-budget)). Ohne `--tris-max` nur eine REVIEW-Zeile, nie ein Beleg |
| A4 | Offene Kanten, Non-Manifold | `nonManifold` und `openEdges` sind REVIEW: gewollt (offene Fläche) oder beheben |

Exit 0 = PASS, 1 = FAIL, 2 = Messdatei unbrauchbar, 3 = REVIEW. Das Skript schreibt den Bericht nach `$LOGS/mesh_qa_asset.txt`. Die Messung selbst läuft in Blender oder Maya und ist als nicht im Host getestet markiert: ist sie nicht möglich, die Lücke im Bericht nennen.

Die Editor-Prüfung ist bestanden, wenn Punkt 1, Punkt 5 und A1 bis A3 ihren Beleg haben. Die Abnahme ist bestanden, wenn zusätzlich die Punkte 2 bis 4 an den exportierten Bundles ihren Beleg haben. Lieferstatus getrennt angeben: geprüft und offen; nie „bestanden“ ohne Beleg.
