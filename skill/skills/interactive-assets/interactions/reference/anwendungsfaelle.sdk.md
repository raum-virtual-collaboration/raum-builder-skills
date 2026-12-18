# Anwendungsfälle je Baustein

- **Wofür:** Zu jeder SDK-Komponente die typischen Einsatzfälle samt Verdrahtung nachschlagen.
- **Wer liest das:** Wer eine Komponente schon gewählt hat und wissen will, wie man sie für einen konkreten Fall einstellt und verdrahtet.
- **README-Stand:** f3e1d7260 (API-Level 8), ursprüngliche Quelle README (seit f3e1d7260 nicht mehr dort, diese Datei ist maßgeblich) §4 und §6, Anker `<name>-use-cases`

Lesehilfe: Verweise auf Komponenten, die in der README bleiben, nennen den README-Anker (`README #…` mit Backticks um den Anker). Verweise auf Rezepte und andere umgezogene Abschnitte sind Links in den Skill. Szenarien sind neutral nach der Mechanik benannt.

**Red Flag: Zustands- und Bot-Ereignisse laufen auf jedem Gerät.** Aus Zustandsereignissen und Bot-Ereignissen (On Finished, On Arrived, On Snapped und ähnlichen) nie `Next()`, `+1` oder andere relative Schritte aufrufen, nur Setzer mit festem Ergebnis; sonst führt jedes Gerät den Schritt aus, und mit drei Personen springt die Kette drei Schritte weiter. Für Ketten einen Countdown je Schritt nehmen. Die Regel für den einen erlaubten Fall (On Completed einer Hold Action, das auf einem Gerät läuft) steht im Rezept zum Shuttle in [steuerung.sdk.md](rezepte/steuerung.sdk.md).

<a id="interactive-button-use-cases"></a>

## Interactive Button

