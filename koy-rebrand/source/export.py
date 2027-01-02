from glyph import *; import sys,json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
R='/home/user/Claude_Github/koy-rebrand/logo/'
MAIN=dict(W=1000,d=490,t=72,te=112,s=78,se=116,ws=92,wt=66,bar=62,g1=165,g2=95)
SMALL=dict(W=1000,d=490,t=104,te=150,s=112,se=154,ws=128,wt=100,bar=66,g1=190,g2=120)
def text(s,size,x,y,ttf='fonts/y300.ttf',track=0):
    F=TTFont(ttf);cm=F.getBestCmap();gs=F.getGlyphSet();k=size/F['head'].unitsPerEm;o=[];x0=x
    for c in s:
        g=cm[ord(c)];p=SVGPathPen(gs,ntos=lambda v:f(v));gs[g].draw(TransformPen(p,(k,0,0,-k,x,y)));o.append(p.getCommands());x+=gs[g].width*k+track
    return ''.join(o),x-track-x0
pm,wm,info=word(**MAIN); ps,ws_,_=word(**SMALL)
km,kw=K(0,**{k:v for k,v in MAIN.items() if k in('W','d','bar','t','te','s','se')}); ks,ksw=K(0,**{k:v for k,v in SMALL.items() if k in('W','d','bar','t','te','s','se')})
INK,CH='#1f1a17','#efedeb'
def sv(n,p,w,**k): open(R+n,'w').write(svg(p,w,**k))
for s,c in(('ink',INK),('chalk',CH)):
    sv(f'koy-wordmark-{s}.svg',pm,wm,fill=c); sv(f'koy-wordmark-small-{s}.svg',ps,ws_,fill=c); sv(f'koy-symbol-{s}.svg',[km],kw,fill=c); sv(f'koy-symbol-small-{s}.svg',[ks],ksw,fill=c)
    _,tw=text('Still.',400,0,0); tp,_=text('Still.',400,wm/2-tw/2,1640)
    sv(f'koy-lockup-still-{s}.svg',pm+[tp],wm,H=1660,fill=c)
st,sw=text('Still.',1000,0,1000)
F0=dict(t=72,te=112,s=78,se=116)
fk=path(fork(1000,1000,490,**F0))
sx=stem(0,1000,78,116)
json.dump(dict(word=pm,wordw=wm,small=ps,smallw=ws_,K=km,Kw=kw,Ks=ks,Ksw=ksw,still=st,stillw=sw,fork=fk,stem=sx,info=info),open('paths.json','w'))
# masks
M={'word':svg(pm,wm,fill='#fff'),'k':svg([km],kw,fill='#fff'),'still':f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 150 {sw:.0f} 900"><path fill="#fff" d="{st}"/></svg>'}
for n,s in M.items(): open(f'm_{n}.svg','w').write(s)
print(wm,kw,sw,info)
