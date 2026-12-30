"""Phone checks: touch layout, menus at every UI size, drive modes, fake mouse clicks.
Run from the repository root:  python tests/phone.py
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
    # drive modes, with real touch events: swipe right on the left side of the screen, then let go
    ph.evaluate(f"""() => {{ const G = {G}, c = document.getElementById('c'); G.dbg.god = true; window.fing = (n, id, x, y) => c.dispatchEvent(new TouchEvent(n, {{ cancelable: true, changedTouches: [new Touch({{ identifier: id, target: c, clientX: x, clientY: y }})] }}));
      window.calm = () => {{ const p = G.player; p.x = 300; p.y = 700; p.angle = 0; p.speed = 0; for (const e of G.enemies) {{ e.x = 1900; e.y = 1300; }} }}; }}""")
    r = {}
    for m in ('fixed', 'floating', 'cruise'):
        ph.evaluate(f"{G}.setDrive('{m}'); calm(); fing('touchstart', 1, 240, 210)"); ph.wait_for_timeout(120); still = ph.evaluate(f"Math.abs({G}.player.speed) < 1")
        ph.evaluate("fing('touchmove', 1, 330, 210)"); ph.wait_for_timeout(700); a = ph.evaluate(f"{G}.player.speed"); ph.evaluate("fing('touchend', 1, 330, 210)"); ph.wait_for_timeout(900); c = ph.evaluate(f"{G}.player.speed")
        r[m] = [still, round(a), round(c)]
    check('drive modes: floating stick, cruise keeps driving', r['fixed'][1] == 0 and r['floating'][0] and r['floating'][1] > 10 and r['floating'][2] < 5 and r['cruise'][0] and r['cruise'][2] > 10, str(r))
    ph.screenshot(path=str(OUT / 'cruise.png')); k = ph.evaluate(f'innerWidth / {G}.view[0]'); vh = ph.evaluate(f'{G}.view[1]'); ph.touchscreen.tap(48 * k, (vh - 50) * k); ph.wait_for_timeout(900); a = ph.evaluate(f"[!!{G}.touch.cruise, Math.round({G}.player.speed)]")
    check('a tap on the stick stops cruise', a[0] is False and a[1] < 5, str(a))
    ph.evaluate(f"(() => {{ const G = {G}, e = G.enemies.find(e => !e.dead); calm(); e.x = 230; e.y = 660; e.vis = true; e.speed = 0; }})()"); ph.wait_for_timeout(900)
    ph.evaluate(f"(() => {{ const G = {G}, e = G.enemies.find(e => Math.hypot(e.x - 230, e.y - 660) < 60), x = (e.x - G.camX) * G.WPX / devicePixelRatio, y = (e.y - G.camY) * G.WPX / devicePixelRatio; window.tapAt = [x / innerWidth, y]; fing('touchstart', 2, x, y); fing('touchend', 2, x, y); }})()"); a = ph.evaluate(f"[!!{G}.lock, tapAt[0]]")
    check('a short tap on the left side still locks a target', a[0] and a[1] < 0.4, str(a))
    ph.evaluate(f"calm(); {G}.player.x = 34; {G}.player.angle = Math.PI; fing('touchstart', 3, 240, 210); fing('touchmove', 3, 150, 210); fing('touchend', 3, 150, 210)"); a = ph.evaluate(f"!!{G}.touch.cruise"); ph.wait_for_timeout(4200)
    check('cruise gives up at a wall', a and not ph.evaluate(f"!!{G}.touch.cruise"))
    ph.reload(); ph.wait_for_timeout(900); check('the drive mode is remembered', ph.evaluate(f"{G}.driveMode") == 'cruise'); ph.evaluate(f"{G}.setDrive('fixed'); {G}.deploy('medium')"); ph.wait_for_timeout(500)
    # phone browsers send a fake mouse click after a touch: it must not click twice or switch to the PC layout
    bx = ph.evaluate('innerWidth') - 30; ph.touchscreen.tap(bx, 14); ph.wait_for_timeout(120); a = ph.evaluate(f'[{G}.isTouch, {G}.pauseOpen]')
    ph.evaluate("""x => { const c = document.getElementById('c'); for (const wait of [0, 900]) setTimeout(() => { for (const n of ['mousemove', 'mousedown', 'mouseup']) c.dispatchEvent(new MouseEvent(n, { clientX: x, clientY: 14, button: 0, bubbles: true, cancelable: true })); }, wait); }""", bx); ph.wait_for_timeout(1200)
    check('fake mouse clicks after a touch are ignored', a == [True, True] and ph.evaluate(f'[{G}.isTouch, {G}.pauseOpen]') == [True, True], str(a))
    ph.mouse.click(bx, 200); ph.wait_for_timeout(150); check('a real mouse still switches to the PC layout', not ph.evaluate(f'{G}.isTouch'))

    check('no page errors', not errs, '; '.join(errs[:3]))
    b.close()

print(f'\n{len(fails)} failed' if fails else '\nall passed')
sys.exit(1 if fails else 0)
