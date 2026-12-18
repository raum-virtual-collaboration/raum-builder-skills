# SDK-Beispielszene (Funktionsnachweis)

- **Wofür:** Ordnet die Beispielszene ein, die das SDK mitbringen kann, damit du sie als Nachschlagehilfe für Verdrahtung und Wirkung nutzt und nie als Vorlage.
- **Wer liest das:** Wer wissen will, wie ein SDK-Teil in der Praxis verdrahtet ist.
- **README-Stand:** f3e1d7260 (API-Level 8). Die README beschreibt die Beispielszene nicht mehr; Menüpunkte und Pfade stehen deshalb nicht hier.

<a id="beispielszene"></a>

## SDK-Beispielszene: Funktionsnachweis, keine Vorlage

Das SDK kann eine Beispielszene mit Exponaten mitbringen, in der Komponenten als Funktionsnachweis stehen. Wie du sie
erzeugst oder ob dein SDK-Stand sie enthält, steht nicht in der README: **UNVERIFIED**, im Projekt nachsehen und nichts
voraussetzen. Bau nie aus ihr nach.

- Nutze sie nur, um die **Verdrahtung** einer Komponente im Inspector abzulesen. Ziele und Bausteine stehen in
  [Ich will …](../../../interactive-assets/interactions/reference/absicht-zu-baustein.sdk.md#i-want-to), die Rezepte im
  [Rezepte: Index](../../../interactive-assets/interactions/reference/rezepte/index.sdk.md).
- Layout, Idee, Stationsnamen, Prefabs und Bundle der Beispielszene übernimmst du nie. Raumidee, Stationen und Aussehen
  kommen aus `Konzept.md`.
- Ein Exponat ist ein eigenes Prefab; wiederholte Teile deiner Location legst du als eigenes Prefab an (siehe
  [Prefabs und Varianten](combining-blocks.sdk.md#prefabs)).
- Das Bundle `sdkshowroom` (`AssetBundles/SdkShowroom`) gehört nicht in die Upload-Liste eines Auftrags
  ([Bundle-Typ](object-assetbundle.sdk.md#bundle-typ)); ausprobieren nur in einem eigenen Test-Workspace. Zum Hochladen
  siehe das [RAUM Help Center](../../../shared/core/reference/raum-help-center.md).
