# Locations: Architecture

Erfasst und liefert die architektonischen Parameter einer RAUM-Location: Maße, Raster, Materialien, Geometrie-Toggles, Bepflanzung — die Grundlage, auf der `locations/setup` und `locations/lookdev` aufbauen.

## Vorgehen

Für eine neue oder zu prüfende Location liefert [reference/location-requirements.md](reference/location-requirements.md) die Anforderungen und den Fragenkatalog. Die Regeln stehen themensortiert in einer Datei je Thema: [reference/dimensions.md](reference/dimensions.md) (Maße, Höhen, Stufen, Normwerte), [reference/modelling.md](reference/modelling.md) (Formsprache und Mesh-Workflow für Geometrie-Ergänzungen: Form vor Mesh, Grundkörper statt Freiformen, Bake zuletzt), [reference/location-rules.md](reference/location-rules.md) (Boden plan, Polygon Count, Static/Batching-Pfad, Prefab; dazu der Hinweis, dass schaltbare Räume eine Optimierung aus dem Performance-Test sind, keine Bauvorgabe), [reference/performance-optimizations.md](reference/performance-optimizations.md) (Katalog der Optimierungen nach dem Performance-Test: Auslöser, Maßnahme, Voraussetzung, Folgen) und [reference/model-qa-snippets.md](reference/model-qa-snippets.md) (Blender-Snippets für Mesh-QA und Begehung). Domänenbedingt in anderen Skills: Material und Licht → `locations/lookdev`, Tool-Platzierung sowie Audio- und Voice-Zonen → `locations/setup`.


Eine neu vermessene Location folgt derselben Themen-Aufteilung; unklare oder unvermessene Werte werden als offen markiert, nicht geschätzt.

## Formprüfung vor Material und Bake

Nach jeder Geometrieänderung und vor Material/Bake: Formprüfung ohne Texturen mit drei festen Kameras (Silhouette, Nahkante, Draufsicht), vorher und nachher. Kennzahlen mit `scripts/mesh_qa.py` (`measure` in Blender, dann `compare alt.json neu.json`; keine Kennzahl steigt ohne Bilanz-Zeile „bewusst“; ohne Vorversion nur die Baseline aufnehmen und „kein Vergleich möglich“ berichten). Haken „Form“ in der Checkliste mit Bildpfaden. Sichtqualität bleibt Nutzerurteil, ein Mesh-Audit allein ist PROXY (`reference/modelling.md`, Abschnitt Mesh-QA). Die Zahl des Dreiecksbudgets steht in den [Szenenregeln](../../shared/core/reference/model-scene-rules.md).

## Begehung

Erreichbarkeit und Absturzkanten werden am 3D-Modell geprüft: das Blender-Snippet `reference/model-qa-snippets.md` erzeugt `walkthrough.json`, `scripts/walkthrough_check.py` wertet es aus (mindestens ein Raum, Raster <= 0,25 m; der Messbezug der Kopfhöhe ist offen, das Skript meldet ihn als REVIEW). Eine bestandene Regelprüfung ersetzt die Begehung nicht: Absturzkanten fallen nur am Modell auf. Bei jeder Geometrieänderung, auch einer einzelnen Treppe, die Begehung wiederholen.

## Red Flags

- „Mesh sauber“ nur aus Null-/Doppelflächen-/Offene-Kanten-Test; pauschaler Bevel, Smooth, Decimate oder Skalierung auf eine ganze Shell oder Ringfläche; Fels als Heightfield mit gestreuten Körpern.
- „Alle Räume erreichbar“ aus Plan oder Zonengraph statt aus der Begehung am Modell; eine Begehung mit `rooms.total` 0.
- `Batching Static` an Geometrie, die nach dem Laden versetzt oder gedreht wird (sie bleibt sichtbar stehen, obwohl die Transform-Werte stimmen): Ausnahme zur Static-Pflicht, siehe [Static-Regel](reference/location-rules.md#static-elemente-combine-bar-und-richtig-eingestellt).
- Koplanare Überdeckungen benachbarter Bauteile erst beim Wechsel der Detailstufe bemerken: je Detailstufe prüfen ([model-qa-snippets.md](reference/model-qa-snippets.md)).
