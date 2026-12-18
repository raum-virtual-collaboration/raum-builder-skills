# Material

Materialregeln für Locations und Modelle: Licht-Aus-Zustände, bekannte Probleme beim Zuschnitt und Übertragen von Meshes sowie die Blender-PBR- und UV-Verträge. Zielzustand und Messung der Darstellungsqualität: [visual-quality.md](visual-quality.md) (PBR-Set, Realscale, Texeldichte, Lightmaps); die zwei Modell-Modi: [model-modes.md](model-modes.md); verbindliche Materialregeln: [material-light-geometry-rules.md](material-light-geometry-rules.md).




## Abgeschaltete Lichter sind ein eigenes Material, kein Schalter

Der Aus-Zustand einer Lampe wird als eigenes Material modelliert (zum Beispiel ein „Light_Bulb_OFF“-Material neben dem Material im Ein-Zustand), nicht als Materialeigenschaft oder Shader-Parameter, der umgeschaltet wird.

## Einzelbefunde aus der Praxis

- **URP „Receive Shadows aus“ auf ShaderGraph-Wasser:** `MeshRenderer.receiveShadows = false` bleibt wirkungslos (Vorher/Nachher identisch). Wirksam sind die Material-Property `_ReceiveShadows = 0` **und** das Keyword `_RECEIVE_SHADOWS_OFF` auf einer **lokalen Materialkopie**; das ist eine **Abweichung** vom Grundsatz „keine lokalen Kopien von General-Materialien“, kein Muster, die Wirkung der Property ist hier nur als Befund festgehalten.
- **Unbekanntes Texturmaß:** die reale Aufnahmefläche einer Herstellertextur ist ohne Maßdokument nicht bekannt; ein UV-Maßstab ist kein Beleg dafür. Provisorisches Maß ausdrücklich als „nicht verifiziert“ führen.
- **(Ref) Stilisierter Paletten-Look:** ein Material und eine Paletten-Textur (Beispiel: 64x8 px, Point-Filter, Clamp, keine Mips), UVs exakt auf Texel-Zentren; Texel-Bleeding ist die Hauptfalle.


## Bekannte Probleme aus laufender Entwicklungspraxis (als Prüfregeln übertragbar)

- Beim Zuschnitt von Bestandsgeometrie müssen UVs, Normalen und Materialzuordnung erhalten bzw. geometrisch interpoliert werden — nicht durch eine beliebige neue Projektion ersetzt.
- Unerwartete Transparenz trotz korrigierter Deckkraft: in allen aktiven Animationsclips nach Kurven suchen, die an den Alphakanal des Materials gebunden sind; die laufende Animation überschreibt sonst die korrigierte Deckkraft. Nur widersprechende Kurven entfernen und die verbleibenden Bewegungskurven mit der Quelle vergleichen.
- Gerundete Möbeloberflächen brauchen durchgehende UVs und geglättete Normalen entlang der Rundung; harte Kanten nur an echten Kanten — zusammengefügte Einzelprismen sind keine fertige Oberfläche.
- Innere Trennflächen entfernen, Tangenten erst nach finalen UVs/Normalen erzeugen; Nullflächen und degenerierte UV-Dreiecke maschinell prüfen, Lightmap-UVs separat behandeln.
- Geschlossene Bauteile auf offene/non-manifold Kanten, Nullflächen, Dreiecksorientierung und Normalenrichtung prüfen — UV-Tests allein reichen nicht.
- Negative Transform-Determinanten bei Meshübertragung explizit behandeln: Positionen, Normalen (inverse transponierte Matrix), Winding und Tangenten-Handedness müssen zusammenpassen.
- Beim Beschneiden entstehen neue Schnittkanten: Konturen vereinigen, T-Verbindungen beseitigen, korrekt schließen — einzelne Dreiecksfragmente sind kein fertiges geschlossenes Bauteil.


## Blender-PBR und UV-Verträge

- **Kein 1:1-Transport:** Das Mapping Blender-PBR → Zielmaterial in Unity ist nicht verlustfrei. Die exportierte BaseColor transportiert keinen Bump-Node (ein prozeduraler Bump reist nicht mit der GLB). Ein Cycles-Bild ist keine Quest-Helligkeits- oder Performance-Messung. Projekttexturen wiederverwenden, Texturen höchstens 2048 px.
- **Textur-Typ unterscheiden:** nahtlose PBR-Kachel (`seaside_rock`) gegen UV-Atlas eines gescannten Einzelobjekts (`rock_face_01_diff`); einen Atlas nicht als Repeat-Terrain verwenden.
- **GLB-Export aus Blender mit Rücklesen:** über eigene Export-Materialien exportieren (prozedurale Grundfarbe als konstante Farbe, Bildkorrekturen in neue Exportbilder backen, Bump- und Noise-Knoten entfallen, Boxprojektion auf vorhandene UVs annähern) und danach mit einem unabhängigen GLB-Leser Dreiecke, Weltboxen (Abweichung unter 0,00001 m), Normalen, UVs und 0 externe Ressourcen prüfen; ohne Rücklesen blieben weiße Böden und ein ungültiger UV-Verweis unbemerkt.
- **UV-Kanäle:** genau zwei, UV0 metrisch projiziert, UV1 gepackte Lightmap-UV. UV1 gegen tatsächliche Dreiecksflächen auf Überlappung und Margins prüfen; „UV1 vorhanden“ ist kein Lightmap-Bake. UV0-Wände nach Bogenlänge × Höhe, UV1 eigene nahtlose Belegung statt `GenerateSecondaryUVSet` (Chart-Nähte).

