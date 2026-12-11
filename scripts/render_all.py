import sys; sys.path.insert(0,'D:/Projects/FurniLink/scripts')
from furni import *
what=sys.argv[sys.argv.index('--')+1:]; O='D:/Projects/FurniLink/assets-src/out'
DIST=5.0; CH=1.4
def dims(R):
    lo,hi=bounds(R); return hi-lo
def fit(s,R,fill=.8):
    bpy.context.view_layer.update(); c=s.camera; s.render.resolution_x=s.render.resolution_y=1200
    for _ in range(3):
        dg=bpy.context.evaluated_depsgraph_get(); P=[]
        for o in kids(R):
            if o.type=='MESH':
                e=o.evaluated_get(dg); vs=e.data.vertices; st=max(1,len(vs)//400); P+=[w2c(s,c,e.matrix_world@vs[i].co) for i in range(0,len(vs),st)]
        x0,x1=min(p.x for p in P),max(p.x for p in P); y0,y1=min(p.y for p in P),max(p.y for p in P)
        c.data.shift_x+=(x0+x1)/2-.5; c.data.shift_y+=(y0+y1)/2-.5; k=fill/max(x1-x0,y1-y0); c.data.lens*=k; c.data.shift_x*=k; c.data.shift_y*=k; bpy.context.view_layer.update()
if 'cut' in what or 'test' in what:
    meta={}
    for id,c in ITEMS:
        s=reset(72); R=product(id,c); d=dims(R); diag=math.hypot(d.x,d.y); n=f'{id}__{c}' if c else id
        me=bpy.data.meshes.new('g'); me.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]); g=link(bpy.data.objects.new('g',me)); g.is_shadow_catcher=True; g.data.materials.append(mat('g',color='#cccccc',rough=1))
        studio(); s.view_settings.exposure=.15
        hgt=d.z+diag*.45; vw=max(diag*1.42,hgt*1.2)*1.06; lens=36*DIST/vw
        zc=(d.z-diag*.28)/2; cam((0,-DIST,CH),None,lens,(0,(zc-CH)/vw))
        k=12 if 'cut' in what else 1
        for a in range(k):
            R.rotation_euler=(0,0,math.radians(-a*30)); bpy.context.view_layer.update(); render(f'{O}/cut/{n}_{a:02d}.png',1000,1000,True)
        o=w2c(s,s.camera,Vector((0,0,0))); meta[n]={'ax':o.x*1000,'ay':(1-o.y)*1000,'ppm':1000/vw,'w':round(d.x*100),'d':round(d.y*100),'h':round(d.z*100)}; print('META',n,meta[n])
    json.dump(meta,open(f'{O}/cut_meta.json','w'))
if 'cat' in what:
    for id,c in ITEMS:
        n=f'{id}__{c}' if c else id
        for tag,ang in (('a',-28),('b',35)):
            s=reset(128); R=product(id,c); d=dims(R); cyc(); studio(); s.view_settings.exposure=.55; R.rotation_euler=(0,0,math.radians(ang))
            diag=math.hypot(d.x,d.y); vw=max(diag*1.1,d.z*1.5,(d.z+diag*.35)*1.05); cam((0,-6.0,1.55),(0,0,d.z*.46),36*6.1/vw); fit(s,R); render(f'{O}/cat/{n}_{tag}.jpg',1200,1200,False,'JPEG')
if 'rooms' in what:
    for k in ('sunlit','moss','loft'):
        reset(200); room(k); roomcam(); render(f'{O}/rooms/{k}.jpg',1920,1200,False,'JPEG')
    reset(260); room('sunlit'); roomcam(); render(f'{O}/rooms/hero_empty.jpg',2400,1500,False,'JPEG')
    furnish(); render(f'{O}/rooms/hero_full.jpg',2400,1500,False,'JPEG')
if 'life' in what:
    def L(name,kind,items,cm,props=(),w=1600,h=1200):
        reset(200); room(kind); 
        for it in items: place(*it[:4],**(it[4] if len(it)>4 else {}))
        for f in props: f()
        cam(*cm); render(f'{O}/life/{name}.jpg',w,h,False,'JPEG')
    rugf=lambda: rug(-1.9,1.9,-1.35,.9,'#d8cdba')
    L('sofa','sunlit',[('sofa',-.1,.6,0,{'color':'oat'}),('modern_coffee_table_01',-.5,-.75,0)],((-.9,-4.0,1.35),(-.1,.5,.65),32),[rugf,lambda:pillow('#5d6650',(-.78,1.0,.68),(-.35,.1,.1),None)])
    L('coffee','sunlit',[('modern_coffee_table_01',-.1,-.6,12),('sofa',0,1.0,0,{'color':'moss'})],((-.6,-3.0,1.25),(-.1,-.2,.42),36),[rugf,lambda:prop('wooden_bowl_01',(.1,-.6,.39)),lambda:prop('ceramic_vase_03',(-.4,-.55,.39))])
    L('dining','loft',[('dining',0,-.3,0)],((-1.6,-4.2,1.5),(.0,0,.75),32),[lambda:prop('ceramic_vase_01',(.1,-.3,.74)),lambda:prop('wooden_bowl_01',(-.5,-.3,.74))])
    L('armchair','moss',[('modern_arm_chair_01',-.3,.2,28,{'color':'cognac'}),('side_table_01',.75,.7,0)],((.3,-3.2,1.2),(.1,.4,.75),34),[lambda:prop('ceramic_vase_02',(.75,.7,.55))])
    L('lounge','sunlit',[('mid_century_lounge_chair',.2,.1,-28),('side_table_01',-.9,.7,0)],((-.3,-3.4,1.25),(-.1,.3,.75),34),[lambda:prop('book_encyclopedia_set_01',(-.9,.7,.55),.8)])
    L('shelf','moss',[('wooden_display_shelves_01',-.95,1.45,0),('modern_arm_chair_01',.75,.6,-25,{'color':'black'})],((-.2,-3.2,1.3),(-.1,.9,.9),30),[lambda:prop('ceramic_vase_01',(-.95,1.45,1.56))])
    L('sideboard','moss',[('modern_wooden_cabinet',0,1.38,0)],((-.8,-3.2,1.2),(0,1.2,.85),34),[lambda:prop('ceramic_vase_03',(-.85,1.38,.68)),lambda:prop('ceramic_vase_02',(.8,1.38,.68))])
    L('side','sunlit',[('side_table_01',.0,.3,-12),('sofa',-1.75,.6,0,{'color':'oat'})],((.6,-2.5,1.15),(-.1,.4,.4),38),[lambda:prop('ceramic_vase_03',(0,.3,.55))])