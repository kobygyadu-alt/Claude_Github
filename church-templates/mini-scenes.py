"""Renders the Small World miniature scenes.
Setup: pip install bpy. Usage: python mini-scenes.py door|group|days|boat out.png 1080 1350 24
The door scene also needs tex/L.png, a page of Scripture to print inside the Bible."""
import bpy,sys,math,os
from mathutils import Vector
scene,out,W,H,smp=sys.argv[-5],sys.argv[-4],int(sys.argv[-3]),int(sys.argv[-2]),int(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=smp; sc.cycles.use_denoising=True; sc.render.resolution_x=W; sc.render.resolution_y=H
sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.cycles.max_bounces=5
def lin(h): 
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return tuple(x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c)+(1,)
def mat(n,h,rough=.6,emit=0,metal=0,tex=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=lin(h); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=lin(h); b.inputs['Emission Strength'].default_value=emit
    if tex: t=m.node_tree.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(tex)); m.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
    return m
def world(h,s): w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes['Background']; n.inputs[0].default_value=lin(h); n.inputs[1].default_value=s
def box(loc,dim,m,bev=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=dim; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4
    return o
def mesh(v,f,m,smooth=False,uv=None):
    me=bpy.data.meshes.new('m'); me.from_pydata(v,[],f); me.materials.append(m); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o)
    if smooth: 
        for p in me.polygons: p.use_smooth=True
    if uv:
        l=me.uv_layers.new()
        for lp in me.loops: l.data[lp.index].uv=uv[lp.vertex_index]
    return o
def lathe(prof,loc,m,n=40):
    v=[(r*math.cos(2*math.pi*i/n)+loc[0],r*math.sin(2*math.pi*i/n)+loc[1],z+loc[2]) for r,z in prof for i in range(n)]
    f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]; return mesh(v,f,m,True)
def ball(loc,r,m): bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=loc,segments=40,ring_count=24); o=bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def rod(a,b,r,m):
    a,b=Vector(a),Vector(b); d=b-a; bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,location=(a+b)/2,rotation=d.to_track_quat('Z','Y').to_euler(),vertices=28); o=bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); ball(a,r,m); ball(b,r,m)
skin=mat('sk','#6b3f28',.55); hair=mat('h','#17110f',.8)
def person(x,y,z,cloth,s=1,bow=(0,0)):
    lathe([(0,0),(.17,0),(.185,.02),(.18,.25),(.15,.55),(.135,.72),(.09,.80),(.05,.83),(0,.83)] if s==1 else [(r*s,h*s) for r,h in [(0,0),(.17,0),(.185,.02),(.18,.25),(.15,.55),(.135,.72),(.09,.80),(.05,.83),(0,.83)]],(x,y,z),cloth)
    hx,hy=x+bow[0]*.07*s,y+bow[1]*.07*s; ball((hx,hy,z+.95*s),.135*s,skin); o=ball((hx-bow[0]*.02*s,hy-bow[1]*.02*s,z+.985*s),.137*s,hair)
def cam(loc,tgt,lens): c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.camera=o
def light(kind,loc,e,col,size=.1,tgt=None):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=lin(col)[:3]
    if kind=='SUN': l.angle=size
    elif kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.location=loc
    if tgt is not None: o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return l
def floor(h,r=.8,back=7):
    P=[(-40,0),(back,0)]+[(back+5*math.sin(q*math.pi/2/16),5-5*math.cos(q*math.pi/2/16)) for q in range(1,17)]+[(back+5,40)]
    v=[(x,y,z) for y,z in P for x in(-60,60)]; mesh(v,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(len(P)-1)],mat('fl',h,r),True)
if scene=='door':
    floor('#2F557F'); world('#9fc0e4',.55)
    w,h,t=2.6,3.75,.62
    lea=mat('lea','#10243a',.45); gold=mat('g','#e9ae2c',.3,0,1)
    box((0,t/2+.03,h/2+.05),(w,t,h),mat('pg','#efe6d2',.8),.01)
    mesh([(-w/2,-.004,.05),(w/2,-.004,.05),(w/2,-.004,h+.05),(-w/2,-.004,h+.05)],[(0,1,2,3)],mat('pt','#ffffff',.85,tex='tex/L.png'),uv=[(0,0),(1,0),(1,1),(0,1)])
    box((0,t+.09,h/2+.05),(w+.16,.09,h+.18),lea,.03); box((-w/2-.05,t/2+.03,h/2+.05),(.1,t+.2,h+.18),lea,.04)
    a=math.radians(118); cw=w+.12; c,s_=math.cos(a),math.sin(a); hx=-w/2-.05
    box((hx+cw/2*c,-.05-cw/2*s_,h/2+.05),(cw,.09,h+.18),lea,.03,(0,0,-a))
    # arched doorway of light
    dw,dh=.52,1.75; P=[(-dw,.05),(dw,.05),(dw,dh-.6)]+[(-dw+2*dw*math.cos(q*math.pi/3/14),dh-.6+2*dw*math.sin(q*math.pi/3/14)) for q in range(15)][1:]+[(dw-2*dw*math.cos(q*math.pi/3/14),dh-.6+2*dw*math.sin(q*math.pi/3/14)) for q in range(14)][::-1]
    mesh([(x,-.012,z) for x,z in P],[tuple(range(len(P)))],mat('door','#ffd98a',1,2.2))
    light('AREA',(0,-.12,.95),62,'#ffd58a',.95,(0,-4,-.6))
    person(.1,-2.3,0,mat('c1','#e9ae2c',.6),.62)
    light('SUN',(0,0,5),1.5,'#eaf2ff',.05,(2.6,3.2,0)); cam((1.5,-13.4,4.6),(-.55,0,3.05),50)
