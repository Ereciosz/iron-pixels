# Changelog

## v19.4: new ways to drive on a phone
- MENU, MATCH, **DRIVE** switches between three modes. The game remembers your choice.
  - **FIXED:** the stick stays in the corner, as before (default).
  - **FLOATING:** the stick appears wherever your left thumb lands and follows it.
  - **CRUISE:** swipe a direction and let go, and the tank keeps driving. Tap the stick to stop. It also stops by itself when something blocks the way.
- In the new modes a short tap on the left side still locks a target. Dragging the aim works on the right side only.
- The phone checks have their own test file, `tests/phone.py`.

## v19.3: tidy menus, weather from the seed
- **Menu:** settings are sorted into DISPLAY, SOUND and MATCH, with RESUME and GARAGE as two big buttons side by side at the bottom. GARAGE now asks before it ends the match.
- **Debug menu:** same look, sorted into CHEATS, PLAYER, ENEMIES and MATCH, with shorter names. Switches show ON or OFF. New: RAIN switch. BACK TO MENU returns to the menu.
- **PC:** only MENU and GARAGE stay in the top right corner; the rest is in the menu, with its keyboard keys. All keys still work.
- **Weather:** Ruined City and the swamp are rainy about half of the time. The same seed always gives the same weather. Classic maps have no seed, so they roll for each match. The garage shows RAIN next to the seed. A dry city is sunny, without headlights.
- Clean-up: one button and one menu window for all menus, one function that starts a match, unused code removed.

## v19.2: phone fixes
- Fix: on some phone browsers every tap counted twice and the screen flickered between the phone and the PC layout. These browsers send a fake mouse click after each touch; the game now ignores it. A real mouse still works.
- Firefox: much faster. Its GPU canvas is slow at drawing many small pictures, so the game now asks it to draw on the CPU. Test in Firefox with the GPU canvas forced on: 55 fps before, 208 to 236 after.
- Firefox starts with LOW lights on PC too, because HIGH is slow there. The menu can still switch to HIGH.

## v19.1: light that runs on phones
- New light mode **LOW**, the default on phones. It looks nearly the same as HIGH (slopes, shadows, headlights, fires), but needs no WebGL: each light is a small picture that is computed once and then only fades. In my test it adds 1 to 2 ms per frame to v18.2; the first version added 10 to 17 ms.
- **HIGH** (the full normal-map version) is the default on PC only. The menu switches HIGH, LOW and OFF. If the game runs too slowly for four seconds, it goes one step down by itself.
- Rain and snow are drawn as a few scrolling pictures instead of hundreds of single drops.
- Track prints need half as many stamps.
- Phones with 120 or 144 Hz screens now draw every other frame (60 or 72 per second), which halves the work and saves battery.
- Debug menu: FPS METER shows frames per second, script time and the light mode.

## v19.0: light and weather
- Normal maps on everything: ground, walls, houses, trees, rocks, crates and tanks. Light catches slopes, bricks, ruts and armour edges.
- Dynamic lights: muzzle flashes, explosions, tracers, flames, burning wrecks, the factory fires and the recon flare. In rain, snow, smoke and sandstorms tanks drive with headlights. The air itself lights up a little, so beams are visible.
- Dynamic shadows: houses, walls, trees, crates and tanks block these lights.
- Weather: rain over Ruined City and Black Mire (with a quiet rain sound), snow on Frozen Pass. Daylight is a bit dimmer there and in the factory. Weather changes looks only, not driving or spotting.
- Track prints are as wide as the real tracks, turn with the tank and show the links: light 3, medium 4, heavy 6, bosses up to 8 pixels.
- New menu switch LIGHTS ON/OFF. Without WebGL, or below 27 fps for six seconds, the game turns the lights off by itself.

