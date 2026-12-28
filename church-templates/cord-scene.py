"""Models a gold three-strand braided cord (Ecclesiastes 4:12) lying on the page: the Prayer Meeting sister of the ribbon.
Setup: pip install bpy.  Usage: python cord-scene.py out.png HEIGHT_IN_DESIGN_PX SCALE SAMPLES [shadow]
Renders the strip x = 820..1080 of the page. Run once plain and once with 'shadow'; then: python cord-scene.py join plain.png shadow.png out.webp"""
import sys, math, random
if sys.argv[1]=='join':
    import numpy as np; from PIL import Image
    a=Image.open(sys.argv[2]).convert('RGBA'); b=Image.open(sys.argv[3]).convert('RGBA').resize(a.size,Image.LANCZOS); k=a.width/260
    sh=np.asarray(b)[...,3].astype(float)*.40; sh[:, :int(16*k)]*=np.linspace(0,1,int(16*k)); sh=np.where(sh<4,0,sh)
    s=np.zeros((*sh.shape,4),np.uint8); s[...,:3]=(52,44,34); s[...,3]=sh
    pg=Image.new('RGBA',(round(1080*k),a.height)); pg.paste(Image.alpha_composite(Image.fromarray(s),a),(round(838*k),0)); pg.save(sys.argv[4],quality=90,alpha_quality=95); sys.exit()
