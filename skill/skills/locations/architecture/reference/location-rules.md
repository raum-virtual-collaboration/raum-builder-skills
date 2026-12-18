# Location-Regeln: Boden, Polygon Count, Static, Prefab

Vier Regeln des Modell-Segments für eine Location. Wo eine Zahl nicht festgelegt ist, steht „offen“ oder REVIEW; die Regeln erfinden keine Zahl.

Die Regeln ergänzen die vorhandenen und ändern sie nicht: die Szenenregeln zu Prefab-Instanzen und Dreiecksbudget in [model-scene-rules.md](../../../shared/core/reference/model-scene-rules.md), die Begehung am Modell (siehe [content.md](../content.md), Abschnitt Begehung), Maße und Schrittgrenzen in [dimensions.md](dimensions.md).

## Boden absolut plan

> Die Böden einer Location sind absolut plan. Einen Höhenwechsel gibt es nur über eine Treppe oder eine Rampe, die zu einer weiteren flachen Ebene führt.
> Zweck: eine Ebene, auf der sich Avatare bewegen, hat keine versteckten Stufen, Kanten oder Wellen, und jeder Höhenwechsel ist ein Weg, den die Begehung erreicht.
> Messung: `python3 scripts/walkthrough_check.py $WALK --check floors --tolerance $TOL --name rul-floors` (Höhenspanne je Ebene aus `floors.levels` und Zuordnung jedes Höhenwechsels zu einer Treppe oder Rampe aus `floors.transitions`; ohne `--tolerance` REVIEW mit der Spanne je Ebene, Spanne über der Toleranz oder ein Höhenwechsel ohne Treppe oder Rampe FAIL).

Was „plan“ misst: die Höhenabweichung der Bodenoberfläche innerhalb **einer** Ebene (größter minus kleinster Höhenwert der begehbaren Fläche dieser Ebene). Eine Ebene ist die Menge der Bodenflächen, die ohne Treppe oder Rampe verbunden sind.

Toleranz: offen. Es gibt keinen festgelegten Toleranzwert für die Planheit; „absolut plan“ ist daher nur mit einer im Auftrag genannten Toleranz messbar. Ohne Toleranz meldet die Messung die Spanne je Ebene als REVIEW.

Bestehende Werte, hier nur referenziert: die Begehung rastert auf 0,25 m, lässt eine Stufe von höchstens 0,2 m zu, verlangt eine Kopfhöhe ab 2,10 m und eine Augenhöhe von 1,62 m; `scripts/walkthrough_check.py` wertet sie aus (`params.grid`, `params.stepHeight`, `params.headClearance`, `params.eyeHeight`). Die Planheit ersetzt diese Werte nicht: die Begehung beantwortet, ob ein Weg begehbar ist, diese Regel beantwortet, ob ein Boden flach ist.

Im Auftrag zu klären: ab welcher Steigung eine Fläche eine Rampe und kein Boden mehr ist; ob eine Schwelle von wenigen Zentimetern (zum Beispiel an einer Tür) als Höhenwechsel zählt.

## Polygon Count gegen die Vorgaben

> Der Polygon Count der Szene passt in die Vorgaben oder überschreitet sie, und das Ergebnis wird mit Quelle berichtet.
> Zweck: die Szene bleibt auf dem Zielgerät flüssig, und eine Überschreitung ist eine bewusste, dokumentierte Entscheidung.
> Messung: `python3 scripts/mesh_qa.py scene $AUDIT --check budget --name model-budget` (Dreiecke aus `render.triangles` des Szenen-Audits gegen das Budget der Szenenregeln; Ergebnis REVIEW, nie FAIL).

Die Zahlen stehen in den Szenenregeln ([model-scene-rules.md](../../../shared/core/reference/model-scene-rules.md)) und werden hier nicht neu festgelegt: Ziel unter 75 k Dreiecken, Ablehnungsgrenze 1 Mio. Draw Calls und Speicher prüft derselbe Lauf mit. Bezugsgröße (gesamte Szene, Sichtfeld oder Last auf dem Zielgerät) und Messweise stehen in der Anmerkung zum Dreiecksbudget und in [scene-audit-schema.md](scene-audit-schema.md) (`render.basis`).

Kontext, keine Schwelle: Herstellerangaben zur Dreieckszahl je Frame der Zielgeräte (Meta-Dokumentation, Stand Nov. 2026, nur Snippets; vor dem Einsatz gegen die aktuelle Herstellerdokumentation prüfen).

| Gerät | Dreiecke je Frame laut Hersteller |
|---|---|
| Headset-Generation 2 | rund 0,75 bis 1 Mio |
| Headset-Generation 3 | rund 1,3 bis 1,8 Mio |

Die Draw-Call-Angaben des Herstellers widersprechen sich (je nach Quelle unter 300 bis 1000); deshalb gilt hier kein Draw-Call-Herstellerwert, die Schwelle bleibt die der Szenenregeln. Die Herstellerzahl der Generation 3 reicht über die Ablehnungsgrenze von 1 Mio hinaus, die der Generation 2 endet an ihr; die Szenenregeln bleiben die Prüfschwelle, die Herstellerzahlen zeigen nur den Spielraum der Geräte.

