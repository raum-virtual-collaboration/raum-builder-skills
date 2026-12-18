# Fehlersuche: wenn nichts passiert

- **Wofür:** Checkliste, die du abarbeitest, bevor du Hilfe holst, wenn in RAUM etwas nicht reagiert.
- **Wer liest das:** Wer Inhalt für RAUM mit dem Creator SDK baut und einen Fehler meldet oder eingrenzt (Builder, Prüfer).
- **Quelle:** README, Abschnitt `when-nothing-happens`

<a id="when-nothing-happens"></a>

## Wenn nichts passiert

Gehe diese Liste durch, bevor du um Hilfe bittest:

- [ ] **Szene gespeichert** vor dem Build (R3): Ungespeicherte Kopien synchronisierter Komponenten spiegeln sich
      gegenseitig.
- [ ] **Check-Tab sauber:** `RAUM → Building Blocks`, Tab Check listet keine Fehler für die geöffneten Szenen (ein Prefab
      nur über eine Instanz in einer Szene, siehe → [Prefabs](../../../locations/setup/reference/combining-blocks.sdk.md#prefabs)).
- [ ] **Collider vorhanden:** Der Button, die Zone oder das Snap-Ziel hat einen Collider; Zonen (Presence Zone, Speak
      Aloud Zone) brauchen *Is Trigger* an, Buttons sollten es an haben.
- [ ] **Rolle erlaubt:** Deine Rolle steht in *Allowed Roles* des Buttons und in jeder Role Visibility darüber. Im Editor
      zählt alles als erlaubt, in RAUM nicht.
- [ ] **Event an das Richtige verdrahtet:** Das Objekt im Event-Slot ist das, das die Komponente trägt, und die Funktion
      ist die, die du meintest. Eine Funktion, die unter *Static Parameters* gewählt wurde, nimmt immer den im Inspector
      getippten Wert; unter *Dynamic …* nimmt sie den Wert des Events ([Erstes interaktives Objekt](../../../interactive-assets/interactions/reference/erstes-interaktives-objekt.sdk.md#first-interactive-object)).
- [ ] **Networked wie beabsichtigt:** Ein Button mit *Networked* aus führt seine Events nur auf dem Gerät der drückenden
      Person aus; die anderen sehen nur, was synchronisierte Komponenten zeigen. Eine Voice Zone, eine Music Speaker Group
      oder ein von ihm aufgerufenes `SetInteractable` ändert sich nur für diese Person (R7).
- [ ] **Step-Aufrufe aus Zustands-Events:** `SelectNext()`, `Toggle()`, `Add()` … aus einem Toggle-, Zonen- oder
      Ankunfts-Event laufen einmal pro Gerät und noch einmal für Nachzügler. Verschiebe sie nach On Clicked (R4).
- [ ] **Bundle aktuell:** aus der gespeicherten Szene gebaut, für **Android und Windows**, und nach der letzten Änderung
      neu hochgeladen.
- [ ] **RAUM-App neu genug:** *„This content needs a newer RAUM version“* heißt, die App ist älter als dein SDK (siehe
      *SDK version stamp* in der README). Keine Warnung beweist nichts: Neuere Komponenten fehlen in älteren Apps
      stillschweigend (README `#app-version`).
- [ ] **Bot stumm?** Er spricht nur in der RAUM-App, nicht im Play Mode von Unity (README `#bot`).

**Weiter festgefahren?** Hilfe holst du über das RAUM Help Center. Halte bereit: den SDK-Stand (erste Zeile der README),
die Unity-Version, das Gerät und die Build-Plattform, die Schritte, mit denen man das Problem sieht, was du erwartet hast
und was geschah, die Check-Codes und die Zeilen aus `build-report.txt`. Keine Passwörter und keine persönlichen Daten
anderer Personen.

RAUM-Bedienung: siehe [RAUM Help Center](../../../shared/core/reference/raum-help-center.md) (Adresse des Help Center; dort Hilfe und Support)
