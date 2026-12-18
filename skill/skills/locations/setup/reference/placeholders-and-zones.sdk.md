# Platzhalter und Zonen (Creator SDK)

- **Wofür:** Host-erzeugte Collider, Platzhalter für RAUM-Tools und Audio- und Voice-Zonen im SDK-Projekt.
- **Wer liest das:** `raum-location-setup` beim Platzieren von Platzhaltern, Zonen und Audio.

## Host-erzeugte Collider

Beleg: anonymisierter Projektfall.

- `Spawner_SnapDropZone`, `Spawner_TeleportDestination` und Voice Zone tragen im Authoring **keinen** Collider; der Host erzeugt ihn zur Laufzeit. Ein Layer-Fix am Authoring-Objekt wirkt dort nicht oder ist UNVERIFIED. Die Ride Area dagegen nutzt den eigenen Bodencollider oder die selbst gesetzte Box *Boarding Size/Center* (README `#ride-area`).
- Gegenmittel ohne Layer: Größe, Position und *Trigger Offset* so wählen, dass die Box nicht in die Landehülle ragt (Beispiel: 0,8 × 2,0 × 0,8 m über einem Teleportziel; Maß nicht im SDK belegt) und nicht in den Strahlweg. Beispiel: Edelstein-Altäre 0,36 × 0,25 × 0,36 m statt 0,5-m-Würfel, Kristall 0,3 × 0,25 × 0,3 m mit *Trigger Offset* −0,1 m (der Snap-Punkt bleibt).
- Eigene Trigger und Sensoren (Button-Druckzonen, Fangebenen) auf `Ignore Raycast` legen und die Kontaktmatrix prüfen: der Layer kollidiert weiter mit Default/Tool/ThirdParty/Player, ein Query mit Maske `~0` trifft ihn weiter. Als Builder-Assert absichern, nicht als einmalige Handarbeit.
- Presence Zone: Mesh nie am Zonenobjekt (Befund `zone-mesh-blocks-teleport`, README `#presence-zone`). RAUM legt das reine Zonenobjekt zur Laufzeit auf Ignore Raycast; ein Mesh daran hält es auf seinem Layer, darum das Zonenobjekt rein halten.

## Platzhalter für RAUM-Tools

Beleg: anonymisierter Projektfall. Welche Platzhalter von der Workspace-Konfiguration abhängen (*config*): README `#placeholders`.

- **Ein Spawner in der Szene ist kein funktionierendes Tool.** Sind `woolKnot`, `weatherStation`, `workspacePoster` oder `ladders` in der Workspace-Konfiguration `false`, bleibt das Tool unsichtbar, auch über viele Builds; die Workspace-Konfiguration wird host-seitig geprüft.
- Konsequenz: die Workspace-Konfiguration als Rohdatei (vom Workspace-Betreiber oder RAUM-Support) sichern und die Flags vor dem Bau prüfen (`scripts/host_prereq_check.py`). Nicht clientseitig „reparieren“, keinen zweiten Spawner anlegen. Eine Serverfreischaltung nur mit ausdrücklichem Auftrag, als externe Abhängigkeit mit konkretem Änderungsbedarf melden.

### Werkzeug-Panel, Tafeln, Zeichnen und Video

- **Das Werkzeug-Panel heißt in der Doku anders als im Code (Fallstrick).** Per Skript nach der Klasse `ToolSelectorSpawner` suchen; Prefab und Doku heißen `Spawner_ToolSpawner`. Eine Suche nach dem Doku-Namen findet die Komponente nicht.
- **Id des Werkzeug-Panels.** RAUM konfiguriert die Tools eines Panels über seine Id: jedes `Spawner_ToolSpawner` bekommt eine Id, und keine Id kommt zweimal vor, sonst erhalten zwei Panels dieselben Tools. Der Check meldet beides als Fehler (`tool-selector-no-id`, Abhilfe *Use name*; `tool-selector-duplicate-id`, Abhilfe *Make unique*; README `#check-findings`, Panel: `#tool-selection-panel`).
- **Whiteboard und Poster im Werkzeug-Panel haben keine Wirkung (Red Flag).** Im Werkzeug-Panel nie Whiteboard oder Poster eintragen: die Fläche bleibt in RAUM leer, und der SDK-Check meldet es nicht. Für eine Tafel an einer Wand Canvas (Canvas Board mit 15 Methodenvorlagen, ersetzt das eingestellte Whiteboard) oder Display nehmen, für ein Poster `Spawner_WorkspacePoster` oder `Spawner_Billboard`.
- **Werkzeuge nach Bedarf platzieren (README `#tool-routing`).** Handwerkzeuge (Pen, Bebber Block, Laser Pointer, Camera) kommen aus `Spawner_ToolBox`. Wand- und Bodenstationen (Display, Canvas Board, Blox, 3D Stage, Smart Desk = Taskdesk, Smart Pod, Tables, Shelf, World Map, Persona, Platforms, Stairs, Remote Desk, wählbare Music Box) kommen aus `Spawner_ToolSpawner` mit *Override Tool Config* an und dem passenden Eintrag angehakt; einen eigenen `Spawner_Display`, `Spawner_Video`, `Spawner_Canvas` oder `Spawner_Table` gibt es nicht. Ohne Platzhalter liefert die App VR Keyboard, Option Menu, Wormholes und AirCursor (aus dem Menü eines Displays).
- **Zeichnen und Video sind Plattform-Werkzeuge.** Für Zeichnen das eingebaute 3D-Zeichnen, für Video das Display mit seiner eigenen Steuerung nutzen, statt beides nachzubauen. SDK-Inhalt nur darum herum planen: das SDK startet kein Video, erfährt nicht, ob es läuft, und kann Zeichnungen weder löschen noch begrenzen; keine Steuerung versprechen, die es nicht gibt.

## Audio und Voice im SDK

Praxiserfahrung steht in der Komponententabelle in [components-experience.sdk.md](components-experience.sdk.md) (Voice Zone, Music Speaker Group, Event Gate, Presence Zone, Bot). Die Musik getrennter Räume trennt man über Reichweite und Stumm/`FadeOut()`, nicht über Wände. Regeln: README `#voice-zone`, `#music-speaker-group`, R6/R7 unter `#rules`.
