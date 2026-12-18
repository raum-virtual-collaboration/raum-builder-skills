# Rezepte — Ergebnis und Wert pro Person (Creator SDK)

- **Wofür:** Praxiserfahrung zu Reihenfolge und Ergebnis pro Person sowie zu Wert pro Person und Dingen an Personen.
- **Wer liest das:** `raum-interaction` bei Code-Schloss, Training, Abstimmung, Lebenspunkten und Attach To Player.
- **Rang:** Verdrahtungs-Referenz, nie Layout: die Rezepte zeigen, wie Komponenten verbunden werden; Raumidee, Stationen und Aussehen stammen aus `Konzept.md`, nie aus einem Rezept oder einer SDK-Beispielszene.

**Inhalt**

- Reihenfolge und Ergebnis pro Person
-   Welches Teil
-   Praxiserfahrung (Beispielszene, Design- und Code-Review)
-   Builder-Snippet
- Wert pro Person und Dinge an Personen
-   Welches Teil
-   Praxiserfahrung (Beispielszene, Design- und Code-Review)
-   Builder-Snippet

## Reihenfolge und Ergebnis pro Person

Stand der Prüfung: Exponate der SDK-Beispielszene `assembly-in-order`, `code-lock` und
`training-per-person` im Editor mit zwei Clients und Nachzügler ohne Fehler geprüft. Headset (3+ Personen,
Fingerdruck am Keypad, ein eingerastetes Teil wieder greifen) UNVERIFIED. Was die Komponenten können: README
`#step-sequence`, `#record-store-per-person`, Rezepte [Rezept `escape-room`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#escape-room) und [Rezept `training-per-person`](../../../interactive-assets/interactions/reference/rezepte/ablaeufe.sdk.md#training-per-person); ältere
RAUM-Apps ohne diese Teile: README `#app-version`. Fehlt ein genannter Anker in der geladenen README: Abschnitt „Vorrang und Lesen“ in [sdk-working-rules.sdk.md](sdk-working-rules.sdk.md), Punkt 9.

**Welches Teil:** Entscheidung über „Bausteine kombinieren“ in [combining-blocks.sdk.md](combining-blocks.sdk.md) (B: Reihenfolge, Versuch pro Person; D: Code-Schloss, Bestenliste pro Person).

- **Erzwungene Reihenfolge = eine Step Sequence.** Kein Synced Selector als Phasenzähler mit je Schritt einem
  Interaction Scope oder Event Gate: die Kette von Hand zählt keine falschen Schritte und geht beim Herausnehmen eines
  Teils nicht zurück.
- **Zustandsquellen statt Klicks:** jeder Schritt mit *Source* (Snap Drop Zone *Occupied*, Hinge *Open*, Selector
  *Option is selected*). Der Schritt folgt dem Teil selbst, ohne Verdrahtung, und stimmt für Nachzügler und nach dem
  Laden.
- **`Step(id)` nur aus *On Clicked* eines von Hand gedrückten Buttons** (Keypad-Taste mit Static-Argument = Ziffer).
  Nie aus Sensor-Buttons (*Trigger Tags* / *Trigger Object Names*), Zustands-Events, Timern oder Momenten: ein Sensor
  drückt auf jedem Gerät, ein Schritt zählt dann mehrfach. Von dort `SetStepDone(i)` / `SetStepUndone(i)` (Set-Aufrufe).
  Check: `sequence-step-from-sensor`, `step-call-from-state-event`.
- **Fehler in die Wertung:** *On Wrong Step* → Synced Value `Increment()` (der Moment ruft vernetzte Aufrufe genau
  einmal auf), der Wert unter *Record At Complete* des Record Store.
- **Ergebnis pro Person = One Per Person + *On Local Attempt Started / Completed / Aborted*.** Die lokalen Events
  steuern das eigene Panel (Lampe, Schritt-Selector, Knöpfe der eigenen Runde). `Begin()` nur aus einem lokalen
  Auslöser: *On Clicked* eines Buttons mit *Networked* aus, *On Local Entered*, *On Local Gained*.
- **Eingaben pro Person = Synced Selector mit *Networked* aus + `RecordValue(selector)`** vor `Complete()` („+“/„−“ mit
  `SelectNext()` / `SelectPrevious()`). Kein Synced Value mit *Networked* an: er ist für alle gleich, jeder Record bekäme dieselbe Zahl
  (Check `record-per-person-shared-input`). Ein Synced Value mit *Networked* aus ist dagegen gültige Eingabe pro Person, für `RecordValue(SyncedValue)` wie für *Record At Complete* (das abschließende Gerät speichert die Zahl, die es hat; README `#record-store-per-person`).
- **Zeitlimit für alle:** Timer *On Completed* → `AbortAll()`, nicht `Complete()`.

**Praxiserfahrung (Beispielszene, Design- und Code-Review):**

- *Reset All* und *Back One Step* haben bei Schritten mit Quelle, deren Teile liegen bleiben, keine sichtbare Wirkung:
  der Schritt gilt sofort wieder als erledigt. *Count Only* nehmen oder *On Wrong Step* → `ResetAll()` einer Reset Area,
  die die Teile zurückholt. Die Sequenz liegt **unter** der Reset Area mit *Ordered Reset*, sonst zählen zurückfahrende
  Teile als falsche Schritte.
- Step Sequence + Record Store: `Begin()` am Start-Klick, **bevor** *On Completed* `Complete()` ruft (Rezept 7.13);
  sonst hat `Complete()` keinen offenen Versuch.
- One Per Person: `Begin()`, `Mark()`, `RecordValue()` oder `Complete()` aus geteilten Zustands-Events (Event Gate, Snap
  Zone Group, Zonenzählung, Toggle-Zustand, Sensor-Button) wirken auf den Versuch **jeder** anwesenden Person, auch wer
  nichts getan hat. Check: `record-per-person-begin-state`, `record-per-person-mark-state`; ein vernetzter Button, der
  den Store und einen lokalen Selector im selben Event ruft: `record-per-person-networked-button`.
- Speicher: 32 KB je Store, etwa 250 B je Versuch plus 32 je Marke und 26 je Wert; mit 20 Werten und 8 Marken passen
  rund 30 Versuche. *Max Records* danach wählen (Check `record-budget`, der Inspector zeigt die Schätzung); Runden-Marken
  wie Laps zählen jede einzeln.
- Aufrufe eines Geräts aus einem Frame landen als ein Paket, werden aber einzeln geprüft (nicht alles oder nichts): ein
  abgelehnter `RecordValue()` lässt das folgende `Complete()` trotzdem landen, dann ohne den Wert. Wenige Aufrufe je
  Druck, *On Change Denied* auf das Panel des Lernenden.
- Mit *Required Badge*: ein Gerät je Person. Ein zweites Gerät desselben Kontos kommt ohne Badge und bricht den Versuch
  des ersten ab.

**Builder-Snippet** (Feldnamen der Komponente: README `#ref-step-sequence`, `#ref-record-store`, `#ref-record-table`;
die Unterfelder eines Schritts `name`, `source` mit `component`/`state`/`number`/`invert` und `id` stehen dort nicht,
Quelle `StepSequence.cs` / `EventGate.cs`, vor Gebrauch gegen den geladenen Stand greppen; Enums per
`intValue`, README `#script-setting-values`):

```csharp
// Step Sequence: Schritte mit Quelle (Schublade auf, Bildoption, Schlüssel eingerastet)
var so = new SerializedObject(seq);
var steps = so.FindProperty("steps");
GameObject[] parts = { drawer, picture, keySocket };
EventGateSourceState[] states = { EventGateSourceState.HingeOpen, EventGateSourceState.SelectorAtOption,
                                  EventGateSourceState.SnapZoneOccupied };
steps.arraySize = parts.Length;
for (int i = 0; i < parts.Length; i++)
{
    var step = steps.GetArrayElementAtIndex(i);
    step.FindPropertyRelative("name").stringValue = parts[i].name;
    step.FindPropertyRelative("id").intValue = i;
    var src = step.FindPropertyRelative("source");
    src.FindPropertyRelative("component").objectReferenceValue =
        parts[i].GetComponent(EventGateSource.ComponentTypeOf(states[i]));   // genau der Typ des Zustands
    src.FindPropertyRelative("state").intValue = (int)states[i];
    src.FindPropertyRelative("number").floatValue = states[i] == EventGateSourceState.SelectorAtOption ? rightOption : 0f;
    src.FindPropertyRelative("invert").boolValue = false;
}
so.FindProperty("onWrongStep").intValue = (int)WrongStepAction.CountOnly;
so.FindProperty("regression").boolValue = true;
so.FindProperty("fireOnce").boolValue = true;
so.FindProperty("saveWithSession").boolValue = true;
so.ApplyModifiedProperties();
UnityEventTools.AddVoidPersistentListener(seq.OnWrongStep, errors.Increment);   // Fehler zählen (Synced Value)
// Keypad: Schritte ohne Quelle (state = None), id = Ziffer; je Taste On Clicked → Step(Ziffer)
UnityEventTools.AddIntPersistentListener(key1.OnClicked, seq.Step, 1);

// Record Store One Per Person + Tabelle des Lernenden + Eingabe pro Person
var rs = new SerializedObject(store);
rs.FindProperty("concurrentAttempts").intValue = (int)RecordStoreConcurrency.OnePerPerson;
rs.ApplyModifiedProperties();
var rt = new SerializedObject(myTable);
rt.FindProperty("rows").intValue = (int)RecordTableRows.Mine;
rt.ApplyModifiedProperties();
foreach (UnityEngine.Object o in new UnityEngine.Object[] { startButton, doneButton, plusButton, minusButton, caseSelector })
{
    var p = new SerializedObject(o);
    p.FindProperty("networked").boolValue = false;   // wirkt nur für die drückende Person
    if (o == caseSelector) p.FindProperty("saveWithSession").boolValue = false;
    p.ApplyModifiedProperties();
}
UnityEventTools.AddVoidPersistentListener(startButton.OnClicked, store.Begin);
UnityEventTools.AddObjectPersistentListener<SyncedSelector>(doneButton.OnClicked, store.RecordValue, caseSelector);
UnityEventTools.AddVoidPersistentListener(doneButton.OnClicked, store.Complete);   // nach RecordValue
```

## Wert pro Person und Dinge an Personen

Stand der Prüfung: im Editor mit
zwei Clients und Nachzügler ohne Fehler geprüft (Group Value mit dem Exponat `poll-wall` der SDK-Beispielszene; Attach To Player mit `hat-stand` und echten Avataren). Headset (Abstimmung mit echten
Personen, Lebenspunkte mit Team-Badge, *Keep When Left* über Verlassen und Wiederkommen, *Save With Session* über
Sessions; Hände mit Hand-Tracking, Sitzmodus, Quest-Performance) UNVERIFIED. Was die Komponenten können: README
`#group-value`, `#group-value-multiplayer`, `#attach-to-player`, Rezept [Rezept `poll`](../../../interactive-assets/interactions/reference/rezepte/quiz-und-abfragen.sdk.md#poll); ältere RAUM-Apps ohne diese
Teile: README `#app-version`. Fehlt ein genannter Anker in der geladenen README: Abschnitt „Vorrang und Lesen“ in [sdk-working-rules.sdk.md](sdk-working-rules.sdk.md), Punkt 9.

**Welches Teil:** Entscheidung über „Bausteine kombinieren“ in [combining-blocks.sdk.md](combining-blocks.sdk.md) (B: Zahl für alle / pro Person / pro Team; D: Abstimmung, Teamrennen); Dinge an Personen → Attach To Player.

- **Mine-Methoden nur aus *On Clicked* eines von Hand gedrückten Buttons oder aus *On Local …*-Events.** „Diese
  Person“ ist, wessen Gerät den Aufruf ausführt; ein vernetzter Button zählt nur für die drückende Person (darum zählt
  eine Stimme einmal pro Person).
- **`SetMine(n)` hat ein festes Ergebnis** und darf auch aus einem geteilten Zustands-Event kommen: dann setzt jede
  anwesende Person ihren eigenen Wert und jeder Nachzügler noch einmal (Check `group-setmine-from-state`, Info). Für eine
  persönliche Wahl nur aus *On Clicked*.
- **Nie `AddMine` / `IncrementMine` / `DecrementMine` aus Zustands-Events oder Sensor-Buttons** (*Trigger Tags* /
  *Trigger Object Names*): jedes Gerät addiert für seine Person, Nachzügler noch einmal (Check
  `group-addmine-from-state`). `ResetAll()` nur aus *On Clicked*, *On Local …* oder einer Reset Area
  (`group-reset-from-state`). Aus den geteilten Ergebnis-Events (*On Sum / Count / Average Changed* …) nur Set-Aufrufe
  (`group-step-from-aggregate`).
- ***Keep When Left* nur, wo Werte den Besuch überdauern müssen** (Abstimmung, *Save With Session*): ≈ 8,5 KB live je
  Group Value von den 32 KB des Raums plus ≈ 55 B je Person, die je gegangen ist (Tombstones, bis der Raum schließt);
  Lebenspunkte und Fortschritt ohne (Check `group-keep-budget`, `group-save-without-keep`). Mit *Badge* zählen
  Gegangene ohnehin nicht (`group-keep-with-badge`).
- **Lebenspunkte pro Spieler:** Group Value `HP` mit Start Value
  100, Min 0, Max 100, *Integer*, *Who Counts* Everyone Present, *Badge* = das Team, *Keep When Left* aus; je Team eine
  Group Value. Den Treffer erkennt mit der aktuellen RAUM-App eine People Hit Target (*On Local Hit* → `AddMine(-25)`, Abschnitt
  „Treffer auf Objekte und Personen“ in [recipes-hits.sdk.md](recipes-hits.sdk.md), Rezept [Rezept `laser-tag`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#laser-tag)); der frühere vernetzte Button „Ich wurde getroffen“
  unter einem Interaction Scope (*Badges* = Team, *Usable For* Holders) → *On Clicked* → `AddMine(-25)` bleibt nur für
  ältere Apps ohne Hit Target. Teamsumme *On Sum Changed* → Value Display `SetNumber`; „Team besiegt“ =
  Event Gate *Sum at least* 1 + *Invert* und Player Badge *Anyone holds it* ([Anwendungsfälle `group-value`](../../../interactive-assets/interactions/reference/anwendungsfaelle.sdk.md#group-value-use-cases)).
- **Dinge an Personen = Attach To Player, nie Inhalt unter einen Avatar hängen:** Avatare kommen und gehen, die
  Komponente baut je berechtigter Person eine Kopie auf jedem Gerät. Wer sie bekommt, regelt das *Badge*.

**Praxiserfahrung (Beispielszene, Design- und Code-Review):**

- Solange niemand zählt, zeigen Durchschnitt, Min und Max den Start Value, Count ist 0: ein „0,0“ oder „3,0“ heißt
  dann „noch keine Stimme“. Neben einem Durchschnitt immer die Beteiligung (*On Count Changed*) zeigen, oder ein Event
  Gate *At least N people counted* 1 schaltet zwischen Ergebnis und „noch keine Stimmen“ (Rezept [Rezept `poll`](../../../interactive-assets/interactions/reference/rezepte/quiz-und-abfragen.sdk.md#poll)).
- Schreiben wird gebündelt: alle Group Values eines Geräts gehen zusammen raus, höchstens fünf Raum-Schreibvorgänge pro
  Sekunde und Gerät; schnelle Drücke fallen zu einem zusammen. Eine Stimme in der Sekunde um ein *Reset All* geht
  verloren.
- Es gibt keine Personen-Id: lesbar sind nur der eigene Wert (`Mine`, `IsMineCounted`) und die Aggregate (`Count`,
  `Sum`, `Average`, `Min`, `Max`, `CountAtThreshold`). Den Wert einer bestimmten anderen Person (Namensliste,
  Lebensbalken über einem fremden Kopf) kann man nicht anzeigen; die eigene Anzeige ist nur „ich“. Ein Group-Value-Label
  pro Person ist zurückgestellt. Eine Rangliste der Personen („You“ auf der eigenen Zeile, Namen
  nur unter einer Visibility) und Teamstände liefert mit der aktuellen RAUM-App die Group Ranking (Abschnitt „Rechnen, Rangliste und
  Rückmeldung“ in [recipes-formula-ranking-feedback.sdk.md](recipes-formula-ranking-feedback.sdk.md)).
- Attach-To-Player-Kopien haben die Collider aus: nichts an einer Person ist drück-, greif- oder blockierbar. Buttons,
  Hinges, Grabbable Spawner, Hold Actions und andere synchronisierte Komponenten gehören nicht hinein (Check
  `attach-has-interaction`, `attach-has-synced` = Fehler; `attach-colliders-off` = Info, für Hut oder Fackel richtig).
- *Apply To*: Everyone (Standard, auch an mir), Others Only (andere sehen es an mir, ich an ihnen — Namensschild), Only
  Me (nur an mir, nur ich sehe es — Laser, Anzeige vor den Augen). Die eigene Kopie an Head / Gaze sieht der Träger bei
  Everyone nicht (sie liegt wie der eigene Kopf auf der für die eigenen Kameras versteckten Ebene); was der Träger sehen
  soll, braucht Only Me.
- Hand-Anker nur mit getrackter Hand: die Kopie ist versteckt, solange die Hand nicht getrackt wird. Für die linke Hand
  eine zweite Komponente mit *Mirror For Left Hand* (spiegelt den Offset, nicht das Modell).
- Nicht in Spawnable Objects oder Display Scenes (jede platzierte Kopie würde alle anziehen; die Komponente startet dort
  nicht, das Objekt bleibt sichtbar am Bauort) und nicht verschachtelt (`attach-nested`). Die Vorlage ein- und
  ausschalten wirkt nicht: ausblenden über das *Badge* oder einen Eltern-Knoten. Kopien behalten die Weltgröße der
  Vorlage; jede Kopie spielt ihre eigenen Sounds, Partikel und Lichter (für Quest leicht halten).

**Builder-Snippet** (Feldnamen: README `#ref-group-value`, `#ref-attach-to-player`; Quelle `GroupValue.cs` /
`AttachToPlayer.cs`, vor Gebrauch gegen den geladenen Stand greppen; Enums per `intValue`,
README `#script-setting-values`):

```csharp
// Group Value: Lebenspunkte pro Spieler eines Teams (Abstimmung: whoCounts WhoSetAValue, min 1, max 5, keepWhenLeft nach Bedarf)
var gv = new SerializedObject(hp);
gv.FindProperty("startValue").floatValue = 100f;
gv.FindProperty("min").floatValue = 0f;
gv.FindProperty("max").floatValue = 100f;
gv.FindProperty("step").floatValue = 1f;
gv.FindProperty("integer").boolValue = true;
gv.FindProperty("badge").objectReferenceValue = teamBadge;                         // leer = alle
gv.FindProperty("whoCounts").intValue = (int)GroupValueWhoCounts.EveryonePresent;   // 0 WhoSetAValue, 1 EveryonePresent
gv.FindProperty("keepWhenLeft").boolValue = false;                                 // nur wo nötig (Budget, Tombstones)
gv.FindProperty("countThreshold").floatValue = 0f;
gv.FindProperty("saveWithSession").boolValue = false;                              // nur mit keepWhenLeft wirksam
gv.ApplyModifiedProperties();
UnityEventTools.AddFloatPersistentListener(hitButton.OnClicked, hp.AddMine, -25f);  // vernetzter, von Hand gedrückter Button
UnityEventTools.AddPersistentListener(hp.OnSumChanged, new UnityAction<float>(teamTotal.SetNumber));
UnityEventTools.AddPersistentListener(hp.OnCountChanged, new UnityAction<int>(turnout.SetNumber));
// Abstimmung: je Taste On Clicked → SetMine(n)
UnityEventTools.AddFloatPersistentListener(vote3.OnClicked, poll.SetMine, 3f);

// Attach To Player: Teamhut am Kopf
var at = new SerializedObject(hat.GetComponent<AttachToPlayer>());
at.FindProperty("anchor").intValue = (int)PlayerAnchor.Head;                       // 0 Root, 1 Head, 2 Gaze, 3 HandLeft, 4 HandRight
at.FindProperty("offsetPosition").vector3Value = new Vector3(0f, 0.12f, 0f);       // Meter, x rechts, y hoch, z vorn
at.FindProperty("offsetRotation").vector3Value = Vector3.zero;                     // Grad
at.FindProperty("badge").objectReferenceValue = teamBadge;                         // leer = alle
at.FindProperty("applyTo").intValue = (int)AttachApplyTo.Everyone;                 // 0 Everyone, 1 OthersOnly, 2 OnlyMe
at.FindProperty("mirrorForLeftHand").boolValue = true;                             // nur HandLeft
at.ApplyModifiedProperties();
```
