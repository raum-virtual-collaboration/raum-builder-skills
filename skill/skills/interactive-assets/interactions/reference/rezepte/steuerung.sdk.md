# Rezepte: Steuerung und Bestätigung

- **Wofür:** Fertige Verdrahtungen für Bedienelemente: Bedienung nur für eine Person, Halten zum Bestätigen, Regler, einmalige Enthüllung, Werkzeug mit Abzug, Nachladen, Teile für unerreichbare Orte, Shuttle mit Hebeln, Farbvarianten und Rückkehr zum Start.
- **Wer liest das:** Creator, die ein Bedienelement mit Creator-SDK-Komponenten verdrahten und ein passendes Rezept als Ausgangspunkt suchen.
- **README-Stand:** f3e1d7260 (API-Level 8), ursprüngliche Quelle README (seit f3e1d7260 nicht mehr dort, diese Datei ist maßgeblich) §7 Einleitung (`recipes`) und §7.2, 7.3, 7.7, 7.8, 7.10, 7.11, 7.12, 7.31, 7.33, 7.35 (Anker `recipe-operator-controls`, `recipe-hold-to-confirm`, `recipe-fader`, `recipe-once-only-reveal`, `recipe-trigger-tool`, `recipe-load-from-object`, `recipe-load-after-snap`, `recipe-out-of-reach`, `recipe-shuttle-levers`, `recipe-colour-variants`, `recipe-back-to-start`)

<a id="recipes"></a>

## So liest du die Rezepte

Die Rezepte kombinieren mehrere Komponenten zu einer vollständigen Station. Sie brauchen fast keine On X / On Not X-Verdrahtung: Die Eingänge eines Event Gate folgen ihren Quellen, eine Hold Action misst die Zeit, Ergebnisse bleiben im Record Store.

Jedes Rezept folgt denselben Regeln:

- Gemeinsame Ergebnisse kommen von synchronisierten Komponenten.
- Step-Aufrufe kommen nur von On Clicked (README `#rules`, R4).
- Ein Reset Area (README `#reset-area`) auf dem Wurzelobjekt der Station setzt alles zurück.

