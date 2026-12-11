"""Page screenshots + basic health check.  python scripts/shots.py <outdir>"""
import os,sys; os.environ['PLAYWRIGHT_BROWSERS_PATH']='D:/dev-cache/playwright'
from playwright.sync_api import sync_playwright
out=sys.argv[1]; os.makedirs(out,exist_ok=True); B='http://localhost:8080'
P={'home':'/','shop':'/shop/','product':'/product/halden-l-shaped-sofa/','about':'/about/','room':'/room/?item=FL-ARMCHAIR','cart':'/cart/','404':'/nope/'}
only=sys.argv[2].split(',') if len(sys.argv)>2 else P
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=r'D:\dev-cache\playwright\chromium-1254\chrome-win64\chrome.exe',args=['--headless=new'])
    for tag,vp in (('d',(1440,900)),('m',(390,844)),('t',(820,1180))):
        c=b.new_context(viewport={'width':vp[0],'height':vp[1]},has_touch=tag!='d'); pg=c.new_page(); errs=[]
        pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None); pg.on('pageerror',lambda e: errs.append(str(e)))
        pg.on('response',lambda r: errs.append(f'{r.status} {r.url}') if r.status>=400 else None)
        for n in only:
            errs.clear(); pg.goto(B+P[n],wait_until='load'); pg.wait_for_timeout(3200)
            pg.evaluate("(async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,180))}scrollTo({top:0,behavior:'instant'})})()"); pg.wait_for_timeout(700)
            ov=pg.evaluate("document.documentElement.scrollWidth-innerWidth"); pg.screenshot(path=f'{out}/{n}_{tag}.png',full_page=n not in('room',))
            print(tag,n,'overflow',ov,errs[:4])
        c.close()
    b.close()