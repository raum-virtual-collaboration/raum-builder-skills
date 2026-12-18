# Blender-Snippet: Begehung am 3D-Modell

**Szene in Unity gebaut (kein `.blend`)?** Dann die getestete Unity-Fassung: `../../setup/reference/unity-audit-snippets.sdk.md`.

Referenz für die Begehungsprüfung. Das Snippet läuft in Blender (Hintergrundmodus genügt) gegen das **gespeicherte `.blend`**, nicht gegen einen GLB-Rückimport, und schreibt `walkthrough.json`, das [walkthrough_check.py](../scripts/walkthrough_check.py) auswertet. Es ist **nicht getestet** (keine Blender-Testpflicht); Quelle der Verallgemeinerung ist ein Begehungsskript aus einem früheren Projekt (nur als Vorbild lesen, nicht kopieren).

## check

Auf einem Raster von höchstens 0,25 m begehbare Flächen abtasten (Stufe <= 0,2 m, Kopfhöhe 2,10 m als Hinweis, Augenhöhe 1,62 m nach [avatar-standard.md](../../../shared/core/reference/avatar-standard.md)), von einem Startpunkt aus per Flood-Fill alle Räume erreichen. Die Raumliste kommt aus dem Plan oder den Raum-Objekten des Modells: `rooms.total` ist ihre Anzahl und muss mindestens 1 sein, eine Begehung ohne Raum ist kein Beleg. Wand und Glas blockieren, Terrain zählt als Hindernis (Fels ausblenden gab falsch-positive Erreichbarkeit), LOD-Varianten nicht als Geometrie zählen. Jede Kante mit mehr als 1 m Fall per horizontalem Strahl auf Barriere prüfen (Tasthöhe 2 cm unter Sollhöhe), nicht aus Zonenkanten ableiten. Unsichtbare Sicherheits-Collider mitprüfen.

## expect

`walkthrough.json` in genau diesem Schema; `walkthrough_check.py` endet mit Exit 0 oder 3 (3, weil der Messbezug der Kopfhöhe offen ist; jeder andere Verstoß ist Exit 1 oder 2):

```json
{
  "params": {"grid": 0.25, "stepHeight": 0.2, "headClearance": 2.1, "eyeHeight": 1.62},
  "rooms": {"total": 12, "reached": 12, "unreachable": []},
  "dropEdges": {"over1m": 24, "withoutBarrier": 0}
}
```

`rooms.reached` ist die Zahl der tatsächlich betretenen Räume; `reached` + Länge von `unreachable` muss `total` ergeben, sonst Exit 2, und `reached` 0 ist FAIL (kein „26/26 OK“ ohne betretenen Raum).

Eine Stichprobe (Abtastung höchstens 0,35 m) ist kein Capsule-Sweep und kein Locomotion-Test: die Grenze im Bericht benennen. Gleiche Messung vor und nach einer Geometrieänderung (zum Beispiel Treppe), damit die Regressionsprüfung vergleichbar bleibt.

**Echte Bodenhöhen statt Interpolation:** Auf Podesttreppen die Bodenhöhe je Rasterzelle per Strahl gegen die Geometrie messen. Eine lineare Höheninterpolation zwischen End-Knoten der Wege lieferte dort Fehlalarme (Stufenkanten). Öffnungen, Geländer und Decken ebenfalls gegen die Geometrie prüfen, nicht gegen Planmaße. Beleg: Inbox-Befund `topic:locations-architecture-route-audit` (Projekt nicht benannt); das Snippet oben tastet bereits per Raster, die Interpolationsgrenze bei Wegknoten ist die Ergänzung.


# Asset-QA erzeugter Assets

Umgedrehte Faces, Z-Fighting, Dreiecksanzahl (Blender, Maya, generierte Assets).

Status: ungetestet (kein Host-Lauf)

Gilt für jedes erzeugte oder generierte Asset (Blender, Maya, Meshy u. a.), bevor es verwendet wird. Die Messung schreibt `asset.json`, [mesh_qa.py](../scripts/mesh_qa.py) `asset` wertet absolut aus (kein Vorversions-Vergleich). Grenzen: Überlappung zählt bei Normalen unter 1 Grad Abweichung, Ebenenabstand unter 0,1 mm (Weltraum) und echter Flächenüberdeckung; Kantenberührung zählt nicht. Eine saubere Messung beweist kein gutes Aussehen (PROXY).

## check

