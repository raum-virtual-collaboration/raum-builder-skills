# Rezepte: Punkte, Teams und Wertung

- **Wofür:** Verdrahtung für Teams, Punkte, Trefferpunkte, Ranglisten, Runden und Gewinnbedingungen aus Synced Value, Group Value, Group Ranking, Record Store, Event Gate und Hit Target/Hit Source.
- **Wer liest das:** Creator, die eine Mehrspieler-Wertung (Teams, Punkte je Person, Runden, Sieger) in eine Location oder ein Objekt bauen.
- **README-Stand:** f3e1d7260 (API-Level 8), ursprüngliche Quelle README (seit f3e1d7260 nicht mehr dort, diese Datei ist maßgeblich) §7 (Rezepte 7.9, 7.15, 7.17, 7.18, 7.20, 7.22, 7.23, 7.24, 7.32, 7.34; Anker `recipe-team-game`, `recipe-laser-tag`, `recipe-damage-per-person`, `recipe-record-score`, `recipe-team-race`, `recipe-tournament-rounds`, `recipe-leader-crown`, `recipe-shooting-top`, `recipe-team-points-stay`, `recipe-capture-the-flag`)

Gemeinsame Regeln aller Rezepte: Geteilte Ergebnisse kommen aus synchronisierten Komponenten, Schritt-Aufrufe nur aus On Clicked (README `#rules`, Regel R4), und eine Reset Area (README `#reset-area`) an der Wurzel der Station setzt alles zurück.

<a id="team-game"></a>

## 7.9 Ein Teamspiel mit gemeinsamer Anzeigetafel

*Ziel:* Personen treten Rot oder Blau bei, jedes Team punktet mit eigenen Buttons, eine Anzeigetafel zeigt beide Stände, das erste Team bei 10 gewinnt; ein Reset startet das nächste Spiel.

*Warum diese Teile:* Ein Synced Value je Team: die Punkte bleiben beim Team, wenn Personen gehen oder wechseln. Ein Interaction Scope je Team: nur Mitglieder punkten, alle sehen es. Ein *Fire Once*-Gate: der Sieg löst nur einmal je Reset aus.

