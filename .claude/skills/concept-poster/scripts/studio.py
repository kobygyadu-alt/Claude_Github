#!/usr/bin/env python3
"""Picture tools for concept posters. Models download once to ~/.cache/concept-poster (about 1 GB for cutout).
  studio.py upscale in.jpg out.png [--width 4320]     restore detail and enlarge (about 30 s on 4 cores)
  studio.py cutout  in.jpg out.webp                   main subject on transparency, for type that passes behind it
  studio.py stitch  "Open" out.png --colour f6eede    satin-stitch lettering with thread and shadow
  studio.py steam   out.png [--seed 11]               soft rising steam
Needs: pip install onnxruntime onnx opencv-python-headless scipy pillow. Run one model at a time: cutout needs several GB of memory."""
import argparse,os,pickle,sys,urllib.request,zipfile
import cv2,numpy as np
from PIL import Image
CACHE=os.path.expanduser('~/.cache/concept-poster');FONT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../../church-templates/fonts/Archivo.ttf')
G='https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/'
def get(url):
    os.makedirs(CACHE,exist_ok=True);p=os.path.join(CACHE,url.split('/')[-1])
    if not os.path.exists(p): urllib.request.urlretrieve(url,p+'.part');os.replace(p+'.part',p)
    return p
def session(m):
    import onnxruntime as ort
    o=ort.SessionOptions();o.enable_cpu_mem_arena=False;return ort.InferenceSession(m,o)
def weights(p):
    z=zipfile.ZipFile(p);pk=[n for n in z.namelist() if n.endswith('data.pkl')][0];root=pk[:-8];T={'FloatStorage':np.float32,'HalfStorage':np.float16}
    class U(pickle.Unpickler):      # reads plain tensors only and refuses anything else
        def find_class(s,m,n):
            if n in T:return n
            if n=='_rebuild_tensor_v2':return lambda st,off,size,stride,*a:np.lib.stride_tricks.as_strided(st[off:],size,[x*st.itemsize for x in stride]).copy()
            if n=='OrderedDict':
                from collections import OrderedDict;return OrderedDict
            raise pickle.UnpicklingError(m+'.'+n)
        def persistent_load(s,i):return np.frombuffer(z.read(root+'data/'+i[2]),T[i[1]])
    d=U(z.open(pk)).load();return d.get('params',d)
def upscale(src,out,width):
    import onnx;from onnx import helper as h,numpy_helper as nh
    a,b=(weights(get(G+f)) for f in('realesr-general-x4v3.pth','realesr-general-wdn-x4v3.pth'));w={k:(a[k]*.45+b[k]*.55).astype(np.float32) for k in a}  # a blend that keeps natural texture
    N,I,x=[],[],'x'
    for i in sorted({int(k.split('.')[1]) for k in w}):
        W=w[f'body.{i}.weight']
        if W.ndim==4: I+=[nh.from_array(W,f'w{i}'),nh.from_array(w[f'body.{i}.bias'],f'b{i}')];N.append(h.make_node('Conv',[x,f'w{i}',f'b{i}'],[f'y{i}'],pads=[1]*4,kernel_shape=[3,3]))
        else: I.append(nh.from_array(W.reshape(-1,1,1),f'w{i}'));N.append(h.make_node('PRelu',[x,f'w{i}'],[f'y{i}']))
        x=f'y{i}'
    I.append(nh.from_array(np.float32([1,1,4,4]),'sc'));N+=[h.make_node('DepthToSpace',[x],['ps'],blocksize=4,mode='CRD'),h.make_node('Resize',['x','','sc'],['up'],mode='nearest',coordinate_transformation_mode='asymmetric',nearest_mode='floor'),h.make_node('Add',['ps','up'],['out'])]
    v=lambda n:h.make_tensor_value_info(n,1,[1,3,None,None]);m=h.make_model(h.make_graph(N,'sr',[v('x')],[v('out')],I),opset_imports=[h.make_opsetid('',17)]);m.ir_version=8;S=session(m.SerializeToString())
    i=cv2.imread(src);H,W=i.shape[:2];o=np.zeros((H*4,W*4,3),np.uint8);T,P=448,12
    for y in range(0,H,T):
        for q in range(0,W,T):
            y0,x0=max(0,y-P),max(0,q-P);r=S.run(None,{'x':(i[y0:y+T+P,x0:q+T+P,::-1].transpose(2,0,1)[None]/255).astype(np.float32)})[0][0]
            r=(np.clip(r,0,1)*255+.5).astype(np.uint8).transpose(1,2,0)[...,::-1];ye,xe=min(H,y+T),min(W,q+T);o[y*4:ye*4,q*4:xe*4]=r[(y-y0)*4:(ye-y0)*4,(q-x0)*4:(xe-x0)*4]
    cv2.imwrite(out,cv2.resize(o,(width,round(width*H/W)),interpolation=cv2.INTER_AREA))
