"""Desert and swamp checks: view range and fog, soft ground, sandstorm, deep water, bridges, the diving boss.
Run from the repository root:  python tests/maps.py
"""
import pathlib, sys
from playwright.sync_api import sync_playwright

URL = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
G = 'window.__game'
fails = []

def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (f'  ({detail})' if detail else ''))
    if not ok: fails.append(name)

with sync_playwright() as pw:
    b = pw.chromium.launch(); errs = []
    pg = b.new_page(viewport={'width': 1280, 'height': 720}); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(1000)

    # view range drives the fog of war; the sandstorm halves both
    R = f"""() => {{ const G = {G}, v = G.visPoly, p = G.player; let r = 0; for (let i = 0; i < v.length; i += 2) r = Math.max(r, Math.hypot(v[i] - p.x, v[i + 1] - p.y)); return [Math.round(r), Math.round(G.viewOf(p))]; }}"""
    pg.evaluate(f"{G}.buildWorld('desert')"); pg.evaluate(f"{G}.deploy('light')"); pg.wait_for_timeout(400); r = pg.evaluate(R)
    check('fog of war matches the view range', r[1] == 399 and abs(r[0] - r[1]) <= 1, str(r))
    pg.evaluate(f"{G}.storm.max = 9; {G}.storm.t = 6"); pg.wait_for_timeout(400); r = pg.evaluate(R); pg.evaluate(f"{G}.storm.t = 0")
    check('sandstorm halves view range and fog', abs(r[1] - 200) <= 1 and abs(r[0] - r[1]) <= 1, str(r))
    r = pg.evaluate(f"""() => {{ const G = {G}; for (let y = 300; y < 1100; y += 4) for (let x = 300; x < 1600; x += 4) if (G.isSoft(x, y)) return ['light', 'medium', 'heavy'].map(k => G.softMul(G.makeTank(k, x, y, 0, false))); }}""")
    check('soft sand slows heavy tanks most', r and 1 > r[0] > r[1] > r[2] > 0.6, str(r))

    # swamp: the river stops tanks but not sight, bridges carry them, the boss dives
    pg.evaluate(f"{G}.buildWorld('swamp')"); pg.evaluate(f"{G}.deploy('light')"); pg.wait_for_timeout(2700); pg.evaluate(f"{G}.dbg.god = true; for (const e of {G}.enemies) {{ e.x = 1900; e.ai.think = 99; }}")
    def drive(x, y):
        pg.evaluate(f"(() => {{ const p = {G}.player; p.x = {x}; p.y = {y}; p.angle = 0; p.speed = 0; }})()"); pg.keyboard.down('KeyW')
        for _ in range(60):
            pg.wait_for_timeout(100); q = pg.evaluate(f"[{G}.player.x, {G}.player.y, {G}.waterAt({G}.player.x, {G}.player.y)]")
            if q[0] > 1160: break
        pg.keyboard.up('KeyW'); return q
    q = drive(930, 560); check('river blocks tanks', q[0] < 1010 and q[2] > 0, str(q))
    q = drive(900, 350); check('bridge carries tanks', q[0] > 1160, str(q))
    r = pg.evaluate(f"""() => {{ const G = {G}, ys = []; for (let y = 440; y < 640; y += 10) {{ const a = G.makeTank('light', 940, y, 0, false), b = G.makeTank('heavy', 1120, y, 0, false); if (G.canSee(a, b)) ys.push(y); }} return ys; }}""")
    check('sight crosses the river', len(r) > 3, str(r))
    r = pg.evaluate(f"""() => {{ const G = {G}; G.spawnBoss(); const b = G.boss, d = G.DEEP()[0]; b.x = d.x; b.y = d.y; G.startDive(b, G.player); return [b.diveT > 0, b.x, b.y, b.hp, G.canSee(G.player, b)]; }}""")
    pg.wait_for_timeout(500); hid = pg.evaluate(f"!{G}.boss.vis && {G}.boss.diveT > 0")
    for _ in range(100):
        pg.wait_for_timeout(100)
        if pg.evaluate(f"{G}.boss.diveT") <= 0: break
    q = pg.evaluate(f"[{G}.boss.x, {G}.boss.y, {G}.waterAt({G}.boss.x, {G}.boss.y), {G}.boss.diveT]")
    check('swamp boss dives and comes up elsewhere', r[0] and not r[4] and hid and q[3] <= 0 and q[2] < 0 and abs(q[0] - r[1]) + abs(q[1] - r[2]) > 140, f'{r} {q}')
    pg.evaluate(f"{G}.toGarage()"); r = []
    for _ in range(6): pg.evaluate(f"{G}.toggleMode()"); pg.wait_for_timeout(1500 if pg.evaluate(f"{G}.playMode") == 'story' else 100); r.append(pg.evaluate(f"{G}.playMode"))
    check('menu modes: story, free, endless, no co-op', set(r) == {'story', 'free', 'endless'}, str(r))
    check('no page errors', not errs, '; '.join(errs[:3]))
    b.close()

print(f'\n{len(fails)} failed' if fails else '\nall passed')
sys.exit(1 if fails else 0)
