"""Full customer + merchant journey in a real browser. Places a genuine WooCommerce test order and captures the screenshots."""
import os,re,json,time,urllib.request
from playwright.sync_api import sync_playwright
B='http://localhost:8080'; OUT='D:/Projects/FurniLink/deliverables/screenshots'; os.makedirs(OUT,exist_ok=True)
login=open('D:/Projects/FurniLink/MERCHANT-LOGIN.txt').read(); PW=re.search(r'Password: (\S+)',login).group(1)
res=[]
def ok(name,cond,info=''): res.append((name,bool(cond))); print('PASS' if cond else 'FAIL',name,info)
money=lambda t: float(re.sub(r'[^\d.]','',t))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=r'D:\dev-cache\playwright\chromium-1254\chrome-win64\chrome.exe',args=['--headless=new'])
    c=b.new_context(viewport={'width':1440,'height':900},device_scale_factor=1.5,accept_downloads=True); pg=c.new_page(); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    shot=lambda n,**k: pg.screenshot(path=f'{OUT}/{n}.png',**k)
    # home
    pg.goto(B+'/'); pg.wait_for_timeout(3500); ok('Home loads',pg.locator('h1').inner_text().startswith('See it')); shot('01-home')
    links=set(pg.eval_on_selector_all('a[href^="http"]','e=>e.map(x=>x.href.split("#")[0])')); bad=[]
    for u in links:
        r=c.request.get(u)
        if r.status>=400: bad.append((u,r.status))
    ok('No dead links on home',not bad,f'{len(links)} links {bad}')
    r=pg.locator('.compare input'); r.evaluate("e=>{e.value=20;e.dispatchEvent(new Event('input',{bubbles:true}))}"); ok('Hero slider moves',pg.evaluate("document.querySelector('.compare').style.getPropertyValue('--p')")=='20%')
    # shop
    pg.goto(B+'/shop/'); pg.wait_for_timeout(1200); n=pg.locator('ul.products > li.card').count(); ok('At least five products',n>=5,n); shot('02-products',full_page=True)
    pg.click('.filters a:has-text("Seating")'); pg.wait_for_load_state(); ok('Category filter',pg.locator('li.card').count()==3,pg.locator('li.card').count())
    pg.goto(B+'/shop/'); pg.locator('li.card').first.locator('.dot').nth(1).click(); ok('Card colour changes photo','moss' in pg.locator('li.card').first.locator('img.card-photo').get_attribute('src'))
    # room visualizer
    pg.goto(B+'/product/aldo-accent-chair/'); pg.wait_for_timeout(1500); shot('03-product'); pg.click('.variations .dot >> nth=0'); pg.click('.place-card'); pg.wait_for_selector('.piece'); pg.wait_for_timeout(1200)
    ok('Product opens in the room',pg.locator('.piece').count()==1)
    el=pg.locator('.piece').first; a=el.bounding_box(); pg.mouse.move(a['x']+a['width']/2,a['y']+a['height']/2); pg.mouse.down(); pg.mouse.move(a['x']+a['width']/2-220,a['y']+a['height']/2-40,steps=8); pg.mouse.up(); z=el.bounding_box()
    ok('Drag moves it',z['x']<a['x']-150); ok('Further back gets smaller',z['width']<a['width'])
    s0=el.locator('img').get_attribute('src'); pg.click('[data-do=right]'); ok('Turn changes angle',el.locator('img').get_attribute('src')!=s0)
    g=el.locator('.grip').bounding_box(); pg.mouse.move(g['x']+12,g['y']+12); pg.mouse.down(); pg.mouse.move(g['x']+60,g['y']+60,steps=5); pg.mouse.up(); ok('Corner handle resizes',el.bounding_box()['width']>z['width']); pg.click('[data-do=reset]')
    pg.click('.sel-dots .dot >> nth=1'); ok('Colour switch','black' in el.locator('img').get_attribute('src')); pg.click('.sel-dots .dot >> nth=0')
    pg.click('.picker button >> nth=0'); pg.wait_for_timeout(400); ok('Second piece placed',pg.locator('.piece').count()==2)
    pg.click('[data-do=remove]'); ok('Remove works',pg.locator('.piece').count()==1)
    with pg.expect_download() as d: pg.click('[data-do=save]')
    ok('Save picture',d.value.suggested_filename.endswith('.jpg'))
    pg.locator('.up').first.set_input_files('D:/Projects/FurniLink/assets-src/out/life/dining.jpg'); pg.wait_for_timeout(1200); ok('Upload own photo',pg.locator('.bg').get_attribute('src').startswith('blob:') and 'guide' in pg.inner_text('.room-note'))
    open('D:/dev-cache/tmp/notphoto.txt','w').write('x'); pg.locator('.up').first.set_input_files('D:/dev-cache/tmp/notphoto.txt'); pg.wait_for_timeout(300); ok('Bad file shows message',pg.locator('.room-error').is_visible())
    # a composed scene for the report
    pg.goto(B+'/room/'); pg.wait_for_timeout(1200); ok('Empty hint shown',pg.locator('.stage-hint').is_visible()); pg.click('.room-tabs button >> nth=1'); pg.wait_for_timeout(900)
    def put(i,x,y,turns=0,dot=None):
        pg.click(f'.picker button >> nth={i}'); pg.wait_for_timeout(500); e=pg.locator('.piece.sel'); st=pg.locator('.stage').bounding_box(); k=e.bounding_box()
        pg.evaluate("0"); pg.mouse.move(k['x']+k['width']/2,k['y']+k['height']/2); pg.mouse.down(); pg.mouse.move(st['x']+st['width']*x,st['y']+st['height']*y,steps=8); pg.mouse.up()
        for _ in range(turns): pg.click('[data-do=right]')
        if dot is not None: pg.click(f'.sel-dots .dot >> nth={dot}')
    put(6,.5,.66); put(1,.47,.88); put(3,.8,.74,1); pg.wait_for_timeout(900); shot('04-view-in-your-room'); pg.locator('.stage').screenshot(path=f'{OUT}/04b-room-stage.png')
    from PIL import Image; Image.open(f'{OUT}/04b-room-stage.png').convert('RGB').resize((1400,875)).save('D:/Projects/FurniLink/site/wp-content/themes/furnilink/assets/img/how.jpg',quality=88)
    pg.click('.picked [data-do=add]'); pg.wait_for_selector('.toast.on'); pg.wait_for_function("document.querySelector('.cart-count').textContent=='1'"); ok('Add to cart from the room',True)
    # cart
    pg.goto(B+'/product/nook-side-table/'); pg.click('.summary .step >> nth=1'); pg.click('.single_add_to_cart_button'); pg.wait_for_load_state(); pg.goto(B+'/shop/'); pg.locator('li.card',has_text='Tessel').locator('[data-add]').click(); pg.wait_for_selector('.toast.on')
    pg.goto(B+'/cart/'); pg.wait_for_timeout(1000); ok('Cart lists three products',pg.locator('tr.cart_item').count()==3); st=money(pg.inner_text('.cart-subtotal td')); ok('Subtotal right',st==14900+4900*2+9800,st)
    row=pg.locator('tr.cart_item',has_text='Nook'); row.locator('.step').first.click(); pg.wait_for_function("document.querySelector('.cart-subtotal td').innerText.includes('29,600')",timeout=20000); ok('Quantity change updates totals',True)
    t=money(pg.inner_text('.order-total td').split('\n')[0]); ok('Free delivery over EGP 25,000',t==29600,t); shot('05-cart')
    pg.locator('tr.cart_item',has_text='Tessel').locator('a.remove').click(); pg.wait_for_function("document.querySelectorAll('tr.cart_item').length==2",timeout=20000); t=money(pg.inner_text('.order-total td')); ok('Remove works; EGP 750 delivery returns',t==20550,t)
    # checkout
    pg.click('.checkout-button'); pg.wait_for_selector('#place_order'); pg.wait_for_timeout(1500)
    ok('Cash on delivery listed first and selected',pg.locator('.wc_payment_method input').first.get_attribute('value')=='cod' and pg.locator('#payment_method_cod').is_checked()); ok('Egyptian payment methods offered',pg.locator('.wc_payment_method').count()==3,pg.locator('.wc_payment_method > label').all_inner_texts()); ok('Egypt only, governorates listed',pg.locator('#billing_state option').count()>=27); ok('Prices in EGP','EGP' in pg.inner_text('#order_review') and '$' not in pg.inner_text('#order_review'))
    pg.fill('#billing_email',''); pg.click('#place_order'); pg.wait_for_selector('.woocommerce-error,.wc-block-components-notice-banner.is-error',timeout=30000); ok('Empty checkout is refused',True)
    for k,v in dict(first_name='Sara',last_name='Hassan',address_1='12 Demo Street',city='Nasr City',phone='01000000000',email='sara.hassan@example.test').items(): pg.fill('#billing_'+k,v)
    pg.wait_for_timeout(2500); pg.evaluate("document.querySelectorAll('.woocommerce-NoticeGroup,.woocommerce-error').forEach(e=>e.remove());scrollTo(0,0)"); pg.wait_for_timeout(300); shot('06-checkout',full_page=True)
    pg.click('label[for=payment_method_cod]'); pg.wait_for_timeout(600); pg.click('#place_order'); pg.wait_for_url('**/order-received/**',timeout=60000); pg.wait_for_timeout(1500); num=pg.inner_text('.woocommerce-order-overview__order strong').strip(); ok('Order placed',num.isdigit(),'#'+num); shot('07-order-confirmation',full_page=True); ok('Privacy link works',c.request.get(B+'/privacy-policy/').status==200)
    json.dump({'order':num},open('D:/Projects/FurniLink/deliverables/order.json','w'))
    # emails
    time.sleep(1); m=json.load(urllib.request.urlopen('http://localhost:8025/api/v1/messages'))['messages']; rec=[x for x in m if 'sara.hassan' in json.dumps(x['To']) and num in x['Subject']]; mer=[x for x in m if 'New FurniLink order' in x['Subject'] and num in x['Subject']]
    ok('Customer receipt email',rec,rec and rec[0]['Subject']); ok('Merchant notification email',mer,mer and mer[0]['Subject'])
    mp=c.new_page(); mp.set_viewport_size({'width':760,'height':900}); mp.goto(f"http://localhost:8025/view/{rec[0]['ID']}.html"); mp.wait_for_timeout(800); mp.screenshot(path=f'{OUT}/08-digital-receipt.png',full_page=True); tx=mp.inner_text('body').replace('\xa0',' ')
    for w in ('Sara','Aldo','Nook','20,550','EGP 750','Cash on delivery','Cairo',num,'Processing','orders@furnilink.test'): ok('Receipt shows '+w,w in tx)
    mp.set_viewport_size({'width':1440,'height':900}); mp.goto(f"http://localhost:8025/view/{rec[0]['ID']}"); mp.wait_for_timeout(2000); mp.screenshot(path=f'{OUT}/08b-receipt-in-inbox.png')
    # second order: InstaPay, waits for the merchant to confirm
    c2=b.new_context(viewport={'width':1440,'height':900},device_scale_factor=1.5); w=c2.new_page(); w.goto(B+'/product/halden-l-shaped-sofa/'); w.click('.variations .dot >> nth=1'); w.wait_for_timeout(600); w.click('.single_add_to_cart_button'); w.wait_for_load_state(); w.goto(B+'/checkout/'); w.wait_for_timeout(1500)
    for k,v in dict(first_name='Omar',last_name='Adel',address_1='5 Demo Street',city='Smouha',phone='12345',email='omar.adel@example.test').items(): w.fill('#billing_'+k,v)
    w.select_option('#billing_state','EGALX',force=True); w.evaluate("jQuery('#billing_state').trigger('change')"); w.wait_for_timeout(2500); w.click('label[for=payment_method_fl_instapay]'); w.wait_for_timeout(600); w.click('#place_order'); w.wait_for_selector('.woocommerce-error',timeout=30000); ok('Wrong phone number is refused','Egyptian mobile' in w.inner_text('.woocommerce-error'))
    w.fill('#billing_phone','010 1234 5678'); w.wait_for_timeout(800); w.click('#place_order'); w.wait_for_url('**/order-received/**',timeout=60000); w.wait_for_timeout(1000); n2=w.inner_text('.woocommerce-order-overview__order strong').strip(); tw=w.inner_text('main'); ok('InstaPay order waits on hold','On hold' in tw and 'InstaPay' in tw and 'do not send money' in tw,'#'+n2); w.screenshot(path=f'{OUT}/07b-instapay-confirmation.png',full_page=True); c2.close()
    time.sleep(1); m=json.load(urllib.request.urlopen('http://localhost:8025/api/v1/messages'))['messages']; ok('InstaPay receipt email',any('omar.adel' in json.dumps(x['To']) and n2 in x['Subject'] for x in m))
    # merchant
    ac=b.new_context(viewport={'width':1440,'height':900},device_scale_factor=1.5); a=ac.new_page(); a.goto(B+'/wp-login.php'); a.fill('#user_login','merchant'); a.fill('#user_pass',PW); a.click('#wp-submit'); a.wait_for_load_state()
    ashot=lambda n: a.screenshot(path=f'{OUT}/{n}.png')
    a.goto(B+'/wp-admin/edit.php?post_type=product'); a.wait_for_timeout(1500); ok('Products in WooCommerce',a.locator('#the-list tr').count()==8,a.locator('#the-list tr').count()); ashot('09-woocommerce-products')
    a.goto(B+'/wp-admin/admin.php?page=wc-orders'); a.wait_for_timeout(1500); ok('Order in dashboard',a.locator(f'text=#{num}').count()>0); ashot('10-woocommerce-orders')
    a.goto(B+f'/wp-admin/admin.php?page=wc-orders&action=edit&id={num}'); a.wait_for_timeout(2000); tx=a.inner_text('#wpbody-content'); ok('Order shows customer, items, total',all(w in tx for w in ('Sara','Aldo','20,550','Cash on delivery'))); ashot('11-woocommerce-order-detail')
    a.select_option('#order_status','wc-completed',force=True); a.click('button.save_order'); a.wait_for_load_state(); a.wait_for_timeout(1500); ok('Status can be changed',a.input_value('#order_status')=='wc-completed')
    a.select_option('#order_status','wc-processing',force=True); a.click('button.save_order'); a.wait_for_load_state()
    a.goto(B+f'/wp-admin/admin.php?page=wc-orders&action=edit&id={n2}'); a.wait_for_timeout(1500); ok('Merchant sees InstaPay order on hold',a.input_value('#order_status')=='wc-on-hold' and 'InstaPay' in a.inner_text('#wpbody-content'))
    # mobile
    mc=b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True); q=mc.new_page(); q.goto(B+'/'); q.wait_for_timeout(3200); q.screenshot(path=f'{OUT}/12-mobile-home.png'); q.click('.menu-btn'); ok('Mobile menu opens',q.locator('.nav').is_visible()); q.goto(B+'/room/?item=FL-SOFA&colour=Moss'); q.wait_for_timeout(1800); q.screenshot(path=f'{OUT}/13-mobile-room.png'); ok('Mobile shows Take a photo',q.locator('.cam-only').is_visible())
    for u in ('/','/shop/','/room/','/cart/','/about/'):
        q.goto(B+u); q.wait_for_timeout(500); ok('No sideways scroll '+u,q.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    ok('No script errors',not errs,errs)
    b.close()
print(sum(x for _,x in res),'of',len(res),'passed'); open('D:/Projects/FurniLink/deliverables/test-results.txt','w').write('\n'.join(('PASS  ' if x else 'FAIL  ')+n for n,x in res)+f'\n\n{sum(x for _,x in res)} of {len(res)} passed\n')