# Interaktion mit Creator-SDK-Bausteinen

## Tür im Creator-SDK

Im Creator-SDK baut man diese Tür nicht mit den Komponenten dieses Kapitels, sondern mit dem Interactive Hinge: Felder, Verhalten und Befunde stehen in der SDK-README (`#interactive-hinge`, `#check-findings`), Erfahrungswerte in [components-experience.sdk.md](../../../locations/setup/reference/components-experience.sdk.md), Tabelle „Komponenten: README-Anker und Projekterfahrung“. Dieses Kapitel gilt dafür nicht.

**PIN-/Code-gesicherte Tür (Muster im RAUM Creator Kit):** Ziffern-`InteractiveButton`s → `StepSequence` (prüft die richtige Reihenfolge und öffnet den `InteractiveHinge` bzw. gibt das Schloss frei), optional `RoleVisibility` für Personal-Override/Reset, und ein solider (nicht-Trigger-)Collider auf dem geschlossenen Türblatt (nicht auf `Ignore Raycast`), damit der Teleport-Strahl eine geschlossene Tür blockiert.

## Verdrahtung von Button-Events im Creator-SDK

Creator-SDK-Verdrahtungsmuster: [recipes-wiring-scoring.sdk.md](../../../locations/setup/reference/recipes-wiring-scoring.sdk.md). Im Creator-SDK gilt für relative Aufrufe: Synced Value `Add`/`Increment`/`Decrement` und Record Store `Begin`/`Mark` aus einem Button-*On Clicked* (networked oder nicht; ein networked Klick zählt einmal), nie aus Toggle-/Zustands-Events; Ride-Area- und Bot-Methoden sind aus *On Clicked* in Ordnung (ein networked Klick zählt einmal), `Next()`/`Previous()` aber Schrittaufrufe und nie aus Zustands-Events oder Timern. R4 gilt allgemein so: *On Clicked* darf jede Methode, Zustands-Events nur Set-Aufrufe; der Doctor-Check `CheckStepCallsFromStateEvents` warnt bei Button-Toggle-Events (SDK-README `#rules` R4, `#interactive-button`).

## Unter-Interactables im platzierten Model

**Unter-Interactables im platzierten Model** (Interactive Slide, Interactive Hinge: der Griff ist ein eigenes `VRTK_InteractableObject` unterhalb des Models; Beispiel Bogen: „spannen skaliert den Bogen“):
- Deshalb die Model-Collider rund um den Griff in **Ignore Grab Collider** (SDK, README `#ignore-grab-collider`) eintragen — den Griff selbst **nie**: die Komponente setzt `Physics.IgnoreCollision` zwischen Hand und Collider, ein eingetragener Griff ist gar nicht mehr greifbar. VRTKs `ignoredColliders` hilft hier auch nicht (gleicher Mechanismus).
- Den Griff nicht sperren (Interaction Scope, *Locked*), wo Leute hingreifen: die Hand fällt sonst auf das Model durch und skaliert. Stattdessen die **Wirkung** sperren (Bogen: Sehne immer ziehbar, ein lokales Relais hinter einem Event Gate „Pfeil eingelegt“ entscheidet, ob das Loslassen schießt). README `#handle-in-placed-model`.

## Komponenten für Türen, Lifte, sprechende Figuren und Operator-Bereiche

Interactive Hinge, Ride Area, Bot, Player Badge/Badge Visibility, Snap Drop Zone.
