import numpy as np
from PIL import Image
from scipy import ndimage as nd
rng=np.random.default_rng(4); R='/home/user/Claude_Github/koy-rebrand/img/'
def noise(h,w,s,a=1.):
    n=nd.gaussian_filter(rng.standard_normal((h,w)).astype('f4'),s,mode='wrap'); return n/n.std()*a
def light(H,amb=.35,d=(-.55,-.62,.56),k=1.):
    gy,gx=np.gradient(H); nz=1/np.sqrt(1+(k*gx)**2+(k*gy)**2); L=(-k*gx*d[0]*1-k*gy*d[1]+d[2])*nz   # normal=(-gx,-gy,1)
    return amb+(1-amb)*np.clip(L,0,None)/d[2]
def herring(X,Y,col=58,per=9.):
    c=np.floor(X/col); sgn=np.where(c%2==0,1,-1); u=X-c*col
    ph=(Y+sgn*(u-col/2)*1.15)/per
    line=.5+.5*np.sin(2*np.pi*ph)
    yarn=.5+.5*np.sin(2*np.pi*(X/3.1))          # warp ends
    edge=np.clip(np.minimum(u,col-u)/3,0,1)
    return line,yarn,edge
def flannel(h,w,dark,lightc,folds,scale=1.,wool=1.):
    Y,X=np.mgrid[0:h,0:w].astype('f4')
    H=folds; wx=noise(h,w,22,1.6)+nd.sobel(H,1)*.35; wy=noise(h,w,26,1.8)+nd.sobel(H,0)*.35
    l,y,e=herring((X+wx)/scale,(Y+wy)/scale)
    fz=noise(h,w,.8,.5)+noise(h,w,2.2,.5)
    v=np.clip(.16+.62*l**1.3*(.72+.28*y)*(.6+.4*e)+.12*fz*wool+noise(h,w,60,.05),0,1)
    img=np.array(dark)*(1-v[...,None])+np.array(lightc)*v[...,None]
    micro=nd.gaussian_filter(l*1.1+fz*.5,.7)
    return img*light(H+micro*.55)[...,None]
def mask(n,w): 
    m=Image.open(f'm_{n}.png').convert('L'); return np.array(m.resize((w,round(w*m.height/m.width)),Image.LANCZOS)).astype('f4')/255
def paste(h,w,m,cx,cy):
    o=np.zeros((h,w),'f4'); y=int(cy-m.shape[0]/2);x=int(cx-m.shape[1]/2); o[y:y+m.shape[0],x:x+m.shape[1]]=m; return o
def rrect(h,w,cx,cy,rw,rh,r=6):
    Y,X=np.mgrid[0:h,0:w].astype('f4'); q=np.maximum(np.abs(X-cx)-rw/2+r,0);p=np.maximum(np.abs(Y-cy)-rh/2+r,0)
    return np.clip(r-np.hypot(q,p)+.5,0,1)
def over(a,b,m): return a*(1-m[...,None])+b*m[...,None]
def save(n,im,vig=.35,q=86,w=None):
    h,W=im.shape[:2];Y,X=np.mgrid[0:h,0:W]; v=1-vig*np.clip(((X/W-.45)**2*1.5+(Y/h-.42)**2*1.6),0,1)
    o=Image.fromarray((np.clip(im*v[...,None],0,1)**(1)*255).astype('u1'))
    if w:o=o.resize((w,round(h*w/W)),Image.LANCZOS)
    o.save(R+n,quality=q,optimize=True,progressive=True)
def ridge(X,Y,a,c,wid,amp,bend=0,bw=900):
    d=(X*np.cos(a)+Y*np.sin(a)-c)+bend*np.sin(Y/bw+X/1300); return amp*np.exp(-(d/wid)**2)
def warp(m,wx,wy,o=1):
    h,w=m.shape[:2];Y,X=np.mgrid[0:h,0:w]; return nd.map_coordinates(m,[Y+wy,X+wx],order=o,mode='nearest')
C=lambda s:[int(s[i:i+2],16)/255 for i in(0,2,4)]

