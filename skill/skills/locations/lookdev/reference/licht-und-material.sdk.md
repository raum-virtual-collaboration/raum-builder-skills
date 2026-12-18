# Licht und Material (SDK-Weg)

- **Wofür:** Welche Licht- und Materialfunktionen auf Quest und Windows laufen und wie eine Location mit gebackenem Licht aufgebaut wird.
- **Wer liest das:** Wer eine Location oder ein Objekt im Creator-SDK-Projekt beleuchtet und für Quest und Windows baut.
- **README-Stand:** f3e1d7260 (API-Level 8), ursprüngliche Quelle README (seit f3e1d7260 nicht mehr dort, diese Datei ist maßgeblich) §8.5 `quest-lighting`

<a id="quest-lighting"></a>

## Licht und Materialien

RAUM rendert mit URP. Ein Quest-Headset nutzt die Qualitätsstufe *Medium* des Projekts (`Medium_PipelineAsset`), ein
Windows-Computer *Very High*. Plane für Medium und prüfe den Look mit dieser Stufe: `Project Settings → Quality`.

| Funktion | Quest | Windows | Was zu tun ist |
|---|---|---|---|
| HDR | aus | an | Emissive-Farben über 1 werden auf Quest abgeschnitten: Baue den Look nicht auf Bloom oder sehr hellen Werten. |
| Schatten des Haupt-Directional-Light | an, harte Kanten | an, harte Kanten | Besser gebacken. |
| Weiche Schatten | aus | aus | Backen. |
| Schatten anderer Lichter | aus | an | Backen, sonst sehen Quest und Windows verschieden aus. |
| Weitere Echtzeit-Lichter pro Objekt | 4 | 2 | Backe das Raumlicht; nutze Echtzeit-Licht nur für einzelne Effekte. |
| Opaque Texture | aus | aus | Shader, die das Bild hinter sich lesen (*Scene Color*: Brechung, Milchglas), funktionieren nicht. |
| Depth Texture | **nicht verfügbar** | verfügbar | Shader, die die Szenentiefe lesen (*Scene Depth*: weiche Partikel, Depth Fade, Wasserkanten), funktionieren auf Windows und Apple Vision Pro, nicht auf Quest: Gib Quest einen Look ohne sie. |

**Kein Tonemapping, keine Belichtung:** RAUM wendet weder Tonemapping noch Belichtungs- oder Weißabgleich an. Was aus der Lightmap oder einem Emissive-Material mit einem Wert über 1 kommt, wird abgeschnitten und erscheint als reines Weiß ohne Zeichnung. Stelle die Lichtstärken so ein, dass helle Flächen im gebackenen Ergebnis unter 1 bleiben, und prüfe den Bake auf ausgebrannte Flächen, bevor du baust.

**Eine Location mit gebackenem Licht**
1. Markiere, was sich nie bewegt, als statisch (*Contribute GI*) und setze die Raumlichter auf *Baked*.
2. Füge eine **Light Probe Group** hinzu, die den begehbaren Bereich abdeckt, vom Boden bis über Kopfhöhe, mit mehr Probes
   dort, wo Licht in Schatten übergeht. Avatare und bewegte Objekte beziehen ihr Licht aus den Probes: Ohne sie passen sie
   nicht zum gebackenen Raum.
3. Füge pro Raum eine **Reflection Probe** (*Baked*) hinzu: Metall und glatte Flächen zeigen dann den Raum statt den Himmel.
4. Backe, dann speichere die Szene: Die Lightmaps und Probes kommen mit ihr ins Bundle.
5. Lösche die *Main Camera* und das *EventSystem*; der **Check**-Tab meldet beide.