1. **Teams:** Zwei Player Badges (README `#player-badge`) `red` und `blue`, *Group* `team` (eine Person ist jeweils in einem Team), *Max Holders* 0 (oder N je Team). Zwei Join-Buttons (networked) → On Clicked: `GiveToMe()`. Darunter eine Badge Visibility (README `#badge-visibility`) mit *Badges* = red, blue und *Visible For* Everyone Else, damit sie für Personen mit Team verschwinden. Ein Leave-Button unter einer Badge Visibility (Holders) → `TakeFromMe()`. On Holder Count Changed (int) jedes Badges → ein Value Display (README `#value-display`) `SetNumber` ("Red: 3"). Das eigene Panel der Person ("You are red") hängt an On Local Gained / On Local Lost.
2. **Punkte:** Ein Synced Value (README `#synced-value`) je Team (*Integer*, *Min* 0, *Max* 10, *Save With Session* aus) und ein Value Display je Team auf der Anzeigetafel. Die Punkte-Buttons jedes Teams liegen unter einem Interaction Scope (README `#interaction-scope`) mit *Badges* = dem Badge dieses Teams (nur Mitglieder können drücken, alle sehen den Druck) → On Clicked: `Increment()`.
3. **Der Sieg:** Ein Event Gate (README `#event-gate`) `RedWins` (*Fire Once*) mit der Quelle Rot-Punkte *Value at least* 10 → On Satisfied: ein Synced Selector `Winner.Select(1)` (Option 1 = Panel "Red wins"). `BlueWins` genauso mit Option 2. Um das Punkten nach dem Sieg zu sperren: ein Gate `GameOver` (*Any Of*), gespeist per Verdrahtung — `RedWins` On Satisfied → `SetInputOn(0)`, `BlueWins` On Satisfied → `SetInputOn(1)` — und an beiden Interaction Scopes eine Bedingung *Event Gate Satisfied* = `GameOver`, *Invert* an.
4. **Nächstes Spiel:** Ein Reset-Button mit Halten zum Bestätigen (→ [Rezept `hold-to-confirm`](steuerung.sdk.md#hold-to-confirm)) → die Reset Area `ResetAll()`: Punkte zurück auf 0, Gates geleert, Siegerpanel verborgen. *Keep Player Badges* an behält die Teams, aus lässt die Personen neu wählen.

*Stolperfallen:* `Increment()` nur aus On Clicked — aus einem State-Event addiert jedes Gerät einen Punkt. Alles "Local" an einem Badge gehört dieser Person; was alle sehen sollen, läuft über die Zähler und die Werte.

*Punkte je Person, eine Rangliste, Teamwechsel behält die Punkte:* → [Rezept `team-race`](#team-race) (dieses Rezept behält die Punkte beim Team, auch wenn eine Person geht).

<a id="laser-tag"></a>

## 7.15 Treffer je Team zählen, mit Trefferpunkten und Auszeit

*Ziel:* Zwei Teams beschießen sich gegenseitig; jede Person hat drei Trefferpunkte, eine getroffene Person wird an einen Ort zur Auszeit geschickt und kann zurückkommen, jedes Team sieht seinen Stand.

*Warum diese Teile:* People Hit Targets je Team: ein Treffer zählt auf dem Gerät des Schützen (On Hit) und wirkt auf dem Gerät des Getroffenen (On Local Hit). Group Values: Trefferpunkte und Stände gehören einer Person. `out` in einer eigenen *Group*: wer es nimmt, behält das Team-Badge.

1. **Teams und out:** Player Badges (README `#player-badge`) `red` und `blue` in einer Gruppe (→ [Rezept `team-game`](#team-game)) und ein Badge `out` in **einer eigenen Gruppe** — es zu nehmen entfernt nie das Team-Badge.
2. **Das Schussgerät:** Ein Grabbable Spawner (README `#grabbable-spawner`) mit *Enable Use*; an seinem Modell eine Hit Source (README `#hit-source`) (Ray, *Automatic* aus, *Cooldown* 0.3). Hit Source On Scored → eine Tool Vibration (README `#tool-vibration`) `Pulse()`. (Eine Hit Source gehört ans Modell, nicht ans Spawner-Objekt.)
3. **Die Ziele:** Ein Hit Target (README `#hit-target`) *People*, irgendwo in der Location, je Team: `HitRed` (*Badge* red, *Ignore Shooter Badges* red und out) und `HitBlue` (*Badge* blue, *Ignore Shooter Badges* blue und out).
4. **Trefferpunkte:** Ein Group Value (README `#group-value`) `HP` mit Start Value 3, Min 0, Max 3, *Integer*, *Who Counts* Everyone Present. On Local Hit beider Targets → `HP.AddMine(-1)` (es läuft auf der Person, die getroffen wurde).
5. **Stände:** Group Values `RedScore` (*Badge* red, Integer, Max 999) und `BlueScore` (ebenso, *Badge* blue). `HitBlue` On Hit → `RedScore.IncrementMine()`; `HitRed` On Hit → `BlueScore.IncrementMine()` (es läuft auf dem Schützen, also punktet das Team des Schützen). Value Displays ← On Sum Changed der Stände → `SetNumber`.
6. **Auszeit:** `HP` On Mine Reached Min → `Jail.TeleportMe()` und `out.GiveToMe()`; `Jail` ist ein Teleport Destination (README `#teleport-destination`) außer Sicht und außer Reichweite der Spielfläche.
7. **Zurück ins Spiel:** Ein Ausgangs-Button unter einem Interaction Scope (README `#interaction-scope`) (*Badges* = `out`, *Usable For* Holders) → On Clicked → `out.TakeFromMe()`, `HP.ResetMine()` und `Arena.TeleportMe()` — jeder Aufruf wirkt für die Person, die gedrückt hat.
8. **Eine neue Runde:** Eine Reset Area (README `#reset-area`) über der Spielfläche mit *Keep Player Badges* an.

*Variante:* Schießplatten statt Personen — Hit Targets *This Object* an den Platten und ein Event Gate mit der Quelle *Hit at least N times* (N = 3), das eine Platte umlegt.

*Stolperfallen:* Wer in der Auszeit-Zone steht, wird bei einem Treffer trotzdem gewertet — baue den Ort außer Sicht und außer Reichweite der Spielfläche (ein Filter "Badge, aber nicht out" ist geplant). Den Stand aus On Hit zählen, den Schaden aus On Local Hit; der Check-Tab warnt vor der falschen Seite (README `#hit-target-pitfalls`).

<a id="damage-per-person"></a>

## 7.17 Schaden je Person, abhängig vom Körperteil

*Ziel:* Jede Person hat 100 Trefferpunkte; ein Treffer nimmt 20 am Kopf, 10 am Rumpf und 5 an den Händen — der eigene Wert jeder Person, das Ergebnis einmal berechnet, auf dem Gerät der getroffenen Person.

*Warum diese Teile:* Eine *On Call*-Formel mit einem Group Value als *Target*: Schaden ist "alter Wert plus Änderung" in einem Moment, geschrieben für die getroffene Person. On Local Hit: es läuft auf dem Gerät dieser Person mit dem Körperteil genau dieses Treffers.

1. **Die Trefferpunkte:** Ein Group Value (README `#group-value`) `HP` mit Start Value 100, Min 0, Max 100, *Integer*, *Who Counts* Everyone Present.
2. **Das Ziel:** Ein Hit Target (README `#hit-target`) `Hit` mit *Targets* People, allen *Body Parts*, irgendwo in der Location; die Schützen tragen eine Hit Source (README `#hit-source`) wie in → [Rezept `laser-tag`](#laser-tag).
3. **Der Schaden:** Eine Value Formula (README `#value-formula`) `Damage`, **Mode On Call**, Target = `HP`. Ausdruck `clamp(HP - 10 * pick(part, 0, 2, 1, 0, 0.5), 0, 100)`. Zeilen: `HP` ← `HP` · This person's value, `part` ← `Hit` · Last hit part. Round Digits 0. (`pick` zählt ab 0: 0 keiner, 1 Kopf ×2, 2 Rumpf ×1, 3 unbenutzt, 4 Hände ×0.5.)
4. **Die Verdrahtung:** `Hit` On Local Hit → `Damage` `Evaluate()`. Es läuft auf dem Gerät der getroffenen Person, liest deren eigenes `HP` und den Körperteil genau dieses Treffers und schreibt deren eigenen Eintrag (`SetMine`).
5. **Anzeigen:** `HP` On Mine Changed → ein Value Display (README `#value-display`) `SetNumber` auf einem Schild an der Spielfläche, oder ein Balken aus On Mine Normalized Changed. Das Event läuft auf jedem Gerät für die eigene Person, also zeigt dasselbe Schild jeder Person ihre **eigenen** HP.
6. **Ausscheiden:** `HP` On Mine Reached Min → `Jail.TeleportMe()` wie in 7.15 Schritt 6.

*Varianten:* **Schaden nach Team oder Waffe** — mehr Zeilen (ein Synced Selector (README `#synced-selector`) `Weapon` als Index) im Ausdruck: `10 * pick(weapon, 1, 2) * pick(part, 0, 2, 1, 0, 0.5)`. **Eine Teamsumme** — `HP` *Sum* in einer weiteren Formel oder ein Value Display ← On Sum Changed. **Rüstung** — `max(1, 10 - armor) * …`.

*Stolperfallen:* Rufe `Evaluate()` aus **On Local Hit** (Gerät des Opfers, ein Moment) — nie aus On Hit (das Gerät des Schützen würde die HP des Schützen schreiben) und nie aus einem State-Event (README `#value-formula-pitfalls`). *Last hit part* gilt für den Treffer des Opfers nur innerhalb von On Local Hit. Die HP einer anderen Person kann eine Formel nicht lesen (*This person's value* ist deine eigene): Um die HP aller zu zeigen, nimm *Sum* / *Average* / *Lowest* des Group Value. Eine Zahl über den Köpfen anderer Personen ist deshalb nicht möglich, und eine Kopie per Attach To Player (README `#attach-to-player`) bekommt keine Events, die an ihre Vorlage verdrahtet sind. Den Schützen aus On Hit werten.

<a id="record-score"></a>

## 7.18 Wertung aus dem Record Store: Eingabe, Prozent vom Zielwert, "Passed"

*Ziel:* Ein Lernender gibt vier Messwerte für einen von drei Fällen ein (ein Bewertungsformular, z. B. vier Körperregionen), drückt Done und bekommt einen Prozentwert gegen den Zielwert dieses Falls. Das Ergebnis wird mit dem Versuch gespeichert, der Trainer sieht von allen das Beste, und der Lernende bekommt bei 80 % oder mehr ein "Passed"-Panel. Ein Button des Trainers startet eine neue Runde.

*Warum diese Teile:* Eingaben mit *One Per Person* + *Networked* aus: die Werte jedes Lernenden gehören zu dessen eigenem Versuch. *Computed At Complete*: die Wertung wird einmal gespeichert, nie neu berechnet. *Mine*-Abfrage + Gate: "Passed" gilt je Person. `StartNewRound()`: eine frische Ansicht, kein Reset.

1. **Der Store:** Ein Record Store (README `#record-store`) `Assessment`, *Concurrent Attempts* = One Per Person, *Max Records* 30. Je Lernendem ein Synced Selector (README `#synced-selector`) mit *Networked* **aus** für jede Eingabe — `Case` (3 Optionen) und `F_Kopf`, `F_Arme`, `F_Rumpf`, `F_Beine` (Optionen = die Werte 0…N) — jeweils mit einem "+"- und einem "−"-Button (*Networked* aus) → `SelectNext()` / `SelectPrevious()`. Ein Synced Value geht auch mit *Networked* aus; mit *Networked* an wäre er für alle gemeinsam und gäbe jedem Eintrag dieselbe Zahl.
2. **Start und Done:** Ein Start-Button (*Networked* aus) → `Assessment` `Begin()`. Der Done-Button (*Networked* aus) → On Clicked, in dieser Reihenfolge: `RecordValue(Case)`, `RecordValue(F_Kopf)`, `RecordValue(F_Arme)`, `RecordValue(F_Rumpf)`, `RecordValue(F_Beine)`, dann `Complete()`. Alle sechs Aufrufe eines Drucks sind eine Änderung; die Formeln unten sehen jeden Wert.
3. **Die Formeln:** An `Assessment` Computed At Complete (README `#record-store-computed`), in dieser Reihenfolge:

   | Key | Expression |
   |---|---|
   | `F_Sum` | `F_Kopf + F_Arme + F_Rumpf + F_Beine` |
   | `F_Soll` | `pick(Case, 12.4, 31.2, 8.6)` |
   | `F_Pct` | `clamp(100 - abs(F_Sum - F_Soll) / F_Soll * 100, 0, 100)` |

   `pick(Case, …)` nimmt den Zielwert des gewählten Falls (0 = der erste). Die Keys sind einfache Wörter, deshalb werden sie unmarkiert geschrieben; ein Key mit Leerzeichen bräuchte `value("…")`.
4. **Das eigene Ergebnis des Lernenden:** Eine Record Table (README `#record-table`) vor dem Lernenden, *Rows* = Mine, *Rounds* = Current, Sort Newest First, Spalten Attempt, Value `F_Sum`, Value `F_Pct` (Format `0`), No Rows Text `No result yet` → TextMeshPro `text` (*Dynamic string*).
5. **Die Tafel des Trainers:** Eine zweite Tabelle unter einer Role Visibility (README `#role-visibility`) für den Trainer: *Rows* = Best Per Person, Sort Highest Value First, Sort Key `F_Pct`, Completed Only, Max Rows 10, *Show My Row When Cut*, Person = *Names*, Spalten Place, Person, Value `F_Pct` (Format `0`).
6. **"Passed":** Eine Value Formula (README `#value-formula`) `MyLastPct`: Ausdruck `pct`, eine Zeile `pct` mit Source `Assessment`, Member *Query*, *Pick* *My last completed (time)*, dann Field = Value und Key `F_Pct` (Last, Value, Mine, completed only). Danach ein Event Gate (README `#event-gate`) mit einem Eingang: Source `MyLastPct`, State *Formula value is at least*, Limit 80. On Satisfied → das "Passed"-Panel zeigen, On Unsatisfied → verbergen. Solange der Lernende noch keinen Eintrag hat, ist die Formel im Fehlerzustand (Last ohne etwas zu lesen) und das Gate liest "nein" — kein Panel, keine 0 %. Setze *Use Empty Value* an der Abfrage, um stattdessen 0 zu zeigen.
7. **Neue Runde:** Ein Button des Trainers (*Networked* aus, unter der Role Visibility) → `Assessment` `StartNewRound()`; ein Value Display "Round N" (Prefix `Round `) ← `Assessment` On Round Changed → `SetNumber`. Die Tabelle der Lernenden mit *Rounds* = Current ist wieder leer; die Best-Per-Person-Tabelle des Trainers kann *Rounds* = All behalten.

*Varianten:* **Beste Wertung der Klasse an der Wand:** eine Value Formula mit der Zeile `best` ← *Pick* *Best by key (Max)*, Key `F_Pct`, Who Everyone; gezeigt auf einem Value Display (README `#value-display`). **Mehrere Versuche, der beste zählt:** das Gate liest eine Max-Abfrage (*My best (Max)*, Max von `F_Pct`, Mine) statt der letzten. **Eine Lampe nach drei beendeten Versuchen:** eine Abfrage (Count, Record, Mine, completed) und die Gate-Quelle *Formula value is at least* 3.

*Variante: Versuch 2 von 3.* Eine Value Formula `TriesUsed`: Ausdruck `done`, eine Zeile `done` ← `Assessment` · Query, *Pick* *Count of mine* (Count, Record, Mine), dann *Rounds* Current und *Completed Only* aus (ein abgebrochener Versuch zählt mit); Round Digits 0. Eine zweite Formel `TryText`: Ausdruck `min(used + 1, 3)`, Zeile `used` ← Value Formula `TriesUsed` · Value, Format `0`, Prefix `Attempt `, Suffix ` of 3` → On Text Changed → das Panel des Lernenden. Ein Event Gate `NoTriesLeft` mit der Quelle `TriesUsed`, *Formula value is at least*, Limit 3; der Start-Button liegt unter einem Interaction Scope (README `#interaction-scope`) mit der Bedingung *Event Gate Satisfied* = `NoTriesLeft`, *Invert* an, *Reach* This Person. Ein laufender Versuch wird nicht gezählt (Abfragen lesen beendete Versuche), also sieht der Lernende im ersten Versuch "Attempt 1 of 3". Die neue Runde des Trainers (Schritt 7) gibt allen wieder drei neue Versuche. Count schlägt nie fehl (0 ohne Einträge), deshalb ist kein *Use Empty Value* nötig. Das Gate gilt je Person (der Check-Tab warnt, `event-gate-local-source` — lass es so): steuere damit nur die Bedienelemente dieser Person.

*Stolperfallen:* Der Done-Druck ist eine Änderung — ein abgelehntes `RecordValue` (Store voll, Limit) lässt einen Key fehlen und `F_Pct` bleibt aus; zeige On Change Denied und On Compute Failed auf dem Panel des Lernenden. Ändere einen Ausdruck, behalten die alten Einträge ihre alten Zahlen: erhöhe *Schema Version*. Das "Passed"-Gate gilt **je Person** (eine Mine-Abfrage gilt nur für dieses Gerät): steuere damit lokale Dinge (ein Panel, einen Ton), keinen networked Setter. Verdrahte Done nicht als networked Button zusammen mit den Selectors (der Store läuft einmal für den Drückenden, die Selectors würden auf jedem Gerät weiterschalten).

<a id="team-race"></a>

## 7.20 Ein Teamrennen: Punkte je Person, Teamtafel, das erste Team bis N gewinnt

*Ziel:* Personen treten Rot oder Blau bei und drücken +1; jeder Punkt gehört der Person, das Team ist das Badge, das sie gerade hält (ein Teamwechsel nimmt die Punkte mit); eine Tafel reiht die Teams, das Licht des führenden Teams brennt, ein Gleichstand schaltet ein "Tie"-Licht, das erste Team bei 5 gewinnt und das +1 sperrt; ein Reset startet das nächste Spiel.

*Warum diese Teile:* Group Value: Punkte gehören der Person. Group Ranking: Teams sind die Badges, die gerade gehalten werden, der Führende wird auf jedem Gerät berechnet. *Fire Once*-Gates unter einer Reset Area mit *Ordered Reset*: der Sieg löst nur einmal je Reset aus.

1. **Teams:** Zwei Player Badges (README `#player-badge`) `red` und `blue`, *Group* `team` (eine Person ist jeweils in einem Team), *Max Holders* 0. Join- und Leave-Buttons wie in → [Rezept `team-game`](#team-game) Schritt 1 (Networked, unter einer Badge Visibility (README `#badge-visibility`)).
2. **Punkte je Person:** Ein Group Value (README `#group-value`) `Points` — Start Value 0, Min 0, Max 99, *Integer* an, *Who Counts* = Who Set A Value, *Keep When Left* aus.
3. **Ein +1-Button für alle:** Ein Button `+1` (Button-Modus, *Networked* an) unter einem Interaction Scope (README `#interaction-scope`) mit *Badges* = red und blue (*Usable For* Holders), damit nur Personen in einem Team drücken können. On Clicked → `Points` `AddMine(1)`. Ein networked Druck zählt für die Person, die gedrückt hat.
4. **Die Tafel:** Ein TextMeshPro `Board` und daneben ein Group Ranking (README `#group-ranking`): *Group Value* = `Points`, *Rows* = Teams, *Teams* = red (*Label* "Red") und blue (*Label* "Blue"), *Team Value* = Sum, *Order* = Best First, *Hide Empty* an, *Max Rows* 2, *No Rows Text* "No points yet". On Text Changed → der TextMeshPro *text* (Dynamic string).
5. **Lichter:** Ein Lichtobjekt je Team, nur aktiv, solange sein Team führt: Teams → red On Leading → `SetActive(true)`, On Not Leading → `SetActive(false)` (dasselbe für blue). Ein `Tie`-Licht: On Tie → `SetActive(true)`, On No Tie → `SetActive(false)`. Schreibe auf das Schild, dass die Lichter "führt" bedeuten, nicht "ist im Team".
6. **Der Sieg:** Ein Synced Selector `Winner` (Option 0 leer, Option 1 "Red wins", Option 2 "Blue wins"). Je Team ein Event Gate (README `#event-gate`) (*All Of*, *Fire Once*) mit zwei Eingängen: Source = das Group Ranking, State *Leader is team N*, Team 1 für red (2 für blue), und Source = das Group Ranking, State *Top value at least*, Limit 5. On Satisfied → `Winner.Select(1)` (blue: `Select(2)`). Baue beide Gates **vor** dem nächsten Schritt.
7. **Das +1 nach dem Sieg sperren:** Füge am Interaction Scope aus Schritt 3 zwei Bedingungen *Event Gate Satisfied* hinzu, eine je Sieg-Gate, beide mit *Invert* an.
8. **Die Tafel der Personen (optional):** Ein zweites TextMeshPro `Players` und ein zweites Group Ranking: *Rows* = Persons, *Person* = You Only, *Hide Zero* an, *Max Rows* 3, *No Rows Text* "-". Die eigene Zeile sagt "You".
9. **Ein neues Spiel:** Eine Reset Area (README `#reset-area`) über der ganzen Station mit **Ordered Reset an** und **Keep Player Badges an** (die Teams bleiben). Sie enthält den Group Value, die Gates und den Selector. Ein Reset-Button → On Clicked → die Reset Area `ResetAll()`: die Punkte sind zurück auf 0, die Tafel zeigt "No points yet", der Sieger ist weg und die Gates sind wieder bereit.

*Variante: Top 5 Personen* — nur Schritt 8, mit *Max Rows* 5 und einem größeren Schild: keine Teams nötig, keine Badges.

*Variante: wenigste Fehler* — ein Group Value `Errors` statt `Points`, das Group Ranking mit *Lowest First* und *Hide Empty* an; der Sieg allein über *Leader is team N* (kein *Top value*-Eingang), zum Beispiel nach der letzten Frage.

*Stolperfallen:* Eine Person, die geht, nimmt ihre Punkte aus ihrem Team mit (nimm → [Rezept `team-game`](#team-game), wenn die Punkte bleiben sollen); ein Gleichstand bei 5 heißt keinen Sieger bis zum nächsten Punkt; die Reset Area braucht **Ordered Reset**, sonst kann der Sieg nach einem Reset ein zweites Mal auslösen; der +1-Button ruft `AddMine` nur aus On Clicked — nie aus einem State-Event (README `#group-value-pitfalls`, README `#group-ranking-pitfalls`).

<a id="tournament-rounds"></a>

## 7.22 Ein Turnier mit Zeitlimit in Runden

*Ziel:* Der Trainer öffnet Runde 1, 2, 3 …; Spieler treten einer Runde bei, sammeln 90 Sekunden Punkte, und beim Zeitablauf werden die Punkte jedes Spielers mit seinem Versuch gespeichert. Eine Tabelle zeigt diese Runde, eine zweite das beste Ergebnis jedes Spielers über alle Runden, und ein Schild sagt "Round 3".

*Warum diese Teile:* Der Record Store (README `#record-store`) hält einen Versuch je Spieler (One Per Person) und stempelt ihn mit der Runde (`StartNewRound()`); die Punkte liegen während der Runde in einem Group Value (README `#group-value`), weil der Store Werte erst am Ende aufnimmt.

1. **Der Store:** Ein Record Store (README `#record-store`) `Tournament`, *Concurrent Attempts* One Per Person, *Max Records* 60.
2. **Die Punkte:** Ein Group Value `Points` — Min 0, Max 999, *Integer* an, *Who Counts* Who Set A Value. Die eigenen Bedienelemente des Spiels (ein +1-Button, On Hit eines Hit Target wie in → [Rezept `shooting-top`](#shooting-top)) → `Points` `AddMine(1)` / `IncrementMine()` — nur aus On Clicked oder einem Ein-Geräte-Moment.
3. **Die Uhr:** Ein Synced Timer (README `#synced-timer`) `RoundClock`, Countdown, *Duration* 90, *Save With Session* aus; ein Timer Display (README `#timer-display`) zeigt ihn.
4. **Die Buttons des Trainers** (*Networked* an, unter einer Role Visibility (README `#role-visibility`)): **New round** → On Clicked: `Tournament` `StartNewRound()`, `Points` `ResetAll()`, `RoundClock` `ResetTimer()`. **Go** → `RoundClock` `StartTimer()`. **End round** → `Tournament` `AbortAll()` (nur für Übriggebliebene, Schritt 7).
5. **Beitreten:** Ein Join-Button (*Networked* aus) → `Tournament` `Begin()` — nach New round, damit der Versuch die neue Runde trägt. Sperre ihn, solange die Uhr läuft: Join liegt unter einem Interaction Scope (README `#interaction-scope`) mit der Bedingung *Event Gate Satisfied* → ein Gate `ClockRunning` (Quelle `RoundClock` *Running*); *Invert* an an der Bedingung des Scopes, damit das Gate weiter "die Uhr läuft" bedeutet.
6. **Nur in der eigenen Runde spielen:** Die Bedienelemente des Spiels liegen unter einem Interaction Scope mit der Bedingung *Event Gate Satisfied* → ein Gate `MyRoundLive`, *All Of*: Eingang 0 `Tournament` *This person's attempt is running*, Eingang 1 `RoundClock` *Running*; *Reach* der Bedingung This Person. Der Check-Tab warnt bei `MyRoundLive` (`event-gate-local-source`) — lass es so.
7. **Zeit ist um:** `RoundClock` On Completed → `Tournament` `RecordValue(Points)`, dann `Tournament` `CompleteAll()` (App ab API-Level 6, README `#app-version`). Der Moment läuft auf jedem Gerät, und jeder Aufruf wirkt für die eigene Person dieses Geräts: das Gerät jedes Spielers speichert **seine** Punkte und beendet **seinen** Versuch, im Moment des Aufrufs. `CompleteAll()` ist still, wo es keinen Versuch gibt; auf dem Gerät eines Zuschauers gibt nur `RecordValue(Points)` ein On Change Denied `no-attempt` je Zeitablauf — harmlos. Ein Spieler, dessen Gerät den Moment nicht ausführt (Headset schläft, Wiedereintritt in dieser Sekunde), bleibt nicht offen: der Host beendet, was noch offen ist, etwa 1.5 s später, mit derselben Endzeit und den bis dahin gespeicherten Werten (ohne das letzte `RecordValue` dieses Spielers). Vor API-Level 6 nimm stattdessen `Complete()` (zwei On Change Denied je Zuschauer, der Check-Tab warnt mit `record-per-person-mark-state`; ein Spieler, der den Moment verpasst hat, behält einen laufenden Versuch, bis das End round des Trainers → `AbortAll()` ihn als abgebrochen beendet, ohne Punkte).
8. **"Round N":** Ein Value Display (README `#value-display`) (Prefix `Round `) ← `Tournament` On Round Changed → `SetNumber`.
9. **Die Tabellen:** Eine Record Table (README `#record-table`) `This round`: *Rows* All, *Rounds* Current, Sort Highest Value First, *Sort Key* `Points`, *Completed Only*, Spalten Place, Person, Value `Points`. Eine zweite `Best`: *Rows* Best Per Person, *Rounds* All, Sort Highest Value First, *Sort Key* `Points`, *Completed Only*, *Show My Row When Cut*, Spalten Place, Person, Value `Points`. Während der Runde zeigt ein Group Ranking (README `#group-ranking`) (*Rows* Persons, *Hide Zero*, *Max Rows* 5) auf `Points` die Live-Reihenfolge.

*Varianten:* **Ein Bonus oder eine Strafe in der gespeicherten Wertung** — *Computed At Complete* an `Tournament`, Key `score`, Expression `value("Points", 0) * 10 - marks("foul") * 5` (ein Foul-Button → `Mark("foul")`, *Networked* aus), und beide Tabellen nach `score` sortiert (README `#record-store-computed`). **Eine Runde, die einfach endet** — braucht eine Runde mit Zeitablauf keine Wertung, nimm On Completed des Timers → `AbortAll()` statt Schritt 7 (der Check-Tab hält das für in Ordnung; ein abgebrochener Versuch berechnet nichts). Mit *Computed At Complete* kommt die Wertung durch `CompleteAll()` gleich heraus.

*Stolperfallen:* Verdrahte On Change Denied dieses Stores **nicht** mit einem Ton oder einem Feedback (README `#feedback`): das Gerät jedes Zuschauers bekommt bei jedem Zeitablauf `no-attempt`. `StartNewRound()` nur aus einem Button, nie aus einem State-Event (README `#record-store-rounds`). Ein Join **vor** New round gehört zur alten Runde. Ein Punkt, der etwa eine Sekunde um New round (`ResetAll()`) gewertet wird, geht verloren. Ein voller Store lehnt Join ab (On Begin Denied): verdrahte On Full mit einem Hinweis für den Trainer und schaffe Platz mit `DeleteOldest()` — `ClearAll()` setzt auch die Runde auf 0 zurück. Die Dauer dieser Versuche läuft ab Join, nicht ab Go: lass die Duration-Spalte weg. Bei vielen Spielern stauen sich die Schreibvorgänge beim Zeitablauf ein bis zwei Sekunden, bevor die Tabellen sich füllen.

<a id="leader-crown"></a>

## 7.23 Eine Krone für den Führenden

*Ziel:* Wer die meisten Punkte hat, trägt eine Krone über dem Kopf — alle sehen sie, sie wechselt sofort zum nächsten Führenden, und niemand trägt sie, solange zwei Personen die Führung teilen oder niemand gepunktet hat.

*Warum diese Teile:* "Ich führe" gilt je Person — *My place* des Group Ranking, gelesen von einer Formel; die Krone muss von allen an dieser Person gesehen werden — ein Player Badge (README `#player-badge`), das sie nimmt, gezeigt von Attach To Player (README `#attach-to-player`).

1. **Die Punkte:** Ein Group Value (README `#group-value`) `Points` (wie in → [Rezept `team-race`](#team-race) oder → [Rezept `shooting-top`](#shooting-top)).
2. **Das Ranking:** Ein Group Ranking (README `#group-ranking`) `Players` auf `Points`, *Rows* Persons, *Hide Zero* an (niemand führt mit 0).
3. **"Bin ich es?":** Eine Value Formula (README `#value-formula`) `IAmFirst`, Mode Continuous, Round Digits 0, Ausdruck `myplace = 1`; Zeile `myplace` ← `Players` · My place. Sie gilt absichtlich **nur für dieses Gerät**: jedes Gerät fragt nach seiner eigenen Person.
4. **Die Entscheidung:** Ein Event Gate (README `#event-gate`) `CrownMe`, *All Of*: Eingang 0 Source `IAmFirst`, State *Formula value is at least*, Limit 1; Eingang 1 Source `Players`, State *Leader is team N*, Team 1 (mit *Persons*: eine Person führt allein — ein Gleichstand gibt keine Krone). Der Check-Tab warnt (`event-gate-local-source`) — lass es so.
5. **Das Badge:** Ein Player Badge `crown`, *Max Holders* 0, keine *Group* (es darf kein Team-Badge ersetzen). `CrownMe` On Satisfied → `crown` `GiveToMe()`; On Unsatisfied → `crown` `TakeFromMe()`. Set-Aufrufe aus einem State-Event: jedes Gerät gibt oder nimmt das Badge für seine eigene Person, späte Einsteiger eingeschlossen.
6. **Die Krone:** Dein Kronenmodell mit einem Attach To Player (README `#attach-to-player`), *Anchor* Head, *Offset Position* y 0.3, *Badge* = `crown`, *Apply To* Everyone.

*Varianten:* **Das führende Team trägt sie** — je Team ein Gate `RedCrown`, *All Of*: `Players` (hier *Rows* Teams) *Leader is team N* Team 1, und das Badge `red` *This person holds it* → On Satisfied / On Unsatisfied → `crown` `GiveToMe()` / `TakeFromMe()`; dasselbe für blue mit Team 2. **Die Top 3 bekommen einen Ring** — `myplace >= 1 and myplace <= 3` und ein zweites Badge mit einem Attach To Player an Root.

*Stolperfallen:* Du siehst deine eigene Krone nicht (dein eigener Kopf ist für deine Kameras ausgeblendet, README `#attach-to-player-pitfalls`); zeige "You lead!" aus `crown` On Local Gained / On Local Lost auf einem Panel. Nimm *Tie* nicht in die Formel (`myplace = 1 and tie = 0`): das mischt einen Wert dieses Geräts mit einem gemeinsamen (`formula-local-in-shared`) — der zweite Eingang des Gates leistet dasselbe. Gib dem Badge nicht *Max Holders* 1: das `GiveToMe()` des neuen Führenden kann vor dem `TakeFromMe()` des alten ankommen und wird abgelehnt. Löst sich ein Gleichstand, folgt die Formel dem Ranking einen Frame später: das Gate des alten Führenden ist für diesen Frame erfüllt, deshalb können On Local Gained / On Local Lost einmal aufblitzen — der Endzustand stimmt; verdrahte keinen Ton damit.

<a id="shooting-top"></a>

## 7.24 Treffer je Person zählen mit Bestenliste, Zeitlimit und Genauigkeit

*Ziel:* Eine Runde von 60 Sekunden an einer Reihe von Platten: jeder Treffer zählt für den Schützen, eine Tafel zeigt die Top 5, jeder Schütze sieht seine eigenen Treffer und seine Genauigkeit, die Platten klingen beim Treffer und stehen nur, solange die Runde läuft.

*Warum diese Teile:* Treffer werden auf dem Gerät des Schützen entschieden — Hit Target (README `#hit-target`) On Hit → der eigene Eintrag des Schützen in einem Group Value (README `#group-value`); das Group Ranking (README `#group-ranking`) macht aus diesen Einträgen ohne Namen eine Top 5.

1. **Die Schussgeräte:** Grabbable Spawners (README `#grabbable-spawner`) mit *Enable Use*, an jedem Modell eine Hit Source (README `#hit-source`) (Mode Ray, *Shoot On Use* an, *Cooldown* 0.3). Hit Source On Scored → eine Tool Vibration (README `#tool-vibration`) `Pulse()`.
2. **Die Platten:** Unter einem Eltern-Objekt `Plates` hat jede Platte ein Hit Target (*Targets* This Object) und ein Feedback (README `#feedback`) an ihrem sichtbaren Modell. Plate On Hit Effect → dieses Feedback `PlaySuccess()` (jedes Gerät, an der Platte).
3. **Die Wertung:** Group Values `Hits` und `Shots` — Min 0, Max 999, *Integer* an, *Who Counts* Who Set A Value. On Hit jeder Platte → `Hits` `IncrementMine()` (es läuft auf dem Schützen). On Shot jeder Hit Source → `Shots` `IncrementMine()` (das Gerät des Schützen).
4. **Die Runde:** Ein Synced Timer (README `#synced-timer`) `Clock`, Countdown 60, *Save With Session* aus (eine wiederhergestellte Fahrt zählt als angekommen, README `#ride-area`, also würde eine gespeicherte Runde ohne ihre Fahrt weiterlaufen), mit einem Timer Display (README `#timer-display`). Ein Start-Button (*Networked* an) → On Clicked: `Hits` `ResetAll()`, `Shots` `ResetAll()`, `Clock` `Restart()`.
5. **Platten nur, solange es läuft:** Ein Event Gate (README `#event-gate`) `Live` mit einem Eingang, Source `Clock`, State *Running* → On Satisfied → `Plates` `SetActive(true)`, On Unsatisfied → `Plates` `SetActive(false)`. Eine verborgene Platte kann nicht getroffen werden, also zählt vor Start und nach der Zeit nichts.
6. **Die Top 5:** Ein Group Ranking auf `Hits`: *Rows* Persons, *Person* You Only, *Hide Zero* an, *Max Rows* 5, *No Rows Text* "No hits yet" → On Text Changed → der *text* des TextMeshPro der Tafel.
7. **Meine Zahlen:** Eine Value Formula (README `#value-formula`) `Accuracy`, Mode Continuous, Ausdruck `if(shots > 0, hits / shots * 100, 0)`, Zeilen `hits` ← `Hits` · This person's value, `shots` ← `Shots` · This person's value, Round Digits 0, Format `0`, Prefix `Accuracy `, Suffix ` %` → On Text Changed → ein Text am Stand. Jedes Gerät zeigt die Genauigkeit seiner eigenen Person.

*Varianten:* **Umlegbare Platten** — ein Event Gate je Platte mit der Quelle *Hit at least N times* (N = 3) und einer Reset Area (README `#reset-area`) über `Plates`, zurückgesetzt vom Start ([Anwendungsfälle `hit-target`](../anwendungsfaelle.sdk.md#hit-target-use-cases)). **Eine Krone für den besten Schützen** — → [Rezept `leader-crown`](#leader-crown) auf `Hits`. **Ergebnisse über Runden behalten** — mach daraus ein Turnier (→ [Rezept `tournament-rounds`](#tournament-rounds)) mit `Hits` als Punkten.

*Stolperfallen:* Werte aus **On Hit** (der Schütze), nie aus On Local Hit oder On Hit Effect — der Check-Tab warnt (`hit-score-from-local-hit`, `hit-step-from-effect`). Mische in `Accuracy` keinen Wert dieser Person mit einem gemeinsamen (Treffer je Sekunde mit *Elapsed s* der `Clock` ist gemischt: `formula-local-in-shared`). Treffer werden vom Gerät des Schützen übernommen: gut für Spaß, nicht für Preise (README `#hit-target-pitfalls`). Teste mit zwei verschiedenen Konten — ein Konto auf zwei Geräten ist eine Person.

<a id="team-points-stay"></a>

## 7.32 Teampunkte, die beim Team bleiben, wenn jemand geht

*Ziel:* Zwei Teams sammeln Punkte; eine Person, die geht oder das Team wechselt, nimmt ihre Punkte nicht aus der Summe des Teams mit. Ein Schild zeigt die Punkte jedes Teams und wer führt.

*Warum diese Teile:* Ein Group Ranking (README `#group-ranking`) liest die Badges, die Personen gerade halten, deshalb gehen die Punkte eines Gehenden mit (README `#group-ranking-multiplayer`) — außer *Keep When Left* ist am Ranking **und** an seinem Group Value (README `#group-value`) an (kein *Badge*; App ab API-Level 6, README `#app-version`): dann bleibt ein Gehender in dem Team, das er zuletzt hielt, und du brauchst weder dieses Rezept noch einen Group Value je Team. Dieses Rezept bleibt für eine Tafel ohne Ranking, für eine ältere App und für Hit Targets je Team. Ein Group Value *je Team* mit *Keep When Left* an und **ohne Badge** behält jeden Eintrag einer Person, die gegangen ist, und zählt ihn in seiner Summe (README `#group-value-multiplayer`). Ein Badge würde eine gegangene Person fallen lassen, deshalb muss es leer bleiben; das Team entscheidet sich dadurch, in welchen Group Value die Punkte einer Person gehen.

**Teile**
- Zwei Player Badges (README `#player-badge`) `red` und `blue`, *Group* `team`, *Max Holders* 0, mit Join-Buttons wie in → [Rezept `team-race`](#team-race) Schritt 1.
- Zwei Group Values `PointsRed` und `PointsBlue`: Min 0, Max 999, *Integer* an, *Who Counts* Who Set A Value, **kein *Badge***, ***Keep When Left* an**; *Save With Session* an, wenn die Punkte die Sitzung überleben sollen.
- Ein +1-Button je Team (Button-Modus, *Networked* an), jeder unter einem Interaction Scope mit *Badges* = dem Badge dieses Teams und *Usable For* Holders. Oder ein Schießspiel: ein Hit Target je Team an den Platten dieses Teams, *Ignore Shooter Badges* = das Badge des anderen Teams.
- Ein Value Display (README `#value-display`) je Team und, für "Red leads by 3", eine Value Formula `r - b` mit zwei Zeilen *Sum* von `PointsRed` und `PointsBlue`.

**Verdrahtung**

| Event | Aufruf |
|---|---|
| Roter +1-Button, On Clicked | `PointsRed.AddMine(1)` |
| Blauer +1-Button, On Clicked | `PointsBlue.AddMine(1)` |
| Rotes Hit Target, On Hit (Schießvariante) | `PointsRed.IncrementMine()` |
| `PointsRed` On Sum Changed (float) | das rote Value Display `SetNumber` (*Dynamic float*) |
| `PointsBlue` On Sum Changed (float) | das blaue Value Display `SetNumber` (*Dynamic float*) |
| Reset des Trainers | eine Reset Area über dem Spiel `ResetAll()` (leert beide Group Values) |

*Das erste Team bis N:* je Team ein Event Gate (*Fire Once*) mit der Quelle Group Value *Sum at least* N unter einer Reset Area mit *Ordered Reset* (→ [Rezept `team-race`](#team-race) Schritt 6).

**Was jede Person sieht**

| Wer | Sieht |
|---|---|
| Alle | dieselben zwei Summen |
| Eine Person, die geht | ihre Punkte bleiben in der Summe ihres Teams |
| Wer zurückkommt | der Eintrag zählt wie zuvor; die nächsten Punkte gehen an das Team, für das die Person jetzt spielt |
| Wer das Team wechselt | schon erzielte Punkte bleiben in der Summe des alten Teams; neue Punkte gehen an das neue |
| Der Host geht | nichts: die Einträge sind Raumzustand, einer je Person |
| Eine gespeicherte Sitzung | mit *Save With Session* an werden die Summen unter gehashten Konto-IDs gespeichert und die nächste Sitzung startet damit |

*Stolperfallen:* Die +1-Buttons rufen `AddMine` nur aus On Clicked (README `#group-value-pitfalls`). Eine Person ohne Team hat keinen +1-Button; zwei Group Values sind die ganze Buchführung, also folgen die Punkte einer Person dem Button oder Hit Target, das sie benutzt hat, nicht ihrem Badge. *Keep When Left* behält höchstens 100 Personen je Group Value; darüber werden die ältesten gegangenen Einträge verworfen. Der Check-Tab vermerkt die Raumkosten jedes Group Value mit *Keep When Left* (`group-keep-budget`, Info). Mit einem Group Value für alle und einem Group Ranking *Teams* darüber schalte *Keep When Left* an beiden an, und das Ranking behält die Teams (README `#group-ranking-multiplayer`).

<a id="capture-the-flag"></a>

## 7.34 Objekte zwischen Zonen tragen, je Team zählen und zurücksetzen

*Ziel:* Rot und Blau bewachen je ein Objekt an ihrer Basis; ein Spieler trägt das Objekt des anderen Teams zur eigenen Basis und erzielt einen Treffer; die Objekte gehen zurück, eine Tafel zeigt die Treffer, und Schussgeräte aus → [Rezept `laser-tag`](#laser-tag) lassen sich ergänzen. Spieler erzeugen Waffen und Hindernisse aus der Bibliothek; alles, was geteilten Zustand hält (Teams, Basen, Objekte, Tafel, Reset), ist ein Inhalt, eine Location oder ein Location Add-on.

*Warum diese Teile:* Ein Objekt muss von allen greifbar sein und für die nächste Runde zurückgehen, also ist es ein Grabbable Spawner (README `#grabbable-spawner`) (ein platziertes Modell kommt nie zurück, README `#what-the-sdk-does-not-do`). Eine Basis ist eine Snap Drop Zone (README `#snap-drop-zone`), die nur das Objekt des anderen Teams per Tag annimmt. Der Treffer ist der Moment On Object Entered, der auf dem Gerät des Trägers läuft, also punktet ein Set-Aufruf je Person dort für den Träger; das *Badge* des Group Value stellt sicher, dass nur ein Mitglied dieses Teams punktet. Die Tafel ist ein Group Ranking (README `#group-ranking`) *Teams*.

**Teile**
- Player Badges (README `#player-badge`) `red` und `blue` in einer *Group* `team`, Join-Buttons hinter einer Badge Visibility (README `#badge-visibility`) (Everyone Else) → `GiveBalancedToMe()` für gleich große Teams (→ [Rezept `team-game`](#team-game)).
- Zwei Objekte: Grabbable Spawners `FlagRed` und `FlagBlue`, das Objektmodell als Kind mit einem Collider und einer Tag Component `ctf-flag-red` / `ctf-flag-blue`.
- Zwei Heimatplätze: Snap Drop Zones `HomeRed` (*Start Snapped* = `FlagRed`, *Allowed Tags* `ctf-flag-red`) und `HomeBlue`.
- Zwei Abgabeplätze: Snap Drop Zones `CaptureRed` an der roten Basis mit *Allowed Tags* `ctf-flag-blue`, und `CaptureBlue` an der blauen Basis mit `ctf-flag-red`.
- Wertung: Group Values (README `#group-value`) `RedCaptures` (*Badge* red, *Integer*, *Keep When Left* an) und `BlueCaptures` (*Badge* blue); ein Group Ranking *Teams* auf einem Schild, *Team Value* Sum, On Text Changed → der Text des Schilds; ein Event Gate (README `#event-gate`) *Top value at least N* → ein Siegerpanel (ein Synced Selector `Result`), oder ein Synced Timer, der die Runde beendet.
- Rückgabe: ein Synced Delay (README `#synced-delay`) `FlagReturn` (*Seconds* 3) und eine Reset Area (README `#reset-area`) `FlagReset` nur über den beiden Spawnern und den vier Zonen (*Ordered Reset* an).
- Ein Rundenreset: eine Reset Area über allem mit *Keep Player Badges* an und einem Hold-Button für das Personal (→ [Rezept `hold-to-confirm`](steuerung.sdk.md#hold-to-confirm)).

**Verdrahtung**

| Event | Aufruf |
|---|---|
| `CaptureRed` On Object Entered | `RedCaptures.IncrementMine()`, `FlagReturn.StartDelay()` |
| `CaptureBlue` On Object Entered | `BlueCaptures.IncrementMine()`, `FlagReturn.StartDelay()` |
| `FlagReturn` On Elapsed | `FlagReset.ResetAll()` |
| `RedCaptures` / `BlueCaptures` On Sum Changed | (vom Group Ranking gelesen; nichts zu verdrahten) |
| Sieger-Gate On Satisfied | `Result.Select(1)` oder `Result.Select(2)`; `Feedback.PlaySuccess()` |

**Was jede Person sieht**

| Wer | Sieht |
|---|---|
| Der Träger | das Objekt in der Hand; an der Basis zählt der Treffer auf seinem Gerät und die Tafel aller bewegt sich |
| Alle | wo beide Objekte sind (Raumobjekte), die Tafel, die Objekte, die drei Sekunden nach einem Treffer zurückgehen |
| Ein später Einsteiger | die Objekte, wo sie jetzt sind, die bisherigen Treffer, das eigene Team, sobald ein Badge genommen wird |
| Eine Person, die geht | ihre Treffer bleiben in der Zahl des Teams (*Keep When Left*) |

**Mit Schussgeräten:** Füge → [Rezept `laser-tag`](#laser-tag) Schritte 2 bis 7 hinzu. Die Schussgeräte können Spawnable Objects sein, die Personen platzieren (eine Hit Source am Modell); die People Hit Targets, Trefferpunkte und der Auszeit-Ort bleiben im Add-on.

*Stolperfallen:* Ein getroffener Träger behält das Objekt — nichts im SDK nimmt ein Objekt aus einer Hand; muss ein Treffer das Objekt fallen lassen, teleportiere die getroffene Person samt Objekt zum Auszeit-Ort und lass die Rückgabe-Verzögerung es zurückbringen, und sag es deinem RAUM-Kontakt (ein "drop on hit"-Aufruf steht auf der Liste des SDK). Ein roter Spieler, der das rote Objekt in `CaptureBlue` trägt, punktet nicht: `BlueCaptures` zählt nur blaue Badges — der Tag-Filter an der Zone und das Badge am Wert sind die beiden Prüfungen. Werte nicht aus On Snapped: es ist State und läuft auf jedem Gerät.