## v18.2
- Heavy tank (IS-2): longer hull with a real engine deck, and the turret sits further forward. The hitbox grows with it (37 instead of 30 long). Your heavy wingman gets the same hull; the enemy Tiger is unchanged.
- Black Mire: tanks can wade through the river and the ponds at about 28% speed with slow turns. Enemies do it too, but take a bridge when one is near. The oasis in the desert still blocks tanks.
- Fog of war: sight fades out over the last quarter of the range, and the edges behind walls are soft. What you can spot has not changed.
- Story: the garage shows the route through all 6 maps and the stage you will continue from; old "4 maps" texts are fixed.
- README: new screenshots, corrected list of special shells and skills.

## v18.1: cleanup and speed
- Maps load 13 to 37% faster (terrain noise is computed row by row).
- New tank sprites cost 32 to 53% less to draw, the fog-of-war outline 36% less. So tanks turn more smoothly in big fights.
- Every map and tank picture is identical to v18.0, pixel by pixel.
- Fix: the CANISTER button on the phone was wider than its box.
- Code: one table (`BUILD`) says what each theme builds; unused names and colours are gone.

## v18.0: desert and swamp
- New map **Scorched Oasis**: dunes, a clay-brick village with a minaret, an oasis with date palms, shot-down planes. Soft sand slows tanks (heavy ones most), gravel and tracks are fast. Tanks driving off-road raise dust and are seen from 10 to 20% further away.
- New map **Black Mire**: a river with two bridges and a muddy ford, ponds, stilt huts, palisades, reeds to hide in. Deep water stops tanks, but not shells or sight. Mud slows you down, mist cuts everybody's view range by 10%.
- New bosses: **Sirocco** calls a sandstorm that halves view range; **Mire Leviathan** swims, dives and comes up somewhere else (watch the bubbles).
- Both maps have their own music and work with random seeds. Story now has 6 stages.
- View range of every tank +5%. The fog of war, the minimap circle, spotting and the AI all use the same number.
- Co-op is switched off: gone from the menu, code kept but frozen.

## v17.0: real perspective
- The camera is now a point above the middle of the screen. Buildings, walls, trees, rocks, chimneys, cars, crates, supply boxes and tanks lean away from it, and their left or right walls come into view as you drive past.
- Every building has painted side walls (windows, brick, logs, corrugated steel), not only a front.
- Walls, ruins, cabins, rocks, chimneys and silos are taller, so the depth is easy to see.
- Any tank you can see shows through a building that stands in front of it (before: only your own tank). Supply box markers are never hidden.
- Trees are sorted with everything else, so a house in front of a tree covers it.
- Looks only: collision, map layouts, roads, ice and pathfinding are identical to v16.0.

## v16.0: graphics overhaul
- One sun lights everything: ground, tanks, buildings, rocks and trees share the same light and shadow direction.
- Tanks are small 3D models, lit and turned into pixel sprites for 96 headings, so they stay sharp while turning. Road wheels, tread links, sloped armour, hatches, grilles, fuel drums and tools are real shapes. All four bosses are remodelled.
- Enemies wear dark yellow with red-brown and green camouflage; you are olive green and allies are steel blue. Wrecks are charred and rusty.
- Garage: larger, more detailed tank previews.
- Ground: relief, grass tufts, wild flowers, dirt with ruts, snow drifts, cracked ice, asphalt repairs, manholes, paving, rail tracks, rubble.
- Buildings: brick and plaster houses with storeys, shops, cornices and roof fittings; shell holes show the floor below; roofless ruins with rubble inside; snowed-in log cabins; machines, containers, chimneys and silos.
- Trees, pines, rocks, scrap heaps, cars, crates and supply boxes are redrawn. Smoke puffs are round and muzzle flashes sit at the gun.
- Looks only: collision, map layouts, ice, oil and roads are identical to v15.2.

## v15.2
- Co-op now uses the Cloudflare Worker for 4-letter room codes (STUN only, no TURN).
- Fix: the mouse arrow was missing in the co-op lobby and in in-game menus (pause, upgrades, leave). It is drawn there now.

