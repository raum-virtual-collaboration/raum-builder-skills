# Shared: Delivery

Wie eine laufende Unity-/RAUM-Session bedient wird, und wie von dort zu getesteten, nachgewiesenen Plattform-Bundles geliefert wird.


## Grundsatz

Keine laufende Session nur zur Inspektion stoppen. Finale Fassung erst nach abgeschlossenem Material-/Layoutstand wiederholt backen, nicht vorher.

**Versions-Gate vor jedem Build (Schritt 0):** Szenenordner, Bundle-Definition, `bundleName` und Lieferordner tragen dieselbe, nie zuvor gelieferte Versionsnummer; jede Nutzeranweisung nach einer Lieferung eröffnet eine neue Version; neue Version = Ordner kopieren, nie ein Bundle kopieren/umbenennen.

**Lieferlisten getrennt führen:** DCC-Neubau, Unity-Integration und getestete RAUM-Location sind drei Listen; ein leerer `unity/`-Ordner ist keine Bundle-Abnahme, ein Topologie-PASS kein Quest-Leistungsnachweis.


## Build nur auf Nutzeranfrage

Ein Bundle-Build wird nie von selbst gestartet und nie wegen eines unvollständigen Auftrags gesperrt: offene Bilanz-Zeilen werden vor dem Build genannt, der Nutzer entscheidet. Als ausdrückliche Anfrage gilt, wenn der Nutzer im aktuellen Auftrag Build, Bundle, Lieferung oder eine Version verlangt; Definition und Wortliste im Segment `raum-build`. Hochladen macht der Nutzer selbst.

## Editor, Backend, Layout

