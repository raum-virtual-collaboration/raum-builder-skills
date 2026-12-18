# Locations: Look Dev

Bündelt, was zu Licht, Material und statischem Batching einer Location bekannt ist: [material-light-geometry-rules.md](reference/material-light-geometry-rules.md) (verbindliche Regeln), [material.md](reference/material.md) (Material-Regeln: Hauptmaterial, Texturgrößen, PBR- und UV-Verträge aus Blender) und `reference/material.sdk.md` (Bauteile im SDK).

Zielzustand und Modi: [visual-quality.md](reference/visual-quality.md) (PBR-Set je Material, Realscale, Mindest-Texeldichte, Lightmaps) und [model-modes.md](reference/model-modes.md) (Regeln für Bauen nach Vorlage und für freie Gestaltung, Tabelle je Modus).

Baken von Teilen, die zur Laufzeit geschaltet werden (Zimmer, Regionen, additive Szenen): [baking-switchable-parts.md](reference/baking-switchable-parts.md) (Gerüst, alle Fragen offen, keine erfundene Methode).

Dieses Modul fasst die vorhandenen Regeln zusammen — keine über die Quellen hinausgehenden neuen Behauptungen zu Reflection-/Light-Probe-Verhalten. Wo die Quellen eine Frage offenlassen (z. B. Detailverhalten von Reflection Probes), ist das als offene Lücke zu benennen, nicht zu erraten.

Vor Änderungen an Licht/Material: die architektonischen Parameter der Location prüfen ([location-requirements.md](../architecture/reference/location-requirements.md)), tatsächlich verwendete Renderer-/Probe-/Bake-Einstellungen prüfen, nicht nur Probe-Existenz als Beleg für funktionierende Reflexion werten.


## Schatten und Licht für bewegliche Objekte

[content-guide.md](../../shared/core/reference/content-guide.md) §2 (Schattenregeln): keine Echtzeitschatten, Lightmapper-Einstellungen (Unity und Bakery), Renderer-Einstellungen und Kontaktschatten für bewegliche/greifbare Objekte, Light- und Reflection-Probes, Quest-Verbote. Bestehende Materialregel für gemalte Schatten: [material-light-geometry-rules.md](reference/material-light-geometry-rules.md).

## Licht-Abnahme und Reflexionsnachweis

Ein technisch bestandener Bake ist keine gestalterische Abnahme. Gegen die gewählte Referenz im echten Unity-Render vergleichen, nicht gegen die Bake-Kennzahlen. Generative Konzeptbilder liefern Charakter, nicht Leuchtenzahl oder -position.

Reproduzierbarer Vergleich statt Probe-Existenz: gleicher Kamerablick und gleiche Belichtung, festgehaltener Türzustand, gleiche Plattform und Qualitätsstufe, Renderer-Material plus PropertyBlock, Zuordnung von Lightmap/Light-Probe/Reflection-Probe, Probe-Anker und Einflussvolumen. Ausgangsdarstellung zuerst sichern, isolierte Tests nicht in geteilte Materialien zurückschreiben, pinke Shader-Keyword-Gegenproben sind ungültige Vergleiche. Ein Reflexionsnachweis braucht die Herkunft des sichtbaren Inhalts, nicht die Existenz einer Probe (ein Editor-Bild mit Himmel in der Wasserfläche belegt keine Reflexion im Zielgerät; `ReflectionProbeUsage.Off` ändert dann gegebenenfalls nichts am Bild).

## Licht-Moods ohne Skript

Mehrere gebackene Lichtzustände einer Location sind Content, keine SDK-Lücke. Der Aufbau mit eigenem Shader und Materialkopien je Atlas widerspricht dem Grundsatz „keine lokalen Kopien von General-Materialien“ und ist nur eine dokumentierte Abweichung mit offener Host-Akzeptanz, kein Rezept für General-Locations. Host-/VR-Test steht aus; nur das macOS-Bundle rendert den Blend korrekt, ob der Host eigene Shader im Bundle rendert, ist offen.

