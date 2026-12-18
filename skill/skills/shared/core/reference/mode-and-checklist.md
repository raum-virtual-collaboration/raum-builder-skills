# RAUM_MODE.md, Checklisten und Prüfergebnisse

Gemeinsame Dateiformate der Router (Skills `raum*`) und der Prüfskripte unter `scripts/`. Der Master `raum` legt die Modus-Datei an, alle Segmente lesen sie.

## Modus-Datei

`RAUM_MODE.md` liegt im Projekt-Root, eine Zeile `Schlüssel: Wert` je Eintrag (so liest `scripts/gate_common.py` sie). Im Public-Paket stehen nur diese Schlüssel; weitere gehören nicht in die Datei.

| Schlüssel | Wert | Schreibt |
|---|---|---|
| `Typ` | `Location`, `Location Add-on`, `Display Scene`, `Model` oder `Symbol` (die Art des Inhalts; bestimmt die Regeln und den Bundle-Typ) | Master, nach Nutzerantwort |
| `Plattformen` | kommagetrennte Dateinamen-Token = Unity-`BuildTarget` in Kleinbuchstaben, wie sie die Bundle-Dateinamen tragen: `standalonewindows64`, `android`, optional `standaloneosx`, `ios`, `visionos`. `delivery_layout_check.py --platforms` liest den Wert; fehlt er, meldet die Prüfung REVIEW | Master, nach einmaliger Frage |
| `Logs` | Ordner der Prüfberichte, bei allen Typen im Versionsordner der Lieferung: `Upload/<Loc>/<Version>/Logs`; der Master setzt den Schlüssel bei jeder neuen Version neu. Ist der Pfad noch nicht gesetzt, lassen die Prüfbefehle `--logs` weg und der Bericht zitiert die Ausgabe wörtlich | Master |
| `SDK-Quelle` | Pfad des SDK-Referenzrepositories oder der mitgelieferten README; Standard und Änderung: `sdk-source-and-level.sdk.md#sdk-referenzquelle` | Master |
| `SDK-Stand` | `<Commit> <Datum>` der Quelle nach dem Update | `scripts/sdk_update.py` |
| `SDK-Level` | die Zahl aus der Stempelzeile der SDK-README; die einzige Stelle, an der der Skill einen Level führt | `scripts/sdk_update.py` |
| `SDK-Stempel` | die Stempelzeile der SDK-README (`API level <n>, built <Datum> from RAUM source <Commit>`); gehört wörtlich ins Liefer-README und in Berichte, die einen Stand nennen | `scripts/sdk_update.py` |

**Plattformen:** alle Plattformen, auf denen der Inhalt laufen soll, sind empfohlen. Pflicht sind Android (Quest) und Windows (Pixel Stream), also `standalonewindows64,android`. Bei einem WIP oder MVP darf der Eintrag nur eine Plattform nennen; er nennt sie dann ausdrücklich. Jede neue Version bekommt alle eingetragenen Plattform-Bundles aus demselben finalen Szenenstand. Fehlt der Wert, einmal fragen und eintragen.

```
Typ: Location
Plattformen: standalonewindows64,android
Logs: Upload/<Loc>/<Version>/Logs
SDK-Quelle: <Pfad zum SDK-Ordner oder zur mitgelieferten README>
SDK-Stand: <Commit> <Datum>
SDK-Level: <n>
SDK-Stempel: API level <n>, built <Datum> from RAUM source <Commit>
```


## Checklisten

Eine Checkliste im Projekt-Root (Location: `SETUP_CHECKLIST.md`, Objekt: `OBJECT_CHECKLIST.md`) hält fest, was verlangt war und was wie belegt ist. Location-spezifische Zeilen (Spawner, Zonen, Host-Abhängigkeit) ergänzt [setup-checklist.md](../../../locations/setup/reference/setup-checklist.md).

**Anforderungstabelle** (Kopf: Version, SDK-Stand, Pfade; dann je Anforderung eine Zeile):

| Anforderung / gewünschtes Verhalten | Umsetzung | Lokal geprüft | RAUM / VR bestätigt | Offen / nächster Schritt |
|---|---|---|---|---|
| Tür greifbar | eingebaut | bestanden [ARTEFAKT] Upload/<Loc>/<Version>/Logs/door_test.json | nicht geprüft | |

Regeln für die Checkliste:

- Jede Zeile „bestanden“ in „Lokal geprüft“ trägt einen **Nachweis**: ein Dateipfad (`.json`, `.txt`, `.png`, `.log`, `.md`, `.lighting`) oder `exit <n>`. Dateipfade gelten relativ zum Ordner der Checkliste und müssen **existieren und nicht leer sein**; ein Haken ohne Belegdatei zählt nicht. Ein Dateipfad mit Leerzeichen steht in Backticks oder doppelten Anführungszeichen.
- Bei Interaktion, Bewegung, Erreichbarkeit oder Audio steht zusätzlich ein **Prüfart-Tag**: `[ARTEFAKT]` (gebautes Bundle geladen), `[BEGEHUNG]`, `[STRAHL]` oder `[PROXY]` (Existenz, Zählung, direkter Setter oder Event, Plan, Marker). `[PROXY]` ist nie ein Nachweis für die Nutzerfunktion: bei Interaktion, Bewegung, Erreichbarkeit oder Audio zählt die Zeile nicht als bestanden.
- Eine Zeile mit Umsetzung `entfällt` zählt nicht als offen. Eine leere Checkliste ist kein Beleg.
- Der Kopf darf „fertig“, „abgenommen“ oder „PASS“ erst melden, wenn kein PROXY und keine offene Zeile mehr steht.
- Eine Zeile „SDK-Lücke / blockiert / geht nicht“ trägt zwei Belege in derselben Zeile: die `SDK-GREP:`-Zeile und ein wörtliches `README-Grenze: "<Satz>"`; die Regel steht in `mode-and-checklist.sdk.md`.
- Eine Belegdatei, die mehrere Zeilen trägt, ist zu prüfen: belegt sie wirklich jede Zeile?
- Haken ohne mechanisches Kriterium (Backend wiederhergestellt, Reflexionsnachweis, Nutzer-Abnahme) sind Checklistenzeilen mit Belegdatei statt eines Skripts.

## Anweisungs-Bilanz

Zusätzlich im Kopf: `| Nr | Anweisung (wörtlich, Datum, Quelle) | Zielobjekt | Umsetzung | Nachweis | Status |`, Status `erledigt`, `offen`, `blockiert` oder `entfällt`. Das Y der Meldung „X von Y erledigt“ ist die Zeilenzahl dieser Tabelle (Nutzeranforderungen), nie eigene Arbeitsschritte. Eine Zeile `entfällt` braucht im Nachweis ein wörtliches Zitat des Nutzers in der Form `Zitat: "..."` (mindestens 3 Zeichen); ohne `Zitat:` zählt sie als offen. **Zielobjekt** ist ein Dateipfad (zum Beispiel `Assets/Loc/Raum.unity`); Objektpfade innerhalb einer Szene gehören in die Spalte „Anweisung“.


Eine Äußerung des Nutzers gilt nur mit wörtlichem Zitat als Freigabe; bei Mehrdeutigkeit zuerst fragen.

## Prüfergebnisse

Alle Prüfskripte (`sdk_update.py` und die der Module) enden mit einer Zeile `STATUS: PASS`, `STATUS: FAIL` oder `STATUS: REVIEW` und schreiben denselben Bericht nach `<Logs>/<Skript>.txt`, wenn `--logs` angegeben ist.

| Exit | Bedeutung | Folge |
|---|---|---|
| 0 | PASS | Ausgabe im Bericht zitieren |
| 1 | FAIL | beheben, Skript erneut ausführen; erst bei Exit 0 fertig melden |
| 2 | leere oder unbrauchbare Eingabe (0 geprüfte Räume, Objekte, Änderungen, Collider) | zählt als FAIL: ein leerer Lauf ist nie grün |
| 3 | REVIEW: kein Fehler, aber ein Hinweis ist zu nennen (zum Beispiel Echtzeitlicht-Performance-Hinweis, Bake-Wert außerhalb der Tabelle, Höhe unter 4,62 m), ein Wert, den der Nutzer erst nennen muss (`Plattformen:` fehlt in `RAUM_MODE.md`: einmal fragen, eintragen, Lauf wiederholen), oder eine Prüfung, die noch nichts prüfen konnte (`sdk_sync_check.py` ohne Projekt-SDK: nach dem Anlegen wiederholen) | im Bericht als „REVIEW“ mit der REVIEW-Zeile des Skripts nennen, weder PASS noch FAIL, nie selbst entscheiden, nie still weglassen; **ein REVIEW ohne ausdrückliche Nutzer-`Quittung:` ist niemals „fertig“** |


## Schlüsselwörter der Checkliste

Die Checkliste benutzt deutsche Wörter in den Zellen; andere Schreibweisen zählen nicht.

| Wort | Wo | Bedeutung |
|---|---|---|
| `bestanden` (auch `erledigt`) | Zelle „Lokal geprüft“ | Zeile gilt als geprüft, wenn Prüfart-Tag und Nachweis folgen; `fehlgeschlagen`, `failed`, `fail` ist rot, kein `offen` |
| `entfällt` (auch `entfaellt`, `entf…`) | Zelle „Umsetzung“ oder „Lokal geprüft“ | Zeile entfällt; braucht im Nachweis ein wörtliches Zitat des Nutzers, sonst offen |
| `Zitat: "…"` | im Nachweis | wörtliches Nutzer-Zitat (mindestens drei Zeichen in `"…"`, „…“ oder »…«); Pflicht bei `entfällt` in der Anweisungs-Bilanz |
| `Quittung: "…"` | im Nachweis | Nutzer-Quittung einer REVIEW-Zeile, gleiche Anführungszeichen |
| `README-Grenze: "…"` | im Nachweis | wörtliches Grenzzitat aus der SDK-README bei einer SDK-Lücke |
| `erledigt`, `offen`, `blockiert`, `entfällt` | Spalte Status der Anweisungs-Bilanz | Stand je Anweisung |