elif scene=='group':
    floor('#5d2d91',.75,40); world('#8a55c4',.42)
    P=[(-.62,.30,'#efe6f7',.92),(-.12,.62,'#e9ae2c',1),(.42,.40,'#b98ad9',.95),(.74,-.14,'#f7f0ff',.9),(-.86,-.26,'#8a57b8',.96),(-.24,-.34,'#d8c0ea',.62),(.22,-.62,'#e9ae2c',.86)]
    for i,(x,y,c,k) in enumerate(P): person(x,y,0,mat('c%d'%i,c,.6),k,(-x*.5,-y*.5))
    l=light('SPOT',(-1.6,2.2,9.5),7200,'#fff0d2',.12,(0,0,.2)); l.spot_size=math.radians(21); l.spot_blend=.35
    cam((0,-9.0,7.2),(0,1.05,.25),64)
elif scene=='days':
    floor('#2F557F'); world('#a9c8ea',.62)
    for i in range(6): box((-3.3+i*.98,0,.5),(.9,1.5,1.0),mat('s%d'%i,'#3b6797',.65),.03)
    x7=-3.3+6*.98+.42; H7=1.0; box((x7,0,.5),(1.75,1.5,1.0),mat('s7','#f0b62f',.6),.03)
    c=mat('sit','#ffffff',.6); y0=-.42
    lathe([(0,0),(.17,0),(.175,.1),(.15,.4),(.13,.55),(.08,.62),(0,.64)],(x7,y0,H7),c); ball((x7,y0-.04,H7+.77),.135,skin); ball((x7,y0-.01,H7+.80),.137,hair)
    tr=mat('tr','#10243a',.7)
    for d in(-.08,.08): rod((x7+d,y0-.02,H7+.08),(x7+d,y0-.40,H7+.08),.062,tr); rod((x7+d,y0-.40,H7+.08),(x7+d,y0-.43,H7-.34),.055,tr)
    light('SUN',(0,0,5),3.6,'#fff1d6',.035,(-3.4,2.6,-3.4)); cam((-1.8,-15.5,6.4),(.05,0,1.75),50)
elif scene=='boat':
    world('#3f6b9c',1.0)
    bpy.ops.mesh.primitive_plane_add(size=120); wt=mat('w','#1a3a5c',.035); bpy.context.object.data.materials.append(wt); n=wt.node_tree; b=n.nodes['Principled BSDF']
    tc=n.nodes.new('ShaderNodeTexCoord'); wv=n.nodes.new('ShaderNodeTexWave'); wv.wave_type='RINGS'; wv.rings_direction='Z'; wv.inputs['Scale'].default_value=.55; wv.inputs['Distortion'].default_value=.4
    bp=n.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.006; bp.inputs['Distance'].default_value=.25; n.links.new(tc.outputs['Object'],wv.inputs['Vector']); n.links.new(wv.outputs[0],bp.inputs['Height']); n.links.new(bp.outputs[0],b.inputs['Normal'])
    A,B,K1,K2,S1,S2,Pk=(-2,0,1.02),(2,0,1.02),(-1,0,-.06),(1,0,-.06),(0,-.72,.70),(0,.72,.70),(0,0,1.95)
    pw=mat('pw','#fbf8f0',.75); v=[A,B,K1,K2,S1,S2]; o=mesh(v,[(0,2,4),(2,3,4),(3,1,4),(0,5,2),(2,5,3),(3,5,1)],pw); o.modifiers.new('s','SOLIDIFY').thickness=.025
    o2=mesh([(-1.05,-.05,.42),(1.05,-.05,.42),(0,-.02,1.95),(-1.05,.10,.42),(1.05,.10,.42),(0,.03,1.95)],[(0,1,2),(4,3,5)],mat('pw2','#f3b93a',.7)); o2.modifiers.new('s','SOLIDIFY').thickness=.02
    for q in(o,o2): q.rotation_euler=(0,0,math.radians(24))
    for mx,my,mh,mw,mc in((-7.5,17,4.6,5.2,'#4f7fb2'),(-1.5,21,6.4,6.6,'#426f9f'),(6.8,18,5.2,5.6,'#5587bb')):
        ring=[(mx+mw*math.cos(q*math.pi/3.5+mx)*(1+.18*math.sin(q*2.3+mx)),my+2.2*math.sin(q*math.pi/3.5+mx),-.1) for q in range(7)]; mid=[(mx+(x-mx)*.52,my+(y-my)*.5,mh*(.44+.12*math.sin(k*1.9+mx))) for k,(x,y,z) in enumerate(ring)]
        mesh(ring+mid+[(mx+.3,my,mh)],[(k,(k+1)%7,7+(k+1)%7,7+k) for k in range(7)]+[(7+k,7+(k+1)%7,14) for k in range(7)],mat('mt%d'%int(mh*10),mc,.85))
    light('SUN',(0,0,5),3.2,'#fff0d0',.04,(3,3.4,-3.2)); cam((0,-12.5,2.7),(0,0,1.75),52)
sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