- **Aufbau:** je Stimmung ein eigener Lightmap-Satz mit identischem Atlas-Packing; ein Klon des URP-Lit-Shaders mischt `bakedGI` nach `SAMPLE_GI` per Materialwert (`_MoodBlend`); ein Animator am Renderer setzt den Wert. Light Probes bleiben Host-Abhängigkeit (siehe unten).
- **Mehrere Bakes, Packing sichern:** vor Bake B `lightmapIndex` und `lightmapScaleOffset` aller Renderer als JSON sichern, nach dem Bake vergleichen. Ändert sich nur das Licht (gleiche Geometrie, gleiche Settings), bleibt das Packing identisch. Bake B in einer Szenenkopie, Ergebnisse wegbewegen, danach `Lightmapping.lightingDataAsset` auf den A-Datensatz zurücksetzen, statt A neu zu backen.
- **Mood-Blend-Shader:** URP Shader Graph hat keinen Baked-GI-Override. `Lit.shader` + `LitInput` (CBUFFER um `_MoodBlend` erweitern, SRP-Batcher-kompatibel) + `LitForwardPass`/`LitGBufferPass` kopieren, Blend nach `SAMPLE_GI`. Varianten per `ShaderData.Pass.CompileVariant` mit `LIGHTMAP_ON DIRLIGHTMAP_COMBINED` für Metal, Vulkan und D3D prüfen. Ein Mood-Material trägt nur eine B-Textur: es darf nur auf Renderern eines Atlas liegen, sonst Materialkopie je Atlas; Originalmaterialien unverändert lassen.
- **Probes:** Light Probes sind ohne Skript nicht zwischen Zuständen mischbar (SH-Koeffizienten in `LightingData`); Avatare und Möbel bleiben im Zustand des Bakes mit den Probes. Light Probes je Stimmung bleiben Host-Abhängigkeit (Echtzeitlicht ist erlaubt, siehe Abschnitt Echtzeitlicht). Reflection Probes sind Cubemaps und lassen sich stapeln (Intensität animieren; noch ungetestet im Host). Bewegliche Platzhalter (etwa ein Hebel) wirken ohne Probe-Licht fast schwarz: Sichtbarkeit einplanen.
- **Steuerkette** ohne eigene Skripte: Mood-Hebel, siehe `../setup/reference/recipes-persistence-teleport-snap-tags.sdk.md`.


## Echtzeitlicht und Shadow Casting


Regel: gebackene Lightmaps bleiben Standard; **Echtzeitlicht ist erlaubt**, der Skill weist aber auf die Performance-Folgen hin. Wer ein Echtzeitlicht (Realtime oder Mixed) einsetzt oder verlangt, bekommt vorher diese Erklärung (die Prüfung meldet es als REVIEW, nicht als FAIL). Belegt durch Skill-Quellen: [content-guide.md](../../shared/core/reference/content-guide.md) §2.1 (ein Schatten werfendes Echtzeitlicht schaltet in der Brille einen Shadow-Pass ein, der jedes Schatten werfende Objekt erneut rendert; auf Quest teuer und optisch anders als der Rest von RAUM); Host-Pipeline Android „Medium“: Soft Shadows aus, Shadow Distance 15 m, eine Kaskade, nicht im Bundle änderbar. Alles Weitere ist **allgemeines Unity/URP-Wissen, nicht aus den Skill-Quellen belegt** und im Zielprojekt zu messen.

**Was ein Echtzeitlicht kostet (allgemeines Unity/URP-Wissen, nicht aus den Skill-Quellen belegt):**
- Es wird **pro Pixel zur Laufzeit** berechnet (jedes betroffene Pixel, jedes Bild), statt einmal in eine Lightmap gebacken zu werden. Auf Quest (Mobile-GPU, zwei Augen) summiert sich das schnell; mehrere Lichter über einem Objekt multiplizieren die Kosten.
- URP begrenzt die Zahl der Zusatzlichter pro Objekt/Kamera; zusätzliche Lichter erhöhen den Shader-Aufwand oder (je nach Einstellung) die Zahl der Durchläufe und können Batching beeinträchtigen.
- Ein Echtzeitlicht **trägt kein gebackenes GI**: indirektes Licht, Bounce und Ambient Occlusion aus dem Bake fehlen für sein Licht; ein „Mixed“-Licht backt nur Teile (Indirektes, je nach Modus Schatten) und bleibt trotzdem teilweise zur Laufzeit teuer.
- Bewegliche Objekte im Licht eines Echtzeitlichts sehen anders aus als der gebackene Rest (RAUM nutzt dafür Light Probes und Kontaktschatten-Meshes, siehe oben).

