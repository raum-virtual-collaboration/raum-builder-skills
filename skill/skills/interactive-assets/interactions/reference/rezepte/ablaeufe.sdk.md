# Rezepte: Abläufe und Freischaltungen

- **Wofür:** Sieben fertige Verdrahtungen für Abläufe mit Reihenfolge, Zeit, Fortschritt und Freischaltung: Bediener-Ablauf mit Ergebnistabelle, Teile einsetzen und Durchgang freigeben, Reihenfolge-Schritte mit Fehlerzählung, Sortieren mit Rückmeldung, Bereitschaftsprüfung, Fortschrittsbalken, Schlüssel-Tür.
- **Wer liest das:** Creator, die mit dem Creator SDK einen mehrstufigen Ablauf mit Freischaltung bauen und die Verdrahtung Schritt für Schritt übernehmen wollen.
- **README-Stand:** f3e1d7260 (API-Level 8), ursprüngliche Quelle README (seit f3e1d7260 nicht mehr dort, diese Datei ist maßgeblich) §7.1 `recipe-training-station` (mit Inline-Variante `recipe-training-per-person`), §7.5 `recipe-puzzle-run`, §7.13 `recipe-escape-room`, §7.19 `recipe-sorting`, §7.25 `recipe-ready-check`, §7.26 `recipe-progress-bar`, §7.29 `recipe-key-door`

