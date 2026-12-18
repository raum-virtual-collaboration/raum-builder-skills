# Rezepte — Treffer auf Objekte und Personen (Creator SDK)

- **Wofür:** Praxiserfahrung zu Hit Source und Hit Target auf Objekte und Personen, mit Builder-Snippet.
- **Wer liest das:** `raum-interaction` bei Schießständen, Wurfspielen und Schaden pro Person.
- **Rang:** Verdrahtungs-Referenz, nie Layout: die Rezepte zeigen, wie Komponenten verbunden werden; Raumidee, Stationen und Aussehen stammen aus `Konzept.md`, nie aus einem Rezept oder einer SDK-Beispielszene.

**Inhalt**

- Treffer auf Objekte und Personen
-   Welches Teil
-   Praxiserfahrung (Beispielszene, Design- und Code-Review)
-   Builder-Snippet

## Treffer auf Objekte und Personen

Stand der Prüfung: im Editor mit zwei Clients und echten Avataren ohne Fehler geprüft (Exponat `shooting-gallery` der SDK-Beispielszene; ein Treffer je Schuss, Schreibrate höchstens 5 pro Sekunde und Gerät unter Dauerfeuer; `TeleportMe()` wirkt wie Zeigen; On Hit nur beim Schützen, On Local Hit und HP nur beim Getroffenen). Headset (fahrende Ride
Area mit `TeleportMe()`, geworfener `_PHYS`-Ball, echter Blaster mit Hit Source, getrackte Hände) UNVERIFIED. Was die Komponenten
können: README `#hit-target`, `#hit-source`, [Anwendungsfälle `hit-target`](../../../interactive-assets/interactions/reference/anwendungsfaelle.sdk.md#hit-target-use-cases), `#hit-target-pitfalls`, Rezept
[Rezept `laser-tag`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#laser-tag), [Rezept `trigger-tool`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#trigger-tool) Schritt 6, `TeleportMe()` unter `#teleport-destination`, Befunde `hit-*`
und `teleport-me-from-state` unter `#check-findings`; ältere RAUM-Apps ohne diese Teile: README `#app-version` (nichts
ist treffbar, die Events feuern nie, `TeleportMe()` tut nichts). Fehlt ein genannter Anker in der geladenen README: Abschnitt „Vorrang und Lesen“ in [sdk-working-rules.sdk.md](sdk-working-rules.sdk.md), Punkt 9.

**Welches Teil:** Entscheidung über „Bausteine kombinieren“ in [combining-blocks.sdk.md](combining-blocks.sdk.md) (D: Schießbude, Schaden je Körperteil); Deko ohne Zählung → [Rezept `trigger-tool`](../../../interactive-assets/interactions/reference/rezepte/steuerung.sdk.md#trigger-tool) Schritte 1–5. Hit Target *People* nur in der Location, nie in Model-Book-Item, Add-on oder am Avatar; ein Model-Book-Werkzeug meldet über *On Scored* der Hit Source.

- **Punkte aus *On Hit*, Schaden aus *On Local Hit*.** *On Hit* läuft auf dem entscheidenden Gerät (Schütze, Haltender,
  wer das Objekt zuletzt bewegte): dort `IncrementMine()` / `AddMine(+n)` auf den Score. *On Local Hit* läuft auf dem
  Gerät der getroffenen Person: dort `AddMine(-1)` auf die Lebenspunkte, `GiveToMe()` / `TakeFromMe()` und
  `TeleportMe()`. Falsche Seite = Check `hit-damage-from-hit` bzw. `hit-score-from-local-hit` (Warnung). *On Local
  Hit* feuert nie für *This Object* (`hit-local-hit-on-object`). *On Hit Effect* läuft auf jedem Gerät: nur Effekte, keine
  Schrittaufrufe (`hit-step-from-effect`).
- **Nie `Shoot()` oder `TeleportMe()` aus geteilten Zustands-Events oder Sensor-Buttons:** jedes anwesende Gerät
  schießt bzw. teleportiert seine Person, Nachzügler noch einmal (Check `hit-shoot-from-state`,
  `teleport-me-from-state`). `Shoot()` nur aus *On Clicked* eines (vernetzten) Buttons oder einem *On Local …*-Event;
  der beim Nachspielen eines vernetzten Klicks auf den anderen Geräten ausgelöste Aufruf schießt nicht.
- **Hit Source auf das Modell unter dem Grabbable Spawner, nie auf das Spawner-Objekt** (das bleibt am Bauort stehen,
  Check `hit-source-on-spawner` = Fehler). Ray mit *Shoot On Use* braucht *Enable Use* am Spawner oder Grab Events
  (`hit-source-no-use`).
- ***Contact* braucht einen Collider und einen Rigidbody** am Objekt oder darüber (`hit-source-no-collider` =
  Fehler); jedes greifbare oder platzierte Modell hat einen. Ohne vernetztes Objekt darüber entscheidet der Host
  (`hit-source-unowned`, Info: für einen Szenen-Turm richtig).
- **Trigger-Ring und feste Scheibe auf getrennte Objekte:** ein Kontakt-Relais je Objekt entscheidet Trigger oder fest
  nach seinem ersten Collider.
- **Ein geworfener Ball ist ein Grabbable Spawner mit *Physics* After First Grab** (README `#grabbable-spawner`, Feld
  *Physics*; der Werfer entscheidet, die Hit Source Contact sitzt auf dem Modell) oder ein Model-Book-Modell mit `_PHYS`.
  Ohne *Physics* bleibt ein Grabbable beim Loslassen stehen: damit nur *tragen*. Ob die RAUM-App des Kunden das Feld
  kennt: README `#app-version`.
- **Lebenspunkte pro Spieler = People Hit Target + Group Value** (ersetzt den Button „Ich wurde getroffen“ aus „Wert pro
  Person und Dinge an Personen“ in [recipes-per-person.sdk.md](recipes-per-person.sdk.md)): je Team eine Hit Target *People* mit *Badge* = Team und *Ignore Shooter Badges* =
  eigenes Team und `out`; *On Local Hit* → `HP.AddMine(-1)`; *On Hit* → Score des anderen Teams `IncrementMine()`;
  `HP` *On Mine Reached Min* → `Jail.TeleportMe()` und `out.GiveToMe()` (Rezept [Rezept `laser-tag`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#laser-tag)). Das Gefängnis
  außer Sicht- und Reichweite bauen: wer im Gefängnis getroffen wird, zählt weiter als Punkt.
- **Kein Synced-Value-`Increment` aus *On Hit*** für Scores: zwei Treffer innerhalb ≈ 0,2 s verlieren einen Punkt;
  Group Value nehmen.

**Praxiserfahrung (Beispielszene, Design- und Code-Review):**

- Treffer sind gedeckelt: dieselbe Quelle zählt auf demselben Ziel (derselben Person) höchstens einmal je *Hit
  Interval* (Standard 0,2 s = 5 pro Sekunde je Schütze und Ziel). Die Trefferzahl wird höchstens alle 0,5 s geschrieben
  und geräteweit gebündelt: eine Anzeige an *On Hit Count Changed* hinkt einer Salve kurz hinterher.
- Latenz ≈ 100–200 ms, der Schütze entscheidet, kein Zurückspulen: die getroffene Person sieht den Treffer eventuell
  „hinter der Deckung“; die Hit-Boxen sind dafür gepolstert (Kugeln an Kopf und Händen, Kapsel am Rumpf, keine Beine).
- Dasselbe Konto auf zwei Geräten zählt als **eine** Person (Group Value und jeder andere Wert pro Person, keine
  Selbsttreffer): mit zwei verschiedenen Konten testen.
- Partikel werden auf dem Gerät des Haltenden gesweept (ein Partikel-System in der Szene: beim Host). Partikel fliegen
  durch Personen, der Treffer zählt trotzdem; *Random Seed* automatisch lassen; je Quelle unter ≈ 100 lebenden Partikeln
  bleiben (ein Cast je Partikel und Frame).
- Treffer sind Momente: Nachzügler sehen keinen Treffer, nur die Trefferzahl ist Zustand. Eine versteckte People-Hit-
  Target gibt keinen *On Local Hit* (Punkt ohne Schaden, `hit-people-hidden`). Trigger und *Ignore Raycast*-Collider
  halten Schüsse nicht auf, feste Collider schon.
- Kopfschuss-Bonus = zwei People Hit Targets (*Body Parts* Head mit doppeltem Score, eine mit Torso und Hands).
  Schaden je Körperteil: **eine** People Hit Target, *On Local Hit* → `Evaluate()` einer Value Formula
  *On Call* mit *Target* = HP und `pick(part, …)` über *Last hit part* (Rezept [Rezept `damage-per-person`](../../../interactive-assets/interactions/reference/rezepte/punkte-und-teams.sdk.md#damage-per-person), Abschnitt
  „Rechnen, Rangliste und Rückmeldung“ in [recipes-formula-ranking-feedback.sdk.md](recipes-formula-ranking-feedback.sdk.md)).

**Builder-Snippet** (Feldnamen: README `#ref-hit-source`, `#ref-hit-target`; Quelle `HitSource.cs` / `HitTarget.cs`,
`TeleportDestinationSpawner.TeleportMe()`, vor Gebrauch gegen den geladenen Stand greppen; Enums per
`intValue`, README `#script-setting-values`):

```csharp
// Hit Source: Blaster auf dem MODELL unter dem Grabbable Spawner (Enable Use an)
var source = blasterModel.AddComponent<HitSource>();
var hs = new SerializedObject(source);
hs.FindProperty("mode").intValue = (int)HitSourceMode.Ray;                          // 0 Ray, 1 Particles, 2 Contact
hs.FindProperty("shootOnUse").boolValue = true;
hs.FindProperty("automatic").boolValue = false;
hs.FindProperty("muzzle").objectReferenceValue = muzzle;                            // blaue Z = Schussrichtung
hs.FindProperty("range").floatValue = 50f;
hs.FindProperty("radius").floatValue = 0f;                                          // 0.05 = 10-cm-Strahl
hs.FindProperty("spread").floatValue = 0f;
hs.FindProperty("cooldown").floatValue = 0.3f;
hs.FindProperty("hitInterval").floatValue = 0.2f;                                   // alle Modi: 5/s je Ziel
hs.FindProperty("particles").objectReferenceValue = null;                           // nur Particles
hs.FindProperty("minSpeed").floatValue = 0.5f;                                      // nur Contact (Schwert: 1)
hs.ApplyModifiedProperties();
UnityEventTools.AddVoidPersistentListener(source.OnScored, vibration.Pulse);       // nur dieses Gerät

// Hit Target People je Team, in der LOCATION (nie im Model-Book-Item)
var ht = new SerializedObject(hitRed);
ht.FindProperty("targets").intValue = (int)HitTargetKind.People;                    // 0 ThisObject, 1 People
ht.FindProperty("badge").objectReferenceValue = red;                                // leer = alle außer mir
ht.FindProperty("bodyParts").intValue = (int)HitBodyParts.All;                      // Flags: 1 Head, 2 Torso, 4 Hands, 7 All
var ign = ht.FindProperty("ignoreShooterBadges");
ign.arraySize = 2;
ign.GetArrayElementAtIndex(0).objectReferenceValue = red;
ign.GetArrayElementAtIndex(1).objectReferenceValue = outBadge;
ht.FindProperty("directionCheck").intValue = (int)HitDirection.Any;                 // nur This Object: 1 FromAbove, 2 FromFront
ht.FindProperty("effectPoint").objectReferenceValue = null;
ht.FindProperty("saveWithSession").boolValue = false;
ht.ApplyModifiedProperties();
UnityEventTools.AddFloatPersistentListener(hitRed.OnLocalHit, hp.AddMine, -1f);     // Schaden: Gerät des Getroffenen
UnityEventTools.AddVoidPersistentListener(hitRed.OnHit, blueScore.IncrementMine);   // Punkt: Gerät des Schützen
UnityEventTools.AddVoidPersistentListener(hp.OnMineReachedMin, jail.TeleportMe);    // TeleportDestinationSpawner
UnityEventTools.AddVoidPersistentListener(hp.OnMineReachedMin, outBadge.GiveToMe);
// Scheibe: targets ThisObject, Collider darunter; OnHitCountChanged → Value Display, Event Gate Quelle "Hit at least N times"
```
