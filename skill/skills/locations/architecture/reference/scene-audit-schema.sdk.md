# Szenen-Audit: Spawner-Typen der RAUM-Tools (Creator SDK)

Ergänzung zu `scene-audit-schema.md`, Abschnitt „Auswertung `host_prereq_check.py --require-types`“: die Typnamen, gegen die `tools[].type` und `tools[].prefab` des Szenen-Audits geprüft werden. Im Audit steht eine Zeile als `{"path": "...", "type": "<Komponententyp>", "prefab": "Spawner_..."}`; `prefab` fehlt, wenn die Komponente an keinem Prefab hängt.

Der Exporter erkennt ein Tool an der Basistypen-Kette: eine Komponente ist ein Tool, wenn die Basisklasse `ToolSpawnerBase` in der Kette liegt (Vererbung, in der README nicht belegt; der Name steht dort nur als Feldtyp von `MusicSpeakerSpawner.station`) oder wenn ihr Quell-Prefab mit `Spawner_` beginnt. Ein Namensende genügt nicht: `GrabbableSpawner` ist kein Tool.


Jede Gruppe braucht mindestens einen Spawner, dessen Typ oder Prefab zu einer ihrer Alternativen passt, oder dessen Komponententyp laut der Tabelle unten zu der Gruppe gehört (Namen ohne Präfix `Spawner_`, ohne Gross-/Kleinschreibung und Unterstriche verglichen). `standard` ist nur eine Voreinstellung fuer Auftraege, die den vollen Tool-Satz der Nutzflaeche verlangen; RAUM-Tools werden sonst nach Bedarf platziert und nur die verlangten Typen genannt:

| Gruppe | Typ(en) laut SDK-README (Stand API Level 7) |
|---|---|
| Archive | `Spawner_Archiv` |
| Music Box | `Spawner_MusicStation`, `Spawner_MusicStationDouble` |
| Leiter | `Spawner_Ladder` |
| Bins | `Spawner_Bin` |
| Wool Ball | `Spawner_Woolknot` |
| Weather Station | `Spawner_WeatherStation` |

Ein Mini Archive ist ein Archiv mit weniger Schubladen (`drawerCount`) und hat kein eigenes Bauteil; es zaehlt als `Spawner_Archiv`. Das Angebot eines Auswahl-Spawners (`Spawner_ToolSpawner`, `tools[].selector`) zaehlt nicht als platziertes Tool je Zimmer.

## Komponententyp zu Tool-Gruppe

Die eine Tabelle, nach der der Prüfer (`COMPONENT_GROUPS` in `host_prereq_check.py`, vom Test auf Gleichheit geprüft) einen Komponententyp einer Gruppe zuordnet. Ein Typ ohne Zeile zählt für keine Gruppe. Namen, die die README nicht kennt, tragen die Marke „in der README nicht belegt“.

| Komponententyp | Gruppe | Beleg |
|---|---|---|
| `ArchiveSpawner` | `Spawner_Archiv` | README, Abschnitt ArchiveSpawner |
| `MusicStationSpawner` | `Spawner_MusicStation` | in der README nicht belegt |
| `MusicStationDoubleSpawner` | `Spawner_MusicStationDouble` | in der README nicht belegt |
| `BinSpawner` | `Spawner_Bin` | in der README nicht belegt |
| `WoolKnotSpawner` | `Spawner_Woolknot` | in der README nicht belegt |
| `WeatherStationSpawner` | `Spawner_WeatherStation` | in der README nicht belegt |
| `LadderSpawner` | `Spawner_Ladder` | in der README nicht belegt; erbt `ToolSpawnerBase`, Prefab `Spawner_Ladder` |
| `SpawnLocationSpawner` | keine | in der README nicht belegt; kein RAUM-Tool |
| `ToolSelectorSpawner` | keine | README: generischer Spawner, die Felder (`id`, `selectorOffset`, `probePivot`, `overrideToolConfig`, `toolList`) nennen kein platziertes Tool; er bietet Tools an (`toolList`, `isActive`) und platziert keins. Der Exporter schreibt das Angebot in `tools[].selector`; die Tool-Prüfung zählt es nicht (der Regeltext der Platzierung verlangt „platziert: <Tool>“, ein Auswahl-Spawner ist kein platziertes Tool) |


Die Leiter (`Spawner_Ladder`) hat den Komponententyp `LadderSpawner` (Basisklasse `ToolSpawnerBase`); ein Quell-Prefab `Spawner_Ladder` wird weiter über den Prefab-Namen gefunden.
