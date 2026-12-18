# Szenen-Audit: Schema und Auswertung

Ein Szenen-Audit ist eine JSON-Datei, die ein Editor-Snippet aus der geoeffneten Szene schreibt. Sie ist die Grundlage fuer die Zaehlbelege (Umwelt, Nutzflaeche, Zimmer, platzierte Tools, Performance). Dieses Dokument legt nur das Schema und die Auswertung fest. Das Editor-Snippet, das die Felder liefert, steht in `scene-audit-exporter.md` (Namensblock und Laufbefehl in `scene-audit-exporter.sdk.md`) und ist **ungetestet**: es ist in Unity noch nicht gelaufen, die Auswertung ist nur mit Test-Eingaben belegt.

Ausgewertet wird mit zwei Skripten, beide lesen dieselbe Datei:

| Aufruf | Prueft |
|---|---|
| `python3 scripts/mesh_qa.py scene audit.json [--require <Liste>] [--check <Teil>] [--name <Name>] [--scene-file <Szene>] [--logs <Ordner>]` | Stempel, Zaehlungen, Zimmerliste, Budget (`render`), waehlbar nach Pruefteil |
| `python3 ../setup/scripts/host_prereq_check.py audit.json --require-types standard [--name <Name>] [--logs <Ordner>]` | Pflicht-Tools aus `tools[]` (Gruppen mit `|` fuer Alternativen) |

## Pruefteile und Berichtsname

Ohne `--check` misst `mesh_qa.py scene` alles in einem Lauf (Verhalten wie bisher). Mit `--check` (wiederholbar oder durch Komma getrennt) laufen nur die genannten Teile; die Stempelzeilen, die `Zaehlbeleg`-Zeilen und der Hash-Vergleich mit `--scene-file` stehen immer im Bericht.

| Pruefteil | Prueft |
|---|---|
| `counts` | die mit `--require` verlangten Zaehlungen (Standard-Liste, `--require=""` verlangt keine) |
| `room-names`, `room-doors`, `room-breakout`, `room-speakers` | Room Name, Tuer, Breakout Room, Speaker je Zimmer (FAIL) |
| `room-tools` | Zimmer ohne Tools (REVIEW, Eignung der Verteilung) |
| `rooms` | Alias fuer `room-names`, `room-doors`, `room-breakout`, `room-speakers` (ohne `room-tools`) |
| `budget` | `render` gegen das Budget aus dem Auftrag (nur REVIEW, nie FAIL) |
| `pbr` | PBR-Set je Material aus `materials[]` (nur mit `--check`, nie im Standardlauf) |
| `realscale` | Realscale: gemessene UV0-Kachel je Renderer gegen die angegebene Kachelgroesse des Materials (`--realscale-tolerance`, Standard 0,10) |
| `texel` | Mindest-Texeldichte: Texel je m gegen das Minimum der Klasse (`--render-scale`, Standard 1,0) |
| `static` | Static-Elemente: statische Renderer gegen den Batching-Pfad; `--batching static\|resident-drawer` ist Pflicht (ohne Angabe Exit 2) |
| `prefab` | Prefab statt Kopie (Heuristik): gleiches Mesh mit gleichem Material mehrfach ohne Prefab-Verbindung = REVIEW, nie FAIL |
| `uv1` | frei gestalten, UV1: je Mesh aus `meshes[]` genau zwei UV-Kanaele, UV1 ohne Ueberlappung (FAIL); Margin nur REVIEW (keine Zahl im Regeltext) |
| `sources` | frei gestalten, Quellen: je Material eine Quelle der Recherche (`materials[].quelle`), fehlt sie FAIL |

Die Modell-Teile (`pbr`, `realscale`, `texel`, `static`, `prefab`, `uv1`, `sources`) laufen nur, wenn sie mit `--check` genannt sind; der Standardlauf (ohne `--check`) misst sie nicht, damit alte Audits ohne `materials` und `renderers` gruen bleiben. Fehlt die Eingabe eines genannten Modell-Teils oder ist sie leer, ist der Lauf unbrauchbar (Exit 2).

