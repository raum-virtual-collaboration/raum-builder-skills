# Modellierung: Formsprache und Geometrie-Workflow

Regeln für das Ergänzen oder Umbauen von Location-Geometrie (Böden, Terrassen, Dächer, Aussparungen) im Bestand: Form vor Mesh, Mesh-Workflow, Mesh-QA, Naturstein und Terrain, Neubau, Budget-Messpraxis.

## 1. Form vor Mesh

**Es gibt keine generelle Formregel.** Trifft man auf eine Form, gilt die Regel für diesen Formtyp; ist der Formtyp unbekannt, den Nutzer fragen oder aus dem Briefing ableiten und die Regel mit Beleg ergänzen. Feste Grundsätze:

- **Harte Ecken bleiben hart.** Tangenz (G1) gibt es nur innerhalb zusammenhängender Rundungen; ein pauschaler Blend über alle Übergänge ist ein Fehlversuch.
- **Grundrisse aus Kreisen und Bögen** entstehen aus geometrischen Grundkörpern: Kreise und Geraden laufen über tangentiale Blendkreise ineinander, der Blendradius leitet sich aus dem Bestandsverhältnis ab. Keine Freiformen, keine Spline- oder Offset-Kurven, keine Skalierung einer bestehenden Kontur.
- **Natürliche Formen** (Fels, Terrain, Naturstein) haben eigene Regeln, siehe [§4](#4-naturstein-fels-und-terrain); die Kreis-/Bogenregel gilt dort nicht.
- **Organisch-brutalistische Formen** folgen dem Briefing und der freigegebenen Skizze, nicht den Kreisen.

## 2. Vorgehen bei jeder Grundriss-Änderung

1. **Analyse:** Bestandskonturen (Dach, Böden, Terrasse, Aussparungen) als geschlossene Loops aus dem Mesh ziehen (Randkanten der nach oben zeigenden Flächen) und in Kreisbögen und Geraden zerlegen. Mittelpunkte, Radien und Verhältnisse (Blend zu Grundkörper) tabellieren.
2. **Konstruktion:** Neue Kontur nur aus diesen Grundkörpern: Kreise beibehalten, kopieren oder um Δ verschieben; zwischen zwei Kreisen einen tangentialen Blendkreis rechnen (Mittelpunkt auf der Mittelsenkrechten, |F−C1| = r1 ± rw, |F−C2| = r2 ± rw). Innere Kanten am Gebäude bleiben unverändert.
3. **Prüfung:** Tangentenwinkel an jedem Übergang rechnerisch unter 0,5°; Profiltabelle Halbbreite über z; Freiräume zu Spawnern und Tools messen; harte Regeln (Ankerhöhen, Anschlüsse) gegen die Liste prüfen.
4. **Beleg vor dem Mesh:** Draufsicht mit Konstruktionskreisen, Tangentenpunkten und Profil (HTML/SVG oder Render). Erst nach Freigabe dieser Skizze das Mesh bauen.

## 3. Mesh-Workflow (Reihenfolge ist Pflicht)

Modell → UV (UV0 planar/atlas, UV1 nahtlos: planare Deckfläche als ein Chart, Wände als Streifen) → Import/Asset (neues Mesh-Asset, `UploadMeshData`, Collider neu zuweisen) → Material/Texturen → Setup (Spawner, Props, GI-Flags) → Check (Instruktions-Ledger, Raycast-/Flächenbilanz, Unlit-Render) → **Bake nur auf Anweisung oder als letzter Schritt vor dem AssetBundle-Build**.

Technische Fallen: Ein per API gebautes Mesh kann im Editor mit veraltetem GPU-Puffer oder mit einer Lightmap alter UV2 dargestellt werden (fehlende Flächen, Streifen). Erst CPU-Bilanz (Flächen nach oben/unten, Raycasts) und ein Unlit-Render entscheiden, ob die Geometrie stimmt; bei Widerspruch neues Mesh-Asset anlegen statt am alten Objekt zu flicken. Ring-/Aussparungs-Meshes nie skalieren, sondern die betroffene Kontur verschieben.

### Mesh-QA jenseits „keine Nullflächen"

„Keine Nullflächen/Doppelflächen/offene Meshes" ist notwendig, aber nicht hinreichend. Zusätzlich prüfen:

- **Pauschaler Bevel + Smooth zerstört Grate.** Ein Bevel samt Smooth-Shading auf einer ganzen Hülle erzeugt glatte Kanten über 35°, Sliver-Dreiecke (Kriterium: längste Kante² / doppelte Fläche > 1000) und Kanten unter 0,1 mm. Fix: Grate scharf lassen, nur gezielte Fasen (Größenordnung 3 mm), Formprüfung ohne Texturen vor Material und Bake.
- **Polygonextrusion mit Löchern.** Earcut lässt kollineare Punkte aus; punktberührende Loch-/Außenkonturen erzeugen vertikale Kanten mit vier Flächen. Seitenwände nur aus tatsächlichen Triangulationsrandkanten bauen, Flächenbilanz plus unabhängige BMesh-Prüfung; Micro-Necks trennen oder schließen statt Normalen neu zu rechnen; koplanare Böden vor der Extrusion vereinigen. Ziel: 0 offene Kanten, 0 degenerierte Flächen, 0 lose Vertices.
- **Ring-/Aussparungsmesh.** Deckfläche per Ear-Clipping mit Brücken, Randwände explizit als Streifen, Kiesscheiben als zweites Submesh; Vertexzahl/Flächenbilanz plus Raycasts als CPU-Nachweis. UV0 Deckfläche planar (1 m = 1 Kachel), Wände nach Bogenlänge × Höhe (planar auf Wänden gibt Streifen), UV1 eigene nahtlose Belegung statt `GenerateSecondaryUVSet` (Chart-Nähte), Wrap-Naht an die unsichtbarste Stelle.
- **Asset-QA vor der Verwendung.** Jedes erzeugte oder generierte Asset (Blender, Maya, Meshy u. a.) bekommt vor der Verwendung einen Asset-QA-Bericht: `mesh_qa.py asset asset.json --tris-max <Auftragswert>` prüft umgedrehte Faces (FAIL), übereinanderliegende Faces als Z-Fighting-Flimmern (FAIL) und die Dreiecksanzahl gegen den geforderten Wert (FAIL bei Überschreitung, ohne Wert nur REVIEW, das Budget kommt aus dem Auftrag); Messung und Maya-Variante in [model-qa-snippets.md](model-qa-snippets.md) (ungetestet, kein Host-Lauf).
- **Prüfschwellen mit Abstand zur Sollhöhe.** Eine Schwelle `< 0.2f` gegen einen Sollwert von exakt 0.2 meldet alle Proben als „außerhalb"; Toleranz `< 0.19f` verwenden.
- **Boolean-Solver verweigern nicht-manifolde Cutter still** (nur Log-Warnung): ein Cutter blieb mit dem MANIFOLD-Solver wirkungslos, erst EXACT griff. Terrain stattdessen deterministisch absenken (Klemmraster aus dem Plan: Böden, Wege, Treppen).
- **Koplanar vermeiden durch Konstruktion.** Jede sichtbare Fläche besteht aus genau einem Bauteil: die Außenwand als durchgehende Schale, Decken enden an der Wandinnenseite, Profile stoßen aneinander statt sich zu durchdringen, Aufgesetztes (Zarge, Trog, Leiste, Gitterrost) steht mindestens 10 mm ab oder sitzt in einer Nut. Ein Detektor findet Flimmerbänder nur, die Konstruktion verhindert sie.
- **Funktionsbauteile nie nur als Hülle (Red Flag).** Ein Aufzug oder ein vergleichbares Funktionsbauteil wird gegen eine Teileliste geprüft, nicht gegen die Hülle: Kabine mit Boden, Wänden, eigenen Türen, Handläufen, Bedienfeld und Führung. Eine transparente Schachthülle ist nicht fertig.
- **Fensterfamilien je Öffnungstyp.** Fenster, Profile und Teilungen je Öffnungstyp nach Vorlage und Funktion wählen, kein einheitliches Raster und kein Pauschal-Riegel auf alle hohen Öffnungen; reale Profilquerschnitte mit Falz und Glasrücksprung bauen. Ein pauschales Raster wirkt wie ein Standardfenster und wird abgelehnt.
- **Teil-Skripte eines Gesamtbuilds.** Jedes Teil-Skript speichert in die gemeinsame Zieldatei (der Wrapper erzwingt das), Namensabhängigkeiten zwischen Teilmodellen vermeiden; LOD-Varianten, Cutter und alte Blockouts aus Geometrieprüfungen (Überschneidung, Fläche) ausschließen.

## 4. Naturstein, Fels und Terrain

Die Kreis-/Blendregel aus §1 gilt für **Grundrisskonturen mit Kreis-/Bogenkonstruktion**, nicht für natürliche Felsformen. Ein bestandenes Mesh-Audit ist hier **kein Nachweis der Sichtqualität**.

- **Verworfen** (Nutzerurteil „künstlich"): Raster-Relief mit Noise (5–6 cm Raster, treppenartige Bruchkanten, künstliche Fugenordnung), facettierte Blöcke, verstreute Lowpoly-/Scan-Brocken, große Survey-Dreiecke, regelmäßige Brücken.
- **Akzeptiert:** wenige große, nahezu ebene Spaltplatten in zwei versetzten Reihen mit flachen Abplatzungen, schmalen tiefen Fugen und Fotoreferenz, Platten unter den Wasserspiegel. Mehr Polygone oder Textur reparieren eine falsche Form nicht.
- **Fels als zusammenhängendes Volumen:** Distanzfeld aus Höhenfeld + Scanformen per Voxel/OpenVDB zu einem geschlossenen Mesh (Basalt-Klüftung); Inselkörper und Höhlengewölbe vereinigen, Messfacetten erodieren, remeshen, **mehrskalig verwittern mit Schutzbereichen an Gehflächen UND Wasserbecken**, **erst danach reduzieren**, UV neu, Vegetation neu aufsetzen, Geländeanschluss prüfen.
- **Bewertung getrennt:** Silhouette, mittlere Bruchformen und Mikrostruktur einzeln beurteilen, gleiche Kameras vor/nach. Wasser-/Fels-Kante per gerichtetem Querschnitt prüfen (die Strahlparität liefert Fehlalarme).
- Die Skizze-vor-Mesh-Pflicht aus §2 Schritt 4 gilt auch hier.

## 5. Neubau aus mangelhafter Referenz

Wenn die vorhandene Geometrie nicht reparierbar ist:

1. **Original read-only behandeln** und mit SHA-256 festhalten.
2. **Sichtbare und versteckte Bauzustände inventarisieren:** die gespeicherte Dreieckszahl gegen die per Objektflags sichtbare Zahl stellen, nicht die gespeicherte Zahl als Bestand werten.
3. **Nur die Formmessung übernehmen** (Konturen, Niveaus, Höhenfeld) und alles andere neu konstruieren; **unabhängige Topologie statt pauschalem Decimate**, Silhouettenvergleich gegen die Referenz.
4. **„Unverändert"-Vergleich** (Objektliste, Geometrie-Hashes) am gespeicherten `.blend` ausführen, nicht gegen den GLB-Rückimport (der Rückimport verändert die Szene und enthält keine versteckten Collider).

## 6. Bildreferenz-QA und Budget-Messpraxis

Messpraxis für Bildreferenz und Budget, ergänzt um §4/§5 und den Abschnitt Blender-PBR in [material.md](../../lookdev/reference/material.md). Keine neuen Grenzwerte; das Dreiecksbudget kommt aus dem Auftrag.

- **Bildreferenz getrennt prüfen:** Maße aus der abgeleiteten Blender-Referenz einerseits, Bildabsicht, Silhouette, geologische Detailwirkung und Vegetation andererseits einzeln beurteilen, mit gleichen Kameras vor und nach (§4).
- **Textur-Typ:** nahtlose Tileable-PBR gegen Einzelobjekt-UV-Atlas unterscheiden; einen Atlas nicht als Repeat-Terrain nutzen ([material.md](../../lookdev/reference/material.md), Abschnitt Blender-PBR).
- **Topologie-/Budget-PASS ersetzt keine Sichtprüfung** (§4, Nutzerurteil). Blender-CLI-Prüfläufe mit `--python-exit-code 1` starten, sonst meldet ein Skriptfehler Erfolg.
- **Budget-Zahlen benennen, was sie messen:** Rendererzahl ist kein gemessener Drawcall-Wert; LOD-Stufen und versteckte Bauzustände getrennt zählen (§5). Wiederkehrende Kleinteile wie Handlauf-Endkappen als durchgehenden Sweep modellieren statt als viele Einzelteile.
- **Dreiecke an der ausgewerteten Geometrie zählen:** nach Modifikatoren (Solidify, Kanten-Bevel, Schriftobjekte), Objektflags und ohne LOD-Stufen und versteckte Bauzustände, nicht an der Rohmesh-Zahl der Quelldatei.
- **Referenzbilder je Bauteil einzeln ansehen:** vor jedem Bauteil die zugehörigen Originalbilder betrachten, nach dem Bau Modell und Original aus gleicher Perspektive nebeneinander halten, keine Beschreibung aus dem Brief ungeprüft übernehmen und aus einem Foto nur ablesen, was es zeigt (offene Stufen belegen keinen geschlossenen Lauf). Mesh- und Topologieprüfungen ersetzen diesen Vergleich nicht.
- **Hersteller-CAD und Fremdmodelle (Eingangsprüfung):** vor dem Platzieren Einheit (Meter), Hochachse und Proportion ohne Streckung prüfen, für ein öffentliches Bundle die Weitergabe klären und ein Foto-Möbel nie als identifiziertes Produkt ausgeben.

