# Notes for working on Iron Pixels

## Ground rules
- The game stays a **single `index.html`** with **zero external assets**: art is procedural (canvas), audio is Web Audio, there are no CDNs. `manifest.json`, `sw.js` and `icons/` exist only for installing the app.
- The owner plays on an **Android phone (landscape)** and a **PC**. Check both layouts after UI changes (`tests/out/phone.png`).
- After a change, reply with a **short changelog**, not a long write-up. The owner likes English grammar notes at the end of replies.

## Code map (inside `index.html`)
The script has a table of contents at the top. Its 27 sections cover:
- utilities, font, canvases;
- classes, sprites, maps, world generation, navigation, audio, music;
- state, match flow, pickups, story, wingman, input;
- collision, spotting, effects, combat, boss, enemy AI;
- player and update, rendering (world, HUD), boot;
- network co-op.

Key facts:
- **Two stacked canvases:** `#w` (world, `WPX` pixel scale) and `#c` (UI, `UIPX`). Both are sized in device pixels / DPR, and the GPU does the scaling. Do not go back to compositing into one big canvas: that stuttered on high-DPI phones.
- **Browsers:** create every 2D context with `getContext('2d', C2D)`. `C2D` keeps Firefox canvases on the CPU, which is about 4 times faster there; Chromium keeps its GPU canvas. Mouse handlers must ask `fakeMouse(e)` first: phones send mouse events after touches.
- **2.5D look:** the camera is a point above the screen centre (`setView()`: `VCX`, `VCY`, `VK`). A point `z` px above the ground is drawn at `liftX(x, z)`, `liftY(y, z)`: use these for anything that is not on the ground. Physics stays 2D. `drawWorld` draws props, crates, trees, supply boxes and tanks sorted by base y. One sun (`SUN`, `SHX`/`SHY`) lights everything; use `sunShadow()`/`castHull()` for shadows.
  - **`Field`:** float height-map models. Tanks (`hullModel`, `turretModel`, `barrelModel`, boss variants) go through `renderField()` at any heading and sideways lean, cached in `spriteLRU`; `gfxT` limits new sprites per frame. Rocks, trees, towers and cars go through `fieldSlab()`.
  - **`Block`:** integer height maps for walls, buildings, crates and supply boxes. A face function paints the south wall, its `.side` paints the east and west walls. `buildProps()` picks the painter and heights from the `BUILD` table (one row per theme).
  - **Slabs:** `Block.slab()` and `fieldSlab()` cut a model into one-pixel layers in one atlas canvas; `drawSlab()` stacks them in perspective. City houses set `b.base` (solid height, drawn as flat walls) and `b.parts` (small layers for roof fittings) to save draw calls.
  - `genTerrain()` writes colour plus a height map, then lights it. Per-pixel loops read noise from the row buffers `B1`..`B5` (`noise.row()`), because single noise calls are several times slower. `ROADM` and `ICE` affect gameplay: do not change them for looks.
- **Light** (section 24): `LIT.mode` is `high`, `low` or `off`; `litOn()`, `litHigh()`, `setLights()`. The owner's phone struggled with the WebGL version, so phones start with LOW. Do not make LOW depend on WebGL, canvas-to-canvas copies of the whole screen or per-frame full-screen effects.
  - **LOW** (`drawLightsLow()`, `lightPatch()`): half-size light pictures from ground colour and slope (`LO.alb`) and wall heights (`LO.hgt`), computed once per light (moving headlights a few times per second), drawn with `lighter` on the bare ground before props and tanks. At most two new pictures per frame.
  - **HIGH** (`collectLights()`, `LIT.render()`): when `LIT.cap` is set, every sprite canvas carries a normal picture next to its colours (tank sprites: right half, slabs: lower half; red/green = normal, blue = height x `NH`, 255 = water). While `NRM` is 1, `drawSlab()`/`drawSpr()` draw those into `LIT.ncv`; WebGL lights them with shadows from `LIT.heights()` and tank boxes.
  - New light: push to `flashes`, or add it in both `collectLights()` and `drawLightsLow()`. New prop or sprite: fill its normals with `encN()`. No WebGL and a lost context must keep working.
  - Owner's results with v19.1 on the phone: Chromium 90 fps, even HIGH runs well; Firefox 20 to 30 fps (fixed in v19.2 with `C2D`).
  - `frame()` skips every other frame on 120 Hz touch screens. FPS METER is in the debug menu.
