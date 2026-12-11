import json
from pptx import Presentation
from pptx.util import Inches as I,Pt
from pptx.dml.color import RGBColor as C
from pptx.enum.text import MSO_ANCHOR,PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image
D='D:/Projects/FurniLink/deliverables'; X=D+'/screenshots/'; A='D:/Projects/FurniLink/site/wp-content/themes/furnilink/assets/img/'; O='D:/Projects/FurniLink/assets-src/out/cat/'; N=json.load(open(D+'/order.json'))['order']
PAPER,SAND,INK,SOFT,MOSS,WHITE,DARK=[C.from_string(h) for h in ('FBF9F5','EFE9DF','2A2723','6B655B','4D5741','FFFFFF','2A2723')]
p=Presentation(); p.slide_width,p.slide_height=I(13.333),I(7.5); FONT='Calibri'
def slide(bg=PAPER):
    s=p.slides.add_slide(p.slide_layouts[5]); s.background.fill.solid(); s.background.fill.fore_color.rgb=bg; return s
def style(tf,size,color,bold=False,align=None,space=0):
    for q in tf.paragraphs:
        q.space_after=Pt(space)
        if align: q.alignment=align
        for r in q.runs: r.font.size=Pt(size); r.font.color.rgb=color; r.font.bold=bold; r.font.name=FONT
def title(s,t,x=.7,y=.5,w=11.9,h=1,size=38,color=INK):
    b=s.shapes.title; b.left,b.top,b.width,b.height=I(x),I(y),I(w),I(h); f=b.text_frame; f.word_wrap=True; f.vertical_anchor=MSO_ANCHOR.TOP; f.margin_left=f.margin_top=0; f.text=t; style(f,size,color,True,PP_ALIGN.LEFT)
def text(s,t,x,y,w,h,size=20,color=INK,bold=False,align=None,anchor=MSO_ANCHOR.TOP,space=6):
    b=s.shapes.add_textbox(I(x),I(y),I(w),I(h)); f=b.text_frame; f.word_wrap=True; f.margin_left=f.margin_top=f.margin_right=f.margin_bottom=0; f.vertical_anchor=anchor; f.text=t; style(f,size,color,bold,align,space); return b
def pic(s,f,x,y,w,h,alt='',fy=.5):
    im=Image.open(f); ar=im.width/im.height; box=w/h; q=s.shapes.add_picture(f,I(x),I(y),I(w),I(h)); q._element.nvPicPr.cNvPr.set('descr',alt)
    if ar>box: k=(1-box/ar)/2; q.crop_left=q.crop_right=k
    else: k=1-ar/box; q.crop_top=k*fy; q.crop_bottom=k*(1-fy)
    return q
def fit(s,f,x,y,w,h,alt=''):
    im=Image.open(f); k=min(w/im.width,h/im.height); return pic(s,f,x+(w-im.width*k)/2,y+(h-im.height*k)/2,im.width*k,im.height*k,alt)
def rect(s,x,y,w,h,fill): 
    r=s.shapes.add_shape(MSO_SHAPE.RECTANGLE,I(x),I(y),I(w),I(h)); r.fill.solid(); r.fill.fore_color.rgb=fill; r.line.fill.background(); r.shadow.inherit=False; return r
