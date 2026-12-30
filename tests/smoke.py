"""Smoke test: loads the game headless, plays every map with every tank, checks for errors.
Run from the repository root:  python tests/smoke.py
Needs:  pip install playwright && python -m playwright install chromium
"""
import pathlib, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / 'index.html').as_uri()
OUT = ROOT / 'tests' / 'out'; OUT.mkdir(exist_ok=True)
G = 'window.__game'
fails = []

def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (f'  ({detail})' if detail else ''))
    if not ok: fails.append(name)

with sync_playwright() as pw:
    b = pw.chromium.launch()
    errs = []
    pg = b.new_page(viewport={'width': 1280, 'height': 720})
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(1000)
    check('boots into the garage', pg.evaluate(f'{G}.state') == 'garage')
    pg.evaluate(f'{G}.setLights("off"); {G}.LIT.pinned = true')   # headless has no GPU: lights are checked in tests/lights.py

    for m in pg.evaluate(f'Object.keys({G}.MAPS)'):
        pg.evaluate(f"{G}.buildWorld('{m}')")
        for cls in ('light', 'medium', 'heavy'):
            pg.evaluate(f"{G}.deploy('{cls}')"); pg.wait_for_timeout(300)
            n = pg.evaluate(f'{G}.enemies.length')
            kinds = pg.evaluate(f"{G}.enemies.map(e => e.c.key[0]).join('')")
            bad = pg.evaluate(f"{G}.enemies.filter(e => {{ const p = {G}.tankPoly(e); return {G}.solids().some(o => {G}.sat(p, o.poly)); }}).length")
        check(f'{m}: enemies spawn clear of walls', n >= 9 and bad == 0 and 's' in kinds and 'r' in kinds, f'{n} enemies {kinds}, {bad} inside walls')

    # drive + shoot
    pg.evaluate(f"{G}.buildWorld('meadow')"); pg.evaluate(f"{G}.deploy('medium')"); pg.wait_for_timeout(2700)
    x0 = pg.evaluate(f'{G}.player.x'); pg.keyboard.down('KeyW'); pg.wait_for_timeout(1000); pg.keyboard.up('KeyW')
    p1 = pg.evaluate(f'[{G}.player.x, {G}.player.y]'); check('player drives', pg.evaluate(f'Math.abs({G}.player.speed)') > 1 or abs(p1[0] - x0) > 2)
    s0 = pg.evaluate(f'{G}.stats.shots'); pg.mouse.move(900, 360); pg.keyboard.press('Space'); pg.wait_for_timeout(300)
    check('player fires', pg.evaluate(f'{G}.stats.shots') > s0)

    # seeded random maps: same seed -> same map, everything reachable, nothing inside walls
    for th in ('meadow', 'winter', 'city', 'factory', 'desert', 'swamp'):
        r = pg.evaluate(f"""(() => {{ const G = {G}, k = '{th}~T3ST42'; G.buildWorld(k); const a = JSON.stringify(G.MAPS[k].walls) + JSON.stringify(G.MAPS[k].buildings);
          delete G.MAPS[k]; G.buildWorld(k); const same = a === JSON.stringify(G.MAPS[k].walls) + JSON.stringify(G.MAPS[k].buildings);
          G.deploy('medium'); const bad = G.enemies.filter(e => G.solids().some(o => G.sat(G.tankPoly(e), o.poly))).length;
          let free = 0, reach = 0; for (let i = 0; i < G.NAV.length; i++) if (G.NAV[i] === 0) {{ free++; if (G.REACH[i]) reach++; }}
          return {{ same, bad, n: G.enemies.length, reach: reach / free }}; }})()""")
        check(f'seeded {th}: deterministic and playable', r['same'] and r['bad'] == 0 and r['n'] >= 9 and r['reach'] > 0.9, str(r))
    pg.evaluate(f"{G}.buildWorld('meadow')")

    # endless: waves, long-range awareness, tank change every 10 kills
    pg.evaluate(f"{G}.startEndless('medium')"); pg.wait_for_timeout(4500)
    r = pg.evaluate(f"(() => {{ const G = {G}; const al = G.enemies.filter(e => !e.dead), near = al.filter(e => Math.hypot(e.x - G.player.x, e.y - G.player.y) < 1500); return {{ wave: G.story.wave, n: al.length, near: near.length, aware: near.filter(e => e.ai.lastSeen).length }}; }})()")
    check('endless: first wave hunts the player', r['wave'] == 1 and r['n'] >= 4 and r['aware'] == r['near'], str(r))
    for _ in range(2):
        pg.evaluate(f"(() => {{ const G = {G}; for (const e of G.enemies.slice()) if (!e.dead) G.kill(e); }})()"); pg.wait_for_timeout(7000)
    pg.evaluate(f"(() => {{ const G = {G}; for (const e of G.enemies.slice()) if (!e.dead) G.kill(e); }})()"); pg.wait_for_timeout(200)
    r = pg.evaluate(f"({{ wave: {G}.story.wave, kills: {G}.story.kills, swap: {G}.story.swapPending }})")
    check('endless: waves advance, tank change unlocks', r['wave'] >= 3 and r['kills'] >= 10 and r['swap'] >= 1, str(r))
    pg.evaluate(f"{G}.openSwapMenu()"); pg.wait_for_timeout(200); pg.keyboard.press('Digit1'); pg.wait_for_timeout(200)
    check('endless: tank change works', pg.evaluate(f"{G}.story.cls") == 'light' and pg.evaluate(f"{G}.player.c.tag") == 'LT')

    # Esc asks before leaving
    pg.evaluate(f"{G}.deploy('medium')"); pg.wait_for_timeout(2700); pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    ok = pg.evaluate(f"{G}.quitAsk") and pg.evaluate(f"{G}.state") == 'play'
    pg.keyboard.press('Escape'); pg.wait_for_timeout(150)
    check('Esc asks before leaving', ok and not pg.evaluate(f"{G}.quitAsk") and pg.evaluate(f"{G}.state") == 'play')

    # light tank: flamer heats up and overheats, recon flare reveals
    pg.evaluate(f"{G}.deploy('light')"); pg.wait_for_timeout(2700)
    pg.evaluate(f"(() => {{ const G = {G}, p = G.player; const al = G.enemies.filter(e => !e.dead); al.forEach((e, i) => {{ e.x = p.x + 260 + i * 12; e.y = p.y + (i % 2 ? 140 : -140); e.ai.think = 99; }}); }})()")
    pg.keyboard.press('KeyE'); pg.wait_for_timeout(300)
    check('recon flare reveals enemies in range', pg.evaluate(f"{G}.enemies.filter(e => !e.dead && !e.vis).length") == 0)
    pg.keyboard.press('Digit3'); pg.wait_for_timeout(200); pg.keyboard.down('Space'); hot = False
    for _ in range(120):   # below 20 fps the game runs in slow motion (dt is capped), so wait for the event instead of a fixed time
        pg.wait_for_timeout(100); hot = pg.evaluate(f"!!{G}.player.overheat")
        if hot: break
    pg.keyboard.up('Space')
    check('flamer overheats when held', hot)

    # skills
    for cls, field in (('light', 'flareT'), ('medium', 'repT'), ('heavy', 'jugT')):
        pg.evaluate(f"{G}.deploy('{cls}')"); pg.wait_for_timeout(2700); pg.keyboard.press('KeyE'); pg.wait_for_timeout(200)
        check(f'{cls} skill activates', pg.evaluate(f'({G}.player.{field} || 0) > 0'))

    # boss
    pg.evaluate(f"{G}.deploy('heavy')"); pg.wait_for_timeout(500)
    pg.evaluate(f'{G}.spawnBoss()'); pg.wait_for_timeout(300)
    check('boss spawns', pg.evaluate(f'!!{G}.boss'))

    # frame rate (headless software rendering, so a loose bar)
    pg.evaluate("window.__ft = []; (function f(t){ window.__ft.push(t); if (window.__ft.length < 180) requestAnimationFrame(f); })(performance.now())")
    pg.wait_for_timeout(3500)
    ft = pg.evaluate('window.__ft'); d = sorted(ft[i + 1] - ft[i] for i in range(len(ft) - 1))
    check('frame time', d[len(d) // 2] < 25, f'median {d[len(d) // 2]:.1f} ms')
    pg.screenshot(path=str(OUT / 'desktop.png'))

    # rendered tank models: every vehicle and boss draws at every heading, looks different per heading, and covers its hitbox
    r = pg.evaluate("""() => { const G = window.__game, S = 120, cv = document.createElement('canvas'); cv.width = cv.height = S;
      const g = cv.getContext('2d', { willReadFrequently: true }), bad = [], kinds = [['light',1],['medium',1],['heavy',1],['light',0],['medium',0],['heavy',0],['spg',0],['recon',0]].concat(Object.values(G.BOSSES));
      for (const k of kinds) { const boss = !Array.isArray(k), name = boss ? k.key : k.join(''), seen = new Set();
        for (let i = 0; i < 12; i++) for (const dead of [false, true]) {
          const t = G.makeTank(boss ? 'heavy' : k[0], S / 2, S / 2, i / 12 * Math.PI * 2, !!k[1]); if (boss) t.c = Object.assign({ boss: true }, k); t.isPlayer = !boss && !!k[1]; t.dead = dead;
          g.clearRect(0, 0, S, S); G.drawTank(g, t); const d = g.getImageData(0, 0, S, S).data; let n = 0, h = 7; for (let q = 3; q < d.length; q += 4) if (d[q] === 255) { n++; h = Math.imul(h, 31) + d[q - 3] * 7 + q | 0; }
          if (n < t.c.L * t.c.W * 0.8) bad.push(name + '@' + i + ':' + n); seen.add(h); }
        if (seen.size < 24) bad.push(name + ' repeats ' + seen.size); }
      const x = G.gfx(); return { bad, props: x.props === x.solids, cache: x.sprites <= x.max }; }""")
    check('tank models render at every heading', not r['bad'], '; '.join(r['bad'][:4]))
    check('every solid has a sprite, sprite cache is capped', r['props'] and r['cache'])
    r = pg.evaluate(f"""() => {{ const G = {G}; G.buildWorld('city'); const p = G.props().reduce((a, b) => b.spr.Z > a.spr.Z ? b : a), S = 400, cv = document.createElement('canvas'); cv.width = cv.height = S; const g = cv.getContext('2d');
      const cx = p.x + p.w / 2, cy = p.y + p.h / 2, shot = (dx, dy) => {{ G.viewAt(cx + dx, cy + dy); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, S, S); g.translate(S / 2 - Math.round(cx), S / 2 - Math.round(cy)); G.drawSlab(g, p.spr, p.x, p.y);
        const d = g.getImageData(0, 0, S, S).data; let x0 = S, x1 = -1, y0 = S, y1 = -1, holes = 0; for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) if (d[(y * S + x) * 4 + 3]) {{ x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }}
        for (let y = y0 + 1; y < y1; y++) {{ let a = -1, b = -1, n = 0; for (let x = 0; x < S; x++) if (d[(y * S + x) * 4 + 3]) {{ if (a < 0) a = x; b = x; n++; }} if (a >= 0) holes += b - a + 1 - n; }}
        return {{ l: S / 2 - p.w / 2 - x0, r: x1 + 1 - S / 2 - p.w / 2, t: S / 2 - p.h / 2 - y0, b: y1 + 1 - S / 2 - p.h / 2, holes }}; }};
      return {{ Z: p.spr.Z, mid: shot(0, 0), east: shot(-250, 0), west: shot(250, 0), north: shot(0, 120), south: shot(0, -120) }}; }}""")
    lean = r['Z'] * 0.4
    check('buildings lean away from the screen centre', r['east']['r'] > lean and r['east']['l'] < 1 and r['west']['l'] > lean and r['west']['r'] < 1 and r['north']['t'] > r['mid']['t'] > r['south']['t'] > 3, str(r))
    check('no gaps between building layers', all(r[k]['holes'] == 0 for k in ('mid', 'east', 'west', 'north', 'south')), str(r))

    # phone layout
    ph = b.new_context(viewport={'width': 851, 'height': 393}, device_scale_factor=2.75, is_mobile=True, has_touch=True).new_page()
    ph.on('pageerror', lambda e: errs.append('phone: ' + str(e)))
    ph.goto(URL); ph.wait_for_timeout(1000); ph.evaluate(f"{G}.deploy('medium')"); ph.wait_for_timeout(1500)
    check('phone layout boots', ph.evaluate(f'{G}.state') == 'play')
    ph.screenshot(path=str(OUT / 'phone.png'))
    # menus: every button fits on the screen at every UI size, RESUME and GARAGE are neighbours, taps do what the label says
    btn = lambda lab: ph.evaluate(f"(() => {{ const b = {G}.buttons.find(b => b.label === '{lab}'), k = innerWidth / {G}.view[0]; return b && [(b.x + b.w / 2) * k, (b.y + b.h / 2) * k, b.x, b.y, b.w]; }})()")
    def tap(lab): b = btn(lab); ph.touchscreen.tap(b[0], b[1]); ph.wait_for_timeout(150)
    bad = []
    for size in range(3):
        for menu in ('MENU', 'DEBUG MENU'):
            tap(menu); r = ph.evaluate(f"(() => {{ const [w, h] = {G}.view, B = {G}.buttons.filter(b => b.label); return B.filter(b => b.x < 0 || b.y < 0 || b.x + b.w > w || b.y + b.h > h || b.h < 11 || b.label.length * 4 > b.w).map(b => b.label); }})()"); bad += [f'{size} {x}' for x in r]
            if menu == 'MENU': a, c = btn('RESUME'), btn('GARAGE'); bad += [] if a[3] == c[3] and 0 < c[2] - a[2] - a[4] < 8 else ['not side by side']
        tap('FAST ENGINE: OFF'); bad += [] if ph.evaluate(f'{G}.dbg.accel') else ['toggle']
        tap('FAST ENGINE: ON'); tap('RESUME'); ph.evaluate(f'{G}.cycleUiSize()'); ph.wait_for_timeout(150)
    check('menu buttons fit at every UI size', not bad, str(bad))
    tap('MENU'); tap('GARAGE'); a = ph.evaluate(f'{G}.quitAsk'); tap('STAY'); check('GARAGE asks before leaving', a and ph.evaluate(f"{G}.state === 'play' && !{G}.quitAsk"))
    # phone browsers send a fake mouse click after a touch: it must not click twice or switch to the PC layout
    bx = ph.evaluate('innerWidth') - 30; ph.touchscreen.tap(bx, 14); ph.wait_for_timeout(120); a = ph.evaluate(f'[{G}.isTouch, {G}.pauseOpen]')
    ph.evaluate("""x => { const c = document.getElementById('c'); for (const wait of [0, 900]) setTimeout(() => { for (const n of ['mousemove', 'mousedown', 'mouseup']) c.dispatchEvent(new MouseEvent(n, { clientX: x, clientY: 14, button: 0, bubbles: true, cancelable: true })); }, wait); }""", bx); ph.wait_for_timeout(1200)
    check('fake mouse clicks after a touch are ignored', a == [True, True] and ph.evaluate(f'[{G}.isTouch, {G}.pauseOpen]') == [True, True], str(a))
    ph.mouse.click(bx, 200); ph.wait_for_timeout(150); check('a real mouse still switches to the PC layout', not ph.evaluate(f'{G}.isTouch'))

    check('no page errors', not errs, '; '.join(errs[:3]))
    b.close()

print(f'\n{len(fails)} failed' if fails else '\nall passed')
sys.exit(1 if fails else 0)
