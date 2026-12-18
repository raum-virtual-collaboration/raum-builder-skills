# Bausteine kombinieren (Creator SDK)

- **Wofür:** Entscheidungslogik, wenn mehrere SDK-Teile zusammenspielen: Rollen, Geltungsbereich, Lebenszyklus, Use-Case-Tabelle.
- **Wer liest das:** `raum-interaction`, bevor es ein README-Rezept baut, das mehr als einen SDK-Teil verbindet.
- **README-Stand:** f3e1d7260 (API-Level 8), ursprüngliche Quelle README (seit f3e1d7260 nicht mehr dort, diese Datei ist maßgeblich) §3.6 `prefabs`, §3.8 `discouraged-combos`, `use-case-combos` (mit den drei Ketten), die fünf Regeln hinter der Tabelle aus §3.9

**Inhalt**

- A Rollen
- B Geltungsbereich
- C Lebenszyklus
- D Use-Case → Kombination
- E Nur hier geregelt
- F Wiederkehrende Teile: Prefabs und Varianten ([Prefabs](#prefabs))
- G Kombinationen vermeiden ([Kombinationen vermeiden](#discouraged-combos))
- H Use Cases: welche Teile, welches Rezept ([Use Cases: welche Teile](#use-case-combos))
- I Drei Ketten, aufgezeichnet
- J Die fünf Regeln hinter der Tabelle „People come and go“

## Bausteine kombinieren (Entscheidungslogik)

Diese Logik wählt die Kombination; die Fakten stehen in der README. Reihenfolge für jede Interaktionsanfrage: Use-Case
in Tabelle D suchen → README-Rezept lesen → README `#how-the-parts-fit-together` für alles, was das Rezept nicht abdeckt
([Rollen der Bausteine](#parts-roles) Erzeuger/Verbraucher-Matrix, [Geltungsbereich](#parts-reach), [Person, Team, alle](#persons-teams-everyone), [Runden und Zurücksetzen](#rounds-and-resets),
[Kombinationen vermeiden](#discouraged-combos), [Use Cases: welche Teile](#use-case-combos)). Kein Fall passt: aus A–C ableiten und die Ableitung in der Checkliste
begründen. Eine Lücke erst nach `sdk_capability_grep.py` und mit wörtlichem README-Grenzzitat melden. Fehlt einer der hier genannten Anker (`#how-the-parts-fit-together`, die Rezepte im [Rezepte-Index](../../../interactive-assets/interactions/reference/rezepte/index.sdk.md)) in der geladenen README:
Abschnitt „Vorrang und Lesen“ in [sdk-working-rules.sdk.md](sdk-working-rules.sdk.md), Punkt 9.

<a id="parts-roles"></a>**A Rollen** (dieselben vier wie [Rollen der Bausteine](#parts-roles)). Jede Station ist eine Kette: **Erzeuger** (Button, Hinge,
Slide, Grab Events, Snap Drop Zone, Presence Zone, Hold Action, Hit Target, Synced Timer; liefern Zustand oder Moment) →
**Speicher** (Synced Value/Selector für alle, Group Value pro Person, Player Badge, Step Sequence, Record Store für
Versuche) → **Abgeleitet** (Value Formula, Event Gate, Snap Zone Group, Group Ranking, Interaction Scope; speichern
nichts, folgen ihren Quellen auf jedem Gerät) → **Wirkung** (Text, Value/Timer Display, Record Table, Feedback, Tür,
Panel-Selector, Attach To Player). Werte fließen auf zwei Wegen: **Quelle** (Formelzeile, Gate-Eingang, Step-Quelle;
folgt selbst, auch für Nachzügler) oder **Aufruf** aus einem Event in einen Speicher. Set-Aufrufe (`SetValue`,
`Select`, `SetOn`, `Open()`) aus jedem Event. Step-Aufrufe (`Increment`, `AddMine`, `Step(id)`, `StartNewRound()`) und
Schreibaufrufe pro Person (`SetMine`, `RecordValue`, `Complete()`, `Evaluate()` mit *Target*) nur aus einem Moment auf
dem Gerät der handelnden Person (*On Clicked*, *On Local …*). Aus einem Gate pro Person (Brücke 4 unter B) nur
`GiveToMe()`/`TakeFromMe()`/`SetMine(n)`, nie Step-Aufrufe; `SetMine(n)` aus geteiltem Zustand nur, wenn jede Person
denselben Wert bekommen soll. Wer was lesen und schreiben kann:
Matrix unter [Rollen der Bausteine](#parts-roles) (dort auch: Hold Action ist keine Quelle; eine Formel kommt nur über ein *Target*
oder einen Synced Value mit *Networked* aus in einen Record).

<a id="parts-reach"></a><a id="persons-teams-everyone"></a>**B Geltungsbereich** ([Geltungsbereich](#parts-reach), [Person, Team, alle](#persons-teams-everyone)):

| Aufgabe | für alle | pro Person | pro Team |
|---|---|---|---|
| Zahl | Synced Value | Group Value *Mine*; nur dieses Gerät: Synced Value *Networked* aus | Synced Value je Team (Punkte bleiben beim Team) oder Group Ranking *Team value* (Punkte wandern mit der Person) |
| Bedingung | Event Gate mit nur geteilten Quellen | Event Gate mit einer „This person …“-Quelle (lokal, gewollt) | Event Gate *Leader is team N* / *Top value at least* |
| Reihenfolge | Step Sequence | Step Sequence *Networked* aus (nur dieses Gerät) | — |
| Rangfolge | — | Group Ranking *Persons* | Group Ranking *Teams* |
| Versuch, Ergebnis | Record Store *One At A Time* | Record Store *One Per Person*, Query *Mine*, Record Table *Rows* Mine / Best Per Person | keine Team-Dimension in Records (Grenze; Workaround in [Person, Team, alle](#persons-teams-everyone)) |
| Rückmeldung | Feedback aus einem geteilten Event | Feedback aus *On Local …* / Wrong Object | — |

Von „dieses Gerät“ nach „alle“ führen nur vier Brücken: (1) vernetzter Button *On Clicked*; (2) ein
Personen-Schreibaufruf aus einem Moment (`SetMine`, `GiveToMe`, `Begin()`/`RecordValue`/`Complete()` des eigenen
Versuchs, *On Call*-Formel mit Group-Value-*Target*); (3) ein Aufruf, der einmal landet (`MarkOnce`, Record-Store-Aufrufe
unter *Required Badge*); (4) die Zustands-Events eines Gates mit „This person …“-Eingang → `GiveToMe()`/`TakeFromMe()`
oder `SetMine(n)` — nur diese, keine Step-Aufrufe (`StartNewRound()` zählte auf jedem Gerät, dessen Person das Gate
erfüllt): jedes Gerät handelt für seine Person, auch für Nachzügler; Befund `event-gate-local-source` ist dort
beabsichtigt ([Rezept `leader-crown`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#leader-crown)). `AddMine` aus einem solchen Gate addiert beim Nachzügler noch einmal
(`group-addmine-from-state`); wenn unvermeidbar, Gate mit *Fire Once* (gemeinsamer „fired“-Latch, Nachzügler erben ihn). Alles andere Lokale bleibt im eigenen Panel (`formula-local-in-shared`,
`event-gate-local-input`).

<a id="rounds-and-resets"></a>**C Lebenszyklus** ([Runden und Zurücksetzen](#rounds-and-resets)): **Station zurücksetzen** = Reset Area `ResetAll()` (*Ordered Reset*,
sobald Gates, Step Sequence oder „erstes Team bei N“ darunter liegen; Ergebnisse über *Keep Record Stores*, Teams und
Bediener über *Keep Player Badges* oder Keep On Reset). **Neue Runde** = Record Store `StartNewRound()`: nur eine
Nummer an künftigen Versuchen, setzt nichts zurück; Tabellen und Queries mit *Rounds* Current. Ein Turnier braucht
beides aus einem Button. **Zeitlimit pro Person** = `duration` in *Computed At Complete* (z. B.
`if(duration <= 60, score, 0)`), kein Timer pro Person. Group Value `ResetAll()` und Hit Target `ResetCount()` heißen in Texten „neu anfangen“ /
„leeren“, nicht „neue Runde“. **Neue Session** = gespeicherter Zustand (*Save With Session*); Player Badges,
Presence-Zählung, Positionen und Snap Zones kommen nie zurück; Bedeutung von Record-Keys geändert → *Schema Version*
anheben. Ablaufstationen (Timer, Run-Flags) mit *Save With Session* aus.

**D Use-Case → Kombination**

| Use-Case | Erzeuger → Speicher → Abgeleitet → Wirkung | Scope | README | abgeraten → statt dessen |
|---|---|---|---|---|
| Preisrechner, Konfigurator | Selector/Slide/Synced Value → (die Eingaben selbst) → Value Formula *Continuous*, Gate *Formula value is at most* → Text, Lampe | alle | [Rezept `configurator-price`](../../../interactive-assets/interactions/reference/rezepte/raum-ton-anzeige.sdk.md#configurator-price) | Rechentabelle aus Selectoren → Formel |
| Punkte in % / Fortschritt | Buttons, Snap Drop Zones → Step Sequence → Snap Zone Group, Formel, Gate *Formula value is at least* 100 → Animator Set Float, Feedback | alle | [Anwendungsfälle `value-formula`](../../../interactive-assets/interactions/reference/anwendungsfaelle.sdk.md#value-formula-use-cases), [Rezept `progress-bar`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#progress-bar) | Feedback aus *On Value Changed* → Gate-Schwelle; 0…100 an *Motion Time* (voller Balken ab 1 %) → Blend Tree 0/100 oder zweite Formel `/ 100` |
| Bestanden ab 80 % | Done-Button → Record Store → Query *Mine* in einer Formel, Gate *Formula value is at least* 80 → Panel | Person (lokal) | [Rezept `record-score`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#record-score) | Ergebnis in vernetzten Setter → nur eigenes Panel |
| Einzelwertung Fehler + Zeit | Step-Quellen → Step Sequence (*On Wrong Step* → Synced Value `Errors`), Record Store *Computed At Complete* → — → Record Table | alle bzw. Person | [Rezept `escape-room`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#escape-room) (Variante), `#record-store-computed` | Strafzeit-Countdown → *Computed At Complete* |
| Bestenliste pro Person | Done-Button → Record Store *One Per Person* + *Computed At Complete* → — → Record Table Best Per Person | Person | [Rezept `record-score`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#record-score), `#record-table-best` | Stationskopien je Person → eine Station, Record Table |
| Quiz jeder für sich mit Teamwertung | Selectoren *Networked* aus, Done-Button → Group Value (`SetMine` über *On Call*-Formel) → Group Ranking *Teams* → Tafel | Person → Team | [Rezept `quiz-teams`](../../../interactive-assets/interactions/reference/rezepte/quiz-und-abfragen.sdk.md#quiz-teams) | Record-Store-Marken aus geteilten Antworten → Formel + Group Value |
| Team gegen Team, Punkte bleiben beim Team | Button unter Interaction Scope je Team → Synced Value je Team → Gate *Value at least* → Value Display, Sieger-Selector | Team | [Rezept `team-game`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#team-game), [Rezept `team-points-stay`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#team-points-stay) | Group Ranking *Teams* ohne *Keep When Left*, wenn Abgänge Punkte nicht mitnehmen dürfen → *Keep When Left* an Ranking und Group Value ([Rezept `team-points-stay`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#team-points-stay), `#app-version`) |
| Teamrennen, Führung, Krone | Button `AddMine` → Group Value, Player Badges → Group Ranking, Gates *Leader is team N* / *Top value at least* → Tafel, Licht, Attach To Player | Person → Team | [Rezept `team-race`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#team-race), [Rezept `leader-crown`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#leader-crown) | Reset ohne *Ordered Reset* → *Ordered Reset* |
| Schießbude, Top-Schützen | Hit Target *On Hit* → Group Value `IncrementMine()` → Group Ranking *Persons* → Tafel, Feedback | Person | [Rezept `shooting-top`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#shooting-top) | Relais-Button zählt Treffer → Hit Source + Hit Target |
| Schaden je Körperteil | Hit Target *On Local Hit* → Group Value (*Target* einer *On Call*-Formel) → — → Value Display | Person | [Rezept `damage-per-person`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#damage-per-person) | `Evaluate()` aus *On Hit* → *On Local Hit* |
| Mehrere Runden / Turnier | Spiel-Buttons `AddMine`, Timer *On Completed* → `RecordValue(Group Value)` + `CompleteAll()` → Record Store *One Per Person* + `StartNewRound()` → Group Ranking *Persons* (live) → Tabellen *Rounds* Current / Best Per Person | Person | [Rezept `tournament-rounds`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#tournament-rounds) | `StartNewRound()` aus Zustand → Button |
| Richtig/falsch-Ton, Sortieraufgabe | Snap Drop Zone *Accept Wrong Parts* → — → Snap Zone Group, Gate *Holds a wrong part* → Feedback, Lampen | alle | [Rezept `sorting`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#sorting) | Feedback am Zonenobjekt → sichtbare Geometrie |
| Code-Schloss | Tasten `Step(id)` → Step Sequence *Fire Once* → — → Tür | alle | [Anwendungsfälle `step-sequence`](../../../interactive-assets/interactions/reference/anwendungsfaelle.sdk.md#step-sequence-use-cases) | `Step()` aus Sensor/Zustand → *On Clicked* |
| Abstimmung, Fortschritt „3 von 7“ | Button `SetMine` → Group Value → Gate *At least N people at the threshold* → Value Display, Tür | Person → alle | [Rezept `poll`](../../../interactive-assets/interactions/reference/rezepte/quiz-und-abfragen.sdk.md#poll) | `AddMine` aus Zustand → `SetMine` / *On Clicked* |
| Alle bereit? | Ready-Button `SetMine(1)` → Group Value (*Everyone Present*) → Gate *Everyone counted at the threshold*, *Fire Once* → Tür, Timer, Feedback | Person → alle | [Rezept `ready-check`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#ready-check) | Reset ohne *Ordered Reset* → *Ordered Reset* |
| Wert folgt der Hand (Handinstrument, Dirigent, Luftregler, Hand heben) | Position Value (Distance oder Box, Anker Hand) → Ziel mit *Dynamic float* (AudioSource `pitch` / `volume`, Music Speaker Group `SetLevel`, Animator Set Float), oder → Value Formula → Event Gate → Lampe | *Only Me*: pro Person; *Whoever Is Inside*: für alle derselbe Spieler (wer der Sitzung am frühesten beigetreten ist) | `#position-value`, [Rezept `theremin`](../../../interactive-assets/interactions/reference/rezepte/raum-ton-anzeige.sdk.md#theremin) | Sensorstufen mit Animator ([Unity-Bordmittel](limits.sdk.md#unity-built-ins)) für einen Wert, der der Hand stufenlos folgen soll → Position Value |

**E Nur hier geregelt** (alle übrigen Kombinationen: [Kombinationen vermeiden](#discouraged-combos))
- Zeitablauf bei One Per Person: Timer *On Completed* → `RecordValue(…)` + `CompleteAll()` schließt jeden laufenden
  Versuch ab (jedes Gerät den der eigenen Person, der Host den Rest; README `#record-store-per-person`, `#app-version`);
  `Complete()` an dieser Stelle schließt nur den eigenen Versuch, und Geräte ohne Versuch (Zuschauer) bekommen je Aufruf
  *On Change Denied* `no-attempt`, daran kein Feedback hängen. Ohne Wertung: `AbortAll()`.
- Grenze ohne Workaround in diesem Stand: Team-Dimension in Records — als Lücke melden, nicht nachbauen (Teamstand:
  Group Ranking *Teams*, [Rezept `team-points-stay`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#team-points-stay)). Hold Action und Ride Area als Quelle von Event Gate, Step Sequence
  und Value Formula sowie `CompleteAll` gibt es; ob die RAUM-App des Kunden sie kennt, steht in README `#app-version`.
- Grenze mit Umweg: `RecordValue` einer Formel → Formel schreibt in eine Group Value (*Target*) oder einen Synced Value
  mit *Networked* aus, dann `RecordValue` davon.

<a id="prefabs"></a>

## Wiederkehrende Teile: Prefabs und Varianten

Braucht eine Location denselben interaktiven Teil mehrfach (fünf gleiche Arbeitsplätze, ein Altar auf jeder Insel, ein
Reset-Button pro Raum): Baue ihn **einmal**, speichere ihn als eigenes Prefab und platziere Instanzen davon. Kopiere den
fertigen Teil nicht (Ctrl+D oder `Instantiate` in einem Script) und verdrahte nicht jede Kopie von Hand.

- **Jede Instanz hat ihren eigenen Zustand.** Beim Speichern der Szene bekommt jede Instanz eigene IDs (R3), also behält
  jeder Arbeitsplatz seinen eigenen Timer, seine Snaps und Records. Ungespeicherte Instanzen teilen noch die IDs des
  Prefabs und spiegeln sich gegenseitig.
- **Die Verdrahtung bleibt im Prefab.** Snap Zone → Lampe → Event Gate eines Arbeitsplatzes wird einmal im Prefab
  verdrahtet; ein Fix erreicht jede Instanz. Nur was einen Arbeitsplatz mit dem Rest der Location verbindet (eine Snap
  Zone Group über alle Altäre, eine Anzeigetafel), setzt du an der Instanz. Referenzen von einem Prefab auf Objekte
  außerhalb davon gibt es nur an Instanzen in einer Location oder einem Szenen-Add-on (nicht in einem Prefab-Add-on,
  einem Spawnable Object oder zwischen zwei Szenen).
- **Ins Prefab gehört:** die Wurzel des Arbeitsplatzes mit seiner eigenen README `#reset-area`, seinen Bedienelementen und
  Zonen, den Event Gates, der Snap Zone Group und dem README `#interaction-scope`, die sie verbinden. Dazu der
  README `#record-store` und der README `#player-badge` des Arbeitsplatzes: *Keep Record Stores* / *Keep Player Badges*
  an der Reset Area oder ein README `#keep-on-reset` lässt sie den Reset des Arbeitsplatzes überleben (README
  `#reset-area-keep`). **Nach außen:** nur was alle Arbeitsplätze teilen (ein Operator-Badge, eine Anzeigetafel).
- **Kleine Unterschiede** (ein Text, ein Tag, eine Position, die Startoption eines Synced Selector) sind Overrides an
  der Instanz; ein strukturell anderer Arbeitsplatz ist eine **Prefab-Variante**.
- **Pro Instanz überschreiben**, sonst bekommt jede Instanz denselben Wert: die Id eines Tool-Auswahlpanels
  (`tool-selector-duplicate-id`), die Room Id eines Room Label, die Voice Group einer Voice Zone (am Prefab gesetzt,
  sind alle Instanzen ein Sprachraum).
- Ein eigenes Prefab verringert den Aufwand, Kopien gleich zu halten, nicht die Zahl der laufenden Instanzen: fünf
  platzierte Arbeitsplätze sind weiterhin fünf Arbeitsplätze. Ein Arbeitsplatz mit wiederholten Versuchen (Ergebnisse
  in einer README `#record-table`) ist oft das bessere Design.
- Der Check liest nur geöffnete Szenen: Prüfe ein Prefab über eine Instanz in einer Szene und speichere vor dem Check.

<a id="discouraged-combos"></a>

## Kombinationen vermeiden

| Nicht | Warum | Stattdessen |
|---|---|---|
| Das Event einer *Continuous*-Formel schreibt eine ihrer eigenen Quellen | eine Schleife (`formula-cycle`) | *On Call* mit einem *Target* |
| `Evaluate()` mit *Target*, `AddMine`, `Increment`, `Step(id)`, `StartNewRound()` aus einem geteilten Zustands-Event (On Satisfied, On Toggle On, On Value Changed, ein Event eines Group Value oder Group Ranking) | README `#rules` R4; `step-call-from-state-event`, `group-addmine-from-state`, `formula-evaluate-from-state`, `record-round-from-state` | aus On Clicked oder „On Local …“ aufrufen; aus Zustands-Events nur Set-Aufrufe (`SetValue`, `Select`); `SetMine(n)` nur, wenn jede Person denselben Wert bekommen soll, oder aus einem Gate pro Person (Brücke 4) zusammen mit `GiveToMe()` / `TakeFromMe()` |
| Eine *Mine*-Query, *My place* oder ein Wert mit *Networked* aus → ein vernetzter Setter oder ein *Fire Once*-Gate | jedes Gerät schreibt sein eigenes Ergebnis über die anderen (`formula-local-in-shared`) | im eigenen Panel der Person behalten oder pro Person schreiben (`SetMine`, `GiveToMe`) |
| Feedback aus On Value Changed (ein Slide, ein Timer, eine Continuous-Formel) | *Min Interval* als Ratenbegrenzung (README `#feedback-pitfalls`) | eine Schwelle am Event Gate → On Satisfied → `PlaySuccess()` |
| One Per Person: `Mark` / `Complete()` aus einem geteilten Zustands-Event (ein Gate, On All Occupied) | `record-per-person-mark-state` | der eigene Button der Person oder ein On-Local-Event. Zeit abgelaufen: On Completed des Timers → `RecordValue(…)` + `CompleteAll()` schließt jeden laufenden Versuch ab, still auf Geräten ohne Versuch; oder `AbortAll()` (keine berechnete Wertung). `Complete()` vom Timer gibt einem Gerät ohne Versuch bei jedem Aufruf On Change Denied `no-attempt` (zwei pro Zuschauer) |
| Die Marken eines geteilten Record Store bei einem Quiz, das jede Person allein beantwortet | die Marken kommen von jedem Gerät | Antworten mit *Networked* aus → eine *On Call*-Formel → Group Value `SetMine` → Group Ranking / `RecordValue` (→ [Rezept `quiz-teams`](../../../interactive-assets/interactions/reference/rezepte/quiz-und-abfragen.sdk.md#quiz-teams)) |
| Ein *Fire Once*-Gate vor `Mark` | jedes Gerät, auch das eines Zuschauers, verbraucht es; es wird nicht pro Versuch neu scharf | `MarkOnce` |
| Ein Group Ranking, wenn Punkte beim Team bleiben müssen | ein Abgang nimmt die Punkte aus dem Team | ein Synced Value pro Team (→ [Rezept `team-game`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#team-game)) |
| „Erstes Team bei N“, eine Step Sequence oder *Fire Once*-Gates unter einer Reset Area ohne *Ordered Reset* | die Zwischenzustände des Resets lösen den Sieg aus oder zählen falsche Schritte | *Ordered Reset* an |
| `Begin()`, `GiveToMe()` oder `TeleportMe()` aus On Reset einer Reset Area | läuft auf jedem Gerät: wirkt für alle Anwesenden | das eigene Event der Person; On Reset nur für Set-Aufrufe (`StartTimer()`, `Select(1)`) |
| Ein Relay-Button, der Treffer zählt, oder Badge Visibility, um Bedienelemente zu sperren | pro Gerät gezählt / auch für Zuschauer verborgen | Hit Source + Hit Target; Interaction Scope |

<a id="use-case-combos"></a>

## Use Cases: welche Teile, welches Rezept

| Use Case | Store | Pro Person | Abgeleitet | Ausgabe | Reset / Runden | Rezepte |
|---|---|---|---|---|---|---|
| Konfigurator, Rechner, Toleranzprüfung | Synced Selector / Value, Slide, Hinge | optional: Eingaben mit *Networked* aus | Value Formula *Continuous*; Event Gate *Formula value …* | Text, Lampe | Reset Area: Eingaben zurück, das Ergebnis folgt | → [Rezept `configurator-price`](../../../interactive-assets/interactions/reference/rezepte/raum-ton-anzeige.sdk.md#configurator-price), → [Rezept `fader`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#fader) |
| Quiz oder Station ohne Personen (Punkte auf einem Schild, ein Richtig/Falsch-Ton) | Synced Selectors (eine Antwort für alle) | — | Value Formula *Continuous* über die Selectoren; Event Gates *Formula value …* | Text, README `#feedback`: sicher an Zustands-Events, *Quiet Seconds* schluckt den Start- und Join-Schwall | Reset Area | → [Rezept `configurator-price`](../../../interactive-assets/interactions/reference/rezepte/raum-ton-anzeige.sdk.md#configurator-price), → [Rezept `sorting`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#sorting) |
| Montage, Puzzle, Sortieren | Snap Drop Zones (*Accept Wrong Parts*), Snap Zone Group oder Step Sequence | — | Event Gate *Fire Once* | Tür, Reveal-Selector, Feedback | Reset Area *Ordered Reset* | → [Rezept `puzzle-run`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#puzzle-run), → [Rezept `once-only-reveal`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#once-only-reveal), → [Rezept `out-of-reach`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#out-of-reach), → [Rezept `escape-room`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#escape-room), → [Rezept `sorting`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#sorting), → [Rezept `progress-bar`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#progress-bar) |
| Zeitgemessene Station mit Bediener | Record Store *Required Badge*, Player Badge `operator` | — | Event Gate, Interaction Scope, Hold Action | Record Table, Timer Display | Reset Area + *Keep Record Stores*, *Keep Player Badges* | → [Rezept `training-station`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#training-station), → [Rezept `operator-controls`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#operator-controls), → [Rezept `hold-to-confirm`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#hold-to-confirm) |
| Mehrere Lernende, jede Person mit eigenem Ergebnis | Record Store *One Per Person* | Eingaben und Buttons mit *Networked* aus | *Computed At Complete*; eine *Mine*-Query → Event Gate | Record Table Mine / Best Per Person | `StartNewRound()` | → [Rezept `training-per-person`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#training-per-person) (Variante von `#training-station`), → [Rezept `record-score`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#record-score) |
| Gruppenquiz, eine Antwort für alle | Synced Selector pro Frage, Record Store `MarkOnce` | — | Event Gate *At Least* | Record Table | Reset Area | → [Rezept `quiz`](../../../interactive-assets/interactions/reference/rezepte/quiz-und-abfragen.sdk.md#quiz) |
| Quiz, das jede Person selbst beantwortet, Teamwertung | Group Value | Antworten mit *Networked* aus, *On Call*-Formel → `SetMine` | Group Ranking *Teams* | Tafel | Reset Area | → [Rezept `quiz-teams`](../../../interactive-assets/interactions/reference/rezepte/quiz-und-abfragen.sdk.md#quiz-teams) |
| Abstimmung, Bereitschaft, „3 von 7 fertig“ | Group Value | `SetMine` | Ergebnisse des Group Value, Event Gate *At least N people at the threshold* / *Everyone counted at the threshold* | Value Display, Feedback, Tür | `ResetAll()` (→ [Rezept `poll`](../../../interactive-assets/interactions/reference/rezepte/quiz-und-abfragen.sdk.md#poll)); Reset Area *Ordered Reset*, wenn ein *Fire Once*-Gate darunter liegt (→ [Rezept `ready-check`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#ready-check)) | → [Rezept `poll`](../../../interactive-assets/interactions/reference/rezepte/quiz-und-abfragen.sdk.md#poll), → [Rezept `ready-check`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#ready-check) |
| Teamspiel, Punkte bleiben beim Team | Synced Value pro Team, Player Badges | — | Event Gate *Value at least* | Value Display, Sieger-Selector | Reset Area | → [Rezept `team-game`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#team-game) |
| Teamrennen, Rangliste, Führung | Group Value, Player Badges | `AddMine` aus On Clicked | Group Ranking, Event Gate *Leader is team N* + *Top value at least* | Tafel, Lichter, Krone | Reset Area *Ordered Reset*, *Keep Player Badges* | → [Rezept `team-race`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#team-race), → [Rezept `leader-crown`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#leader-crown) |
| Schießen, Treffer, Schaden | Hit Target Zähler, Group Value | On Hit → `IncrementMine()`, On Local Hit → `AddMine` / *On Call*-Formel | Group Ranking *Persons*, Event Gate *Hit at least N times* | Feedback, Value Display | Reset Area | → [Rezept `trigger-tool`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#trigger-tool), → [Rezept `laser-tag`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#laser-tag), → [Rezept `damage-per-person`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#damage-per-person), → [Rezept `shooting-top`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#shooting-top) |
| Turnier in Runden | Record Store *One Per Person*, Group Value (Punkte), Synced Timer | `AddMine`; Zeit abgelaufen → `RecordValue(Points)` + `CompleteAll()` | Group Ranking *Persons* (live) | Record Table *Rounds* Current / Best Per Person, „Runde N“ | ein Button: `StartNewRound()`, Group Value `ResetAll()`, `ResetTimer()` | → [Rezept `tournament-rounds`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#tournament-rounds) |

<a id="use-case-chains"></a>

## Drei Ketten, aufgezeichnet

*Konfigurator-Preis: alles geteilt, nichts gespeichert (→ [Rezept `configurator-price`](../../../interactive-assets/interactions/reference/rezepte/raum-ton-anzeige.sdk.md#configurator-price)):*

```text
Synced Selector Motor    · Selected index ─┐
Interactive Slide Length · Position ───────┼─► Value Formula Price (Continuous) ─► On Text Changed → price sign
Synced Value Pieces      · Value ──────────┘     │ Value
                                                 ├─► Value Formula Per piece ─► On Text Changed → second sign
                                                 └─► Event Gate: Formula value is at most 13 500 ─► lamp
```

*Teamrennen: Punkte pro Person, das Team ist das Badge, das gerade gehalten wird (→ [Rezept `team-race`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#team-race)):*

```text
+1 button (Networked, below an Interaction Scope: Badges red, blue)
   └─ On Clicked ─► Group Value Points AddMine(1)                       [the presser's own entry]
Player Badges red, blue (Group team) ──┐
Group Value Points ────────────────────┴─► Group Ranking (Teams, Sum)
                                             ├─► On Text Changed → board
                                             ├─► Teams → On Leading / On Not Leading → lights
                                             └─► Event Gate per team (All Of, Fire Once):
                                                 Leader is team N + Top value at least 5 ─► Winner Select(N)
                                                 └─► Interaction Scope condition Event Gate Satisfied (Invert) → +1 locked
Reset button ─► Reset Area (Ordered Reset, Keep Player Badges) ResetAll(): points cleared, gates re-armed
```

*Training pro Person mit Wertung: jede lernende Person mit eigenem Versuch, eine gemeinsame Liste (→ [Rezept `record-score`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#record-score)):*

```text
Inputs: Synced Selectors + "+" / "−" buttons, all Networked off                 [this device]
Start (Networked off) ─ On Clicked ─► Record Store (One Per Person) Begin()     [the presser's attempt]
Done  (Networked off) ─ On Clicked ─► RecordValue(each input) … Complete()
                                       └─► Computed At Complete F_Pct            [stored on the record, shared]
Record Store ─► Record Table Rows Mine (each learner) · Rows Best Per Person (trainer, below a Role Visibility)
Record Store · Query (Mine, Last, F_Pct) ─► Value Formula [this device] ─► Event Gate at least 80 ─► "Passed" panel
Trainer button ─► StartNewRound() ─► tables with Rounds Current start empty; nothing else changes
```

<a id="people-come-and-go-rules"></a>

## Die fünf Regeln hinter der Tabelle „People come and go“

Die Tabelle selbst bleibt in der README (`#people-come-and-go`).

1. **Der Raum behält Zustand, keine Person.** Geteilter Zustand gehört dem Raum: Er bleibt, wenn die Person geht, die ihn
   geschrieben hat, und wer spät beitritt, liest ihn beim Beitritt vollständig. Was zu einer Person gehört, ist ein
   eigener Eintrag (ein Wert eines Group Value, ein Trefferzähler pro Schütze) oder eine Eigenschaft dieser Person (ein
   Player Badge, ein Flag der Presence Zone). Eine Eigenschaft geht mit der Person; ein Eintrag unter ihrem Account
   bleibt im Raum und zählt wieder für sie, wenn sie zurückkommt. Ein Moment (ein Klick, ein Ton, ein Treffer) ist kein
   Zustand und wird für niemanden wiederholt, der nicht dabei war.
2. **Der Host ist ein Gerät des Raums, und das nächste übernimmt.** Was nur der Host einmal getan hat (das Objekt eines
   Grabbable Spawner erzeugen, einen Startwert schreiben, den niemand geschrieben hat, den Platz einer gegangenen Person
   freigeben, eine Step Sequence entscheiden), wiederholt der nächste Host sofort. Nichts, was du baust, darf auf ein
   bestimmtes Gerät warten. Timer, Fahrten und Holds laufen auf der gemeinsamen Uhr der Sitzung, ein Abgang des Hosts
   verschiebt sie also nicht.
3. **Zurückkommen ist ein neuer Beitritt.** Der Raum lässt eine Person einige Sekunden nach dem Verlassen oder dem
   Verbindungsverlust gehen, also ist Zurückkommen immer ein neuer Beitritt: Die Person liest den Zustand wie ein
   Nachzügler, und die Momente, die sie verpasst hat, bleiben verpasst. Was der Raum unter ihrem Account behält, zählt
   wieder für sie: ihr Wert in einem Group Value (mit RAUM-Account) und ihr Platz in der Beitrittsreihenfolge („wer
   zuerst beitrat“). Was zum Besuch gehörte, ist weg: jedes Badge, ob begrenzt oder unbegrenzt, und was es öffnete; ein
   Griff an einem Slide oder einem gehaltenen Objekt (das Objekt bleibt, wo es ist); ein Versuch des Record Store, der
   lief (abgebrochen). Das Flag ihrer Presence Zone wird frisch von dem Ort geschrieben, an dem sie jetzt steht. Werte mit
   *Networked* aus leben auf dem Gerät und werden nirgends behalten.
4. **Ein Speichern behält nur, was *Save With Session* an hat.** Das ist die letzte Spalte der Tabelle: Werte, Auswahlen,
   Winkel, Timer, Records, Fire-Once-Latches, Trefferzähler, ein Group Value mit *Keep When Left*. Es behält nie, wer ein
   Player Badge hält, wer in einer Presence Zone steht, was in einer Snap Drop Zone steckt, wo ein greifbares Objekt
   liegt, Bewegungspfade oder irgendetwas mit *Networked* aus. Ein Timer läuft von seiner gespeicherten Zeit weiter, eine
   Fahrt unterwegs gilt als angekommen, eine laufende Hold Action kommt unterbrochen zurück, ein laufender Versuch des
   Record Store kommt abgebrochen zurück.
5. **Der Play Mode tut nichts davon.** Nichts davon läuft im Play Mode von Unity; teste es in RAUM mit einem zweiten
   Gerät ([Test und Abnahme](../../../shared/delivery/reference/testing-and-delivery.sdk.md#testing-and-acceptance)).