def note(s,t): s.notes_slide.notes_text_frame.text=t
# 1
s=slide(); pic(s,A+'hero-full.jpg',0,0,13.333,7.5,'Living room furnished with FurniLink pieces'); title(s,'FurniLink',1.75,.75,5,1.1,66); text(s,'See It. Place It. Love It.',1.8,1.95,5,.6,26); text(s,'[Team member names]',1.8,2.55,4,.4,15,SOFT)
note(s,'0:30. Good morning. We are FurniLink, an Egyptian furniture store where you see the piece in your own room before you pay for it.')
# 2
s=slide(); pic(s,A+'hero-empty.jpg',6.4,0,6.933,7.5,'An empty room'); title(s,'Buying furniture online is a guess',.7,.75,5.2,1.9,42)
for i,(a,b) in enumerate((('Will it fit?','A photo has no sense of scale.'),('Will it match?','A white background hides the clash.'),('Can I send it back?','Not easily. A sofa is not a T-shirt.'))): text(s,a,.7,3.05+i*1.25,5,.5,24,MOSS,True); text(s,b,.7,3.5+i*1.25,5,.5,19,SOFT)
note(s,'0:50. Ask the room: who has bought furniture that looked wrong at home? Three questions stop people buying. A normal product photo answers none of them.')
# 3
s=slide(); title(s,'FurniLink puts the furniture in the room first'); 
for x,f,t in ((.7,'room-sunlit.jpg','Before'),(6.82,'hero-full.jpg','After')): pic(s,A+f,x,1.75,5.82,4.3,t+': the same room'); text(s,t,x,6.2,5,.5,22,MOSS,True)
note(s,'0:50. Same room, before and after. FurniLink is a full online store, and every product in it can be placed in a room.')
# 4
s=slide(); title(s,'How it works')
for i,(f,a,b) in enumerate((('02-products.png','Choose','Pick a piece from the catalogue'),('04b-room-stage.png','Place','See it in your room at its real size'),('08-digital-receipt.png','Buy','Order it and get a receipt by email'))):
    x=.7+i*4.08; rect(s,x,1.7,3.78,3.4,SAND); pic(s,X+f,x,1.7,3.78,3.4,a,fy=0); text(s,f'{i+1}. {a}',x,5.3,3.7,.5,26,MOSS,True); text(s,b,x,5.85,3.7,.8,19,SOFT)
