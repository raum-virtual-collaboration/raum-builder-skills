# Baken von schaltbaren Teilen (Gerüst)

Wofür: Fragen, die eine Baking-Methodik beantworten muss, wenn Teile einer Location zur Laufzeit ein- und ausgeschaltet werden (Zimmer, Regionen, additive Szenen mit eigenem Bake).
Wer liest das: der Agent vor jedem Bake oder Bake-Vergleich einer Location mit schaltbaren Teilen.

Aktuell werden schaltbare Teile meist einfach über Collider und Sichtbarkeit gelöst; wichtiger sind die Baking-Methodiken, damit alles zusammenpasst.

**Gerüst: jeder Abschnitt ist offen, bis eine Regel festgelegt oder eine Messung sie belegt. Bis dahin gilt keine der Fragen als beantwortet; der Agent fragt den Nutzer, statt eine Methode zu erfinden.**

## 1. Bake-Verbund

Wird gemeinsam gebacken und getrennt geladen, oder wird jede Einheit einzeln gebacken? Was gehört zu einer Einheit, und wer legt das fest?

Status: offen

Bekannt aus dem Bestand: Packing sichern bei mehreren Bakes und der Bake-Lookup in [content.md](../content.md#bake-parameter-lookup).

Bekannt aus der Praxis: keine.

Stand der Engine-Doku: Probe-Volumen-Daten gelten nur für Szenen im Baking Set (Unity-6-Doku, teils nur Snippets).

## 2. Lightmap-Zuordnung beim Ein- und Ausschalten

Wie bleibt die Zuordnung von Renderer zu Lightmap stabil, wenn eine Einheit ein- oder ausgeschaltet oder additiv geladen wird? Wer prüft, dass jeder beleuchtungsrelevante Renderer eine Lightmap trägt?

Status: offen

Bekannt aus dem Bestand: Packing sichern und vorher/nachher vergleichen (Bake-Lookup in [content.md](../content.md#bake-parameter-lookup)); Bake-Parameter gegen die Vorversion prüfen mit `scripts/bake_params_diff.py`.

Bekannt aus der Praxis: Der Lightmapper verwirft Meshes still, wenn deren Vertex-Kanäle ein ungültiges Format haben. Das Bake-Log trägt dann eine Zeile mit „removed from light baking input“, der Bake meldet trotzdem Erfolg. Folge: betroffene Teile sind nur über Probes beleuchtet, die Helligkeit ist ungleich. Prüfung: Bake-Log ohne solche Zeile, und jeder beleuchtungsrelevante Renderer hat eine Lightmap. Ursache dort: aus einem Bundle zurückgewonnene Meshes mit Float16-Kanälen. Die Pflichtprüfungen stehen in [content.md](../content.md#pflichtprüfungen-nach-jedem-bake).

Stand der Engine-Doku: nicht belegt.

## 3. Light Probes und Probe-Volumen

Gehören Probes zu jeder Einheit oder gibt es einen globalen Satz? Was passiert mit Probes beim Laden und Entladen einer Einheit?

Status: offen

Bekannt aus dem Bestand: Probe-Hinweise im Modul-Text [content.md](../content.md) (Abschnitt „Licht-Moods ohne Skript“).

Bekannt aus der Praxis: Light-Probe-Daten sind zwischen Patch-Versionen des Editors nicht portabel. Bake in der neueren, Laden in der älteren Patch-Version: keine Probes im Ergebnis, Lightmaps in Ordnung. Regel: in der Editor-Version backen, mit der gebaut wird. Prüfung: Probe-Anzahl größer null nach dem Öffnen in der Build-Version.

Stand der Engine-Doku: Forenberichte über Ladefehler bei additiven Szenen in einzelnen Patch-Versionen von Unity (nur Snippets); nicht belegt.

## 4. Nähte an Türen und Öffnungen, Licht über die Grenze

Wie sieht der Übergang aus, wenn die Nachbareinheit aus ist? Wie kommt Licht über die Grenze (Tür, Öffnung), und gehört die Naht zur einen oder zur anderen Einheit?

Status: Praxis-Richtlinie (Detailfragen zu additiven Szenen weiter offen)

Praxis-Regel für schaltbare Räume / Bereiche:
- **Mit geschlossenen, opaken Türen bzw. Trennwänden aktiv backen**, damit kein fremdes Licht unkontrolliert über offene Durchgänge ausblutet.
- **`Batching Static` auf geschalteten Root-Objekten ausgeschaltet lassen** (`Contribute GI` darf für statisch beleuchtete Teile aktiv bleiben, solange der Root nicht verschoben wird).
- **Light Probes auf beiden Seiten jedes Tür-/Durchgangsübergangs** platzieren, damit Avatare und bewegliche Objekte beim Wechsel zwischen den Bereichen sauber beleuchtet werden.

Bekannt aus dem Bestand: Türzustand festhalten beim Licht-Vergleich (Abschnitt „Licht-Abnahme und Reflexionsnachweis“ in [content.md](../content.md)).

Bekannt aus der Praxis: keine.

Stand der Engine-Doku: nicht belegt.

## 5. Einheitliche Texeldichte über alle Einheiten

Wie bleibt die Texeldichte über Einheiten hinweg einheitlich, auch wenn sie getrennt gebacken werden? Der Wert steht im Abschnitt Lightmaps in [visual-quality.md](visual-quality.md#lightmaps) und wird hier nicht wiederholt.

Status: offen

Bekannt aus dem Bestand: Abschnitt Lightmaps in [visual-quality.md](visual-quality.md#lightmaps).

Bekannt aus der Praxis: keine.

Stand der Engine-Doku: Texeldichte für Albedo und Lightmap: kein belegter Richtwert, nicht belegt (Wert noch festzulegen).

## 6. Versions-Test: Bake und Build in derselben Editor-Version

Wie wird belegt, dass Bake und Build in derselben Editor-Version laufen, und wann wird neu gebacken, wenn sich die Patch-Version ändert?

Status: offen

Bekannt aus dem Bestand: Bake-Parameter gegen die Vorversion prüfen mit `scripts/bake_params_diff.py`.

Bekannt aus der Praxis: die Falle zu Light-Probe-Daten unter Abschnitt 3; sie beantwortet die Frage nicht.

Stand der Engine-Doku: nicht belegt.

## 7. Teststrecke

Wie wird belegt, dass geschaltete und feste Teile zusammenpassen? Welche Wege, Blickpunkte und Schaltzustände gehören dazu, und was gilt als Beleg?

Status: offen

Bekannt aus dem Bestand: reproduzierbarer Vergleich mit gleichem Kamerablick, festgehaltenem Türzustand und gleicher Qualitätsstufe (Abschnitt „Licht-Abnahme und Reflexionsnachweis“ in [content.md](../content.md)).

Bekannt aus der Praxis: keine.

Stand der Engine-Doku: nicht belegt.