Für alle Rezepte gilt: Event-Gate-Inputs folgen ihren Quellen, ein Hold Action misst die Zeit, Ergebnisse bleiben im Record Store. Geteilte Ergebnisse kommen aus synchronisierten Komponenten, Step-Aufrufe nur aus On Clicked (README `#rules`, R4), und eine Reset Area (README `#reset-area`) auf dem Stations-Root stellt alles zurück. Die Ziele der Rezepte stehen in der Zieltabelle [Ich will …](../absicht-zu-baustein.sdk.md#i-want-to).

<a id="training-station"></a>

## Bediener-Ablauf mit Zeitschritt und Ergebnistabelle

*Ziel:* Eine Person (der Operator) führt eine Übung mit Zeitschritt durch — drei Teile setzen, 5 s am Zielpunkt halten, abschließen —, während andere zusehen. Die letzten Versuche stehen auf einem Schild. Eine Station, wiederholte Versuche: Fünf Versuche sind fünf Zeilen, nicht fünf Kopien der Station.

*Warum diese Teile:* Player Badge als *Required Badge*: Nur die Aufrufe des Operators zählen, also ist `Complete()` vom Gate sicher. Hold Action: "5 s am Punkt" ist ein gemessenes Halten. Record Table: fünf Versuche sind fünf Zeilen. Keep-Einstellungen: Ergebnisse und Operator überleben den Reset.

1. **Stations-Root** mit einer Reset Area (README `#reset-area`), *Ordered Reset*, *Keep Record Stores* und *Keep Player Badges* an. Darunter: der Start-Button, die Event Gates von Schritt 4 und 6 (damit der Reset sie hält), das Hold Action von Schritt 5 (damit der Reset es auf Waiting zurücksetzt — sonst bleibt es nach dem ersten Versuch auf Done), der Aufgeben-Button von Schritt 8 und ein Objekt `Work` mit allem, was der Operator benutzt — die Teile (Grabbable Spawners (README `#grabbable-spawner`)), ihre Snap Drop Zones (README `#snap-drop-zone`) unter einer Snap Zone Group (README `#snap-zone-group`), das Werkzeug (Grabbable Spawner, *Enable Use* an, eine Tag Component `drill`), eine Arbeitsbereich-Snap-Drop-Zone (*Snap Enabled* aus, *Report While Snap Off* an, *Allowed Tags* `drill`) und die Buttons des Operators.
2. **Vom Reset gehalten** (ebenfalls unter dem Stations-Root): ein Player Badge (README `#player-badge`) `operator` (*Max Holders* 1) und ein Record Store (README `#record-store`) mit *Required Badge* = `operator`, dazu eine Record Table (README `#record-table`) auf einem Schild. Die beiden Keep-Einstellungen lassen Records und Operator in Ruhe; sie müssen nicht außerhalb der Station liegen.
3. **Start:** Ein Start-Button (Button mode) → On Clicked: Badge `GiveToMe()`; Badge On Local Gained → Store `Begin()`; Store On Attempt Started → die Reset Area der Station `ResetAll()` (mit *Ordered Reset* sind die Teile zurück und die Gates zur Ruhe gekommen, bevor jemand wieder greifen kann, etwa 1 s); Store On Begin Denied → Badge `TakeFromMe()`.
4. **Nur der Operator bedient, alle sehen es:** Ein Interaction Scope (README `#interaction-scope`) auf `Work` (nicht über dem Start-Button — vor dem Start hält niemand das Badge), *Badges* = `operator`, *Usable For* Holders, eine Bedingung *Event Gate Satisfied* → ein Gate `AttemptOpen`, dessen einziger Input die Source Record Store *An attempt is running* hat (Sources (README `#event-gate-sources`)).
5. **Zeitschritt:** Ein Hold Action (README `#hold-action`), *Source* Tool = das Werkzeug `drill`, *Work Zone* = die Arbeitsbereich-Zone, *Required Seconds* 5, *When Interrupted* Keep Progress. On Completed → Store `MarkOnce("drilled")`; On Remaining Changed → ein Timer Display (README `#timer-display`) mit leerem *Timer* → `SetSeconds` für den Countdown, den alle sehen.
6. **Abschluss:** Ein Event Gate (README `#event-gate`) `Done`, *All Of*, Input 0 mit der Source Snap Zone Group *All zones occupied*, Input 1 vom Hold Action gesetzt: On Done → `SetInputOn(1)`, On Not Done → `SetInputOff(1)`. Gate On Satisfied → Store `Complete()` (das Required Badge macht diesen State-Event sicher: Nur der Aufruf des Operators zählt). Store On Attempt Completed → Badge `TakeFromEveryone()`, damit die nächste Person starten kann.
7. **Ergebnisse:** Die Record Table mit den Spalten *Attempt*, *Duration*, *Mark Time* `drilled`, *Status*; *Newest First*, *Max Rows* 5 → On Text Changed → `text` des TextMeshPro auf dem Schild.
8. **Operator inaktiv:** Ein Aufgeben-Button außerhalb von `Work` (damit andere ihn benutzen können, wenn der Operator weggegangen ist), zum Bestätigen gehalten (→ [Rezept `hold-to-confirm`](steuerung.sdk.md#hold-to-confirm), Hold Action *Networked* an) → On Completed: Store `Abort()` und Badge `TakeFromEveryone()` — die Station ist für die nächste Person frei.

Mehrere gleiche Stationen: Baue das einmal und mache daraus ein eigenes Prefab ([Prefabs](../../../../locations/setup/reference/combining-blocks.sdk.md#prefabs), §3.6).

<a id="training-per-person"></a>**Variante: mehrere Lernende gleichzeitig, jede Person für sich.** Dieselbe Station, aber jede lernende Person hat ihren eigenen Versuch und ihr eigenes Panel (Record Store *Concurrent Attempts* One Per Person, README `#record-store-per-person`, §4.25); es gibt kein Operator-Badge.

1. **Buttons *Networked* aus** (Start, Next, Done, Give up und die Buttons "+" / "−"): Ein Druck wirkt für die Person, die gedrückt hat, nur auf ihrem Gerät. Selectors für den eigenen Zustand jeder Person — `Step`, `Case` und jede Punktzahl — ebenfalls *Networked* aus, *Save With Session* aus. Punktzahlen in der Form "+" / "−": ein Selector mit N Optionen, ein "+"-Button → `SelectNext()`, ein "−"-Button → `SelectPrevious()`, On Selection Changed (int) → ein Value Display (README `#value-display`) `SetNumber` (ein Synced Value funktioniert nur mit *Networked* aus; mit *Networked* an teilen ihn alle).
2. **Start** → Store `Begin()`. Store On Local Attempt Started → `Step.Select(1)` und die Punktzahl-Selectors `Select(0)`.
3. **Next** → Store `MarkOnce("kopf")` + `Step.SelectNext()`. **Done** → Store `RecordValue(Case)`, `RecordValue(score …)` für jeden Selector, dann `Complete()` — die Aufrufe eines Drucks werden zusammen gesendet (jeder wird für sich geprüft; On Change Denied an einen Hinweis hängen). Store On Local Attempt Completed → `Step.Select(<result step>)`; On Local Attempt Aborted → `Step.Select(0)`. **Give up** → `Abort()` (beendet nur den Versuch dieser Person).
4. **Next / Done nur im eigenen Versuch:** Ein Interaction Scope (README `#interaction-scope`) auf den Buttons mit einer Bedingung *Event Gate Satisfied* → ein Event Gate (README `#event-gate`), dessen einziger Input die Source Record Store *This person's attempt is running* hat, und *Reach* der Bedingung This Person (das Gate gilt absichtlich je Person).
5. **Ergebnisse:** Eine Record Table (README `#record-table`) *Rows* Mine für jede lernende Person (Max Rows zählt ihre Zeilen); für den Trainer eine zweite Tabelle mit *Rows* All und *Person* Names unter einer Role Visibility (README `#role-visibility`). Der Button **Abort all** des Trainers (*Networked* an) → Store `AbortAll()`.
6. **Zeitlimit:** Ein Synced Timer On Completed → Store `AbortAll()` (nicht `Complete()`: Auf Geräten ohne Versuch würde das nur On Change Denied erzeugen). Der Check-Tab meldet es als Info. Ein abgebrochener Versuch bekommt keine berechnete Punktzahl; für eine Punktzahl beim Zeitablauf nimm stattdessen `CompleteAll()` (App ab API-Level 6, README `#app-version`; siehe die Stolpersteine in README `#record-store-pitfalls`, *One Per Person: a time limit …*).

Berechnete Punktzahlen gehören nicht zu diesem Rezept — siehe *Computed* im Record Store (README `#record-store`) und → [Rezept `quiz-teams`](quiz-und-abfragen.sdk.md#quiz-teams) für eine Variante mit Wertung.

<a id="puzzle-run"></a>

## Durchgang: Teile sammeln, einsetzen, das Tor öffnet sich

*Ziel:* Teile liegen in der Location verteilt. Sind sie in ihren Slots platziert, öffnet sich ein Tor und ein verborgener Raum erscheint. Die Zeit läuft mit, die besten Durchgänge werden aufgelistet, und ein Reset bereitet den nächsten Durchgang vor.

*Warum diese Teile:* Snap Zone Group: "alle platziert" ist ein Zustand. *Fire Once* Gate + *Ordered Reset*: Das Tor öffnet sich einmal je Durchgang, nicht während des Resets. Record Store: Zeit und beste Durchgänge je Versuch. `Mark` aus On Wrong Object Released: einmal, auf dem Gerät der haltenden Person.

1. **Stations-Root** mit einer Reset Area (README `#reset-area`), *Ordered Reset* und *Keep Record Stores* an; ein Record Store (README `#record-store`) (*Save With Session* an, *Max Records* 20) und eine Record Table (README `#record-table`).
2. **Teile und Slots:** Ein Grabbable Spawner (README `#grabbable-spawner`) je Teil mit dem Modell als Kindobjekt und einer Tag Component (`gem-red`, `gem-blue` …) darauf; eine Spawner_SnapDropZone (README `#snap-drop-zone`) je Slot mit *Allowed Tags* = das Tag dieses Teils und *Lock Snapped Object* an — Boxen nicht größer als der Slot und nie überlappend (`snap-zones-overlap`) — alle unter einer Snap Zone Group (README `#snap-zone-group`).
3. **Das Tor:** Ein Interactive Hinge (README `#interactive-hinge`) (*Operated By* Button, kein Open/Close Button — der Befund `hinge-no-button` ist hier gewollt) oder ein Synced Mover (README `#synced-mover`). Ein Event Gate (README `#event-gate`) `Solved`, *All Of*, *Fire Once*, Input 0 mit der Source Snap Zone Group *All zones occupied* → On Satisfied: Hinge `Open()`, Store `Complete()` und die Enthüllung aus → [Rezept `once-only-reveal`](steuerung.sdk.md#once-only-reveal) für den verborgenen Raum.
4. **Ein Durchgang:** Ein Start-Button → On Clicked: Store `Begin()`; Store On Attempt Started → die Reset Area `ResetAll()` (die Teile fliegen zurück zu ihren Spawnern, die Slots geben frei, das Gate wird gelöscht und wartet, bis die Slots leer sind — beruhigt nach *Settle Seconds*) und ein Synced Timer (Stopwatch) `Restart()`; Store On Attempt Completed → Timer `Pause()`. Ein Timer Display (README `#timer-display`) zeigt die laufende Zeit, die Record Table (*Attempt*, *Duration*, *Mark Count* `wrong`, *Status*; *Fastest First*, *Completed Only*) die besten Durchgänge.
5. **Falscher Slot:** On Wrong Object Released jeder Zone → Store `Mark("wrong")` (das Gerät der haltenden Person, einmal je Fehler).

*Stolpersteine:* Teile haben keine Physik — ein Teil, das in der Luft losgelassen wird, bleibt dort (gib dem Durchgang einen Button "Teile zurück" → die Reset Area, oder `ResetPosition()` je Spawner). Ohne *Ordered Reset* kann das Fire-Once-Gate während des Resets feuern, solange ein Teil noch in seinem Slot liegt. Mehrere Durchgänge gleichzeitig brauchen je Gruppe eine Station ([Prefabs](../../../../locations/setup/reference/combining-blocks.sdk.md#prefabs), §3.6). In einer festen Reihenfolge: Ersetze die Snap Zone Group durch eine Step Sequence (README `#step-sequence`) mit den Zonen als Sources.

<a id="escape-room"></a>

## Schritte in fester Reihenfolge mit Fehlerzählung und Zeit

*Ziel:* Drei Objekte müssen in dieser Reihenfolge gelöst werden. Eine falsche Reihenfolge wird gezählt, die Zeit läuft ab dem Start-Button, und am Ende öffnet sich ein Zielobjekt. Der Versuch mit Zeit und Fehlerzahl wird aufgelistet.

*Warum diese Teile:* Step Sequence: Die Reihenfolge ist die Bedingung, und falsche Schritte werden gezählt. `Errors.Increment()` aus On Wrong Step: Synced-Aufrufe aus diesem Moment laufen einmal. *Record At Complete*: Zeit und Fehler landen im Versuch. *Fire Once*: Das Zielobjekt öffnet sich einmal.

1. **Records und Zeit:** Ein Record Store (README `#record-store`), ein Synced Timer (README `#synced-timer`) `Clock` (Stopwatch) und ein Synced Value (README `#synced-value`) `Errors` (Start 0). Der Store listet `Errors` unter *Record At Complete*.
2. **Start:** Ein Start-Button → On Clicked: Store `Begin()` **und** `Clock` `Restart()`. Der Versuch ist offen, bevor ihn etwas abschließen kann.
3. **Die Sequenz:** Eine Step Sequence (README `#step-sequence`) mit drei Schritten, jeder mit einer Source — Schritt 0 der Interactive Hinge (README `#interactive-hinge`) von Objekt A, State *Open*; Schritt 1 der Synced Selector (README `#synced-selector`) von Objekt B, State *Option is selected*, die richtige Option; Schritt 2 die Snap Drop Zone (README `#snap-drop-zone`) von Objekt C, State *Occupied*. *On Wrong Step* Count Only, *Fire Once* an. Halte sie und ihre Sources immer aktiv, außerhalb geschalteter Bereiche.
4. **Fehler:** On Wrong Step → `Errors` `Increment()` (ein Moment: läuft einmal für alle, egal wer den falschen Schritt getan hat).
5. **Das Ende:** On Completed → der Interactive Hinge des Zielobjekts `Open()`, `Clock` `Pause()`, Store `Complete()`. Mit *Fire Once* feuert es einmal, im Moment der Lösung — nicht noch einmal für Leute, die später dazukommen.
6. **Von vorn:** Eine Reset Area (README `#reset-area`) mit *Ordered Reset* über dem Raum (die Step Sequence darunter, *Keep Record Stores* an, damit die Records bleiben): Objekt A, B, C und die Sequenz gehen gemeinsam zurück auf den Anfang.

*Stolpersteine:* Der Versuch muss offen sein, bevor die Sequenz abschließen kann (`Begin()` vom Start-Button, Schritt 2) — sonst hat `Complete()` nichts abzuschließen. Lege die Sequenz **unter** die Reset Area mit *Ordered Reset*, sonst können zurückgehende Teile als falsche Schritte zählen (README `#step-sequence-pitfalls`, Abschnitt 4.37). Bis zum Abschluss setzt ein wieder geschlossenes Objekt A, nachdem es geöffnet war, die Sequenz auf Schritt 0 zurück (*Regression*); mit *Fire Once* bleibt sie nach dem Abschluss gelöst.

*Variante: mit Rückmeldung und Punktzahl.* Füge ein Feedback (README `#feedback`) am Zielobjekt (sichtbare Geometrie) und eines am Eingang des Raums hinzu. Step Sequence On Wrong Step → das Feedback am Eingang `PlayFail()` (ein Moment: alle Anwesenden hören es einmal); On Completed (*Fire Once*) → das Feedback am Zielobjekt `PlaySuccess()`. Der Platz von Objekt C: seine Snap Drop Zone (README `#snap-drop-zone`) mit *Allowed Tags* = `key` und **Accept Wrong Parts** an — ein falsches Teil rastet ein, zählt aber nicht als *Occupied* (der Schritt bleibt offen); ihr On Snapped Wrong → ein Feedback `PlayFail()` an der Zone (ein State-Event: nur Feedback, Set-Aufrufe — nie `Errors` `Increment()`). Die Punktzahl: am Record Store *Computed At Complete* Key `score`, Expression `max(0, 1000 - Errors * 50 - round(duration))` (`Errors` ist der *Record At Complete*-Key von Schritt 1); eine Record Table (README `#record-table`), sortiert Highest Value First, *Sort Key* `score`, *Completed Only*, Spalten Place, Duration, Value `Errors`, Value `score`.

*Variante: lokale Starttaste, gemeinsamer Ablauf.* Schalte *Networked* am Interactive Button **aus** und am Synced Selector sowie am Synced Timer **ein**. Verbinde On Clicked mit Select (fester Zielschritt) und mit StartTimer. Weichen die gespeicherten Netzwerkoptionen vom Erzeugungsskript ab, entstehen getrennte Abläufe je Client; deshalb die Optionen nach dem Speichern an den Komponenten selbst lesen, die Szene neu laden und Start und Zurücksetzen auf beiden Clients vergleichen.

<a id="sorting"></a>

## Sortieraufgabe mit Rückmeldung richtig / falsch

*Ziel:* Runde und eckige Teile gehören auf ihre Ablagen. Jedes Teil passt auf jede Ablage, aber die Ablage zeigt, ob es richtig ist, alle sehen es, und ein Licht geht an, wenn alle Teile richtig liegen.

*Warum diese Teile:* *Accept Wrong Parts*: Ein falsches Teil rastet ein und wird gemeldet, statt zu schweben. Feedback an der Ablage: Das geteilte On Snapped spielt es auf jedem Gerät ab. Snap Zone Group: Sie zählt nur richtige Teile.

1. **Teile:** Ein Grabbable Spawner (README `#grabbable-spawner`) je Teil, mit einer Tag Component auf seinem Collider: `round` oder `square`.
2. **Plätze:** Eine Snap Drop Zone (README `#snap-drop-zone`) je Ablage, *Allowed Tags* = `round` (oder `square`), **Accept Wrong Parts** an.
3. **Rückmeldung:** Ein Feedback (README `#feedback`) auf der **sichtbaren Geometrie** jeder Ablage (nicht auf der Zone: Ihr Umriss wird ausgeblendet, solange ein Teil drin ist). Zone On Snapped → dieses Feedback `PlaySuccess()`; On Snapped Wrong → `PlayFail()`.
4. **Lampen:** Je Ablage eine grüne und eine rote Lampe (Asset Toggle State `Show()` / `Hide()`, oder `SetActive` eines Objekts). On Snapped → grün an; On Snapped Wrong → rot an; On Unsnapped → beide aus.
5. **Alles richtig:** Eine Snap Zone Group (README `#snap-zone-group`) über den Zonen; On All Occupied → das "fertig"-Licht. Sie zählt nur richtige Teile.
6. **Irgendein Fehler:** Ein Event Gate (README `#event-gate`) (*Any Of*) mit einem Input je Zone, Source *Holds a wrong part* → ein Schild "etwas stimmt nicht".
7. **Nochmal:** Eine Reset Area (README `#reset-area`) über der Station. Der Reset selbst spielt keine Rückmeldung ab.

*Variante "ablehnen":* *Accept Wrong Parts* aus. Ein falsches Teil rastet nicht ein; On Wrong Object Released → `PlayFail()` gibt der Person, die es losgelassen hat, den Summer (nur ihr), und das Teil schwebt dort, wo es losgelassen wurde.

*Stolpersteine:* Wer dazukommt, während ein falsches Teil liegt, sieht die rote Lampe, hört aber keinen Summer (Feedback wird nie wiederholt). Sperren: Ein falsches Teil wird nie gesperrt.

<a id="ready-check"></a>

## Sind alle bereit?

*Ziel:* Jeder Spieler drückt "Ready". Ein Schild zeigt "3 of 5 ready", und wenn alle bereit sind, öffnet sich die Tür, der Countdown startet und ein Gong ertönt — einmal.

*Warum diese Teile:* Bereitschaft ist ein Wert je Person, den alle aufaddiert sehen müssen — ein Group Value (README `#group-value`) mit *Everyone Present*; "alle" ist seine geteilte Source *Everyone counted at the threshold*.

1. **Spieler:** Ein Player Badge (README `#player-badge`) `player` (*Max Holders* 0) und ein Join-Button (*Networked* an) → `player` `GiveToMe()` — so wird nicht auf Zuschauer gewartet.
2. **Die Bereitschaft:** Ein Group Value `Ready` — Start Value 0, Min 0, Max 1, *Integer* an, *Badge* `player`, *Who Counts* Everyone Present, *Count Threshold* 1.
3. **Die Buttons** (*Networked* an): Ready → On Clicked: `Ready` `SetMine(1)`; Not ready → `Ready` `SetMine(0)`.
4. **Das Schild:** Ein Value Display (README `#value-display`) (Suffix ` of`) ← `Ready` On Count At Threshold Changed → `SetNumber`, und daneben ein zweites (Suffix ` ready`) ← On Count Changed → `SetNumber`: "3 of" "5 ready".
5. **Los:** Ein Event Gate (README `#event-gate`) `AllReady` mit einem Input, Source `Ready`, State *Everyone counted at the threshold*; **Fire Once** an. On Satisfied → der Interactive Hinge (README `#interactive-hinge`) der Tür `Open()`, der Synced Timer (README `#synced-timer`) `StartTimer()` und ein Feedback (README `#feedback`) `PlaySuccess()` an der Tür. Fire Once ist hier richtig: Tür und Timer haben ihren eigenen geteilten Zustand, also sehen späte Joiner sie offen und laufend, ohne das Event.
6. **Nochmal:** Eine Reset Area (README `#reset-area`) mit *Ordered Reset* und *Keep Player Badges* über dem Gate, `Ready`, der Tür und dem Timer; ein Reset-Button → `ResetAll()`. Die Werte gehen zurück auf 0, und das Fire-Once-Gate feuert erst wieder, wenn alle neu "Ready" gedrückt haben.

*Stolpersteine:* *Everyone Present* heißt alle in der Session (mit dem *Badge*: alle Holder), nicht alle nahe der Station — wer nach dem Start Join drückt, zählt als nicht bereit, aber das Fire-Once-Gate hat schon gefeuert. Wer geht, fällt heraus, der Rest kann also ohne ihn "all ready" sein. Ist niemand gezählt, bleibt das Gate aus. Der Ready-Button darf `SetMine` aufrufen, nie `AddMine` aus einem State-Event (README `#group-value-pitfalls`, Abschnitt 4.38).

<a id="progress-bar"></a>

## Fortschrittsbalken für eine Station

*Ziel:* Eine Montagestation mit vier Teilen zum Einsetzen und danach drei Prüfungen in fester Reihenfolge zeigt allen einen Balken und eine Prozentzahl. Bei 50 % und bei 100 % ertönt ein Gong, und bei 100 % leuchtet "fertig" auf.

*Warum diese Teile:* Die Value Formula (README `#value-formula`) addiert den Fortschritt zweier verschiedener Teile — *Occupied zones* der Snap Zone Group (README `#snap-zone-group`) und *Current step* der Step Sequence (README `#step-sequence`) — und bleibt auf jedem Gerät gleich, weil beide geteilt sind.

1. **Die Teile:** Vier Snap Drop Zones (README `#snap-drop-zone`) unter einer Snap Zone Group `Parts`.
2. **Die Prüfungen:** Eine Step Sequence `Checks` mit drei Schritten, jeder mit *Source* = *On* seines Toggle-Buttons (README `#step-sequence`, Abschnitt 4.37). Sources halten die Reihenfolge (ein zu früh erledigter Schritt ist ein falscher Schritt); `SetStepDone(i)` von einem Button prüft die Reihenfolge nicht.
3. **Der Fortschritt:** Eine Value Formula `Progress` auf dem Stations-Root, Mode Continuous, Expression `(parts + checks) / 7 * 100`; Rows `parts` ← `Parts` · Occupied zones, `checks` ← `Checks` · Current step; Round Digits 0, Format `0`, Suffix ` %`.
4. **Der Balken:** `Progress` On Value Changed → ein Animator Set Float (README `#helper-components`) `SetValue` (*Dynamic float*), dessen Parameter die Füllung des Balkens steuert. Der Wert kommt als 0…100 an: Nimm einen 1D-Blend-Tree auf diesem Parameter mit den Schwellen 0 (leer) und 100 (voll). Ein *Motion Time*-Clip oder ein UI-Image `fillAmount` braucht 0…1 — gib ihm eine zweite Formel `(parts + checks) / 7`. On Text Changed → der Prozenttext.
5. **Meilensteine:** Zwei Event Gates (README `#event-gate`) mit je einem Input, Source `Progress`, State *Formula value is at least*, Limit 50 und Limit 100, *Fire Once* an. On Satisfied → ein Feedback (README `#feedback`) `PlaySuccess()` an der Station. Das "fertig"-Licht braucht ein drittes Gate (Limit 100, *Fire Once* **aus**): On Satisfied → `SetActive(true)`, On Unsatisfied → `SetActive(false)`. Ein Fire-Once-Gate feuert nie On Unsatisfied, und wer später dazukommt, erbt "schon gefeuert" ohne das Event; ein Licht daran bliebe nach dem Entfernen eines Teils an und bliebe für Joiner aus.
6. **Nochmal:** Eine Reset Area (README `#reset-area`) mit *Ordered Reset* über der Station, die Gates und die Sequenz darunter — der Reset scharft die Fire-Once-Gates (die Gongs) neu.

*Varianten:* **Gewichtete Teile** — `parts / 4 * 60 + checks / 3 * 40`. **Restzeit als zweiter Balken** — eine Formel `remaining / 120` auf *Remaining s* eines Countdown-Synced-Timers, Round Digits 2 (ein Timer ändert sich jeden Frame: `formula-timer-unrounded` bei mehr Stellen). **Je Person** — Fortschritt, der sich je Person unterscheidet, gehört in einen Group Value (`SetMine`), siehe [Anwendungsfälle `group-value`](../anwendungsfaelle.sdk.md#group-value-use-cases), Abschnitt 4.38.

*Stolpersteine:* Round Digits legt fest, wie oft die Events feuern — behalte 0 für eine Prozentzahl. Ein herausgenommenes Teil senkt den Balken; mit Fire Once wiederholt sich der Meilenstein-Gong bis zum Reset nicht. Lege die Formel und die Gates auf ein Objekt, das von Anfang an aktiv ist (`formula-inactive-at-start`).

<a id="key-door"></a>

## Tür, die ein Schlüssel öffnet, beim Herausziehen wieder verriegelt, mit Ausgang von innen

*Ziel:* Ein greifbarer Schlüssel rastet in ein Schloss neben einer Tür; solange er dort steckt, ist die Tür für alle offen. Wird der Schlüssel herausgenommen, ist die Tür wieder verriegelt. Wer drinnen ist, kommt immer über einen Button an der Innenwand hinaus.

*Warum diese Teile:* Eine Snap Drop Zone (README `#snap-drop-zone`) mit *Allowed Tags* nimmt nur den Schlüssel, und ihr *Occupied*-Zustand ist geteilt. Ein Event Gate (README `#event-gate`) folgt ihr, und die zwei State-Events des Gates steuern die Tür nur mit Set-Aufrufen. Ein Hinge mit *Locked* an lässt sich nicht von Hand bewegen, aber `Open()` und `Close()` aus Events funktionieren weiter (README `#interactive-hinge`, Abschnitt 4.2), der Button innen braucht also keinen Schlüssel.

**Teile**
- `Key`: ein Grabbable Spawner (README `#grabbable-spawner`) mit dem Schlüsselmodell als Kindobjekt und einer Tag Component `roomkey` auf dem Modell (*Tag Children* an).
- `Lock`: eine Spawner_SnapDropZone neben der Tür, *Allowed Tags* `roomkey`, *Size* nicht größer als der Slot, **Lock Snapped Object aus** (der Schlüssel muss von Hand wieder heraus), der Pfeil entlang der Richtung, in die der Schlüssel gesteckt wird. Wo der Schlüssel auf dem Pfeil landet und was ein eingerastetes Teil berühren muss: README `#snap-drop-zone`, Abschnitt 6.1.
- `KeyInLock`: Event Gate, *All Of*, ein Input: Source `Lock`, State *Occupied*; *Fire Once* aus.
- `Door`: Interactive Hinge, *Locked* an, *Save With Session* aus (eine gespeicherte offene Tür stünde mit leerem Schloss offen; Snap Zones werden nie gespeichert).
- `ExitButton`: Interactive Button, Button mode, *Networked* an, an der Innenwand.
- `RelockTimer`: Synced Timer, Countdown 10, *Auto Start* aus, *Save With Session* aus.
- `RelockGate`: Event Gate, *All Of*, *Fire Once* aus, zwei Inputs: Source `RelockTimer` State *Completed*; Source `Lock` State *Occupied* mit **Invert** an.

**Verdrahtung**

| Event | Aufruf |
|---|---|
| `KeyInLock` On Satisfied | `Door.Open()` |
| `KeyInLock` On Unsatisfied | `Door.Close()` |
| `ExitButton` On Clicked | `Door.Open()`, `RelockTimer.Restart()` |
| `RelockGate` On Satisfied | `Door.Close()` |

`Open()` und `Close()` sind Set-Aufrufe: sicher aus den State-Events der Gates, die für späte Joiner erneut laufen. `Restart()` ist ein Step-Aufruf und gehört in On Clicked. Das Relock-Gate schließt die Tür zehn Sekunden nach einem Ausgang, aber nur, wenn der Schlüssel nicht im Schloss steckt; steckt er, bleibt die Tür offen, wie der Schlüssel es sagt.

**Was jede Person sieht**

| Wer | Sieht |
|---|---|
| Alle | den Schlüssel einrasten und die Tür aufschwingen, den Schlüssel herauskommen und die Tür schließen; durch eine offene Tür kann jeder gehen |
| Jemand drinnen | der Button öffnet die Tür für alle; zehn Sekunden später schließt sie sich von selbst, wenn der Schlüssel draußen ist |
| Wer dazukommt oder zurückkommt | die Tür, wie sie jetzt ist (der Winkel und die Verriegelung sind Raumzustand) |
| Der Host geht | nichts: Das Schloss, die Tür und beide Gates sind Raumzustand oder davon abgeleitet |
| Eine gespeicherte Session | die Tür startet geschlossen, der Schlüssel an seinem Spawner, das Schloss leer |

*Stolpersteine:* Die offene Tür ist für **alle** offen, nicht nur für die Person mit dem Schlüssel; wer sie von Hand öffnen darf, oder eine Tür, die für eine Person geschlossen ist, ist ein anderer Aufbau: [Welcher Baustein? (Zahl, Schlüssel, Poster, Begrüßung)](../absicht-zu-baustein.sdk.md#which-one-intents), Abschnitt 3.4. *Lock Snapped Object* an hält den Schlüssel, bis `SetLocked(false)`, `Unsnap()` oder eine Reset Area kommt, was "wieder verriegeln, wenn der Schlüssel herauskommt" aufhebt. Gib der Tür keinen Open/Close Button: *Locked* blockiert ihn. Eine Wand oder ein Türblatt mit Collider stoppt den Teleport-Pointer, ein Teleporter in der Szene nicht (README `#interactive-hinge-pitfalls`, Abschnitt 4.2); eine Tür macht ein Gespräch nur über eine Voice Zone *When Closed* privat. Setze den Ausgangs-Button dorthin, wo ihn alle drinnen erreichen: Mit dem Schlüssel draußen ist er der einzige Weg hinaus.
