---
name: raum-build
description: "Use when the user explicitly asks for a build, bundle, version or upload in the current request (Build, Bundle bauen, Version 0.xx, ausliefern, hochladen, Upload-Ordner, build, deliver, export): version gate, flat Upload/Loc/Version folder with a Logs subfolder, platform bundles, upload list, upload via the RAUM Help Center. The user uploads manually; this skill prepares the folder and the upload list. Never start it on its own. Not for: building or changing models or rooms -> raum-model; vague requests such as fertig machen or finish it without build, bundle or version wording -> raum; setup -> raum-location-setup; interaction -> raum-interaction; checking -> raum-verify."
---

> Codex adapter. Markdown-Links unten sind relativ zu dieser SKILL.md; die Skill-Wurzel (Ordner `skill/`) ist `../../..` von hier. Befehle benutzen `${RAUM_SKILL_ROOT}` und laufen im Projektordner, nie relativ zu dieser SKILL.md. Vor dem ersten Befehl (und in jedem neuen Shell-Aufruf) setzen, mit dem **absoluten** Pfad des Ordners dieser SKILL.md:
>
> `export RAUM_SKILL_ROOT="$(cd "<absoluter Ordner dieser SKILL.md>/../../.." && pwd)"`

# RAUM Segment: Build und Upload

**Gate-First** (erst prüfen, dann melden)**:** Bevor du fertig meldest: Abschluss-Gate unten ausführen und die Ausgabe zitieren; ohne Ausgabe ist die Aufgabe nicht fertig. Die Prüfskripte enden mit Exit 0 = bestanden, 1 = Fehler (beheben, neu laufen lassen), 2 = Eingabedatei unbrauchbar, 3 = zu prüfen (der Nutzer entscheidet).

## Wann dieses Segment

Wenn der Nutzer im aktuellen Auftrag ausdrücklich ein Bundle, einen Build, eine Version oder den Upload verlangt. Das Segment baut das AssetBundle für alle Plattformen, prüft die Version, legt den Upload-Ordner und die Upload-Liste an; für das Hochladen verweist es auf das RAUM Help Center. Reihenfolge: bauen und im Editor prüfen (`raum-verify`, Editor-Prüfung, SDK Doctor ohne Fehler), dann Bundles exportieren (dieses Segment), dann die Abnahme vor dem Upload (`raum-verify`, sie prüft die exportierten Bundles), dann der Upload. Die Abnahme wird nie vor dem Export verlangt.

