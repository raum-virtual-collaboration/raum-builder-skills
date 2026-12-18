# Material: Bauteile im Creator SDK

> **Nur mit dem Creator SDK.** Die allgemeinen Material-Regeln stehen in [material.md](material.md) und [material-light-geometry-rules.md](material-light-geometry-rules.md). Hier steht, was die SDK-README zu Material und Texturen sagt (Quelle: [SDK-README](../../../../sdk/README.md); nur Verweise auf Anker, keine Inventare).

## Was die README zu Material sagt

- **Modell mit Material liefern (Regel der README):** FBX oder GLB/glTF, das `.meta` eines kopierten Modells bleibt erhalten, damit Referenzen halten (README `#rules`). Fehlendes Mesh, Material oder Prefab meldet der Check als `missing-asset`, KTX2-Texturen ohne KTX-Paket als `ktx2-package-missing` (README `#check-findings`).
- **Farb- oder Materialvarianten eines Modells:** das Material wird über Synced Selector und Animator getauscht, die Geometrie existiert einmal ([Rezept `colour-variants`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#colour-variants)). Eine animierte Farb-Property erzeugt je Renderer eine Materialinstanz und bricht das Batching; die Varianten sollten denselben Shader nutzen.

## Was die README nicht sagt

Die README nennt keine Texturgröße, keine Texeldichte, keinen Realscale-Wert und keine Lightmap-Vorgabe. Die Werte in [visual-quality.md](visual-quality.md) sind deshalb keine README-Werte; der Check des SDK prüft sie nicht (Messung: Script folgt).

## Material mit Shader aus einer anderen Pipeline

Stammt ein Material oder ein Asset-Set aus einer anderen Pipeline und nutzt einen Shader, den nur deren Host kennt, liegt im Creator-SDK-Projekt kein Shader-Quellcode vor. Daraus folgt:

- Im Creator-SDK-Projekt gibt es für dieses Material nur eine **URP-Lit-Näherung** (Farbe, Textur, grobe Werte), nie den Original-Look. Das steht im Bericht als bekannte Abweichung, nicht als Fehler des Builds.
- Die Herkunft je Material vor dem Bau klären (aus einem fremden Bundle, aus dem SDK, selbst gemacht) und die Lücke dem Nutzer nennen, bevor Instanzen in großer Zahl gesetzt werden.
- Die Plattformliste vorab prüfen: gibt es für das Quell-Bundle alle Plattformen aus `Plattformen:` in `RAUM_MODE.md`? Fehlt eine Plattform (zum Beispiel das macOS-Bundle), lässt sich dort weder vergleichen noch prüfen. Das ist ein offener Punkt für die Lieferung, nicht stillschweigend zu übergehen.
