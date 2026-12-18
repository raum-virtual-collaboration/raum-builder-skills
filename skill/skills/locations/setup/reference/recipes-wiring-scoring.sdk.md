# Rezepte — Verdrahtung ohne Script und Wertung (Creator SDK)

- **Wofür:** Praxiserfahrung zu Verdrahtungsmustern ohne Script sowie zu Wertung und Highscore.
- **Wer liest das:** `raum-interaction` bei Reset, Latch, Run-Start und Highscore.
- **Rang:** Verdrahtungs-Referenz, nie Layout: die Rezepte zeigen, wie Komponenten verbunden werden; Raumidee, Stationen und Aussehen stammen aus `Konzept.md`, nie aus einem Rezept oder einer SDK-Beispielszene.

## Verdrahtungsmuster ohne Script

Host-Verhalten nicht getestet (UNVERIFIED).

- **Einmal-Reveal als Latch:** Ein Toggle-Zustand (`activeWhenOn`) oder `OnReachedRest → Select(0)` springt bei einem Doppeltreffer (prellender Ball) oder einer zurückkippenden Wippe zurück und versteckt das Objekt wieder. Stattdessen: Toggle `OnToggleOn → SyncedSelector.Select(1)` **ohne Rückkante**, das Flag unter einer Reset Area. Zustands-Flags ohne sichtbaren Knopf sind ein Synced Selector mit 2 Optionen (Start Selection 0), nie versteckte Buttons. Das Muster steht jetzt als [Rezept `once-only-reveal`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#once-only-reveal); der ganze Parcours (sammeln, einrasten, Tor öffnet, Zeit, Fehler) als [Rezept `puzzle-run`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#puzzle-run).
- **Run-Start an *On Attempt Started*:** *On Local Gained* des Player Badges ruft nur `Begin()`. `ResetAll()` (als erster Listener), Timer-`Restart()` und Zustands-Flags hängen an *On Attempt Started* des Record Stores, *On Begin Denied* → `TakeFromMe()` und Hinweis (README `#record-store-pitfalls`). Hängt man alles an *On Local Gained*, starten bei vollem Speicher die Uhren für einen Versuch, den es nicht gab. *On Reset* der Reset Area dafür nicht verwenden: es läuft auf allen Geräten, ein `Begin()` daraus verletzt R10.
- **Geltungsbereich der Reset Area:** Quest-Objekte (Altäre, Edelsteine) liegen darunter, sonst werden sie nicht freigegeben. Der Run-Zustand (Timer, Badge, Records, Scoring) liegt ebenfalls darunter und wird vom Reset ausgenommen — *Keep Record Stores* / *Keep Player Badges* an der Reset Area oder eine Keep On Reset, sonst löscht `ResetAll()` am Run-Start die laufende Wertung: README `#reset-area-keep`. Außerhalb liegt nur, was alle Stationen teilen. Ein Fall legte den Run-Zustand noch außerhalb (vor den Keep-Einstellungen).
- **Animator-Property-Pfade** (z. B. `AudioSource.m_Pitch`) per `AnimationUtility.GetAnimatableBindings` ermitteln, nicht raten.

## Wertung und Highscore

Was der Record Store kann: README `#record-store`; Ergebnisse als Tabelle: README `#record-table`.

- **Rezepte in der README:** Teamspiel mit Punktestand [Rezept `team-game`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#team-game), Quiz mit Auswertung [Rezept `quiz`](../../../interactive-assets/interactions/reference/rezepte/quiz-und-abfragen.sdk.md#quiz), Bestenliste aus dem Parcours [Rezept `puzzle-run`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#puzzle-run) (Record Table *Fastest First*, Fehler als *Mark Count*). Der Rang kommt immer aus der Dauer oder einem Wert; die Strafzeit unten ist der Projekt-Workaround, wenn Punkte in die gespeicherte Zeit sollen.
- **Überholt (aktuelle RAUM-App):** Punkte und Zeit verrechnet jetzt *Computed At
  Complete* im Record Store (`score + if(duration < 120, 5, 0)`, Zeitbonus möglich) bzw. live eine Value Formula; eine
  Bestenliste pro Person ist Record Table *Rows* Best Per Person (Abschnitt „Rechnen, Rangliste und Rückmeldung“ in [recipes-formula-ranking-feedback.sdk.md](recipes-formula-ranking-feedback.sdk.md), README
  `#record-store-computed`, `#record-table-best`). Die Strafzeit unten bleibt nur für Bundles, die auf Apps laufen
  müssen, die diese Teile nicht kennen (README `#app-version`).
- **Punkte als Strafzeit (Workaround für Apps ohne Value Formula):** Der Record Store misst Echtzeit, Arithmetik zwischen Werten gab es nicht. Ein Fall rechnet fehlende Edelsteine in Zeit um: ein Countdown-Timer je fehlendem Edelstein (10 s, Nutzerentscheidung), die Run-Uhr pausiert, die Strafzeit läuft sichtbar ab, danach `Complete()`. Ein Zeitbonus ist so nicht möglich.
- **Scoring-Anzeige (Workaround für Apps ohne Value Formula; sonst Value Formula → Value Display / *Computed At Complete* + *Highest Value First*, README `#value-formula`, `#record-store-computed`):** Synced Selector mit 7 Optionen, Index = Anzahl Edelsteine, gesetzt aus Snap Zone Group *On Count Changed* (dynamic int). „Letzte Zeit“ aus *On Last Duration Changed* → Timer Display `SetSeconds`, nicht als eingefrorene Stoppuhr: Run-Uhren und Run-Flags haben *Save With Session* aus, sonst laufen sie nach dem Laden weiter, während der Versuch als abgebrochen zurückkommt.
- **Rang nur aus der Dauer (Workaround für Apps ohne Computed At Complete; sonst Rang nach berechnetem Wert: *Computed At Complete* + *Highest Value First*, README `#record-store-computed`):** Wer Punkte in die gespeicherte Zeit bringen will, bleibt beim Strafzeit-Countdown vor `Complete()`. Zusätzlich die Punktzahl unter *Record At Complete* (Synced Value `Gems`) und eine Marke (`goal`) ablegen, damit ein späterer Leser Laufzeit, Strafe und Wert getrennt sieht. Rang- und Anzeigeverhalten im Host: UNVERIFIED.
- Die frühere Aussage „Highscore nicht baubar“ war falsch: Zeit-Highscores sind baubar, und die Tabellenanzeige ist die Record Table (README `#record-table`: Sort *Fastest First*, *Completed Only*, Spalten Place/Person/Duration).