```bash
# Blender (Hintergrundmodus): misst alle Mesh-Objekte der Szene in Weltkoordinaten
blender --background asset.blend --python skills/locations/architecture/scripts/mesh_qa.py -- measure-asset asset.json blender
# Prüfung (Exit 0 PASS, 1 FAIL, 2 unbrauchbar, 3 REVIEW)
python3 skills/locations/architecture/scripts/mesh_qa.py asset asset.json --tris-max 10000 --logs $LOGS
```

`--tris-max` ist der im Auftrag geforderte Höchstwert; ohne Wert gibt es nur die Zahl und eine REVIEW-Zeile (das Dreiecksbudget kommt aus dem Auftrag).

## Maya (maya.cmds / OpenMaya)

In Maya im Script Editor (Python) oder über `script_execute` des Maya-MCP ausführen; schreibt dasselbe JSON:

```python
import json, math
import maya.cmds as cmds
import maya.api.OpenMaya as om

def measure_maya(asset, out, tool=None, angle_deg=1.0, plane_m=0.0001):
    cos_limit, objects = math.cos(math.radians(angle_deg)), []
    for shape in cmds.ls(type="mesh", noIntermediate=True, long=True):
        sel = om.MSelectionList(); sel.add(shape)
        fn = om.MFnMesh(sel.getDagPath(0))
        tris = sum(fn.polygonVertexCount(i) - 2 for i in range(fn.numPolygons))
        normals = [fn.getPolygonNormal(i, om.MSpace.kWorld) for i in range(fn.numPolygons)]
        def center(i):
            ids = fn.getPolygonVertices(i)
            return sum((om.MVector(fn.getPoint(v, om.MSpace.kWorld)) for v in ids), om.MVector()) / len(ids)
        centers = [center(i) for i in range(fn.numPolygons)]
        # Umgedreht: Maya meldet inkonsistente Nachbarn über polyInfo (Face-Orientierung je Kante) bzw. Normalen gegen den Schwerpunkt
        # eines geschlossenen Meshes: Normale zeigt zum Schwerpunkt hin = nach innen.
        closed = cmds.polyInfo(shape, nonManifoldEdges=True) is None and not cmds.polyInfo(shape, laminaFaces=True)
        edges_open = len(cmds.polyListComponentConversion(cmds.polyInfo(shape, nonManifoldEdges=True) or [], toEdge=True))
        centroid = sum(centers, om.MVector()) / max(len(centers), 1)
        flipped = sum(1 for n, c in zip(normals, centers) if closed and n * (c - centroid) < 0)
        # Koplanar: gleiche Normale (< angle_deg), Ebenenabstand < plane_m; Flächenüberdeckung prüfen (Face-Paare per Raster auf den Zentren gruppieren)
        overlapping, grid = set(), {}
        for i, c in enumerate(centers):
            grid.setdefault((round(c.x / 0.01), round(c.y / 0.01), round(c.z / 0.01)), []).append(i)
        for cell in grid.values():
            for a in cell:
                for b in cell:
                    if a < b and abs(normals[a] * normals[b]) >= cos_limit and abs((centers[b] - centers[a]) * normals[a]) <= plane_m:
                        overlapping.update((a, b))  # Zentren im selben Raster-Feld = Überdeckung angenommen, in Maya Sichtprüfung
        objects.append({"name": cmds.listRelatives(shape, parent=True)[0], "triangles": tris, "flippedFaces": flipped,
                        "overlappingFaces": len(overlapping), "nonManifold": len(cmds.polyInfo(shape, nonManifoldEdges=True) or []),
                        "openEdges": edges_open, "closed": bool(closed)})
    data = {"asset": asset, "source": "maya", "objects": objects}
    if tool:
        data["tool"] = tool
    json.dump(data, open(out, "w"), indent=2)
```