import bpy
out,PH,K,smp=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); shadow='shadow' in sys.argv; W,H=round(260*K),round(PH*K)
X0,X1=820,1080   # design px strip rendered
U=(X1-X0)/100; V=PH/100
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
sc.render.engine='CYCLES'; sc.cycles.samples=smp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.render.threads_mode='AUTO'
sc.render.resolution_x,sc.render.resolution_y=W,H; sc.view_settings.view_transform='Standard'; sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
lin=lambda h: tuple((lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4)(int(h[i:i+2],16)/255) for i in(1,3,5))+(1,)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=lin('#f3efe6'); bg.inputs[1].default_value=.5
def mat(name,a,b_,rough=.62):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=9; n.inputs['Detail'].default_value=8; L.new(tc.outputs['Object'],n.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=lin(a); r.color_ramp.elements[1].color=lin(b_); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7
    L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=.5
    f=N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=60; f.inputs['Detail'].default_value=6; L.new(tc.outputs['Object'],f.inputs['Vector'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.02; L.new(f.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
gold=[mat('g0','#e0a01c','#fcc443'),mat('g1','#d3920f','#f0b02a'),mat('g2','#e6aa2a','#ffcf58')]; wrapm=mat('w','#c98a12','#eaac2c')
top,end=V+.5,V*.165+1.3
cxd=(967-X0)/100     # same axis as the sister's ribbon
drift=lambda y:.05*math.sin(y*.55+.6)
A,B,P=.36,.215,2.9   # braid half width, depth, period
R=.235               # strand radius
def strand(k,y):     # flat three-strand plait (Lissajous): x = A sin t, z = B sin 2t
    t=2*math.pi*y/P+k*2*math.pi/3
    e=min(1,max(0,(y-end)/.55)); e=e*e*(3-2*e); s=.36+.64*e   # gathers into the tied end
    return (cxd+drift(y)+A*math.sin(t)*s, y, .62+B*math.sin(2*t)*s)
def sub(a,b):return tuple(p-q for p,q in zip(a,b))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def nrm(a):
    l=math.sqrt(sum(p*p for p in a)) or 1; return tuple(p/l for p in a)
def curves(name,paths,rad,m):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=2; cu.use_fill_caps=True
    for pts in paths:
        s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
        for q,p in zip(s.points,pts):
            q.co=(*p[:3],1); q.radius=p[3] if len(p)>3 else 1
        s.use_smooth=True
    cu.materials.append(m); o=bpy.data.objects.new(name,cu); sc.collection.objects.link(o)
random.seed(4)
NY,n=int(1500*V/13.5),9     # each strand is a twisted rope of n yarns; yarns themselves are made of fine threads
for k in range(3):
    c=[strand(k,end+(top-end)*i/NY) for i in range(NY+1)]
    L=[0]
    for i in range(NY): L.append(L[-1]+math.dist(c[i],c[i+1]))
    fr=[]; ref=(0,0,1)
    for i in range(NY+1):
        t=nrm(sub(c[min(i+1,NY)],c[max(i-1,0)])); s=nrm(cross(t,ref)); u=cross(s,t); ref=u; fr.append((s,u))
    big=[]
    for j in range(n):
        for h in range(7):                     # 7 fine threads per yarn
            pts=[]
            for i in range(NY+1):
                a=2*math.pi*(j/n+L[i]/1.25); b=2*math.pi*(h/6-L[i]/.42); rr=R*.74; ry=.052 if h<6 else 0
                s,u=fr[i]; q=min(1,.62+.38*min(1,(c[i][1]-end)/.5))
                ca,sa=math.cos(a),math.sin(a)
                ox=ca*(rr+ry*math.cos(b))*q; oy=sa*(rr+ry*math.cos(b))*q
                tx=ry*math.sin(b)*q
                ox+=-sa*tx; oy+=ca*tx
                pts.append((c[i][0]+s[0]*ox+u[0]*oy,c[i][1]+s[1]*ox+u[1]*oy,c[i][2]+s[2]*ox+u[2]*oy,q))
            big.append(pts)
    curves(f's{k}',big,.030,gold[k])
    hairs=[]                                   # stray fibres, so it reads as spun thread and not plastic
    for _ in range(420):
        g=random.choice(big); i=random.randrange(5,NY-20); p=g[i]; q=g[i+9]; o=nrm(sub(p,c[i])); l=random.uniform(.03,.075)
        hairs.append([(*p[:3],1),(*[(p[a]+q[a])/2+o[a]*l*.7 for a in range(3)],.8),(*[q[a]+o[a]*l for a in range(3)],.4)])
    curves(f'h{k}',hairs,.0042,gold[k])
    curves(f'core{k}',[[(*p,1) for p in c]],R*.62,wrapm)
# binding: neat turns of thread round the end
xe=cxd+drift(end)
turns=11; pts=[]
for i in range(turns*48+1):
    a=2*math.pi*i/48; y=end+.42-i/(turns*48)*.52
    pts.append((xe+.335*math.cos(a),y,.62+.30*math.sin(a),1))
curves('bind',[pts],.030,wrapm)
curves('bindcore',[[(xe,end+.44,.62,1),(xe,end-.12,.62,1)]],.29,wrapm)
# tassel: loose threads falling from the binding, resting on the paper
T=[]
for i in range(520):
    r=math.sqrt(random.random()); a=random.random()*2*math.pi; dx,dz=r*math.cos(a),r*math.sin(a)
    ln=1.22+random.uniform(-.05,.05)-.05*abs(dx); ph=random.uniform(0,6.3); p=[]
    for q in range(15):
        t=q/14; fl=.25+.15*math.sin(min(1,t*1.6)*math.pi/2)
        x=xe+dx*fl+.05*t*t*dx+.012*math.sin(ph+t*5)*t+.03*t*t; z=max(.05,.62-.30*t+dz*(.24+.02*t)+.012*math.cos(ph+t*4)*t)
        p.append((x,end-.08-ln*t,z,1))
    T.append(p)
for g in range(3): curves(f't{g}',T[g::3],.0135,gold[g])
def lamp(kind,e,col,rot,size):
    l=bpy.data.lights.new('l',kind); l.energy=e; l.color=lin(col)[:3]; l.angle=size; o=bpy.data.objects.new('l',l); sc.collection.objects.link(o); o.rotation_euler=rot
lamp('SUN',3.3,'#fff6e6',(math.radians(-34),math.radians(38),0),math.radians(12))
# shadow on paper: caught separately with a shadow catcher
if shadow: bpy.ops.mesh.primitive_plane_add(size=60,location=(0,0,0)); bpy.context.object.is_shadow_catcher=True
c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=V; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=(U/2,V/2,20); sc.camera=o
import os; sc.render.filepath=os.path.abspath(out); bpy.ops.render.render(write_still=True)
