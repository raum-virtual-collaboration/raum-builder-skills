# RAUM Content Guide — text, shadows and lighting

How to build text, shadows and lighting so your content looks like part of RAUM and runs smoothly on Quest
headsets. Rules are numbered **T** (text) and **S** (shadows and lighting) so they can be referenced. The button
rules **B** and the parts of text and shadows that name a component of the Creator SDK are in
`content-guide.sdk.md`. Rule numbers and section numbers are unchanged; every rule lives in exactly one
of the two files.

**RAUM baseline** values are the reference values of the RAUM app. Use them to match the rest of the app.
Where a rule gives a range, stay inside it. Where it says *never*, the reason is performance on Quest or a
multiplayer problem.

---

## 1. Text

### 1.1 Font

Use your own corporate font or any font you are licensed to embed — RAUM does not prescribe the typeface. Keep it
to one family: a **regular** weight for body text and a **semibold/demi** weight for headings and labels. RAUM's
own UI uses a geometric sans (regular for body, demi for headings); a clean sans with open letter shapes reads
best in a headset. Avoid thin/light weights below heading size and decorative or script fonts.

Create the font asset with **Window → TextMeshPro → Font Asset Creator** (the creator needs the *TMP Essential
Resources*; a project that brings its own TMP resources instead follows T11):

| Setting | Value |
|---|---|
| Sampling Point Size | 80–90 (Auto Sizing off) |
| Padding | ≈ 10% of the sampling size (8–9) |
| Packing | Optimum |
| Atlas Resolution | 1024 × 1024 (2048 only for large character sets) |
| Character Set | Custom Characters: ASCII + your languages' letters (ä ö ü ß é …) + € – „ " ‚ ' ' … ™ |
| Render Mode | SDFAA |
| Atlas Population Mode (on the created asset) | **Static** |

Every weight is its own font asset. Use the real bold/demi asset, not the *Bold* style button on the regular one
(that only thickens the outline and looks smeared at small sizes).

### 1.2 Component and material

- **TextMeshPro (3D)** — *GameObject → 3D Object → Text – TextMeshPro* — for signs, labels, wall text, button
  labels. This is what RAUM uses for everything that sits in the room.
- **TextMeshPro – Text (UI)** only for real panel layouts (lists, multi-column info boards) — one world-space
  Canvas per panel, never one Canvas per text. Canvas scale 0.001 (1 unit = 1 mm).
- Shader **TextMeshPro/Mobile/Distance Field**. Not the desktop *Distance Field*, not *Overlay* (draws through
  walls), no glow.
- Outline or drop shadow only when the text sits on a busy/photographic background — as a **second material
  preset** of the font asset, not on its default material.

### 1.3 Size

What counts is the **cap height** in the room (height of a capital letter). For TextMeshPro 3D with scale 1:
cap height ≈ Font Size × 0.072 **m** — e.g. Font Size 0.4 → ≈ 3 cm, Font Size 1 → ≈ 7 cm (measured in the Unity editor).
Keep the text object's scale at 1 and set the size with *Font Size* only; check the result in a render at eye height.

