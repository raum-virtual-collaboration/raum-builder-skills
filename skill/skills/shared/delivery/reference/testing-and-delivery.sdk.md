# Prüfung und Durchlauf vor der Lieferung

Vor jeder Lieferung im Creator-SDK-Projekt (ohne Zugriff auf den RAUM-Host-Editor):

- **Im Unity-Editor prüfen (kein Laufzeit-Play-Mode):** Der Play-Mode im SDK-Projekt führt keine RAUM-Laufzeitlogik aus; Komponenten serialisieren Einstellungen und Events für die RAUM-App ([Test und Abnahme](#testing-and-acceptance)).
- **Pflichtprüfungen vor dem Bundle-Build:**
  1. **SDK Doctor** (`RAUM -> Building Blocks -> Check`, oder im Batch-Modus `Raum.Sdk.Editor.SdkCheck.RunBatch`) bis `errors == 0`; jede verbleibende Warnung beheben oder begründet erlauben (`-checkAllow`).
  2. **Voice & Sound:** `RAUM -> Voice Check` und `RAUM -> Sound Check` auf Abdeckung und Zonen prüfen.
  3. **Bundle-Build für Zielplattformen:** `AssetBundleBuildSettings` mit `addPlatformToFilename` und `useAssetBundleExtension` aktiv für alle Zielplattformen aus `RAUM_MODE.md` bauen. Alle Plattformen sind empfohlen; Pflicht sind Android (Quest) und Windows (Pixel Stream), bei einem WIP oder MVP genügt eine.
  4. **XR-Setup und TextMeshPro des Projekts:** OpenXR und XR Plug-in Management sind für Android und Windows eingerichtet (*Render Mode* *Single Pass Instanced*); sonst fehlen den Bundles die VR-Shader-Varianten, auf Quest erscheint der Inhalt nur auf einem Auge, der Check meldet `xr-setup-missing` und **Build Bundles** bricht ab. Wird TextMeshPro benutzt, sind einmal je Projekt die *TMP Essential Resources* importiert (Check `tmp-resources-missing`). Bedingungen, visionOS und Abhilfe: [build-practice.sdk.md](../../../locations/setup/reference/build-practice.sdk.md#xr-setup-je-plattform).
- **Bundle-Typ vor dem Upload:** Upload-Liste mit Typ je Bundle gegen `bundle_type_check.py` prüfen; ein Bundle mit zwei Typen, mehrere Inhaltsquellen in einer Definition oder ein Bundle `sdkshowroom` sperrt die Lieferung. Regel und Zuordnung: [object-assetbundle.sdk.md](../../../locations/setup/reference/object-assetbundle.sdk.md#bundle-typ).
- **Abnahme in der RAUM-App:** Exportierte `.assetbundle`-Dateien in einem RAUM-Test-Workspace prüfen (Hochladen: [RAUM Help Center](../../../shared/core/reference/raum-help-center.md#hc-07-asset-management-upload-download-3d-media-assets)), mit Zielgerät (Quest / Desktop) sowie bei Mehrbenutzer-Funktionen mit zwei Teilnehmern (inkl. Nachzügler) testen.

<a id="testing-and-acceptance"></a>

## Test und Abnahme

Quelle: README, Abschnitt `testing-and-acceptance`.

Der Play Mode zeigt nur deine eigenen Modelle, Animationen und Lichter (README `#testing`). Alles, was Personen betrifft,
wird in RAUM getestet, mit dem Bundle, das du hochgeladen hast.

- **Dein Workspace ist der Test-Workspace.** Teste dein Bundle in einem eigenen Workspace in RAUM (Hochladen und Beitreten: siehe Help-Center-Verweis unten). Für Multiplayer melde dich mit demselben Account gleichzeitig auf
  einem **zweiten Gerät** an, also einem Headset und der Desktop-App oder zwei Headsets. RAUM stellt weder einen zweiten
  Account noch Hardware.
  RAUM-Bedienung: siehe [RAUM Help Center](../../../shared/core/reference/raum-help-center.md), Anker `#hc-07-asset-management-upload-download-3d-media-assets` und `#hc-05-team-workspace-create-a-workspace`
- **Ein Account auf zwei Geräten ist eine Person.** Geteilter Zustand, spätes Beitreten, Momente, Zurückkommen und
  Speichern testest du mit deinen zwei Geräten. Alles **pro Person** sieht auf beiden eine Person: Group Value *Mine*,
  Player Badges, Teams, Record Store *One Per Person* und ein *Required Badge* (README `#group-value-multiplayer`,
  README `#group-ranking-multiplayer`, README `#hit-target-pitfalls`, README `#record-store-per-person`). Um das mit
  zwei Personen zu testen, tritt eine zweite Person mit eigenem RAUM-Account deinem Workspace bei; bis dahin
  bleibt es offen (unten).
- **Test des gespeicherten Zustands** (Speichern muss für den Workspace eingeschaltet sein, siehe README `#saved-state`):
  1. Erst allein: Der Check-Tab ist sauber, das Bundle ist aus der gespeicherten Szene für Android und Windows gebaut und
     nach der letzten Änderung neu hochgeladen.
  2. Ändere, was behalten werden soll (öffne die Tür, schließe einen Versuch ab, wähle eine Variante) und verlasse die
     Sitzung. Die letzte Person, die geht, speichert sofort.
  3. Tritt wieder bei. Was *Save With Session* an hat, ist so, wie du es verlassen hast. Ein Timer läuft von seiner
     gespeicherten Zeit weiter, eine Fahrt gilt als angekommen, ein laufender Versuch kommt abgebrochen zurück. Player
     Badges, Zählungen der Presence Zone, Positionen greifbarer Objekte, Snap Zones und Bewegungspfade starten
     absichtlich frisch.
  4. **Nachzügler:** Person A ändert etwas, während Person B draußen ist; B tritt danach bei. B muss den aktuellen Zustand
     sehen und nichts von den Momenten (Töne, Effekte), die vorher geschahen (README `#late-joiners`).
  5. **Zurückkommen nach verlorener Verbindung:** B verliert die Verbindung (Headset ablegen, WLAN ausschalten) länger als
     etwa 10 s: A sieht B stillstehen, dann ist B einige Sekunden später weg. B tritt mit demselben Account wieder ein und
     ist ein Nachzügler wie jeder andere. Der Absatz *Multiplayer* der Komponente sagt, was B vorfindet; alle Komponenten
     in einer Tabelle: README `#people-come-and-go`. Den Workspace absichtlich zu verlassen und wieder
     einzutreten ist derselbe neue Besuch (README `#what-the-sdk-does-not-do`).
  6. **Der Host geht:** Bei drei Personen geht der Host (die erste Person der Sitzung). Die anderen machen mit allem
     Geteilten weiter; README `#people-come-and-go` listet, was ein neuer Host übernimmt.
- **Nachweis.** Sage, was lief und was offen bleibt:
  - der Check-Tab sauber (README `#check-findings`) und ein Screenshot des Building-Blocks-Fensters (Tab Check) als Beleg;
  - das Bundle für Android und Windows (bei WIP oder MVP mindestens eine Plattform) ohne Fehler gebaut (`build-report.txt` listet jedes Bundle);
  - wenn dein Inhalt eine Kopie eines Exponats der SDK-Beispielszene ist, nenne das Exponat: Seine Tafel *Check by hand*
    listet, was nur ein Mensch beurteilen kann. Die SDK-Beispielszene zeigt das als Funktionsnachweis; nicht als Vorlage
    kopieren (→ [SDK-Beispielszene](../../../locations/setup/reference/sdk-beispielszene.sdk.md#beispielszene));
  - die Schritte oben, die mit zwei Geräten liefen (geteilter Zustand, Nachzügler, Zurückkommen, Speichern, Host geht);
  - alles **pro Person** bleibt **ungetestet**, bis ein zweiter Account es durchlaufen hat. Schreibe es als offen auf,
    nicht als erledigt.
- **Nichts passiert?** Gehe [Fehlersuche](fehlersuche.sdk.md#when-nothing-happens) durch, bevor du einen Fehler meldest (Übertragung:
  [fehlersuche.sdk.md](fehlersuche.sdk.md)).

> **Beispielszene:** Das Bundle `sdkshowroom` gehört nie in eine Lieferung. Ausprobieren nur in einem eigenen Test-Workspace, nie in einer Lieferung
> ([sdk-beispielszene.sdk.md](../../../locations/setup/reference/sdk-beispielszene.sdk.md)).

**Test- und Lieferstand binden.** Vor dem Test, nach dem Test und beim Export die Prüfsummen (SHA-256) aller Quelldateien des Projekts mit relativen Pfaden erfassen; Testfilm und Plattform-Bundle gehören zu genau diesem Stand. Frühere Lieferungen bleiben getrennt aufbewahrt. Ein bestandener Lauf einer älteren Fassung belegt keine geänderten Inhalte.