**Was Shadow Casting bedeutet und kostet (gleicher Beleg-Status):**
- Das Licht rendert die Szene aus Sicht des Lichts in eine **Shadow Map** (Tiefentextur); danach prüft jedes beleuchtete Pixel gegen diese Textur. Das sind **zusätzliche Render-Durchläufe** (Draw Calls und Dreiecke aller Schatten werfenden Objekte werden erneut gezeichnet) plus Speicher und Bandbreite für die Shadow Map, auf Quest besonders spürbar.
- Directional-Lichter nutzen **Kaskaden** (mehrere Shadow-Map-Bereiche je Entfernung): mehr Kaskaden bedeuten bessere Schärfe, aber mehr Durchläufe; die Host-Pipeline hat eine Kaskade und 15 m Schattendistanz, weiter entfernte Schatten fehlen.
- Punkt- und Spot-Lichter mit Schatten sind teurer (Punktlicht: sechs Richtungen, Spot: eine Karte je Licht); mehrere Schatten werfende Lichter sind auf Quest in der Regel nicht tragbar.
- Auflösung, Distanz, Softness und die Zahl der Schatten werfenden Renderer (Casting-Flag je Renderer) sind die Stellschrauben; weniger Caster und kürzere Distanz senken die Kosten.

**Empfehlung im Bericht:** Echtzeitlicht nur für ein klar benanntes Ziel (z. B. ein einzelnes Aufhelllicht ohne Schatten); „Cast Shadows Off“ als Standard; Messung auf dem Zielgerät (Renderzeit gegen die Leistungsregeln: Ziel < 12 ms, Ablehnung > 22 ms) vor dem Release; kein Ersatz für den Bake einer statischen Umgebung.


## Bake-Parameter-Lookup

Eine Tabelle bewährter Bake-Werte als Lookup, was gut funktioniert; bricht ein Wert aus, wird das angemerkt. **Default sind die Content-Guide-Werte** ([content-guide.md](../../shared/core/reference/content-guide.md) §2.2/§2.3: 2048 pro Map, Unity-Lightmapper Standard; Bakery ist kein SDK-Standard und nur mit eigener Lizenz und nach Absprache; reicht 2048 nicht, 4096 nur begründet). Die Varianten sind belegte Projektwerte mit Zweck, keine konkurrierenden Standards.

| Satz | Lightmapper | Texel/m | AO (Reichweite / direkt / indirekt) | Samples, Sonstiges | Zweck | Beleg |
|---|---|---|---|---|---|---|
| **Default (Content Guide, Unity)** | Progressive GPU, Baked Indirect, Directional | 10-20 (bis 40 kleine Räume) | an, Max Distance ca. 1 / 0 / 1 | Max 2048, Kompression Normal/High (nie None) | Standard für SDK-Locations | content-guide.md §2.2 |
| **Default (Content Guide, Bakery)** | Bakery, Full Lighting, Dominant Direction | 10-40 (Startraum 40, großes Außen 19) | Bakery-eigen | Max auto 2048, `!ftraceLightmaps` behalten | nur mit eigener Lizenz und nach Absprache, kein SDK-Standard | content-guide.md §2.3 |


Regeln zur Anwendung:
- Werte **außerhalb** der Tabelle werden **angemerkt** (Hinweis/REVIEW mit Zweck des Werts), **nicht abgelehnt**; der Zweck steht im Bericht.
- **Vorversion als Untergrenze:** kein Wert unter der Vorversion (`scripts/bake_params_diff.py`), Ausnahme nur mit wörtlichem Nutzer-Zitat. Absolute Untergrenzen gibt es nicht.
- **Light Probes:** keine harte Probe-Anzahl. Abstand und Ebenen (Guide: 1-2 m, drei Ebenen, ca. 1000) sind **Richtwerte**; 1203 Probes mit 1 m Abstand auf vier Ebenen ist zulässig.

## Pflichtprüfungen nach jedem Bake

Ein Bake, der „fertig“ meldet, ist noch kein guter Bake. Nach jedem Lauf gehören diese Zeilen in den Bericht, jeweils mit Zahl:

1. **Bake-Log:** Es enthält 0 Zeilen mit „removed from light baking input“. Der Lightmapper wirft Meshes mit ungültigem Vertex-Format still aus dem Bake („Invalid format for channel(s) in Mesh“) und meldet trotzdem Erfolg. Jede solche Zeile ist ein FAIL.
2. **Lightmap-Zuordnung:** Jeder Renderer mit ContributeGI hat `Renderer.lightmapIndex >= 0`. Der Wert -1 heißt „keine Lightmap zugewiesen“. Eine Ausnahme ist 65534 (0xFFFE): so markiert Unity Renderer mit Scale in Lightmap 0, die das Licht beeinflussen, aber keine eigene Lightmap tragen.
3. **Vertex-Format nach Rückgewinn:** Wurde ein Mesh aus einem Bundle zurückgewonnen, prüfe vor dem Bake seine Vertex-Attribute (`Mesh.GetVertexAttributes`). Normalen, Tangenten und UV0 müssen `VertexAttributeFormat.Float32` sein. Float16 ist der Fehlerfall aus der Praxis. Fix: das Mesh mit Float32-Kanälen neu schreiben und neu backen.
4. **Plausibilität gegen die Vorversion:** Backe nie ohne Grafikgerät (kein `-nographics`). Das Log enthält keinen nicht endlichen Wert, der Lightmap-Mittelwert weicht höchstens 10 Prozent von der Vorversion ab, und 0 Light Probes haben Helligkeit 0 oder liegen innerhalb von Geometrie (eine Probe unter einem abgesenkten Tisch backte 0 und ließ Teppich und Tisch schwarz). Ein als erfolgreich gemeldeter Bake ist kein Beleg.

Editor-Version: Backe immer in der Editor-Version, mit der du auch das Bundle baust. Light-Probe-Daten sind zwischen Patch-Versionen nicht portabel (Bake in der neueren, Laden in der älteren Version: „Mismatched serialization in the builtin class LightProbes“, 0 Probes im Ergebnis, Lightmaps bleiben in Ordnung). Prüfzeile: Light-Probe-Anzahl > 0, nachdem die Szene in der Build-Version geöffnet wurde. Ändert sich die Patch-Version, backe neu. Hintergrund und offene Fragen: [baking-switchable-parts.md](reference/baking-switchable-parts.md) Abschnitte 2, 3 und 6.
Shader Graphs können nach einem Wechsel der Editor-Patchversion regredieren (ein Graph mit Noise-Subgraph kompilierte in der einen Patchversion, in der anderen nicht, die Szene zeigte Fehlermaterial): nach jedem Patchwechsel alle Shader Graphs ohne Fehler kompilieren lassen (keine Error-Shader in der Szene); bei Regression einen Ersatz auf Basis des Standard-Lit-Shaders anlegen und die betroffene Version im Bericht nennen, keine Versionsnummer in diesen Skill schreiben.


## Leuchten-Montage

Jede Lichtquelle gegen echte Collider prüfen. Bodennähe allein zählt nicht: niedrige Uplights liegen zusätzlich direkt am Wand- oder Pfeilerfuß (höchstens 8 cm horizontal) und nicht im Laufweg; Lautsprecher mit ihrer ermittelten Gehäusehülle samt Sicherheitsabstand und der zentralen Lichtachse prüfen. Ein gebackener Spotkegel auf später gespawnten oder bewegten Möbeln ist über interpolierte Light Probes nicht garantiert (ergänzende Probes um Tisch- und Thekenhöhe) und im Host abzunehmen.

## Abnahme-Gates

Nach jedem Bake-Lauf gelten die Pflichtprüfungen oben. Vor jedem Bake-Lauf `scripts/bake_params_diff.py alt.lighting neu.lighting`: kein Wert unter der Vorversion; Ausnahme nur mit wörtlichem Nutzer-Zitat („Vorschau-Bake, bewusst reduziert“); ohne Vorversion gibt es keinen Vergleich („kein Vergleich möglich“ berichten). Gestalterische Abnahme ist Nutzerurteil: Status „Nutzer-Abnahme offen“, bis ein wörtliches Nutzer-Zitat samt Version vorliegt; Beleg ist ein Bildpaar Referenz | Unity-Render, gleicher Blick, mit Pfaden. Reflexionsnachweis als Checklistenzeile mit Belegdatei: zwei Renders, einmal mit `ReflectionProbeUsage.Off`, SHA-256 verschieden und der sichtbare Inhalt benannt (kein Skript, weil kein mechanisches Kriterium belegt ist). Absolute Bake-Untergrenzen gibt es nicht; Werte außerhalb des Lookups werden angemerkt. Echtzeit-Aufheller sind erlaubt, wenn der Perf-Hinweis gegeben wurde: „zu dunkel“ ist eine Rückfrage mit den Optionen Bake, Emission, Echtzeit (mit Perf-Hinweis), keine stille Entscheidung.

## Red Flags

- „Bake erfolgreich“, „182 Quellen“, „Probe vorhanden“ als Abnahme; Bake-Parameter niedriger als die Vorversion; Reflexion nur am Mac gesehen; „jetzt hell genug“ ohne Nutzer-Zitat.
