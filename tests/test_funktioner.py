import json, sys
from playwright.sync_api import sync_playwright
import pathlib
import sys
# Standard: den offentlige demo. En privat etage kan testes med:  python3 tests/test_funktioner.py dist/Indretningsplan-<navn>.html
_ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = (_ROOT / (sys.argv[1] if len(sys.argv) > 1 else 'docs/index.html')).resolve().as_uri()
results=[]
def check(name, ok, extra=''):
    results.append((name, bool(ok), extra)); print(("OK  " if ok else "FEJL"), name, "" if ok else extra, flush=True)
def run(p, label, ctx_kwargs, touch, picker):
    b=p.chromium.launch(); ctx=b.new_context(accept_downloads=True, **ctx_kwargs)
    pg=ctx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    msgs=[]; pg.on('console', lambda m: msgs.append(m.text) if m.type=='error' else None)
    if not picker: pg.add_init_script("delete window.showSaveFilePicker; delete window.showOpenFilePicker;")
    else: pg.add_init_script("""window.__w=[];const mk=n=>({name:n,kind:'file',queryPermission:async()=>'granted',requestPermission:async()=>'granted',createWritable:async()=>({write:async d=>window.__w.push(d),close:async()=>{}}),getFile:async()=>new File([window.__w[window.__w.length-1]||'{}'],n)});
      window.showSaveFilePicker=async o=>mk(o.suggestedName); window.showOpenFilePicker=async()=>[mk('plan.json')];""")
    pg.goto(URL); pg.evaluate('localStorage.clear()'); pg.reload(); pg.wait_for_timeout(400)
    cdp=ctx.new_cdp_session(pg)
    def tapAt(x,y):
        if touch: pg.wait_for_timeout(400); pg.touchscreen.tap(x,y)
        else: pg.mouse.click(x,y)
    def tap(sel):
        if touch: pg.wait_for_timeout(400); pg.tap(sel)
        else: pg.click(sel)
    def cen(loc): bb=loc.bounding_box(); return bb['x']+bb['width']/2, bb['y']+bb['height']/2
    def drag(x0,y0,x1,y1):
        if touch:
            cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x0,'y':y0}]})
            for k in range(1,9): cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x0+(x1-x0)*k/8,'y':y0+(y1-y0)*k/8}]})
            cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        else:
            pg.mouse.move(x0,y0); pg.mouse.down(); pg.mouse.move(x1,y1,steps=8); pg.mouse.up()
        pg.wait_for_timeout(120)
    def scr(x,y): return pg.evaluate(f"(()=>{{const s=document.getElementById('plan');const pt=s.createSVGPoint();pt.x={x};pt.y={y};const q=pt.matrixTransform(s.getScreenCTM());return [q.x,q.y]}})()")
    def panel_open():
        if pg.is_visible('#panelBtn') and not pg.evaluate("document.getElementById('panel').classList.contains('open')"): tap('#panelBtn'); pg.wait_for_timeout(250)
    def panel_close():
        if pg.is_visible('#panelBtn') and pg.evaluate("document.getElementById('panel').classList.contains('open')"): tap('#panelBtn'); pg.wait_for_timeout(250)
    def opensec(name):
        pg.evaluate(f"[...document.querySelectorAll('#panel > details')].forEach(d=>{{d.open = d.querySelector('summary').textContent.includes({json.dumps(name)})}})")
    L=label+': '
    check(L+'ingen nojs-banner', not pg.is_visible('#nojs'))
    n_init = pg.locator('#furn .f').count(); a_init = pg.locator('.alabel').count(); t_init = pg.inner_text('#planTitle')
    check(L+'plan tegnet', n_init > 5 and a_init > 0 and t_init, [n_init, a_init, t_init])
    def empty_point():
        # find et tomt sted på tegningen (papiret), som ikke er dækket af værktøjslinjer
        return pg.evaluate("""()=>{const r=document.getElementById('plan').getBoundingClientRect();
          for (let fy=0.97; fy>0.3; fy-=0.03) for (let fx=0.97; fx>0.3; fx-=0.03) { const x=r.left+r.width*fx, y=r.top+r.height*fy;
            const e=document.elementFromPoint(x,y); if (e && e.classList.contains('paper')) return [x,y]; } return null; }""")
    # 1 initialer via stol
    tapAt(*cen(pg.locator('#furn .seat .hit').nth(0))); pg.wait_for_timeout(200)
    check(L+'tryk stol åbner dialog', pg.is_visible('#modal'))
    pg.fill('#mIni','ks'); pg.fill('#mName','Karen'); tap('#mSave'); pg.wait_for_timeout(150)
    check(L+'initialer gemt', '1 besat' in pg.inner_text('#stats'), pg.inner_text('#stats'))
    # 2 tilføj skrivebord
    tap('#addBtn'); pg.wait_for_timeout(100); tap('#addbar [data-add=bord4]'); pg.wait_for_timeout(150)
    check(L+'+ Skrivebord', pg.locator('#furn .f').count()==n_init+1)
    # 3 flyt bord
    t0=pg.locator('#furn .f').nth(2).get_attribute('transform'); x,y=cen(pg.locator('#furn .f .fhit').nth(2)); drag(x,y,x+40,y+30)
    check(L+'flyt bord', pg.locator('#furn .f').nth(2).get_attribute('transform')!=t0)
    # 4 rotér via knap + håndtag
    tapAt(*cen(pg.locator('#furn .f .fhit').nth(2))); pg.wait_for_timeout(100)
    sid=pg.locator('#furn .f.sel').first.get_attribute('data-id'); T=lambda: pg.locator(f'#furn .f[data-id="{sid}"]').get_attribute('transform')
    t1=T(); tap('#selbar [data-a=rr]'); pg.wait_for_timeout(100)
    check(L+'rotér 90° knap', T()!=t1)
    hx,hy=cen(pg.locator('.rhandle circle').nth(1)); t2=T(); drag(hx,hy,hx+80,hy+60)
    check(L+'rotér med håndtag', T()!=t2)
    # 5 opdel + saml + opløs
    tapAt(*cen(pg.locator('#furn .f .fhit').nth(0))); pg.wait_for_timeout(100)
    n0=pg.locator('#furn .f').count(); tap('#selbar [data-a=split1]'); pg.wait_for_timeout(150)
    check(L+'opdel i enkeltborde', pg.locator('#furn .f').count()==n0+3)
    check(L+'initialer bevaret ved opdeling', '1 besat' in pg.inner_text('#stats'))
    tap('#selbar [data-a=group]'); pg.wait_for_timeout(100)
    check(L+'saml i klynge', 'klynge' in pg.inner_text('#selName'), pg.inner_text('#selName'))
    tap('#selbar [data-a=ungroup]'); pg.wait_for_timeout(100)
    check(L+'opløs klynge', 'klynge' not in pg.inner_text('#selName'))
    # vælg flere-knap
    tap('#selbar [data-a=multi]'); tapAt(*cen(pg.locator('#furn .f .fhit').nth(10))); pg.wait_for_timeout(100)
    check(L+'vælg flere', 'møbler' in pg.inner_text('#selName'), pg.inner_text('#selName'))
    # fravælg (crash-fix)
    tapAt(*empty_point()); pg.wait_for_timeout(150)
    check(L+'fravælg ved tryk på baggrund', not pg.is_visible('#selbar'))
    # 6 duplikér/slet/fortryd
    tapAt(*cen(pg.locator('#furn .f .fhit').nth(5))); pg.wait_for_timeout(100); n1=pg.locator('#furn .f').count()
    tap('#selbar [data-a=dup]'); pg.wait_for_timeout(100); c_dup=pg.locator('#furn .f').count()==n1+1
    tap('#selbar [data-a=del]'); pg.wait_for_timeout(100); c_del=pg.locator('#furn .f').count()==n1
    tap('#undoBtn'); pg.wait_for_timeout(100); c_undo=pg.locator('#furn .f').count()==n1+1
    check(L+'duplikér/slet/fortryd', c_dup and c_del and c_undo)
    # 7 område tegnes
    r = pg.locator('#plan').bounding_box(); a = (r['x']+r['width']*0.45, r['y']+r['height']*0.45); c = (r['x']+r['width']*0.6, r['y']+r['height']*0.6)
    tap('#areaBtn'); drag(a[0],a[1],c[0],c[1]); pg.wait_for_timeout(150)
    check(L+'område-dialog', pg.is_visible('#areaM'))
    pg.fill('#aName','Lounge'); tap('#aSave'); pg.wait_for_timeout(100)
    check(L+'område oprettet', pg.locator('.alabel').count()==a_init+1, [pg.locator('.alabel').count(), pg.is_visible('#areaM'), pg.inner_text('#toast')])
    tapAt(*cen(pg.locator('.alabel').nth(a_init))); pg.wait_for_timeout(150)
    check(L+'tryk på områdeskilt åbner dialog', pg.is_visible('#areaM')); tap('#aCancel')
    # 8 tekst
    tap('#textBtn'); pg.wait_for_timeout(100); pg.fill('#tText','Kantine'); tap('#tSave'); pg.wait_for_timeout(100)
    check(L+'+ Tekst', pg.locator('.utxt').count()==1)
    tx,ty=cen(pg.locator('.utxt rect').first); tt=pg.locator('.utxt text').first.get_attribute('x'); drag(tx,ty,tx+60,ty+40)
    moved = pg.locator('.utxt text').first.get_attribute('x')!=tt
    tapAt(*cen(pg.locator('.utxt rect').first)); pg.wait_for_timeout(150)
    check(L+'tekst flyt + tryk åbner dialog', moved and pg.is_visible('#txtM'), [moved, pg.is_visible('#txtM'), pg.is_visible('#modal'), pg.is_visible('#selbar')])
    for m,bt in [('#txtM','#tCancel'),('#modal','#mCancel'),('#areaM','#aCancel')]:
        if pg.is_visible(m): tap(bt)
    # 9 medarbejdere: bulk + tryk-tryk
    panel_open(); opensec('Medarbejdere')
    pg.evaluate("document.querySelector('#bulk').closest('details').open=true")
    pg.fill('#bulk','MJ; Mads Jensen; Jura\nAB; Anne Bach; Team A'); tap('#bulkBtn'); pg.wait_for_timeout(150)
    check(L+'indsæt liste', pg.locator('#empList .emp').count()==3)
    tap('#empList .emp:has-text("MJ") .nm'); pg.wait_for_timeout(250)
    check(L+'arm medarbejder', pg.is_visible('#armbar'))
    panel_close(); tapAt(*cen(pg.locator('#furn .seat.target .hit').nth(3))); pg.wait_for_timeout(200)
    check(L+'tryk-tryk placering', '2 besat' in pg.inner_text('#stats'), pg.inner_text('#stats'))
    # 10 scenarier
    panel_open(); opensec('Scenarier'); pg.fill('#scnName','Forslag A'); tap('#scnSave'); pg.wait_for_timeout(150)
    check(L+'scenarie gemt', pg.locator('#scnList [data-load]').count()==1); panel_close()
    # 11 gem / gem som / åbn
    tap('#saveBtn'); pg.wait_for_timeout(300)
    if picker:
        check(L+'Gem skriver fil', pg.evaluate('window.__w.length')==1 and 'Gemt i fil' in pg.inner_text('#saveState'), pg.inner_text('#saveState'))
        tap('#saveBtn'); pg.wait_for_timeout(200); check(L+'Gem igen samme fil', pg.evaluate('window.__w.length')==2)
        tap('#openBtn'); pg.wait_for_timeout(400)
        check(L+'Åbn… (Stifinder)', '2 besat' in pg.inner_text('#stats'))
    else:
        dl=None
        with pg.expect_download() as d: tap('#saveAsBtn')
        path='/tmp/'+label.replace(' ','_')+'.json'; d.value.save_as(path)
        check(L+'Gem som… henter fil', d.value.suggested_filename.endswith('.json'), d.value.suggested_filename)
        pg.evaluate("localStorage.clear()")
        # Åbn via filvælger (Safari-fallback)
        with pg.expect_file_chooser() as fc: tap('#openBtn')
        fc.value.set_files(path); pg.wait_for_timeout(300)
        if pg.is_visible('#confirmM'): tap('#cYes'); pg.wait_for_timeout(300)
        check(L+'Åbn… filvælger indlæser plan', '2 besat' in pg.inner_text('#stats') and pg.locator('.utxt').count()==1, pg.inner_text('#stats'))
    # 12 PDF + PNG
    with pg.expect_download() as d: tap('#pdfTop')
    check(L+'PDF', d.value.suggested_filename.endswith('.pdf'))
    panel_open(); opensec('Eksport')
    with pg.expect_download() as d: tap('#pngBtn')
    check(L+'PNG', d.value.suggested_filename.endswith('.png')); panel_close()
    # 13 vejledning + vis-knap + søg
    tap('#helpBtn'); pg.wait_for_timeout(200); check(L+'vejledning åbner', pg.is_visible('#help'))
    pg.fill('#helpQ','klynge'); pg.wait_for_timeout(100); check(L+'søg i vejledning', pg.locator('#helpBody mark').count()>0); pg.fill('#helpQ','')
    tap('#helpTypes [data-addtype=enkelt]'); pg.wait_for_timeout(150); check(L+'tilføj fra vejledning', not pg.is_visible('#help'))
    # 14 copilot-flow
    panel_open(); opensec('Grundplan'); tap('#newPlanBtn'); pg.wait_for_timeout(150)
    check(L+'ny grundplan-dialog', pg.is_visible('#npM'))
    pg.fill('#cpAnswer','{"title":"Test","width_m":20,"height_m":10,"walls":[[0,0,20,0]],"furniture":[{"type":"bord2","x":5,"y":5,"rot":0}]}')
    tap('#npGo'); pg.wait_for_timeout(250); check(L+'Copilot-svar tegnes', pg.inner_text('#planTitle')=='Test', [pg.inner_text('#toast'), pg.is_visible('#npM'), pg.is_disabled('#npGo'), pg.input_value('#cpAnswer')[:30]])
    if pg.is_visible('#npM'): tap('#npCancel')
    panel_open(); opensec('Grundplan'); tap('#resetPlanBtn'); pg.wait_for_timeout(150); tap('#cYes'); pg.wait_for_timeout(250)
    check(L+'gendan oprindelig tegning', pg.inner_text('#planTitle')==t_init, pg.inner_text('#planTitle')); panel_close()
    # 15 zoom-knapper + tilpas
    v0=pg.get_attribute('#plan','viewBox'); tap('#zoomIn'); v1=pg.get_attribute('#plan','viewBox'); tap('#fitBtn')
    check(L+'zoom/tilpas', v0!=v1 and pg.get_attribute('#plan','viewBox')==v0)
    check(L+'ingen JS-fejl', not errs and not [m for m in msgs if 'Content Security' in m], errs+msgs)
    b.close()

with sync_playwright() as p:
    run(p,'PC Edge/Chrome',{'viewport':{'width':1440,'height':860}},False,True)
    run(p,'PC uden Stifinder (Firefox-lignende)',{'viewport':{'width':1280,'height':800}},False,False)
    ip=dict(p.devices['iPad (gen 7) landscape']); run(p,'iPad vandret',ip,True,False)
    ip=dict(p.devices['iPad (gen 7)']); run(p,'iPad lodret',ip,True,False)
fails=[r for r in results if not r[1]]
print(f"{len(results)-len(fails)}/{len(results)} OK")
for r in fails: print('FEJL', r)