## v15.1: historical tank looks (bolder: pointed Soviet noses, round domes; boxy German hulls with camo bands)
- Player and allies: LT looks like a BT-7, MT like a T-34-85 (cast dome turret, cupola, fuel tanks), HT like an IS-2 (pike nose, heavy mantlet, muzzle brake).
- Enemies: LT looks like a Pz III, MT like a Panzer IV (boxy turret, side skirts, double-baffle brake), HT like a Tiger I (square turret, flat front, interleaved wheels).
- More detail: road-wheel hubs, drive sprocket and idler on the tracks; rivet rows, exhaust pipes, toolboxes, hatches and tow gear on the hulls; periscopes and vision slits on the turrets.
- Markings: red star on Soviet turrets, white cross on German turrets (smoke dischargers on the Tiger). Wrecks have no markings.
- Photo pass: T-34-85 and IS-2 get long cylindrical fuel tanks on the rear fenders, headlights and heavier gun mantlets; IS-2 gets a rear turret bustle and ventilator dome; BT-7 gets fender strips over its wheels and a ball MG beside the gun.
- Fix: the death screen showed damage dealt as 1366.6602999999832; it is now rounded.
- Looks only; stats and gameplay are unchanged.

## v15.0: 2.5D graphics
- Tanks are drawn as stacked voxel-style layers: tracks, hull and turret, with darker sides. Bigger tanks are taller.
- Walls, buildings, containers, machines, rocks, chimneys and silos have real height and shaded front faces:
  - city buildings have lit windows and doors; cabins have logs; walls have bricks; containers have ribs; ruins have broken tops.
- Everything casts a shadow to the south-east, and tree canopies float above their shadows.
- Props, crates and tanks are drawn in depth order, so buildings hide what is behind them. Your own tank shows through as a ghost when it's behind a building.
- Shells fly at barrel height.
- Garage: tanks spin slowly on a turntable.
- Gameplay, collision and line of sight are unchanged (still 2D underneath).

## v14.6
- FLAMER: no more reload click after every puff; +5% damage.
- RECON FLARE cooldown 20 s -> 25 s.

## v14.5: light tank rework, canister nerf
- **New light skill, RECON FLARE** (replaces AFTERBURNER):
  - Fires a flare over your tank. For 5 s, every enemy within 500 px shows through fog and bushes and is pinged on the minimap; cooldown 20 s.
  - Upgrades: +1 s, -15% cooldown, +100 px radius.
- **New light ammo, FLAMER** (replaces BURST):
  - Hold fire for a short-range stream (about 150 px, 14 puffs/s). Each puff does tiny damage, ignores armor and can't ricochet.
  - Hits stack burning up to x5 (5 dps per stack, refreshed while you keep hitting); burning tanks are 10% slower.
  - No reload, the gun heats up instead and cools after you stop. At 100% it overheats: the whole gun (all ammo) is locked for about 4.5 s until it's fully cold.
  - The HUD shows HEAT/OVERHEAT, and enemy health bars show burn pips.
- CANISTER pellet damage reduced by 23% (0.26 -> 0.2).

## v14.4: heavy tank rework
- **New heavy skill, JUGGERNAUT** (replaces FORTIFY):
  - 2.5 s charge at +60% speed; cooldown 18 s. Activating it fixes broken tracks and engine.
  - Rams during the charge do 3x damage, push the target 80% harder and always break its tracks. The heavy takes only 30% of the normal ram damage back.
  - Upgrades: +50% ram damage, +0.5 s, -20% damage taken while charging, -15% cooldown.
- **New heavy ammo, CANISTER** (replaces STUN):
  - A shotgun cone of 7 pellets with about 210 px range; damage fades to half at max range.
  - 12 shells. Measured: about 490 damage at 60 px and 385 at 120 px.

## v14.3: HESH slows
- A tank burning from HESH drives 10% slower (top speed and acceleration) while it burns.

