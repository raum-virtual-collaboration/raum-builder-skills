# Locations: Setup

Plant, platziert und prüft RAUM-Location-Tool-Spawner anhand von Tool-Zweck, tatsächlichen Spawn-Transformationen und Location-Geometrie (aus dem Modul `locations/architecture`). Für Location-Setup, räumliche Korrekturhinweise, Placement-Gizmos und Voice-Zonen-Layout — nicht für unabhängige Unity-Entwicklung.

## Workflows — zuerst unterscheiden

- **Creator SDK (Creator-Workflow für Locations)**: eigenständiges Unity-Projekt mit dem Creator SDK, feste SDK-Komponenten als Bauteil, keine eigenen Scripts, eigener Build-Weg (Szene → AssetBundle Definition → Build). Siehe `reference/sdk-reference-index.sdk.md`; wann welcher Workflow gilt, steht in `reference/sdk-working-rules.sdk.md`, Abschnitt „Wann dieses Kapitel gilt“.

**Pflichten:** WAS und WO (Verteilung, Abstände, Höhen, Zählwerte, Audio-Aufteilung) und die Prüfung gelten für jede Location; die Liste der Pflichtpunkte steht im Router `raum-location-setup`, Abschnitt „Pflicht-Lesen je Modus“ und im Abschluss-Gate.

SDK-Quelle, Update (genau einmal am Arbeitsbeginn im Master `raum`, nicht hier) und Versionsbezug: Quelle in `../../shared/core/reference/sdk-source-and-level.sdk.md#sdk-referenzquelle`, Abschnitt „SDK-Referenzquelle“; Versionsbezug (Stand = Stempelzeile der README, ApiLevel, Umbenennungstabelle älterer Stände), SDK Doctor als Gate und Praxiserfahrung stehen in `reference/sdk-source-update.sdk.md`, `reference/sdk-doctor.sdk.md` und den Teilen, die `reference/sdk-reference-index.sdk.md` nennt; die Komponenten selbst nur in der README der Quelle. Vor SDK-Aussagen prüfen, dass `SDK-Stand` in `RAUM_MODE.md` gesetzt ist; jede „SDK-Lücke“ vorher mit `scripts/sdk_capability_grep.py` **und** einem wörtlichen README-Grenzzitat belegen (`hits=0` allein belegt keine Lücke).

## Vor der Arbeit lesen

Immer: `reference/placement-decision-rules.md` (entscheidbare Platzierungsregeln), `reference/tool-placement-and-behavior-rules.md` (Maße, Anordnung, Türen/Sprachzonen, Audio, Geometrie-Toggles, Glas/Wasser) und `reference/audio-voice-zones.md` (Aufteilung der Audio- und Voice-Zonen). Zählwerte und Höhen aus diesen Dokumenten gelten für jede Location.


Zusätzlich: `reference/sdk-reference-index.sdk.md` (Einstieg in die SDK-Teile) und die README-Anker, die der Router `raum-location-setup` in „Bei Bedarf“ nennt; `reference/audio-voice-zones.sdk.md` (§§ 1 und 7) beschreibt den SDK-Weg.

## Gemeinsamer Arbeitsstand

Bei Setup-Beginn und bei Folgeänderungen `reference/setup-checklist.md` anwenden: eine gemeinsame `SETUP_CHECKLIST.md` im Location-Projekt pflegen. Nutzeranforderung, Einbau, lokalen Nachweis und native RAUM-/VR-Abnahme getrennt führen. Neue Nutzerkorrekturen und gemeldete Fehler übernehmen; fehlende SDK-Fähigkeiten mit nächstem Schritt sichtbar halten. Ein erfolgreicher Setter-/Bundle-Test ersetzt keine verlangte Grip-, Audio- oder Savestate-Funktion. Im Creator-Workflow gehört der SDK-Doctor-Lauf (`errors = 0`, Warnungen begründet) zum Arbeitsstand (`reference/sdk-doctor.sdk.md`). Die Checkliste dokumentiert die Arbeit und führt keine zusätzliche Freigabepflicht ein.

## Konfigurationsvertrag

