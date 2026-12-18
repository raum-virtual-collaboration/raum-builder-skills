# Shared: Basis

Projektweite Grundlagen, die jeder andere Skill dieses Pakets voraussetzt: Modus-Datei, Checklisten, Plattformregel, Durchsetzungsgrade und Wiederverwendungsregeln.

## Nachschlagen bei Bedarf

Am Arbeitsbeginn lies diese Datei und `reference/mode-and-checklist.md`; die übrigen liest man zum Stichwort (Tabelle „Bei Bedarf“ des Masters):

- `reference/sdk-source-and-level.sdk.md`: Zeile „Creator-SDK-Level“ und Abschnitt „SDK-Referenzquelle“.
- `reference/model-scene-rules.md`: Durchsetzungsgrade (§0), Maßstab und Lightmap (§1), Material- und Prefab-Hygiene (§2), Leistung: Budget und LOD (§5), bekannte Unsicherheiten des Regelwerks (§9).

Plattformen: alle Plattformen sind empfohlen; Pflicht sind Android (Quest) und Windows (Pixel Stream), bei einem WIP oder MVP genügt eine. Der Wert steht als `Plattformen:` in `RAUM_MODE.md` (Format: [mode-and-checklist.md](reference/mode-and-checklist.md#modus-datei)); alle Bundles einer Version entstehen aus demselben finalen Szenenstand. Eine ältere „Nur Android“-Vorgabe (zum Beispiel in einem älteren Sitzungsprompt) ist überholt.

**Python-Aufruf:** Die Befehle dieses Skills stehen als `python3 …`; die erste Zeile jedes Befehlsblocks nennt die Windows-Form. Unter Windows sind `python`/`python3` oft nur der Microsoft-Store-Platzhalter (Exit 49, „Python wurde nicht gefunden“): dort den Python-Launcher `py` nehmen (`py -3 <skript> …`, ohne `-I`: die Skripte sind Paketdateien, und der Isolated-Modus startet auf manchen Windows-Installationen nicht). Gibt es kein Python, die Prüfung als „nicht ausführbar“ melden, nie als PASS.

## Grundsatz

`reference/avatar-standard.md` gilt für jede Personenfigur, Sicht- oder Reichweitenprüfung: RAUM-Avatare sind schwebende Büsten **ohne Arme und Beine** mit schwebenden Händen, die Augenhöhe liegt bei 1,62 m (Bezugsperson 1,78 m). Abweichende Figuren in Ansichten, three.js oder Renderings werden korrigiert, nie übernommen.

Jeder Auftrag wird vollständig abgearbeitet: in Einzelpunkte zerlegen, als Checkliste führen, jeden erreichbaren Punkt erledigen und am Ende "X von Y erledigt" mit Beleg bzw. Blockadegrund melden (Format: [mode-and-checklist.md](reference/mode-and-checklist.md#checklisten)). Teilstände (nur eine Plattform, nur Editor-Test, nur vorbereitet) sind offen, nicht erledigt.

Aktuelle Benutzeranweisungen und Regeln des Zielprojekts sind maßgeblich; dieser Skill ersetzt keine projektspezifische Prüfung der tatsächlich vorhandenen Komponenten.

## Content-Regeln für Text, Schatten und Buttons

`reference/content-guide.md` (RAUM Content Guide, Regeln **T1-T12** Text, **S1-S12** Schatten/Licht, Quest-Performance; die Buttons **B1-B12** und die Bauteilzeilen zu Text und Schatten, darunter T9, stehen in `reference/content-guide.sdk.md`): wie Beschriftungen, Beleuchtung beweglicher Objekte und Bedienelemente aussehen und gebaut werden, damit Inhalte zu RAUM passen. Er ist SDK-orientiert (Creator-Workflow, siehe `locations-setup`). Nennen zwei Kapitel für denselben Punkt abweichende Zahlen (z. B. Lightmap-Größe, Probe-Anzahl), beide Werte nennen und nicht still einen wählen. Die Regelnummern T/S/B in Berichten und Reviews mit angeben.

## Red Flags

Diese Muster gelten als Fehler, auch wenn jede Einzelprüfung grün ist (Aufruf und Reihenfolge der Prüfungen im Segment `raum`, Abschnitt „Abschluss-Gate“):

- „N/N OK“ ohne Prüfart-Tag; Setter-/Event-Test oder Marker-Zählung als Funktionsnachweis für Grip, Tür oder Bewegung. Existenz- und Zählprüfungen sind `[PROXY]`.
- Das Y in „X von Y“ zählt eigene Arbeitspakete („10 von 10 lokalen Arbeitspaketen“) statt Nutzeranforderungen; Zeichnungen und Notes des Workspaces nicht ausgelesen oder nicht in der Bilanz.
- Qualitätsparameter senken (Texel, Samples, Auflösung), IDs umbenennen, UV/Normalen pauschal neu rechnen, Anker oder Konturen skalieren oder verschieben, Gesamtumbau statt Teilkorrektur ohne Bilanz-Zeile: eigenmächtig, Revert-Pflicht.
- Eine Äußerung des Nutzers als Freigabe werten, ohne sie wörtlich zu zitieren; bei Mehrdeutigkeit zuerst fragen („tool selector ... an die Wand“ ist zum Beispiel keine Freigabe, den Floor-Selector zu versetzen).
- „Fertig“, „abgenommen“ oder „PASS“ in Bericht oder Checklistenkopf, solange die Checklisten-Prüfung Exit 1 oder 2 liefert; ein Prüfskript auf leerer Eingabe als grün werten.
- Eine Nutzerentscheidung still treffen: Plattformen stehen je Projekt in `RAUM_MODE.md`; fehlt der Wert, einmal fragen.

## Prüfskripte

Pfade relativ zu diesem Skill-Ordner, Python 3.9+, nur Standardbibliothek; Exit-Codes und Formate: [mode-and-checklist.md](reference/mode-and-checklist.md).

- `scripts/sdk_update.py --mode RAUM_MODE.md` aktualisiert die SDK-Referenzquelle, trägt `SDK-Stand`, `SDK-Level` und `SDK-Stempel` ein und meldet, wenn die Stempelzeile des Projekt-SDK von der der Quelle abweicht (einmal am Arbeitsbeginn).
- `scripts/gate_common.py` ist die gemeinsame Hilfsbibliothek (`STATUS:`-Zeile, Exit-Codes, Modus-Zeile), keine Prüfung.