## v14.2: leave confirmation
- Esc and the GARAGE / LOBBY / LEAVE button now ask "LEAVE TO THE GARAGE?" first. The game pauses while the dialog is open, except in co-op. Esc or STAY keeps playing; Enter or LEAVE leaves.

## v14.1: Endless enemies come to you
- Endless: enemies spawn 480-820 px from you (artillery up to 1100 px). That is outside their view range, so they don't open fire at once.
- Endless: enemies hunt you anywhere on the map, with no distance limit from their spawn point. If they can't reach a flanking spot, they drive straight at your position. They hide for at most 7 s, and then won't hide again for 12 s.
- Endless: every remaining enemy is pinged on the minimap every 10 s.

## v14.0: Endless mode, seeded maps, new garage
- **Endless mode:**
  - Endless waves that keep growing: more tanks, tougher, more accurate, more elites. Recon jeeps join from wave 2, artillery from wave 3, and every 5th wave has a boss.
  - Enemies get your rough position every 2 s within 1600 px, but they need line of sight to shoot.
  - Upgrades work as in Story. Clearing a wave refills your current HP section and gives 2 special shells. Beating a boss gives +1 life.
  - Every 10 kills you can change your tank (C, or the CHANGE TANK button). You keep your upgrades, your position and your HP %.
  - Your best wave is saved.
- **Seeded maps:**
  - Each map theme can be generated from a 6-character seed. The same seed always builds the same map, for co-op too.
  - The garage has CLASSIC, RANDOM and SEED... buttons; click the seed to copy it. The co-op lobby has the same buttons.
  - Enemies, kits and power-ups only spawn where you can drive to.
- **Garage redesign:** map panel with a live preview (your spawn point blinks), theme arrows and seed controls; the tank cards are on the right.

## v13.9: installable app
- Added an app manifest, icons and an offline cache, so the game can be installed from Chrome and played offline.

## v13.8: performance
- The world and HUD are now two stacked canvases that the GPU scales up. This removes a full-screen copy every frame, which made high-DPI screens stutter.

## v13.7: ammo and heavy-tank tuning
- Heavy-tank buffs apply only to player tanks: 42 speed, 2300 HP, 5.8 s reload, 280 view range. Enemy heavies keep the base stats.
- STUN: 5 shells per life and a faster reload. A stunned target is immune to STUN for 30 s.
- HESH: 10 shells per life. Burning is stronger: 18 damage per second for 5 s.
- Repair kits give back 2 special shells.
- BURST is more accurate.

## v13.6: heavy-tank pass
- Heavy tanks take 35% less damage from artillery.
- Fortify cooldown is now 20 s, and tracks can't be broken while fortified.

## v13.5: enemy variety
- New enemy types: artillery (SPG) and a recon jeep that radios your position to nearby enemies.
- Elite enemies, each marked with a colored diamond: Armored, Swift, Marksman, Berserker.

## v13.3–13.4: balance
- Boss bursts are now 4 weaker shots followed by a longer reload. Boss HP is 15% lower.
- HESH sets targets on fire.
- Player HP is split into 5 sections. After 15 s without damage, the current section refills (slower while driving).

## v13: co-op and phone UI
- 2-player co-op over WebRTC, with a host-authoritative simulation. Players pair with room codes (through the Worker) or copy/paste codes.
- Phone UI: a single MENU button with a pause menu, a UI size setting, and a less crowded HUD.
- The debug menu pauses the game.

## v12: Story mode and depth
- Story campaign (4 stages), with score and upgrades that carry through the run.
- Wingman pickup and a shield effect.
- Each tank got its own special shell (BURST, HESH, STUN) and skill (Afterburner, Field Repair, Fortify).
- The code was reorganized into 26 sections.
- Enemies spawn in random positions.

## v1–v11: foundations
- Garage, 3 tank classes, armor and penetration model, module damage, 4 maps, bosses, fog of war, AI, pickups, procedural music and SFX, touch controls and lives.
