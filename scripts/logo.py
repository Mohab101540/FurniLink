from PIL import Image,ImageDraw,ImageFont
import os,sys
F='D:/Projects/FurniLink/assets-src/fonts/familjen.ttf'
W=Image.new('RGBA',(640,150),(0,0,0,0)); d=ImageDraw.Draw(W); m=(77,87,65,255); s=3; ox,oy=20,27
def pl(pts,w=8): d.line([(ox+x*s,oy+y*s) for x,y in pts],fill=m,width=w,joint='curve')
pl([(2,9),(2,2),(9,2)]);pl([(23,2),(30,2),(30,9)]);pl([(30,23),(30,30),(23,30)]);pl([(9,30),(2,30),(2,23)]);pl([(11,8),(11,24)]);pl([(11,17),(21,17),(21,24)])
f=ImageFont.truetype(F,78)
try: f.set_variation_by_axes([600])
except Exception as e: print(e)
d.text((145,75),'FurniLink',font=f,fill=(42,39,35,255),anchor='lm')
W.save('D:/Projects/FurniLink/site/wp-content/themes/furnilink/assets/img/email-logo.png')