Warum getrennt: Liegt das Budget ueber dem Ziel, ist ein Lauf mit allen Teilen REVIEW (Exit 3) und blockierte damit jede andere messbare Zeile, die denselben Bericht nennt. Jede Pruefung nennt deshalb nur den Lauf ihres Teils; nur die Budget-Pruefungen nennen `--check budget`. Ein Budget-Bericht mit `STATUS: REVIEW` ist REVIEW (Exit 3, mit quittierter Entscheidung des Auftraggebers Exit 0), kein FAIL; ein Bericht mit `STATUS: FAIL` bleibt ein Fehler.

Berichtsname: ohne `--name` heisst der Bericht `mesh_qa.txt` (alle Teile) oder `mesh_qa_<teile mit Bindestrich>.txt`; mit `--name X` heisst er `mesh_qa_X.txt` (Skript `host_prereq_check.py`: `host_prereq_check_X.txt`). Die Kopfzeile bleibt `# mesh_qa...` bzw. `# host_prereq_check...`, damit ein Pruefer den Bericht dem Skript zuordnen kann; nennt der Aufruf `--name X`, gilt nur genau dieser Bericht. Zwei Laeufe mit verschiedenem Namen ueberschreiben sich nie.


Exit-Codes beider Skripte: 0 PASS, 1 FAIL, 2 Eingabe fehlt, ist leer oder unvollstaendig (ein leerer Lauf ist nie gruen), 3 REVIEW (kein Fehler, aber eine offene Entscheidung des Auftraggebers).

## Felder

| Feld | Typ | Bedeutung |
|---|---|---|
| `schema` | Text | genau `raum-scene-audit/1` |
| `szene` | Text | Name oder Pfad der geprueften Szene, nicht leer |
| `szene_sha256` | Text | SHA-256 der Szenendatei (64 Hex-Zeichen), im Moment des Audits berechnet |
| `zeit` | Text | Zeitpunkt des Audits, ISO 8601 (zum Beispiel `2027-01-15T10:00:00+00:00`) |
| `counts` | Objekt | acht Zahlen >= 0, alle Pflicht: `skybox`, `ocean`, `reflection_probes`, `light_probes`, `audio_zones`, `speakers`, `interactions`, `event_targets_without_target`; daneben optional `interactions_total` |
| `rooms` | Liste | ein Eintrag je `VoiceZone`-Gruppe außer `Priority Low` (darf leer sein). Nur Einträge mit `breakout_room: true` (d. h. `privateRoom = true`) zählen als geschlossene Zimmer; offene Außen- oder Freiflächen behalten `privateRoom = false` (`breakout_room: false`) |
| `rooms[].name` | Text | Room Name, nicht leer |
| `rooms[].doors` | Zahl | Anzahl Tueren, mindestens 1 |
| `rooms[].breakout_room` | Wahrheitswert | `true`, wenn das Zimmer als Breakout Room eingerichtet ist |
| `rooms[].tools` | Zahl | Anzahl platzierter Tools im Zimmer (Verteilung) |
| `rooms[].speakers` | Zahl | Anzahl Speaker im Zimmer, mindestens 1 |
| `tools` | Liste | ein Eintrag `{"path": "...", "type": "<Typname>"}` je Spawner der ganzen Szene (gleiche Form wie das Spawner-Inventar), optional `room`, optional `prefab`, optional `selector` (nur bei einem Auswahl-Spawner: `{"id": "...", "override_tool_config": false, "offers": ["<Tool-Enum-Name>"], "offers_unnamed": [<Ganzzahl ohne Enum-Namen>]}`); `type` ist der Komponententyp, `prefab` der Name des Quell-Prefabs, wenn es eins gibt (die Pflicht-Tool-Pruefung vergleicht beide). Ein Auswahl-Spawner bietet Tools an und platziert keins: `selector.offers` nennt die angebotenen Tools (Eintraege mit `isActive`), `offers_unnamed` Werte, fuer die das Tool-Enum keinen Namen hat (zugleich in `not_measured`). Die Pflicht-Tool-Pruefung (`host_prereq_check.py --require-types`) zaehlt ein Angebot nicht als platziertes Pflicht-Tool; der Regeltext der Platzierung verlangt das platzierte Tool |
| `render` | Objekt | Messwerte der Szene |
| `render.triangles` | Zahl | Dreiecke der Szene, mindestens 1 |
| `render.draw_calls` | Zahl, optional | Draw Calls (Batches), **nicht** die Renderer-Zahl, LOD-Stufen nicht aufsummieren. Der Editor-Exporter schreibt es nicht: im Edit-Modus ohne gezeichneten Game-View-Frame ist die Statistik des Editors kein Messwert, das Feld steht in `not_measured`; das Budget meldet dann REVIEW "nicht gemessen". Ein Wert aus einer anderen Quelle (Play-Mode-Messung, Profiler) ist gueltig |
| `render.memory_mb` | Zahl | Speicher in MB |
| `render.basis` | Text, optional | Bezugsgroesse der Messung (zum Beispiel `scene` oder `view`); fehlt sie, schreibt der Bericht "nicht angegeben" |

