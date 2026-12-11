import json
from docx import Document
from docx.shared import Pt,Cm,RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
D='D:/Projects/FurniLink/deliverables'; X=D+'/screenshots/'; N=json.load(open(D+'/order.json'))['order']
MOSS=RGBColor(0x3b,0x44,0x32); SOFT=RGBColor(0x6b,0x65,0x5b)
d=Document(); s=d.sections[0]; s.page_width,s.page_height=Cm(21),Cm(29.7); s.left_margin=s.right_margin=Cm(2.5); s.top_margin=s.bottom_margin=Cm(2.3)
st=d.styles['Normal']; st.font.name='Calibri'; st.font.size=Pt(11); st.paragraph_format.space_after=Pt(8); st.paragraph_format.line_spacing=1.15
for n,z,b in (('Heading 1',17,18),('Heading 2',13,12)):
    h=d.styles[n]; h.font.name='Calibri'; h.element.rPr.rFonts.set(qn('w:asciiTheme'),'') ; h.element.rPr.rFonts.set(qn('w:ascii'),'Calibri'); h.element.rPr.rFonts.set(qn('w:hAnsi'),'Calibri'); h.font.size=Pt(z); h.font.bold=True; h.font.color.rgb=MOSS; h.paragraph_format.space_before=Pt(b); h.paragraph_format.space_after=Pt(6); h.paragraph_format.keep_with_next=True
d.core_properties.title='FurniLink: E-Commerce Project Report'; d.core_properties.author='FurniLink project team'
fig=[0]
def P(t,style=None): 
    p=d.add_paragraph(style=style)
    for i,part in enumerate(t.split('**')): p.add_run(part).bold=bool(i%2)
    return p
def H(t,l=1): return d.add_heading(t,l)
def L(items,style='List Bullet'):
    for k,i in enumerate(items,1):
        if style=='List Number':
            q=P(f'{k}.\t'+i); q.paragraph_format.left_indent=Cm(.9); q.paragraph_format.first_line_indent=Cm(-.9); q.paragraph_format.tab_stops.add_tab_stop(Cm(.9))
        else: q=P(i,style)
        q.paragraph_format.space_after=Pt(3)
def crop(f,frac):
    from PIL import Image
    im=Image.open(X+f); im.crop((0,0,im.width,int(im.height*frac))).save('D:/dev-cache/tmp/crop-'+f); return 'D:/dev-cache/tmp/crop-'+f
def F(f,cap,w=16):
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.keep_with_next=True; p.paragraph_format.space_after=Pt(3); p.add_run().add_picture(f if ':' in f else X+f,width=Cm(w))
    doc=d.inline_shapes[-1]._inline.docPr; doc.set('descr',cap)
    fig[0]+=1; c=d.add_paragraph(); c.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=c.add_run(f'Figure {fig[0]}. {cap}'); r.font.size=Pt(9.5); r.font.color.rgb=SOFT; c.paragraph_format.space_after=Pt(12)
def shade(c,hexv):
    e=OxmlElement('w:shd'); e.set(qn('w:val'),'clear'); e.set(qn('w:fill'),hexv); c._tc.get_or_add_tcPr().append(e)
def T(head,rows,ws):
    t=d.add_table(rows=1,cols=len(head)); t.style='Table Grid'; t.autofit=False
    for i,h in enumerate(head):
        c=t.rows[0].cells[i]; c.text=''; r=c.paragraphs[0].add_run(h); r.bold=True; r.font.size=Pt(10); shade(c,'E6E8DF')
    tr=t.rows[0]._tr.get_or_add_trPr(); e=OxmlElement('w:tblHeader'); e.set(qn('w:val'),'true'); tr.append(e)
    for row in rows:
        cs=t.add_row().cells
        cant=OxmlElement('w:cantSplit'); t.rows[-1]._tr.get_or_add_trPr().append(cant)
        for i,v in enumerate(row): cs[i].text=''; cs[i].paragraphs[0].add_run(v).font.size=Pt(10)
    for r in t.rows:
        for i,w in enumerate(ws):
            r.cells[i].width=Cm(w); r.cells[i].paragraphs[0].paragraph_format.space_after=Pt(3)
    d.add_paragraph().paragraph_format.space_after=Pt(2)
# cover
d.add_paragraph().paragraph_format.space_after=Pt(60)
p=d.add_paragraph(); p.add_run().add_picture('D:/Projects/FurniLink/site/wp-content/themes/furnilink/assets/img/email-logo.png',width=Cm(6.2))
p=d.add_paragraph(); r=p.add_run('E-Commerce Project Report'); r.font.size=Pt(30); r.bold=True; r.font.color.rgb=MOSS; p.paragraph_format.space_after=Pt(4)
p=d.add_paragraph(); r=p.add_run('See It. Place It. Love It.'); r.font.size=Pt(15); r.font.color.rgb=SOFT; p.paragraph_format.space_after=Pt(26)
d.add_paragraph().add_run().add_picture('D:/Projects/FurniLink/site/wp-content/themes/furnilink/assets/img/hero-full.jpg',width=Cm(16))
for t in ('Prepared by: [team member names and IDs]','Course: [course name and code]','Instructor: [instructor name]','Date: December 2026'):
    d.add_paragraph(t).paragraph_format.space_after=Pt(3)
