"""Light, weather and track-print checks: normal maps, shadows, headlights, fallback without WebGL.
Run from the repository root:  python tests/lights.py
"""
import pathlib, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / 'index.html').as_uri()
G = 'window.__game'
fails = []

def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (f'  ({detail})' if detail else ''))
    if not ok: fails.append(name)

with sync_playwright() as pw:
    b = pw.chromium.launch(); errs = []
    pg = b.new_page(viewport={'width': 960, 'height': 540}); pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(1000); pg.evaluate(f'{G}.LIT.pinned = true')
    check('WebGL light pass starts', pg.evaluate(f'{G}.LIT.ok && {G}.LIT.on'))
    pg.evaluate(f"{G}.buildWorld('meadow')"); pg.evaluate(f"{G}.deploy('medium')"); pg.wait_for_timeout(2700)
    # a lamp west of the long wall at (875..893, 484..606): the ground on its own side is lit, the far side is in shadow
    pg.evaluate(f"(() => {{ const p = {G}.player; p.x = 930; p.y = 660; {G}.dbg.god = true; for (const e of {G}.enemies) {{ e.x = 1900; e.ai.think = 99; }} }})()"); pg.wait_for_timeout(1800)
    r = pg.evaluate(f"""() => {{ const G = {G}, L = G.LIT, r = {{ x: 850, y: 540, z: 9, r: 150, c: [1, 1, 1], o: -2, i: -2, dx: 0, dy: 0, b: [690, 350, 1010, 700] }};
      G.flashes.push({{ x: 850, y: 540, z: 9, t: 2, T: 2, r: 150, c: [1, 1, 1] }}); return new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => {{
        L.render([r]); const c = document.createElement('canvas'); c.width = L.cv.width; c.height = L.cv.height; const g = c.getContext('2d'); g.drawImage(L.cv, 0, 0);
        const at = (x, y) => {{ const d = g.getImageData(x - G.camX - 3, y - G.camY - 3, 7, 7).data; let s = 0; for (let i = 0; i < d.length; i += 4) s += d[i]; return Math.round(s / 49); }};
        const n = L.nctx.getImageData(0, 0, L.ncv.width, L.ncv.height).data; let rough = 0, high = 0; for (let i = 0; i < n.length; i += 4) {{ if (Math.abs(n[i] - 128) > 12) rough++; if (n[i + 2] > 10 && n[i + 2] < 250) high++; }}
        done({{ lit: at(820, 540), shadow: at(920, 540), rough, high }}); }}))); }}""")
    check('walls cast shadows from lamps', r['lit'] > 40 and r['shadow'] < 8, str(r))
    check('normal and height maps are filled', r['rough'] > 2000 and r['high'] > 500, str(r))

    # prints are as wide as the tracks
    w = {}
    for cls in ('light', 'medium', 'heavy'):
        pg.evaluate(f"{G}.deploy('{cls}')"); pg.wait_for_timeout(2700); i0 = pg.evaluate(f'{G}.marks.i'); pg.keyboard.down('KeyW'); pg.wait_for_timeout(900); pg.keyboard.up('KeyW')
        w[cls] = pg.evaluate(f"(() => {{ const m = {G}.marks; return [m.i - {i0}, m.k[m.i - 1] >> 5]; }})()")
    check('track prints match the track width', [w[k][1] for k in w] == [3, 4, 6] and all(w[k][0] > 4 for k in w), str(w))

    # headlights only where the weather is bad
    n = {}
    for m in ('meadow', 'swamp', 'winter', 'city', 'factory'):
        pg.evaluate(f"{G}.buildWorld('{m}')"); pg.evaluate(f"{G}.deploy('light')"); pg.wait_for_timeout(500); n[m] = pg.evaluate(f"{G}.collectLights().filter(l => l.o > 0).length")
    check('headlights in rain, snow and smoke', n['meadow'] == 0 and all(n[k] >= 1 for k in n if k != 'meadow'), str(n))
    check('rain and snow', pg.evaluate(f"!!({G}.WEATHER.city.rain && {G}.WEATHER.swamp.rain && {G}.WEATHER.winter.snow && !{G}.WEATHER.desert)"))

    # losing the GPU context must not stop the game
    pg.evaluate(f"{G}.LIT.ext = {G}.LIT.cv.getContext('webgl').getExtension('WEBGL_lose_context'); {G}.LIT.ext.loseContext()"); pg.wait_for_timeout(400); off = pg.evaluate(f'!{G}.LIT.ok')
    pg.evaluate(f"{G}.buildWorld('winter')"); pg.wait_for_timeout(200); pg.evaluate(f'{G}.LIT.ext.restoreContext()'); pg.wait_for_timeout(500)
    check('survives a lost GPU context', off and pg.evaluate(f'{G}.LIT.ok'))
    nogl = b.new_context(); nogl.add_init_script("const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (k, o) { return k === 'webgl' ? null : g.call(this, k, o); };")
    p2 = nogl.new_page(); p2.on('pageerror', lambda e: errs.append('no webgl: ' + str(e))); p2.goto(URL); p2.wait_for_timeout(900); p2.evaluate(f"{G}.deploy('medium')"); p2.wait_for_timeout(700)
    check('plays without WebGL', p2.evaluate(f"{G}.state === 'play' && !{G}.LIT.ok"))
    check('no page errors', not errs, '; '.join(errs[:3])); b.close()

print(f'\n{len(fails)} failed' if fails else '\nall passed')
sys.exit(1 if fails else 0)