`counts` zaehlt, was in der Szene steht. `counts.interactions` zaehlt nur aktive, eingeschaltete Komponenten; das optionale `counts.interactions_total` zaehlt alle, auch inaktive (ein Audit ohne das Feld bleibt gueltig). Eine Null ist ein gueltiger Messwert; ob sie ein Fehler ist, entscheidet die Auswertung (siehe unten) oder der Auftrag (eine Null ist nur gueltig, wenn der Auftrag das Bauteil nicht verlangt).

### Modell-Felder (optional, nur fuer die Modell-Teile)

| Feld | Typ | Bedeutung |
|---|---|---|
| `materials` | Liste | ein Eintrag je Material der Szene; Pflicht fuer `pbr` und `realscale` |
| `materials[].name` | Text | Materialname, eindeutig |
| `materials[].maps` | Objekt | Map je Slot, jeweils Dateiname oder `true`: `albedo`, `metallic_smoothness`, `occlusion`, `normal`, `emission` |
| `materials[].ao_in_albedo` | Wahrheitswert, optional | `true`, wenn die Occlusion in die Albedo gebacken ist (zaehlt als Occlusion, content-guide 2.6) |
| `materials[].emissive` | Wahrheitswert, optional | `true` bei leuchtendem Material: dann ist `maps.emission` Pflicht |
| `materials[].quelle` | Text | Quelle der Materialrecherche (Pflicht fuer `sources`) |
| `materials[].tile_size_m` | Zahl > 0 | Kachelgroesse in m, die die Textur real abbildet (Pflichtangabe; fehlt sie, ist das Maß „nicht verifiziert“ = FAIL) |
| `materials[].tile_size_origin` | `declared` oder `derived` | Herkunft von `tile_size_m`: `declared` = angegeben (Recherche), `derived` = Median der eigenen Renderer-Zeilen des Materials. Nur `declared` ist eine echte Groesse; fehlt das Feld (Audit der ersten Exporter-Fassung) oder steht `derived`, gilt das Maß als nicht verifiziert. Das Skript liest nie den Freitext `tile_size_source` |
| `meshes` | Liste | ein Eintrag je Mesh; Pflicht fuer `uv1` (`name`, `uv_channels` Zahl, bei zwei Kanaelen auch `uv1_overlap_ratio` Anteil ueberlappender UV1-Flaeche und `uv1_margin_px` kleinster Abstand der Inseln in Pixeln) |
| `renderers` | Liste | ein Eintrag je Renderer; Pflicht fuer `realscale` und `texel` |
| `renderers[].name` | Text | Name des Renderers |
| `renderers[].material` | Text | Name in `materials` |
| `renderers[].uv_tile_m` | Zahl > 0 | gemessen: Meter Geometrie, die eine UV0-Einheit (0 bis 1) ueberdeckt |
| `renderers[].texture_px` | Zahl > 0 | Kantenlaenge der Textur in Pixeln; fehlt bei Zeilen ohne Haupttextur |
| `renderers[].texture_state` | Text, optional | warum `texture_px` fehlt: `textured` (Haupttextur gefunden), `none` (Material ohne jede Textur, Vollfarbe, kein Befund), `unknown_base` (Material mit Texturen, aber keine in `_BaseMap` oder `_MainTex`); fehlt das Feld (altes Audit), sind beide Faelle nicht unterscheidbar |
| `renderers[].kopfabstand_m` | Zahl > 0, optional | kleinster Abstand, den der Kopf zur Flaeche erreicht; daraus folgt die Klasse |
| `renderers[].klasse`, `klasse_zitat` | Text, optional | Klasse A bis E mit Nutzer-Zitat, wenn kein Kopfabstand gemessen ist |
| `renderers[].static` | Wahrheitswert | `true`, wenn der Renderer statisch ist (Pflicht fuer `static` und fuer `bake_params_diff.py uniform`) |
| `renderers[].batching_static` | Wahrheitswert | Flag Batching Static gesetzt; Pflicht fuer die Pruefung `static` auf Pfad A |
| `renderers[].contribute_gi` | Wahrheitswert, optional | Flag Contribute GI gesetzt; beide Flags getrennt, damit ein Renderer nur mit Contribute GI erkennbar ist (alte Audits schrieben `static` als Oder beider Flags) |
| `renderers[].mesh` | Text | Name des Meshes; Pflicht fuer `prefab` |
| `renderers[].prefab` | Text oder leer | Prefab-Asset, mit dem der Renderer verbunden ist; leer oder fehlend = keine Verbindung (`prefab`) |
| `renderers[].lightmap_texel_per_m` | Zahl, optional | Lightmap-Dichte in Texel je m eines Renderers mit Contribute GI; `0` nur, wenn er keine Lightmap hat (Index kleiner 0 oder 65534/65535), fehlt der Wert, ist er nicht gemessen (kein Beleg fuer fehlende Lightmap; `bake_params_diff.py uniform`) |

