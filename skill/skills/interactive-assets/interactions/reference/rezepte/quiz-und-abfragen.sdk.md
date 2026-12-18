# Rezepte: Quiz und Abfragen

- **Wofür:** Vier fertige Verdrahtungen für Fragen, Abstimmungen und Quiz mit Zeitlimit: gemeinsames Quiz, Umfrage mit Durchschnitt, Quiz je Person mit Teamwertung, Quiz mit Countdown je Frage.
- **Wer liest das:** Creator, die mit dem Creator SDK eine Station mit Fragen, Stimmen oder Punkten bauen und die Verdrahtung Schritt für Schritt übernehmen wollen.
- **README-Stand:** f3e1d7260 (API-Level 8), ursprüngliche Quelle README (seit f3e1d7260 nicht mehr dort, diese Datei ist maßgeblich) §7.4 `recipe-quiz`, §7.14 `recipe-poll`, §7.21 `recipe-quiz-teams`, §7.28 `recipe-timed-quiz`

Für alle Rezepte gilt: Geteilte Ergebnisse kommen aus synchronisierten Komponenten, Step-Aufrufe nur aus On Clicked (README `#rules`, R4), und eine Reset Area (README `#reset-area`) auf dem Stations-Root stellt alles zurück. Die Ziele der Rezepte stehen in der Zieltabelle [Ich will …](../absicht-zu-baustein.sdk.md#i-want-to).

<a id="quiz"></a>

## Quiz mit mehreren Fragen und einem Ergebnis

*Ziel:* Eine Gruppe beantwortet an einer Station gemeinsam Fragen, ein Panel je Frage mit Antwort-Buttons. Die Station zählt die richtigen Antworten, zeigt "bestanden" und listet die Versuche auf einem Schild.

*Warum diese Teile:* Ein vernetzter Synced Selector je Frage: Die Antwort der Gruppe ist geteilter Zustand, den spätere Joiner sehen. `MarkOnce`: landet einmal pro Versuch, auch aus einem State-Event. Event Gate *At Least*: "bestanden" ist eine Zahl richtiger Antworten.

1. **Stations-Root** mit einer Reset Area (README `#reset-area`), *Keep Record Stores* an. Darunter ein Record Store (README `#record-store`) (*Max Records* 10, *Save With Session* aus) und eine Record Table (README `#record-table`) auf einem Schild.
2. **Fragen als Schritte:** Ein Synced Selector (README `#synced-selector`) `Questions` mit einer Option je Frage und einer letzten Option `Result`, *Start Selection* 0. *Active When Selected* jeder Option = das Panel dieser Frage (oder das Ergebnis-Panel). Ein Weiter-Button (Button mode) → On Clicked: `SelectNext()`. Ein Zurück-Button → `SelectPrevious()`.
3. **Antworten:** Je Frage ein Synced Selector `Answer n` (*Start Selection* −1, *Press Again To Deselect* aus, *Networked* an) mit einer Option je Antwort und dem Button (Button mode) dieser Antwort in der Option. *Active When Selected* der Option = eine Markierung am Button, damit die gewählte Antwort für alle und für spätere Joiner sichtbar ist. On Selected der **richtigen** Option → Store `MarkOnce("q<n>")`. On Selected ist ein State-Event, aber `MarkOnce` landet pro Versuch einmal, egal wie viele Geräte es aufrufen. Wer die Antwort wechselt und zurückwechselt, erzeugt keine zweite Markierung.
4. **Ein Versuch:** Ein Start-Button → On Clicked: Store `Begin()` (abgelehnt, solange ein Versuch läuft; On Begin Denied an einen Hinweis hängen). Store On Attempt Started → die Reset Area `ResetAll()` (jeder Selector zurück auf seinen Start, der gehaltene Store bleibt). On Selected der Option `Result` → Store `Complete()` (ein Set-Aufruf: Der Aufruf des ersten Geräts beendet den Versuch, spätere Aufrufe finden keinen laufenden Versuch).
5. **Bestanden:** Ein Event Gate (README `#event-gate`) `Passed`, *At Least*, *Required Count* 3, ein Input je Frage mit der Source `Answer n` *Option is selected* und dem Index der richtigen Option (Sources (README `#event-gate-sources`)) → On Satisfied / On Unsatisfied → Asset Toggle State `Show()` / `Hide()` eines Schilds "Bestanden" auf dem Ergebnis-Panel.
6. **Ergebnisse:** Die Record Table mit den Spalten *Attempt*, *Mark Count* (Key leer, Header `Correct`), *Duration*, *Status*; *Newest First* → On Text Changed → `text` des TextMeshPro auf dem Schild.

*Stolpersteine:* Das ist ein gemeinsames Quiz: eine Antwort je Frage für die ganze Gruppe. Soll jede Person allein antworten, stelle die `Answer n`-Selectors auf *Networked* aus und zeige das Ergebnis lokal (das Gate unterscheidet sich dann je Person, was hier richtig ist). Lass den Record Store weg, seine Marks kämen von jedem Gerät.

<a id="poll"></a>

## Umfrage: jede Person vergibt eine Note, Durchschnitt und Beteiligung an der Wand

*Ziel:* Alle stimmen von 1 bis 5 ab. Die Wand zeigt den Durchschnitt und wie viele abgestimmt haben. Eine Stimme lässt sich zurückziehen, und der Host startet eine neue Umfrage.

*Warum diese Teile:* Group Value: eine Stimme je Person, alle sehen Durchschnitt und Beteiligung. `SetMine` aus einem vernetzten On Clicked: zählt nur für die Person, die gedrückt hat. Ein Gate *At least N people counted*: Der Durchschnitt ist *Start Value*, solange niemand abgestimmt hat.

1. **Die Stimmen:** Ein Group Value (README `#group-value`) `Poll` mit Min 1, Max 5, *Integer* an, *Who Counts* = Who Set A Value.
2. **Stimm-Buttons:** Fünf Interactive Buttons in Button mode mit *Networked* an. Ihr On Clicked → `Poll` `SetMine(1)` … `SetMine(5)`. Ein vernetzter Druck zählt für die Person, die gedrückt hat.
3. **Die Wand:** Ein Value Display (README `#value-display`) "Average 0.0" (Prefix `Average `, Format `0.0`, *Value* leer) ← `Poll` On Average Changed → `SetNumber`. Ein zweites Value Display "N votes" (Suffix ` votes`) ← On Count Changed → `SetNumber`.
4. **Noch keine Stimmen:** Ein Event Gate (README `#event-gate`) mit der Input-Source = `Poll`, State *At least N people counted*, People 1. On Satisfied zeigt den Durchschnitt, On Unsatisfied zeigt "no votes yet". Solange niemand abgestimmt hat, ist der Durchschnitt *Start Value*, kein echter Durchschnitt.
5. **Zurückziehen:** Ein Withdraw-Button → On Clicked → `Poll` `ResetMine()`: Diese Person wird nicht mehr gezählt.
6. **Neue Umfrage:** Ein Button nur für den Host unter einer Role Visibility (README `#role-visibility`) → On Clicked → `Poll` `ResetAll()`.

*Varianten:* **Nach der Abstimmung sperren** — ein Event Gate mit der Input-Source = `Poll`, State *This person's value is counted*. Die Stimm-Buttons liegen unter einem Interaction Scope (README `#interaction-scope`) mit der Bedingung *Event Gate Satisfied* (dieses Gate) und *Invert*. Der Withdraw-Button liegt außerhalb des Scopes. **Späte Abstimmer zählen weiter** — schalte *Keep When Left* an: Wer abstimmt und dann geht, bleibt im Ergebnis.

*Stolpersteine:* Von einem vernetzten Button stimmt nur die Person ab, die gedrückt hat (nicht jedes Gerät). Eine Stimme, die etwa eine Sekunde vor oder nach *New poll* gedrückt wird, geht verloren. Rufe `SetMine` / `ResetMine` aus On Clicked auf, nie `AddMine` aus einem geteilten State-Event (README `#group-value-pitfalls`, Abschnitt 4.38).

<a id="quiz-teams"></a>

## Quiz je Person mit Teamwertung und Rangliste

*Ziel:* Alle beantworten drei Fragen allein, drücken Done und sehen "2 of 3". Ein Board reiht die Teams Rot und Blau nach den richtigen Antworten ihrer Mitglieder, eine Top 5 zeigt die besten Spieler, und die Tabelle des Trainers listet jedes beendete Quiz.

*Warum diese Teile:* Die Antworten müssen sich je Person unterscheiden — Selectors mit *Networked* aus. Die Zahl muss das Team-Board erreichen — eine On-Call-Formel schreibt sie in einen Group Value (README `#group-value`) (*SetMine*), den ein Group Ranking (README `#group-ranking`) je Team addiert.

1. **Teams:** Zwei Player Badges (README `#player-badge`) `red` und `blue`, *Group* `team`, *Max Holders* 0. Join-Buttons wie in → [Rezept `team-race`](punkte-und-teams.sdk.md#team-race) Schritt 1. Eine Badge-*Group* ist ein Name für die ganze Session: Zwei Spiele, die beide `team` nutzen, teilen sich ihre Teams — gib jedem Spiel einen eigenen Gruppennamen.
2. **Der Store:** Ein Record Store (README `#record-store`) `Quiz`, *Concurrent Attempts* One Per Person, *Max Records* 40.
3. **Antworten je Person:** Je Frage ein Synced Selector (README `#synced-selector`) `A1`, `A2`, `A3` mit **Networked aus**, *Save With Session* aus, *Start Selection* −1, einer Option je Antwort mit dem Button (Button mode) dieser Antwort in der Option. *Active When Selected* der Option = eine Markierung am Button. Die Option-Buttons wählen nur auf dem Gerät der drückenden Person, also sieht jede Person ihre eigene Wahl.
4. **Die Zählung:** Ein Group Value (README `#group-value`) `Correct` — Min 0, Max 3, *Integer* an, *Who Counts* Who Set A Value, kein *Badge* (ein Badge der Gruppe `team` würde das andere Team leeren). Eine Value Formula (README `#value-formula`) `Score`, **Mode On Call**, Target = `Correct`, Round Digits 0. Expression `(a1 = 2) + (a2 = 0) + (a3 = 1)` (der Index jeder richtigen Antwort; eine unbeantwortete Frage ist −1 und zählt 0). Rows: `a1` ← `A1` · Selected index, `a2` ← `A2`, `a3` ← `A3`.
5. **Start und Done** (beide Buttons *Networked* aus): Start → On Clicked: `Quiz` `Begin()`. `Quiz` On Local Attempt Started → `A1` `Deselect()`, `A2` `Deselect()`, `A3` `Deselect()`. Done → On Clicked, in dieser Reihenfolge: `Score` `Evaluate()` (schreibt `Correct` dieser Person), `Quiz` `RecordValue(Correct)`, `Quiz` `Complete()`. Ein Wert, der im selben Event direkt nach `SetMine` gelesen wird, ist schon aktuell, der Record bekommt also die neue Zahl.
6. **Nur im eigenen Quiz antworten:** Die Antwort-Buttons und Done liegen unter einem Interaction Scope (README `#interaction-scope`) mit einer Bedingung *Event Gate Satisfied* → ein Event Gate (README `#event-gate`) `MyQuizOpen`, dessen einziger Input die Source `Quiz` *This person's attempt is running* hat. *Reach* der Bedingung: This Person. Start bleibt außerhalb des Scopes. Der Check-Tab warnt vor dem Gate (`event-gate-local-source`) — lass die Warnung stehen.
7. **Mein Ergebnis:** Ein Value Display (README `#value-display`) (Prefix `You: `, Suffix ` of 3`, *Value* leer) ← `Correct` On Mine Changed → `SetNumber`. Es läuft auf jedem Gerät für die eigene Person.
8. **Das Team-Board:** Ein Group Ranking (README `#group-ranking`) neben `Correct`: *Rows* Teams, *Teams* red (*Label* "Red") und blue (*Label* "Blue"), *Team Value* Sum, *Order* Best First, *No Rows Text* "No answers yet" → On Text Changed → ein TextMeshPro *text* (Dynamic string). Ein zweites Group Ranking mit *Rows* Persons, *Person* You Only, *Hide Zero*, *Max Rows* 5 für die besten Spieler.
9. **Der Trainer:** Eine Record Table (README `#record-table`) auf `Quiz` unter einer Role Visibility (README `#role-visibility`): *Rows* All, *Rounds* Current, *Person* Names, Spalten Person, Value `Correct` (Header `Correct`), Status. Ein Button des Trainers (*Networked* an) → `Correct` `ResetAll()` und `Quiz` `StartNewRound()` für die nächste Gruppe; die Tabelle beginnt dann leer.

*Varianten:* **Teams unterschiedlicher Größe** — *Team Value* Average, damit das größere Team nicht durch die Zahl gewinnt. **Punkte je Frage** — gewichte die Vergleiche: `(a1 = 2) * 10 + (a2 = 0) * 20 + (a3 = 1) * 10`, *Max* von `Correct` = die Gesamtsumme. **Ein Panel "Bestanden"** — ein Event Gate mit der Source `Correct` *This person's value at least*, Limit 2 → On Satisfied / On Unsatisfied → das eigene Panel der Person.

*Stolpersteine:* Die Antwort-Selectors **müssen** *Networked* aus sein — ein vernetzter Selector gibt allen dieselben Antworten. Halte auch Start und Done auf *Networked* aus, wie in → [Rezept `record-score`](punkte-und-teams.sdk.md#record-score): Jeder Druck läuft dann nur auf dem Gerät der drückenden Person. Rufe `Evaluate()` (mit einem Target) nie aus einem State-Event auf (README `#value-formula-pitfalls`, Abschnitt 4.41). Das Team-Board zählt das **letzte** Done jeder Person. Wer geht, nimmt seine Antworten aus seinem Team mit (README `#group-ranking-pitfalls`, Abschnitt 4.43).

<a id="timed-quiz"></a>

## Quiz mit Countdown je Frage und Punkten je Frage

*Ziel:* Drei Fragen nacheinander, je 20 Sekunden. Alle sehen dieselbe Frage und denselben Countdown, und das Quiz geht beim Zeitablauf von selbst weiter. Jede Person antwortet allein und punktet je Frage. Am Ende sieht jede Person "You: 20 of 30" und eine Rangliste der besten Spieler; ein Reset startet die nächste Gruppe.

*Warum diese Teile:* Die Frage auf dem Bildschirm und der Countdown sind geteilt, also ein vernetzter Synced Selector (README `#synced-selector`) `Phase` und ein Synced Timer (README `#synced-timer`) je Frage, verkettet über On Completed (ein Moment auf jedem Gerät: nur Set-Aufrufe, README `#rules`, R4). Die Antworten unterscheiden sich je Person: Selectors mit *Networked* aus. Bei jedem Zeitablauf bewertet jedes Gerät die Antwort der eigenen Person mit einer *On Call* Value Formula (README `#value-formula`), die in einen Group Value (README `#group-value`) schreibt (Brücke 2 in [Geltungsbereich](../../../../locations/setup/reference/combining-blocks.sdk.md#parts-reach), Abschnitt 3.8). → [Rezept `quiz-teams`](#quiz-teams) bewertet einmal bei Done, und → [Rezept `tournament-rounds`](punkte-und-teams.sdk.md#tournament-rounds) beendet einen Versuch beim Zeitablauf; dieses Rezept bewertet nach jeder Frage.

**Teile** (lege `Phase`, die Timer, die Formeln und `Points` auf ein Objekt, das aktiv bleibt, nicht in ein Panel)
- `Phase`: Synced Selector, *Networked* an, *Save With Session* aus, *Start Selection* 0, Optionen Start, Q1, Q2, Q3, Result. *Active When Selected* jeder Option ist ihr Panel.
- `T1`, `T2`, `T3`: Synced Timers, Countdown, *Duration* 20, *Auto Start* aus, *Save With Session* aus. Ein Timer Display (README `#timer-display`) in jedem Fragen-Panel zeigt die Zeit.
- `A1`, `A2`, `A3`: Synced Selectors, **Networked aus**, *Save With Session* aus, *Start Selection* −1, eine Option je Antwort. Die Antwort-Buttons (Button mode, **Networked aus**) sitzen in den Optionen, *Active When Selected* der Option ist eine Markierung an ihrem Button.
- `Points`: Group Value, Min 0, Max 30, *Integer* an, *Who Counts* Who Set A Value, kein *Badge*, *Keep When Left* aus, *Save With Session* aus.
- `F1`, `F2`, `F3`: Value Formulas, *Mode* On Call, *Target* `Points`, *Round Digits* 0, Expression `p + (an = cn) * pts`. Rows: `p` ← `Points` *This person's value*, `an` ← `A1` / `A2` / `A3` *Selected index*, `cn` eine Konstante (die Nummer der richtigen Antwort, ab 0 gezählt), `pts` eine Konstante (10). Eine unbeantwortete Frage ist −1 und punktet 0.
- Der Start-Button (Button mode, *Networked* an, *Allowed Roles* das Preset Presenter, README `#roles`), ein Value Display (README `#value-display`) `YouDisplay` (Prefix `You: `, Suffix ` of 30`, *Value* leer), ein Group Ranking (README `#group-ranking`) (*Rows* Persons, *Person* You Only, *Hide Zero* an, *Max Rows* 5) auf `Points` und die Panels mit ihren TextMeshPro-Texten.

**Verdrahtung**

| Event | Aufruf |
|---|---|
| Start-Button, On Clicked | `Phase.Select(1)`, `T1.StartTimer()` und `A1`, `A2`, `A3` `Deselect()` (eine Komponente mit *Networked* aus wird auf jedem Gerät für sich selbst aufgerufen, README `#networked-buttons`): Die Markierungen der letzten Gruppe verschwinden |
| `T1` On Completed | `F1.Evaluate()`, `Phase.Select(2)`, `T2.StartTimer()` |
| `T2` On Completed | `F2.Evaluate()`, `Phase.Select(3)`, `T3.StartTimer()` |
| `T3` On Completed | `F3.Evaluate()`, `Phase.Select(4)` |
| `Points` On Mine Changed (float) | `YouDisplay` `SetNumber` (*Dynamic float*); `YouDisplay` On Text Changed → TextMeshPro `text` (*Dynamic string*) |
| Group Ranking On Text Changed | das TextMeshPro `text` der Rangliste (*Dynamic string*) |
| Reset (ein Hold-Button des Trainers, → [Rezept `hold-to-confirm`](steuerung.sdk.md#hold-to-confirm)) On Completed | eine Reset Area über dem ganzen Quiz `ResetAll()`: `Phase` zurück auf Start, die Timer auf Ready, `Points` geleert |

**Was jede Person sieht**

| Wer | Sieht |
|---|---|
| Alle | dieselbe Frage und denselben Countdown, danach die Rangliste |
| Ein Spieler | eine Markierung nur an der eigenen Antwort; nach jedem Zeitablauf "You: n of 30" |
| Wer mitten im Quiz dazukommt | sofort die aktuelle Frage und den Countdown (geteilter Zustand); noch keine Antworten, die erste Punktzahl kommt mit dem nächsten Zeitablauf |
| Wer zurückkommt (gleiches Konto) | das Quiz, wie es steht; die Punkte zählen wieder (README `#group-value-multiplayer`); eine Frage, die in der Abwesenheit endete, hat für die Person nichts gezählt, und ihre Antworten lagen nur auf ihrem Gerät |
| Der Host geht | nichts: Die Frage und die Punkte sind Raumzustand, und jedes Gerät beendet einen Countdown selbst auf der geteilten Uhr |
| Eine gespeicherte Session | nichts wird absichtlich gespeichert; die nächste Session beginnt auf Start |

*Stolpersteine:* Der Zeitablauf ist ein Moment auf jedem Gerät und wird nicht wiederholt. Ein Gerät, das in dieser Sekunde offline ist, punktet für diese Frage nicht. Der Check-Tab vermerkt `Evaluate()` aus On Completed eines Timers als Info (`formula-from-timer-moment`); mit einem Group Value als *Target* ist das der gewollte Weg. Die Antwort-Selectors und ihre Buttons **müssen** *Networked* aus sein, sonst bekommen alle eine Antwort (→ [Rezept `quiz-teams`](#quiz-teams)). Rufe `Evaluate()` nie aus einem State-Event auf. Wer geht, fällt aus der Rangliste, solange er weg ist. Für Teampunkte, die beim Team bleiben, siehe → [Rezept `team-points-stay`](punkte-und-teams.sdk.md#team-points-stay). Ergebnisse je Person, eine Tabelle für den Trainer und eine Runde je Gruppe: Füge den Record Store (README `#record-store`) aus → [Rezept `tournament-rounds`](punkte-und-teams.sdk.md#tournament-rounds) hinzu (`RecordValue(Points)` und `Complete()` in On Completed von `T3`). Aus RAUM lässt sich das bisher nicht auslesen (README `#what-the-sdk-does-not-do`).