- *Lichtschalter:* Mode = Toggle, Active When On = `Lamp` (Schritt für Schritt in → [Erstes interaktives Objekt](erstes-interaktives-objekt.sdk.md#first-interactive-object)).
- *Infopanel mit "geschlossen"-Hinweis:* Mode = Toggle, Active When On = `Panel`, Active When Off = `Hint`.
- *Bedienelement nur für Presenter:* Allowed Roles = das Presenter-Preset (host, admin, owner, support, superadmin); When Role Not Allowed = Hide.
- *Halten-Demo:* Mode = Hold → On Toggle On / Off steuern ein Animator Set Bool.
- *Telefon-Dock:* Trigger Object Names = `Phone` (der Name des Modells eines Grabbable Spawner).
- *Taste an einem anderen Objekt:* ein kleiner Sensor-Button mit Trigger Object Names = `TransferKey`, gedrückt von einem kleinen Trigger-Collider dieses Namens am anderen Objekt — auch zwischen zwei platzierten Modellen (→ [Rezept `load-from-object`](rezepte/steuerung.sdk.md#load-from-object)).
- *Sensor, den nur ein Werkzeug berührt (heißer Draht, Schlüsselschlitz):* die Spitze des Werkzeugs trägt eine Tag Component (`sensor-ring`), der Sensor hat Trigger Tags = `sensor-ring` und *Hands Press* aus: die Spitze drückt, die Hand, die das Werkzeug hält, und eine Hand, die den Sensor berührt, nicht.
- *Relay:* ein vernetzter Button, den nur Events mit `Press()` / `Release()` drücken, damit ein Effekt, den ein Gerät sieht (der Abzug eines Werkzeugs), auf jedem Gerät läuft (→ [Rezept `trigger-tool`](rezepte/steuerung.sdk.md#trigger-tool)).
- *Türbutton:* verdrahte On Clicked nicht mit der Tür — gib dem Interactive Hinge diesen Button als *Open/Close Button* (README `#interactive-hinge`).

<a id="interactive-hinge-use-cases"></a>

## Interactive Hinge

- *Tür eines Besprechungsraums:* Axis Y, 0…100; Voice Zone When Closed = die Zone des Raums (*Private Room* an) → geschlossene Tür = privates Gespräch.
- *Minibar-Klappe:* Axis X, −90…0; On Opened: `Bottles.SetActive(true)`.
- *Motorisierte Tür:* Operated By *Button*, Open/Close Button = ein Button neben der Tür, Swing Speed 60.
- *Schrank mit Push-to-open-Griff:* Operated By *Button*, Open/Close Button = der Griff (ein Child des Hinge, er bewegt sich mit).
- *Drehteller / Lautstärkeregler:* Axis Y, *Endless* an, *Snap To Closed* aus, *Momentum* an. Für eine Zahl zwischen 0 und 360 liest eine README `#value-formula` (Value Formula) den *Angle* des Hinge als `a` und rechnet `a % 360` → On Value Changed → Animator Set Float oder ein Value Display; für einen Abstimmwert nimm den Winkel selbst.
- *Druckhebel, der zurückfedert:* Axis X, 0…78, Return On Release an, Swing Speed 40 (etwa zwei Sekunden zurück). Die Arbeit zählt nur am Ende des Hubs: ein Event-Gate-Eingang mit Source = das Hinge, State *Open*, Open Threshold 70 → On Satisfied markiert den Schritt (Record Store `MarkOnce`, Synced Selector `Select`); halte "erledigt" dort, nicht im Hebel — der Hebel kehrt zurück, der Schritt bleibt erledigt. Wer früh loslässt, schickt ihn zurück, ohne etwas zu markieren.

<a id="interactive-slide-use-cases"></a>

## Interactive Slide

- *Schublade:* Axis Z, Min 0 / Max 0.35, Grab Colliders = der Griff; On At Min Changed → eine Lampe "geschlossen".
- *Höhenverstellbarer Tisch:* Axis Y, −0.1 / 0.1, Grab Colliders = ein Griff unter der Platte; zwei Buttons → `SetNormalized(0)` / `SetNormalized(1)`.
- *Schiebetablett auf dem Tisch:* ein zweiter Interactive Slide (Axis X) unter der Tischplatte, sein Griff in seinen eigenen Grab Colliders.
- *Maschinenzufuhr:* Axis X, 0 / 0.2, On Normalized Changed → ein Value Display oder ein Synced-Animator-Parameter auf jedem Gerät.

<a id="grabbable-spawner-use-cases"></a>

## Grabbable Spawner

- *Produktmuster auf einem Tisch:* Spawner auf dem Tisch, Produktmodell als Child.
- *Ablauf zurücksetzen:* ein Button → On Clicked: `ResetPosition()` jedes Grabbable Spawner der Teile (oder eine Reset Area, README `#reset-area`).
- *Telefon-Dock:* ein Telefonmodell namens `Phone` + ein Interactive Button mit Trigger Object Names = `Phone`.
- *Schraubendreher:* Enable Use; On Use Started → Synced Timer `Resume()` (oder `StartTimer()`), On Use Stopped → `Pause()` — der Timer ist geteilt, alle sehen die Arbeitszeit.
- *Taschenlampe:* Enable Use; On Use Started / Stopped → Interactive Button `SetOn(true/false)` eines vernetzten Toggle mit Active When On = der Lichtkegel.

<a id="grabbable-spawner-parts"></a>**Teile aus einem CAD- oder Agenturmodell.** Eine Maschine, die als ein GLB exportiert wurde, lässt sich in RAUM nicht auseinandernehmen. Frage die Gestalterin oder den Gestalter nach: jedes Teil, das Leute greifen, als eigener Node (eigenes Mesh, benannt, mit dem Pivot dort, wo es gehalten wird oder wo es eingesetzt wird), der Maschinenkörper ohne diese Teile, Meter und Y nach oben, GLB oder FBX (README `#rules`, R9) und ein Dreiecksbudget, das zur Plattform passt. Jedes Teil sitzt dann unter einem eigenen Grabbable Spawner mit einem Collider und einer Tag Component, sein Platz ist eine README `#snap-drop-zone` (Snap Drop Zone) mit diesem Tag in *Allowed Tags*, und die Reihenfolge ist eine README `#step-sequence` (Step Sequence) (→ [Rezept `puzzle-run`](rezepte/ablaeufe.sdk.md#puzzle-run), → [Rezept `escape-room`](rezepte/ablaeufe.sdk.md#escape-room)).

<a id="grab-events-use-cases"></a>

## Grab Events

- *Lampe, die leuchtet, solange sie gehalten wird:* On Held Changed (bool) → `GameObject.SetActive` des Lichtobjekts (*Dynamic bool*).
- *Scanner:* Enable Use; On Use Started → Synced Animator / ein Sound, On Use Stopped → stoppen.
- *Wie oft es aufgenommen wurde:* On Grabbed → ein Synced Value `Add(1)` am Modell, gezeigt mit einem Value Display.
- *Ein Schuss, Sprühen oder Blitz, den alle sehen:* Enable Use; On Use Started → `Press()` und `Release()` eines vernetzten Relay-Buttons, dessen On Clicked den Effekt auf jedem Gerät ausführt (→ [Rezept `trigger-tool`](rezepte/steuerung.sdk.md#trigger-tool)).

<a id="model-snap-reacting"></a>

## Model Snap (Namenssuffixe)

**Auf ein Einrasten im eigenen Inhalt reagieren:** Das Einrasten selbst löst kein SDK-Event aus. Um zu wissen, dass Modell A auf Modell B sitzt, gib B einen README `#interactive-button` (Interactive Button) im Modus *Hold* mit *Trigger Object Names* = dem Namen von A unter die Stelle, an der die Seite von A landet: On Toggle On / Off sagen "A ist da / weg" für alle, ein README `#event-gate` (Event Gate) kombiniert mehrere Stellen (→ [Rezept `load-from-object`](rezepte/steuerung.sdk.md#load-from-object) zeigt dieselbe Sensor-Idee zwischen zwei platzierten Modellen). Für einen Platz, der nur bestimmte Teile annehmen und melden soll, nimm stattdessen eine README `#snap-drop-zone` (Snap Drop Zone) — das ist eine Zone mit Tags und Events; `_SNAP` ist der Eigenmagnetismus des Modells.

<a id="interaction-scope-use-cases"></a>

## Interaction Scope

- *Bediener und Beobachter:* Player Badge `operator` (Max Holders 1), am Ablauf vergeben; Interaction Scope an den Bedienelementen des Ablaufs, Badges = `operator`. Alle sehen das Panel; nur der Bediener kann drücken.
- *Phasen einer Schulung:* Synced Selector "step" außerhalb des Ablaufs; ein Interaction Scope je Gruppe von Bedienelementen, Bedingung *Selector Option* = der Schritt, in dem sie gebraucht werden (Presswerkzeuge in Schritt 2, der Lösehebel in Schritt 3).
- *Sperre nach Abschluss:* Bedingung *Event Gate Satisfied* = "alle Teile platziert", *Invert* an — die Teile lassen sich nicht mehr herausnehmen, sobald die Montage fertig ist.
- *Tastenfeld gesperrt, sobald der Code stimmt:* Bedingung *Sequence Completed*, Invert.
- *Werkzeuge des dritten Schritts ab dann nutzbar:* Bedingung *Sequence At Step*, Step 2, Or Later.
- *Presenter mit Timer:* Allowed Roles = Presenter-Preset, Bedingung *Event Gate Satisfied* = ein Gate, das von On Completed des Synced Timer gespeist wird.
- Ersetzt: Badge Visibility, die nur benutzt wurde, um Hände fernzuhalten (sie versteckt die Bedienelemente auch vor Beobachtern), zusätzliche Event Gates, die nur Set Interactable schalten, und viele Set-Interactable- / Set-Locked-Aufrufe an einzelnen Bedienelementen.

<a id="synced-mover-use-cases"></a>

## Synced Mover

- *Schublade:* Position Offset z = 0.4; ein Toggle-Button → On Toggle On: `MoveToDestination()`, On Toggle Off: `MoveToRest()`.
- *Explosionsansicht:* ein Mover je Teil (verschiedene Offsets), alle gesteuert von einem Toggle-Button oder einer Synced-Selector-Option.
- *Montageschritt:* On Snapped einer Snap-Zone → `MoveToDestination()` des nächsten Teils.

<a id="synced-animator-use-cases"></a>

## Synced Animator

- *Maschine an/aus:* Toggle-Button → On Toggle On / Off: Animator Set Bool `running` true / false → der Synced Animator teilt es.
- *Einmaliger Effekt:* Button → On Clicked: Synced Animator `SetTrigger("jump")`.

<a id="synced-selector-use-cases"></a>

## Synced Selector

- *Sitzvarianten:* 3 Buttons, Active When Selected jeder Option = ein Sitzmodell → genau ein Sitz sichtbar. Deine eigenen Sitze und Standpunkte (Spawner_TeleportDestination) darunter sind aus, solange sie versteckt sind; Spawner_Chair ist es nicht (vernetzt, README `#placeholders`). Dasselbe für ganze Sitzanordnungen: eine Option je Anordnung.
- *Infopanel mit Tabs:* eine Option je Tab-Seite; Start Selection = 0.
- *Materialauswahl:* jede Option zeigt ein andersfarbiges Modell, oder ihr On Selected ruft `Animator Set Int`. Bei einem großen Modell nimm den zweiten Weg, damit das Mesh nur einmal existiert: On Selection Changed → Animator Set Int mit Material-Tausch-Clips (→ [Rezept `colour-variants`](rezepte/steuerung.sdk.md#colour-variants)).
- *Tutorial-Schritte:* "Weiter"-Button → On Clicked: `SelectNext()`; die Objekte jedes Schritts in Active When Selected.

<a id="synced-value-use-cases"></a>

## Synced Value

- *Punktestand:* Integer an, Min 0, Max 100, Step 1; ein Button → On Clicked: `Increment()`; ein Value Display (README `#value-display`) → das Schild.
- *Stimmungsregler für das Kino:* Min 0, Max 1, Smooth Seconds 1; Buttons `SetNormalized(0)` / `(0.5)` / `(1)`; On Value Changed → Animator Set Float (Licht), On Normalized Changed → Music Speaker Group `SetLevel` (*Dynamic float*).
- *Schwelle:* On Reached Max → Event Gate `SetInputOn(0)`, On Left Max → `SetInputOff(0)`.

<a id="value-display-use-cases"></a>

## Value Display

- *Punkteschild:* Format `0`, Prefix `Score: `.
- *Fortschritt in Prozent:* Normalized an, Format `0%`, Suffix ` done`.
- *Anzahl beendeter Versuche:* On Record Count Changed (int) eines Record Store → `SetNumber`, Prefix `Runs: ` (README `#record-store`).

<a id="synced-timer-use-cases"></a>

## Synced Timer

- *Ablauf mit 60 Sekunden:* Countdown 60; der Start-Button → `StartTimer()`; On Completed → Synced Selector `Select(4)` (Panel "Zeit ist um"); der Reset-Button → Reset Area `ResetAll()`.
- *Eine Aufgabe messen:* Stopwatch; On Grabbed eines Grabbable Spawner → `StartTimer()`; On Snapped der letzten Snap-Zone → `Pause()`.
- *Maschinenzyklus:* Loop, Duration 8, Auto Start; On Progress Changed → Animator Set Float (Parameter "Cycle", **Animation Duration 0** — sonst startet seine Glättung jedes Frame neu) — Pause-/Resume-Buttons halten die Position. Kein Synced Animator nötig: der Timer ist schon für alle gleich. Animator-Aufbau: ein Float-Parameter `Cycle`; ein State mit dem Loop-Clip (z. B. ein Drehteller 0 → 360°), *Motion Time* angehakt und auf `Cycle` gesetzt, Speed 1 — die Position des Clips folgt dann genau dem Timer, auch für Späteinsteiger. Ein Drehteller, den ein Button startet und stoppt: On Clicked des Buttons → `TogglePause()` des Timers (Auto Start an, der erste Druck pausiert also).
- *Takt ohne Laufzeit-Skript:* der Loop-Timer treibt über On Progress Changed einen Animator Set Float auf einen Animator-State mit Motion-Time-Parameter; Clips und Szene per Editor-Skript erzeugen, denn Laufzeit-Skripte erscheinen in RAUM als Missing Script.
- *Tempo-Wechsel:* ein Synced Timer kann sein Tempo nicht ohne Sprung ändern (kein `SetDuration`, kein Tempo-Faktor). Mehrere Loop-Timer planen, zwischen denen ein Synced Selector umschaltet, und dem Nutzer sagen, dass die Bewegung beim Umschalten springt; keine stufenlose Zeitlupe versprechen.
- *Status-Panels:* On State Changed → Synced Selector `Select` mit den Optionen Ready/Running/Paused/Completed.
- *Rundenuhr:* Countdown 60, *Auto Start*, *Auto Reset*; On Completed → die Set-Aufrufe der Runde (`Select(n)` eines Fragenpanels, ein Feedback `PlaySuccess()`); On Started → der "neue Runde"-Sound. Jedes Gerät löst beides einmal je Runde aus, wer mitten in der Runde dazukommt, sieht die Restzeit dieser Runde. Keine Verdrahtung On Completed → `Restart()`: dieses Paar läuft auf jedem Gerät und startet den Timer einmal je Person neu (README `#synced-timer-pitfalls`).
- *Bonussekunden:* On Clicked eines vernetzten Buttons → `AddTime(10)` am Countdown; eine Strafe → `AddTime(-5)`. Das Gerät der drückenden Person verschiebt das Ende für alle; ein Timer Display folgt sofort.

<a id="timer-display-use-cases"></a>

## Timer Display

- *Countdown-Anzeige:* Show = Remaining, Format = Minutes Seconds, auf dem großen Schild über dem Ablauf.
- *Ergebnis:* ein zweites Display mit Show = Elapsed, Format = Minutes Seconds Tenths, klein darunter.
- *Zeit des letzten Versuchs als mm:ss:* On Last Duration Changed (float) eines Record Store → `SetSeconds` (*Dynamic float*), Prefix `Last run: ` (README `#record-store`).

<a id="hold-action-use-cases"></a>

## Hold Action

- *Zeitgemessenes Bohren an einer Werkbank:* der Bohrer ist ein Grabbable Spawner (Enable Use an, Tag Component `drill`); eine Spawner_SnapDropZone `DrillSpot` am Loch (Snap Enabled aus, Report While Snap Off an, Allowed Tags `drill`, Size 0.05). Hold Action: Source Tool, Tool = der Spawner des Bohrers, Work Zone = `DrillSpot`, Required Seconds 5, When Interrupted *Keep Progress*. On Progress Changed (float) → der Fortschrittsbalken für alle (ein Animator Set Float mit Animation Duration 0, oder ein UI Image `fillAmount` unter *Dynamic float*); On Completed → Record Store `MarkOnce("drilled")` — On Completed läuft einmal, auf dem Gerät der bohrenden Person, und `MarkOnce` hält es auf eine Markierung je Versuch, auch wenn die Stelle nach einem Reset erneut gebohrt wird (README `#record-store`); On Done / On Not Done → ein Event-Gate-Eingang für den nächsten Schritt (README `#event-gate`). Nur solange das Werkstück eingespannt ist: On Satisfied / On Unsatisfied des Gates der Spannvorrichtung → `SetAllowed(true/false)`. Die Reset Area des Ablaufs setzt es zurück.
- *Den Aufgeben-Button 1,5 s halten:* ein Interactive Button (Hold-Modus, Networked aus) `GiveUp`; Hold Action: Source Button, Button = `GiveUp`, Required Seconds 1.5, When Interrupted *Start Over*, Repeatable an, Networked aus. On Completed → Record Store `Abort()` und `TakeFromMe()` des Player Badge; On Progress Changed → ein Füllring um den Button (lokal, der eigenen Person). Wer vor 1,5 s loslässt, gibt nichts auf.
- *3 s auf der Plattform stehen:* Source Presence Zone; On Done → Synced Selector `Select(2)` (Panel "aktiviert"). Solange eine Person dort steht, wartet eine zweite; tritt die erste ab, macht die zweite weiter.
- *Status-Panel:* On State Changed (int) → Synced Selector `Select` mit den Optionen Waiting / Running / Interrupted / Done.

<a id="event-gate-use-cases"></a>

## Event Gate

- *Beide Türen zu:* zwei Interactive Hinges; Eingang 0 Source Tür 1, State *Open*, **Invert** an; Eingang 1 dasselbe mit Tür 2; Mode All Of → On Satisfied / On Unsatisfied steuern ein "Bitte leise"-Schild.
- *Zwei von vier Abläufen bereit:* Mode At Least, Required Count 2; Eingänge 0–3 haben je als Source den Toggle-Button eines Ablaufs, State *On*.
- *Teile platziert und Deckel zu, einmal gefeiert:* Eingang 0 Source eine Snap Zone Group, *All zones occupied*; Eingang 1 Source das Interactive Hinge des Deckels, *Open*, Invert; All Of, Fire Once → On Satisfied → Synced Selector `Select(3)` (Panel "gut gemacht").
- *Nur starten, wenn der Ablauf frei ist und jemand da ist:* Eingang 0 Source der Record Store, *An attempt is running*, Invert; Eingang 1 Source die Presence Zone, *At least N people inside*, People 1; All Of → On Satisfied / On Unsatisfied → `SetInteractable(true/false)` des Start-Buttons (geteilte Eingänge: für alle gleich).
- *Bedienelemente nur für den Bediener, nur solange ein Teil an seinem Platz ist:* Eingang 0 Source das Player Badge `operator`, *This person holds it*; Eingang 1 Source die Snap Drop Zone, *Occupied*; All Of → On Satisfied / On Unsatisfied → `SetInteractable(true/false)` der Buttons des Bedieners. Bewusst lokal — jedes Gerät entscheidet für seine eigene Person (der Check-Tab vermerkt es; lass es so).
- *Eine dritte Bedingung aus Verdrahtung:* füge einen Eingang ohne Source hinzu und verdrahte ein geteiltes Zustands-Event damit, z. B. On Reached Destination eines Synced Mover → `SetInputOn(2)`, On Reached Rest → `SetInputOff(2)`.

<a id="snap-zone-group-use-cases"></a>

## Snap Zone Group

- *Montageablauf:* Gruppe über den zehn Zonen; On All Occupied → Synced Timer `Pause()` und Synced Selector `Select(2)` (Panel "gut gemacht"); der Reset-Button → Reset Area `ResetAll()` (gibt die Zonen frei).
- *Sieben von zehn Teilen genügen:* Required Count 7; On Required Reached → Synced Selector `Select(2)` (Panel "gut gemacht"), On Required Lost → `Select(1)`.
- *Fortschrittsanzeige:* On Count Changed (int) → Animator Set **Int** (ein Int-Event braucht einen Int-Empfänger; Animator Set Float erscheint nicht unter *Dynamic int*).
- *Mit anderen Bedingungen kombinieren:* ein Event-Gate-Eingang mit dieser Gruppe als Source, State *All zones occupied* (README `#event-gate`); oder On All Occupied → Record Store `Complete()` (README `#record-store`).

<a id="presence-zone-use-cases"></a>

## Presence Zone

- *Produktdemo:* On Count Reached (Required Count 1) → Synced Animator "Run" true, On Count Dropped → false.
- *Ablauf für drei:* Required Count 3, On Count Reached → Interactive Hinge `Open()`.
- *Persönlicher Hinweis:* On Local Entered / Exited → ein lokales Panel (Asset Toggle State) — nur diese Person sieht es.
- *Sprechender Infopunkt:* ein Bot mit Autoplay = Presence Zone und dieser Zone erscheint und spricht, wenn jemand ankommt (README `#bot`).
- *Eine Person zur Zeit:* On Local Entered → Player Badge `GiveToMe()`, On Local Exited → `TakeFromMe()` (README `#player-badge`).
- *Begrüßung für alle:* On Local Entered → Bot `PlayText(0)`, Bot Autoplay None (README `#bot`): jede Person, die hereinkommt, startet die Begrüßung neu (für alle bei *Networked* des Bots an, nur auf dem eigenen Gerät bei aus).
- *Ausgewogene Teams beim Einsteigen:* On Local Entered → ein Team Player Badge `GiveBalancedToMe()` (README `#player-badge-balanced`).

<a id="voice-zone-use-cases"></a>

## Voice Zone

- *Ganze Location:* eine große Zone, Priority Low (Pflicht, README `#rules`, R6).
- *Besprechungsraum:* Zone über dem Raum, Priority Medium, *Private Room* an; mit der Tür verbinden (Voice Zone When Closed). Für die Leute an der Tür füge eine zweite Zone hinzu (Priority Low, Start Active aus) als *Voice Zone When Open*: eine offene Tür bringt die Leute dort in den Raum. Bemesse sie nur auf den Bereich der Tür — der Raum plus etwa 1 m zu jeder Seite und 3–4 m vor der Tür, so hoch wie der Raum (Beispiel: Raum 8 × 6 m, Türzone 10.2 × 10.4 m). Größer, und der Raum hört bei offener Tür die Hälfte des Stockwerks (Check `door-zone-large`). Bei einer Doppeltür: beide Flügel über ein Event Gate *Any Of* (→ [Rezept `two-rooms-music`](rezepte/raum-ton-anzeige.sdk.md#two-rooms-music)) — sonst schließt das Schließen eines Flügels den Raum, während der andere offen ist.
- *Vortragssaal, der in den Flur reicht:* die Ausnahme — absichtlich eine große Zone für die offene Tür (50 × 50 m), damit ein Vortrag die Leute draußen erreicht, solange die Tür offen ist.
- *Große Location (mehrere Stockwerke, mehr als ~40 m):* README `#voice-levels` (Voice Levels), unten in diesem Abschnitt.
- *Bühne:* Zone um die Bühne, Priority High, damit die sprechende Person über dem Publikum gehört wird. Um auch weit entfernt gehört zu werden, füge eine Speak Aloud Zone hinzu (README `#speak-aloud-zone`).

<a id="voice-levels"></a>**Voice Levels — große Locations**

Ein Workspace läuft auf einem von drei Voice Levels. Eine Admin wählt es in den Workspace-Einstellungen; RAUM schaltet auch von selbst auf *Sectors*, wenn die Features des Workspace für viele Leute abgeschaltet sind (feinere Zonen = weniger Stimmen je Kanal). RAUMs eigene große Locations beschreiben sich dreimal, jedes Mal feiner:

| Level (Workspace-Einstellung) | Zonen | Beispiel (3 Stockwerke, 100 × 60 m) |
|---|---|---|
| *Whole Location* (Global) | eine Zone über allem, Priority Low | 1 Box 100 × 35 × 60 m |
| *Floors Or Areas* (Levels, Standard der App) | eine Zone je Stockwerk oder Bereich, so hoch wie das Stockwerk | 3 Boxen 80 × 5 × 60 m |
| *Sectors* | kleine Zellen, 10–20 m, ein Stockwerk hoch, überlappend | etwa 60 Zellen, 4,8 m hoch |

Räume, Türzonen und Bühnen gehören nicht zu einem Level: lass *Voice Levels* bei allen dreien, sie funktionieren in jedem Level gleich.

*Wie Überlappung funktioniert.* Zwei Leute hören einander, wenn sie mindestens eine Zone (oder eine Voice Group) teilen. Eine Person in zwei überlappenden Zonen spricht in beide und hört beide. Teilen wird nicht weitergegeben: A und B teilen eine Zone, B und C eine andere — A hört C nicht. Überlappung ist also der Weg, Orte zu verbinden:
- *Sectors:* lass benachbarte Zellen um die Hälfte ihrer Größe oder mehr überlappen (Beispiel: Zellen von etwa 11 m, 3–5 m auseinander gesetzt). Die Leute um dich wechseln dann fließend, während du gehst; ohne Überlappung bricht eine Stimme an einer unsichtbaren Linie ab.
- *Treppen, Rampen, eine Galerie:* füge eine Zone über der Treppe hinzu, die etwa 1 m in das Stockwerk darunter und darüber reicht, genutzt in *Floors Or Areas* und *Sectors* (beide angehakt). Leute am Fuß und am Ende der Treppe teilen sie dann und sprechen über die Stockwerke hinweg; der Rest der beiden Stockwerke bleibt getrennt. Ein Luftraum oder Atrium, in das man hinunterschaut: eine Zone über dem Luftraum und den Rändern beider Stockwerke.
- *Offene Bereiche:* decke sie in jedem Level lückenlos ab — wo ein Level keine Zone hat, hört niemand niemanden (der Check `voice-level-gap` tastet die Orte ab, die die *Whole Location*-Zonen abdecken, 1,6 m über jedem Boden).
- Stapele keine große Zone und kleine Zellen im selben Level: wer in der großen steckt, hört alle darin.

*Offline testen (keine App, auch im SDK-Projekt):* **RAUM/Voice Check** — wähle ein Level und den Türzustand, bewege die Punkte *Speaker* und *Listener* in der Scene-Ansicht; das Fenster sagt, ob die hörende Person die sprechende hört und durch welche Zone, mit angewendetem Private Room und Türen (offen / geschlossen wie beim Start). Priority, Wände (sie dämpfen Stimmen nicht) und das Ausblenden nach ~50 m sind nicht Teil davon. Der Tab **Check** meldet Zonen in keinem Level, Levels ohne Zonen, Lücken und überdimensionierte Türzonen. Was Leute wirklich hören, braucht Headsets in RAUM — bitte eine Admin, dafür das Voice Level des Workspace umzustellen.

<a id="speak-aloud-zone-use-cases"></a>

## Speak Aloud Zone

- *Bühne:* eine Voice Zone mit Priority High um die Bühne (README `#voice-zone`) und eine Speak Aloud Zone auf dem Bühnenboden mit Unmute On Enter — die präsentierende Person wird im ganzen Saal gehört.
- *Rednerpult:* eine kleine Zone vor dem Pult, Unmute On Enter und Mute On Exit.
- *Unterricht, Moderation oder geführte Tour:* die lehrende, moderierende oder führende Person spricht aus der Zone, und alle folgen, auch aus größerer Entfernung; das Publikum unterhält sich untereinander weiter in normaler Reichweite, wie in einem echten Raum — kein flacher Gruppenanruf.

<a id="room-label-use-cases"></a>

## Room Label

- *Schild eines Besprechungsraums:* Room Id aus RAUM, Fallback Name `Meeting room`; On Label Text Changed → das TextMeshPro-`text` des Schilds.
- *Schild, das ohne Namen verschwindet:* On Has Name Changed → `GameObject.SetActive` der Rückplatte.

<a id="role-visibility-use-cases"></a>

## Role Visibility

- *Presenter-Pult:* alle Steuer-Buttons unter einem Objekt mit Role Visibility = das Presenter-Preset (host, admin, owner, support, superadmin).
- *Zusätzliche Hinweise für Gäste:* Visible For Roles = guest am Parent der Hinweis-Panels.

<a id="player-badge-use-cases"></a>

## Player Badge

- *Teams:* zwei Badges `red` und `blue`, Group `team`, je an einem Button (Networked an) → On Local Gained → ein lokales Panel (Asset Toggle State) "Du bist Rot". Alle anderen sehen die Zahlen über On Holder Count Changed.
- *Ausgewogene Teams:* red / blue / green, Group `team`; On Local Entered der Presence Zone der Einstiegszone → `red.GiveBalancedToMe()` (jedes Badge der Gruppe genügt). Wer schon ein Team trägt, behält es.
- *Sitzschilder:* ein Badge je Sitz, Max Holders 1, On Holder Names Changed → das TextMeshPro-`text` des Sitzes (der String geht unverändert hinein; ein leerer Sitz gibt einen leeren Text — ein zweites Label oder ein `SetActive` aus On Nobody Holds kann "frei" sagen).
- *Ein Bediener am Ablauf:* Badge `operator`, Max Holders 1, Presence Zone On Local Entered → `GiveToMe()`, On Local Exited → `TakeFromMe()`; ein Record Store mit Required Badge = dieses Badge (README `#record-store`).
- *Nur Haltern zeigen:* Badge Visibility (README `#badge-visibility`) am Parent der Bedienelemente der Halter — keine Verdrahtung, und es öffnet sich wieder, sobald die Person das Badge wieder hält (auch nach dem Zurückkommen).

<a id="player-badge-balanced"></a>**Ausgewogene Teams.** Lege die Team-Badges (red, blue, green) in eine *Group*, z. B. `team`, und rufe `GiveBalancedToMe()` an einem davon auf: es wählt das Badge der Gruppe mit den aktuell wenigsten Haltern und gibt es dieser Person. Die *Group* ist die Liste, es gibt nichts weiter zu pflegen. Nur Badges, die auf dem Gerät aktiv sind, zählen als Kandidaten (ein seit dem Laden verstecktes Badge gehört nicht dazu). Der Aufruf trifft die Wahl auf dem Gerät der einsteigenden Person; zwei Leute, die in derselben Sekunde einsteigen, sehen womöglich beide das kleinste Team und landen zusammen.

<a id="badge-visibility-use-cases"></a>

## Badge Visibility

- *Bediener-Panel:* Badge `operator` (Max Holders 1) an einem Button außerhalb des Panels; Badge Visibility (Holders) am Panel; eine zweite Badge Visibility (Everyone Else) am Button "Bediener werden", damit er für den Halter verschwindet.
- *Team-Hinweise:* Badges `red` / `blue` in Group `team`; eine Badge Visibility je Team an seinen Hinweistafeln.
- *Aufbau, den der SDK-Check ablehnt:* keine Presence Zone unter eine Badge Visibility setzen (`zone-below-visibility-filter`); liegt ein Synced Selector am direkten Kind einer Badge Visibility mit Deactivate Children, eine Ebene dazwischen einfügen (`visibility-child-also-switched`). Zählungen je Team gehen unter einer Badge Visibility nicht.
- Kombiniere mit Role Visibility (oder einer weiteren Badge Visibility) durch Verschachteln: ein Objekt unter beiden wird nur gezeigt, wenn beide es erlauben, in beliebiger Reihenfolge der Änderungen.

<a id="record-store-use-cases"></a>

## Record Store

- *Mehrere Lernende gleichzeitig, jede auf ihrem eigenen Versuch:* Concurrent Attempts One Per Person, Buttons mit *Networked* aus → `Begin()` / `MarkOnce("step")` / `Complete()`, On-Local-Attempt-Events steuern das Panel jeder Person; jede lernende Person sieht ihre eigenen Ergebnisse mit einer Record Table *Rows* Mine (→ [Rezept `training-per-person`](rezepte/ablaeufe.sdk.md#training-per-person), Variante).
- *Zeitgemessener Durchlauf mit Bediener:* Player Badge `operator` (Max Holders 1) als Required Badge; Presence Zone On Local Entered → `GiveToMe()`, On Local Gained des Badge → `Begin()` (nicht im selben Event wie Give To Me: ein begrenztes Badge braucht einen Moment, bis es bestätigt ist, und Begin davor wird abgelehnt — der Check-Tab warnt), On Local Exited → `TakeFromMe()` (der Versuch bricht mit dem Badge ab); On All Occupied der letzten Snap Zone Group → `Complete()` (README `#snap-zone-group`) — nur der Aufruf des Badge-Halters zählt, die anderen werden ignoriert. Jede Person darf `Abort()` aufrufen, ein abwesender Bediener blockiert den Ablauf also nie.
- *Zeitlimit:* ein Synced Timer (Countdown, z. B. 300 s, Save With Session aus): On Attempt Started des Stores → Timer `Restart()`, On Attempt Completed und On Attempt Aborted → Timer `Pause()`, On Completed des Timers → Store `Abort()` (läuft auf jedem Gerät; `Abort()` ohne laufenden Versuch tut nichts, beendet den Versuch also einmal).
- *Ablauf-Reset, der die Ergebnisse behält:* hake *Keep Record Stores* (und *Keep Player Badges*) an der Reset Area des Ablaufs an — oder lege den Record Store unter ein README `#keep-on-reset` (Keep On Reset). Der RESET-Button setzt den Ablauf zurück, die Records und der Bediener bleiben. (Ältere SDKs ohne diese Einstellungen: der Record Store musste außerhalb der Reset Area liegen.) Teile, die beim Beginn eines neuen Versuchs noch in den Zonen sind: On All Occupied einer Snap Zone Group feuert nur beim Wechsel auf "alle", setze den Ablauf (Teile heraus) also zu Beginn jedes Versuchs zurück — On Attempt Started → `ResetAll()` der Reset Area des Ablaufs (der geteilte Aufruf läuft einmal, auf dem startenden Gerät; der behaltene Record Store wird nicht zurückgesetzt).
- *Fehlerzähler:* ein Synced Value `errors` (Integer, von der Reset Area zurückgesetzt); On Wrong Object Released jeder Snap Drop Zone (läuft auf dem Gerät des Halters, README `#snap-drop-zone`) → `errors` `Increment()` und `Mark("wrong_part")`; liste `errors` unter Record At Complete und zeige es mit einem Value Display.
- *Rundenzeiten:* ein Button an der Rundenlinie → On Clicked: `Mark("lap")`; On Marked (string) → ein Sound.
- *Ergebnisse je Team:* der Record Store kennt keine Teams. Je Team einen eigenen Record Store mit Record Table in Teamfarbe anlegen; dann laufen Teams auch gleichzeitig. Eine gemeinsame Bestenliste zeigt nicht, welches Team gelaufen ist, und Text lässt sich per Knopf nicht setzen.
- *Ein Schritt, der einmal je Versuch zählt:* On All Occupied der Snap Zone Group der Presse → `MarkOnce("press")`. Es ist ein Zustands-Event (jedes Gerät, erneut für Späteinsteiger, erneut wenn ein Teil herausgenommen und wieder eingesetzt wird) — die Markierung landet trotzdem einmal je Versuch, beim ersten Mal. Mit einem Required Badge zählt nur der Aufruf des Halters. Das ersetzt ein Fire-Once-Event-Gate vor `Mark`: ein solches Gate kann von jedem Gerät verbraucht werden, das es auslöst, auch von einem Zuschauer, und es beginnt beim nächsten Versuch nicht von vorn.
- *Letztes Ergebnis auf einem Schild:* On Last Duration Changed (float) → `SetSeconds` eines Timer Display (*Dynamic float*), Format Minutes Seconds Tenths, Prefix `Last run: ` (README `#timer-display`). Die Zahl der beendeten Versuche: On Record Count Changed (int) → `SetNumber` eines Value Display (README `#value-display`). Alle beendeten Versuche als Tabelle — Nummer, Dauer, Zeit einer Markierung, Fehlerzahl, neueste oder schnellste zuerst: eine README `#record-table` (Record Table).
- *Ein Punktestand am Ende des Versuchs:* Computed At Complete `score` = `marks("hit") * 10 - marks("miss") * 5`, `bonus`, `total`; eine Record Table, nach `total` mit Highest Value First sortiert (→ [Rezept `record-score`](rezepte/punkte-und-teams.sdk.md#record-score)).
- *Heats oder Klassen:* der Button einer Trainerin → `StartNewRound()`, ein Value Display an On Round Changed, eine Tabelle mit *Rounds* = Current für "diese Runde" und eine zweite mit *Rounds* = All für die Gesamtliste.
- *Eine Lampe nach drei beendeten Versuchen von mir:* eine Value Formula mit einer Record Store *Query* (Count, Record, Mine, completed) und einer Event-Gate-Quelle *Formula value is at least* 3.

<a id="record-table-use-cases"></a>

## Record Table

- *Die letzten fünf Versuche an einem Ablauf:* Record Store Max Records 5, eine Record Table an der Wand: Sort Newest First, Spalten Attempt (Header `Run`), Duration (`Time`), Mark Time Key `press` (`Press at`), Value Key `errors` (`Errors`), Status; Positions 0 / 15 / 40 / 65 / 85, No Rows Text `No runs yet`. Der Ablauf wird zwischen den Versuchen zurückgesetzt (Reset Area mit *Keep Record Stores*, README `#reset-area-keep`) — ein Ablauf statt fünf Kopien.
- *Bestenliste:* Sort Fastest First, Completed Only, Max Rows 10, Spalten Place, Person (You Only), Duration. Jede Person findet ihre eigenen Läufe an `You`.
- *Jede lernende Person sieht ihre eigenen Ergebnisse:* Rows Mine an einer Tabelle, die jede lernende Person vor sich hat (die Tabelle ist für alle dasselbe Objekt; jedes Gerät zeigt die Zeilen seiner eigenen Person). Eine zweite Tabelle mit Rows All und Person Names unter einer Role Visibility für die Trainerin (→ [Rezept `training-per-person`](rezepte/ablaeufe.sdk.md#training-per-person), Variante).
- *Wenigste Fehler zuerst:* Sort Lowest Value First, Sort Key `errors` (ein Synced Value `errors`, unter Record At Complete des Stores aufgeführt).
- *Eine Zeile je TextMeshPro:* fünf TextMeshPro-Objekte auf einem Schild gestapelt; On Row Text Changed mit fünf Elementen, jedes → eines davon → `text` (*Dynamic string*).
- *Die Tabelle nur zeigen, wenn es Ergebnisse gibt:* On Row Count Changed (int) → ein Synced Selector mit **Networked aus** → `Select` (Option 0 = Panel "keine Ergebnisse", Option 1 = die Tabelle) — oder setze einfach No Rows Text.
- *Bestenliste der Bestwerte aller:* Rows Best Per Person, Sort Highest Value First, Sort Key `total`, Completed Only, Max Rows 5, Show My Row When Cut, Mine Row Prefix `> `, Spalten Place, Person, Value `total`.
- *Nur diese Runde:* Rounds Current, Sort Newest First, Spalten Attempt, Value `total`, No Rows Text `No results yet`.
- *Verlauf mit der Runde:* eine Spalte Round (Header `Round`) neben Attempt und Duration.

<a id="motion-recorder-use-cases"></a>

## Motion Recorder

- *Trainingsdurchlauf mit Pfaden:* Record Store am Ablauf, ein Motion Recorder daneben, ein Motion Path Display (Show: Last); eine Lampe an On Recording Started / Stopped. Die lernende Person sieht ihren Pfad direkt nach Complete.
- *Versuche vergleichen:* ein Button → Motion Path Display `ShowAll()` (ältere Pfade blasser), oder Previous- / Next-Buttons → `ShowPrevious()` / `ShowNext()`, um einen Versuch nach dem anderen anzusehen.
- *Freie Aufnahme ohne zeitgemessenen Versuch:* ein Record Store mit Save With Session aus und hohem Max Records (z. B. 10), ein Start-Button → `Begin()`, ein Stop-Button → `Complete()`, ein Löschen-Button → `ClearAll()`. Beachte: eine Aufnahme zur Zeit je Store, und alle sehen die Records (Namen, Zeiten) — nur die Pfade bleiben privat.

<a id="motion-path-display-use-cases"></a>

## Motion Path Display

- *Lebensgroß und Miniatur:* ein Display am Ablauf (Show: Last), ein zweites mit einem Anchor an einem 1:10-Modell des Ablaufs auf der Ergebnistabelle, Line Width 0.03.
- *Hinweis für alle anderen:* On Shown Count Changed (int) → Animator Set Int `paths` an einem Schild, dessen Animator "Pfade werden nur der Person gezeigt, die den Versuch gemacht hat" zeigt, solange `paths` 0 ist (Helper-Komponenten laufen auf jedem Gerät für sich, jede Person sieht also ihre eigene Zahl).
- *Welcher Versuch gezeigt wird:* On Shown Record Changed (int) → ein Synced Selector mit **Networked aus** → `Select` (*Dynamic int*) eines Panels mit einer Option je Versuch. Jedes Gerät meldet sein eigenes Display (die anderen melden -1), ein vernetzter Selector würde also von allen anderen gelöscht.

<a id="reset-area-use-cases"></a>

## Reset Area

- *Trainingsablauf:* Reset Area am Root des Ablaufs, *Ordered Reset* an; der RESET-Button → On Clicked: `ResetAll()`. Keine Unsnap-, ResetPosition- oder ResetGate-Aufrufe daneben.
- *Wiederholte Durchläufe mit Ergebnissen:* *Keep Record Stores* und *Keep Player Badges* an; der Ablauf wird nach jedem Durchlauf zurückgesetzt, die Record Table füllt sich weiter und der Bediener bleibt.
- *Ablauf mit Sprachwahl:* der Sprach-Synced-Selector unter einem Keep On Reset — der Reset setzt den Ablauf zurück, die Sprache bleibt.
- *Ausstellung:* ein versteckter Admin-Button setzt Türen, Varianten und Muster vor einem Kundentermin zurück.

<a id="ride-area-use-cases"></a>

## Ride Area

- *Lift mit Türen:* Stops `Floor 0/1/2` (Marker genau übereinander), Wrap Around aus. Je Stockwerk ein Ruf-Button (Button-Modus) → `GoToStop(n)`; in der Kabine Up → `Next()`, Down → `Previous()`. Die Türen jedes Stockwerks als Interactive Hinge (Operated By Button): *On Arrived* dieses Stops → `Open()`, *On Leaving* → `Close()`. Die Kabinentür genauso am globalen *On Arrived* / *On Started*.
- *Stockwerksanzeige:* *On Stop Reached* → Synced Selector `Select` (dynamic int), eine Option je Stockwerk, die seine Nummer zeigt.
- *Sounds:* *On Started* → Motorsound `Play()`, *On Ride Finished* → Gong (für Späteinsteiger nicht wiederholt). Ein Abfahrtsgong, der klingen soll, wenn es wirklich losfährt, nicht während die Türen noch schließen: *On Departed*.
- *Türen nur im Stand, eine Lampe während der Fahrt:* ein Event Gate mit einer Ride-Area-Quelle *Stands at stop 1* → On Satisfied / On Unsatisfied; ein zweiter Eingang *Moving* für die Lampe "in Bewegung".
- *Shuttle A ↔ B:* Stops `A`, `B` mit der **gleichen Marker-Rotation** (ein Stop, der auch dreht, würde die Mitfahrenden den ganzen Weg langsam drehen — füge stattdessen am Ende einen reinen Dreh-Stop hinzu); ein Button an Bord → `Next()`.
- *Shuttle, das von selbst fährt:* motion Clip, Ping Pong, Play On Start — eine Animation von A nach B und zurück; key eine Pause an beiden Enden des Clips für die Zeit zum Ein- und Aussteigen (Ping Pong selbst wartet nicht).
- *Kreisender Flug:* motion Clip, Loop, Play On Start — eine Plattform, die über der Ausstellung kreist.
- *Fahrt auf Abruf:* motion Clip, Once, **Play On Start aus**; ein Start-Button → `PlayClip()`, ein Rückfahr-Button → `PlayClipBackward()`; *On Arrived* → den Ausgang öffnen.
- *Hin und zurück auf gerader Strecke statt einer Runde:* Clip mit Abspielart Once, die Hinfahrt mit `PlayClip()`, die Rückfahrt mit `PlayClipBackward()`; die Fahrzeit misst ein Synced Delay. Eine gerade Strecke braucht deutlich weniger Fläche als eine Runde mit Kurven.
- *Ride Area ohne Fahrgast (etwa ein Fahrzeug oder Tablett):* ohne begehbaren Boden Boarding Size und Boarding Center auf eine kleine Box im Fahrzeug setzen (etwa 0,3 × 0,1 × 0,3 m), sonst meldet der SDK-Check `ride-no-floor`. Für Gegenstände ist ein Synced Mover auf gerader Strecke die dokumentierte Wahl; ob eine Ride Area abgelegte Gegenstände mitnimmt, ist nicht dokumentiert, ein Fließband auf Ride-Area-Basis kann sie liegen lassen.
- *Rundfahrt mit Halten an bewegten Zielen und Ansagen:* Ride-Area-Halte sind feste Marker, die beim Start gelesen werden; bewegte Ziele beim Start der Rundfahrt anhalten (gemeinsame Uhr auf 0 und stoppen), sonst hält die Fahrt neben leeren Stellen oder überspringt Halte pro Teilnehmer. Halte verketten: On Arrived → `StartTimer()`, On Started → Ansage, On Completed → `GoToStop(n+1)`.
- *Tempo und Drehung:* Fahrten langsam halten (im Test etwa 1,3 m/s Spitze) und allen Halten dieselbe Blickrichtung geben; der SDK-Check meldet `ride-too-fast` und `ride-moves-and-turns`, letzteres auch bei Carry Rotation None. Die Obergrenze steht in der README (≤ 1,5 m/s): die Spitze des Clips messen und mit Reserve planen, nicht die Grenze ausreizen.

<a id="bot-use-cases"></a>

## Bot

- *Infopunkt:* Presence Zone am Exponat; Bot mit Autoplay Presence Zone und Play Order Sequence; Interactive Buttons im Button-Modus, On Clicked: ein Play/Pause-Button → `TogglePause()` (startet, pausiert, setzt fort), Next → `Next()` und danach `Play()` (Next allein spricht nur, wenn der Bot schon spricht), optional Replay → `Replay()`. Alternative mit zwei Buttons: Play → `Play()` (setzt auch nach einer Pause fort), Pause → `Pause()`. On Paused Changed (bool) kann ein "pausiert"-Schild ein- und ausschalten. Vernetzte Buttons sind in Ordnung: ein vernetzter Druck zählt einmal.
- *Geführte Tour:* Play Order Single; ein Button je Exponat (Button-Modus), On Clicked → `GoTo(n)` und `Play()`; oder `PlayText(n)` allein, das auch einen Text neu startet, der schon läuft.
- *Begrüßer:* Autoplay None; On Local Entered einer Presence Zone → `PlayText(0)`. Mit *Networked* an hören alle die Begrüßung erneut für jede Person, die hereinkommt; mit aus hört nur die eintretende Person sie auf ihrem eigenen Bot.
- *Zeigen, wovon er spricht:* On Text Started (int) → Synced Selector `Select` (*Dynamic int*), eine Option je Text mit Active When Selected. Solche Events feuern auf jedem Gerät, das den Text hört, mache also Set-Aufrufe (Select, Set Bool), keine Step-Aufrufe (Next, Add). On Cue (string) ist für dieselbe Art von Effekt.
- *Eigene Untertitel:* Show Captions aus, On Caption Changed (string) → ein TextMeshPro-Text an einer Wand; On Full Text Changed für ein Volltext-Panel.
- *Mehrsprachiger Workspace:* Texte auf Deutsch geschrieben, Translate = Workspace Language — jeder Workspace hört den Bot in seiner eigenen Sprache.

<a id="bot-body-use-cases"></a>

## Bot Body

- *Dein eigenes Maskottchen:* Bot Body Custom, ein Animator mit den States `Idle` und `Talking`, sieben Blendshapes, auf die Mundformen abgebildet.
- *Ein Roboter ohne Mund:* nur der Animator und eine Mouth Material Property, die ein Lautsprechergitter leuchten lässt, während er spricht.

<a id="music-speaker-group-use-cases"></a>

## Music Speaker Group

**Anwendungsfälle (das Kino)**
- *Zwei Räume, zwei Musiken:* eine Spawner_MusicStation je Raum; die Lautsprecher der Halle bekommen *Station* = die Station der Halle, die des Foyers die des Foyers (heute nur offline; in einer Sitzung noch nicht, siehe README `#what-the-sdk-does-not-do` und die Pitfalls in README `#music-speaker-group-pitfalls`).
- *Hallenmusik blendet mit der Stimmung aus:* Synced Selector "mood" Option "Movie" → Hallengruppe `FadeOut()`, Option "Admission" → `FadeIn()`.
- *Offene Tür lässt die Musik durch:* Lautsprecher in jeder Türöffnung, die die Station des ANDEREN Raums spielen, Start Level 0; die Interactive Hinges beider Türen → ein Event Gate (Any Of) → Türöffnungsgruppen `FadeIn()` / `FadeOut()`.

<a id="debug-visibility-use-cases"></a>

## Debug Visibility

- *Diagnoseleiste:* Lampen und Testbuttons über einem Ablauf unter einem Objekt mit Debug Visibility — das Team schaltet zum Testen die Debug-Einstellung des Workspace ein, Besuchende sehen sie nie.
- *Fähigkeits-Testbundle (Diagnose-Station je Bausteinklasse):* in einem Test-Bundle je Bausteinklasse eine nummerierte Station mit Schild (Taster, Gate, Selector, Animator, Partikel und so fort), dazu eine Kontrolle mit reinem Unity-Animator ohne Synced Animator und ein Schild mit der App-Version. Pro Station wird „geht“ oder „geht nicht“ und das Gerät eingetragen; das Ausfallmuster trennt „App zu alt“ von „einzelne Komponente“ und von „Verkettungsfehler“.
- *Nur für das Team und nur manche Rollen:* verschachtele sie mit einer Role Visibility (beide müssen erlauben).

<a id="step-sequence-use-cases"></a>

## Step Sequence

- *Montage in Reihenfolge:* eine Snap Drop Zone je Teil als Source jedes Schritts, *Count Only*. Ein zu früh platziertes Teil wird gezählt: On Wrong Step → ein Synced Value `Increment()` mit einem Value Display zeigt die Fehler.
- *Codeschloss:* ein Tastenfeld aus Interactive Buttons; Schritt-Ids 1-9-1-9 (keine Source); On Clicked jeder Taste → `Step(id)` mit ihrer Ziffer. *On Wrong Step* Reset All, *Fire Once*; On Completed öffnet die Tür. Um die Tasten nach dem richtigen Code zu sperren, lege sie unter einen README `#interaction-scope` (Interaction Scope) mit der Bedingung *Sequence Completed* und Invert.
- *Rätsel hintereinander:* das Ergebnis jedes Rätsels als Schritt-Source (Hinge *Open*, Selector-Option, Snap-Zone) mit Fehlerzähler und Zeit — → [Rezept `escape-room`](rezepte/ablaeufe.sdk.md#escape-room).
- *Eine Checkliste in Reihenfolge:* ein Schritt je Eintrag ohne Source; On Toggle On des Toggle-Buttons jedes Eintrags → `SetStepDone(i)`, On Toggle Off → `SetStepUndone(i)`.
- *Ein Hinweis je Schritt:* On Step Reached (n) → ein Synced Selector `Select(n)`, jede Option zeigt den Hinweis dieses Schritts.

<a id="group-value-use-cases"></a>

## Group Value

- *Eine Abstimmung:* *Who Set A Value*, Min 1, Max 5, Integer; fünf Buttons → `SetMine(1)` … `SetMine(5)`; der Durchschnitt und die Beteiligung an der Wand — → [Rezept `poll`](rezepte/quiz-und-abfragen.sdk.md#poll).
- *Trefferpunkte je Person, Teamsumme:* ein Group Value `HP` mit Start Value 100, Min 0, Max 100, Integer, *Everyone Present*, Badge = das Team, *Keep When Left* aus. Ein Button "Ich wurde getroffen" (Networked an) unter einem README `#interaction-scope` (Interaction Scope) mit *Badges* = das Team und *Usable For* Holders → On Clicked → `AddMine(-25)`. Die Teamsumme: On Sum Changed → `SetNumber` eines README `#value-display` (Value Display). "Team am Boden" = ein README `#event-gate` (Event Gate) mit dem Eingang *Sum at least* 1 + Invert **und** einem Eingang Player Badge *Anyone holds it* (ein leeres Team ist nicht "am Boden"). Ein Schuss, der eine Person trifft, wird von einem People README `#hit-target` (Hit Target) erkannt — sein On Local Hit ruft `AddMine(-25)` auf dem Gerät des Opfers statt des Buttons (README `#hit-target`, → [Rezept `laser-tag`](rezepte/punkte-und-teams.sdk.md#laser-tag)). Zwei Teams = zwei Group Values; der Treffer-Button ruft `AddMine` an beiden auf (jeder zählt nur seine Halter).
- *Group Value, der nur anwesende Abzeichen-Träger zählt:* Keep When Left und Save With Session beide ausschalten; mit nur einem der beiden an meldet der SDK-Check jeweils den anderen Fall.
- *Fortschritt je Person, "3 von 7 erledigt":* *Everyone Present*, Max 100, Count Threshold 100; der Fortschritt jeder Person → `SetMine(n)` oder `AddMine(n)` aus ihrem eigenen On Clicked; On Count At Threshold Changed → ein Value Display "3 von 7"; ein Event Gate *At least N people at the threshold* öffnet die Tür.
- *Ein Live-Highscore:* der Punktestand jedes Spielers → `AddMine(1)` bei einem Treffer; On Max Changed → ein Value Display.
- *Die Abstimm-Buttons nach dem Abstimmen sperren:* ein Event Gate mit dem Eingang *This person's value is counted* + eine Interaction-Scope-Bedingung *Event Gate Satisfied* + Invert unter den Abstimm-Buttons.
- *Teams vergleichen, sehen wer führt, eine Top 5:* ein README `#group-ranking` (Group Ranking) neben dem Group Value (README `#group-ranking`, → [Rezept `team-race`](rezepte/punkte-und-teams.sdk.md#team-race)).
- *Damit rechnen:* eine README `#value-formula` (Value Formula) liest *This person's value*, *Sum*, *Average* … — z. B. Schaden je Körperteil, mit `SetMine` zurückgeschrieben (→ [Rezept `damage-per-person`](rezepte/punkte-und-teams.sdk.md#damage-per-person)).

<a id="attach-to-player-use-cases"></a>

## Attach To Player

- *Ein Hut für ein Team:* Anchor Head, *Badge* = das Team-Badge. Der Hut erscheint bei allen, die das Badge nehmen, auf jedem Gerät.
- *Ein Namensschild, das nur andere sehen:* Anchor Head, Offset Position y 0.35, *Apply To* Others Only.
- *Eine Fackel:* Hand Right, ein kleines Modell mit Offset Position z 0.05. Für die linke Hand füge ein zweites an Hand Left hinzu — *Mirror For Left Hand* dreht denselben Offset um.
- *Ein Laserpointer:* Anchor Gaze, *Apply To* Only Me, ein dünnes Modell entlang +Z.
- *Ein Team-Ring:* Anchor Root mit einem flachen Ring, *Badge* = das Team-Badge.
- *Ein Scheinwerfer, der einer Person folgt:* ein Spot Light an Root, Offset Position y 3, Offset Rotation x 90, *Badge* = wer beleuchtet wird.

<a id="hit-target-use-cases"></a>

## Hit Target and Hit Source

- *Schießstand:* Platten mit einem Hit Target (*This Object*), eine Hit Source (Ray) am Blaster; On Hit Count Changed jeder Platte → ein README `#value-display` (Value Display); ein README `#event-gate` (Event Gate) mit der Source *Hit at least N times* (N = 3) lässt die Platte umfallen; eine README `#reset-area` (Reset Area) stellt alle Platten wieder auf.
- *Kopftreffer-Bonus:* zwei People Hit Targets: eines mit *Body Parts* Head (On Hit → `IncrementMine()` zweimal oder `AddMine(2)` auf den Punktestand), eines mit Torso und Hands.
- *Ball durch den Ring, nur von oben:* Hit Source (Contact) am Ball, Hit Target am Ring mit *Direction Check* From Above. Ihn *tragen* = ein Grabbable-Spawner-Objekt; ihn *werfen* = derselbe Spawner mit *Physics* After First Grab (der Ball kommt mit einem Reset oder *Max Fall Distance* zurück), oder ein Model-Book-`_PHYS`-Modell.
- *Nahkampftreffer:* Hit Source (Contact, *Min Speed* 1) am Schwert, Hit Target an der Attrappe.
- *Wasser- oder Dartpistole:* Hit Source (Particles) am Partikelsystem des Werkzeugs; der Emit deines Inhalts ist der Schuss.
- *Teams mit Treffern:* People Hit Targets je Team, Trefferpunkte und Punkte als Group Values — → [Rezept `laser-tag`](rezepte/punkte-und-teams.sdk.md#laser-tag).
- *Team-Ziele:* *Badge* am Ziel und *Ignore Shooter Badges* am Team, das es nicht treffen darf.
- *Ein Magazin:* ein Synced Value `Ammo` (Integer, Min 0, Max 12, Start Value 12) neben dem Blaster, in das *Ammo* der Hit Source gezogen; *Burst* 3 für eine Dreiersalve; On Empty → der Klick-Sound; On Clicked eines Nachlade-Buttons (oder On Released der Grab Events des Blasters) → `Reload()`, *Reload Seconds* 1.5; On Reload Started → die Animation; ein README `#value-display` (Value Display) an `Ammo` zeigt allen die übrigen Schüsse. Ein Blaster je Person = je ein Synced Value (ein Grabbable Spawner je Blaster trägt seinen eigenen Synced Value); ein gemeinsamer Blaster = ein Magazin für alle. Ersetzt das Ladungs-Rezept (→ [Rezept `trigger-tool`](rezepte/steuerung.sdk.md#trigger-tool)) für Pistolen.

<a id="value-formula-use-cases"></a>

## Value Formula

- *Ein Preis aus Optionen (Konfigurator):* ein Synced Selector `Motor`, ein Slide `Length`, ein Synced Value `Pieces`; eine Formel `9900 + pick(motor, 0, 1500, 3200) + round(length * 10) * 120 + if(pieces >= 10, -500, 0)`, Round Digits 0, Format `#,##0`, Suffix ` €`; On Text Changed → das Preisschild; ein Event Gate *Formula value is at most* 13 500 → eine Lampe "im Budget" — → [Rezept `configurator-price`](rezepte/raum-ton-anzeige.sdk.md#configurator-price).
- *Jede Person für sich (ein Bewertungsbogen):* sechzehn Eingänge — Synced Values mit *Networked* aus, 0–4, `+` / `-`-Buttons — und verkettete Formeln am Root des Ablaufs: `F_Head = (K_E + K_I + K_S) * K_A * 0.1`, `F_Total = F_Head + F_Body`, `F_Target = pick(Case, 12.4, 31.2, 8.6)`, `F_Pct = clamp(100 - abs(F_Total - F_Target) / F_Target * 100, 0, 100)`. Eine Lampe: ein Event Gate *Formula value is at most* 0.5 auf `abs(F_Head - pick(Case, 2.7, 4.5, 1.2))`; "bestanden": ein Event Gate *Formula value is at least* 80 auf `F_Pct`. Jede Person sieht ihr eigenes Ergebnis (der Check-Tab vermerkt es; lass es so).
- *Ein Codeschloss:* vier Synced Selectors oder Synced Values `a` … `d` (0–9); eine Formel `(a * 1000 + b * 100 + c * 10 + d) = 4711` (die Antwort ist 1 oder 0), Round Digits 0; ein Event Gate *Formula value is at least* 1 mit *Fire Once* → eine Tür (`Open()`). Eine andere Formel ohne das `= 4711` zeigt die eingegebene Zahl auf einem Schild. Für Ziffern, die in fester Reihenfolge eingegeben werden müssen, nimm eine README `#step-sequence` (Step Sequence).
- *Schaden je Person:* ein Hit Target *On Local Hit* → eine On-Call-Formel `clamp(HP - 10 * pick(part, 0, 2, 1, 0, 0.5), 0, 100)`, deren Target der eigene Group Value der Person ist — → [Rezept `damage-per-person`](rezepte/punkte-und-teams.sdk.md#damage-per-person).
- *Fortschritt in Prozent:* `(s1 + s2 + s3 + s4) / 4 * 100` mit vier Toggle-Buttons (*On*, 0/1), Format `0`, Suffix ` %`; oder `step / 5 * 100` aus dem *Current step* einer Step Sequence; On Value Changed → ein Animator Set Float; ein Event Gate *Formula value is at least* 100 → "fertig".
- *Eine Toleranzlampe:* `abs(measured - target)` von einem Slide oder Hinge, ein Event Gate *Formula value is at most* die Toleranz → eine grüne Lampe.
- *Der Endstand eines Teamspiels:* `points * 10 - errors * 3 + max(0, 300 - seconds)` aus zwei README `#group-value` (Group Values) (*Sum* je Team) und einem Timer; der Gewinner `if(red > blue, 1, if(blue > red, 2, 0))` → On Integer Changed → ein Synced Selector `Select` (Panel "Rot gewinnt" / "Blau gewinnt" / "Unentschieden"). Mit einem README `#group-ranking` (Group Ranking): `team1 - team2` ist "Rot führt mit …".
- *Das letzte oder beste Ergebnis einer Person, an einer Schwelle geprüft:* eine Record Store *Query* und ein Event Gate *Formula value is at least* 80 (Pick *My last completed (time)*, dann Field = Value und der Key) — → [Rezept `record-score`](rezepte/punkte-und-teams.sdk.md#record-score).
- *Ein Kran (technische Schulung):* `load * length * cos(angle)` aus einem Synced Value, einem Slide und einem Hinge; ein Event Gate *Formula value is at least* der zulässige Wert → eine Alarmlampe.
- *Energie- oder Fitness-Panel:* die Deckung `(wind + solar) / demand * 100` aus den *Occupied zones* zweier Snap Zone Groups und einem Synced Value; oder `reps / minutes` aus der *Sum* eines Group Value und dem *Elapsed* eines Timers.

<a id="feedback-use-cases"></a>

## Feedback

- *Richtiger / falscher Platz:* eine Snap Drop Zone mit *Accept Wrong Parts*; On Snapped → `PlaySuccess()`, On Snapped Wrong → `PlayFail()` (→ [Rezept `sorting`](rezepte/ablaeufe.sdk.md#sorting)).
- *Quiz-Antwort:* On Clicked jedes Antwort-Buttons → `PlaySuccess()` oder `PlayFail()` an einem Feedback an der Tafel.
- *Ein Ziel erreicht:* On Satisfied eines Event Gate → `PlaySuccess()` (ein Wert über einem Limit, alle Teile platziert). Das Gate entscheidet einmal, das Feedback gongt also nicht bei jeder Wertänderung.
- *Nur der Halter hört es:* On Wrong Object Entered → `PlayFail()`. Es läuft nur auf dem Gerät des Halters ("Ablehnungs"-Zonen ohne *Accept Wrong Parts*).
- *Ein Treffer:* On Hit Effect eines Hit Target → `PlaySuccess()` an einem Feedback am Ziel (jedes Gerät, am Ziel).
- *Ein Schritt außer der Reihe:* On Wrong Step einer README `#step-sequence` (Step Sequence) → `PlayFail()`, On Regressed (ein erledigter Schritt zurückgenommen) → `PlayFail()`; On Completed (mit *Fire Once*: nur im Moment des Abschließens) → `PlaySuccess()`. Diese laufen auf jedem Gerät: alle am Ablauf hören es.
- *Lange genug gehalten:* On Completed einer README `#hold-action` (Hold Action) → `PlaySuccess()`. Es läuft auf dem Gerät der Person, die bis zum Ende gehalten hat — nur sie hört es.
- *Abgelehnt:* On Change Denied oder On Begin Denied eines Record Store → `PlayFail()` neben einem Hinweis (nur dieses Gerät). Nicht mit On Completed eines Timers → `RecordValue` / `Complete()` bei One Per Person: dort wird jedes Gerät ohne Versuch abgelehnt.
- *Mein Limit erreicht:* On Mine Reached Max eines README `#group-value` (Group Value) → `PlaySuccess()` (volle Punkte), On Mine Reached Min → `PlayFail()` (keine Trefferpunkte mehr) — nur diese Person. Sie feuern auch einmal beim Start; die Ruhezeit schluckt das.

<a id="group-ranking-use-cases"></a>

## Group Ranking

- *Team-Anzeigetafel:* ein Group Value `Points` (Integer, Min 0) mit einem Button je Person → `AddMine(1)`; ein Group Ranking (*Teams*, red und blue, Sum, Best First) → On Text Changed → ein TextMeshPro. Ein Teamwechsel nimmt die Punkte mit — → [Rezept `team-race`](rezepte/punkte-und-teams.sdk.md#team-race).
- *Rot : Blau nebeneinander:* *Order* = Team Order, *Row Format* `{name} {value}`, ein TextMeshPro je Team über *On Row Text Changed* (Element 0 = red, Element 1 = blue).
- *Ein Licht für die Führenden:* je Team On Leading → `SetActive(true)` seines Lichts, On Not Leading → `SetActive(false)`; ein Gleichstand-Licht an On Tie / On No Tie.
- *Das erste Team mit N gewinnt:* je Team ein README `#event-gate` (Event Gate) (*All Of*, *Fire Once*) mit den Sources *Leader is team N* und *Top value at least* N → ein Synced Selector `Winner.Select(n)` — → [Rezept `team-race`](rezepte/punkte-und-teams.sdk.md#team-race).
- *Ein Panel für "wer führt":* On Leader Changed (int) → ein Synced Selector `Select` (Option 0 "Noch niemand", Option 1 "Rot führt" …). Die Zahl ist die Option.
- *Top 5 der Personen:* *Rows* = Persons, *You Only*, *Hide Zero*, *Max Rows* 5 → ein TextMeshPro; deine eigene Zeile sagt "Du".
- *Wenigste Fehler gewinnt:* ein Group Value `Errors` (Integer), Group Ranking mit *Lowest First*; *Hide Zero* aus, damit ein Team ohne Fehler führen kann (*Hide Empty* hält Teams fern, zu denen niemand gehört).
- *Durchschnitt je Person:* *Team Value* = Average, damit ein größeres Team nicht durch seine Größe gewinnt.
- *Die Zahlen woanders zeigen:* je Team On Value Changed → `SetNumber` eines README `#value-display` (Value Display).
- *"Rot führt mit 3":* eine README `#value-formula` (Value Formula) `team1 - team2` mit dem *Team value* von Team 1 und Team 2 (README `#value-formula-sources`); ein Value Display zeigt es.

<a id="position-value-use-cases"></a>

## Position Value

- *Ein Handinstrument:* eine Distance an einer Stange (Hand Right) → AudioSource `pitch`, eine Box über einem Ring (Hand Left, Y) → `volume`; siehe → [Rezept `theremin`](rezepte/raum-ton-anzeige.sdk.md#theremin).
- *Ein Dirigent:* Box über dem Dirigentenpult, Hand Right, Y 0 → 1, *Go To Rest* → Music Speaker Group `SetLevel`.
- *Ein Luftdrehknopf:* Distance (Point) um eine Lampe, Hand Right → Animator Set Float für ihre Helligkeit.
- *Hand heben:* Box mit *Only Me*, Hand Right, Y → Value Formula `hand > 0.7` → Event Gate → ein Licht. Eine zweite an Head mit `head < 0.3` findet Leute, die sich ducken.
- *Ein Pendel oder ein Ball über einem Pad:* Source Object = das bewegte Modell, X und Z → zwei Balken.

<a id="sound-zones-use-cases"></a>

## Sound Group and Sound Zone

- *Draußen und drinnen:* Gruppe "Outside" (Vögel, Wind; Ambience) — für einen Teppich über die ganze Location eine 2D-Quelle (*Spatial Blend* 0, absichtlich: `audio-heard-everywhere`); Sound Zone über dem Gebäude, Outside 0.2. Beim Hineingehen werden die Vögel auf ein Fünftel leiser; beim Hinausgehen kommen sie zurück.
- *Hallenmusik draußen leise:* Gruppe "Hall music" (Music); eine Zone über dem Hof mit Hall music 0.2 (Priority 0), eine Zone über der Halle mit Hall music 1 (Priority 1).
- *Eine ruhige Kabine:* eine Zone über der Kabine mit einer Priority über der des Raums, jede Gruppe auf 0 oder niedrig.
- *Ein Gebäude aus mehreren Teilen:* eine Sound Zone, eine Trigger-Box je Flügel darunter — oder die vorhandenen Trigger-Boxen der Flügel mit einer Tag Component und dem *Shape Tag* der Zone.

<a id="synced-delay-use-cases"></a>

## Synced Delay

- *Türen, die von selbst schließen:* ein Button (*Networked* an) On Clicked → das Hinge `Open()` und `RestartDelay()` des Delay; On Elapsed → das Hinge `Close()`. On Waiting Changed (bool) → eine Lampe "Türen schließen".
- *Ein Hinweis nach einem Reset:* *Auto Start* an, das Delay in einer Reset Area; On Elapsed → das Hinweis-Panel `SetActive(true)`. Jeder Reset startet das Warten erneut und versteckt, was vorher gezeigt wurde.
- *Eine Pause vor dem nächsten Schritt:* On Clicked eines Buttons → `RestartDelay()`; On Elapsed → ein Synced Selector `Select(n)` (ein Set-Aufruf, für alle gleich).
- *Ein Gong nach dem Öffnen des Gates:* On Satisfied eines Event Gate → `StartDelay()` (ein Zustands-Event ist in Ordnung: jedes Gerät ruft es auf, ein Lauf startet); On Elapsed → ein Feedback `PlaySuccess()` auf jedem Gerät im selben Moment. Wer nach dem Ende dazukommt, hört nichts.

<a id="vote-use-cases"></a>

## Vote

- *Eine Umfrage mit Gewinner:* Optionen Yes / No; zwei vernetzte Buttons → `VoteFor(0)` / `VoteFor(1)`; On Count Changed jeder Option → `SetNumber` eines README `#value-display` (Value Display); On Leading / On Not Leading → eine Lampe je Option; der Schließen-Button des Hosts → `Close()`; eine Reset Area oder ein "neue Runde"-Button → `ResetVotes()`.
- *Alle bereit?:* eine Option "Ready", *Close When* = Everyone Present; On Vote Closed → die Tür, der Timer. Wer später dazukommt, sieht sie geschlossen; `ResetVotes()` vor der nächsten Gruppe.
- *Ein Quiz, das jede Person beantwortet:* Optionen A / B / C, *Secret*, *Correct Option* 2, *Close When* = Everyone Present (oder Required Votes = die Gruppengröße, oder On Completed eines Countdown → `Close()`); On My Vote Correct → der eigene Punktestand der Person (Group Value `IncrementMine()` — wirkt für diese Person) oder ein Record Store `MarkOnce`; On Correct Count Changed → ein Value Display für alle. *Change Vote* aus für "die erste Antwort zählt".
- *Die Buttons nach dem Abstimmen sperren:* eine Bedingung eines README `#interaction-scope` (Interaction Scope) an einem Event Gate mit der Source *This person has voted* + Invert unter den Abstimm-Buttons.

<a id="sync-status-use-cases"></a>

## Sync Status

- *Eine Testlampe:* unter einer Debug Visibility, On Shared / On Not Shared → eine grüne / graue Lampe, On Problems Changed → ein Text. Allein im SDK-Projekt ist die Lampe grau und der Text sagt "Not in a session" — das ist richtig: dort wird nichts geteilt.
- *Ein Bereitschaftswächter in einer Schulung:* On Not Shared → ein README `#interaction-scope` (Interaction Scope), der den "Submit"-Button des Ablaufs sperrt, damit niemand einen Versuch aufzeichnet, der nicht geteilt ist.

<a id="snap-drop-zone-use-cases"></a>

## Snap Drop Zone (Spawner_SnapDropZone)

- *Schritt 2 nach Schritt 1:* Zone B mit Snap Enabled aus; On Snapped von Zone A → Zone B `SetSnapEnabled(true)`.
- *Feedback für falsche Teile:* Allowed Tags an der Zone; On Wrong Object Entered → ein lokaler Hinweis (Asset Toggle State `Show()`), On Object Entered → `Hide()`. Nur die Person, die das Teil hält, sieht es.
- *Teil bleibt drin, sobald platziert:* Lock Snapped Object an; der Reset-Button des Ablaufs → Reset Area `ResetAll()`.
- *Ablauf startet zusammengebaut:* Start Snapped = der Grabbable Spawner des Teils; eine Reset Area setzt es wieder ein.
- *Teil in einer Schublade:* die Zone unter dem Interactive Slide der Schublade, Carry Snapped Object an — das platzierte Teil öffnet und schließt mit der Schublade; herausgenommen bleibt es dort, wo es losgelassen wird.
- *Alle Teile platziert:* eine Snap Zone Group über den Zonen (README `#snap-zone-group`), statt On Snapped selbst zu zählen; kombiniere mit anderen Bedingungen in einem Event Gate (die Zone oder die Gruppe als Source eines Eingangs, README `#event-gate-sources`).
- *Fehler in einem Versuch zählen:* On Wrong Object Released → Record Store `Mark("wrong_part")` (README `#record-store`).
- *Richtig und falsch allen zeigen:* *Accept Wrong Parts* an; On Snapped → eine grüne Lampe und README `#feedback` (Feedback) `PlaySuccess()`, On Snapped Wrong → eine rote Lampe und `PlayFail()`, On Unsnapped → beide Lampen aus (→ [Rezept `sorting`](rezepte/ablaeufe.sdk.md#sorting)).
- *Jeder Fehler auf dem Brett:* ein Event Gate (*Any Of*) mit einem Eingang je Zone, Source *Holds a wrong part*.
- *Zusammensetzen mehrerer greifbarer Einzelteile:* greifbare Teile lassen sich nicht zu einem Objekt verbinden. Eine Montagefläche mit Snap Drop Zones und einer Snap Zone Group bauen; ist sie vollständig, die Teile per Reset Area zurücksetzen und ein fertiges Modell einblenden, dessen Varianten ein Synced Selector schaltet. Kein zusammengesetztes Objekt versprechen, das man weitergeben kann.
- *Varianten-Fächer:* Snap-Zonen dürfen sich nicht überlappen, auch nicht, wenn eine davon ausgeblendet ist (`snap-zones-overlap`). Fächer nebeneinander legen und nur das gewählte einblenden; eine Snap Zone Group zählt ausgeblendete Fächer als leer, damit geht eine Bestellprüfung ohne Formel.
- *Stapeln auf einem Fahrzeug:* Snap Drop Zones mit der Höhe einer Lage übereinander legen, nur die unterste freigeben; On Snapped einer Lage → `SetSnapEnabled(true)` der nächsten, On Unsnapped → `SetSnapEnabled(false)`, Carry Snapped Object an. Ohne die Kette rasten Teile in beliebiger Höhe ein, ohne Carry Snapped Object bleiben sie bei der Abfahrt stehen. Ob alles mitfährt, ist erst im Host belegt.

<a id="teleport-destination-use-cases"></a>

## Teleport Destination (Spawner_TeleportDestination)

| Einsatz | Einrichtung |
|---|---|
| **Sitz** — ein Stuhl, Bankplatz oder Autositz deines eigenen Modells | Platzhalter **auf dem Boden** am Sitz, blauer Pfeil weg von der Rückenlehne; **Adjust To Seated** an: stehende Leute landen 0,4 m tiefer (Augenhöhe im Sitzen), Leute, die RAUM im Sitzmodus nutzen, landen auf dem Boden (sie sitzen schon wirklich), die Markierung schwebt über dem Sitz. So funktionieren RAUMs eigene Stühle (Spawner_Chair). Der Platzhalter bleibt für **jede** Sitzhöhe auf dem Boden und `targetPosition` bei lokal 0 — die Sitzhöhe geht in die beiden anderen Children: dein eigener Sitz mit einem **festen Collider** (ein Mesh Collider oder eine Nicht-Trigger-Box am Sitzmodell) verschiebt `colliderPosition` nach oben auf die Sitzfläche, weil der magnetische Sog eines Treffers auf dem festen Sitz von diesem Sitz blockiert wird und der Strahl den Zeigerbereich vor dem Polster treffen muss; ein Sitz **höher als 0,46 m** (Barhocker, eine hohe Kiste) verschiebt `colliderPosition` ebenfalls auf die Sitzfläche und `defaultCursor` um *Sitzhöhe − 0,46 m* nach oben, weil RAUM die Markierung selbst um 0,46 m anhebt und sie in einem höheren Polster versinken würde (ein nach oben verschobener Cursor an einem normalen Stuhl schwebt darüber). Beispiel: Sitzfläche 0,55 m → `colliderPosition` y 0.55, `defaultCursor` y 0.10 (Markierung 1 cm über dem Polster), `targetPosition` 0. Hebe nie den Platzhalter eines Sitzes an, um die Markierung hochzubekommen: Landepunkt und Gizmo folgen ihm. |
| **Standpunkt** — genau hier stehend landen, in eine feste Richtung blickend (vor einem Bildschirm, an einem Ablauf, ein Aussichtspunkt) | Platzhalter auf dem Boden, Adjust To Seated aus; nichts zu verschieben. |
| **Teleporter in der Szene** — hier auf ein Pad zeigen, woanders ankommen (eine Galerie hinauf, über eine Lücke, in einen geschlossenen Raum) | Platzhalter auf dem Boden am Pad; verschiebe und drehe **nur** `targetPosition` zum Ankunftspunkt, dort auf den Boden — `colliderPosition` und `defaultCursor` bleiben am Pad (lokal 0), dort zeigen die Leute hin und sehen die Markierung. Adjust To Seated aus. Das Gizmo zeichnet eine Linie vom Pad zum Ankunftspunkt. |

Sitzplätze sind Teleport Destinations mit Adjust To Seated, keine Snap Drop Zones: Snap Drop Zones nehmen nur Gegenstände auf, nicht Personen.
**Red Flag: Snap Drop Zone ohne Haltezweck.** Eine Zone steht nur dort, wo ein Gegenstand nach dem Loslassen an einer sichtbaren Aufnahme in definierter Pose bleiben soll (Magazin im Schacht, Schlüssel im Schloss, Teil auf dem Sockel). Eine freie Bodenfläche fängt eine Person nie ein, weder bei Ankunft noch bei Rückkehr, Tribüne oder Reiseziel; für Start- und Rückgabeorte genügen Spawner und Reset. Zonen als Kreuzprodukt aus Objektarten mal Ziele sind ein Zeichen, dass die Frage nach dem Zweck fehlt; die Zahl der Zonen wird begründet. Ob eine Zone in einem platzierten Modell im aktuellen Host lädt, ist ungeklärt (Hosttest steht aus).
