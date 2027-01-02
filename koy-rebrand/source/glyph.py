import math
def f(x): return ('%.1f'%x).rstrip('0').rstrip('.')
def fork(H=1000,W=960,d=500,t=66,te=100,s=70,se=104,tail=None):
    """Y drawn with junction geometry; origin top-left of cap box. returns path segments as points list [(cmd,pts)]"""
    h=W/2; tail=H if tail is None else tail
    # arm centre line: from (0,d) up to (+-(h-hx),0)
    th=math.atan2(d,h); k=1/math.sin(th)
    E=te*k   # horizontal slice at top
    def q(a,b,pull):  # quadratic control: midpoint pulled along the normal by pull
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
        return (mx-dy/L*pull, my+dx/L*pull)
    crotch=(0,d-t*k*.5+6); jl=(-s/2,d+t*.42); jr=(s/2,d+t*.42)
    oL,iL=(-h,0),(-h+E,0); iR,oR=(h-E,0),(h,0); p=(te-t)*.55
    bl,br=(-se/2,tail),(se/2,tail); ps=(se-s)*.30
    segs=[('M',[oL]),('L',[iL]),('Q',[q(iL,crotch,p),crotch]),('Q',[q(crotch,iR,p),iR]),('L',[oR]),
          ('Q',[q(oR,jr,p),jr]),('Q',[(s/2,(d+tail)/2+tail*.1),br]),('L',[bl]),('Q',[(-s/2,(d+tail)/2+tail*.1),jl]),('Q',[q(jl,oL,p),oL]),('Z',[])]
    return segs
def tr(segs,fn): return [(c,[fn(*p) for p in P]) for c,P in segs]
def path(segs): return ''.join(c+' '.join(f(x)+' '+f(y) for x,y in P) for c,P in segs)
def stem(x,H,s,se):
    a=(se-s)/2
    return f'M{f(x)} 0H{f(x+se)}Q{f(x+se-a*2)} {f(H/2)} {f(x+se)} {f(H)}H{f(x)}Q{f(x+a*2)} {f(H/2)} {f(x)} 0Z'
def ring(cx,cy,r,ws,wt):
    def e(rx,ry,sw): return f'M{f(cx-rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 {sw} {f(cx+rx)} {f(cy)}A{f(rx)} {f(ry)} 0 1 {sw} {f(cx-rx)} {f(cy)}Z'
    return e(r,r,1)+e(r-ws,r-wt,0)
def K(x=0,H=1000,W=960,d=500,bar=70,kd=None,**k):
    s=k.get('s',70);se=k.get('se',104)
    F=fork(H,H,d,tail=d+bar+se*.6,**{**k,'se':s})  # straight bar, same width as the Y stem at the joint
    # quarter turn clockwise: (x,y)->(-y, x); cap line (y=0) becomes right edge
    right=x+se+bar+d
    return stem(x,H,s,se)+path(tr(F,lambda a,b:(right-b,H/2+a))), right
def word(H=1000,W=960,d=500,bar=70,r=514,ws=82,wt=62,g1=120,g2=40,**k):
    p1,x=K(0,H,W,d,bar,**k); cx=x+g1+r; p2=ring(cx,H/2,r,ws,wt); yx=cx+r+g2+W/2
    p3=path(tr(fork(H,W,d,**k),lambda a,b:(a+yx,b)))
    return [p1,p2,p3], yx+W/2, dict(kright=x,cx=cx,yx=yx,r=r)
def svg(paths,w,H=1000,pad=0,fill='#1f1a17',bg=None,extra=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{f(-pad)} {f(-pad-14)} {f(w+2*pad)} {f(H+2*pad+28)}">'+(f'<rect x="{-pad}" y="{-pad-14}" width="{w+2*pad}" height="{H+2*pad+28}" fill="{bg}"/>' if bg else '')+f'<g fill="{fill}">'+''.join(f'<path d="{p}"/>' for p in paths)+extra+'</g></svg>'
