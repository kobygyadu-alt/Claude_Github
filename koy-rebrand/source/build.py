import json
from glyph import *
P=json.load(open('paths.json')); i=P['info']
W=P['wordw']
F0=dict(t=72,te=112,s=78,se=116)
piece=path(fork(1000,1000,490,tail=570,**{**F0,'se':78}))
p=lambda l:''.join(f'<path d="{d}"/>' for d in l)
T=open('page.html').read()
sub={'WORD':f'<svg class="mark" viewBox="0 -14 {W:.0f} 1028" role="img" aria-label="KOY wordmark">{p(P["word"])}</svg>',
'SMALL':f'<svg class="mark" viewBox="0 -14 {P["smallw"]:.0f} 1028" role="img" aria-label="KOY small-size wordmark">{p(P["small"])}</svg>',
'KSMALL':f'<svg class="mark" viewBox="-80 -14 {P["Ksw"]+160:.0f} 1028" role="img" aria-label="K symbol, small size">{p([P["Ks"]])}</svg>',
'KSYM':f'<svg class="mark" viewBox="0 -14 {P["Kw"]:.0f} 1028" role="img" aria-label="K symbol">{p([P["K"]])}</svg>',
'LOCK':open('/home/user/Claude_Github/koy-rebrand/logo/koy-lockup-still-ink.svg').read().replace('<svg ','<svg class="mark" role="img" aria-label="KOY with the tagline Still" ').replace('fill="#1f1a17"','fill="currentColor"'),
'TURN':f'<svg id="turn" viewBox="-20 -30 {W+40:.0f} 1060" role="img" aria-label="The fork of the Y turns a quarter and becomes the arms of the K"><g fill="#1f1a17">{p(P["word"][1:])}</g><g fill="#a9a39e"><path transform="translate({i["yx"]:.0f} 0)" d="{piece}"/><path transform="translate({i["kright"]:.0f} 500) rotate(90)" d="{piece}"/></g><path d="{P["stem"]}" fill="#1f1a17"/><path id="piece" d="{piece}" fill="#6b1629"/></svg>',
'YX':f'{i["yx"]:.0f}','KX':f'{i["kright"]:.0f}'}
for k,v in sub.items(): T=T.replace('{{'+k+'}}',v)
open('/home/user/Claude_Github/koy-rebrand/index.html','w').write(T)
