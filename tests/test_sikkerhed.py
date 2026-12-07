"""Sikkerhedstest: indlæser en manipuleret plan-fil og kontrollerer, at ingen kode køres og ingen eksterne kald laves."""
import pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (ROOT / 'docs/index.html').as_uri()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1400, 'height': 800})
    reqs = []; pg.on('request', lambda r: reqs.append(r.url) if not r.url.startswith(('file:', 'data:', 'blob:')) else None)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(300)
    pg.set_input_files('#jsonTopIn', str(ROOT / 'tests/ondsindet-plan.json')); pg.wait_for_timeout(400)
    if pg.is_visible('#confirmM'): pg.click('#cYes'); pg.wait_for_timeout(300)
    for el in pg.locator('#plan *').all()[:400]:
        try: el.hover(timeout=50)
        except Exception: pass
    with pg.expect_download(): pg.click('#pdfTop')
    pwn = pg.evaluate('window.pwn')
    print('Kode kørt:', pwn, '| Eksterne kald:', reqs, '| JS-fejl:', errs)
    assert pwn is None and not reqs and not errs, 'SIKKERHEDSTEST FEJLEDE'
    print('Sikkerhedstest OK')
    b.close()
