# Rezepte: Index

- **Wofür:** Einstieg in die Rezepte des Creator SDK: von einer Absicht (auf Deutsch) zur Datei und zum Anker mit der fertigen Verdrahtung.
- **Wer liest das:** Wer ein Interaktionsziel kennt und ein passendes Rezept als Ausgangspunkt sucht (`raum-interaction`).
- **README-Stand:** f3e1d7260 (API-Level 8), ursprüngliche Quelle README (seit f3e1d7260 nicht mehr dort, diese Datei ist maßgeblich) §7 (Rezepte, Einleitung und 35 Rezepte)

Ein Rezept ist eine Vorlage für die **Verdrahtung**, kein Plan für eine Location: Raumidee, Stationen und Aussehen kommen aus dem Konzept des Auftrags. Kopiere kein Rezept 1:1 in eine Lieferung; nimm die Bausteine, die Einstellungen und die Reihenfolge der Schritte und baue sie in den eigenen Entwurf ein. Wie du die Rezepte liest (Aufbau, Schritte, Prüfung): [So liest du die Rezepte](steuerung.sdk.md#recipes).

Findest du kein Rezept, geh den Weg von der Absicht zum Baustein: [absicht-zu-baustein.sdk.md](../absicht-zu-baustein.sdk.md) (Ich will …, Welcher Baustein?, Welcher Baustein für welche Absicht). Beispiele und Fallen je Komponente stehen in [anwendungsfaelle.sdk.md](../anwendungsfaelle.sdk.md).

## Bedienung und Steuerung

Datei: [steuerung.sdk.md](steuerung.sdk.md)

| Absicht | Rezept |
|---|---|
| Bedienelemente, die nur der Operator benutzen kann, für alle sichtbar | [`operator-controls`](steuerung.sdk.md#operator-controls) |
| Eine zerstörerische Aktion erst nach Halten bestätigen | [`hold-to-confirm`](steuerung.sdk.md#hold-to-confirm) |
| Ein Regler oder Hebel, der Licht und Musik dimmt | [`fader`](steuerung.sdk.md#fader) |
| Etwas wird einmal enthüllt und bleibt enthüllt | [`once-only-reveal`](steuerung.sdk.md#once-only-reveal) |
| Ein Werkzeug, dessen Abzug allen seine Wirkung zeigt | [`trigger-tool`](steuerung.sdk.md#trigger-tool) |
| Laden oder Nachfüllen aus einem anderen Objekt (auch mit Snap Drop Zone) | [`load-from-object`](steuerung.sdk.md#load-from-object), [`load-after-snap`](steuerung.sdk.md#load-after-snap) |
| Ein Teil für einen unerreichbaren Ort (Trichter, hohe Buchse) | [`out-of-reach`](steuerung.sdk.md#out-of-reach) |
| Ein Shuttle zwischen zwei Plattformen mit Halte-Hebel je Plattform | [`shuttle-levers`](steuerung.sdk.md#shuttle-levers) |
| Farbvarianten eines Modells ohne duplizierte Meshes | [`colour-variants`](steuerung.sdk.md#colour-variants) |
| Per Event zurück zum Start (Portal, Respawn, am Ende alle nach Hause) | [`back-to-start`](steuerung.sdk.md#back-to-start) |

## Abläufe und Freischaltungen

Datei: [ablaeufe.sdk.md](ablaeufe.sdk.md)

| Absicht | Rezept |
|---|---|
| Bediener-Ablauf mit Zeitschritt und Ergebnistabelle (auch je Person) | [`training-station`](ablaeufe.sdk.md#training-station), [`training-per-person`](ablaeufe.sdk.md#training-per-person) |
| Teile sammeln, einsetzen, das Tor öffnet sich (Durchgang mit Zeit und Fehlern) | [`puzzle-run`](ablaeufe.sdk.md#puzzle-run) |
| Schritte in fester Reihenfolge mit Fehlerzählung und Zeit | [`escape-room`](ablaeufe.sdk.md#escape-room) |
| Sortieraufgabe mit Rückmeldung richtig / falsch | [`sorting`](ablaeufe.sdk.md#sorting) |
| Alle müssen bereit sein, bevor es losgeht | [`ready-check`](ablaeufe.sdk.md#ready-check) |
| Fortschrittsbalken für eine Station | [`progress-bar`](ablaeufe.sdk.md#progress-bar) |
| Tür, die ein Schlüssel öffnet, mit Ausgang von innen | [`key-door`](ablaeufe.sdk.md#key-door) |

## Quiz und Abfragen

Datei: [quiz-und-abfragen.sdk.md](quiz-und-abfragen.sdk.md)

| Absicht | Rezept |
|---|---|
| Quiz mit mehreren Fragen und einem Ergebnis | [`quiz`](quiz-und-abfragen.sdk.md#quiz) |
| Umfrage: jede Person vergibt eine Note, Durchschnitt und Beteiligung an der Wand | [`poll`](quiz-und-abfragen.sdk.md#poll) |
| Quiz je Person mit Teamwertung und Rangliste | [`quiz-teams`](quiz-und-abfragen.sdk.md#quiz-teams) |
| Quiz mit Countdown je Frage und Punkten je Frage | [`timed-quiz`](quiz-und-abfragen.sdk.md#timed-quiz) |

## Punkte, Teams und Wertung

Datei: [punkte-und-teams.sdk.md](punkte-und-teams.sdk.md)

| Absicht | Rezept |
|---|---|
| Ein Teamspiel mit gemeinsamer Anzeigetafel | [`team-game`](punkte-und-teams.sdk.md#team-game) |
| Treffer je Team zählen, mit Trefferpunkten und Auszeit | [`laser-tag`](punkte-und-teams.sdk.md#laser-tag) |
| Schaden je Person, abhängig vom Körperteil | [`damage-per-person`](punkte-und-teams.sdk.md#damage-per-person) |
| Wertung aus dem Record Store: Eingabe, Prozent vom Zielwert, „Passed“ | [`record-score`](punkte-und-teams.sdk.md#record-score) |
| Ein Teamrennen: Punkte je Person, Teamtafel, das erste Team bis N gewinnt | [`team-race`](punkte-und-teams.sdk.md#team-race) |
| Ein Turnier mit Zeitlimit in Runden | [`tournament-rounds`](punkte-und-teams.sdk.md#tournament-rounds) |
| Eine Krone für den Führenden | [`leader-crown`](punkte-und-teams.sdk.md#leader-crown) |
| Treffer je Person zählen mit Bestenliste, Zeitlimit und Genauigkeit | [`shooting-top`](punkte-und-teams.sdk.md#shooting-top) |
| Teampunkte, die beim Team bleiben, wenn jemand geht | [`team-points-stay`](punkte-und-teams.sdk.md#team-points-stay) |
| Objekte zwischen Zonen tragen, je Team zählen und zurücksetzen | [`capture-the-flag`](punkte-und-teams.sdk.md#capture-the-flag) |

## Räume, Ton und Anzeigen

Datei: [raum-ton-anzeige.sdk.md](raum-ton-anzeige.sdk.md)

| Absicht | Rezept |
|---|---|
| Zwei Räume, zwei Türen, Stimmen und Musik je Raum | [`two-rooms-music`](raum-ton-anzeige.sdk.md#two-rooms-music) |
| Ein berechneter Wert mit Live-Anzeige aus geteilten Eingaben (Preis, Budgetlampe) | [`configurator-price`](raum-ton-anzeige.sdk.md#configurator-price) |
| Handpositionen in Tonhöhe und Lautstärke übersetzen | [`theremin`](raum-ton-anzeige.sdk.md#theremin) |
| Ein Schild mit der Zahl der Personen in einem Raum | [`people-count`](raum-ton-anzeige.sdk.md#people-count) |

## Weitere Rezepte aus der Praxis

Aus echten Projekten, mit Regeln und Builder-Snippets; ergänzt die Rezepte, ersetzt sie nicht:

- [recipes-wiring-scoring.sdk.md](../../../../locations/setup/reference/recipes-wiring-scoring.sdk.md): Verdrahtungsmuster ohne Script, Wertung und Highscore.
- [recipes-formula-ranking-feedback.sdk.md](../../../../locations/setup/reference/recipes-formula-ranking-feedback.sdk.md): Value Formula, Record Store, Group Ranking, Teams und Rückmeldung.
- [recipes-hits.sdk.md](../../../../locations/setup/reference/recipes-hits.sdk.md): Hit Source und Hit Target auf Objekte und Personen.
- [recipes-per-person.sdk.md](../../../../locations/setup/reference/recipes-per-person.sdk.md): Reihenfolge, Ergebnis und Wert pro Person, Dinge an Personen.
- [recipes-persistence-teleport-snap-tags.sdk.md](../../../../locations/setup/reference/recipes-persistence-teleport-snap-tags.sdk.md): Persistenz ohne Script, Teleport-Ziele, Snap Drop Zone, Tags.
