# Setup-Checkliste: Zeilen für das Creator SDK

Ergänzt die [Setup-Checkliste](setup-checklist.md) um die Zeilen, die nur bei Lieferung mit dem Creator SDK gelten. Jede Zeile führt ihre Belege wie dort beschrieben.

## Zeilen beim Abgleich des Umfangs

- **Stand im Kopf:** zusätzlich der verwendete SDK-Stand oder Commit/Hash.
- **Bestand und Vertrag:** SDK-Fähigkeiten gegen den Komponentenkatalog des tatsächlich verwendeten SDK-Stands ([components-experience.sdk.md](components-experience.sdk.md)) prüfen, nicht aus einem älteren Stand ableiten. Der SDK-Level kommt aus dem SDK. Welche App-Version welche Komponenten kennt, sagt die README nicht: dazu den RAUM-Kontakt fragen, wie die README es vorgibt ([`#building-and-delivering`](../../../../sdk/README.md#building-and-delivering)); im Liefer-README nennen.
- **Interaktion:** Eine greifbare Scharniertür ist im Creator SDK der Interactive Hinge (`operatedBy = Grab`, Rezept in [components-experience.sdk.md](components-experience.sdk.md)).
- **Creator-SDK-Komponenten:** Bewegte Böden als Ride Area (Stopps/Clip, Geschwindigkeit <= 1,5 m/s, Marker außerhalb), sprechende Figuren als Bot (Sprachcode, Autoplay-Auslöser, Stimmdienst der Ziel-App), Pfade nur über Motion Recorder (R11-Hinweis an der Station), Bereiche je Badge über Badge Visibility, Arbeitsbereiche über Snap Drop Zone *Report While Snap Off*; Details und Grenzen in [components-experience.sdk.md](components-experience.sdk.md) und [limits.sdk.md](limits.sdk.md).
- **Persistenz:** Welche Komponenten mit *Save With Session* starten, steht je Komponente in der README (B.1 [`#component-reference`](../../../../sdk/README.md#component-reference), Feld `saveWithSession`; Überblick und Abschalten [`#saved-state`](../../../../sdk/README.md#saved-state)), nicht in diesem Skill. Jede verwendete Komponente einzeln gegen diese Spalte prüfen (eine Station, die immer frisch beginnen soll, braucht es aus) und das als eigene Checklistenzeile „Save With Session je Komponente geprüft“ führen; ein Host-Test steht aus, bis dahin „UNVERIFIED“.
- **Lieferung:** Zusätzlich das Ergebnis des SDK Doctors (RAUM → Building Blocks → Check; `errors = 0`, jede Warnung als „behoben“ oder „bewusst“ mit Begründung) als eigene Zeile führen; er ersetzt den Platzierungs-Prüfdurchgang nicht.

## Gate-Zeilen für Welten

Format und Prüfung wie in [mode-and-checklist.md](../../../shared/core/reference/mode-and-checklist.md). Zusätzliche Zeile bei Welten mit dem Creator SDK:

- **SDK-Lücken:** jede Zeile „blockiert / SDK-Lücke / geht nicht“ trägt die wörtliche `SDK-GREP:`-Zeile von `scripts/sdk_capability_grep.py` (SDK-Hash, README-Paragraph, Begriff, Trefferzahl, Datum) **und** ein wörtliches README-Grenzzitat `README-Grenze: "<Satz>"`; `hits=0` allein belegt keine Lücke (Regel: mode-and-checklist.md).
