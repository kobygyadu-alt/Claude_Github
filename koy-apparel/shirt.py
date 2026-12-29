"""KOY Apparel: renders the twelve-button shirt.  python shirt.py out.png H pct samples
Needs `pip install bpy pillow` (Python 3.13). 1 unit = 100 px of a 1080-wide flyer; y runs down."""
import bpy, sys, math, os, tempfile
import numpy as np
from PIL import Image
OUT=os.path.abspath(sys.argv[1]); H=float(sys.argv[2]); PCT=int(sys.argv[3]); SPP=int(sys.argv[4])
W=10.8; CX=8.2; T=1.8 if H>16 else 0; Y1=1.5+T; YN=H-.85-T*.9; rng=np.random.default_rng(7)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
BY=[Y1+(YN-Y1)*i/11 for i in range(12)]

def ridge(x,y,x0,y0,ang,w,l,a):
    c,s=math.cos(ang),math.sin(ang); u=(x-x0)*c+(y-y0)*s; v=-(x-x0)*s+(y-y0)*c
    v=v+.12*np.sin(u*.9+x0)
    return a*np.exp(-(v/w)**2-(u/l)**2)
def fold(x,y):
    z=.10*np.sin(x*.55+y*.22+.6)+.05*np.sin(x*.9-y*.5+2)
    for a in [(5.6,4.6+T,2.15,.34,2.6,.27),(4.2,3.6+T,2.45,.42,2.4,.21),(1.2,H*.62,1.25,.5,3.2,.25),
              (3.6,H-1.6,1.0,.45,2.8,.27),(6.2,H-2.6,1.3,.32,2.4,.24),(10.2,H*.45,1.35,.3,2.6,.18),
              (9.9,H-2.,1.8,.3,2.2,.16),(.3,3.4+T,1.9,.5,2.5,.14),(6.6,H*.52,1.45,.3,1.9,.10)]:
        z=z+ridge(x,y,*a)
    for by in BY[1:]:                      # cloth pulls in slightly at every button
        z=z-.05*np.exp(-((x-CX)/1.0)**2-((y-by)/.28)**2)
    return z

def mesh(name,v,f,mat,uv=None,smooth=True):
    v=np.asarray(v,float).copy(); v[:,1]*=-1
    m=bpy.data.meshes.new(name); m.from_pydata(v.tolist(),[],[tuple(map(int,q)) for q in f]); m.update()
    if uv is not None:
        l=m.uv_layers.new(); idx=np.empty(len(m.loops),int); m.loops.foreach_get('vertex_index',idx)
        l.data.foreach_set('uv',np.asarray(uv)[idx].ravel())
    if smooth: m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
    m.materials.append(mat); o=bpy.data.objects.new(name,m); sc.collection.objects.link(o); return o
def grid_faces(n,m):
    i=np.arange((n-1)*(m-1)); r,c=i//(m-1),i%(m-1); a=r*m+c
    return np.stack([a,a+m,a+m+1,a+1],1)
def segd(x,y,a,b):
    ax,ay=a;bx,by=b; L=math.hypot(bx-ax,by-ay); t=np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/L**2,0,1)
    return np.hypot(x-ax-t*(bx-ax),y-ay-t*(by-ay))

# ---------- cloth: oxford weave, blue warp and white weft
def weave():
    n=2048; per=8; yy,xx=np.mgrid[:n,:n]
    i,j=xx//per,yy//per; over=(i+j)%2==0
    fx=(xx%per+.5)/per-.5; fy=(yy%per+.5)/per-.5
    k=n//per; tw=rng.normal(0,1,(k,1))*.5; tf=rng.normal(0,1,(1,k))*.5
    h=np.where(over,np.cos(fx*3.0)*(.75+.25*np.cos(fy*3)),np.cos(fy*3.0)*(.75+.25*np.cos(fx*3)))
    blue=np.array([.10,.25,.60]); pale=np.array([.40,.55,.82])
    jit=(np.where(over,tf[0][i],tw[:,0][j])*.11+rng.normal(0,.05,(k,k))[j,i])
    col=np.where(over[...,None],blue,pale)*(1+jit)[...,None]*(.80+.20*h)[...,None]
    col=np.where(col<.0031308,col*12.92,1.055*np.clip(col,1e-6,1)**(1/2.4)-.055)
    d=tempfile.mkdtemp(); p,q=d+'/c.png',d+'/h.png'
    Image.fromarray((np.clip(col,0,1)*255).astype('uint8')).save(p); Image.fromarray((np.clip(h,0,1)*255).astype('uint8')).save(q)
    return p,q