def hero():
    h,w=1200,2400;Y,X=np.mgrid[0:h,0:w].astype('f4')
    F=ridge(X,Y,.5,2250,170,120,60)+ridge(X,Y,.42,430,150,95,50)+ridge(X,Y,.62,2640,120,80,40)+ridge(X,Y,.35,90,130,90,40)+noise(h,w,150,9)
    im=flannel(h,w,C('262322'),C('8b8783'),F,1.15)
    cx,cy,lw,lh=1200,600,940,392
    wx=14*np.sin(Y/260+.5)+noise(h,w,120,2); wy=9*np.sin(X/330)+noise(h,w,120,2)
    L=warp(rrect(h,w,cx,cy,lw,lh,4),wx,wy)
    sh=nd.gaussian_filter(L,13); sh=np.roll(sh,(15,13),(0,1)); im=im*(1-.62*sh*(1-L))[...,None]
    im=im*(1-.55*np.roll(nd.gaussian_filter(L,3),(4,3),(0,1))*(1-L))[...,None]
    M=paste(h,w,mask('word',640),cx,cy)
    # woven stepping: quantise by picks
    M=(nd.zoom(M[::3,::2],(3,2),order=0)[:h,:w]); M=warp(nd.gaussian_filter(M,.7),wx,wy)
    Xw,Yw=X+wx,Y+wy
    rib=.5+.5*np.sin(2*np.pi*Yw/4.2); tw=.5+.5*np.sin(2*np.pi*(Xw/5+Yw/8.4))
    base=np.array(C('e9e6e3'))*(.90+.07*rib+.04*tw+.012*noise(h,w,.8))[...,None]
    ink=np.array(C('241d1a'))*(.85+.35*rib+.25*tw)[...,None]
    lab=over(base,ink,M)
    Hl=F*.25+14*np.sin(Xw/300+.4)+M*1.1+rib*.35 -10*np.exp(-((np.abs(Xw-cx)-lw/2)/12)**2)
    lab=lab*light(Hl,.5)[...,None]
    im=over(im,lab,L)
    # corner stitches
    for sx in(-1,1):
        for sy in(-1,1):
            for j in range(4):
                x0=cx+sx*(lw/2-4)-wx[int(cy),int(cx+sx*lw/2)]; y0=cy+sy*(lh/2-20-j*13)
                u=(X-x0)*.96+(Y-y0)*.28*sx; v=-(X-x0)*.28*sx+(Y-y0)*.96
                s=np.clip(1.5-np.hypot(np.maximum(np.abs(u)-13,0),v)/2.2,0,1)
                shd=np.roll(s,(3,2),(0,1)); im=im*(1-.4*shd*(1-s))[...,None]
                im=over(im,np.array(C('5a1626'))*(1.25-.25*np.abs(v)[...,None]/2),s)
    save('label.jpg',im,.8)

def lining():
    h,w=1300,2400;Y,X=np.mgrid[0:h,0:w].astype('f4')
    F=np.zeros((h,w),'f4')
    for a,c,wd,am,b in((.34,1010,150,60,90),(.52,2080,210,90,80),(.44,2600,150,80,60),(.7,1500,260,40,120),(.25,2330,70,18,60)): F+=ridge(X,Y,a,c,wd,am,b,420)
    F+=noise(h,w,120,7)
    gy,gx=np.gradient(nd.gaussian_filter(F,3)); gx=gx+.0
    s=np.clip((gx*.8+gy*.45)*.9+.32,0,1.6)
    sat=np.array(C('3a0d19'))+ (s**1.7)[...,None]*np.array([.27,.065,.11]) + (np.clip(s-.75,0,1)**2)[...,None]*np.array([.34,.2,.23])
    sat*= (1+.02*noise(h,w,.7)+.025*np.sin(2*np.pi*(X*.5+Y)/3.4))[...,None]
    # embroidered word
    M=paste(h,w,mask('still',560),1420,640)
    th=.5+.5*np.sin(2*np.pi*(X*.35+Y)/3.6)
    thr=np.array(C('e9dcd6'))*(.62+.42*th)[...,None]*light(nd.gaussian_filter(M,2.5)*5,.5)[...,None]
    sh=np.roll(nd.gaussian_filter(M,2.5),(4,3),(0,1)); sat=sat*(1-.55*sh*(1-M))[...,None]
    im=over(sat,thr,M)
    # facing: turned-back cloth with an edge curve
    edge=560+150*np.sin(Y/900+.3)+ -.16*Y+60
    c=np.clip(edge-X+.5,0,1); d=np.clip((edge-X),0,None)
    Ff=34*(1-np.exp(-d/26))+ridge(X,Y,.25,300,120,60,40)+noise(h,w,140,7)
    fl=flannel(h,w,C('262322'),C('8b8783'),Ff,1.15)
    st=np.zeros((h,w),'f4')  # pick stitching along edge
    for y in range(20,h,44):
        x0=edge[y,0]-34; st=np.maximum(st,np.clip(2.4-np.hypot((X-x0),np.maximum(np.abs(Y-y)-5,0)),0,1))
    fl=fl*(1-.55*st)[...,None]
    sh=nd.gaussian_filter(c,26); sh=np.roll(sh,26,1); sh[:, :26]=1; im=im*(1-.75*np.clip(sh,0,1)*(1-c))[...,None]
    im=over(im,fl,c); save('lining.jpg',im,.5)

