# SDK-Beispielszene (Funktionsnachweis)

- **Wofür:** Beschreibt die vom SDK erzeugte Beispielszene mit Beispielen für alle Ziele aus „I want to“, damit du Verdrahtung und Wirkung nachschlagen kannst.
- **Wer liest das:** Wer wissen will, wie ein SDK-Teil in der Praxis verdrahtet ist, oder die Beispielszene bauen und prüfen will.
- **README-Stand:** 07fadc025 (API-Level 8), Quelle README §3.7 (SDK-Beispielszene)

<a id="beispielszene"></a>

## SDK-Beispielszene: jeder Anwendungsfall zum Ausprobieren

Die SDK-Beispielszene zeigt das als Funktionsnachweis; nicht als Vorlage kopieren.

`RAUM → SDK Showroom → Build Showroom` erzeugt eine Location mit **Exponaten** für die Ziele aus [Ich will …](../../../interactive-assets/interactions/reference/absicht-zu-baustein.sdk.md#i-want-to):
einen Lichtschalter, den alle sehen, eine Schublade, einen Platz für ein Teil, eine Countdown-Station, Bedienelemente
für Bediener, einen Lift, eine Trainingsstation mit Ergebnissen … in den Zonen A–H (Basics; Doors, drawers, moving
parts; Objects and places; Logic and values; People and roles; Training and results; Movement; Characters).

- Jedes Exponat steht auf einem Sockel mit einem **Schild**: *Try* (was zu tun ist) und *Expect* (was für wen geschehen
  muss). Die kleine Tafel darunter sagt, **wie es gebaut ist**: *Built with* (die Komponenten und die Einstellungen, auf
  die es ankommt), der README-Abschnitt und *Check by hand*, also was nur ein Mensch beurteilen kann (Stimmen, eine
  Fahrt, die Sprache einer Figur).
- Exponate, die Varianten einer Komponente zeigen, teilen sich einen Sockel: Türen und Schubladen von Hand und per
  Button, ein Platz für ein Teil mit dem richtigen Teil, Sperren und Schließen, wer ein Bedienelement benutzen darf
  (Vortragende, der Bediener, ein Schritt) …
- Ein **leuchtender Rahmen** markiert jeden Platz für ein Teil (eine Box, wo der Platz in der Luft hängt). Der Rahmen
  gehört nur zur Beispielszene: Ein Spawner_SnapDropZone hat in RAUM keine eigene sichtbare Markierung. Gib deinen
  Plätzen selbst eine.
- Was du loslässt, bleibt liegen, wie überall in RAUM: **Reset** stellt es zurück.
- Jedes Exponat ist **ein eigenes Prefab** (`Assets/RAUM SDK Showroom/Generated/Showroom/Exhibits/<zone>/`): Öffne es,
  um zu sehen, wie es verdrahtet ist, oder ziehe es in deine Location und ändere es (siehe
  [Prefabs und Varianten](combining-blocks.sdk.md#prefabs)).
- Jedes Exponat hat einen eigenen **Reset**-Button (eine Reset Area am Exponat).
- `RAUM → SDK Showroom → Build Showroom Bundles (Windows + Android)` baut das Bundle `sdkshowroom` (nach
  `AssetBundles/SdkShowroom`, mit eigenem Build-Settings-Asset): Zum Hochladen siehe das [RAUM Help Center](../../../shared/core/reference/raum-help-center.md); so lässt sich die Beispielszene in
  RAUM mit mehreren Personen ausprobieren. **Ausprobieren nur in einem eigenen Test-Workspace, nie in einer Lieferung**:
  das Bundle `sdkshowroom` gehört nicht in die Upload-Liste eines Auftrags
  ([Bundle-Typ](object-assetbundle.sdk.md#bundle-typ)).

RAUM-Bedienung: siehe [RAUM Help Center](../../../shared/core/reference/raum-help-center.md), Anker `#hc-07-asset-management-upload-download-3d-media-assets`

Die Beispielszene wird erzeugt: Wer das Menü erneut ausführt, ersetzt die Szene und die Exponat-Prefabs. Kopiere ein
Exponat, bevor du es änderst.
