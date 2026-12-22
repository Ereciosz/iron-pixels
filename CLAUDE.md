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
- **2.5D look:** the camera is a point above the screen centre (`setView()`: `VCX`, `VCY`, `VK`). A point `z` px above the ground is drawn at `liftX(x, z)`, `liftY(y, z)`: use these for anything that is not on the ground. Physics stays 2D. `drawWorld` draws props, crates, trees, supply boxes and tanks sorted by base y. One sun (`SUN`, `SHX`/`SHY`) lights everything; use `sunShadow()`/`castHull()` for shadows.
  - **`Field`:** float height-map models. Tanks (`hullModel`, `turretModel`, `barrelModel`, boss variants) go through `renderField()` at any heading and sideways lean, cached in `spriteLRU`; `gfxT` limits new sprites per frame. Rocks, trees, towers and cars go through `fieldSlab()`.
  - **`Block`:** integer height maps for walls, buildings, crates and supply boxes. A face function paints the south wall, its `.side` paints the east and west walls. `buildProps()` picks the painter from `solid.art`.
  - **Slabs:** `Block.slab()` and `fieldSlab()` cut a model into one-pixel layers in one atlas canvas; `drawSlab()` stacks them in perspective. City houses set `b.base` (solid height, drawn as flat walls) and `b.parts` (small layers for roof fittings) to save draw calls.
  - `genTerrain()` writes colour plus a height map, then lights it. `ROADM` and `ICE` affect gameplay: do not change them for looks.
- **`CLASSES`** holds the shared stats. **`PLAYER_TUNE` + `playerBase()`** add player-only tweaks (heavy-tank buff). Enemy-only vehicles: `CLASSES.spg` and `CLASSES.recon`.
- **Per-class ammo** is in `CLASSES.<k>.ammo`, and `AM(t, i)` looks it up. Limited shells use `max`, counted in `t.ammoLeft`.
- **Skills:** `SKILLS`, `skillOf()`, `activateSkill()`, `updateSkill()`.
- **Bosses:** `BOSSES` per map, `updateBoss()`, burst tuning in `BOSS_BURST`.
- **Co-op:** the host simulates everything (`netSnapshot()`, 20 Hz); the guest drives locally and applies snapshots (`netApplySnap()`). Host-only code paths check `NET.role !== 'guest'`.
  - Any new effect the guest should see must go through `netEv()`.
  - Any new per-enemy state the guest should draw must be added to the snapshot.
- **`window.__game`** exposes internals for the tests. Keep the names the tests use.

## Testing
```bash
tests/run_all.sh     # syntax + tests/smoke.py + tests/coop.py (starts tests/mock_signal.js)
```
CI runs the same checks on every push. Add a check to `tests/smoke.py` for any new feature that can be verified headless.

## Publishing
GitHub Pages serves the `main` branch root. Pushing to `main` deploys. Update `CHANGELOG.md` with each change.
