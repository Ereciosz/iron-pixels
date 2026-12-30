# Iron Pixels: Tank Proving Ground

A retro pixel-art, top-down tank game inspired by World of Tanks. The whole game is one HTML file (`index.html`): every sprite is drawn by code and every sound is synthesized with the Web Audio API. There are no images, no audio files and no libraries.

**Play:** https://ereciosz.github.io/iron-pixels/
(on a phone, open it in Chrome and use **⋮ → Install app** to get a home-screen icon that also works offline)

![Garage](docs/garage.png)

| Ruined City | Scorched Oasis |
|---|---|
| ![Ruined City](docs/combat.png) | ![Scorched Oasis](docs/desert.png) |
| **Black Mire: wading through the river** | **Boss fight: Sirocco** |
| ![Black Mire](docs/swamp.png) | ![Boss fight](docs/boss.png) |
| **Destroyed Factory by firelight** | **Frozen Pass on a phone** |
| ![Destroyed Factory](docs/factory.png) | ![Phone](docs/phone.png) |

## What's in it

- **3 tanks**, each with its own special shell and skill:

  | Tank | Special shell | Skill (E) |
  |---|---|---|
  | Light | FLAMER: short-range flamethrower that heats up the gun | Recon Flare: reveals enemies around you |
  | Medium | HESH: lobbed grenade that sets the target on fire, 10 per life | Field Repair |
  | Heavy | CANISTER: shotgun blast of 7 pellets, 12 per life | Juggernaut: fast charge with strong rams |

- **Real tank combat:** shells travel instead of hitting instantly. Armor angle, penetration, ricochets and overmatch all count. Hits can break tracks, the engine or the gun, start fires or blow up the ammo rack.
- **6 maps, each with its own boss and music:** Green Valley, Frozen Pass, Ruined City, Destroyed Factory, Scorched Oasis and Black Mire.
- **Enemy AI:** enemies take cover and peek out, angle their armor, flank and ram, and react to being shot.
  - Enemy types: light, medium and heavy tanks, artillery (SPG) and recon jeeps.
  - About 1 in 5 gun tanks is an elite variant.
- **Modes:**
  - **Story:** all 6 maps in a row, each harder than the last, with upgrades along the way.
  - **Endless:** waves that keep getting harder, with a boss every 5th wave. Enemies always know roughly where you are, but they still need to see you to shoot. Upgrades work as in Story, and every 10 kills you can change your tank.
  - **Combat** and **Training:** free play.
- **Maps:** 6 hand-made maps, plus random maps from a 6-character seed. The same seed gives the same map on every device, so you can share a seed with a friend.
- **Ground matters:** ice, oil, dune sand and mud change how you drive. In the swamp you can wade through the river at a crawl, or look for a bridge.
- **Light and weather:** normal-mapped lights with real shadows (muzzle flashes, explosions, fires, headlights), snow, and rain that depends on the map seed. The menu has HIGH (PC), LOW (phones) and OFF.
- **Fog of war and spotting:** camouflage, bushes, view range and a "you've been spotted" warning lamp.
- **Pickups:** repair kits, scan, speed boost, faster reload, shield, and a wingman (an AI ally tank).
- **Phone controls:** 3 drive modes (fixed stick, floating stick, cruise), 3 aim modes, hold-to-move, pause menu and a UI size setting.

## Controls

| | PC | Phone |
|---|---|---|
| Drive | WASD | left stick (3 drive modes in the menu), or hold a spot on the map |
| Aim | mouse or arrow keys | tap or drag (3 aim modes in the menu) |
| Fire | left click or Space | FIRE button |
| Ammo | 1 / 2 / 3 | ammo buttons |
| Skill | E | skill button next to FIRE |
| Lock target | right click | aim assist |
| Zoom | mouse wheel or + / − | + / − next to the minimap |
| Menu / pause | P | MENU |
| Upgrade (Story, Endless) | U | UPGRADE READY button |
| Change tank (Endless) | C | CHANGE TANK button |
| Random map / classic map (garage) | R / C | RANDOM / CLASSIC |
| Garage | Esc | menu → Garage |
| Debug menu | ` or F9 | menu → Debug |

## Co-op (switched off for now)

Co-op is hidden from the menu and its code is not updated. Set `COOP_MENU` to `true` in `index.html` to bring it back. How it worked:

Garage → press **MODE** until it says **CO-OP** → pick a tank → **HOST GAME** or **JOIN GAME**.

- **With the co-op server** (see [`worker/README.md`](worker/README.md)): the host gets a 4-letter room code, and relay servers (TURN) get through strict networks.
- **Without a server:** pairing uses long copy/paste codes. This works on the same Wi-Fi and on most home networks.

The host's browser runs the whole game. The guest drives its own tank locally and receives the world 20 times a second.

## Repository layout

```
index.html        the game (everything: engine, art, audio, UI, networking)
manifest.json     app install info (name, icon, landscape, fullscreen)
sw.js             offline cache for the installed app
icons/            app icons
worker/           Cloudflare Worker for co-op room codes + TURN credentials
tests/            headless checks (syntax, single player, desert and swamp, two-browser co-op)
docs/             screenshots
CHANGELOG.md      version history
CLAUDE.md         notes for AI-assisted development
```

Inside `index.html`, the script is split into 27 numbered sections, with a table of contents at the top of the script.

## Development

No build step: edit `index.html` and open it in a browser.

```bash
pip install playwright && python -m playwright install chromium
tests/run_all.sh          # syntax check + smoke, desert/swamp and light/weather tests (COOP=1 adds the co-op test)
```

GitHub Actions runs the same checks on every push (see `.github/workflows/test.yml`).

GitHub Pages serves the repository root, so a push to `main` is live a minute later. Installed apps pick up the update the next time they're opened online.