d.add_page_break()

H('1. Company Introduction')
P('FurniLink is an Egyptian online furniture store that lets customers see a product inside a room before they buy it. The store sells sofas, chairs, tables and storage through a website built on WordPress and WooCommerce. Every product can be opened in a tool called **View in your room**, an augmented-reality-style visualizer that places the furniture into a photograph of a room at a realistic size.')
P('The business answers a specific weakness of online furniture retail. A sofa or table is expensive, hard to return and impossible to judge from a photograph on a plain background. Customers cannot tell whether it will fit, suit the floor or crowd the space. FurniLink reduces this uncertainty by moving the moment of judgement from after delivery to before payment. Research supports the approach: augmented reality helps customers form a clearer mental picture of a product in use, which improves their decision comfort (Heller et al., 2019; Hilken et al., 2017).')
F('01-home.png','FurniLink home page. The divider drags between an empty and a furnished room.')
H('2. Mission')
P('**To help everyone buy furniture with confidence, by letting them see it at home before it arrives there.**')
P('To achieve this mission, FurniLink aims to:')
L(['show every product in context, not only in a studio photograph;','publish full dimensions and materials for every product;','keep the journey from discovery to receipt short and easy to follow;','give merchants a reliable record of every order.'])
H('3. Products and Services')
H('3.1 Furniture catalogue',2)
P('The catalogue contains eight purchasable products in three categories. Two of them, the sofa and the accent chair, come in several colours, which WooCommerce manages as product variations with their own stock.')
T(['Product','Category','Price','W × D × H (cm)','Material'],[
 ['Halden L-Shaped Sofa','Seating','EGP 48,500','283 × 177 × 95','Linen-blend upholstery, walnut legs'],['Aldo Accent Chair','Seating','EGP 14,900','82 × 99 × 102','Full-grain leather, ash frame'],['Marlow Lounge Chair','Seating','EGP 22,900','101 × 119 × 117','Leather, oak shell, steel base'],['Tessel Coffee Table','Tables','EGP 9,800','120 × 60 × 39','Cast concrete, oak frame'],['Norr Dining Table','Tables','EGP 26,500','200 × 90 × 74','White oak'],['Nook Side Table','Tables','EGP 4,900','55 × 45 × 55','Solid oak'],['Kubo Wooden Bookshelf','Storage','EGP 12,500','108 × 37 × 156','Oak veneer, painted drawers'],['Strand Sideboard','Storage','EGP 24,500','244 × 52 × 68','Walnut veneer, oak slats']],[4.0,1.9,2.4,3.2,4.5])
H('3.2 View in your room',2)
P('The customer chooses one of three sample rooms or uploads a photograph of their own. The furniture appears on the floor, where it can be dragged, turned, resized, recoloured or removed, and several pieces can be combined. Each piece can be added to the cart without leaving the room.')
P('The tool is a photograph-based simulation, not live camera tracking. In the sample rooms, whose camera position is known, furniture is drawn at its true scale and becomes smaller as it moves towards the back wall. In a customer’s own photograph the scale is an estimate, and the website says so. Uploaded photographs stay in the browser and are never sent to the store.')
F('04-view-in-your-room.png','View in your room, with three products placed in a sample room.',12.3)
H('4. Target Audience')
P('FurniLink serves adults in Egypt who are comfortable shopping online but hesitate to buy large items unseen. The main segments are summarised below.')
T(['Segment','Situation','Need','How FurniLink responds'],[
 ['First-home buyers and renters (about 22 to 35)','Furnishing a small space on a limited budget','To know a piece fits before spending','Real dimensions and the room visualizer'],
 ['Busy families (about 30 to 50)','Little time to visit showrooms','A quick, dependable purchase','Short catalogue, simple checkout, home delivery'],
 ['Design-conscious homeowners','Care about style and colour match','To compare options in their own room','Colour switching and multi-piece scenes'],
 ['Small offices and rental hosts','Furnishing several rooms','To plan a set and keep records','“Add all to cart” and an emailed receipt']],[3.9,3.7,3.9,4.5])
H('5. UI/UX Design')
P('The interface was designed around one question the audience keeps asking: “Will it look right in my home?”')
T(['Design decision','Reason for the audience'],[
 ['The home page opens with a room that wipes from empty to furnished','Explains the difference between FurniLink and other stores within seconds, without reading'],
 ['Warm plaster, oak, moss green and charcoal palette','Echoes the materials being sold and feels calm and premium to style-aware buyers'],
 ['One typeface and one green used for every main action','Keeps the page quiet so the furniture stands out, and makes the next step obvious'],
 ['Price, dimensions and three actions on every product card','Lets busy customers compare and buy without opening each page'],
 ['A large View in your room panel beside Add to cart','Offers reassurance at the exact moment of doubt'],
 ['Cart totals update by themselves','Prevents surprises before checkout'],
 ['Prices in Egyptian pounds, with cash on delivery, InstaPay and wallets','Matches how customers in Egypt already pay, which builds trust'],
 ['Guest checkout on one page','Removes the account barrier for first-time customers'],
 ['Responsive layout, keyboard control and visible focus','Serves phone users and people who do not use a mouse']],[7,9])
