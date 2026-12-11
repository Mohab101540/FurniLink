import bpy, bmesh, math, os, json
from mathutils import Vector, noise, Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
PH='D:/Projects/FurniLink/assets-src/ph'
def reset(samples=64):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'
    p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
    for d in p.devices: d.use=(d.type=='OPTIX')
    s.cycles.device='GPU'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.use_adaptive_sampling=True
    try: s.cycles.denoiser='OPTIX'
    except Exception: pass
    s.cycles.max_bounces=8; s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX'
    try: s.view_settings.look='AgX - Medium High Contrast'
    except Exception as e: print(e)
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    return s
def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(name,tex=None,scale=1.0,color=None,rough=None,tint=None,rot=(0,0,0),bump=1.0,sheen=0,lo=.35):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    b=next(x for x in n if x.type=='BSDF_PRINCIPLED')
    if rough is not None: b.inputs['Roughness'].default_value=rough
    if color: b.inputs['Base Color'].default_value=srgb(color)
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    if tex:
        tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; mp.inputs['Rotation'].default_value=rot
        l.new(tc.outputs['Object'],mp.inputs['Vector'])
        def img(k,nc):
            t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{PH}/tex/{tex}/{k}.jpg',check_existing=True); t.projection='BOX'; t.projection_blend=.15
            if nc: t.image.colorspace_settings.name='Non-Color'
            l.new(mp.outputs['Vector'],t.inputs['Vector']); return t
        d=img('diff',False)
        if tint:
            bw=n.new('ShaderNodeRGBToBW'); l.new(d.outputs['Color'],bw.inputs[0])
            r=n.new('ShaderNodeValToRGB'); c=srgb(tint)
            r.color_ramp.elements[0].color=tuple(x*lo for x in c[:3])+(1,); r.color_ramp.elements[1].color=tuple(min(1,x*1.25) for x in c[:3])+(1,)
            import numpy as np
            px=np.array(d.image.pixels[:]).reshape(-1,4)[::97,:3].mean(1); px=np.where(px<=.04045,px/12.92,((px+.055)/1.055)**2.4)
            r.color_ramp.elements[0].position=float(np.percentile(px,2)); r.color_ramp.elements[1].position=float(min(1,np.percentile(px,85)))
            l.new(bw.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color'])
        else: l.new(d.outputs['Color'],b.inputs['Base Color'])
        if rough is None and os.path.exists(f'{PH}/tex/{tex}/rough.jpg'): l.new(img('rough',True).outputs['Color'],b.inputs['Roughness'])
        if os.path.exists(f'{PH}/tex/{tex}/nor.jpg') and bump:
            # box projection has no tangents, so use image height as bump
            bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35*bump; bp.inputs['Distance'].default_value=.004
            bw2=n.new('ShaderNodeRGBToBW'); l.new(d.outputs['Color'],bw2.inputs[0]); l.new(bw2.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    return m
def link(o,parent=None,m=None):
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    if m: o.data.materials.append(m)
    return o
def empty(name='root'):
    return link(bpy.data.objects.new(name,None))
def box(x0,x1,y0,y1,z0,z1,m,parent=None,r=.0,seg=4):
    me=bpy.data.meshes.new('b'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector((v.co.x*(x1-x0),v.co.y*(y1-y0),v.co.z*(z1-z0)))
    bm.to_mesh(me); o=link(bpy.data.objects.new('b',me),parent,m); o.location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)
    if r:
        b=o.modifiers.new('b','BEVEL'); b.width=r; b.segments=seg; b.limit_method='NONE'
        for p in me.polygons: p.use_smooth=True
        w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=False
    return o
def cushion(size,loc,m,parent=None,r=.07,puff=(0,0,.03),rot=(0,0,0),seed=0,wr=.004,cuts=26):
    h=Vector(size)/2; r=min(r,min(h)*.98); me=bpy.data.meshes.new('c'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2)
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True)
    for v in bm.verts:
        p=Vector((v.co.x*h.x,v.co.y*h.y,v.co.z*h.z)); i=Vector([max(-(h[k]-r),min(h[k]-r,p[k])) for k in range(3)]); d=p-i
        q=i+(d.normalized()*r if d.length>0 else d); u=v.co
        for k in range(3):
            a,b=[j for j in range(3) if j!=k]
            q[k]+=puff[k]*(u[k])*(1-u[a]**2)*(1-u[b]**2)
        nv=noise.noise(q*4+Vector((seed*7.3,seed*3.1,0)))+.5*noise.noise(q*9+Vector((seed,0,seed)))
        n=d.normalized() if d.length else Vector((0,0,1)); q+=n*nv*wr
        v.co=q
    for f in bm.faces: f.smooth=True
    bm.to_mesh(me); o=link(bpy.data.objects.new('c',me),parent,m); o.location=loc; o.rotation_euler=rot
    o.modifiers.new('s','SUBSURF').render_levels=1
    return o
def taper(p0,p1,r0,r1,m,parent=None):
    p0,p1=Vector(p0),Vector(p1); d=p1-p0; me=bpy.data.meshes.new('t'); bm=bmesh.new()
    bmesh.ops.create_cone(bm,segments=32,radius1=r0,radius2=r1,depth=d.length,cap_ends=True); 
    for f in bm.faces: f.smooth=len(f.verts)==4
    bm.to_mesh(me); o=link(bpy.data.objects.new('t',me),parent,m); o.location=(p0+p1)/2; o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); return o
