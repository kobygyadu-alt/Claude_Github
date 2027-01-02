"""Pictures for 10 Days of Prayer: each day something rises from the open Bible and one more star is lit; the countdown shows it closed.
Private inputs: cut-outs in cut/, the campaign nebula neb.png. Writes assets/private-pic-day1..11.jpg and count5..1.jpg"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter as blur
T='/tmp/claude-0/s/798602394073/scratchpad/ten/';R='/home/user/Claude_Github/church-templates/';A=R+'assets/private-pic-'
W,H,UP=2575,2130,230      # UP: extra sky above, so the stars clear WhatsApp's own buttons
neb=np.array(Image.open(T+'neb.png').convert('RGB')).astype(np.float32)[:2130]/255
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); yy-=UP; peach=np.array([1,.72,.55],np.float32)
scr=lambda a,b:1-(1-a)*(1-np.clip(b,0,1))
def outline(z=30,w=3.4,q=4):
    n=(z+4)*2*q; im=Image.new('L',(n,n)); d=ImageDraw.Draw(im); c=n/2; o=[]
    for k in range(4):
        a=np.pi/2*k; A=np.array([np.cos(a),np.sin(a)])*z; B=np.array([np.cos(a+np.pi/2),np.sin(a+np.pi/2)])*z; C=(A+B)*.13
        for t in np.linspace(0,1,24): v=A*(1-t)**2+2*C*t*(1-t)+B*t*t; o.append((c+v[0]*q,c+v[1]*q))
    d.line(o+o[:2],fill=255,width=round(w*q),joint='curve'); return np.array(im.resize((n//q,n//q),Image.LANCZOS)).astype(np.float32)/255
OUT=outline()
def star(a,x,y,p,lit):
    r=np.hypot(xx-x,yy-y)
    if not lit:
        h=OUT.shape[0]//2; b=np.zeros((H,W),np.float32); X,Y=round(x),round(y)+UP; b[Y-h:Y+h,X-h:X+h]=OUT; return scr(a,(b*.62)[...,None]*np.array([.86,.78,1]))
    g=np.exp(-(r/9)**2)+.55*np.exp(-(r/24)**1.5)+.16*np.exp(-r/75); f=.75*(np.exp(-np.abs(xx-x)/42)*np.exp(-((yy-y)/2.6)**2)+np.exp(-np.abs(yy-y)/60)*np.exp(-((xx-x)/2.6)**2))
    c=np.clip(np.exp(-(r/8)**2)+f*.5,0,1)[...,None]; return scr(a,np.clip(g+f,0,1.2)[...,None]*p)*(1-c)+c*np.array([1,.97,.9])
def arc(a,n):
    for i,t in enumerate(np.radians(np.linspace(200,340,10))):
        k=min(i,9-i)/4 if min(i,9-i)<4 else 1; a=star(a,1185+870*np.cos(t),1210+(880+160*k)*np.sin(t),peach,i<n)
    return a
def layer(im,w,cx,bottom,fade=None):
    """scale to width w, centre on cx, rest its lower edge at bottom; returns colour and alpha on the full canvas"""
    h=round(im.height*w/im.width); im=im.resize((w,h),Image.LANCZOS); a=np.array(im).astype(np.float32)/255; m=a[...,3]
    if fade: m=m*np.clip((h-np.arange(h))/(h*fade),0,1)[:,None]**1.2
    C=np.zeros((H,W,3),np.float32);M=np.zeros((H,W),np.float32); x0=round(cx-w/2);y0=round(bottom-h)+UP; ys=slice(max(0,y0),min(H,y0+h));xs=slice(max(0,x0),min(W,x0+w)); s=(slice(ys.start-y0,ys.stop-y0),slice(xs.start-x0,xs.stop-x0)); C[ys,xs]=a[s][...,:3];M[ys,xs]=m[s]; return C,M
def grade(c,k=.22):      # pull warm studio light a little towards the violet scene
    l=c.mean(-1,keepdims=True); v=np.array([.92,.78,1.12],np.float32); return np.clip(c*(1-k)+l*v*k*1.15,0,1)*np.array([1.0,.955,1.03],np.float32)
def rise(C,M,n,halo=.62,lift=1.12,front=.85,glow=.0,gy=640,f0=880):
    bg=arc(neb,n); bg=bg*(1-halo*np.clip(blur(M,55)*1.25,0,1))[...,None]
    rim=blur(M,26)[...,None]*(1-M[...,None])*np.array([.95,.42,.72])*.42; bg=scr(bg,rim)
    if glow: bg=scr(bg,(glow*np.exp(-(np.hypot(xx-1200,yy-gy)/330)**2))[...,None]*np.array([1,.62,.36]))
    c=np.clip(grade(C)*lift,0,1); up=np.clip((yy-650)/520,0,1)*M; c=scr(c,(up*.30)[...,None]*np.array([1,.36,.62])*(.25+c.mean(-1,keepdims=True)))
    o=bg*(1-M[...,None])+c*M[...,None]
    fr=np.clip((yy-f0)/210,0,1)*front; o=o*(1-fr[...,None])+np.maximum(o*.35,neb)*fr[...,None]*1.0      # the light and the Bible stay in front
    return o
def save(o,n,q=95): Image.fromarray((np.clip(o,0,1)*255).astype('uint8')).save(A+n+'.jpg',quality=q); print(n,flush=True)
P=lambda n:Image.open(T+'cut/'+n+'.png')
def box(im,x0,y0,x1,y1): return im.crop([round(v*1.12) for v in (x0,y0,x1,y1)])
def oval(im,px=2.6):
    im=im.convert('RGBA');w,h=im.size;x=np.linspace(-1,1,w)[None];y=np.linspace(-1,1,h)[:,None]; q=(np.abs(x)**px+np.abs(y)**px)**(1/px); m=np.clip((1-q)/.42,0,1); m=m*m*(3-2*m); im.putalpha(Image.fromarray((m*255).astype('uint8'))); return im
def soft(im,mx,my):      # rectangular picture with melting edges
    im=im.convert('RGBA');w,h=im.size;x=np.arange(w);y=np.arange(h);f=lambda v,n,e:np.clip(np.minimum(v,n-1-v)/(n*e),0,1); m=f(x,w,mx)[None]*f(y,h,my)[:,None]; m=m*m*(3-2*m); im.putalpha(Image.fromarray((m*255).astype('uint8'))); return im
def day(d):
    if d==1:
        im=Image.open(A+'window.jpg').crop((640,190,1760,2080)); return rise(*layer(oval(im,5),620,1200,1230),1,.3,1.1)
    if d==2: return rise(*layer(box(P('eagle'),160,320,1500,1830),770,1235,1160,.16),2,.72,1.32)
    if d==3:
        im=P('handsc'); a=np.array(im); x=np.linspace(0,1,a.shape[1]); r=np.clip((x-.13)/.25,0,1); a[...,3]=(a[...,3]*(r*r*(3-2*r))[None]).astype(np.uint8); im=Image.fromarray(a); return rise(*layer(im,1060,1190,1150,.22),3,.55,1.5)
    if d==4: im=P('dove');b=im.getchannel('A').point(lambda v:255*(v>60)).getbbox(); return rise(*layer(im.crop(b),770,1195,1000),4,.45,1.06,.5)
    if d==5: return rise(*layer(P('candle').crop(P('candle').getchannel('A').point(lambda v:255*(v>60)).getbbox()),330,1195,1120,.12),5,.5,1.12,.85,.62,560)
    if d==6: im=P('pile'); return rise(*layer(im.crop(im.getchannel('A').point(lambda v:255*(v>60)).getbbox()),900,1195,1085),6,.72,1.22,.62,.3,640)      # twelve stones, twelve tribes
    if d==7: return rise(*layer(box(P('lamp'),240,320,1360,1880),610,1200,1165,.05),7,.68,1.15,.85,.2,420)
    if d==8: return rise(*layer(box(P('book'),130,440,1460,1700),800,1200,1010),8,.6,1.3,.55)
    if d==9: return rise(*layer(box(P('wheat'),60,170,1540,1960),820,1200,1230,.2),9,.68,1.16)
    if d==10:
        im=Image.open('/root/.claude/uploads/0f94ee1d-5a92-5d16-b44a-ee6b1198d71c/7c87d85c-image.jpg').convert('RGB'); im=box(im,0,760,1600,1960); a=np.array(im).astype(np.float32); im=Image.fromarray(np.clip(a*np.array([1.12,.98,1.12]),0,255).astype('uint8')); return rise(*layer(oval(im,2.2),1720,1185,1180),10,.35,1.35,.9,.5,985,1010)
    if d==11: return arc(neb,10)
def count(n):
    b=Image.open(R+'assets/bible-closed.png').convert('RGBA').rotate(-7,expand=True,resample=Image.BICUBIC); C,M=layer(b,640,1215,1500); t=(5-n)/4
    st=np.array(Image.open(T+'neb.png').convert('RGB')).astype(np.float32)[:330]/255; st=np.clip(st-blur(st,(14,14,0))-.012,0,1)*1.15; st[:,:26]=0; st[:,-26:]=0; sky=np.zeros((H+400,W,3),np.float32); ov=70      # strips of clear sky, each moved sideways so nothing repeats
    for q in range(9):
        y0=q*(330-ov); w=np.ones(330,np.float32); w[-ov:]=np.linspace(1,0,ov)
        if q: w[:ov]=np.linspace(0,1,ov)
        b=np.roll(st[:,::-1] if q%2 else st,[0,970,1730,480,1290,2160,250,1500,700][q],1)*w[:,None,None]; n0=min(330,H+400-y0); sky[y0:y0+n0]+=b[:n0]
    sky=sky[:H]*.9+np.array([.045,.032,.125])*(.75+.45*np.exp(-(np.hypot(xx-1700,yy-500)/1100)**2))[...,None]
    rays=np.clip(neb*np.exp(-((yy-900)/420)**2)[...,None],0,1); r=np.hypot((xx-1215)/1.0,(yy-1150)/1.15)
    o=scr(sky+np.array([.03,.015,.07]),neb*np.clip((1040-yy)/240,0,1)[...,None]*(.12+.62*t))
    e=blur(M,34)*(1-M); o=scr(o,(e*(.5+1.3*t))[...,None]*np.array([1,.45,.62])); o=scr(o,((.18+.5*t)*np.exp(-(r/(330+260*t))**2))[...,None]*np.array([.86,.3,.68]))
    lu=C.mean(-1,keepdims=True); sat=(C.max(-1)-C.min(-1))[...,None]; gold=np.clip((sat-.10)/.12,0,1); c=np.clip(C*np.array([1.2,1.05,1.0])*gold+(lu*np.array([2.5,.62,1.12])+np.array([.05,.006,.03]))*(1-gold),0,1); edge=np.clip(blur(1-M,16)*2,0,1)*M; c=scr(c,(edge*(.25+.6*t))[...,None]*np.array([1,.5,.55])); o=o*(1-M[...,None])+c*M[...,None]
    im=Image.new('L',(W,H)); f=ImageFont.truetype(T+'../kitfonts/FrauncesLegon-SemiBold.ttf',760); ImageDraw.Draw(im).text((1200,470+UP),str(n),font=f,fill=255,anchor='mm'); g=np.array(im).astype(np.float32)/255
    o=o*(1-.45*np.clip(blur(g,40)*1.3,0,1))[...,None]; o=scr(o,(blur(g,46)*.75)[...,None]*np.array([1,.42,.66])); grad=np.clip((yy-200)/540,0,1)[...,None]; face=np.array([1,.95,.88])*(1-grad)+np.array([1,.70,.55])*grad; o=o*(1-g[...,None])+face*g[...,None]
    return o
def ten(n):      # the invitation: a glowing 10 rises from the open Bible, n stars lit
    im=Image.new('L',(W,H)); f=ImageFont.truetype(T+'../kitfonts/FrauncesLegon-SemiBold.ttf',840); ImageDraw.Draw(im).text((1200,560+UP),'10',font=f,fill=255,anchor='mm'); g=np.array(im).astype(np.float32)/255
    bg=arc(neb,n); bg=bg*(1-.60*np.clip(blur(g,50)*1.3,0,1))[...,None]; bg=scr(bg,(blur(g,60)*.85)[...,None]*np.array([1,.40,.66])); bg=scr(bg,(blur(g,18)*.35)[...,None]*np.array([1,.55,.6]))
    t=np.clip((yy-240)/640,0,1)[...,None]; face=np.array([1,.965,.90])*(1-t)+np.array([1,.68,.54])*t; o=bg*(1-g[...,None])+face*g[...,None]; fr=(np.clip((yy-690)/300,0,1)*.9)[...,None]; return o*(1-fr)+np.maximum(o*.45,neb)*fr
for k in [a for a in sys.argv[1:] if a=='open']: save(arc(neb,0),'ten00')
for k in [a for a in sys.argv[1:] if a[0]=='t']: save(ten(int(k[1:])),'ten'+('' if k=='t10' else k[1:]))
for k in [a for a in sys.argv[1:] if a[0] not in 'to']: save(arc(day(10),10) if k=="d10" else day(int(k[1:])),'day'+k[1:]) if k[0]=='d' else save(count(int(k[1:])),'count'+k[1:])
