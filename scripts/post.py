import json,os,glob,shutil
from PIL import Image
import numpy as np
O='D:/Projects/FurniLink/assets-src/out'; A='D:/Projects/FurniLink/site/wp-content/themes/furnilink/assets'
meta=json.load(open(f'{O}/cut_meta.json')); out={}
for n,m in meta.items():
    fs=sorted(glob.glob(f'{O}/cut/{n}_??.png')); ims=[]
    for f in fs:
        a=np.array(Image.open(f).convert('RGBA')).astype(float); al=a[...,3]; al=np.clip((al-14)*255/241,0,255)
        yy,xx=np.mgrid[0:a.shape[0],0:a.shape[1]]; e=np.minimum.reduce([xx,yy,999-xx,999-yy]); al*=np.clip(e/60,0,1) # shadows fade out before the frame edge
        a[...,3]=al; ims.append(Image.fromarray(a.astype('uint8')))
    al_all=[np.array(i) for i in ims]; hard=np.max([i[...,3] for i in al_all],axis=0); solid=np.max([np.where(i[...,:3].max(2)>26,i[...,3],0) for i in al_all],axis=0); sy,sx=np.where(solid>200); hy,hx=np.where(hard>250); sx0,sx1,sy0,sy1=min(sx.min(),hx.min()),max(sx.max(),hx.max()),min(sy.min(),hy.min()),max(sy.max(),hy.max())
    ys,xs=np.where(hard>10); pad=10
    x0,x1,y0,y1=max(0,xs.min()-pad),min(1000,xs.max()+pad),max(0,ys.min()-pad),min(1000,ys.max()+pad)
    for i,im in enumerate(ims):
        b=np.array(im.crop((x0,y0,x1,y1))).astype(float); h,w=b.shape[:2]; yy,xx=np.mgrid[0:h,0:w]; e=np.minimum.reduce([xx,yy,w-1-xx,h-1-yy]); dark=b[...,:3].max(2)<14; f=np.clip(e/90,0,1); f=f*f*(3-2*f); cx,cy=m['ax']-x0,m['ay']-y0; rad=np.hypot((xx-cx)/max(1,(sx1-sx0)*.85),(yy-cy)/max(1,(sx1-sx0)*.34)); g=np.clip((1.05-rad)/.75,0,1); f=f*g*g*(3-2*g); b[...,3]=np.where((b[...,3]<250)&dark,b[...,3]*f*.85,b[...,3])
        Image.fromarray(b.astype('uint8')).save(f'{A}/cut/{n}_{i:02d}.webp',quality=86,method=5)
    out[n]=dict(w=int(x1-x0),h=int(y1-y0),ax=round(m['ax']-x0,1),ay=round(m['ay']-y0,1),ppm=round(m['ppm'],2),t=[int(sx0-x0),int(sy0-y0),int(sx1-sx0),int(sy1-sy0)])
json.dump(out,open(f'{A}/cut/meta.json','w'))
def jpg(s,d,w,q=86):
    im=Image.open(s).convert('RGB'); im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS); im.save(d,quality=q,progressive=True,optimize=True)
for k in ('sunlit','moss','loft'): jpg(f'{O}/rooms/{k}.jpg',f'{A}/img/room-{k}.jpg',1920)
jpg(f'{O}/life/armchair.jpg',f'{A}/img/room-moss-sm.jpg',480)
for k in ('empty','full'): jpg(f'{O}/rooms/hero_{k}.jpg',f'{A}/img/hero-{k}.jpg',2200,84)
for f in glob.glob(f'{O}/life/*.jpg'): jpg(f,f'{A}/img/life-{os.path.basename(f)}',1400)
print(len(out), sum(os.path.getsize(f) for f in glob.glob(A+'/cut/*'))//1024,'KB')