SOFA={'oat':'#d8cbb6','moss':'#5d6650','charcoal':'#45464a'}
def sofa(color='oat'):
    R=empty('sofa'); f=mat('fab','rough_linen',2.2,tint=SOFA[color],rough=.95,bump=1.4,sheen=.25); w=mat('leg','walnut_veneer',2,rough=.5)
    g=.006
    box(-1.4,1.4,-.075,.875,.11,.28,f,R,.035); box(.44,1.2,-.875,0,.11,.28,f,R,.035)
    for x in (-1.3,1.3): cushion((.2,.95,.5),(x,.4,.36),f,R,r=.075,puff=(.012,.0,.01),seed=x,wr=.002)
    cushion((2.8,.2,.58),(0,.775,.4),f,R,r=.075,puff=(0,.01,.01),seed=3,wr=.002)
    cushion((.82-g,.74,.2),(-.79,.31,.375),f,R,r=.06,puff=(.008,.012,.03),seed=1); cushion((.82-g,.74,.2),(.03,.31,.375),f,R,r=.06,puff=(.008,.012,.03),seed=2)
    cushion((.76-g,1.55,.2),(.82,-.1,.375),f,R,r=.06,puff=(.008,.012,.03),seed=5)
    for i,x in enumerate((-.79,.03,.82)): cushion((.80 if i<2 else .75,.2,.46),(x,.56,.67),f,R,r=.085,puff=(.0,.06,.02),rot=(-.2,0,0),seed=10+i,wr=.007)
    for x,y in ((-1.3,0),(-1.3,.8),(1.3,.8),(1.3,0),(.52,-.8),(1.12,-.8)): taper((x,y,0),(x,y,.12),.018,.026,w,R)
    return R
def pillow(color,loc,rot,parent,s=.46,seed=1):
    m=mat('pil','rough_linen',4,tint=color,rough=.95)
    return cushion((s,.16,s),loc,m,parent,r=.075,puff=(-.02,.05,-.02),rot=rot,seed=seed,wr=.006)
def dining(color=None):
    R=empty('dining'); o=mat('oak','white_oak_veneer',.9,rough=.45,rot=(0,0,0)); lg=mat('oakl','white_oak_veneer',.9,rough=.45,rot=(0,math.pi/2,0))
    me=bpy.data.meshes.new('top'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=Vector((v.co.x*2.0,v.co.y*.9,v.co.z*.032))
    vert=[e for e in bm.edges if abs(e.verts[0].co.z-e.verts[1].co.z)>.01]
    bmesh.ops.bevel(bm,geom=vert,offset=.12,segments=16,profile=.5,affect='EDGES')
    bot=[e for e in bm.edges if all(v.co.z<0 for v in e.verts) and e.calc_length()<3 and len({f.normal.z<-.9 for f in e.link_faces})==2]
    bmesh.ops.bevel(bm,geom=bot,offset=.014,segments=3,profile=.5,affect='EDGES')
    top=[e for e in bm.edges if all(v.co.z>.0159 for v in e.verts) and len({f.normal.z>.9 for f in e.link_faces})==2]
    bmesh.ops.bevel(bm,geom=top,offset=.004,segments=3,profile=.5,affect='EDGES')
    bm.to_mesh(me); t=link(bpy.data.objects.new('top',me),R,o); t.location=(0,0,.724)
    box(-.78,.78,-.30,-.278,.63,.71,o,R,.004); box(-.78,.78,.278,.30,.63,.71,o,R,.004); box(-.80,-.778,-.28,.28,.63,.71,o,R,.004); box(.778,.80,-.28,.28,.63,.71,o,R,.004)
    for sx in (-1,1):
        for sy in (-1,1): taper((sx*.88,sy*.37,0),(sx*.79,sy*.29,.71),.016,.032,lg,R)
    return R
def imp(id):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}/models/{id}/{id}.gltf'); new=[o for o in bpy.data.objects if o not in before]
    R=empty(id)
    for o in new:
        if o.parent is None: o.parent=R
    bpy.context.view_layer.update()
    lo,hi=bounds(R); 
    for o in R.children: o.location-=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
    bpy.context.view_layer.update(); return R
