---
name: raum
description: "Entry point and master router for building RAUM content with the Creator SDK. Use when the user wants to build, check or upload a Location, a Location Add-on, a Display Scene, a Model or a Symbol as an AssetBundle for all platforms, Android and Windows required (Welt, Location, Szene, Modell, Symbol, Creator SDK, AssetBundle), or when the request is vague and it is unclear which RAUM skill applies (mach das fertig, finish it). Asks type, platforms and goal, writes RAUM_MODE.md and hands over to the right segment. Not for: a request that clearly names one segment only (models, light, textures -> raum-model; spawner, audio, voice placement -> raum-location-setup; buttons, doors, state -> raum-interaction; checking before upload -> raum-verify; bundle build or upload -> raum-build)."
---

> Codex adapter. Markdown-Links unten sind relativ zu dieser SKILL.md; die Skill-Wurzel (Ordner `skill/`) ist `../../..` von hier. Befehle benutzen `${RAUM_SKILL_ROOT}` und laufen im Projektordner, nie relativ zu dieser SKILL.md. Vor dem ersten Befehl (und in jedem neuen Shell-Aufruf) setzen, mit dem **absoluten** Pfad des Ordners dieser SKILL.md:
>
> `export RAUM_SKILL_ROOT="$(cd "<absoluter Ordner dieser SKILL.md>/../../.." && pwd)"`

# RAUM: Einstieg und Master-Router

**Gate-First** (erst prüfen, dann melden)**:** Bevor du fertig meldest: Abschluss-Gate unten ausführen und die Ausgabe zitieren; ohne Ausgabe ist die Aufgabe nicht fertig. Die Prüfskripte enden mit Exit 0 = bestanden, 1 = Fehler (beheben, neu laufen lassen), 2 = Eingabedatei unbrauchbar, 3 = zu prüfen (der Nutzer entscheidet).

## Wann dieses Segment

Einstieg für jeden Auftrag mit dem RAUM Creator SDK: eine **Location**, ein **Location Add-on**, eine **Display Scene**, ein **Model** oder ein **Symbol** bauen, als AssetBundle für alle Plattformen exportieren und hochladen. Auch bei unklaren Wünschen („mach das fertig“) zuerst hier: der Router fragt, was gebaut wird, und reicht an das passende Segment weiter.

Was dieser Skill leistet und was nicht:

- Er führt den Arbeitsablauf im SDK-Projekt und sorgt für RAUM-Qualität: saubere Modelle, PBR-Texturen, richtige Maßstäbe, Lightmap-UVs, aufgeräumte Unity-Ordner, RAUM-Höhen und die richtige Platzierung der RAUM-Werkzeuge.
- Er schreibt keinen Look vor. Die Idee, die Gestaltung und die Materialwahl gehören dem Nutzer. Die Beispielszene des SDK zeigt Bausteine und ist keine Vorlage.
- **Ein Bundle ist ein Typ.** Location, Location Add-on, Display Scene, Model und Symbol sind getrennte Bundles; kombinierte Bundles gibt es nicht.
- Wie RAUM selbst bedient wird (App, Upload-Dialog, Workspace, Rollen): [RAUM Help Center](../../../skills/shared/core/reference/raum-help-center.md). Der Skill erklärt das nicht nach.

## Modus bestimmen

Drei Fragen, eine nach der anderen; was der Nutzer schon gesagt hat, wird nicht noch einmal gefragt.

1. **Typ:** Location, Location Add-on (Ergänzung für eine vorhandene Location), Display Scene (3D-Bühne), Model oder Symbol? Bei „etwas für meinen Workspace“ nachfragen, bis genau ein Typ feststeht. Mehrere Typen sind mehrere Aufträge nacheinander, je ein Bundle.
2. **Plattformen:** Alle Plattformen sind empfohlen. Android (Quest) und Windows (Pixel Stream) sind Pflicht, also immer beide. Nur bei einem WIP oder MVP darf eine einzelne Plattform reichen; das im Auftrag festhalten. Weitere (macOS, iOS, Vision OS) ergänzen, wenn Personen mit diesen Geräten beitreten.
3. **Ziel:** Was soll am Ende entstehen und wo wird es gebraucht (eigene Location, Ergänzung für eine vorhandene Location, Objekt für den Workspace)? Daraus folgt der Startpunkt: neu bauen oder ein vorhandenes Projekt weiterführen.

Danach `RAUM_MODE.md` im Projekt-Root anlegen oder ergänzen, **nur** mit diesen Schlüsseln (Format `Schlüssel: Wert`, eine Zeile je Schlüssel):

```text
Typ: Location
Plattformen: standalonewindows64,android
Logs: Upload/<Loc>/<Version>/Logs
```

| Schlüssel | Wert | Wer liest ihn |
|---|---|---|
| `Plattformen` | kommagetrennte Dateinamen-Token in Kleinbuchstaben: `standalonewindows64`, `android`, bei Bedarf `standaloneosx`, `ios`, `visionos` | `raum-build` übergibt den Wert als `--platforms` an `delivery_layout_check.py` |
| `Logs` | Ordner der Gate-Berichte, bei allen Typen im Versionsordner der Lieferung: `Upload/<Loc>/<Version>/Logs` | alle Gate-Befehle als `--logs`; bei jeder neuen Version neu setzen |
| `Typ` | `Location`, `Location Add-on`, `Display Scene`, `Model` oder `Symbol` | die Segmente (Wahl von `--scene` oder `--prefab`, Bundle-Typ); kein Skript liest ihn |
| `SDK-Quelle`, `SDK-Stand`, `SDK-Level`, `SDK-Stempel` | nur nach einem SDK-Update, schreibt das Skript selbst; nicht von Hand ändern | `sdk_update.py`, `sdk_sync_check.py` |