- **Ohne ausdrückliche Anfrage kein Build.** Wörter wie „fertig machen“ allein reichen nicht; dann zurück zu `raum`.
- **Ein Bundle ist ein Typ** (Location, Location Add-on, Display Scene, Model oder Symbol) und trägt genau diesen einen Typ.
- Der Upload selbst ist Handarbeit des Nutzers; wie und wo, steht im [RAUM Help Center](../../../skills/shared/core/reference/raum-help-center.md#hc-07-asset-management-upload-download-3d-media-assets), nicht hier. Dieses Segment bereitet Ordner und Liste vor.
- Den SDK-Stempel im Bundle nie anfassen.

## Modus bestimmen

`RAUM_MODE.md` im Projekt-Root lesen: `Typ`, `Plattformen`, `Logs`. Fehlt die Datei oder einer dieser Schlüssel, zuerst `raum` ausführen (Abschnitt „Modus bestimmen“). Fehlt nur `Plattformen`, einmal fragen (Standard: `standalonewindows64,android`) und eintragen. Alle Plattformen sind empfohlen; Android (Quest) und Windows (Pixel Stream) sind Pflicht. Nur bei einem WIP oder MVP darf eine einzelne Plattform reichen, dann im Auftrag benannt.

Variablen für die Befehle, gesetzt aus dem Auftrag und `RAUM_MODE.md`:

```bash
# Windows: py -3 statt python3 (python3 ist dort oft nur der Store-Platzhalter, Exit 49)
mode() { sed -n "s/^$1: *//p" RAUM_MODE.md | head -1; }
PLATFORMS=$(mode Plattformen); LOGS=$(mode Logs)
LOC=<Ordner>; V=<Version, nie zuvor geliefert>; B=<bundleName>; DEFINITION=<Name der AssetBundleDefinition>
SCENE=<Szenenpfad>        # Location, Display Scene, Add-on aus einer Szene; bei Model, Symbol, Add-on aus Prefabs stattdessen PREFAB=<Prefab-Pfad> und --prefab
UPLOADLIST=Upload/$LOC/$V/upload-list.txt
```

Version, Szene, Definition, `bundleName` und Upload-Ordner tragen dieselbe Version `V`. Eine einmal gelieferte Version wird nie wieder benutzt.

## Pflicht-Lesen je Modus

- Alle Typen: [Abnahme vor dem Upload](../../../skills/shared/delivery/reference/abnahme-vor-upload.sdk.md) und [Build-Praxis im SDK-Projekt](../../../skills/locations/setup/reference/build-practice.sdk.md) (Build-Weg, Dateinamen `<bundle>_<platform>.assetbundle`, Nebenwirkungen des Builds zurücknehmen).
- Bundle-Typ je Inhalt: [Bundle-Typ](../../../skills/locations/setup/reference/object-assetbundle.sdk.md#bundle-typ). Bei Unklarheit den Nutzer je Bundle nach dem Typ fragen und ihn in die Upload-Liste eintragen.
- Hochladen: im [RAUM Help Center](../../../skills/shared/core/reference/raum-help-center.md#hc-07-asset-management-upload-download-3d-media-assets) nachlesen, welcher Bereich für den Typ gilt; bei Unklarheit den Nutzer fragen. Die Schritte stehen dort, nicht hier.

## Bei Bedarf

- Die Datei- und Ordnerregeln der Lieferung und Fehlerbilder beim Export: [Lieferung](../../../skills/shared/delivery/content.md).
- Prüfung vor und nach dem Build im Editor: [Prüfung und Durchlauf vor der Lieferung](../../../skills/shared/delivery/reference/testing-and-delivery.sdk.md#test-und-abnahme).
- SDK Doctor ohne Fehler vor dem Build (sonst zurück zur Editor-Prüfung in `raum-verify`): [SDK Doctor](../../../skills/locations/setup/reference/sdk-doctor.sdk.md).
- Nichts passiert, Build bricht ab: [Fehlersuche](../../../skills/shared/delivery/reference/fehlersuche.sdk.md).
- Plattform-Besonderheiten (Windows-Bundle auf dem Mac, Compilertext im Editor.log): [Build-Praxis](../../../skills/locations/setup/reference/build-practice.sdk.md).

## Fehlerbild: XR-Setup unvollständig

| Symptom | Ursache | Abhilfe |
|---|---|---|
| Der SDK Doctor meldet den Fehler `xr-setup-missing`; **Build Bundles** bricht vor dem Bauen mit der Meldung ab, das XR-Setup einer Plattform sei unvollständig (README `#building-and-delivering`, Schritt 2). Ohne den Abbruch (älterer Stand, anderer Weg) zeigt der Inhalt auf Quest nur ein Auge, der Build meldet nichts. | OpenXR oder XR Plug-in Management fehlt im Projekt, OpenXR ist für Android oder Windows nicht angehakt, oder der *Render Mode* steht nicht auf *Single Pass Instanced*; bei *Vision OS* fehlt der aktive visionOS-Loader. Unity lässt dann die VR-Shader-Varianten aus den Bundles aus. | Pakete und `Assets/XR` aus dem SDK-Projekt wiederherstellen, OpenXR für Android und Windows anhaken, *Render Mode* setzen, den Check wiederholen (`errors = 0`) und neu bauen. Einzelheiten und visionOS-Bedingungen: [Build-Praxis, XR-Setup](../../../skills/locations/setup/reference/build-practice.sdk.md#xr-setup-je-plattform). Eine bereits gebaute Lieferung ohne XR-Setup ist ungültig und wird mit neuer Version neu gebaut. |

## Abschluss-Gate

Reihenfolge je Lieferung. Das Versions-Gate läuft mit `--public` (reine Versionsprüfung, ohne Build-Sperre).

```bash
# Windows: py -3 statt python3
python3 ${RAUM_SKILL_ROOT}/skills/shared/delivery/scripts/unity_preflight.py --logs "$LOGS"                                                 # 1 Editor handlungsfähig
python3 ${RAUM_SKILL_ROOT}/skills/shared/delivery/scripts/version_gate.py --version "$V" --scene "$SCENE" --definition "$DEFINITION" --bundle-name "$B" --upload "Upload/$LOC/$V" --logs "$LOGS" --public   # 2 Version (Prefab: --prefab "$PREFAB")
python3 ${RAUM_SKILL_ROOT}/skills/shared/delivery/scripts/delivery_layout_check.py "Upload/$LOC/$V" --plan --bundle-name "$B" --build-dir "Upload/$LOC/_build_$V" --platforms "$PLATFORMS" --logs "$LOGS"   # 3 Ziel und Namen planen
# 4 Build: SDK-Build für alle Plattformen aus RAUM_MODE.md, Pipeline-Ziel Upload/$LOC/_build_$V (Weg: build-practice.sdk.md)
python3 ${RAUM_SKILL_ROOT}/skills/shared/delivery/scripts/delivery_layout_check.py "Upload/$LOC/$V" --bundle-name "$B" --platforms "$PLATFORMS" --flatten-from "Upload/$LOC/_build_$V" --logs "$LOGS"   # 5a Ordner flach legen, README.md schreiben
python3 ${RAUM_SKILL_ROOT}/skills/shared/delivery/scripts/delivery_layout_check.py "Upload/$LOC/$V" --bundle-name "$B" --platforms "$PLATFORMS" --logs "$LOGS"   # 5b Layout und Namen prüfen, ohne --flatten-from
python3 ${RAUM_SKILL_ROOT}/skills/shared/delivery/scripts/bundle_type_check.py "$UPLOADLIST" --definition "$DEFINITION" --logs "$LOGS"        # 6 Ein Bundle = ein Typ
```

Die Upload-Liste `$UPLOADLIST` hat eine Zeile je Bundle-Datei: `BUNDLE <Pfad> TYPE <Typ>` mit Typ aus `Location`, `Location Add-on`, `Display Scene`, `Model`, `Symbol`; die Dateien eines Bundles tragen denselben Typ. `#` beginnt einen Kommentar.

| Nr | Gate | Erwartung | Beleg im Bericht |
|---|---|---|---|
| 1 | Editor | `PREFLIGHT OK`; macOS: Unity vorher in den Vordergrund holen | Ausgabezeile |
| 2 | Version | Exit 0: Szene, Definition, `bundleName` und Upload-Ordner tragen dieselbe, nie gelieferte Version | die vier Namen aus der Ausgabezeile |
| 3 | Plan | Exit 0 (Exit 3: `Plattformen` fehlt, einmal fragen und wiederholen); Dateinamen `<B>_<platform>.assetbundle`, Pipeline-Ziel außerhalb des Versionsordners | `geplant:`-Zeilen |
| 4 | Build | alle Plattformen aus `RAUM_MODE.md` gebaut, Dateinamen mit Plattform und Endung `.assetbundle` | Dateiliste |
| 5 | Layout | `STATUS: PASS`; alle Bundles direkt in `<V>/`, ohne Unterordner, mit Manifesten und `README.md` (Pfad, Bytes, CRC) | Ausgabezeile von 5b |
| 6 | Bundle-Typ | `STATUS: PASS`; jedes Bundle genau ein Typ | Ausgabezeile |
| 7 | Abnahme, nach dem Export | `raum-verify` prüft die exportierten Bundles: alle fünf Punkte von [Abnahme vor dem Upload](../../../skills/shared/delivery/reference/abnahme-vor-upload.sdk.md) bestanden (Punkt 4 ist Gate 2, Punkt 3 Gate 5, Punkt 2 Gate 6; Punkt 1 und 5 stammen aus der Editor-Prüfung vor dem Build) | je Punkt Datei oder Zeile |
| 8 | Upload | Nutzer lädt je Plattform eine Datei hoch, nach dem [RAUM Help Center](../../../skills/shared/core/reference/raum-help-center.md#hc-07-asset-management-upload-download-3d-media-assets); danach Gegenprobe in RAUM | Nutzerbestätigung; ohne sie „Upload offen“ |

Lieferstatus getrennt angeben: gebaut, geprüft, hochgeladen. Was nicht ausgeführt wurde, bleibt als offen stehen.
