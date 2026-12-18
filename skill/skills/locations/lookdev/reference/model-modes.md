# Modell-Modi: nach Vorlage und frei gestalten

Der Modus ergibt sich aus dem Auftrag und wird im Auftrag oder in der Checkliste festgehalten (nicht in `RAUM_MODE.md`): **nach Vorlage** (Quelldaten werden nur nach den RAUM-Parametern optimiert) oder **frei gestalten** (UVs und Texturen auf Realscale, volle PBR-Sets, Lightmap-/AO-UV, Materialien recherchiert und eingestellt). Ist bei einer Aufgabe ohne Vorlage kein Modus genannt, gilt ohne Frage „frei gestalten“. Hier stehen die Regeln je Modus.

## Nach Vorlage

> **Nur optimieren.** Die Quelldaten werden nur optimiert, nach den Parametern von RAUM; der Umfang von „frei gestalten“ entfällt.
> Zweck: das Ergebnis bleibt das Modell des Auftraggebers, nur in der Form, die RAUM braucht.
> Messung: `python3 scripts/mesh_qa.py compare $QUELLE $ERGEBNIS --check content --name vorlage-content` (Objekte, Materialien und Texturen des Ergebnisses gegen die der Quelle; fehlt Inhalt der Quelle FAIL, Zusatz REVIEW).

> **Quelle unverändert.** Die Quelle bleibt unverändert; das optimierte Modell ist eine eigene Datei.
> Zweck: der Ausgangszustand bleibt nachprüfbar und wiederherstellbar.
> Messung: `python3 scripts/mesh_qa.py source $QUELLDATEI --sha256 $SHA --result $ZIELDATEI --name vorlage-source` (Prüfsumme der Quelldatei jetzt gegen die vor der Arbeit; andere Prüfsumme oder Ergebnis gleich Quelle FAIL).

> **Kennzahlen und Budget.** Die Kennzahlen werden nicht schlechter als die der Quelle, und das Budget wird eingehalten. Kennzahlen sind die der Mesh-QA (sliverTriangles, smoothEdgesOver35deg, edgesUnder0_1mm, openEdges, nonManifold, triangles; `locations/architecture/scripts/mesh_qa.py compare`). Das Budget: [model-scene-rules.md](../../../shared/core/reference/model-scene-rules.md) (Budget für Dreiecke); die Werte stehen dort, hier nicht wiederholt.
> Zweck: die Optimierung verbessert oder erhält die Zahlen, sie verschlechtert sie nicht.
> Messung: `python3 scripts/mesh_qa.py compare $QUELLE $ERGEBNIS --check metrics,budget --name vorlage-metrics` (Kennzahlen des Ergebnisses gegen die der Quelle: steigende Kennzahl FAIL; Dreiecke gegen das Budget: REVIEW).

## Frei gestalten

> **Realscale und PBR-Sets.** Alle UVs und Texturen sind auf Realscale angepasst und alle Materialien haben volle PBR-Sets: [visual-quality.md](visual-quality.md), Abschnitte Realscale und PBR-Set (Liste der Maps).
> Zweck: die Oberflächen haben reale Größe und vollständige Material-Information.
> Messung: `python3 scripts/mesh_qa.py scene $AUDIT --check pbr,realscale --name frei-pbr-realscale` (Kachelgröße und UV0-Maßstab je Material sowie Map-Satz je Material-Slot, Regeln und Schwellen wie in visual-quality.md).

> **Lightmap- und AO-UV.** Die Light-Map-UV und die AO-UV sind angelegt: UV1 als eigener, gepackter Kanal neben der metrischen UV0 (Blender-PBR und UV-Verträge in [material.md](material.md): genau zwei Kanäle, UV1 ohne Überlappung und mit Margins).
> Zweck: gebackenes Licht und gebackene Verdeckung haben eine saubere eigene UV.
> Messung: `python3 scripts/mesh_qa.py scene $AUDIT --check uv1 --name frei-uv1` (zwei UV-Kanäle und Überlappung je Mesh: FAIL; die Margin hat im Regeltext keine Zahl und bleibt REVIEW, Nutzerentscheidung).

> **Recherchierte Materialien.** Die Materialien sind exakt recherchiert und eingestellt; je Material steht die Quelle der Recherche dabei.
> Zweck: die Materialeinstellung ist nachvollziehbar belegt statt geschätzt.
> Messung: `python3 scripts/mesh_qa.py scene $AUDIT --check sources --name frei-sources` (Materialliste der Szene gegen die Quellenangabe je Material; fehlt sie FAIL; ob die Recherche exakt ist, entscheidet der Mensch).

## Welche Regeln in welchem Modus gelten

| Regelgruppe | Nach Vorlage | Frei gestalten |
|---|---|---|
| Nur optimieren, Quelle unverändert, Kennzahlen und Budget | gilt | entfällt |
| Realscale und PBR-Sets, Lightmap-/AO-UV, recherchierte Materialien | entfällt | gilt |
| PBR-Set, Realscale, Mindest-Texeldichte, Lightmaps ([visual-quality.md](visual-quality.md)) | als Befund gegen die Quelle gemeldet, kein Auftrag zur Änderung | gilt als Zielzustand |

Die Basisregeln des Segments `raum-model` gelten in beiden Modi.