F(crop('02-products.png',.79),'Products page with category and room filters.',12.5)
F('12-mobile-home.png','Home page on a phone.',4.6)
H('6. Customer Payment Flow')
P('The steps below describe the customer’s experience from browsing to receipt.')
L(['**Browse.** The customer explores the home or products page and may filter by category or room.','**Choose.** They open a product, check its dimensions and may place it in a room.','**Add to cart.** They select a colour and quantity and add the item.','**Review the cart.** They change quantities or remove items. Delivery costs EGP 750 and becomes free above EGP 25,000.','**Check out.** They enter name, email, phone and delivery address, choosing a governorate.','**Select payment.** They choose cash on delivery, InstaPay or a mobile wallet (Vodafone Cash, Orange Cash, e& money or WE Pay).','**Place the order.** WooCommerce validates the form and creates the order.','**Receive confirmation.** An order confirmation page appears, and a digital receipt is emailed.'],'List Number')
P('**Payment methods.** The options are methods customers in Egypt already use. Cash on delivery creates an order with the status Processing, because payment is collected at the door. InstaPay and mobile wallet orders start as On hold until the merchant confirms that the transfer has arrived. This is a university demonstration, so every order is genuine in WooCommerce but no money is transferred. A live store would add its own InstaPay address and wallet number, and could accept cards, including Meeza, through a provider such as Paymob or Fawry.')
F('05-cart.png','Cart with editable quantities and automatic totals.',14.5)
F(crop('06-checkout.png',.8),'Checkout with customer details, order summary and Egyptian payment methods.',12)
H('7. Merchant Payment Flow')
P('The merchant manages everything from the WooCommerce dashboard.')
L(['**The order arrives.** When the customer places an order, WooCommerce records it and reduces stock.',f'**The merchant is notified.** An email titled “New FurniLink order #{N}” is sent to the store address.','**The merchant opens the order.** WooCommerce > Orders lists every order with its customer, date, status and total.','**The merchant reviews it.** The order page shows contact details, address, products, quantities, delivery, total and payment method.','**The merchant checks payment.** For InstaPay and wallet orders, they confirm the transfer and move the order from On hold to Processing. For cash on delivery, the courier collects the money.','**The merchant updates the status.** The order moves from Processing to Completed once delivered, or to Cancelled or Refunded.'],'List Number')
F('09-woocommerce-products.png','WooCommerce dashboard showing the FurniLink products.')
F(crop('10-woocommerce-orders.png',.5),'WooCommerce order tracking: a cash-on-delivery order (Processing) and an InstaPay order (On hold).')
F('11-woocommerce-order-detail.png',f'Order #{N} opened by the merchant, with customer, products and status control.',15)
H('8. Digital Receipt')
P(f'Figure {fig[0]+1} is the receipt WooCommerce generated and emailed for test order #{N}. It was not edited. It carries the FurniLink logo, order number and date, customer name and address, each product with quantity and unit price, subtotal, shipping, total, payment method, order status and contact information. Because the project runs on a local computer, the email was delivered to a local test inbox.')
F('08-digital-receipt.png',f'Digital receipt emailed to the customer for order #{N}.',8.8)
H('9. Conclusion')
P('FurniLink demonstrates a complete e-commerce cycle: a customer can discover a product, see it in a room, buy it and receive a receipt, while the merchant records and manages the order in WooCommerce. Its visualizer gives customers information that a standard product photograph cannot. The main steps before a real launch would be connecting a payment provider, hosting the site publicly and sending email through a live mail service.')
H('References').paragraph_format.page_break_before=True
P('Heller, J., Chylinski, M., de Ruyter, K., Mahr, D., & Keeling, D. I. (2019). Let me imagine that for you: Transforming the retail frontline through augmenting customer mental imagery ability. Journal of Retailing, 95(2), 94–114.')
P('Hilken, T., de Ruyter, K., Chylinski, M., Mahr, D., & Keeling, D. I. (2017). Augmenting the eye of the beholder: Exploring the strategic potential of augmented reality to enhance online service experiences. Journal of the Academy of Marketing Science, 45(6), 884–905.')
P('Poly Haven. (n.d.). CC0 3D models, textures and HDRIs [used for the furniture images]. https://polyhaven.com')
# page numbers
p=s.footer.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run()
for t,x in (('begin',None),(None,'PAGE'),('end',None)):
    if t: e=OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'),t)
    else: e=OxmlElement('w:instrText'); e.text=x
    r._r.append(e)
s.different_first_page_header_footer=True
d.save(D+'/FurniLink-Report.docx')