- **Menus:** `drawMenu()` (columns of items plus a row of big buttons) and `drawButton()` draw all menus; add an item in `drawPauseMenu()` or `drawDebugMenu()`. The phone test checks that all buttons fit on a phone at every UI size.
- **Touch driving:** `driveMode` is `fixed`, `floating` or `cruise` (`stickDown()`, `stickMove()`, `stickUp()`, `cruiseCheck()`). `touch.sx/sy` is the centre of the stick, `touch.cruise` the direction that is kept without a thumb.
- **Weather:** `WEATHER` per style, `rollWeather()` sets `wx.rain` from the map seed (classic maps: random per match), `daylight()` gives the dimming, `drawPrecip()` scrolls a few tiles (many small shapes in one path are slow on phones). Looks only. `AMBIENT` dims the daylight and turns headlights on.
- **Track prints:** `addMark(x, y, angle, width)`, stamps from `markAtlas()`.
- **`CLASSES`** holds the shared stats. **`PLAYER_TUNE` + `playerBase()`** add player-only tweaks (heavy-tank buff). Enemy-only vehicles: `CLASSES.spg` and `CLASSES.recon`.
- **Per-class ammo** is in `CLASSES.<k>.ammo`, and `AM(t, i)` looks it up. Limited shells use `max`, counted in `t.ammoLeft`.
- **Skills:** `SKILLS`, `skillOf()`, `activateSkill()`, `updateSkill()`.
- **Bosses:** `BOSSES` per map, `updateBoss()`, burst tuning in `BOSS_BURST`.
- **View range:** always ask `viewOf(t)` (class view range x map mist x sandstorm), never `t.c.view`. Spotting, fog of war, minimap circle and AI use it.
- **Fog of war:** two multiply maps at 1/4 size, `exCv` (explored) and `fogCv` (current view); `paintSight()` draws the soft edge.
- **Ground and water:** 4 px masks `ROADM`, `ICE`, `SOFT` (`softMul(t)` slows by weight, tuned in `curMap.soft`). Deep water is a distance field: `waterAt(x, y)` < 0 is water. Maps with `wade: true` (swamp) let tanks crawl through it (`t.wade` 0..1, `WADE_SPEED`), elsewhere it blocks them (`waterPush()`). Never shells or sight. Maps define `river`, `ponds` and `fords`; roads become bridges by themselves. Grids: `NAV` = where tanks can drive, `DRY` = the same without water (default for `walkable()`/`nearestFree()`, so spawns and AI goals stay dry), `WADE` = costly water cells in `findPath()`. `ANAV` is the amphibious boss's grid, `DEEP` its diving spots.
- **Co-op is frozen:** switched off with `COOP_MENU`. The owner dropped it: do not update its code (section 27, `netEv()`, `NET` checks) for new features until told to enable it again.
- **`window.__game`** exposes internals for the tests. Keep the names the tests use.

## Testing
```bash
tests/run_all.sh     # syntax + tests/smoke.py + tests/phone.py + tests/maps.py + tests/lights.py; COOP=1 adds the frozen tests/coop.py
```
CI runs the same checks on every push. Add a check to `tests/smoke.py` (or `tests/phone.py` for touch and menus, `tests/maps.py` for desert/swamp rules, `tests/lights.py` for light and weather) for any new feature that can be verified headless.

## Publishing
GitHub Pages serves the `main` branch root. Pushing to `main` deploys. Update `CHANGELOG.md` with each change.

**After every push to `main`, also do these two things** (GitHub and the artifact are not linked, so the artifact goes stale otherwise):
1. Publish `index.html` to the claude.ai artifact "Iron Pixels - Tank Proving Ground" (slug `fcde1303-22ed-4477-9c73-621ba146f262`). Update that artifact, do not create a new one. It is public, so read its current version first and use the version number as the label.
2. Send `index.html` to the owner in the chat.

If the session has no artifact tools, say so in the reply, so the owner knows the artifact is behind.
