# Location-Anforderungen

Diese Seite nennt die Vorgaben, die eine Location für RAUM erfüllen muss: was sie enthält, welche Features RAUM darin einsetzt und welche technischen Grenzen gelten. Sie gilt für eine Location, die mit dem Creator SDK als AssetBundle ausgeliefert wird. Die Werte sind verbindlich; wer sie unterschreitet oder überschreitet, bekommt eine Warnung oder eine Ablehnung.

## 1. Lieferumfang einer Location

Bis zu **12 gleichzeitige Benutzer**.

**Pflicht (SDK-Mindestteile):** ein `SpawnPoint`-Spawner (wo Personen erscheinen) und eine Voice Zone mit Priority Low, die die gesamte begehbare Fläche abdeckt; sonst startet man im Szenenursprung bzw. hört sich niemand.

**RAUM-Tools nach Bedarf:** was der Auftrag braucht, wird platziert; ein Auftrag ohne Tool-Wunsch braucht keine. Verfügbare Platzhalter und Optionen:

| Feature | Platzhalter | Hinweis |
|---|---|---|
| Workspace Poster | `WorkspacePoster`-Spawner | höchstens eines je Location |
| Bin (Papierkorb) | `Bin`-Spawner | |
| Archive (Zugang zu Uploads) | `Archiv`-Spawner | |
| Toolbox (Kamera, Sticky Notes, Pointer, Stift) | `ToolBox`-Spawner | |
| Wool Ball (Vorstellungsrunde) | `Woolknot`-Spawner | |
| Tool-Spawner (Wand oder Boden) | `ToolSpawner`-Spawner | je nach Bedarf, Höhen und Maße in den Platzierungsregeln |

**Globale Audiozone:** eine Voice Zone über die gesamte Location (Whole Location, Priority Low), **ohne Audio-Okklusion** und mit Standard-Spatial-Settings. Ihre Größe folgt der Szene: die SDK-README nennt als Beispiel eine Box 100 × 35 × 60 m für eine Location von 100 × 60 m mit drei Geschossen. 100 × 100 × 30 m ist die in diesen Anforderungen angesetzte größte Szenenausdehnung, kein fester Zonenwert.

## 2. Was die Features tun

| Objekt | Funktion |
|---|---|
| `SpawnPoint`-Spawner | Startposition der Benutzer |
| `ToolBox`-Spawner | Kameras, Stifte, Pointer, Sticky Notes entnehmen |
| `Bin`-Spawner | gespawnte 3D-Objekte, Booklets und künftige Features löschen |
| `Woolknot`-Spawner | Vorstellungsrunde |
| `WorkspacePoster`-Spawner | Workspace identifizieren, zeigt alle relevanten Einstellungen |
| `Archiv`-Spawner | Zugang zu Model Books und Symbol Books |
| `ToolSpawner`-Spawner | Benutzer wählen daraus im **Edit-Modus** RAUM-Tools und machen sie in der Location nutzbar |

**Wichtig für die Platzierung:** Toolbox, Bin, Woolknot, Workspace Poster und Archive lassen sich in der Workspace-Konfiguration von RAUM **einzeln abschalten**; ein abgeschaltetes Tool erscheint trotz Platzhalter nicht. Platziert wird, was der Auftrag braucht. Die Tool-Spawner werden **nur im Edit-Modus sichtbar** (oder wenn „hide unused tool spawners" aus ist) und stehen im Normalbetrieb also nicht im Weg.

Ein Tool-Spawner ist kein Möbelstück für den Alltag, sondern ein **Montagepunkt, den man im Edit-Modus erreicht**. Es gibt keine Kopplung an Sitzplätze oder Teleportpunkte.

## 3. Technische Grenzen

### Szene
- **Eine** Unity-Szene, aufgeräumt, **ohne Kameras**. Echtzeitlichter sind erlaubt, aber mit Hinweis auf die Leistungskosten (Kosten und Shadow Casting: [lookdev/content.md](../../lookdev/content.md#echtzeitlicht-und-shadow-casting)).
- **Gebackene Lightmaps sind Standard und Pflicht**: 2048 pro Map als Standard, Unity-Lightmapper (Bakery ist kein SDK-Standard); 4096 nur begründet, wenn 2048 nicht reicht. Fehlende Lightmap, fehlende Lightmap-UV oder eine beschädigte Lightmap führen zur Ablehnung.
- Reflection Probes, Light Probes und eine eigene Skybox sind optional (sonst gilt die Standard-Skybox von RAUM).
- Maßstab **1:1 in Metern**, **Y-up**, bei Locations nach diesen Anforderungen maximal **100 × 100 × 30 m** (+25 Y / −5 Y); die SDK-README nennt für eigene Locations kein festes Limit, im Zweifel gilt ihre Angabe. Z-up wird abgelehnt.
- Die Szenenabmessung begrenzt die globale Audiozone und bestimmt die Verfügbarkeit des **Space Grid**.
- Lichte Höhe **≥ 4,62 m**, wo Tools stehen (siehe [material-light-geometry-rules.md](../../lookdev/reference/material-light-geometry-rules.md)); höher ist egal, darunter Warnung.
- Alle begehbaren Teile brauchen **Collider**; wo nicht teleportiert werden soll, ebenfalls Collider setzen.

### Budgets

| | ideal | üblich | Ablehnung ab |
|---|---|---|---|
| Dreiecke | 600 tri/frame | < 75 k | > 1 Mio |
| Shader/Materialien | < 3 | < 15 | > 250 oder nicht unterstützt |
| Texturauflösung | 512 px | < 2048 px | > 4096 px |
| Renderzeit pro Bild | < 10 ms | < 12 ms | > 22 ms |
| Draw Calls | < 5 | < 100 | > 1500 |
| Speicher | < 50 MB | < 250 MB | > 750 MB |

Texturkompression: Android ASTC 6×6 bis 12×12, Windows DXT1/BC1.

### Renderer
Vulkan, URP; die Unity-Version ist genau die, die die SDK-README nennt.

### Optimierung
- **LOD benutzen; Unity Occlusion Culling wird nicht unterstützt.** RAUM bringt sein eigenes raycastbasiertes System mit.
- **LOD BIAS auf 0,70.**
- Transparenz nur wenn unvermeidbar.
- Prefabs für wiederkehrende Elemente, GPU-Instancing aktivieren, unlit oder einfache URP-Shader bevorzugen.
- Bei Audioquellen **Doppler abschalten** (Doppler 0; 3D-Quellen mit Spatialize an).
- Maßnahmen bei überschrittenem Budget: [performance-optimizations.md](performance-optimizations.md).

## 4. Verwandte Maße

- **Avatar:** Augenhöhe **1,62 m**, Bezugsperson 1,78 m, Handband 0,9 bis 1,3 m. Die Figur ist eine Büste ohne Arme und Beine (siehe [avatar-standard.md](../../../shared/core/reference/avatar-standard.md)).
- **Spawner im Setup:** Anzahl, Konfiguration, Höhe zur richtigen Bodenebene, Wandnormalen und Freiraum je Familie stehen in den Platzierungsmaßen der [tool-placement-and-behavior-rules.md](../../setup/reference/tool-placement-and-behavior-rules.md) (Abschnitt 3.2 Maße) und den Entscheidungsregeln in [placement-decision-rules.md](../../setup/reference/placement-decision-rules.md).