def cutout(src,out):
    S=session(get('https://github.com/danielgatis/rembg/releases/download/v0.0.0/BiRefNet-general-epoch_244.onnx'));i=cv2.imread(src);x=(cv2.resize(i[...,::-1],(1024,1024),interpolation=cv2.INTER_AREA)/255-[.485,.456,.406])/[.229,.224,.225]
    r=S.run(None,{S.get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[-1][0,0];m=cv2.resize(1/(1+np.exp(-r)),(i.shape[1],i.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1)
    a=i.astype(np.float32);core=(m>.96).astype(np.float32);b=lambda q:cv2.GaussianBlur(q,(0,0),5);w=b(core)[...,None];f=np.where(w>.02,b(a*core[...,None])/np.maximum(w,.02),a);e=np.clip((.97-m)/.3,0,1)[...,None]  # edge colour comes from inside the subject
    Image.fromarray(np.dstack([(a*(1-e)+f*e)[...,::-1],np.clip((m-.12)/.8,0,1)*255]).clip(0,255).astype(np.uint8),'RGBA').save(out)
def stitch(txt,out,colour,size=520):
    from PIL import ImageDraw,ImageFont;from scipy.ndimage import distance_transform_edt as edt,map_coordinates as mc,gaussian_filter as gf
    rng=np.random.default_rng(5);col=[int(colour[i:i+2],16) for i in(0,2,4)];f=ImageFont.truetype(FONT,size);f.set_variation_by_axes([780,108]);tr=-.01*size
    im=Image.new('L',(int(sum(f.getlength(c)+tr for c in txt))+160,int(size*1.5)));d=ImageDraw.Draw(im);x=60
    for c in txt: d.text((x,int(size*.12)),c,font=f,fill=255);x+=f.getlength(c)+tr
    m=(gf(np.asarray(im).astype(np.float32)/255,size*.012)>.5).astype(np.float32);D=gf(edt(m),size*.012);gy,gx=np.gradient(gf(D,size*.03));n=np.hypot(gx,gy)+1e-6;tx,ty=gx/n,gy/n
    an=.5*np.arctan2(gf(2*tx*ty*m,size*.05),gf((tx*tx-ty*ty)*m,size*.05));tx,ty=np.cos(an),np.sin(an);ns=gf(rng.normal(0,1,m.shape),.62);ns/=ns.std();yy,xx=np.mgrid[0:m.shape[0],0:m.shape[1]].astype(np.float32);acc=np.zeros_like(m)
    for sg in(1,-1):                 # threads run across every stroke, as in satin stitch
        px,py=xx.copy(),yy.copy()
        for _ in range(26): ax,ay=(mc(t,[py,px],order=1,mode='nearest') for t in(tx,ty));px+=sg*ax*1.3;py+=sg*ay*1.3;acc+=mc(ns,[py,px],order=1,mode='nearest')
    acc/=acc[m>0].std();H=np.sqrt(np.clip(1-(1-np.clip(D/(size*.075),0,1))**2,0,1));hy,hx=np.gradient(gf(H*size*.055+acc*size*.0012,.8));sh=(hx*.55+hy*.62+.56)/np.sqrt(hx**2+hy**2+1)
    v=np.clip(.44+.72*sh+np.clip(np.abs(-ty*.66+tx*.75),0,1)**3*.16+acc*.035,.16,1.22);e=np.clip((D-size*.004+acc*size*.003)/1.6,0,1)*(D>.4)
    S=np.maximum(gf(np.roll(m,(int(size*.03),int(size*.024)),(0,1)),size*.022)*.62,gf(m,size*.018)*.5)*(1-e)*255;a=e*255;al=np.maximum(a,S);k=(a/np.maximum(al,1))[...,None]
    Image.fromarray(np.dstack([np.clip(np.float32(col)*v[...,None],0,255)*k+np.float32([6,10,24])*(1-k),al]).clip(0,255).astype(np.uint8),'RGBA').save(out)
def steam(out,seed,W=1100,H=1500):
    from scipy.ndimage import gaussian_filter as gf
    r=np.random.default_rng(seed);A=np.zeros((H,W),np.float32);t=np.linspace(0,1,1500)
    for _ in range(3):
        x0=r.uniform(.3,.7)*W;am=r.uniform(.05,.15)*W;f1,f2=r.uniform(.8,1.5),r.uniform(1.8,3);p1,p2,q=r.uniform(0,6.3,3);tw=r.uniform(.5,1.2)
        for j in np.linspace(-1,1,260): x=x0+t**.8*am*2*np.sin(6.283*f1*t+p1)+t*am*.7*np.sin(6.283*f2*t+p2)+j*W*(.012+.13*t**1.3)*np.cos(tw*6.283*t+q+j*.5);np.add.at(A,((H-t*H*.99-1).astype(int).clip(0,H-1),x.astype(int).clip(0,W-1)),np.sin(np.pi*t).clip(0)**.8*(1-.4*abs(j)))
    A=gf(A,2.2)*.8+gf(A,14)*.9+gf(A,40)*.6;A=1-np.exp(-A/np.quantile(A,.985)*1.1);Image.fromarray(np.dstack([np.full((H,W,3),255,np.uint8),(A*204).astype(np.uint8)]),'RGBA').save(out)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);p.add_argument('tool',choices=['upscale','cutout','stitch','steam']);p.add_argument('paths',nargs='+');p.add_argument('--width',type=int,default=4320);p.add_argument('--colour',default='f6eede');p.add_argument('--seed',type=int,default=11);z=p.parse_args()
    {'upscale':lambda:upscale(*z.paths,z.width),'cutout':lambda:cutout(*z.paths),'stitch':lambda:stitch(*z.paths,z.colour.lstrip('#')),'steam':lambda:steam(z.paths[0],z.seed)}[z.tool]()
