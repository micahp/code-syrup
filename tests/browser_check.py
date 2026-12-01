"""Browser integration test with a controlled test-only judge adapter. No arbitrary code executes."""
import os,sys,json,threading,urllib.request,urllib.error
from pathlib import Path
from unittest.mock import patch
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import server
from test_engine import trusted_ref,REFS
real_grade=server.grade
def controlled(payload):
    def runner(lang,code,stdin):
        if code in REFS.values():return trusted_ref(lang,code,stdin)
        return {'status':3,'stdout':'wrong','stderr':'','compileOutput':''}
    return real_grade(payload,runner)
with patch.object(server,'grade',controlled),patch.dict(os.environ,{'JUDGE0_URL':'test-only'}):
    http=ThreadingHTTPServer(('127.0.0.1',0),server.Handler);threading.Thread(target=http.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            def relay(path, options):
                req=urllib.request.Request(f'http://127.0.0.1:{http.server_port}'+path,data=options.get('body','').encode() if options.get('method')=='POST' else None,method=options.get('method','GET'),headers={'Content-Type':'application/json'})
                try: response=urllib.request.urlopen(req,timeout=10)
                except urllib.error.HTTPError as e: response=e
                return {'status':response.status,'data':json.loads(response.read())}
            html=(server.ROOT/'public/index.html').read_text().replace('<link rel="stylesheet" href="/style.css">','<style>'+(server.ROOT/'public/style.css').read_text()+'</style>').replace('<script src="/app.js" defer></script>','')
            def mount(page):
                page.expose_function('relay',relay)
                page.set_content(html)
                page.evaluate("""() => {const store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=v}});window.fetch=async(path,options={})=>{const r=await window.relay(path,options);return {ok:r.status<400,json:async()=>r.data}}}""")
                page.add_script_tag(content=(server.ROOT/'public/app.js').read_text())
            mount(page);page.get_by_role('heading',name='Good code takes practice.').wait_for();page.screenshot(path='/mnt/data/codesyrup-home.png',full_page=True)
            page.get_by_role('link',name='Problems',exact=True).click();page.locator('#provider').select_option('leetcode');page.locator('#search').fill('Two Sum');page.locator('#topic').select_option('Hash Table');page.locator('#difficulty').select_option('Easy');page.get_by_role('link',name='1. Two Sum',exact=True).click();page.get_by_text('This is a linked reference problem',exact=False).wait_for();assert page.locator('[data-execute]').count()==0;page.get_by_role('link',name='Problems',exact=True).click();page.locator('#next-page').click();assert page.get_by_text('Page 2 of',exact=False).count()==1;page.locator('#provider').select_option('codesyrup');page.locator('#search').fill('receipt');assert page.locator('tbody tr').count()==1;page.get_by_role('link',name='06. Receipt pair').click();page.locator('#code').fill(REFS['receipt-pair']);page.get_by_role('button',name='Run examples').click();page.get_by_text('2 / 2 passed',exact=True).wait_for();page.get_by_role('button',name='Submit solution').click();page.get_by_role('heading',name='Accepted',exact=True).wait_for();page.screenshot(path='/mnt/data/codesyrup-workbench.png',full_page=True)
            page.get_by_role('link',name='Zero to hero',exact=True).click();page.get_by_text('The first pour',exact=True).wait_for();assert page.get_by_text('Locked',exact=True).count()==6;page.screenshot(path='/mnt/data/codesyrup-journey.png',full_page=True)
            page.get_by_role('link',name='Interviews',exact=True).click();page.locator('[data-start=progressive]').click();page.locator('#code').fill(REFS['pantry-1']);page.get_by_role('button',name='Submit solution').click();page.get_by_role('heading',name='Accepted',exact=True).wait_for();page.locator('#next').click();page.get_by_role('heading',name='Pantry service / 02').wait_for();assert page.locator('#code').input_value()==REFS['pantry-1'];page.evaluate('render()');page.get_by_role('heading',name='Pantry service / 02').wait_for();assert page.locator('#code').input_value()==REFS['pantry-1'];page.get_by_role('button',name='Submit solution').click();page.get_by_role('heading',name='Accepted',exact=True).wait_for();page.locator('#next').click();page.get_by_role('heading',name='Pantry service / 03').wait_for();page.locator('#code').fill('wrong');page.get_by_role('button',name='Submit solution').click();page.get_by_role('heading',name='0 / 13 passed').wait_for();assert page.locator('#next').is_disabled();page.on('dialog',lambda d:d.accept());page.get_by_role('button',name='Finish interview').click();page.get_by_role('heading',name='Interview complete.').wait_for();page.get_by_text('50%',exact=True).wait_for();assert not errors,errors
            phone=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);mount(phone);phone.get_by_role('heading',name='Good code takes practice.').wait_for();assert phone.evaluate('document.documentElement.scrollWidth <= innerWidth');phone.screenshot(path='/mnt/data/codesyrup-mobile.png',full_page=True);b.close()
        print('Browser integration PASS: catalog, filters, visible/hidden tests, progress gates, carry-over, re-render, failure gate, rubric, mobile width.')
    finally:http.shutdown();http.server_close()