- Custom Location (ein AssetBundle): Default Wall und Default Floor, keine bespoke Tool-Liste pro Spawner.

## Räumliches Vorgehen

Spawner → Selector → gewähltes Tool → Laufzeit-Konfiguration/Content nachvollziehen; tatsächliche serialisierte Werte lesen (`selectorOffset`, Tool-Offsets getrennt). Konkave Wände brauchen volle Breitenfreiheit statt eines pauschalen Meter-Abstands. Boden, Kopffreiheit, Türen, Wege, Sichtlinien und gleichzeitige Nutzung verschiedener Selector prüfen.

## Tests und Evidenz

Isolierte Preview-Szenen für Versuche nutzen und Ergebnisse je Versuch festhalten, nicht verallgemeinern.

## Voice-Zonen

Hierarchie-Gruppierung, aktive Trigger-Zahl, Physik-Formen und Voice-Kanäle getrennt betrachten; ein Parent batcht keine Updates und mergt keine Collider. Überlappende Child-Collider nicht ohne host-seitiges Reference-Counting hinter einem Trigger zusammenfassen.

## Beschriftungen und Buttons im Creator-Workflow

Beim Bau von Texten, Kontaktschatten und Buttons mit dem SDK gilt zusätzlich `../../shared/core/reference/content-guide.md` (T/S-Regeln) und `../../shared/core/reference/content-guide.sdk.md` (B-Regeln, u. a. Rollenpresets Presenter/Staff/Everyone, LockedHint, Busy-Rezept).

## Prüfdurchgang nach Platzierung und VR-Fehlermeldungen

Unsichtbare Collider nach tatsächlichem Verbraucher prüfen (Trigger allein genügt nicht), Sitz-/Snap-/Teleportmarker an ihre Besitzer binden und benachbarte Montagen in eine gemeinsame optische Flucht bringen. SDK-Authoring, Bundle und erzeugte Host-Instanz getrennt nachweisen; fehlende Host-Geometrie nicht als bestandene Prüfung ausgeben.

## Prüfskripte und Gates

Pfade relativ zu diesem Skill-Ordner; Aufruf, Reihenfolge und Erwartung im Segment `raum-location-setup`, Abschnitt „Abschluss-Gate“; Exit-Codes und Formate: `../../shared/core/reference/mode-and-checklist.md`.

- `scripts/collider_audit_check.py collider_audit.json` wertet das Ergebnis des Editor-Snippets `reference/unity-audit-snippets.sdk.md` (getestet; ältere Fassung `reference/editor-audit-snippets.md`) aus (drei Zahlen, Strahlprobe mit `rays > 0`, Exit 1 bei Verstoß, Exit 2 bei leerer Eingabe).
- `scripts/sdk_sync_check.py <Projekt>/Assets/_RAUM/SDK <Referenz>/Assets/_RAUM/SDK` vergleicht das SDK des Projekts mit der Referenz; `scripts/sdk_capability_grep.py <SDK-Ordner> "<Begriff>"` belegt SDK-Aussagen (Ausgabezeile `SDK-GREP:` in die Checklistenzeile).

## Red Flags

- „Collider geprüft“ ohne die drei Zahlen aus `collider_audit_check.py`; Fix = nur Layerwechsel; ein neuer Boden- oder Teleport-Collider ohne Wiederholung des Audits; **ein unsichtbarer Boden-Collider, der nur eine Check-Warnung unterdrücken soll** (Code `teleport-no-floor`; der Check prüft den Landepunkt *Teleport Destination*, Trigger zählen nicht, README `#check-findings`): das ist ein Fehler, keine Regel (unsichtbare Collider blockieren die Bewegung).
- „Spawner vorhanden“ als „Feature vorhanden“; mehr als ein Build ohne geänderte Ursache; Rückmeldung „fehlt immer noch“ ohne neue Hypothese.
- Eine „SDK-Lücke“, „blockiert“ oder „geht nicht“ ohne `SDK-GREP`-Zeile und README-Grenzzitat, oder auf einem SDK-Stand, den `sdk_sync_check.py` als abweichend meldet.