**Grenzen einzelner Felder.** `meshes[].uv1_margin_px` ist auf einem 512 x 512 Raster gemessen und bei 6 Pixeln gedeckelt (`uv1_margin_capped: true`). Der Wert ist gesaettigt: in der Praxis liegen fast alle Meshes an der Kappe. Ein gedeckelter Wert heisst nur "mindestens 6", er trennt Meshes nicht und ist nie allein ein Bestanden oder Durchgefallen; die Auswertung `uv1` gibt ihn deshalb nur als REVIEW aus. `renderers[]` eines statisch gebatchten Renderers messen nur dessen eigenen Submesh-Bereich des gemeinsamen Meshes (Exporter-Dokument, Formeln).

Die Vergleichsdateien von `mesh_qa.py compare --check content` tragen `content` (`objects`, `materials`, `textures` als Namenslisten, Kopf des Scripts); `mesh_qa.py source` braucht keine JSON-Eingabe, nur die Quelldatei und den Hash vor der Arbeit.

Der Begehungs-Teil `floors` (Boden absolut plan) steht nicht in diesem Audit, sondern im Ergebnis der Begehung fuer `walkthrough_check.py --check floors` (Felder `floors.levels[]` mit `name`, `y_min`, `y_max` und `floors.transitions[]` mit `from`, `to`, `via`; Beschreibung im Kopf des Scripts).

## Auswertung `mesh_qa.py scene`

