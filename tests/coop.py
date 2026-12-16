"""Co-op test: two headless browsers pair through tests/mock_signal.js (a stand-in for the Cloudflare Worker),
then the guest drives, shoots, dies and respawns.
Run from the repository root:  node tests/mock_signal.js &   then   python tests/coop.py
"""
import pathlib, sys
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / 'index.html').as_uri() + '?server=http://localhost:8787'
G = 'window.__game'
fails = []
def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + (f'  ({detail})' if detail else ''))
    if not ok: fails.append(name)

with sync_playwright() as pw:
    b = pw.chromium.launch(); errs = []
    h = b.new_page(viewport={'width': 1280, 'height': 720}); g = b.new_page(viewport={'width': 1280, 'height': 720})
    for pg, n in ((h, 'host'), (g, 'guest')):
        pg.on('pageerror', lambda e, n=n: errs.append(f'{n}: {e}')); pg.goto(URL); pg.wait_for_timeout(800)
    h.evaluate(f"{G}.netSetCls('heavy'); {G}.netHost()"); h.wait_for_timeout(1500)
    check('host gets a room code', len(h.evaluate(f'{G}.NET.code') or '') == 4)
    g.evaluate(f"{G}.netSetCls('light'); {G}.netJoinStart()"); g.wait_for_timeout(300)
    g.evaluate(f"{G}.netInput.value = '{h.evaluate(f'{G}.NET.code')}'; {G}.netJoin()")
    for _ in range(20):
        g.wait_for_timeout(500)
        if h.evaluate(f'{G}.NET.connected') and g.evaluate(f'{G}.NET.connected'): break
    check('both sides connect', h.evaluate(f'{G}.NET.connected') and g.evaluate(f'{G}.NET.connected'))
    h.wait_for_timeout(1200)
    h.evaluate(f'{G}.netStartGame()'); h.wait_for_timeout(3500)
    check('match starts on both', h.evaluate(f'{G}.state') == 'play' and g.evaluate(f'{G}.state') == 'play')
    check('guest sees host tank and enemies', g.evaluate(f'!!{G}.peer && {G}.enemies.length') > 0)
    g.bring_to_front(); g.keyboard.down('KeyW'); g.wait_for_timeout(1500); g.keyboard.up('KeyW'); g.wait_for_timeout(300)
    gp = g.evaluate(f'[{G}.player.x, {G}.player.y]'); hp = h.evaluate(f'[{G}.peer.x, {G}.peer.y]')
    check('guest movement reaches host', abs(gp[0] - hp[0]) + abs(gp[1] - hp[1]) < 30, f'{gp} vs {hp}')
    h.evaluate(f'{G}.peer.hp = 0; {G}.kill({G}.peer)'); g.wait_for_timeout(800)
    check('guest death syncs', g.evaluate(f'{G}.state') == 'dead')
    g.wait_for_timeout(5500)
    check('guest respawns', g.evaluate(f'{G}.state') == 'play')
    h.evaluate(f'{G}.toGarage()'); g.wait_for_timeout(800)
    check('both return to lobby', g.evaluate(f'{G}.NET.lobby') and h.evaluate(f'{G}.NET.lobby'))
    check('no page errors', not errs, '; '.join(errs[:3]))
    b.close()
print(f'\n{len(fails)} failed' if fails else '\nall passed')
sys.exit(1 if fails else 0)
