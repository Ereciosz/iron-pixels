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

    # skills
    for cls, field in (('light', 'abT'), ('medium', 'repT'), ('heavy', 'fortT')):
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

    # phone layout
    ph = b.new_context(viewport={'width': 851, 'height': 393}, device_scale_factor=2.75, is_mobile=True, has_touch=True).new_page()
    ph.on('pageerror', lambda e: errs.append('phone: ' + str(e)))
    ph.goto(URL); ph.wait_for_timeout(1000); ph.evaluate(f"{G}.deploy('medium')"); ph.wait_for_timeout(1500)
    check('phone layout boots', ph.evaluate(f'{G}.state') == 'play')
    ph.screenshot(path=str(OUT / 'phone.png'))

    check('no page errors', not errs, '; '.join(errs[:3]))
    b.close()

print(f'\n{len(fails)} failed' if fails else '\nall passed')
sys.exit(1 if fails else 0)
