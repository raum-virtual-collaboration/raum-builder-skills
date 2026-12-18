## 3. Tool-Positionierung

Dieses Dokument trägt die Regeln für Höhen, Abstände, Anordnung und Zonenlogik der RAUM-Tools. Das Bauteil im Creator SDK steht in tool-placement-and-behavior-rules.sdk.md.

### 3.1 Was ein Tool-Spawner ist


> Tool-Spawner sind Menüpunkte, kein Mobiliar; Sichtbarkeit hängt vom Edit-/Hide-Modus ab. Das später gespawnte Tool muss zur Tätigkeit und zum Zugangsweg passen. Eine große Location kann sowohl periphere als auch zentrale Bodenanker enthalten.

### 3.2 Maße — verbindlich

Die Werte sind die Vorgabe für platzierte RAUM-Tools. RAUM-Tools werden nach Bedarf des Auftrags gesetzt, mit diesen Höhen.

> Ankerhöhen über dem Boden:
> | Feature | Vorgabe |
> |---|---|
> | **Wand-Spawner** | y **105,50 cm**, 1 cm vor der Wand |
> | **Boden-Spawner** | y **0,50 cm**, RotX −90° |
> | **Toolbox** | y **100,00 cm**, z 2,73 cm |
> | **Archiv** | y **41,21 cm** |
> | Workspace Poster | y **110,28 cm**, rotY 180° |
> | Bin, Woolknot, Spawn Point | 0 |

> W-Anker-forward zeigt zur vorgesehenen Raum-/Bedienseite; **F-Anker-forward zeigt nach oben**. Dessen horizontale Nutzungsrichtung aus der resultierenden Toolrotation ermitteln.

> **Nur Position und Y-Rotation ändern.** Umbenennen, Duplizieren, Skalieren oder sonstiges Verändern der Spawner-Prefabs ist nicht vorgesehen. Ihre Kindobjekte werden **nie** einzeln angefasst — bewegt wird das Elternobjekt.

> Features **auf dem Boden der Ebene** platzieren und nicht nach oben versetzen. Um jedes Tool genug Freiraum lassen, damit nichts durchschneidet (Toolgeometrie und Bedienraum prüfen).


### 3.3 Anordnung

> Es gibt mindestens **drei übliche Anordnungstypen**, keine abschließende Zulässigkeitsliste. Den Typ aus Nutzung und Geometrie bestimmen:
> | Typ | Ausrichtung |
> |---|---|
> | **an der Wand** | senkrecht zur Wand, Anker auf Bedienhöhe |
> | **Ring um die Raummitte** | nach innen ausgerichtet |
> | **Zuschauerfeld** | alle mit **derselben** Rotation, bodenbündig |

> Den Abstand zur Wand aus Toolbreite/-tiefe, Wandkrümmung und Bedienraum bestimmen. Weder Kreisform noch Orthogonalität erzwingen einen Ring. Ganze Toolgeometrie statt nur eines Strahls hinter dem Marker prüfen.

> Marker einheitlich benennen (Wand oder Boden und laufende Nummer).

> Je Teleportziel schalten zwei Trigger-Ereignisse den Zielpunkt.

---

## 4. Wie Dinge funktionieren müssen

### 4.1 Voreingestellte Zustände

> **Alles, was geöffnet werden kann, ist im Bundle geschlossen gespeichert.** Türen zu, Infopanels aus, Regionsinhalte inaktiv. Der Türbaustein erzwingt das beim Start für Türen; für alles andere ist es Autorenpflicht.

> Geschaltete Regionsinhalte sind **im Bundle als inaktiv gespeichert** und werden nur durch ihren Trigger aktiviert.

### 4.2 Türen und Sprachzonen

> *Stufenfeld je Zone: tool-placement-and-behavior-rules.sdk.md.*

> Die **Türzone deckt nur die Region der Tür ab:** die Grundfläche des Raums plus **etwa 1 m zu jeder Seite und 3–4 m vor der Tür**, so hoch wie der Raum, damit man in der Tür und kurz davor beide Seiten hört. Größer hört der offene Raum die halbe Etage mit (Prüfgrenze: ab 4× dem Raumvolumen). **Ausnahme mit Absicht:** ein Hörsaal, dessen Vortrag bei offener Tür in den Flur tragen soll.
> Doppeltür: beide Flügel gemeinsam auswerten. Eine Location kann je Flügel allein schalten — schließt man einen Flügel, während der andere offen ist, ist der Raum akustisch zu.