Die Maya-Variante ist eine Näherung (Schwerpunkt-Test für „nach innen", Zentren-Raster statt exakter Flächenüberdeckung): konkave Meshes können falsch-positive Treffer liefern, deshalb im Bericht die Methode nennen und Treffer in Maya ansehen.

## Generierte Assets (z. B. Meshy)

GLB oder FBX in einer leeren Blender-Szene importieren (`bpy.ops.import_scene.gltf(filepath=...)` bzw. `bpy.ops.import_scene.fbx(filepath=...)`), speichern und den Blender-Aufruf oben mit `generated` und dem Werkzeug als vierten Parameter ausführen (`... -- measure-asset asset.json generated meshy`). Generierte Meshes bringen häufig doppelte Schalen und umgedrehte Faces mit; die Zählung nach dem Import ist der Beleg, nicht die Vorschau.

## Koplanare Überdeckungen je Detailstufe

Benachbarte Bauteile (zusammengesetzte Profile, Leisten, Rahmen) dürfen sich an ihren Stoßkanten nicht in derselben Ebene durchdringen; die Flächen flackern, und der Fehler erscheint oft erst beim Wechsel der Detailstufe. Kürze solche Profile an der Stoßkante und bewahre dabei Außenmaße, Anschlusspunkte und Kollisionsformen.

Messung: je Detailstufe die Dreieckspaare benachbarter Bauteile zählen, die eine gemeinsame Fläche in derselben Ebene haben; nach der Korrektur null unbeabsichtigte Überlappungen. Die Zählung ist eine Prosa-Anweisung für das Modellierwerkzeug; es gibt dafür kein Skript.

**Deckungsgleiche Flächen verschiedener Teile (Ergänzung).** Zwei Flächen auf exakt derselben Höhe (etwa Deck und Rumpf, Steg und Boden) nie deckungsgleich legen; mindestens 1 cm bis 2 cm Abstand halten. In der Brille flackert es hart, im Editor-Bild sieht man es kaum, und der SDK-Check meldet es nicht. Messung: alle Renderer-Paare mit überlappenden Grenzvolumen in der Grundfläche und einem Oberkanten-Abstand unter 1 cm auflisten; die Liste muss leer sein (eine Prosa-Anweisung, es gibt dafür kein Skript).

## Messungen aus der Praxis

- **Umgedrehte Faces nach Skriptbau in Blender.** Nach jeder Spiegelung oder Achsumrechnung von Vertices zuerst `bm.normal_update()` und dann `bmesh.ops.recalc_face_normals` aufrufen (ohne `normal_update` rechnet `recalc_face_normals` mit veralteten Normalen und dreht nichts um) und jedes geschlossene Teil vor dem Export auf ein positives Volumen prüfen (`calc_volume(signed=True)` je Teil, null Teile mit Volumen unter 0). RAUM zeichnet nur Vorderseiten: innen nach außen gedrehte Teile wirken durchsichtig und kaputt.
- **Platzierte Teile sichtbar.** Nach dem Bauen je Renderer den Anteil des Grenzvolumens über Boden- und Wasserhöhe messen (mindestens 50 %, Ausnahmen begründen) und im Vorschaubild gegenprüfen; ein Pfosten braucht sichtbare Höhe über dem Steg, ein fast ganz im Boden oder Wasser steckendes Teil ist für den Nutzer nicht da.
- **Beschriftungen lesbar.** Jedes Schild so ausrichten, dass seine lesbare Seite (bei der Text-Mesh-Komponente die −Z-Seite) zum Betrachter zeigt; Vorschaubild aus Augenhöhe 1,62 m vor jedem Schild, null gespiegelte oder verdeckte Texte.
- **Importierte FBX in Realgröße und mit Lightmap-UVs.** Nach dem Import die reale Größe eines Referenzteils prüfen (höchstens 5 % Abweichung vom Sollmaß); kommt ein Würfel von 1 m als 1 cm an, im Importer den Skalierungsfaktor 100 setzen. *Generate Lightmap UVs* einschalten, wenn die Datei keine zweite UV-Spur hat (sonst werden gebackene Schatten fleckig; bei statischen Objekten darf `mesh.uv2` nicht leer sein).
- **Blender-FBX mit nur einem Mesh (Fallstrick).** Enthält die Datei nur ein Mesh, trägt der Wurzelknoten den Dateinamen, und eine Materialzuordnung über Objektnamen greift nicht: Materialien beim Import über `sharedMesh.name` zuordnen, sonst bleiben Modelle grau.
- **Absturzkanten aus der Begehung.** Umwehrungen nicht aus Zonenkanten ableiten (Lücken und Fehlplatzierungen), sondern aus der Begehung: horizontale Strahlen an jeder Kante mit mehr als 1 m Fall, Tasthöhe 2 cm unter der Sollhöhe (sonst werden 1,10 m hohe Brüstungen verfehlt). Die Umwehrung über die Durchläufe akkumulieren lassen, sonst oszilliert sie.
- **Koplanar-Detektor meldet nur, was er kennt.** Ein Rechtecktest mit 0 m² ist kein Nachweis für den ganzen Bau; der Bericht nennt die geprüften Flächentypen (Rechteck, gekrümmt, Polygon) und die ungeprüfte Restliste, gegenläufige Kontaktflächen werden separat aufgelistet.
- **Sicherheits-Collider getrennt vom Geländer.** Ein Strahl geht durch ein Geländer mit Zwischenraum, während der unsichtbare Collider den Avatar blockiert. Beide getrennt messen: Collider-Sweep mit der Avatar-Kapsel (Breite 0,6 m, Höhe 1,62 m nach avatar-standard.md) an jedem Zugang.
