"""Røgtest af eksempel-etagen (docs/fiktiv-kontoretage/): de vigtigste funktioner virker på pc og iPad."""
import pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / 'docs/fiktiv-kontoretage/index.html').as_uri()
html = (ROOT / 'docs/fiktiv-kontoretage/index.html').read_text(encoding='utf-8')
assert "artifactUrl: ''" in html, 'Eksemplet må ikke linke til en privat udgave'

fails = []
def check(name, ok, extra=''):
    print(('OK  ' if ok else 'FEJL'), name, '' if ok else extra, flush=True)
    if not ok: fails.append(name)

with sync_playwright() as p:
    b = p.chromium.launch()
    for label, kw, touch in [('Demo pc', {'viewport': {'width': 1440, 'height': 860}}, False),
                             ('Demo iPad', dict(p.devices['iPad (gen 7) landscape']), True)]:
        ctx = b.new_context(accept_downloads=True, **kw); pg = ctx.new_page()
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
        reqs = []; pg.on('request', lambda r: reqs.append(r.url) if not r.url.startswith(('file:', 'data:', 'blob:')) else None)
        pg.goto(URL); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
        tap = (lambda s: (pg.wait_for_timeout(400), pg.tap(s))) if touch else pg.click
        L = label + ': '
        check(L + 'titel', pg.inner_text('#planTitle') == 'Demo · fiktiv kontoretage', pg.inner_text('#planTitle'))
        check(L + 'møbler tegnet', pg.locator('#furn .f').count() == 25, pg.locator('#furn .f').count())
        check(L + 'områder', pg.locator('.alabel').count() == 4)
        bb = pg.locator('#furn .seat .hit').nth(0).bounding_box(); x, y = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
        (pg.touchscreen.tap if touch else pg.mouse.click)(x, y); pg.wait_for_timeout(250)
        check(L + 'tryk på stol', pg.is_visible('#modal'))
        pg.fill('#mIni', 'KS'); tap('#mSave'); pg.wait_for_timeout(150)
        check(L + 'initialer', '1 besat' in pg.inner_text('#stats'), pg.inner_text('#stats'))
        with pg.expect_download() as d: tap('#pdfTop')
        check(L + 'PDF', d.value.suggested_filename.startswith('indretningsplan-demo'), d.value.suggested_filename)
        if pg.is_visible('#panelBtn'): tap('#panelBtn')
        pg.evaluate("[...document.querySelectorAll('#panel > details')].forEach(d=>d.open=d.textContent.includes('Grundplan'))")
        check(L + 'gendan-knap', pg.is_visible('#resetPlanBtn'))
        check(L + 'ingen eksterne kald og ingen fejl', not reqs and not errs, reqs + errs)
        pg.screenshot(path=f'/tmp/{label.replace(" ", "_")}.png')
        ctx.close()
    b.close()
print('Demo-test OK' if not fails else f'{len(fails)} FEJL')
assert not fails
