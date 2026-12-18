# Erstes interaktives Objekt

- **Wofür:** Ein erstes, vollständiges interaktives Objekt bauen: Lampe mit Schalter, den alle sehen, auch Späteinsteiger.
- **Wer liest das:** Wer zum ersten Mal ein interaktives Objekt mit dem Creator SDK baut.
- **README-Stand:** f3e1d7260 (API-Level 8), ursprüngliche Quelle README (seit f3e1d7260 nicht mehr dort, diese Datei ist maßgeblich) §2.1, Anker `first-interactive-object`

<a id="first-interactive-object"></a>

## 2.1 Dein erstes interaktives Objekt

Eine Lampe mit einem Schalter, den alle sehen, auch Späteinsteiger. Dazu ein Klick-Sound, von Hand verdrahtet.

1. **Der Schalter.** Erzeuge einen kleinen Würfel `LampSwitch` dort, wo der Schalter sein soll. Haken beim Box Collider: *Is Trigger*.
   **Add Component → RAUM → Interact → Interactive Button**, *Mode* = Toggle.
2. **Die Lampe.** Erzeuge ein Point Light `LampLight` (oder nimm das Licht deines Lampenmodells). Füge `LampLight` in die Liste *Active When On* des Schalters ein. Das Licht folgt jetzt dem Schalter für alle, auch für Späteinsteiger. Der Zustand liegt im gespeicherten Zustand des Workspace.
3. **Ein Event von Hand verdrahten.** Füge `LampSwitch` einen **Audio Source** mit einem Klick-Sound hinzu (*Play On Awake* aus, *Spatial Blend* 1 und *Spatialize* an; siehe README `#sounds`).
   Drücke in der Liste **On Clicked** des Buttons **+**. Ziehe `LampSwitch` aus der Hierarchy in den leeren Objekt-Slot. Wähle im Funktionsmenü **AudioSource → Play ()**. Alle, die gerade anwesend sind, hören den Klick. Späteinsteiger hören ihn nicht (es ist ein Event, kein Zustand).
4. **Parameter.** Eine Funktion mit Parameter erscheint zweimal im Menü. Unter *Static Parameters* tippst du den Wert im Inspector ein (z. B. Synced Selector `Select` mit 2). Unter *Dynamic …* gibt das Event seinen eigenen Wert weiter (z. B. On Selection Changed (int) eines Synced Selector → Animator Set Int → *Dynamic int* `SetValue`).
5. **Prüfen und ausprobieren.** Speichere die Szene. Starte **RAUM → Building Blocks, Tab Check** und behebe, was dort steht. Baue danach und probiere es in RAUM aus (README `#building-and-delivering`), erst allein, dann mit anderen. Der Play-Modus von Unity führt den Button und die Lampe nicht aus (README `#testing`).