- **Unbrauchbar (Exit 2):** Datei fehlt oder ist leer, falsches `schema`, `szene`, `szene_sha256` oder `zeit` fehlt oder ist ungueltig, eine der acht Zaehlungen fehlt oder ist keine Zahl, `rooms` oder `tools` keine Liste, `render.triangles` fehlt oder ist kleiner 1.
- **FAIL (Exit 1):** eine Pflicht-Zaehlung ist 0 (`--require`, Standard: `reflection_probes,light_probes,audio_zones,speakers`; `--require=""` verlangt keine; `skybox` und `ocean` gehoeren in die Liste der Umwelt-Zaehlungen); ein Zimmer ohne Room Name, ohne Tuer, ohne Breakout Room oder ohne Speaker; mit `--scene-file` ein Szenen-Hash, der nicht zu `szene_sha256` passt (das Audit ist veraltet, neu erzeugen).
- **Modell-Teile (nur mit `--check`):** `pbr` FAIL fuer eine fehlende Base Color, Metallic-Smoothness oder Occlusion (bei `emissive` auch Emission), REVIEW fuer eine fehlende Normal Map. `realscale` FAIL bei Abweichung ueber 10 % (Konstante `REALSCALE_TOLERANCE` in `mesh_qa.py`, mit `--realscale-tolerance` ueberschreibbar) gegen eine **angegebene** Kachelgroesse (`tile_size_origin: declared`). Ein Material mit Texturen und ohne angegebene Groesse (nur abgeleitet oder ohne `tile_size_m`), das eine gemessene Zeile benutzt, ist **einmal je Material** FAIL „Maß nicht verifiziert“ mit der Zeilenzahl, nie je Zeile und nie als Prozent gegen den Median (ein Median der eigenen Zeilen prueft nur die Konsistenz); streuen die Zeilen eines solchen Materials ueber die Toleranz, kommt dazu eine REVIEW-Zeile je Material nur zur Information. `realscale` und `texel` zaehlen Zeilen ohne Textur (`texture_state: none`, auch wenn die Zeile einen UV-Wert traegt) nur (bei `realscale` mit der Zahl der Materialien ohne jede Textur) und melden Zeilen mit Texturen ohne erkannte Basis-Map (`unknown_base`, auch mit UV-Wert) sowie, bei einem Audit ohne `texture_state`, Zeilen ohne Messwert als REVIEW je Material; eine einzelne nicht messbare Zeile ist nie Exit 2, nur wenn keine Zeile messbar ist. `static` auf Pfad A FAIL fuer einen statischen Renderer ohne `batching_static` und ohne Contribute GI (Pfad B zaehlt das fehlende Flag nicht), REVIEW mit Anzahl fuer statische Renderer nur mit Contribute GI und ohne Batching Static (ob das fuer Pfad A als statisch gilt, ist eine offene Entscheidung des Auftraggebers, nicht gewertet), REVIEW fuer ein Material, das kein weiterer statischer Renderer teilt, und fuer eine Szene ohne statischen Renderer; `prefab` nur REVIEW. `texel` FAIL unter dem Klassen-Minimum, REVIEW bei unbekannter Klasse (kein `kopfabstand_m`, kein `klasse` mit `klasse_zitat`); die Klasse folgt dem Kopfabstand zur naeheren (strengeren) Klasse, das Minimum ist die dem Rechenwert naechste Zweierpotenz (Formel `texel_minimum()` aus Panel und Render-Scale, Herleitung und Tabelle in `lookdev/reference/visual-quality.md`). Fehlende oder leere Eingabe: Exit 2.
- **REVIEW (Exit 3):** das Budget. Es ist **nie** ein FAIL, weil die Bezugsgroesse (ganze Szene, Sichtfeld, Zielgeraet) offen ist und jede Ueberschreitung eine Entscheidung des Auftraggebers bleibt. Zusaetzlich REVIEW: ein Zimmer ohne Tools (Eignung der Verteilung) und ein nicht gemessener Budget-Wert (`draw_calls`, `memory_mb` fehlen).

### Budget

Richtwerte (Ziel, daneben die Ablehnungsgrenze); das Budget des Auftrags geht vor.

| Messwert | Ziel (darunter) | Ablehnungsgrenze (darueber) |
|---|---|---|
| Dreiecke (`render.triangles`) | 75 000 | 1 000 000 |
| Draw Calls (`render.draw_calls`) | 100 | 1 500 |
| Speicher (`render.memory_mb`) | 250 MB | 750 MB |

Erreicht ein Wert das Ziel nicht, ist das ein REVIEW "transparent dokumentieren". Liegt er ueber der Ablehnungsgrenze, ist es ein REVIEW "Optimierung noetig oder Entscheidung des Auftraggebers", jeweils mit Quelle im Text. Der Bericht gilt erst, wenn der Nutzer jede REVIEW-Zeile quittiert hat; die Quittung prueft das Skript nicht.

Kontext, nicht Pruefschwelle: Meta nennt fuer Quest 2 rund 0,75 bis 1 Mio und fuer Quest 3 rund 1,3 bis 1,8 Mio Dreiecke je Frame (Herstellerangaben, nicht im Volltext geprueft; Draw-Call-Angaben dort widerspruechlich). Diese Zahlen duerfen als Hinweis im Bericht stehen, sie ersetzen das Budget des Auftrags nicht.

## Auswertung `host_prereq_check.py --require-types`

Jede durch Komma getrennte Gruppe braucht mindestens einen Spawner, dessen Typ zu einer ihrer Alternativen passt (Typnamen ohne Präfix, ohne Gross-/Kleinschreibung und Unterstriche verglichen). `standard` ist nur eine Voreinstellung fuer Auftraege, die den vollen Tool-Satz der Nutzflaeche verlangen: Archive, Music Box, Leiter, Bin, Wool Ball, Weather Station. RAUM-Tools werden nach Bedarf des Auftrags platziert; dann werden nur die verlangten Typen genannt (zum Beispiel `--require-types Bin`). Die Typnamen je Gruppe laut SDK-README, das Präfix und den Umgang mit einem neuen Typ nennt `scene-audit-schema.sdk.md`.