- **Editor erst prüfen, dann bedienen:** `scripts/unity_preflight.py` (Prozess, Vordergrund, Lizenz- und Compilefehler im `Editor.log`) vor jeder Editor-Anfrage und jedem Build, dazu, wenn eine Unity-Bridge installiert ist, der Bridge-Ping per MCP-Tool `unity_editor_ping` (optional; ohne Bridge entfällt er).
- **Lieferlayout flach:** alle Bundles einer Version ohne Unterordner direkt in `Upload/<Loc>/<V>/`, Dateiname `<bundleName>_<platform>.assetbundle`, Berichte, Medien und Logs in `Upload/<Loc>/<V>/Logs/`, Pipeline-Ziel außerhalb davon. Planen vor und prüfen nach dem Build mit `scripts/delivery_layout_check.py` (die absoluten Pfade sind die Upload-Liste und gehören in die Antwort).
- **Plattformen:** Alle Plattformen sind empfohlen; Android (Quest) und Windows (Pixel Stream) sind Pflicht, bei einem WIP oder MVP genügt eine. Die Liste steht als `Plattformen:` in `RAUM_MODE.md` ([Modus-Datei](../core/reference/mode-and-checklist.md#modus-datei)); jede Plattform der Liste hat ein Bundle im Lieferordner.
- **Reihenfolge der Schritte vor und nach dem Build** mit Befehlen und Erwartungen: Skill `raum-build`, Abschnitt „Abschluss-Gate“. Versions-Gate als Skript: `scripts/version_gate.py`; gemeinsame Namensregeln: `scripts/delivery_rules.py`.

## Asset-Katalog und Ordnerstruktur

**Asset-Katalog (empfohlen):** Je Projekt kann neben `RAUM_MODE.md` die Datei `asset-catalog.md` liegen. Jedes erzeugte, importierte oder gelieferte Asset hat dort eine Zeile mit den Spalten `Asset`, `was es ist`, `was es kann`, `wie verwenden`, `Quelle/Datei`. Der Katalog wird fortgeschrieben, nie neu angelegt. Das ist eine Empfehlung für Übergaben, keine Bedingung für die Abnahme.

**Ordnerstruktur, nur der Unity-Teil (öffentlich):** Außerhalb des Unity-Projekts gilt `Upload/<Loc>/<V>/` mit `Logs/` (siehe Lieferlayout unten). Im Unity-Projekt liegen Szenen, Materialien und Prefabs einer Lieferung in einem Ordner je Version unter `Assets/` (`Assets/<Projekt>/<V>/...`); nach `Assets/_RAUM/SDK/` schreibt man nie.

## Lieferprüfung und Batch-Praxis

- **Unity-Version exakt wie im SDK.** Projekt und jeder Build laufen mit genau der Unity-Version, die die SDK-README des verwendeten SDK-Stands nennt; eine andere Version, auch eine neuere Patchversion, ist kein Ersatz. Der Bericht nennt die Unity-Version des Projekts (Datei ProjectVersion.txt unter ProjectSettings) und den README-Stand. Der Skill nennt keine Versionsnummer, die README gilt allein; widerspricht eine andere Angabe der README, gilt die README. Bricht ein Windows-Bundle-Build in einem Collections-Paket ab, ist die richtige Version der erste Schritt; erst danach hilft, wenn nötig, das Scripting-Define `ENABLE_UNITY_COLLECTIONS_CHECKS` nur für Standalone und leer für Android, denn für Android erzeugt dasselbe Define neue Fehler und der Android-Build bricht ab.
- **Batch-Läufe.** Unity im Batch-Modus nur bei geschlossenem Editor starten oder in einer Projektkopie arbeiten und Szenen und Bundles danach zurückkopieren; zwei Instanzen auf demselben Projekt gibt es nie (das Projekt ist über `Temp/UnityLockfile` gesperrt, der Lauf bricht ab oder hängt). Endet ein Lauf mit Exit-Code 139 (Absturz im Burst-Compiler), den Lauf genau einmal unverändert wiederholen und erst bei erneutem Scheitern die Ursache im Log suchen. Endet ein Lauf mit Exit-Code 132, obwohl die Arbeit erledigt ist, das Log und die erzeugten Dateien auswerten und nicht nur den Exit-Code; ein erfolgreicher Lauf wird nicht wiederholt oder als Fehler gemeldet. Ein Exit-Code allein belegt weder Erfolg noch Misserfolg.
- **Editor-Einrichtung (Mac).** Vor einer Editor-Installation prüfen, wem der Editor-Ordner unter `/Applications/Unity/Hub/Editor` gehört; gehört er einem anderen Konto, ohne Passwort nach `~/Applications/Unity/Hub/Editor` installieren und den Ordner nie per `chown` übernehmen. Unity Hub 4 hat keine Kommandozeile mehr: Editoren und Module per Unity CLI installieren (macOS `~/.unity/bin/unity`, nicht im PATH); Modul-IDs tragen Versionsnummern. Den Nutzungsbedingungen-Dialog beim ersten Start eines neuen Editors kann der Agent nicht sehen: den Nutzer bitten, auf den Bildschirm zu schauen und zuzustimmen, und bei minutenlanger Last ohne Logfortschritt nach einem offenen Dialog fragen.
- **Jedes Bundle nach dem Export öffnen.** Nach jedem Export jedes Bundle je Plattform im Editor öffnen und prüfen, dass es die erwartete Szene enthält; Größe in MB und Datum je Bundle notieren. Der Build prüft das nicht selbst; sonst landen leere, alte oder vertauschte Bundles im Upload und der Fehler zeigt sich erst in der Brille. Inhalt dabei: vor dem Build mindestens das Dreifache der erwarteten Bundle-Summe an freiem Speicher (ein Build auf voller Platte kann ohne Fehlermeldung ein viel zu kleines Bundle mit leeren Texturen liefern), nach dem Build je Plattform Bundle-Größe höchstens 30 % neben der Vorversion, 0 Texturen mit Datengröße 0, Texturformat je Plattform aus dem Bundle gelesen (Android meist ASTC, Desktop DXT/BC; unkomprimierte Texturen nur klein und mit Begründung; Bundle-Kompression ist keine GPU-Texturkompression) sowie Aktivierungszustand, Selector-IDs und Collider-Layer von Spawnern und Selektoren aus dem gebauten Bundle statt aus der Editor-Szene (ein Spawner kann im Bundle noch EditorOnly sein).
- **Versionsschild und Änderungsliste.** Bei jedem Export steht eine sichtbare Versionsnummer mit Datum im Raum, und eine kurze Änderungsliste mit derselben Nummer liegt neben den Bundles in `Logs/`. Der Nutzer wird darauf hingewiesen, dass er jede neue Fassung neu hochladen muss; neue Bundles überschreiben alte mit gleichem Namen, und ohne Schild unterscheidet man sie nur am Änderungsdatum.
- **Blender- und Editor-Läufe (Fallstricke).** Jeden Headless-Blender-Schritt mit `--factory-startup` und `--python-exit-code 1` starten (ein Add-on-Traceback beim Beenden brach sonst den Gesamtbuild ab, obwohl das Modell stimmte; ohne den zweiten Schalter zählt ein Skriptfehler als Erfolg); die Python-Umgebung mit Abhängigkeiten liegt im Projekt, nicht im Temp-Ordner. Kopieren oder Löschen gemeinsam genutzter Animator-Controller vergibt neue GUIDs: Kopien je Version ablegen und die Referenzen der neuen und der vorigen Szene prüfen (die Vorversion verlor sonst ihre Animationen). Eine obsolete Unity-API in einem Editor-Skript (zum Beispiel `Component.renderer`) öffnet beim Kompilieren einen modalen Script-Updater-Dialog, der die Editor-Steuerung ohne Fehlerdatei anhält: nur aktuelle APIs verwenden.
- **Keine Upload- oder App-Anleitung im Skill.** Wie hochgeladen und die RAUM-App bedient wird (Upload-Dialog, Bereiche, Schalter, Menüs), steht nur im [RAUM Help Center](../core/reference/raum-help-center.md). Der Skill liefert Bundles, Upload-Ordner und Typ je Bundle und verweist dorthin; bei Unklarheit fragt er den Nutzer, statt einen Bereich zu raten.

## Red Flags

- Offene Szene per `git checkout`/`git reset` oder extern überschreiben, solange der Editor offen ist; Build-Request ohne vorherigen `unity_preflight.py` (und Bridge-Ping, falls eine Bridge installiert ist); zweiter Editor auf demselben Projekt.
- Rebuild in eine gelieferte Version; ein Bundle kopieren oder umbenennen, um eine Version zu „erzeugen“; „Zwischenstand“ dem Nutzer als Lieferung nennen.
- Unterordner je Plattform im Versionsordner; Bundle ohne Plattform im Dateinamen; Berichte oder Filme neben den Bundles statt in `Logs/`; Iterationen mit Versionssuffix, Dateien mit „Kopie“ im Namen oder Test- und Messdateien im Lieferordner (nur die finalen Dateien, eine je Asset und LOD mit stabilem Namen; der Rest in einen Archivordner außerhalb der Lieferung); Upload-Ordner innerhalb des Unity-Projekts; eine Plattformliste aus dem Gedächtnis statt aus `RAUM_MODE.md`.
- Bauen, weil der Auftrag „fertigstellen“ lautet, oder SDK-Update direkt vor dem Build einer eingefrorenen Version.