> **Überlappung ist das Werkzeug, mit dem Zonen Orte verbinden.** Zwei Personen hören sich, wenn sie **mindestens eine Zone (oder Voice Group) teilen**; wer in zwei überlappenden Zonen steht, spricht in beide und hört beide. Das Teilen ist **nicht transitiv:** A teilt mit B, B mit C — A hört C nicht.
> - *Sektoren:* Nachbarzellen überlappen **um die Hälfte oder mehr**. Der Hörkreis wandert dann beim Gehen mit; ohne Überlappung reißt eine Stimme an einer unsichtbaren Linie ab. Engstellen (Atriumecken) bekommen kleine Brückenzellen.
> - *Treppen, Rampen, Galerien zwischen Etagen:* eine eigene Zone über die Treppe, die **etwa 1 m in die untere und in die obere Etage** reicht, in der Etagen- **und** der Sektorstufe. Wer unten und oben an der Treppe steht, teilt sie und spricht über die Etagen; der Rest beider Etagen bleibt getrennt. Ein Luftraum, in den man hinunterschaut: eine Zone über Luftraum und Ränder beider Etagen.
> - In keiner Stufe eine große Zone und kleine Zellen übereinander: wer in der großen steht, hört alle darin.
> - Jede Stufe deckt die begehbare Fläche lückenlos ab; wo eine Stufe keine Zone hat, hört niemand.

> Ein Breakout-Raum, der **innerhalb einer größeren Zone** liegt (Etage, Location-weite Zone), wird erst durch einen **Token-Tausch** privat — Priorität allein reicht nicht: Wer drin steht, steht auch in der großen Zone, spricht in beide Kanäle und hört draußen, sobald drinnen niemand spricht.
> Nicht nötig, wenn Innen- und Außenzonen sich nicht überlappen (freistehende Location).

> Die drei Stufen beschreiben **dieselbe** Location dreimal, immer feiner (Namen mit sprechendem Präfix je Stufe, etwa Global, Levels, Sectors). Die **Sektorstufe rastert den Außenraum** (20 × 20 m Kästen), innen bleiben benannte Räume.

> Die **Bedeutung** der Stufen ist je Location frei: Geschosse, Bereiche, Räume und Außenraster.


### 4.3 Audio


> *Sound Group und Sound Zone: tool-placement-and-behavior-rules.sdk.md.*

> `AudioSource`: Ambience: `spatialBlend` 0 (2D); Quellen im Raum: 3D (`spatialBlend` 1) mit Spatialize (Details: `sdk-doctor.sdk.md`, Abschnitt Töne). `dopplerLevel` 0, `rolloffMode` Logarithmic, min 1 / max 500, `loop`, `playOnAwake`.

> Mehrere unabhängige Klangbilder mit gegenseitiger Verdrängung sind erlaubt, **aber nur mit Symmetrieprüfung**: die Menge der in `onEnter` deaktivierten Collider muss identisch sein mit der in `onExit` reaktivierten.

> Audio-Okklusion gibt es nicht: Wände dämpfen nicht — wer Trennung will, braucht Zonen.


### 4.4 Geometrie-Toggles

> Geschaltet wird **nur Teures**: Partikelfeuer, Wassersimulation, Nebel, Echtzeitleuchten, Unterwassergeometrie. **Nie Wände oder Böden.**

> Am Spawn steht ein **Reset-Trigger**, der alle Regionen deaktiviert. Damit bleibt der Zustand auch nach verpassten `OnTriggerExit` konsistent.


> Ein NULL-Eintrag in einer `objectToggleList` wirft **keinen Fehler**. Die Region schaltet dann still weniger als gedacht.

### 4.5 Glas und Wasser

> Glas wird über **`renderer.enabled`** geschaltet, nicht über `SetActive` — **die Collider bleiben stehen**. Eine abschaltbare Glasfläche muss ihren Collider so führen, dass man nach dem Abschalten nicht gegen unsichtbares Glas läuft.


---