def kids(o):
    for c in o.children:
        yield c; yield from kids(c)
def bounds(R):
    bpy.context.view_layer.update(); pts=[o.matrix_world@Vector(c) for o in kids(R) if o.type=='MESH' for c in o.bound_box]
    return Vector([min(p[k] for p in pts) for k in range(3)]),Vector([max(p[k] for p in pts) for k in range(3)])
def area(loc,target,size,power,color=(1,1,1)):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.size=size; l.color=color; o=link(bpy.data.objects.new('a',l)); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,target=None,lens=35,shift=(0,0)):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.shift_x,c.shift_y=shift; o=link(bpy.data.objects.new('c',c)); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler() if target else (math.pi/2,0,0)
    bpy.context.scene.camera=o; return o
def env(hdr,strength,camera_color=None):
    nt=bpy.context.scene.world.node_tree; n=nt.nodes; bg=next(x for x in n if x.type=='BACKGROUND') if any(x.type=='BACKGROUND' for x in n) else n.new('ShaderNodeBackground')
    out=next((x for x in n if x.type=='OUTPUT_WORLD'),None) or n.new('ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],out.inputs[0])
    e=n.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{PH}/{hdr}'); nt.links.new(e.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=strength
def render(path,w,h,transparent=False,fmt='PNG'):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=transparent
    s.render.image_settings.file_format=fmt; s.render.image_settings.color_mode='RGBA' if transparent else 'RGB'; s.render.filepath=path
    if fmt=='JPEG': s.render.image_settings.quality=92
    os.makedirs(os.path.dirname(path),exist_ok=True); bpy.ops.render.render(write_still=True)
ARM={'black':None,'cognac':'#8f5530'}
def product(id,color=None):
    if id=='sofa': return sofa(color or 'oat')
    if id=='dining': return dining()
    R=imp(id)
    return R
def wall_open(axis,pos,a0,a1,h,oa0,oa1,z0,z1,m,th=.18,out=1):
    """Wall on plane axis=pos running a0..a1 with one window opening."""
    def seg(p,q,lo,hi):
        if q-p<1e-4 or hi-lo<1e-4: return
        t=sorted((pos,pos+th*out))
        if axis=='x': box(t[0],t[1],p,q,lo,hi,m)
        else: box(p,q,t[0],t[1],lo,hi,m)
    seg(a0,oa0,0,h); seg(oa1,a1,0,h); seg(oa0,oa1,0,z0); seg(oa0,oa1,z1,h)
def window(axis,pos,a0,a1,z0,z1,m,panes=3,t=.045):
    def b(p,q,lo,hi):
        if axis=='x': box(pos-.03,pos+.03,p,q,lo,hi,m)
        else: box(p,q,pos-.03,pos+.03,lo,hi,m)
    for i in range(panes+1):
        c=a0+(a1-a0)*i/panes; b(c-t/2,c+t/2,z0,z1)
    b(a0,a1,z0,z0+t); b(a0,a1,z1-t,z1)
def curtain(x,y0,y1,z0,z1,m,amp=.05,waves=7):
    n=waves*14; me=bpy.data.meshes.new('cur'); vs=[];fs=[]
    for i in range(n+1):
        t=i/n; y=y0+(y1-y0)*t; a=amp*math.sin(t*waves*2*math.pi)+.015*math.sin(t*17)
        vs+=[(x+a*1.1,y,z0),(x+a*.7,y,z1)]
        if i<n: k=2*i; fs.append((k,k+2,k+3,k+1))
    me.from_pydata(vs,[],fs); 
    for q in me.polygons: q.use_smooth=True
    return link(bpy.data.objects.new('cur',me),None,m)
def rug(x0,x1,y0,y1,color):
    cushion((x1-x0,y1-y0,.02),((x0+x1)/2,(y0+y1)/2,.011),mat('rug','rough_linen',1.1,tint=color,rough=1),r=.009,puff=(0,0,0),wr=.003,cuts=30)
def prop(id,loc,s=1,rz=0):
    R=imp(id); R.location=loc; R.scale=(s,)*3; R.rotation_euler=(0,0,rz); return R
def sunlamp(d,e,color=(1,.9,.78),angle=.02):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.angle=angle; l.color=color; o=link(bpy.data.objects.new('s',l)); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
def frame(x,z,w,h,y,art,m):
    box(x-w/2,x+w/2,y-.03,y,z-h/2,z+h/2,m); box(x-w/2+.02,x+w/2-.02,y-.034,y-.02,z-h/2+.02,z+h/2-.02,mat('mat',color='#f2eee6',rough=.9))
    for (ax,az,aw,ah,c) in art: box(x+ax-aw/2,x+ax+aw/2,y-.036,y-.02,z+az-ah/2,z+az+ah/2,mat('art',color=c,rough=.9),r=0)
W,H,BY=3.3,2.85,1.7
ROOM={'sunlit':{},'moss':{},'loft':{}}
def room(kind,dress=True):
    bpy.context.scene.view_settings.exposure=.75
    white=mat('white',color='#f4efe6',rough=.85)
    if kind=='sunlit':
        wall=mat('wall','white_plaster_02',.5,tint='#e9e0d1',rough=.95,bump=.25,lo=.9); fl=mat('fl','herringbone_parquet',.42,tint='#b8946a',lo=.5,rough=.42,bump=.4)
        box(-W,W,BY,BY+.15,0,H,wall); box(W,W+.15,-7,BY,0,H,wall); wall_open('x',-W,-7,BY,H,-3.0,.7,.0,2.5,wall,out=-1); window('x',-W-.06,-3.0,.7,0,2.5,white,3)
        cm=mat('curt','rough_linen',3,tint='#efe8da',rough=1); curtain(-W+.12,.45,1.25,.03,2.7,cm); curtain(-W+.12,-3.4,-2.8,.03,2.7,cm)
        env('garden.hdr',1.3); sunlamp((1,.62,-.62),5.5); area((.5,-5.2,2.5),(0,1,.8),3,230,(1,.95,.88))
        if dress:
            prop('potted_plant_01',(2.75,1.1,0),1.25,.4); k=mat('fr',color='#2b2724',rough=.5); 
            frame(-.48,1.72,.6,.8,BY,[(0,-.08,.26,.36,'#a98a63'),(.02,.2,.16,.1,'#4b5540')],k); frame(.36,1.72,.6,.8,BY,[(-.04,.1,.3,.2,'#4b5540'),(.05,-.14,.2,.24,'#cdb892')],k)
    elif kind=='moss':
        wall=mat('wall','white_plaster_02',.5,tint='#66705a',rough=.92,bump=.2,lo=.9); fl=mat('fl','plank_flooring_04',.45,tint='#bd9a72',lo=.4,rough=.42,bump=.4); wm=mat('tr',color='#66705a',rough=.7)
        box(-W,W,BY,BY+.15,0,H,wall); box(-W-.15,-W,-7,BY,0,H,wall); wall_open('x',W,-7,BY,H,-2.8,.6,.0,2.5,wall,out=1); window('x',W+.06,-2.8,.6,0,2.5,white,3)
        box(-W,W,BY-.02,BY,0,.14,wm); box(-W,W,BY-.025,BY,.92,.97,wm)
        for i in range(8):
            x=-W+.35+i*.84; 
            for (a,b,c,d) in ((x,x+.72,.2,.215),(x,x+.72,.85,.865),(x,x+.015,.2,.865),(x+.705,x+.72,.2,.865)): box(a,b,BY-.015,BY,c,d,wm)
        cm=mat('curt','rough_linen',3,tint='#d9ccb2',rough=1); curtain(W-.12,.4,1.2,.03,2.7,cm)
        env('garden.hdr',1.5); sunlamp((-1,.55,-.7),4.5); area((-.5,-5.2,2.5),(0,1,.8),3,300,(1,.95,.88))
        if dress:
            prop('potted_plant_01',(-2.75,1.15,0),1); k=mat('fr',color='#b08d57',rough=.35); frame(0,1.78,.95,1.2,BY,[(0,-.15,.5,.5,'#8a6a4a'),(.1,.22,.34,.2,'#c9b48f'),(-.18,.24,.1,.3,'#39412f')],k)
    else:
        wall=mat('wall','concrete_wall_008',.4,tint='#cfcac1',rough=.88,bump=.3,lo=.82); fl=mat('fl','laminate_floor_02',.45); dk=mat('dk',color='#262524',rough=.5)
        wall_open('y',BY,-W,W,H,-2.3,1.2,.45,2.45,wall,out=1); window('y',BY+.08,-2.3,1.2,.45,2.45,dk,4); box(-W-.15,-W,-7,BY,0,H,wall); box(W,W+.15,-7,BY,0,H,wall)
        env('garden.hdr',1.1); sunlamp((.55,-1,-.75),3); area((0,-5.2,2.5),(0,1,.6),3,190,(1,.95,.9)); area((-2.8,-1.5,2.3),(0,0,.3),1.5,30,(1,.9,.8))
        if dress: prop('potted_plant_01',(2.75,1.1,0),1.15)
    box(-W-.2,W+.2,-9,BY+.2,-.1,0,fl); box(-W-.2,W+.2,-7,BY+.2,H,H+.1,white)
    if kind!='moss': 
        box(-W,W,BY-.02,BY,0,.09,white if kind!='loft' else mat('sk',color='#8d8a84',rough=.8))
def roomcam(): return cam((0,-4.9,1.4),None,28,(0,-.055))
def place(id,x,y,deg,z=0,color=None):
    R=product(id,color); R.location=(x,y,z); R.rotation_euler=(0,0,math.radians(deg)); return R
def furnish():
    rug(-1.9,1.9,-1.35,.9,'#d8cdba'); place('sofa',-.35,.55,0,color='moss')
    pillow('#d8cbb6',(-1.0,.95,.66),(-.35,.1,.1),None); pillow('#b5885a',(-1.05,.80,.64),(-.45,-.1,.5),None,.4,4)
    place('modern_coffee_table_01',-.55,-.75,0); place('mid_century_lounge_chair',1.85,-.45,-58); place('side_table_01',2.0,.75,0)
    prop('ceramic_vase_03',(2.0,.75,.55),1); prop('wooden_bowl_01',(-.35,-.75,.39),1)
BASE={'modern_coffee_table_01':90,'wooden_display_shelves_01':-90}
def leather(R,hexc):
    for o in kids(R):
        if o.type!='MESH': continue
        for m in o.data.materials:
            if 'pillow' not in m.name: continue
            n=m.node_tree.nodes; l=m.node_tree.links; b=next(q for q in n if q.type=='BSDF_PRINCIPLED'); src=b.inputs['Base Color'].links[0].from_socket
            bw=n.new('ShaderNodeRGBToBW'); r=n.new('ShaderNodeValToRGB'); c=srgb(hexc); l.new(src,bw.inputs[0]); l.new(bw.outputs[0],r.inputs[0])
            r.color_ramp.elements[0].color=tuple(q*.3 for q in c[:3])+(1,); r.color_ramp.elements[0].position=0
            r.color_ramp.elements[1].color=tuple(min(1,q*1.15) for q in c[:3])+(1,); r.color_ramp.elements[1].position=.04
            l.new(r.outputs[0],b.inputs['Base Color'])
def product(id,color=None):
    if id=='sofa': return sofa(color or 'oat')
    if id=='dining': return dining()
    I=imp(id)
    if color=='cognac': leather(I,'#96552c')
    R=empty(id+'_p'); I.parent=R; I.rotation_euler=(0,0,math.radians(BASE.get(id,0))); return R
def cyc(color='#e8e0d3'):
    pts=[(-8,0)]+[(3+2*math.sin(a),2-2*math.cos(a)) for a in [i/16*math.pi/2 for i in range(17)]]+[(5,9)]
    vs=[];fs=[]
    for i,(y,z) in enumerate(pts):
        vs+=[(-14,y,z),(14,y,z)]
        if i: k=2*i; fs.append((k-2,k-1,k+1,k))
    me=bpy.data.meshes.new('cyc'); me.from_pydata(vs,[],fs)
    for q in me.polygons: q.use_smooth=True
    link(bpy.data.objects.new('cyc',me),None,mat('cyc',color=color,rough=.95))
def studio():
    env('studio.hdr',.55); area((-3,-3,4),(0,0,.4),3,330,(1,.97,.93)); area((3.5,-2.5,2.6),(0,0,.4),2.5,80)
ITEMS=[('sofa','oat'),('sofa','moss'),('sofa','charcoal'),('dining',None),('modern_coffee_table_01',None),('modern_arm_chair_01','black'),('modern_arm_chair_01','cognac'),('mid_century_lounge_chair',None),('wooden_display_shelves_01',None),('modern_wooden_cabinet',None),('side_table_01',None)]