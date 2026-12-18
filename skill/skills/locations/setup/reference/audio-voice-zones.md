# Audio- und Voice-Zonen — Regeln für neue Locations

> Aufteilung in Zonen und Räume, Zählwerte, Höhen. Das Bauteil im Creator SDK steht in audio-voice-zones.sdk.md (§7 Raumtrennung und der SDK-Hinweis am Ende von §1); die Quelle ist die SDK-README. Regeln für Abstände und Zonengrößen: [tool-placement-and-behavior-rules.md](tool-placement-and-behavior-rules.md) (§4).

## 1. Kernregel: wann reicht ein einfaches Setup?

Zwei Audiozonen-Architekturen kommen vor:

**A. Ein gemeinsames Ambient-Bett:** eine einzige Quelle wird über alle Zonen hinweg nur lauter/leiser geregelt. Pro Zone genügt **ein Zielvolumen** (draußen laut, drinnen leise). Bei überlappenden Zonen gewinnt die zuletzt betretene; es gibt keine Prioritätslogik, sie wird auch nicht gebraucht, weil nur eine Quelle im Spiel ist.

**B. Mehrere Klangbetten mit gegenseitiger Verdrängung:** sobald **mehrere unabhängige Quellen gegeneinander laufen** (etwa Meer, Wald, Feuer, Wasser), reicht ein einfaches Zielvolumen pro Zone nicht mehr.

> Solange eine Location mit einem gemeinsamen Ambient-Bett auskommt, wird pro Zone nur ein Zielvolumen gesetzt (Muster A). Muster B ist erst nötig, wenn mehrere unabhängige Klangquellen gegeneinander laufen, typischerweise weil verschachtelte Gebäude-/Innenzonen jeweils ihr eigenes Ambientbett tragen sollen.

Im Creator SDK baut man beide Muster mit Sound Group und Sound Zone: audio-voice-zones.sdk.md §1.

## 2. Voice-Zonen: gemeinsame Struktur, freie Bedeutung

Der dreistufige Baum (Global, Levels, Sectors) ist **Konvention**; die **Bedeutung der Stufen ist pro Location frei belegt** (Geschosse, Bereiche, Gebäudeteile, Außenraster). Alle drei Stufen beschreiben **dieselbe** Location, zunehmend fein. Priorität ist durchgehend `Low`; eine Abweichung braucht einen Grund.

## 3. Türen und Räume

Räume und Türzonen können außerhalb der Stufenschaltung liegen und sind dann **immer aktiv**, unabhängig von der Qualitätsstufe.

**Regel:** die offene Tür ersetzt die kleine Raumzone durch die große, übergreifende Türzone — der Raum wird akustisch Teil des Flurs. Geschlossen kapselt die Raumzone. **Vorgabe für jede neue Location mit Türsteuerung: Startzustand ist „geschlossen".**

**Audiozone = geklont aus Voice-Zone:** Die Geometrie einer Audiozone wird aus der zugehörigen Voice-Zone geklont (gleiche Größe, gleiche Mitte), nicht unabhängig modelliert.

## 4. Prüfregeln für jede neue Location

- **Eine Sprechzone aus der realen Bodenfläche ableiten**, nicht aus einem EditorOnly-Umriss; große Flächen in konvexe Trigger zerlegen (Fläche vor und nach der Zerlegung gleich).
- Ein akustischer Trigger auf dem falschen Physik-Layer kann Paint-/Teleport-/Sichtstrahlen treffen, ohne physisch zu blockieren — eine Suche nach nur „festen Nicht-Trigger-Collidern" findet diese Fehlerklasse nicht. Physik-Kollisionsmatrix, `QueryTriggerInteraction`-Flags der jeweiligen Raycast-Aufrufe und Layer-/Maskenzugehörigkeit sind drei getrennt zu prüfende Dinge.
- Vor dem Umlegen eines Triggers auf einen neuen Layer die vollständige Kollisionsmatrix dieses Layers prüfen, nicht nur das akute Symptom — ein Layer kann bereits von einem anderen System (z. B. Voice/HMD) mitgenutzt werden.
- Ein bestandener Geometrie-/Positionstest beweist keinen Audio-Übergang und umgekehrt; Positiv- **und** Negativkontrolle getrennt dokumentieren.