note(s,'0:40. Three steps: choose, place, buy. The visualizer is photo-based. It is a simulation of AR, so it works on any phone or laptop with no app.')
# 5
s=slide(); title(s,'Eight products, three categories')
for i,(f,a,b) in enumerate((('sofa__oat_a','Halden L-Shaped Sofa','EGP 48,500'),('modern_arm_chair_01__cognac_a','Aldo Accent Chair','EGP 14,900'),('mid_century_lounge_chair_a','Marlow Lounge Chair','EGP 22,900'),('modern_coffee_table_01_a','Tessel Coffee Table','EGP 9,800'),('dining_a','Norr Dining Table','EGP 26,500'),('side_table_01_a','Nook Side Table','EGP 4,900'),('wooden_display_shelves_01_a','Kubo Bookshelf','EGP 12,500'),('modern_wooden_cabinet_a','Strand Sideboard','EGP 24,500'))):
    x=.7+(i%4)*3.04; y=1.3+(i//4)*3.05; rect(s,x,y,2.82,2.35,C.from_string('DEDAD4')); fit(s,O+f+'.jpg',x,y,2.82,2.35,a); text(s,a,x,y+2.4,2.8,.3,14,INK,True); text(s,b,x,y+2.64,2.8,.3,14,SOFT)
note(s,'0:50. Eight real WooCommerce products. Each has a price, dimensions, material and colour. The sofa comes in three colours, the accent chair in two.')
# 6
s=slide(DARK); fit(s,X+'04-view-in-your-room.png',.7,1.5,11.93,5.6,'View in your room'); title(s,'Live demo: View in your room',color=WHITE,y=.4)
note(s,'2:30. SWITCH TO THE BROWSER: http://localhost:8080. 1) Drag the home page slider. 2) Open Aldo Accent Chair, press View in your room. 3) Choose Green room. 4) Drag it back and forward: it changes size. 5) Turn it, change colour. 6) Add the sideboard. 7) Add to cart. If the demo fails, this screenshot shows the same thing.')
# 7
s=slide(); title(s,'From cart to checkout in two screens'); pic(s,X+'05-cart.png',.7,1.7,5.82,3.64,'Cart',fy=0); pic(s,X+'06-checkout.png',6.82,1.7,5.82,3.64,'Checkout',fy=0)
text(s,'Cart: change quantities, totals update',.7,5.5,5.8,.5,19,MOSS,True); text(s,'Checkout: one page, no account needed',6.82,5.5,5.8,.5,19,MOSS,True)
note(s,'0:50. Continue the demo into the cart. Change a quantity and watch the total. Delivery is EGP 750, free above EGP 25,000. Show the three payment methods: cash on delivery, InstaPay, mobile wallet. Place the order with cash on delivery.')
# 8
s=slide(); title(s,'The merchant runs it all in WooCommerce'); pic(s,X+'09-woocommerce-products.png',.7,1.7,5.82,3.64,'WooCommerce products'); pic(s,X+'11-woocommerce-order-detail.png',6.82,1.7,5.82,3.64,'WooCommerce order'); text(s,'Products and stock',.7,5.5,5.8,.5,22,MOSS,True); text(s,f'Order #{N}: customer, items, total, status',6.82,5.5,5.8,.5,22,MOSS,True)
note(s,'0:50. Show WooCommerce > Orders in the dashboard. The order we just placed is there. Change its status from Processing to Completed.')
# 9
s=slide(); title(s,'Payment flow, from both sides')
def flow(y,name,steps,fill,col):
    text(s,name,.7,y,4,.45,22,MOSS,True); w=(11.93-.12*(len(steps)-1))/len(steps)
    for i,t in enumerate(steps):
        a=s.shapes.add_shape(MSO_SHAPE.PENTAGON if i==0 else MSO_SHAPE.CHEVRON,I(.7+i*(w+.12)-(0 if i==0 else .12)),I(y+.6),I(w+.12),I(1.3)); a.adjustments[0]=.18; a.fill.solid(); a.fill.fore_color.rgb=fill; a.line.fill.background(); f=a.text_frame; f.word_wrap=True; f.margin_left=I(.28 if i else .12); f.margin_right=I(.14); f.text=t; style(f,16,col,True,PP_ALIGN.CENTER); f.vertical_anchor=MSO_ANCHOR.MIDDLE
flow(1.6,'Customer',['Add to cart','Enter details','Choose payment','Place order','Get receipt'],MOSS,WHITE); flow(4.1,'Merchant',['Order recorded','Email alert','Review order','Check payment','Update status'],SAND,INK)
text(s,'Cash on delivery, InstaPay or mobile wallet. Transfers wait on hold until the merchant confirms them.',.7,6.55,11.9,.5,18,SOFT)
note(s,'0:50. Walk the top row, then the bottom row. Be clear: the order is real in WooCommerce, but this is a demo, so no money moves. Cards and Meeza could be added through Paymob or Fawry.')
# 10
s=slide(); fit(s,X+'08-digital-receipt.png',7.9,.4,4.8,6.7,'Digital receipt'); title(s,'A receipt, the moment they order',.7,.75,6.8,1.6,42); text(s,f'Sent automatically by WooCommerce for test order #{N}\nItems, unit prices, delivery and total\nPayment method and order status\nContact details for help',.7,2.7,6.6,3.2,23,INK,space=14)
note(s,'0:30. Show the email inbox at http://localhost:8025. This is the actual receipt, generated by the order.')
# 11
s=slide(); pic(s,A+'life-sideboard.jpg',0,0,13.333,7.5,'Sideboard against a green wall',fy=.75); title(s,'Your room is the showroom.',.75,.6,4.3,1.8,46,WHITE); text(s,'Thank you. Questions?',.75,2.35,3.2,.5,22,WHITE)
note(s,'0:30. Less guessing, fewer regrets, a full store behind it. Total about 9 minutes 10 seconds including the demo.')
for q in p.slides:
    t=q.shapes.title._element; t.getparent().append(t) # titles above full-bleed pictures
p.core_properties.title='FurniLink pitch'; p.core_properties.author='FurniLink project team'; p.save(D+'/FurniLink-Pitch.pptx')