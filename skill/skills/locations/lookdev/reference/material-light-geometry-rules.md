## 6. Material, Licht, Geometrie

> **Collider.** Alle begehbaren Teile brauchen **Collider**; wo nicht teleportiert werden soll, ebenfalls Collider setzen.

> **Boden-Collider.** Der begehbare Boden ist **eigene Collider-Geometrie** ohne Renderer (`Colliders - Floor`, `Collider_Ground_Sand`, …). Bei Materialfragen nur Treffer mit aktivem Renderer zählen; bei Geometriefragen genau diese Collider.

> **Mindest-Höhe.** Für RAUM-Tools (3D Scene, Display): **462 cm lichte Höhe** dort, wo Tools stehen, damit alle Tools Platz finden. Höher ist egal; darunter **Warnung** (REVIEW, kein FAIL): „Tools können Decke/Geometrie durchdringen“.

> **Sichtblocker.** Sichtblocker als eigene Unlit-Flächen statt echter Wände sind zulässig.

> **Transparenz und Instancing.** Transparenz nur wenn unvermeidbar. GPU-Instancing aktivieren, unlit oder einfache URP-Shader bevorzugen, Prefabs für Wiederkehrendes.

> **Abgeschaltete Leuchtmittel.** Abgeschaltete Leuchtmittel sind ein **eigenes Material**, kein Schalter.
> *Aufbau eigener Kontaktschatten (Unlit Transparent, Alpha 0,2-0,5, 2-5 mm Versatz) und Renderer-Einstellungen beweglicher Objekte: [content-guide.md](../../../shared/core/reference/content-guide.md).*

---

