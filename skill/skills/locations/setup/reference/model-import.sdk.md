# Modell-Import im SDK-Projekt (Creator SDK)

- **Wofür:** Wo Modellformate, Importregeln und Modellbefunde stehen, und was beim Import in ein platziertes Modell aus Projekten bekannt ist.
- **Wer liest das:** `raum-model`; kein Segment mit Interaktions-Bausteinen muss diese Datei lesen.

## Wo steht was

- **Formate und Importregel:** README `#rules`, Regel R9 (Modellformate und das Mitkopieren der `.meta`-Dateien).
- **Befunde zum Import:** `ktx2-package-missing` (KTX2-Texturen ohne KTX-Paket) und `missing-asset` (fehlendes Mesh, Material oder Prefab), beide in README `#check-findings`; die Prüfung selbst: [sdk-doctor.sdk.md](sdk-doctor.sdk.md).
- **Modell für ein platziertes Objekt vorbereiten:** README `#model-physics`, `#model-snap`, `#handle-in-placed-model`; was in welcher Art erlaubt ist: README `#what-works-where`.
- **Keine Inventare hier:** Formate, Felder und Regeln stehen nur in der README ([Vorrang und Lesen](sdk-working-rules.sdk.md)).

## Praxiserfahrung zu platzierten Modellen

Praxisregeln zu Objekten als AssetBundle: [object-assetbundle.sdk.md](object-assetbundle.sdk.md).

- *Mitte und Größe des platzierten Modells*: RAUM nimmt die Bounds **aller** Renderer,
  inaktive eingeschlossen (`DynamicBoundsData`, README `#what-works-where`). Eine verborgene 7-m-LineRenderer-Bodenlinie
  verschob ein Wurfspiel-Modell um 1,9 m und machte es 7 m breit; ein leerer Trail Renderer zählt am Prefab-Asset als
  ~1 m (Ball 0,24 → 1 m, Pfeil 0,75 → 1,31 m). Keine Line-/Trail-Renderer auf platzierten Modellen. Kern-Fehler:
  sobald irgendein `IgnoreBoundCalculation` im Prefab liegt, zählt **nur der erste** Renderer (FireFighter-Parcours
  0,5 m statt 4 m; Abhilfe: großer erster Renderer, z. B. Bodenplatte). Messen mit dem Model-Book-Harness `Register`
  (druckt Mitte und Größe).
- *`Resources.GetBuiltinResource<Mesh>("Sphere.fbx")` hat Radius 1* (Bounds 2 m), nicht 0,5 wie
  `CreatePrimitive(Sphere)`: nach Radius skalieren, nicht nach Durchmesser (Knickkugeln in einem Parcours waren doppelt so dick
  wie der Draht und sahen aus wie Perlen).