## Static-Elemente combine-bar und richtig eingestellt

> Alle statischen Elemente sind zusammenfassbar und passend zum Batching-Pfad des Projekts eingestellt. Welche Flags „richtig“ sind, hängt vom Pfad ab; zuerst den Pfad klären und die Flags dagegen prüfen, nicht pauschal.
> Zweck: statische Geometrie wird auf dem gewählten Weg tatsächlich zusammengefasst, und ein Flag, das auf dem anderen Weg gar nichts bewirkt, wird nicht als Fehler gewertet.
> Messung: Pfad des Projekts klären, danach `python3 scripts/mesh_qa.py scene $AUDIT --check static --batching static|resident-drawer --name rul-static` (Static-Flags und gemeinsame Materialien der statischen Renderer gegen diesen Pfad; ohne `--batching` Exit 2; auf Pfad A ein fehlendes Flag FAIL, ein ungeteiltes Material REVIEW).

Static Batching und GPU Resident Drawer schließen sich aus (Unity-Dokumentation der aktuellen Hauptversion, URP, Stand Nov. 2026, teils nur Snippets). Der Resident Drawer spart CPU-Zeit, erhöht aber die GPU-Last auf schwachen mobilen und VR-Geräten. Weil die Belege teils nur Snippets sind, entscheidet nicht die Regel, sondern der Pfad, den das Projekt tatsächlich einstellt.

| Pfad | Einstellung im Projekt | Richtig eingestellt heißt |
|---|---|---|
| A: Static Batching | Static Batching in den Player Settings an | statische Renderer tragen das Flag Batching Static und teilen sich ein Material (nur dann sind sie zusammenfassbar) |
| B: GPU Resident Drawer mit SRP Batcher | Static Batching in den Player Settings aus | ein fehlendes Flag Batching Static ist **kein** Fehler; geprüft werden gemeinsame Materialien und Instanzen |

Welcher Pfad der Standard ist, steht nicht fest: er wird je Projekt abgefragt und im Bericht genannt.

**`Contribute GI` ohne `Batching Static`:** Für bewegte Display Scenes (3D Stage) sowie geschaltete oder animierte Teile ist `Contribute GI` **ohne** `Batching Static` gültig (und bei Display Scenes zwingend, weil der Host die Szene verschiebt oder dreht). `Batching Static` wird auf Pfad A nur für tatsächlich dauerhaft statische Location-Geometrie verlangt.

**Ausnahme: nach dem Laden bewegte Geometrie.** Geometrie, die nach dem Laden versetzt oder gedreht wird, trägt **kein** `Batching Static`, auch nicht auf Pfad A. Statisch zusammengefasste Renderer bleiben sonst sichtbar stehen, obwohl die Transform-Werte stimmen. Messung nach der Drehung: Renderermatrizen und Mittelpunkte der Begrenzungsboxen mit der Sollpose vergleichen. Die Pflicht „Batching Static auf Pfad A“ gilt damit nur für dauerhaft ruhende Geometrie (im Editor bestätigt).

Widerspruch im [Content Guide](../../../shared/core/reference/content-guide.md): er verlangt, alles, was sich nie bewegt, als Static zu markieren (mindestens Contribute GI und Batching Static). Das gilt für Pfad A; auf Pfad B steht es der Regel entgegen.

## Prefab statt Kopie

> Jedes Objekt, das es erlaubt (wiederkehrend oder wiederverwendbar), ist als Prefab angelegt und wird instanziert, nicht als Kopie gebaut.
> Zweck: eine Änderung am Prefab wirkt auf alle Instanzen, die Szene bleibt klein, und gleiche Geometrie wird nur einmal gehalten.
> Messung: `python3 scripts/mesh_qa.py scene $AUDIT --check prefab --name rul-prefab` (Heuristik, Ergebnis REVIEW: dieselbe Kombination aus Mesh und Material mehrfach in der Szene ohne Verbindung zu einem Prefab, nie FAIL).

Die Szenenregeln ([model-scene-rules.md](../../../shared/core/reference/model-scene-rules.md)) decken den Teil ab, dass wiederkehrende Bausteine als ein Prefab in mehreren Drehungen instanziert werden. Diese Regel ergänzt: alle Objekte, die es erlauben.

Die Heuristik kann nur Verdachtsfälle liefern: ein mehrfach vorkommendes Mesh-Material-Paar ohne Prefab-Verbindung ist ein Hinweis, kein Beweis, und eine echte Einzelanfertigung ist erlaubt. Das Ergebnis ist deshalb REVIEW, die Entscheidung trifft der Mensch.

## Schaltbare Räume und Regionen

Schaltbare Räume oder Regionen sind **keine Bauvorgabe**, sondern eine Optimierungsmöglichkeit, die der Performance-Test auslöst. Der Katalog der Optimierungen steht in [performance-optimizations.md](performance-optimizations.md); diese Datei legt dazu keine Regel fest.

## Offene Punkte im Auftrag

1. Boden: Toleranz der Planheit (Zahl und Einheit), Grenze zwischen Rampe und Boden, Behandlung von Türschwellen.
2. Static: Batching-Pfad der ausgelieferten Location (A oder B).
3. Static: Widerspruch des Content Guides zur Regel für Pfad B.

