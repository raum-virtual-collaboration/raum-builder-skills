# Rezepte — Rechnen, Rangliste und Rückmeldung (Creator SDK)

- **Wofür:** Praxiserfahrung zu Value Formula, Record Store, Group Ranking, Teams und Rückmeldung, mit Builder-Snippets.
- **Wer liest das:** `raum-interaction` bei Preisrechnern, Wertung, Ranglisten, Teams, Runden und richtig/falsch-Rückmeldung.
- **Rang:** Verdrahtungs-Referenz, nie Layout: die Rezepte zeigen, wie Komponenten verbunden werden; Raumidee, Stationen und Aussehen stammen aus `Konzept.md`, nie aus einem Rezept oder einer SDK-Beispielszene.

**Inhalt**

- Rechnen, Rangliste und Rückmeldung
-   Welches Teil
-   Praxiserfahrung (Beispielszene, Design- und Code-Review)
-   Builder-Snippet

## Rechnen, Rangliste und Rückmeldung

Stand der Prüfung: im Editor mit zwei Clients und Nachzügler ohne Fehler geprüft (Value Formula, Record Store mit Computed und Queries, Feedback mit Accept Wrong Parts, Group Ranking). Headset (Töne und Aufblitzen auf der
Quest, Lautstärke, Ruhefenster nach Rejoin, vier Personen in zwei Teams, Rezepte mit echten Lernenden) UNVERIFIED. Was
die Komponenten können: README `#value-formula` (mit `-sources`, `-grammar`, `-errors`, `-multiplayer`, `-use-cases`,
`-pitfalls`), `#feedback`, `#group-ranking` (mit `-multiplayer`), `#record-store-computed`, `#record-store-rounds`,
`#record-store-queries`, `#record-table-best`, `#snap-drop-zone-wrong-parts`, *Networked* unter `#synced-value`, Rezepte
[Rezept `configurator-price`](../../../interactive-assets/interactions/reference/rezepte/raum-ton-anzeige.sdk.md#configurator-price) (7.16), [Rezept `damage-per-person`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#damage-per-person) (7.17), [Rezept `record-score`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#record-score) (7.18),
[Rezept `sorting`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#sorting) (7.19), [Rezept `team-race`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#team-race) (7.20), Befunde `formula-*`, `feedback-*`, `group-team-*`,
`record-formula-*`, `record-rank-*`, `record-round-*`, `snap-wrong-*` unter `#check-findings`. Fehlt ein genannter Anker in der geladenen README: Abschnitt „Vorrang und Lesen“ in [sdk-working-rules.sdk.md](sdk-working-rules.sdk.md), Punkt 9.

**Welches Teil:** Entscheidung über „Bausteine kombinieren“ in [combining-blocks.sdk.md](combining-blocks.sdk.md) (A–E); ein falsches Teil soll einrasten und den Fehler zeigen → Snap Drop Zone *Accept Wrong Parts*.

- **Rechnen ohne Script = Value Formula.** Die frühere Grenze „Arithmetik zwischen Werten gibt es nicht“ (Strafzeit-
  Countdown in „Wertung und Highscore“ in [recipes-wiring-scoring.sdk.md](recipes-wiring-scoring.sdk.md), ein Synced Selector als Rechentabelle) ist überholt. Die Formel liegt auf einem
  **immer aktiven** Objekt (Stations-Root, Check `formula-inactive-at-start`), eine Formel je Ergebnis; angezeigt wird
  nur über ihre Events (*On Text Changed* → Text, *On Integer Changed* → `Select`), sie hat keine eigene Anzeige.
- **Keine Rückkopplung in *Continuous*:** die Events einer Formel ändern nie eine ihrer eigenen Quellen (*On Value
  Changed* → `SetValue` eines gelesenen Synced Value = `formula-cycle`, Fehler). „Alten Wert nehmen und ändern“ =
  *On Call* mit *Target*.
- **`Evaluate()` mit *Target* nur aus einem Moment:** *On Clicked* eines von Hand gedrückten Buttons oder *On Local …*
  (On Local Hit). Aus geteilten Zustands-Events (On Toggle On, On Satisfied, Group-Value-Events, On Value Changed eines
  Synced Value) schreibt jedes Gerät und jeder Nachzügler das Target noch einmal (`formula-evaluate-from-state`). Schaden
  aus *On Local Hit*, nie aus *On Hit* (dort schriebe das Gerät des Schützen dessen eigene HP, Rezept 7.17).
- **Geteilt oder pro Person:** eine Zeile mit einem „diese Person“-Wert (*This person's value*, *This person inside*,
  *This person holds it*, *Last hit part*, *My place*, eine Query mit *Who* Mine) oder einer Quelle mit *Networked* aus
  macht das Ergebnis pro Person. Richtig für das eigene Panel, falsch für eine geteilte Tür; nie in einen vernetzten
  Setter oder ein Gate mit *Fire Once* (`formula-local-in-shared`). Den Wert einer bestimmten anderen Person liest keine
  Formel: keine Lebenspunkte über fremden Köpfen (eine Attach-To-Player-Kopie bekommt die Events der Vorlage nicht).
- **Wertung am Rundenende = *Computed At Complete*, live = Value Formula.** Die Einträge laufen von oben nach unten
  (ein Eintrag liest nur Keys darüber, `record-formula-order`); ein fehlender Wert oder eine fehlende Marke gibt **kein
  Ergebnis**, nicht 0: `value("errors", 0)`, `mark("press", 0)`, `has("k")`. Keys mit Leerzeichen oder Umlauten und
  Keys namens `duration` / `attempt` / `round` nur über `value("…")`. Abort rechnet nichts.
- **Eingaben pro Person für einen Record Store = Synced Selector mit *Networked* aus** („+“/„−“ mit `SelectNext()` /
  `SelectPrevious()`, die Buttons ebenfalls *Networked* aus); der Fertig-Button ruft je Eingabe `RecordValue(...)` und
  zuletzt `Complete()`, alles in einem Druck (Rezept 7.18). Ein Synced Value mit *Networked* aus ist Eingabe für eine
  Value Formula und gültige Eingabe pro Person für `RecordValue(SyncedValue)` (speichert den lokalen Wert), ebenso für *Record At Complete*; ein Synced Value mit *Networked* an gibt jedem Record dieselbe Zahl.
- **Neue Runde = `StartNewRound()` aus einem Button,** nie aus einem Zustands-Event (jedes Gerät zählt eine Runde
  weiter, `record-round-from-state`). Tabelle des Lernenden *Rows* Mine + *Rounds* Current; Tafel des Trainers *Rows*
  Best Per Person + Wert-Sortierung + *Completed Only* unter einer Role Visibility.
- **Teamstand = Group Value pro Person + Group Ranking.** Ein Synced Value je Team nur, wenn Punkte beim Team bleiben
  müssen, auch wenn jemand geht (Rezept 7.9). Die Events eines Group Ranking sind geteilter Zustand: nur Set-Aufrufe
  (`Select(n)`, `SetActive`), nie `AddMine` / `Increment` / `Step` (`group-team-step-from-state`).
- **„Erstes Team bei N“** = je Team ein Event Gate (*All Of*, *Fire Once*) mit den Quellen *Leader is team N* (35) und
  *Top value at least* (36) → `Winner.Select(n)`; die Station unter einer Reset Area mit ***Ordered Reset*** und *Keep
  Player Badges* (sonst feuert der Sieger nach einem Reset ein zweites Mal, `group-team-reset-not-ordered`). Ein
  Gleichstand bei N ist kein Sieger.
- **Feedback auf die sichtbare Geometrie, nicht auf die Zone:** die Umrisslinie einer Snap Drop Zone ist versteckt,
  solange ein Teil drin ist; ein Feedback an der Zone blitzt beim Erfolg nichts (`feedback-no-renderers`). Feedback
  sendet nichts: es spielt auf jedem Gerät, auf dem das rufende Event läuft (geteiltes Event = alle, *On Wrong Object
  Entered* / *On Local Hit* = nur diese Person). *Quiet Seconds* bei 1 lassen (Ruhe nach Start, Join, Reset), *Heard
  Everywhere* nur für Durchsagen; für Schwellen ein Event Gate davor statt *On Value Changed* eines Faders.
- **Sortieren mit sichtbarem Fehler = *Accept Wrong Parts*** mit gesetzten *Allowed Tags* (`snap-wrong-no-allowed-tags`):
  *On Snapped* → `PlaySuccess()` und grüne Lampe, *On Snapped Wrong* → `PlayFail()` und rote Lampe, *On Unsnapped* →
  beide aus; „irgendwo falsch“ = Event Gate *Any Of* mit Quelle *Holds a wrong part* (37) je Zone; eine Snap Zone Group
  zählt nur richtige Teile. „Nur das richtige Teil passt“ (Schlüssel, Stecker) bleibt *Accept Wrong Parts* aus.

**Praxiserfahrung (Beispielszene, Design- und Code-Review):**

- Deterministisch: kein `random()`, keine Uhrzeit, gleiche Eingaben geben auf jedem Gerät dasselbe Ergebnis; eine
  Formel rechnet einmal je Frame nach allen Quellen in Abhängigkeitsordnung (keine Zwischenwerte in Ketten) und meldet
  erst, wenn jede Quelle einen Wert hat. `sin` / `cos` / `^` können im letzten Bit zwischen Quest und PC abweichen,
  sichtbar nur genau auf einer Rundungs- oder Schwellenkante.
- **Dezimalpunkt, kein Komma:** `1,5` trennt Argumente; `max(1,5)` ist gültig und bleibt stehen (Inspector-Knopf *Use
  decimal points*, Info `formula-decimal-comma`). Variablennamen sind case-sensitiv (`Motor` ≠ `motor`); ein Tippfehler
  legt eine neue ungebundene Zeile an, die alte bleibt grau stehen. `-2^2` ist −4, `%` rundet ab (`-1 % 4` = 3), `round`
  rundet von null weg, `0%` im Format multipliziert mit 100.
- `pick` braucht einen Wert je Option, für −1 (nichts gewählt) gibt es keinen (`formula-pick-short`); *Last hit part*
  braucht fünf Werte (0 keiner, 1 Kopf, 2 Rumpf, 3 –, 4 Hände) und gilt nur in *On Local Hit*.
- *On Text Changed* erreicht nur Listener aus dem Inspector bzw. persistente Listener (`UnityEventTools`); ein zur
  Laufzeit per Script angehängter Listener bekommt keinen Text. Timer- und Slide-Quellen mit vielen Nachkommastellen
  feuern jeden Frame (`formula-timer-unrounded`, 0–2 Stellen).
- Ein Fehler ist nie still: *On Error*, Inspector, Check; die Formel hat dann *On Error Value*, ein *On-Call*-Target
  wird nicht geschrieben, ein Event Gate auf der Formel liest **aus**, auch mit *Invert*. Eine Query *Last* / *Average* /
  *Min* / *Max* ohne passenden Record ist ein Fehler (das Gate „bestanden“ bleibt aus, kein „0 %“); *Use Empty Value*
  zeigt stattdessen eine Zahl.
- Computed At Complete wird **nie neu gerechnet** (Laden, Nachzügler, geänderte Formel): nach einer Bedeutungsänderung
  *Schema Version* erhöhen. Die Formeln werden einmal je Session aus dem Bundle kompiliert: ändern = neuer Build und
  Upload.
- Eine Mine-Query oder Mine-Tabelle gilt pro Gerät: kein vernetzter Setter, kein Fire-Once-Gate dahinter. Gespeicherte
  Records früherer Sessions (ohne Konto) werden in Best Per Person nie mit einer Person zusammengeführt.
- Group Ranking: wer geht, nimmt seine Punkte aus dem Team mit (das Team kann überholt werden). **Nach einem Rejoin hat
  die Person ihr Team-Badge nicht mehr** (Player Badges gehören zum Besuch): ihre Punkte bleiben in der Group Value,
  zählen aber für kein Team, bis sie das Badge wieder nimmt; Beitritts-Knöpfe erreichbar lassen. Höchstens 8 Teams,
  Teamnummer = Listenposition (Umsortieren nummeriert die Gates um); Team-Badges in einer *Group* (der Gruppenname gilt für die ganze Session: pro Spiel ein eigener Name, sonst teilen zwei Spiele ihre Teams); die Group Value ohne
  *Badge* aus dieser Gruppe und von Anfang an aktiv. *Lowest First* + *Top value at least N* heißt „die niedrigste Zahl
  ist mindestens N“ — selten gemeint.
- Personen-Rangliste (*Rows* Persons) mit *You Only* auf öffentlichen Tafeln; *Names* sind personenbezogene Daten, nur
  unter Role/Badge Visibility (`group-team-names`). Spielernamen werden in Tafeln escaped (Markup-Injection behoben).
- Feedback: Nachzügler hören nie, was vorher geschah (nichts wird nachgespielt); das SDK-Projekt spielt keinen Ton,
  hören nur in der App. Gleiche Aufrufe innerhalb *Min Interval* (0,15 s) fallen weg, höchstens vier Töne je
  Viertelsekunde und Gerät; das Aufblitzen läuft über die Grundfarbe, schwarze oder unbeleuchtete Materialien zeigen
  wenig.
- Accept Wrong Parts: ein falsches Teil wird nie gesperrt (*Lock Snapped Object* gilt nur für richtige); bei zwei
  gleichzeitigen Angeboten wird das Teil des Verlierers hinausgeschoben. Eine ältere App sieht die Zone mit falschem
  Teil als leer und lässt dort zusätzlich ein richtiges Teil einrasten.

**Builder-Snippet** (Feldnamen: README `#ref-value-formula`, `#ref-formula-variable`, `#ref-record-store`,
`#ref-record-computed-value`, `#ref-record-query`, `#ref-record-table`, `#ref-group-ranking`, `#ref-group-ranking-team`,
`#ref-feedback`, `#ref-snap-drop-zone-spawner`, `#ref-event-gate-source`, `#ref-synced-value`; Quelle `ValueFormula.cs`,
`RecordStore.cs`, `GroupRanking.cs`, `Feedback.cs`, `SnapDropZoneSpawner.cs`, vor Gebrauch gegen den
geladenen Stand greppen; Enums per `intValue`, Zahlen aus README B.1 „Enums“ und `#script-setting-values`; Hinweise für
Agenten: README `#value-formula`, Absatz „For agents and tools“):

```csharp
// Value Formula: live Preis (Rezept 7.16) auf dem immer aktiven Stations-Root
var price = stationRoot.AddComponent<ValueFormula>();
var vf = new SerializedObject(price);
vf.FindProperty("expression").stringValue =
    "9900 + pick(motor, 0, 1500, 3200) + round(length * 10) * 120 + if(pieces >= 10, -500, 0)"; // Punkt, case-sensitiv
vf.FindProperty("mode").intValue = (int)ValueFormulaMode.Continuous;            // 0 Continuous, 1 OnCall
vf.FindProperty("roundDigits").intValue = 0;                                    // -1 Off, 0..6
vf.FindProperty("format").stringValue = "#,##0";
vf.FindProperty("suffix").stringValue = " €";
vf.ApplyModifiedProperties();
price.SyncRows();                                                               // je Name eine Zeile
vf.Update();
var rows = vf.FindProperty("variables");
for (int i = 0; i < rows.arraySize; i++)
{
    var row = rows.GetArrayElementAtIndex(i);
    var (src, member) = row.FindPropertyRelative("name").stringValue switch
    {
        "motor"  => ((Component)motorSelector, FormulaSourceMember.SelectorIndex),  // 4
        "length" => (lengthSlide, FormulaSourceMember.SlidePosition),               // 5
        "pieces" => (piecesValue, FormulaSourceMember.SyncedValueValue),            // 2
        _ => throw new System.Exception("ungebundene Zeile")
    };
    row.FindPropertyRelative("source").objectReferenceValue = src;
    row.FindPropertyRelative("member").intValue = (int)member;
}
vf.ApplyModifiedProperties();
// Konstante: member 1 (Constant), constant.doubleValue (double, nie floatValue). Group Ranking Team value: member 46,
// number = Team (1-basiert); Group Value Mine 20, Sum 21; Hit Target Last hit part 31; Formel 32; Gate 33; Button On 34.
UnityEventTools.AddPersistentListener(price.OnTextChanged,                      // Dynamic string → text, persistent
    (UnityAction<string>)System.Delegate.CreateDelegate(typeof(UnityAction<string>), priceSign, "set_text"));
// Prüfen: price.HasError / price.ErrorMessage, Check-Tab formula-syntax / formula-unbound

// On Call mit Target: Schaden je Körperteil (Rezept 7.17), Zeilen HP ← hp · GroupMine (20), part ← hit · HitLastPart (31)
var dmg = new SerializedObject(damage);
dmg.FindProperty("expression").stringValue = "clamp(HP - 10 * pick(part, 0, 2, 1, 0, 0.5), 0, 100)";
dmg.FindProperty("mode").intValue = (int)ValueFormulaMode.OnCall;
dmg.FindProperty("target").objectReferenceValue = hp;                           // Group Value → SetMine für diese Person
dmg.ApplyModifiedProperties();
UnityEventTools.AddVoidPersistentListener(hit.OnLocalHit, damage.Evaluate);     // Moment auf dem Gerät des Getroffenen

// Record Store: Wertung bei Complete (Rezept 7.18), Einträge von oben nach unten
var rs = new SerializedObject(assessment);
var comp = rs.FindProperty("computedAtComplete");
string[][] entries = {
    new[] { "F_Sum",  "F_Kopf + F_Arme + F_Rumpf + F_Beine" },
    new[] { "F_Soll", "pick(Case, 12.4, 31.2, 8.6)" },
    new[] { "F_Pct",  "clamp(100 - abs(F_Sum - F_Soll) / F_Soll * 100, 0, 100)" } };  // Text in ' oder ", nie beide
comp.arraySize = entries.Length;
for (int i = 0; i < entries.Length; i++)
{
    comp.GetArrayElementAtIndex(i).FindPropertyRelative("key").stringValue = entries[i][0];
    comp.GetArrayElementAtIndex(i).FindPropertyRelative("expression").stringValue = entries[i][1];
}
rs.FindProperty("concurrentAttempts").intValue = (int)RecordStoreConcurrency.OnePerPerson;
rs.FindProperty("schemaVersion").intValue = 1;                                  // erhöhen, wenn ein Key seine Bedeutung ändert
rs.ApplyModifiedProperties();
var board = new SerializedObject(trainerTable);
board.FindProperty("rows").intValue = (int)RecordTableRows.BestPerPerson;       // 0 All, 1 Mine, 2 BestPerPerson
board.FindProperty("sort").intValue = (int)RecordTableSort.HighestValueFirst;   // 3
board.FindProperty("sortKey").stringValue = "F_Pct";
board.FindProperty("completedOnly").boolValue = true;
board.FindProperty("rounds").intValue = (int)RecordTableRounds.All;             // 0 All, 1 Current
board.FindProperty("showMyRowWhenCut").boolValue = true;
board.ApplyModifiedProperties();
UnityEventTools.AddVoidPersistentListener(newRoundButton.OnClicked, assessment.StartNewRound);  // nie aus Zustand

// RecordQuery in einer Formelzeile (member 50): "My last completed" von F_Pct, dann Event Gate 31 ≥ 80
var q = myLastPctRow.FindPropertyRelative("record");                            // Zeile aus vf2.FindProperty("variables")
myLastPctRow.FindPropertyRelative("source").objectReferenceValue = assessment;
myLastPctRow.FindPropertyRelative("member").intValue = (int)FormulaSourceMember.RecordQuery;
q.FindPropertyRelative("aggregate").intValue = (int)RecordAggregate.Last;      // 0 Last … 5 Max, 6 Exists
q.FindPropertyRelative("field").intValue = (int)RecordField.Value;             // 0 Record, 1 Value, 2 Duration …
q.FindPropertyRelative("key").stringValue = "F_Pct";
q.FindPropertyRelative("who").intValue = (int)RecordWho.Mine;                  // pro Gerät: nur lokale Ziele
q.FindPropertyRelative("rounds").intValue = (int)RecordTableRounds.All;
q.FindPropertyRelative("completedOnly").boolValue = true;
q.FindPropertyRelative("useEmptyValue").boolValue = false;                     // ohne Record: Fehler, Gate aus
// Gate-Quelle: component = myLastPct, state = EventGateSourceState.FormulaAtLeast (31), number = 80; AtMost = 32
// Skript: assessment.TryGetAggregate(query, out float v, out string err)

// Group Ranking: Teams Rot/Blau über einer Group Value "Points" (Rezept 7.20)
var gr = new SerializedObject(ranking);
gr.FindProperty("groupValue").objectReferenceValue = points;
gr.FindProperty("rows").intValue = (int)GroupRankingRows.Teams;                 // 0 Teams, 1 Persons
var teams = gr.FindProperty("teams");
teams.arraySize = 2;                                                            // höchstens 8, Nummer = Position
teams.GetArrayElementAtIndex(0).FindPropertyRelative("badge").objectReferenceValue = red;   // Badges in einer Group
teams.GetArrayElementAtIndex(0).FindPropertyRelative("label").stringValue = "Red";
teams.GetArrayElementAtIndex(1).FindPropertyRelative("badge").objectReferenceValue = blue;
teams.GetArrayElementAtIndex(1).FindPropertyRelative("label").stringValue = "Blue";
gr.FindProperty("teamValue").intValue = (int)GroupRankingMeasure.Sum;           // 0 Sum, 1 Average, 2 Max, 3 Min, 4 Count, 5 CountAtThreshold
gr.FindProperty("order").intValue = (int)GroupRankingOrder.BestFirst;           // 0 BestFirst, 1 TeamOrder
gr.FindProperty("lowestFirst").boolValue = false;
gr.FindProperty("hideEmpty").boolValue = true;
gr.FindProperty("hideZero").boolValue = false;
gr.FindProperty("maxRows").intValue = 2;
gr.FindProperty("person").intValue = (int)RecordTablePerson.YouOnly;            // 0 YouOnly, 1 Names
gr.FindProperty("noRowsText").stringValue = "No points yet";
gr.ApplyModifiedProperties();
UnityEventTools.AddBoolPersistentListener(ranking.teams[0].OnLeading, redLight.SetActive, true);   // nur Set-Aufrufe
UnityEventTools.AddBoolPersistentListener(ranking.teams[0].OnNotLeading, redLight.SetActive, false);
// Sieg: je Team Event Gate AllOf + fireOnce, Quellen (ranking, RankingLeaderIs = 35, number = Team) und
// (ranking, RankingTopAtLeast = 36, number = 5) → Winner.Select(n); Reset Area: orderedReset = true, keepPlayerBadges = true

// Feedback + Accept Wrong Parts (Rezept 7.19)
var fb = new SerializedObject(trayFeedback);                                    // auf der sichtbaren Ablage, nicht der Zone
fb.FindProperty("successSound").intValue = (int)FeedbackSound.Chime;            // 0 None, 1 Chime, 2 Ding, 3 Coin, 4 Buzz, 5 Thud, 6 Click
fb.FindProperty("failSound").intValue = (int)FeedbackSound.Buzz;
fb.FindProperty("heardEverywhere").boolValue = false;
fb.FindProperty("flash").boolValue = true;
fb.FindProperty("flashRenderers").arraySize = 1;
fb.FindProperty("flashRenderers").GetArrayElementAtIndex(0).objectReferenceValue = trayRenderer;
fb.FindProperty("quietSeconds").floatValue = 1f;                                // nie 0
fb.ApplyModifiedProperties();
var z = new SerializedObject(zone);                                             // SnapDropZoneSpawner
z.FindProperty("allowedTags").arraySize = 1;
z.FindProperty("allowedTags").GetArrayElementAtIndex(0).stringValue = "round";
z.FindProperty("acceptWrongParts").boolValue = true;
z.ApplyModifiedProperties();
UnityEventTools.AddVoidPersistentListener(zone.OnSnapped, trayFeedback.PlaySuccess);
UnityEventTools.AddVoidPersistentListener(zone.OnSnappedWrong, trayFeedback.PlayFail);
// "irgendwo falsch": Event Gate AnyOf, je Zone Quelle state = SnapZoneWrong (37)

// Synced Value nur für diese Person (Eingabe einer Formel; aktuelle RAUM-App, ältere App: geteilt)
var sv = new SerializedObject(selfRating);
sv.FindProperty("networked").boolValue = false;                                 // nicht gesendet, nicht gespeichert
sv.ApplyModifiedProperties();
```
