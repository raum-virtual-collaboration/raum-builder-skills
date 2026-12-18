# Modell- und Szenenregeln mit dem Creator SDK

> **Für Arbeit mit dem Creator SDK.** Die allgemeinen Regeln stehen in [model-scene-rules.md](model-scene-rules.md). Hier steht, was die SDK-README zu diesen Regeln sagt (Quelle: [SDK-README](../../../../sdk/README.md)); überwiegend als Verweise auf Anker, mit einer Ausnahme: das vollständige Quest-Budget (Abschnitt [Quest-Budget](#quest-budget)) steht hier.

## 1. Maßstab

> *Zum Maßstab:* Für ein Modell von einer Agentur oder aus CAD nennt die README Meter und Y oben, Format GLB oder FBX (README `#grabbable-spawner-parts`, Regel R9 in `#rules`). Modellformate und Importregeln: [model-import.sdk.md](../../../locations/setup/reference/model-import.sdk.md).

## 2. Wiederverwendung und Referenzierung

> *Zu den Prefabs:* Ein wiederkehrender Baustein wird **einmal** gebaut, als eigenes Prefab gespeichert und als Instanzen platziert, nicht kopiert ([Prefabs](../../../locations/setup/reference/combining-blocks.sdk.md#prefabs)). Kleine Unterschiede sind Overrides der Instanz, eine strukturell andere Station ist eine Prefab-Variante; Szenen und Prefabs vor dem Check speichern, der Check liest nur geöffnete Szenen ([Prefabs](../../../locations/setup/reference/combining-blocks.sdk.md#prefabs), Regel R3 in `#rules`).

## 5. Leistung

> *Zu `Contribute GI` ohne `Batching Static`:* In Display Scenes (README `#display-scenes`, weil RAUM die Szene verschiebt und dreht) sowie bei geschalteten oder animierten Objekten ist `Contribute GI` **ohne** `Batching Static` zulässig und richtig; `Batching Static` nur auf dauerhaft statischer Location-Geometrie setzen.

> *Zu den Budgets:* Die vollständige Quest-Budget-Tabelle der README steht unten ([Quest-Budget](#quest-budget)). Einzelobjekte: README `#grabbable-spawner-parts`. Der Szenen-Audit läuft auch als `Raum.Sdk.Editor.SdkAudit`. Quelle: README, Abschnitt „Performance budget for Quest“.

<a id="quest-budget"></a>

### Performance-Budget für Quest

Plane mit diesen Zahlen, wenn Personen mit einem Quest-Headset beitreten. Bleibe im üblichen Bereich; Inhalt über der
Obergrenze ist zu schwer.

| Was | Zählt für | Üblich | Obergrenze |
|---|---|---|---|
| Dreiecke | die Ansicht | unter 75.000 | 1.000.000 |
| Draw Calls | die Ansicht | unter 100 | 1.500 |
| Renderzeit pro Frame | die Ansicht | unter 12 ms | 22 ms |
| Speicher | die ganze Szene | unter 250 MB | 750 MB |
| Shader und Materialien | die ganze Szene | weniger als 15 | 250 |
| Texturgröße | jede Textur | bis 2048 px | 4096 px |
| Lightmap-Größe | jede Lightmap | 2048 px | 4096 px, nur wo 2048 nicht reicht |

- **Die Ansicht** ist, was die Kamera in einem Frame zeichnet. Prüfe die Stellen mit dem meisten Inhalt in der Ansicht,
  nicht den Durchschnitt.
- **Zähle, was gezeichnet wird.** Bei LOD Groups zählt die Stufe, die gezeigt wird, nicht die Summe aller Stufen. Die Zahl
  der Renderer ist nicht die Zahl der Draw Calls.
- **Zähle die Dreiecke einer Grundform, bevor du sie vervielfachst.** Kugeln oder Kapseln der Unity-Standardobjekte haben 6.000 bis 8.000 Dreiecke; wenige davon, mehrfach verwendet, treiben eine Szene schnell weit über das Budget. Solche Formen durch einfache ersetzen und mit dem Wert der Ansicht aus der Tabelle (unter 75.000 an der vollsten Stelle, aus Augenhöhe gemessen) vergleichen.
- **Schau von dort, wo Personen stehen:** Das *Stats*-Overlay der Game-Ansicht zeigt Dreiecke und Batches für die Ansicht
  der Kamera. Es ist eine erste Schätzung im Editor; das Headset entscheidet.
- **Backe das Licht.** Echtzeit-Schatten und Echtzeit-Reflection-Probes sind das Teuerste, was du für Quest hinzufügen
  kannst. *Optimize Performance* (README `#helper-components`) macht Reflexionen auf Headsets günstiger.
- **RAUM-Werkzeuge und Avatare kommen zu deinem Inhalt hinzu:** Lass Platz dafür.
- Der Szenen-Audit (`RAUM → Scene Audit`, README `#scene-audit`) zählt die Dreiecke und Materialien der ganzen Szene und
  listet jede Texturgröße. Seine Dreieckszahl kann höher sein als der Wert für die Ansicht in dieser Tabelle: Das allein
  ist kein Problem.

## 6. Übergabe: Abhängigkeiten der editierbaren Szene

Bei der Übergabe die Abhängigkeiten aus der **gespeicherten** Szene samt Prefabs ermitteln, nicht aus dem gebauten Bundle. Skript-GUIDs und benötigte Felder mit dem Creator SDK abgleichen, fehlende Komponenten durch öffentliche SDK-Bausteine ersetzen und benötigte Schriften mit ins Übergabepaket legen. Der Host kann das fertige Bundle laden, obwohl das Projekt beim Import fehlende Skripte oder Schriften meldet. Messung: die vollständige Abhängigkeitsliste mit SDK und Übergabepaket vergleichen; beim erneuten Öffnen im Ziel keine fehlenden Skripte oder Schriftdateien.

## 7. Display Scene

Eine Display Scene hat eigene Maße und Regeln ([README, Display Scenes](../../../../sdk/README.md#display-scenes)):

- **Fläche:** 8,3 × 8,3 m, Maßstab 1:1 in Metern; RAUM skaliert oder beschneidet nichts, Größeres ragt in die Umgebung.
- **Ein Root-Objekt** bei 0, 0, 0 ohne Rotation, alles andere darunter; 0, 0, 0 ist die Mitte der Fläche auf dem Boden.
- **Static-Flags:** RAUM verschiebt die Szene nach dem Laden; *Batching Static* bleibt aus, *Contribute GI* für das Backen ist erlaubt.
- **Begehbar:** Personen können auf die Fläche treten und im Inhalt stehen; für einen Boden, Stufen oder ein Podest eigene Collider anlegen.
- **Ohne RAUM-Werkzeuge:** keine Spawner-Prefabs und keine Grabbable Spawner; die gehören in die Location.
- **Licht:** RAUM schaltet Lichter, Kameras und Audio Listener der Szene ab; gebackenes Licht, Emissive oder Unlit verwenden und eine Szene liefern, kein Prefab.
- Die Budgets aus dem [Quest-Budget](#quest-budget) gelten auch hier.