Die Rezepte sind Teil der Zieltabelle in [Ich will …](../absicht-zu-baustein.sdk.md#i-want-to) (3.1 "I want to…"): Dort steht zu jedem Ziel, was du baust und welche Abschnitte du liest.

---

<a id="operator-controls"></a>

## 7.2 Bedienelemente, die nur der Operator benutzen kann, für alle sichtbar

*Warum diese Teile:* Interaction Scope sperrt die Benutzung pro Person anhand des gemeinsamen Badges, ohne etwas zu verstecken. Badge Visibility würde die Bedienelemente auch vor den Beobachtern verstecken.

Setze einen Interaction Scope (README `#interaction-scope`) auf das Elternobjekt der Bedienelemente: *Badges* = das Player Badge (README `#player-badge`) des Operators, *Usable For* Holders. Die Beobachter sehen weiterhin, wie sich Buttons, Türen und Teile bewegen. Ihre eigenen Hände, ihr Zeiger und `Press()` sind gesperrt. Füge eine Bedingung hinzu (ein Event Gate, eine Option eines Synced Selector) für "nur in dieser Phase". Verstecke Bedienelemente nicht mit Badge Visibility, nur um sie zu sperren: Das versteckt sie auch vor den Beobachtern.

---

<a id="hold-to-confirm"></a>

## 7.3 Halten, um eine zerstörerische Aktion zu bestätigen

*Warum diese Teile:* Hold Action. Der Modus *Hold* allein hat keine Haltezeit. *Start Over*, damit eine kurze Berührung nie bestätigt. *Repeatable*, damit es beim nächsten Mal wieder bestätigt.

Der Modus *Hold* allein hat keine Haltezeit (README `#interactive-button`, §4.1). Nimm einen Interactive Button (README `#interactive-button`) (Modus Button oder Hold) und eine Hold Action (README `#hold-action`):

- *Source* Button
- *Required Seconds* 1.5
- *When Interrupted* Start Over
- *Repeatable* an (sonst bleibt sie nach dem ersten Mal Done, es sei denn, die Aktion setzt die Hold Action selbst zurück, z. B. ein Reset Area darüber)

On Completed → die Aktion (Reset Area `ResetAll()`, Record Store `Abort()` + Badge `TakeFromMe()`, `ClearAll()`). On Progress Changed → ein Füllbalken oder ein Text, damit die Leute sehen, dass sie weiterhalten müssen.

---

<a id="fader"></a>

## 7.7 Ein Regler oder Hebel, der Licht und Musik dimmt

*Ziel:* ein Hebel, den jeder bewegen kann. Seine Stellung setzt Hallenlicht und Musiklautstärke, für alle gleich, auch für Spät-Einsteiger und nach einem Reload.

*Warum diese Teile:* Interactive Slide: Seine Stellung ist schon geteilt und gespeichert. Animator Set Float und Music Speaker Group sind lokale Helfer, die von diesem Zustand gespeist werden. Es gibt keinen Synced Value, der der Hand folgt.

1. **Der Hebel:** ein Interactive Slide (README `#interactive-slide`) auf einer festen Führung (*Axis* Z, *Min* 0 / *Max* 0.3, *Grab Colliders* = der Griff, *Save With Session* an). Ein drehender Hebel ist ein Interactive Hinge (README `#interactive-hinge`) (*Axis* X, −90…0).
2. **Licht:** On Normalized Changed (float) des Slide → Animator Set Float `SetValue` (*Dynamic float*, *Animation Duration* 0) auf einem Animator, dessen Zustand einen Clip von dunkel nach hell abspielt, mit *Motion Time* an diesen Parameter gebunden (derselbe Trick wie beim Maschinenzyklus des Synced Timer, README `#synced-timer`, §4.13). Oder animiere die Intensität des Lichts in diesem Clip. Ein Hinge liefert Grad in On Angle Changed: Bilde sie im Clip des Animators ab (0…90 statt 0…1).
3. **Ton:** On Normalized Changed → Music Speaker Group (README `#music-speaker-group`) `SetLevel` (*Dynamic float*).
4. **Voreinstellungen:** Buttons → On Clicked: `SetNormalized(0)` / `SetNormalized(0.5)` / `SetNormalized(1)` des Slide (Set-Aufrufe, abgelehnt, solange jemand den Hebel hält).

Animator Set Float und die Speaker Group sind lokale Helfer, aber die Stellung des Slide ist geteilter Zustand: Jedes Gerät läuft mit denselben Werten, und ein Spät-Einsteiger bekommt die aktuelle Stellung einmal. Es braucht keinen Synced Value, und keiner sollte jeden Frame der Hand folgen (README `#synced-value`, §4.11).

---

<a id="once-only-reveal"></a>

## 7.8 Etwas wird einmal enthüllt und bleibt enthüllt

*Ziel:* Wenn der Ball in der Schale landet, die erste Person auf die Bühne tritt oder alle Teile platziert sind, wird etwas gezeigt oder geöffnet und **bleibt** so, auch wenn der Ball wieder herausspringt, bis die Station zurückgesetzt wird.

*Warum diese Teile:* Ein Synced Selector ohne Rückflanke. Ein Toggle springt beim nächsten Kontakt zurück. Ein Gate mit *Fire Once* für "nur beim ersten Mal". Das Reset Area ist der einzige Weg zurück.

1. **Die Enthüllung:** ein Synced Selector (README `#synced-selector`) `Reveal` mit zwei Optionen (0 versteckt, 1 gezeigt, *Start Selection* 0). *Active When Selected* von Option 1 = die enthüllten Objekte. Bei einer Tür stattdessen: ein Interactive Hinge (*Operated By* Button) und `Open()`.
2. **Der Auslöser ruft `Reveal.Select(1)` auf, und nichts ruft `Select(0)` auf:** On Snapped einer Snap Drop Zone (On Unsnapped bleibt unverdrahtet), On First Entered einer Presence Zone, On All Occupied einer Snap Zone Group, On Satisfied eines Event Gate. Alle sind Set-Aufrufe, die Zustands-Events sind also sicher, und ein Spät-Einsteiger sieht den Zustand des Selectors.
3. **Nur beim ersten Mal in der Session:** ein Event Gate (README `#event-gate`) mit *Fire Once* und der Quelle (Zone *Occupied*, Zone *At least N people inside* …) → On Satisfied → `Select(1)`. Es bleibt erfüllt bis zu einem Reset.
4. **Reset:** das Reset Area (README `#reset-area`) der Station setzt den Selector auf 0 zurück und löscht das Gate. Mit *Ordered Reset* wartet das Gate, bis der Auslöser einmal abgefallen ist, damit ein Ball, der noch in der Schale liegt, es nicht erneut auslöst.

*Fallstricke:* *Active When On* eines Toggle-Buttons springt beim nächsten Kontakt zurück (ein springender Ball, eine Wippe). Darum ist die Enthüllung ein Selector ohne Rückflanke. `Toggle()` eines Hinge ist ein Step-Aufruf und der falsche Auslöser. `Open()` ist richtig.

---

<a id="trigger-tool"></a>

## 7.10 Ein Werkzeug, dessen Abzug allen seine Wirkung zeigt

*Ziel:* ein Handwerkzeug (ein Spielzeugblaster, eine Spraydose, ein Kamerablitz), das allen seine Wirkung zeigt, wenn die haltende Person den Abzug zieht, Ladungen verbraucht und erst klickt, wenn sie aufgebraucht sind.

*Warum diese Teile:* Vernetzte Relay-Buttons. On Use Started läuft nur auf dem Gerät des Haltenden, ein vernetztes On Clicked zeigt die Wirkung allen einmal. Ein Synced Value: Die Ladungen sind ein gemeinsamer Zähler. Hit Source + Hit Target, sobald Treffer zählen müssen.

1. **Das Werkzeug:** ein platziertes Modell mit Grab Events (README `#grab-events`) auf seiner Wurzel und *Enable Use* an (in einer Location: ein Grabbable Spawner (README `#grabbable-spawner`) mit *Enable Use*). On Use Started läuft nur auf dem Gerät des Haltenden.
2. **Relay-Buttons:** zwei Interactive Buttons (README `#interactive-button`) `Fire` und `Empty` (Modus Button, *Networked* an), jeder mit einem kleinen Trigger-Collider tief im Modell (in einer Location: innerhalb der Station) und *Trigger Object Names* = ein Name, den kein Objekt hat, *Hands Press* aus (nur mit einer aktuellen RAUM-App). On Use Started → `Empty.Press()`, `Empty.Release()`, `Fire.Press()`, `Fire.Release()`, in dieser Reihenfolge (Schritt 4).
3. **Ladungen:** ein Synced Value (README `#synced-value`) `Charges` (*Integer*, *Min* 0, *Max* 6). On Reached Min → `Fire.SetInteractable(false)`, `Empty.SetInteractable(true)`. On Left Min → das Gegenteil. Ein Nachladen → `SetValue(6)` (ein Button, oder der Transfer aus → [Rezept `load-from-object`](#load-from-object), 7.11).
4. **Die Wirkung:** `Fire` On Clicked → ein Synced Animator (README `#synced-animator`) `SetTrigger("Shot")` (Rückstoß), `ParticleSystem.Emit` eines Partikelsystems (*int* 1) und `Charges.Decrement()`. `Empty` On Clicked → `SetTrigger("Dry")`. On Clicked eines vernetzten Buttons läuft auf jedem Gerät, also sieht jeder den Schuss, und der Zähler sinkt einmal. Wäre `Fire` zuerst gedrückt, würde der letzte Schuss (1 → 0) `Empty` im selben Zug drückbar machen und auch klicken.
5. **Etwas, das fliegt:** Das SDK hat keine Projektile. Ein Partikelsystem an der Mündung (*Simulation Space* World, *Rate over Time* 0, Schwerkraft, *Collision* World, ein Mesh als Partikel) emittiert pro `Emit(1)` ein Partikel. Jedes Gerät simuliert seine eigene Kopie ab demselben Moment. Das Partikelsystem simuliert in Weltkoordinaten (nicht als Kind der Waffe), der Partikelradius entspricht dem Radius des Projektilmeshes; ein Wackeln gibt es nur in den ersten 0,6 s, am Boden wird gedämpft.
6. **Echte Treffer statt Dekoration:** Setze eine Hit Source (README `#hit-source`) auf das Modell des Werkzeugs (Ray; oder Particles für den Partikelschuss aus Schritt 5) und ein Hit Target (README `#hit-target`) auf jedes Ziel. Zähle Punkte aus dem On Hit des Ziels. Die Relay-Buttons bleiben nur für den Schusseffekt, den alle sehen (README `#hit-target`, 4.40).

*Fallstricke:* Ein Effekt, der direkt an On Use Started hängt, wird nur vom Haltenden gesehen. `SetActive` auf einem Relay stoppt `Press()` nicht: Nimm `SetInteractable` (README `#interactive-button-pitfalls`, 4.1). Eine Hand, die den Trigger eines Relay erreicht, drückt ihn, außer *Hands Press* ist aus (eine ältere App ignoriert das), halte ihn also auch im Modell.

---

<a id="load-from-object"></a>

## 7.11 Laden oder Nachfüllen aus einem anderen Objekt

*Ziel:* Ein Magazin, eine Patrone oder eine Flasche wird an ein Gerät gehalten. Das Gerät füllt sich, die Quelle leert sich, einmal, für alle gleich, und nie ein kostenloses Füllen.

*Warum diese Teile:* Ein Sensor-Button und ein Synced Timer: Beide Füllstände werden in einem On Completed gesetzt und können nicht voneinander abweichen. Schlüssel, die nach Füllstand und Snap-Zustand geschaltet werden: Ein Schlüssel, der nur existiert, solange Laden erlaubt ist, gibt kein kostenloses Füllen.

**In einer Location** (ein Prefab): Ein Sensor reicht, weil beide Füllstände auf der Station liegen können.

1. **Sensor:** ein Interactive Button (README `#interactive-button`) `Sensor` am Gerät (Modus Button, *Networked* an, ein kleiner Trigger dort, wo die Quelle gehalten wird, *Trigger Tags* = `full-source` und *Hands Press* aus, damit eine Hand nichts lädt. *Trigger Object Names* = zusätzlich `FullKey` für Apps vor 2026-10-08, in denen auch eine Hand drückt).
2. **Quelle:** ein Grabbable Spawner (README `#grabbable-spawner`), dessen Modell ein kleines Trigger-Kind `FullKey` mit einer Tag Component `full-source` hat. Ein Synced Value (README `#synced-value`) `SourceLevel` auf der Station → On Reached Min: `FullKey` `SetActive(false)`, On Left Min: `SetActive(true)`.
3. **Transfer:** `Sensor` On Press Started → ein Synced Timer (README `#synced-timer`) `Transfer` (Countdown 2 s) `StartTimer()`. `Transfer` On Completed → der Füllstand des Geräts `SetValue(6)` und `SourceLevel.SetValue(0)`. Beide ändern sich an einer Stelle, können also nicht voneinander abweichen. Ein Nachfüll-Button → `SourceLevel.SetValue(6)`.

**Zwischen zwei platzierten Modellen** (zwei Spawnable Objects können einander nicht referenzieren, jedes braucht also seinen eigenen Sensor):

1. **Gerätemodell:** ein Sensor `Load` (*Trigger Object Names* = `TransferKey`. Mit einer aktuellen RAUM-App besser ein Tag auf dem Schlüssel und *Hands Press* aus, wie in der Location-Variante) → On Press Started → sein eigener Timer `Loading` `StartTimer()` → On Completed → sein Füllstand `SetValue(6)`. Ein kleiner Trigger `DeviceKey`, wo die Quelle sitzt.
2. **Quellmodell:** ein Sensor `Feed` (*Trigger Object Names* = `DeviceKey`) → On Press Started → sein Timer `Feeding` `StartTimer()`. `Feeding` On Started → `TransferKey` `SetActive(true)`, On Completed → `TransferKey` `SetActive(false)` und sein Füllstand `SetValue(0)`. Sein Füllstand On Reached Min → `Feed.SetInteractable(false)`, On Left Min → `SetInteractable(true)`. `TransferKey` startet ausgeschaltet.
3. Das Gerät lädt nur, solange die Quelle sich wirklich leert. Sieht nur ein Sensor den Kontakt (von der Seite hereingeschoben, ein flackernder Kontakt, innen nachgefüllt), passiert nichts, statt dass es ein kostenloses Füllen gibt. Was bleibt: Wird die Quelle im ersten Moment weggezogen, leert sie sich, ohne zu laden.

<a id="load-after-snap"></a>**Mit einer Snap Drop Zone, die die Quelle hält** (ein Magazinschacht): Lass den Snap die Positionierung übernehmen und schalte den `DeviceKey` erst **danach** ein. Dann ist egal, wie die Quelle eingesetzt wurde.

4. **Schlüssel nur, wenn geladen werden darf:** Lege `DeviceKey` unter zwei leere Objekte, `WhenSnapped` (startet ausgeschaltet) > `WhenEmpty`. On Snapped der Zone → `WhenSnapped.SetActive(true)`, On Unsnapped → `SetActive(false)`. Der Füllstand des Geräts On Reached Min → `WhenEmpty.SetActive(true)`, On Left Min → `SetActive(false)`. Der Schlüssel existiert nur, solange beides gilt: ein UND ohne jede Logik-Komponente, und nur absolute Aufrufe aus Zustands-Events (R4). Ein Schlüssel, der im Sensor eingeschaltet wird, drückt ihn wie einer, der hineinrutscht.
5. **Schlüssel auf eine erlaubte Seite setzen:** Ein Schlüssel, der an Ort und Stelle erscheint, wird von der Mitte des Sensors zur Mitte des Schlüssels beurteilt. Nimmt der Sensor der Quelle nur *Down* (damit Hände von oben ihn nicht drücken), liegt die Mitte des Schlüssels in der eingerasteten Pose etwas **unter** der Mitte des Sensors.
6. **Innen nachfüllen:** Schalte den Sensor der Quelle mit ihrem Füllstand (On Reached Min → `Feed` `SetActive(false)`, On Left Min → `SetActive(true)`) statt mit *Set Interactable*: Im Schacht nachgefüllt, taucht er um den Schlüssel wieder auf und lädt. *Set Interactable* würde nicht erneut drücken, weil der Schlüssel nie eingetreten ist.

Was es bringt: Wird die Quelle verkehrt herum, von der Seite oder gedreht eingesetzt, rastet sie gerade ein und lädt. Eine volle Quelle in einem vollen Gerät bleibt voll und lädt, sobald das Gerät leer ist (eine Reserve). Mit zwei Personen sieht jedes Gerät den Schlüssel erscheinen, und der Transfer läuft trotzdem einmal. Wer beitritt, während eine volle Quelle im Schacht eines vollen Geräts sitzt, startet nichts (getestet in einem RAUM-Entwicklungs-Editor mit zwei Clients, noch nicht in einer veröffentlichten App).

*Fallstricke:* Ein Quellschlüssel, der "solange voll" gezeigt wird, lässt das Gerät füllen, sobald nur der Sensor des Geräts feuert. Schlüssel werden nach *Allowed Press Directions* beurteilt wie Hände (README `#interactive-button-pitfalls`, 4.1), auch wenn eine Snap Drop Zone (README `#snap-drop-zone`) die Quelle hereinzieht: Von der Seite eingesetzt, rastet sie ein, aber der einseitige Sensor wird nicht gedrückt (nimm die Schritte 4–6). Eine Snap Drop Zone, die die Quelle in einem platzierten Modell hält, braucht *Allowed Tags* und einen Snap-Punkt dort, wo der Ursprung des Quell-Prefabs sitzen soll (README `#snap-drop-zone-origin-change`, welcher Punkt landet). Ihre Box folgt der Skalierung des Modells nur in RAUM-Apps mit dem entsprechenden Host-Fix (README `#snap-drop-zone-placed-scale`, platzierte Skalierung).

---

<a id="out-of-reach"></a>

## 7.12 Ein Teil für einen unerreichbaren Ort (Trichter, hohe Buchse)

*Ziel:* Das Teil gehört in etwas, das Leute nicht erreichen: ein Trichter in 2,5 m Höhe, eine Buchse an der Decke. In RAUM kann nichts geworfen werden. Unten hochgehalten wird das Teil aufgenommen, und alle sehen es dort oben ankommen.

*Warum diese Teile:* Eine Snap Drop Zone auf Handhöhe: Nichts kann geworfen werden, und ihr Snap-Punkt muss in ihrer Box bleiben. Ein Synced Timer, der eine animierte Kopie antreibt: Die Ankunft ist für alle und für Spät-Einsteiger gleich, ohne Physik.

1. **Zone auf Handhöhe:** eine Snap Drop Zone (README `#snap-drop-zone`) etwa 1,9 m über dem Boden, unter oder vor dem Ziel, mit *Allowed Tags* für das Teil. Ihr Snap-Punkt bleibt **innerhalb** ihrer Box. Verschiebe immer die ganze Zone, nie nur die Box mit *Trigger Offset* (ein Snap-Punkt oben im Trichter zieht das Teil aus der Box, und es wird sofort ausgerastet: README `#snap-drop-zone-touch-box`, Fallstrick). Das Teil bleibt dort, wo es gehalten wurde.
2. **Ankunft oben:** On Snapped → ein Synced Timer (README `#synced-timer`) `Arrive` (Countdown, z. B. 3 s) `StartTimer()`. `Arrive` On Progress Changed → ein Animator Set Float (README `#helper-components`), der die *Motion Time* einer animierten Kopie des Teils antreibt (vom Trichter entlang seines Wegs). Auf jedem Gerät und für Spät-Einsteiger gleich, keine Physik.
3. **Ergebnis:** `Arrive` On Completed → was das Teil freischaltet (`SetOn(true)`, `Select(1)`), oder ein Eingang eines Event Gate (README `#event-gate`) mit der Zone als Source, wenn mehr Bedingungen zählen.
4. Ein Reset Area (README `#reset-area`) auf der Station setzt Zone, Timer und Kopie zurück.

*Fallstricke:* Die Boxen benachbarter Zonen dürfen sich nicht überlappen, wenn du die Zone auf Handhöhe verschiebst (`snap-zones-overlap`).

---

<a id="shuttle-levers"></a>

## 7.31 Ein Shuttle zwischen zwei Plattformen mit einem Halte-Hebel an jeder Plattform

*Ziel:* Ein Shuttle fährt zwischen Plattform A und Plattform B. Ein Hebel an jeder Plattform schickt es zur anderen Seite, wenn man ihn zwei Sekunden hält, und nur, solange das Shuttle an dieser Plattform steht. Die Person, die den Hebel gehalten hat, hat Zeit einzusteigen.

*Warum diese Teile:* eine Ride Area (README `#ride-area`) mit zwei Stopps. Ein Hebel ist ein Interactive Button (Hold) mit einer Hold Action (README `#hold-action`), deren On Completed einmal auf dem Gerät der haltenden Person läuft, ihr Aufruf zählt also einmal. Eine Ride-Area-Bedingung gibt es nicht, deshalb sagt ein Synced Selector (README `#synced-selector`) `Where`, gesetzt durch die Ankunft der Fahrt, den Hebeln, wo das Shuttle steht. *Departure Delay* ist die Zeit zum Einsteigen.

**Teile**
- `Shuttle`: Ride Area, Motion Stops, Stopps A (0) und B (1) mit der **gleichen Marker-Rotation**, Marker außerhalb der Ride Area, *Departure Delay* 6 (die Einsteigezeit). Sitze oder ein Standpunkt als Spawner_TeleportDestination darunter (README `#teleport-destination`, 6.2). Stelle es im Editor an Stopp A.
- `Where`: Synced Selector, *Networked* an, Optionen AtA (0), AtB (1), *Save With Session* aus, auf einem Objekt, das aktiv bleibt.
- `LeverA` (Plattform A): ein Elternobjekt mit einem Interactive Button (Modus Hold, *Networked* an) und einer Hold Action auf dem Elternobjekt: *Source* Button, *Required Seconds* 2, *When Interrupted* Start Over, *Repeatable* an, *Networked* an, *Save With Session* aus. Ein Interaction Scope (README `#interaction-scope`) auf dem Elternobjekt mit einer Bedingung *Selector Option*: `Where`, Option 0. Baue es einmal und mache ein Prefab daraus ([Prefabs](../../../../locations/setup/reference/combining-blocks.sdk.md#prefabs), 3.6). `LeverB` ist die Instanz mit `Where` Option 1.

**Verdrahtung**

| Event | Aufruf |
|---|---|
| `Shuttle` On Stop Reached (int) | `Where.Select(int)` (*Dynamic int*) |
| `LeverA` Hold Action, On Completed | `Shuttle.GoToStop(1)` |
| `LeverB` Hold Action, On Completed | `Shuttle.GoToStop(0)` |
| Ein Einsteige-Button an jeder Plattform (optional) | `TeleportMe()` des Sitzes |

On Stop Reached ist ein Zustands-Event, daher stimmt `Where` am Anfang und für Spät-Einsteiger. `Select(int)` ist ein Set-Aufruf. On Completed des Hebels ist die eine Stelle, an die ein Start gehört: nie On Done, das Zustand ist und das Shuttle für jeden Spät-Einsteiger erneut losschicken würde.

**Was jede Person sieht**

| Wer | Sieht |
|---|---|
| Die Person am Hebel | den Fortschritt. Nach zwei Sekunden startet das Shuttle nach der Einsteigezeit |
| Alle | dasselbe Shuttle am selben Ort, auch mitten in der Fahrt |
| Wer mitten in der Fahrt beitritt | das Shuttle dort, wo es jetzt ist |
| Wer geht, während er den Hebel hält | der Lauf ist für alle unterbrochen und für die nächste Person frei (README `#hold-action`) |
| Der Host geht | nichts: Die Fahrt wird aus der gemeinsamen Session-Zeit berechnet |
| Eine gespeicherte Session | das Shuttle startet an dem Stopp, an dem es gespeichert wurde. Eine laufende Fahrt zählt als angekommen |

*Variante, ein Hebel für beide Richtungen:* Wrap Around an und `Shuttle.Next()` aus On Completed der Hold Action. Das ist ein Step-Aufruf, dort nur erlaubt, weil On Completed einmal auf einem Gerät läuft. Nie aus einem Zustands-Event oder einem Timer.

*Fallstricke:* On Started und On Leaving eines Stopps feuern bei der Anforderung, vor der Verzögerung. *On Departed* (App ab API-Level 6) markiert den Moment, in dem das Shuttle wirklich losfährt (README `#ride-area`, 4.31). Ein vom Hebel gestarteter Synced Timer zählt die Einsteigezeit mit. Starte ihn aus *On Departed*, um das Einsteigen auszulassen. Die Hebel werden nur durch `Where` gesperrt: Es ändert sich bei der Ankunft, nicht beim Start. Halte die Geschwindigkeit bei 1.5 m/s oder darunter (README `#ride-area`, 4.31). Desktop- und Handy-Besucher steigen mit dem Einsteige-Button ein (README `#desktop-and-phone`, 1).

---

<a id="colour-variants"></a>

## 7.33 Farbvarianten eines Modells ohne duplizierte Meshes

*Ziel:* ein Sofa in vier Stoffen, auf einem Panel gewählt, für alle gleich und mit der Session gespeichert, mit einem Mesh im Bundle.

*Warum diese Teile:* Ein Synced Selector (README `#synced-selector`) hält die Wahl (geteilt, gespeichert). Der Farbwechsel ist ein Unity-**Animator** auf dem Modell mit einem Zustand pro Variante, geschaltet von einem **Animator Set Int** aus On Selection Changed (int) des Selectors. Der Clip jedes Zustands keyt den **Material-Slot** des Renderers (eine Object-Reference-Kurve auf dem Material des Mesh Renderer), das Mesh existiert also einmal, und nur das Material wird getauscht: keine Material-Instanz pro Kopie. Kind-Modelle pro Variante ([Anwendungsfälle `synced-selector`](../anwendungsfaelle.sdk.md#synced-selector-use-cases), 4.10, *Seat variants*) duplizieren das Mesh: in Ordnung für ein paar kleine Objekte, nicht für ein Sofa mit 40.000 Dreiecken mal vier.

**Teile**
- Ein Synced Selector `Fabric` mit vier Optionen, *Networked* an, *Save With Session* an. Vier Buttons im Modus Button, als seine Optionen gelistet (oder jede andere Eingabe, die `Select(n)` aufruft).
- Auf dem Modell: ein Animator, dessen Controller einen int-Parameter `variant` und vier Zustände `V0` … `V3` hat. Jeder Zustand hat einen Ein-Frame-Clip, der den Material-Slot 0 des Mesh Renderer (Animation-Fenster: *Add Property → Mesh Renderer → Materials → Element 0*) auf das Material dieser Variante keyt. Übergänge von *Any State* zu jedem Zustand: Bedingung `variant` Equals n, **Has Exit Time** aus, **Transition Duration** 0, *Can Transition To Self* aus.
- Ein **Animator Set Int** (README `#helper-components`, §5) auf dem Modell mit diesem Animator und *Parameter Name* `variant`.

**Verdrahtung**

| Event | Aufruf |
|---|---|
| `Fabric` On Selection Changed (int) | Animator Set Int `SetValue` (*Dynamic int*) |
| Jeder Stoff-Button, On Clicked | in den Optionen des Selectors gelistet (der Selector ruft `Select(n)` auf) |

**Was jede Person sieht**

| Wer | Sieht |
|---|---|
| Alle | denselben Stoff, der sofort wechselt |
| Ein Spät-Einsteiger | den aktuellen: On Selection Changed ist Zustand und läuft für ihn |
| Eine gespeicherte Session | den gespeicherten (*Save With Session* am Selector an) |

**Kosten auf Quest:** Eine Material-Referenz zu tauschen kostet pro Frame nichts. Eine animierte **Farb-Property** (`_BaseColor` im Clip gekeyt) erzeugt eine Material-Instanz pro Renderer und bricht das Batching: nutze sie nur auf ein oder zwei Objekten. Kind-Modelle pro Variante kosten ihre Vertices im Speicher, auch wenn sie versteckt sind. Halte die Variantenmaterialien auf demselben Shader, damit der Tausch keine neue Shader-Variante kompiliert.

*Fallstricke:* Keye die **Material-Referenz**, nicht eine Farbe, im Animation-Fenster. Halte die Übergänge bei Dauer 0, damit ein Spät-Einsteiger den Stoff sofort sieht und keine Überblendung.

---

<a id="back-to-start"></a>

## 7.35 Per Event zurück zum Start: ein Portal, ein Respawn, am Ende alle nach Hause

*Ziel:* Eine Person, die in ein Portal tritt (oder vom Parcours fällt), landet am Start. Wenn die Runde endet, werden alle zurück an den Treffpunkt teleportiert. Eine getroffene Person kommt ins Gefängnis. Kein Script: Der Teleport des Hosts ist ein Teleport-Destination-Platzhalter, und sein `TeleportMe()` handelt für die Person, deren Gerät es ausführt.

*Warum diese Teile:* Ein Teleport Destination (README `#teleport-destination`) (`Spawner_TeleportDestination`) ist der Ort. Sein `TeleportMe()` bewegt die Person, deren Gerät den Aufruf ausführt, genau wie das Zeigen darauf (Sitz-Drop, eine fahrende Ride Area). Das Event entscheidet, **wer**: Ein "On Local …"-Event bewegt nur diese Person. Ein **Moment**, den jedes Gerät sieht (On Completed eines Timers, On Elapsed eines Delay), bewegt alle Anwesenden, jedes Gerät seine eigene Person. Ein geteiltes **Zustands**-Event würde Spät-Einsteiger erneut bewegen (der Check-Tab warnt: `teleport-me-from-state`).

1. **Der Ort:** ein `Spawner_TeleportDestination` "Start", wo Leute landen sollen (sein blaues Z = wohin sie blicken. Ein Sitz mit *Adjust To Seated*).
2. **Ein Portal oder ein Sturz:** eine Presence Zone (README `#presence-zone`) über dem Portalboden (oder eine große flache Zone unter dem Parcours). Ihr On Local Entered → `Start.TeleportMe()`. Nur die Person, die eingetreten ist, wird bewegt. *Min Dwell Seconds* 0.
3. **Am Ende alle nach Hause:** On Completed des Synced Timer (README `#synced-timer`) der Runde → `Treffpunkt.TeleportMe()`. On Completed ist ein Moment auf jedem anwesenden Gerät: Jedes Gerät bewegt seine eigene Person, später Beitretende werden nicht bewegt. Dasselbe aus On Elapsed eines Synced Delay (README `#synced-delay`) oder On Done einer Hold Action.
4. **Gefängnis bei einem Treffer:** On Local Hit eines People-Hit Target (README `#hit-target`) → `Jail.TeleportMe()` (→ [Rezept `laser-tag`](punkte-und-teams.sdk.md#laser-tag), 7.15).
5. **Per Button zurück:** On Clicked eines vernetzten Buttons → `Start.TeleportMe()` bewegt nur die drückende Person (ein wiederholter Klick tut auf den anderen Geräten nichts). Ein nicht vernetzter Button ebenso.

*Fallstricke:* `TeleportMe()` aus einem geteilten Zustands-Event (On Toggle On eines Toggle, On Satisfied eines Gate, On Selection Changed eines Selectors) bewegt alle Anwesenden **und jeden Spät-Einsteiger bei der Ankunft**: Nimm einen Moment oder ein lokales Event. Der Host bewegt keine Person, die mitten im Teleport ist oder in einem Sitz im Sitzmodus. Eine Person, die den Raum verlassen hat, wird nicht bewegt. Es gibt kein "jemand anderen bewegen": Jeder Teleport ist das Handeln des eigenen Geräts der Person.