Weitere Schlüssel gehören nicht in diese Datei. Ohne `Plattformen` meldet das Layout-Gate REVIEW: einmal fragen, eintragen, Lauf wiederholen.

**Weitergabe an die Segmente** (je Typ die Reihenfolge der Arbeit, dann Prüfen und Liefern):

| Typ | Arbeit | Danach |
|---|---|---|
| Location | `raum-model` (Geometrie, Licht, Texturen), `raum-location-setup` (Spawnpunkt, Boden-Collider, Voice- und Audio-Zonen, RAUM-Werkzeuge), bei Bedarf `raum-interaction` | Reihenfolge der Lieferung unten |
| Location Add-on | `raum-model` (Szene oder Prefabs ohne eigene Umgebung), `raum-location-setup` (Add-on-Teile), bei Bedarf `raum-interaction` | Reihenfolge der Lieferung unten |
| Display Scene | `raum-model`; die 3D-Bühne ist 8,3 × 8,3 m, ein Root-Objekt bei 0,0,0, ohne RAUM-Werkzeuge in der Szene | Reihenfolge der Lieferung unten |
| Model | `raum-model` (Prefab, Maßstab, Collider), bei Bedarf `raum-interaction` | Reihenfolge der Lieferung unten |
| Symbol | `raum-model` (Größe und Format laut Help Center) | Reihenfolge der Lieferung unten |

**Reihenfolge der Lieferung** (für alle Typen und alle Segmente gleich; die Abnahme prüft die exportierten Bundles und kommt deshalb nach dem Export):

1. Bauen und im Editor prüfen: `raum-model`, `raum-location-setup`, `raum-interaction`, dazu die Editor-Prüfung aus `raum-verify` (Mindestteile, Asset-Prüfung).
2. SDK Doctor ohne Fehler (Punkt 1 der Abnahme).
3. Bundles exportieren, je Plattform: `raum-build`.
4. Abnahme vor dem Upload: `raum-verify` prüft die exportierten Bundles.
5. Upload durch den Nutzer; wie und wo, steht im [RAUM Help Center](../../../skills/shared/core/reference/raum-help-center.md).

Ein Build startet nur, wenn der Nutzer im aktuellen Auftrag Build, Bundle, Version oder Upload verlangt. Ohne Build endet der Auftrag nach Schritt 2; Export, Abnahme und Upload stehen dann als offen im Bericht.

## Pflicht-Lesen je Modus

Vor der Arbeit je Typ lesen:

- Alle Typen: [Modell- und Szenenregeln](../../../skills/shared/core/reference/model-scene-rules.md) (Maßstab, Lightmap, Wiederverwendung, Leistung) und [Avatar-Maße](../../../skills/shared/core/reference/avatar-standard.md) (Augenhöhe, Reichweite, Größen).
- Location, Location Add-on und Display Scene zusätzlich: [Leistungsbudget](../../../skills/shared/core/reference/model-scene-rules.sdk.md#quest-budget).
- Location Add-on, Model und Symbol zusätzlich: [Bundle-Typ](../../../skills/locations/setup/reference/object-assetbundle.sdk.md#bundle-typ).

## Bei Bedarf

- Welche Datei zu welchem SDK-Thema gehört: [SDK-Referenz-Index](../../../skills/locations/setup/reference/sdk-reference-index.sdk.md).
- SDK Doctor und Prüfung im Editor: [SDK Doctor](../../../skills/locations/setup/reference/sdk-doctor.sdk.md).
- Wenn ein neues SDK eingespielt wurde: `python3 ${RAUM_SKILL_ROOT}/skills/shared/core/scripts/sdk_update.py --mode RAUM_MODE.md --source auto` (unter Windows `py -3` statt `python3`); das Skript trägt Stand und Level in `RAUM_MODE.md` ein.
- Fehlersuche, wenn nichts passiert: [Fehlersuche](../../../skills/shared/delivery/reference/fehlersuche.sdk.md).
- Bedienung von RAUM (Upload, Workspace, Geräte): [RAUM Help Center](../../../skills/shared/core/reference/raum-help-center.md).

## Abschluss-Gate

Jeder Auftrag endet mit der Editor-Prüfung von `raum-verify`; verlangt der Nutzer einen Build, folgen `raum-build` (Export) und danach die Abnahme von `raum-verify`. Als Router prüft dieses Segment nur, dass die Kette vollständig war:

```bash
# Windows: py -3 statt python3
test -f RAUM_MODE.md && grep -E '^(Typ|Plattformen):' RAUM_MODE.md   # beide Zeilen müssen erscheinen
```

| Nr | Prüfpunkt | Erwartung |
|---|---|---|
| 1 | Typ und Plattformen stehen in `RAUM_MODE.md` | beide Zeilen im Befehl oben ausgegeben |
| 2 | Genau ein Typ pro Bundle | im Auftrag genannt, kein kombiniertes Bundle geplant |
| 3 | Abnahme vor dem Upload gelaufen, nach dem Export (nur bei verlangtem Build) | alle fünf Punkte aus [Abnahme vor dem Upload](../../../skills/shared/delivery/reference/abnahme-vor-upload.sdk.md) mit Beleg; ohne Build als offen genannt |
| 4 | Lieferstatus ehrlich | nicht ausgeführte Prüfungen und Uploads als offen genannt, nie als bestanden |