def emboss():
    h,w=1200,1200;Y,X=np.mgrid[0:h,0:w].astype('f4')
    M=paste(h,w,mask('k',300),600,600)
    H=nd.gaussian_filter(M,2.6)*9+nd.gaussian_filter(M,7)*5+noise(h,w,1.3,.07)+noise(h,w,5,.09)
    im=np.array(C('e3e0dd'))*light(H,.45,(-.25,-.79,.56))[...,None]
    # box lid edges
    L=rrect(h,w,600,600,980,980,5); bgc=np.array(C('5c5855'))*(1+.03*noise(h,w,1.2)+.02*noise(h,w,30))[...,None]
    sh=np.roll(nd.gaussian_filter(L,30),(38,34),(0,1)); bgc=bgc*(1-.65*sh)[...,None]
    inner=rrect(h,w,600,600,972,972,4); im=im*(1+.10*(L-inner)*((X+Y)<1200)-.22*(L-inner)*((X+Y)>=1200))[...,None]
    save('box.jpg',over(bgc,im,L),.35,w=1000)

def tag():
    h,w=1200,1200;Y,X=np.mgrid[0:h,0:w].astype('f4')
    F=ridge(X,Y,.5,1250,150,80,40)+ridge(X,Y,.4,260,140,70,40)+noise(h,w,140,8)
    im=flannel(h,w,C('262322'),C('8b8783'),F,1.15)
    a=np.deg2rad(-7); xr=(X-610)*np.cos(a)-(Y-640)*np.sin(a)+600; yr=(X-610)*np.sin(a)+(Y-640)*np.cos(a)+600
    T=rrect(h,w,600,600,430,760,5)
    hole=np.hypot(X-600,Y-280); T=T*np.clip(hole-15,0,1)
    M=paste(h,w,mask('k',150),600,620); Hh=-nd.gaussian_filter(M,1.6)*3+noise(h,w,1.2,.12)
    card=np.array(C('521222'))*(1+.02*noise(h,w,1))[...,None]*light(Hh,.5)[...,None]
    ring=np.clip(5-np.abs(hole-20),0,1); card=over(card,np.array(C('2a0a12'))*np.ones((h,w,1)),ring)
    foil=np.array(C('e6ded9'))*(.86+.2*np.clip((X+Y-900)/700,0,1))[...,None]
    card=over(card,foil,M)
    f=lambda m: nd.map_coordinates(m,[yr,xr],order=1,mode='constant')
    Tm=f(T); cd=np.stack([f(card[...,i]) for i in range(3)],-1)
    sh=np.roll(nd.gaussian_filter(Tm,16),(22,20),(0,1)); im=im*(1-.68*sh*(1-Tm))[...,None]
    im=over(im,cd,Tm)
    # cord from hole off the top
    hx,hy=648,322
    t=np.linspace(0,1,900)
    for k,(x1,x2,x3) in enumerate(((610,520,590),(690,770,640))):
        px=(1-t)**3*hx+3*(1-t)**2*t*x1+3*(1-t)*t**2*x2+t**3*x3; py=(1-t)**3*hy+3*(1-t)**2*t*220+3*(1-t)*t**2*110+t**3*-20
        m=np.ones((h,w),bool); ix=np.clip(px.round().astype(int),0,w-1);iy=np.clip(py.round().astype(int),0,h-1); m[iy,ix]=0
        D=nd.distance_transform_edt(m); c=np.clip(5-D,0,1); s=np.roll(nd.gaussian_filter(c,4),(9,8),(0,1)); im=im*(1-.5*np.clip(s,0,1)*(1-c))[...,None]
        im=over(im,np.array(C('d8d3cf'))*((1-.035*D**2*.9)*(.82+.18*np.sin((X+Y*1.7)/2.2)))[...,None],c)
    save('tag.jpg',im,.5,w=1000)
import sys
for n in sys.argv[1:]: globals()[n]()