def principled(name,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m,b
cp,hp=weave()
cloth,b=principled('cloth',Roughness=.88); nt=cloth.node_tree; L=nt.links
b.inputs['Sheen Weight'].default_value=.25
t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(cp); L.new(t.outputs[0],b.inputs['Base Color'])
t2=nt.nodes.new('ShaderNodeTexImage'); t2.image=bpy.data.images.load(hp); t2.image.colorspace_settings.name='Non-Color'
bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.45; bu.inputs['Distance'].default_value=.02
L.new(t2.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
thread,_=principled('thread',Base_Color=(.62,.72,.88,1),Roughness=.6)
holethread,_=principled('hthread',Base_Color=(.22,.38,.72,1),Roughness=.7)
pearl,_=principled('pearl',Base_Color=(.86,.84,.79,1),Roughness=.16,Coat_Weight=.6)
gold,_=principled('gold',Base_Color=(.95,.55,.12,1),Roughness=.17,Metallic=1.)
goldthread,_=principled('gthread',Base_Color=(.75,.40,.06,1),Roughness=.5)
UV=5.4

# ---------- panels
x,y=np.meshgrid(np.linspace(-1.5,12.3,560),np.linspace(-1.5,H+1.5,int(40*(H+3))),indexing='ij'); x,y=x.ravel(),y.ravel()
mesh('body',np.stack([x,y,fold(x,y)],1),grid_faces(560,int(40*(H+3))),cloth,np.stack([x,y],1)/UV)

def stitches(a,b,zf,step=.115,ln=.036,off=0):
    (ax,ay),(bx,by)=a,b; L_=math.hypot(bx-ax,by-ay); n=int(L_/step); ux,uy=(bx-ax)/L_,(by-ay)/L_
    th=np.linspace(0,math.pi,7); ph=np.linspace(0,2*math.pi,9)[:-1]; T,P=np.meshgrid(th,ph,indexing='ij')
    A=np.cos(T).ravel()*ln; B=(np.sin(T)*np.cos(P)).ravel()*.0145; C=(np.sin(T)*np.sin(P)).ravel()*.0145
    F=[(r*8+c,(r+1)*8+c,(r+1)*8+(c+1)%8,r*8+(c+1)%8) for r in range(6) for c in range(8)]; F=np.array(F)
    V,G=[],[]
    for i in range(n):
        s=(i+.5)*step; px,py=ax+ux*s,ay+uy*s
        X=px+ux*A-uy*B; Y=py+uy*A+ux*B
        V.append(np.stack([X,Y,zf(X,Y)+C+.004],1)); G.append(F+i*len(A))
    mesh('st',np.concatenate(V),np.concatenate(G),thread)

def lift(d,h,r,s,along):
    q=np.clip(d/r,0,1); z=h*np.sqrt(np.clip(1-(1-q)**2,0,1))
    return z-.022*np.exp(-((d-s)/.045)**2)+.010*np.sin(along*13+3*np.sin(along*2.3))*np.exp(-((d-s*.6)/.13)**2)
def ease(n,k=.16):  # crowd grid lines near both edges
    t=np.linspace(0,1,n); return t-k*np.sin(2*math.pi*t)/1.02

# front placket
HW=.80; S=.17
def zp(x,y): return fold(x,y)+lift(np.minimum(x-(CX-HW),(CX+HW)-x),.075,.055,S,y)
gx=CX-HW+2*HW*ease(110); gy=np.linspace(1.7+T,H+1.4,int(45*H)); x,y=[q.ravel() for q in np.meshgrid(gx,gy,indexing='ij')]
z=zp(x,y); z[(x<=gx[0]+1e-6)|(x>=gx[-1]-1e-6)]-=.05
mesh('placket',np.stack([x,y,z],1),grid_faces(len(gx),len(gy)),cloth,np.stack([x+.31,y+.17],1)/UV)
for sx in (-1,1): stitches((CX+sx*(HW-S),1.7+T),(CX+sx*(HW-S),H+1),zp)

# collar stand
yb=lambda x:2.06+T-.045*(x-CX)**2
def zs(x,y): return fold(CX,Y1)*.5+fold(x,y)*.5+.12+lift(yb(x)-y,.075,.055,.15,x)
u,v=[q.ravel() for q in np.meshgrid(np.linspace(-3.4,3.4,300),ease(90),indexing='ij')]
x=CX+u; y=-1+(yb(x)+1)*v; z=zs(x,y); z[v>=.9999]-=.2
mesh('stand',np.stack([x,y,z],1),grid_faces(300,90),cloth,np.stack([x*.98+y*.2,y*.98-x*.2],1)/UV)
xs=np.linspace(CX-2.9,CX+2.9,30)
for a,c in zip(xs[:-1],xs[1:]): stitches((a,yb(a)-.15),(c,yb(c)-.15),zs)

# collar leaves (cutaway)
for sg in (-1,1):
    A=(CX+sg*.10,-.55); B=(CX+sg*2.75,2.42+T); C=(CX+sg*6.9,-1.2+T); D=(CX+sg*3,-3)
    def zl(x,y,A=A,B=B,C=C):
        d1=segd(x,y,A,B); d2=segd(x,y,B,C); k=8
        d=np.minimum(d1,d2); al=np.where(d1<d2,y*1.3,x)
        return .34+.10*fold(x,y)+.16*np.exp(-(d2/1.3)**2)*0+.10*np.exp(-(d1/.9)**2)+lift(d,.10,.075,.20,al)
    p,q=[k.ravel() for k in np.meshgrid(ease(230),ease(230),indexing='ij')]
    P=lambda i:(1-p)*(1-q)*A[i]+p*(1-q)*B[i]+p*q*C[i]+(1-p)*q*D[i]
    x,y=P(0),P(1); z=zl(x,y); z[(q<=1e-6)|(p>=1-1e-6)]-=.11
    a=sg*.72; mesh('leaf',np.stack([x,y,z],1),grid_faces(230,230),cloth,np.stack([x*math.cos(a)+y*math.sin(a),-x*math.sin(a)+y*math.cos(a)],1)/UV)
    # stitch line, inset from the two free edges
    def inset(a,b,s,ref):
        L_=math.hypot(b[0]-a[0],b[1]-a[1]); nx,ny=-(b[1]-a[1])/L_,(b[0]-a[0])/L_
        if (ref[0]-a[0])*nx+(ref[1]-a[1])*ny<0: nx,ny=-nx,-ny
        return (a[0]+nx*s,a[1]+ny*s),(b[0]+nx*s,b[1]+ny*s)
    a1,b1=inset(A,B,.20,C); b2,c2=inset(B,C,.20,A)
    d1=(b1[0]-a1[0],b1[1]-a1[1]); d2=(c2[0]-b2[0],c2[1]-b2[1]); den=d1[0]*d2[1]-d1[1]*d2[0]
    tt=((b2[0]-a1[0])*d2[1]-(b2[1]-a1[1])*d2[0])/den; I=(a1[0]+tt*d1[0],a1[1]+tt*d1[1])
    stitches(I,a1,zl); stitches(I,c2,zl)

# ---------- buttons
def button(cx,cy,z0,R,mat,tmat,rot):
    prof=[(0,.050),(.30,.050),(.50,.052),(.62,.064),(.72,.088),(.82,.098),(.91,.092),(.975,.070),(1,.040),(.97,.012),(.85,0),(0,0)]
    n=96; V=[(0,0,prof[0][1]*R/.31)]; F=[]
    for r,h in prof[1:-1]:
        V+=[(R*r*math.cos(2*math.pi*k/n),R*r*math.sin(2*math.pi*k/n),h*R/.31) for k in range(n)]
    V.append((0,0,0)); m=len(prof)-2
    for k in range(n):
        k2=(k+1)%n; F.append((0,1+k,1+k2))
        for j in range(m-1): a=1+j*n; F.append((a+k,a+n+k,a+n+k2,a+k2))
        F.append((len(V)-1,1+(m-1)*n+k2,1+(m-1)*n+k))
    me=bpy.data.meshes.new('b'); me.from_pydata(V,[],F); me.materials.append(mat)
    for pl in me.polygons: pl.use_smooth=True
    o=bpy.data.objects.new('b',me); sc.collection.objects.link(o); o.location=(cx,-cy,z0); o.rotation_euler=(rng.normal(0,.03),rng.normal(0,.03),rot)
    hs=[]
    for a in range(4):
        t=math.pi/4+a*math.pi/2; bpy.ops.mesh.primitive_cylinder_add(vertices=28,radius=R*.105,depth=1); h=bpy.context.object
        h.parent=o; h.location=(R*.25*math.cos(t),R*.25*math.sin(t),0); h.hide_render=True; hs.append(h)
        mo=o.modifiers.new('h','BOOLEAN'); mo.object=h; mo.operation='DIFFERENCE'; mo.solver='EXACT'
    e=o.modifiers.new('e','EDGE_SPLIT'); e.split_angle=math.radians(50)
    for sx in (-1,1):                                  # thread, two passes
        for dx in (-.028,0,.028):
            cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0145*R/.31; cu.bevel_resolution=3
            s=cu.splines.new('NURBS'); q=R*.25*.7071; pts=[(-q,.0),(-q*.95,.062),(-q*.4,.078),(q*.4,.078),(q*.95,.062),(q,.0)]
            s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=3
            for p_,(yy,zz) in zip(s.points,pts): p_.co=(sx*q+dx*R/.31*.75,yy,zz*R/.31,1)
            cu.materials.append(tmat); co=bpy.data.objects.new('t',cu); sc.collection.objects.link(co); co.parent=o
def buttonhole(cx,cy,zf,horizontal):
    V,G=[],[]; bpy.ops.mesh.primitive_uv_sphere_add(segments=8,ring_count=6); s=bpy.context.object; m=s.data
    T=np.array([v.co for v in m.vertices]); F=[tuple(p.vertices) for p in m.polygons]; n=0
    for i in np.arange(-.385,.386,.024):
        for sd in (-1,1):
            a,b=T[:,0]*.013+i, T[:,1]*.034+sd*.030
            X,Y=(cx+a,cy+b) if horizontal else (cx+b,cy+a)
            V.append(np.stack([X,Y,zf(np.full_like(X,cx),Y)+T[:,2]*.018+.008],1)); G+=[tuple(k+n for k in f) for f in F]; n+=len(T)
    bpy.data.objects.remove(s)
    mesh('bh',np.concatenate(V),G,holethread)
for i,by in enumerate(BY):
    zf=zs if i==0 else zp
    buttonhole(CX,by,zf,i==0)
    R=.36 if i==0 else .315
    button(CX,by,float(zf(np.array([CX]),np.array([by]))[0])+.035,R,gold if i==0 else pearl,goldthread if i==0 else thread,rng.normal(0,.25))

# ---------- light and camera
def area(loc,tgt,size,e,col):
    l=bpy.data.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('a',l); sc.collection.objects.link(o)
    o.location=loc; from mathutils import Vector
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
sun=bpy.data.lights.new('s','SUN'); sun.energy=3.3; sun.angle=math.radians(5); sun.color=(1,.955,.89)
so=bpy.data.objects.new('s',sun); sc.collection.objects.link(so); so.rotation_euler=(math.radians(-38),math.radians(-46),0)
area((13,-H*.6,9),(6,-H/2,0),8,260,(.8,.88,1))
area((2,3,9),(8,-3,0),4,160,(1,1,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.84,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=max(W,H); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); co.location=(W/2,-H/2,20); sc.camera=co
r=sc.render; r.engine='CYCLES'; r.resolution_x=2160; r.resolution_y=int(H*200); r.resolution_percentage=PCT; r.filepath=OUT
sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5
sc.view_settings.view_transform='Standard'; r.image_settings.file_format='PNG'
bpy.ops.render.render(write_still=True)