FAIL (Exit 1) mit einer Zeile `FEHLER: Pflicht-Tool fehlt: <Gruppe>` je fehlender Gruppe. Leeres Inventar oder fehlende Datei: Exit 2. Fehlen `szene`, `szene_sha256` oder `zeit` im Inventar, ist das Ergebnis REVIEW, weil der Zaehlbeleg dann keiner Szene zugeordnet ist.

## Bericht (Kopfzeilen)

Beide Skripte beginnen den Bericht mit den drei Stempelzeilen, danach je Zaehlung eine Zeile, am Ende die Zeile `STATUS: PASS|FAIL|REVIEW`:

```
Szene: <szene>
Szene-Hash: <szene_sha256>
Zeit: <zeit>
Zaehlbeleg <Name>: <n>
```

Ein Pruefer rechnet den SHA-256 der Szenendatei neu, vergleicht ihn mit `Szene-Hash:` und lehnt einen Bericht ab, der aelter ist als die Szene. Ein Zaehlbeleg ohne diese drei Zeilen ist kein Beleg. `--scene-file` macht denselben Hash-Vergleich schon im Skript.


## Offen

- Der Lauf des Editor-Snippets `scene-audit-exporter.md` in Unity: es ist geschrieben und gegen die Unity-6-Referenzassemblies uebersetzt, in dieser Fassung noch nicht ausgefuehrt (`Status: ungetestet`). Offen bleiben: ob die Fassung fehlerfrei laeuft (neu und ungelaufen: `tile_size_origin`, `toolExtraTypeNames`, `tools[].selector` mit dem Lesen von `toolList` ueber ein SerializedObject), ob `localToWorldMatrix` gebatchter Renderer die Eckpunkte des gemeinsamen Meshes in den Weltraum bringt, und alle Typnamen-Listen (Heuristik).
- Felder, die der Editor nicht messen kann (`ao_in_albedo`, nur als Angabe, `quelle`, `klasse`, `klasse_zitat`, `kopfabstand_m`, ein `tile_size_m` ohne Angabe oder mit weniger als zwei Zeilen; ein abgeleitetes `tile_size_m` steht mit `tile_size_origin: derived` und ist nicht verifiziert) fehlen im Audit und stehen in dessen Liste `not_measured`; das Gate meldet sie laut (Exit 2, FAIL oder REVIEW), nie als PASS. Die Ableitung von `tile_size_m` und die Formeln von `uv_tile_m`, `texture_px` und `lightmap_texel_per_m` stehen im Exporter-Dokument.
- `pbr` und Materialien ohne Textur (bewusste Flächenfarbe, Unlit-/Emissive-Indikatoren, prozedurale ShaderGraph-Materialien): laut [visual-quality.md](../../lookdev/reference/visual-quality.md) sind bewusst dokumentierte texturlose Materialien `REVIEW` statt `FAIL`, auch wenn `mesh_qa.py --check pbr` fehlende Maps zunächst strikt meldet (Dokumentation + Quittung erforderlich).
- `realscale` braucht fuer jedes Material mit Textur eine angegebene Kachelgroesse (`declaredTileSizeM` aus der Recherche, `tile_size_origin: declared`); ohne sie bleibt das Maß „nicht verifiziert“ (ein Median der eigenen Zeilen ersetzt es nicht).
- Ein Auswahl-Spawner (`tools[].selector`) bietet Tools an; ob ein Angebot fuer die Verteilung der Tools im Zimmer zaehlt (`rooms[].tools`), regelt kein Text und bleibt eine Quittung des Nutzers. Fuer die Pflicht-Tool-Pruefung zaehlt es nicht.
- Schwellen fuer die Zimmer-Verteilung (wie viele Tools je Zimmer) gibt es nicht; sie bleibt eine Quittung des Nutzers.
- Zimmer-Pruefungen `room-doors` und `room-speakers`: `SdkAudit` listet in `rooms[]` jede `VoiceZone` ausser `Priority Low`, aber nur Eintraege mit `breakout_room: true` (`privateRoom = true`) zaehlen als geschlossene Zimmer; offene Aussen- oder Freiflaechen behalten `privateRoom = false` (`breakout_room: false`).
- Die Bezugsgroesse des Budgets (Szene, Sichtfeld, Zielgeraet) bleibt offen und steht im Auftrag.