| Use | Read from | Cap height | RAUM baseline |
|---|---|---|---|
| Room / door sign | 3–8 m | 4–6 cm | room sign 4.1 cm (uppercase), door sign 5.7 cm |
| Wall board / poster heading | 1–3 m | 1.4–3 cm | wall templates 1.4 cm |
| Wall board body text | 1–2 m | 0.8–1.2 cm | wall templates 0.8 cm |
| Button label | 0.4–0.8 m (arm's length) | 0.8–1.5 cm | — |
| Small print on hand-held / table objects | 0.3–0.6 m | ≥ 0.4 cm | — |

Rule of thumb: **cap height ≥ 3 mm per metre of reading distance**, never below 0.4 cm. Headsets have far less
resolution than a monitor — what is readable in the Scene view is often not readable in RAUM. Check in a headset.

### 1.4 Color and style

| Text on | Color | RAUM baseline |
|---|---|---|
| Dark or photo backgrounds, signs | #FFFFFF | 60% of RAUM text |
| Light panels | #323232 | |
| Secondary text | #5E5E5E (on light) / #999999 (on dark) | |
| Accent | one brand color per location, for headings or highlights only | |

- Contrast ≥ 4.5 : 1 against what is actually behind the text (incl. the lightmap on that wall).
- Signs and short labels: UPPERCASE, like RAUM's room signs. Body text: sentence case.
- Character and line spacing 0 unless your brand guide says otherwise. Left-aligned body text; centered only for
  short labels and signs.
- Text is flat on its surface, 1–2 mm in front of it (no z-fighting), facing the reading position.

### 1.5 Performance

- **Auto Size off** (RAUM: off on 99% of texts) — it re-lays out the text repeatedly.
- **Raycast Target off** on every text. Buttons are pressed through their own colliders, not the text.
- Budget per location (RAUM baseline, not an SDK limit): ≤ 3 font assets, ≤ 2 material presets per font, ≈ 50 text objects on Quest. Long text
  (manuals, tables) belongs in an image/PDF on a Billboard, not in hundreds of text objects.

> *Component per way: see `content-guide.sdk.md` §1.5 (Rich Text, changing text, runtime names).*

### 1.6 Languages

> *Component per way: see `content-guide.sdk.md` §1.6.*

### 1.7 Text rules

| # | Rule |
|---|---|
| T1 | One font family, max. 3 font assets per location; real bold/demi assets, no faux bold. |
| T2 | Font assets: Static atlas, SDFAA, 1024², sampling 80–90, padding ≈ 10%, character set limited to your languages. |
| T3 | Shader TextMeshPro/Mobile/Distance Field. No Overlay, no glow, no desktop SDF shader. |
| T4 | TextMeshPro 3D for everything in the room; UI text only inside one world-space canvas per panel (scale 0.001). |
| T5 | Cap height ≥ 3 mm per metre of reading distance, never < 0.4 cm. Text scale 1, size via Font Size. |
| T6 | White on dark, #323232 on light, contrast ≥ 4.5 : 1, one accent color. |
| T7 | Auto Size off, Raycast Target off, Rich Text off unless needed. |
| T8 | No text updated every frame; long text as an image, not as text objects. |
| T10 | Check readability in a headset at the real reading distance before delivering. |
| T11 | A project that brings its own TMP resources: do **not** click *Import TMP Essentials* when Unity offers it — it creates a second `Assets/TextMesh Pro` with its own TMP Settings. Check GUID references first, then delete the duplicate. Check that every character of your strings is in the font asset (`m_Unicode` / character table): in one project the dynamic LiberationSans SDF atlas had umlauts and ß, but no em dash and no arrows. Use only glyphs the font asset has, or add them |
| T12 | Check hint and sign texts against what was actually built: a sign pointed to pink/cyan portals while all portals had the same colour. One word, one meaning: "Ziel" meant both the target time and the stop button and confused testers — keep a meaning table (term → one thing) across all texts. |

> *Rule T9 (texts filled from RAUM at runtime) is in `content-guide.sdk.md` §1.7.*

---

## 2. Shadows and lighting

### 2.1 How RAUM does it

**RAUM uses no realtime shadows.** All RAUM locations are fully baked: light and shadow are in lightmaps, the
lights are switched off after baking. Movable things (tools, furniture, grabbables, doors) cast no shadow at all.
They are lit by **light probes** and look grounded because they carry a **fake contact shadow**: a flat mesh under
or behind the object with a soft, transparent shadow texture, part of the model. Build your content the same way.

A realtime shadow-casting light in your content switches on a shadow pass in the headset that renders every
shadow-casting object again — expensive on Quest, and it looks different from the rest of RAUM.

> *Hinweis zum Skill: Echtzeitlicht ist nur mit Performance-Hinweis erlaubt. Lightmaps sind standardmäßig 2048 groß, 4096 nur mit Begründung, wenn 2048 nicht reicht ([model-scene-rules.md](model-scene-rules.md)). Bake-Varianten: Lookup-Tabelle im Lookdev-Segment.*

### 2.2 Static environment — Unity lightmapper (standard)

1. Mark everything that never moves **Static** (at least *Contribute GI* and *Batching Static*).
2. Lights: Mode **Baked**. No Realtime or Mixed lights in delivered content.
3. Lighting window (*Window → Rendering → Lighting*), new Lighting Settings asset:

| Setting | Value |
|---|---|
| Lightmapper | Progressive GPU |
| Lighting Mode | Baked Indirect (all lights Baked, so no shadowmask is needed) |
| Directional Mode | Directional |
| Lightmap Resolution | 10–20 texels/unit (up to 40 for small rooms; RAUM: 5–60 depending on size) |
| Max Lightmap Size | 2048 |
| Lightmap Compression | Normal Quality or High Quality — **never None** |
| Ambient Occlusion | on, Max Distance ≈ 1, Direct 0, Indirect 1 |
| Realtime Global Illumination | off |

4. Models need lightmap UVs: *Generate Lightmap UVs* in the model import settings, or a clean UV2 from your 3D tool.
5. Bake light probes and reflection probes (§2.5), then save the scene before building the bundle.
6. Check the bundle in RAUM on a headset: lightmaps loaded from a bundle should look like in the editor. If an
   area turns black or flat, tell your RAUM contact.

### 2.3 Static environment — Bakery (own licence only)

Bakery is not part of the SDK and is not supported by RAUM; use it only with your own Bakery licence, and only for
**Locations and scene Add-ons** — not for Spawnable Objects or Display Scenes.

| Setting | Value |
|---|---|
| Render Mode | Full Lighting (direct and indirect in the lightmap) |
| Directional Mode | Dominant Direction |
| Texels per unit | 10–40 (small rooms higher, large outdoor scenes lower) |
| Max auto resolution | 2048 for Quest |
| Unity lights | disabled after the bake (only the Bakery light components stay) |
| Bakery Volumes | **not supported** — RAUM shaders don't sample them; movable objects use light probes |

Keep the `!ftraceLightmaps` object in the scene root — RAUM refreshes the Bakery lightmaps from it after the
scene has loaded. Bake light probes after the Bakery bake (Bakery light probe mode *Legacy*).

### 2.4 Interactive and movable objects

Anything that moves, is grabbed, is spawned or is animated must **not** be baked into the lightmap — its shadow
would stay behind when it moves. Give it these renderer settings:

| Renderer setting | Value |
|---|---|
| Cast Shadows | Off |
| Receive Shadows | Off |
| Light Probes | **Blend Probes** (its only light source — with *Off* it looks flat and too bright/dark) |
| Reflection Probes | Blend Probes |
| Static flags | none |

> *Component per way: see `content-guide.sdk.md` §2.4 (shadow per kind of object).*

### 2.5 Light and reflection probes

- **Light probes are mandatory** as soon as anything movable is in the location. One Light Probe Group over all
  walkable and interaction areas: 1–2 m spacing, layers at ≈ 0.1 m, 1.2 m and 2.2 m, denser at light/shadow
  edges and around tables where objects are handled. Guide value ≈ 1,000 probes per location (no hard limit).
- **Reflection probes:** Type Baked, resolution 128–256, a few per room. No realtime reflection probes. Add
  *Optimize Performance* (README `#helper-components`) where the README recommends it.

> *Hinweis zum Skill: Die Probe-Anzahl hat kein hartes Limit; die Werte hier sind Richtwerte.*

### 2.6 Making a contact shadow

1. In your 3D tool, add a plane under the object (for wall objects: behind it), slightly larger than the footprint.
2. Bake an ambient-occlusion/shadow map of the object onto that plane: black shadow, transparent elsewhere,
   soft edges that fade to fully transparent before the plane's border.
3. Texture: 256² or 512² (one shared atlas for several objects is fine), alpha channel, no mipmap
   artefacts at the border.
4. In Unity: material **Universal Render Pipeline/Unlit**, Surface Type *Transparent*, Blending *Alpha*, base color
   black with alpha **0.2–0.5** (RAUM: 0.18 for slim door shadows up to 0.5 for soft box shadows).
5. Position the plane **2–5 mm** above the floor (or in front of the wall) so it does not flicker.
6. The shadow plane's renderer: Cast Shadows Off, Receive Shadows Off, Light Probes Off, no static flags, no
   collider.

The same bake can also darken the object itself: bake AO into the object's albedo or occlusion map on UV0
(not into lightmap UVs — movable objects have no lightmap).

### 2.7 Shadow and lighting rules

| # | Rule |
|---|---|
| S1 | Lights Baked by default (Bakery: Unity lights disabled); realtime or mixed light only with the performance and shadow note in §2.1. |
| S2 | Everything that never moves: Static (Contribute GI + Batching Static), lightmapped. |
| S3 | Lightmaps: 10–20 texels/unit (≤ 40), max 2048, compressed, directional, baked AO on. |
| S4 | Bakery only with your own licence and only in Locations / scene Add-ons; Full Lighting, Dominant Direction, no Bakery Volumes, keep `!ftraceLightmaps`. |
| S5 | Everything that moves, is grabbed, spawned or animated: Cast/Receive Shadows Off, Light Probes Blend, no static flags. |
| S6 | Grounding by a fake contact shadow (Unlit Transparent, alpha 0.2–0.5, 2–5 mm offset, 256–512² texture), never by a realtime shadow. |
| S7 | The contact shadow itself never casts, receives or uses probes; it has no collider. |
| S8 | No shadow floating under a lifted object: hide it while held, or don't use one on grabbables. |
| S9 | Moving parts are excluded from the bake; the static surroundings are baked with them in the rest position. |
| S10 | Light probes over all walkable and interaction areas (1–2 m, 3 layers, ≈ 1,000 as a guide value). Baked reflection probes 128–256. |
| S11 | Self-shadowing of movable objects is baked into their textures on UV0. |
| S12 | Never on Quest: realtime shadows, uncompressed lightmaps, realtime reflection probes, realtime GI, SSAO. 2048 is the standard lightmap size; 4096 only with a stated reason where 2048 is not enough. |
