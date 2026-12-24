"""Draw the neon Mars profile (dark and light) as animated SVG. Usage: mars.py OUTDIR
Env: GITHUB_TOKEN, LOGIN. Standard library only. Every tower in hero.svg is one day of contributions."""
import base64, html, json, os, random, re, sys
from datetime import timedelta
from pathlib import Path

from github_data import ICONS, fetch, streaks

HERE = Path(__file__).parent
W, H = 850, 520
MN = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
FONTS = {"monoton": "monoton", "chakra": "chakrapetch", "monob": "jetbrainsmono"}
FILES = ["stats", "languages", "tech", "streak"]
NAMES = ["Stats", "Top languages by commit", "Tech stack", "Contribution streak"]
TECH = [(t["path"], t["name"]) for t in json.loads((HERE / "tech_stack.json").read_text())]

# building colours: front, side, roof
K=[('#ff5f9e','#8c1d5e','#ffc2dc'),('#29d7f5','#0e5f95','#c8fbff'),('#ff9a3d','#9c3a1c','#ffe0a8'),('#a06bff','#46239c','#e2d2ff')]
# dark colour -> light colour, for the hero, the cards and the ticker
HM={'#12041f':'#ffcf9f','#3d0b46':'#ffe0c2','#a81f55':'#e6eefa','#ff6a3d':'#a9d6fb','#fff0a0':'#ffffff','#ffb13d':'#bfe4ff','#ff2f7d':'#3f9ff0','#ff9a4a':'#ffffff','#ff4a7a':'#7cc4ff',
 '#5c1230':'#dd7a4c','#1d0722':'#f4b88f','#0c0314':'#ffe6d2','#8a1c4a':'#e59a72','#5c1240':'#cd6b43','#ff4fa0':'#b8431c','#7d3f58':'#c07a5c',
 '#ff2fa0':'#ffffff','#ff7ac4':'#ffffff','#fff4fb':'#d0125c','#160524':'#fff4ea','#2ff3ff':'#0e93b3','#0b6d8a':'#0e93b3','#3a1450':'#f2cdb2','#2a0c44':'#ffffff','#fff3b8':'#3a2a5e',
 '#9ff6ff':'#0b5870','#ffd36b':'#8a2f00','#ffe3f2':'#45152c','#fff':'#45152c'}
CM={'#ff9a3e':'#0a7f9c','#ff5f9e':'#d91f68','#29d7f5':'#0689a8','#ffb35c':'#e06a00','#a06bff':'#6d3bd8','#12041f':'#fffaf5','#3d0b46':'#ffeedf','#8a1c4a':'#ffd0b0','#1c0628':'#e8976c','#ffd36a':'#fffaf2','#ff7f9f':'#a8502a','#ffe0a8':'#e06a00','#c8fbff':'#0689a8','#ffc2dc':'#d91f68','#e2d2ff':'#6d3bd8',
 '#fff':'#3a1030','#ffe3f2':'#4a2038','#e0b4d4':'#7a4f66','#ffd36b':'#b04e00','#1a0a10':'#fff6ec','#0c0314':'#ffe2cc'}
TM={**CM,'#ff9a3d':'#d4380d','#ff5f9e':'#c2185b'}


def T(x,y,s,cls,size,fill,anchor='start'):
    return f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" fill="{fill}"'+(f' text-anchor="{anchor}"' if anchor!='start' else '')+f'>{html.escape(s)}</text>'


def save(out,name,w,h,body,css,title,light,colours):
    if light:
        name+='-light'
        body=re.sub(r'#(?:[0-9a-f]{6}|[0-9a-f]{3})\b',lambda m:colours.get(m[0],m[0]),body)
        body+=f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" fill="none" stroke="#000" stroke-opacity=".14"/>'
    fonts=''.join(f"@font-face{{font-family:{c};src:url(data:font/woff2;base64,{base64.b64encode((HERE/'fonts'/(f+'.woff2')).read_bytes()).decode()}) format('woff2')}}.{c}{{font-family:{c},monospace}}"
                  for c,f in FONTS.items() if re.search(rf'class="[^"]*\b{c}\b',body))
    svg=(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img"><title>{html.escape(title)}</title>'
         f'<style>{fonts}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>')
    Path(out,name+'.svg').write_text(svg,encoding='utf-8')


def hero(DAYS,light):
    """DAYS: (date, contributions, week index, weekday with Sunday = 0), oldest first, starting on a Sunday."""
    R=random.Random(8)
    b='<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#12041f"/><stop offset=".32" stop-color="#3d0b46"/><stop offset=".52" stop-color="#a81f55"/><stop offset=".66" stop-color="#ff6a3d"/></linearGradient><linearGradient id="sun" x2="0" y2="1"><stop stop-color="#fff0a0"/><stop offset=".45" stop-color="#ffb13d"/><stop offset="1" stop-color="#ff2f7d"/></linearGradient><radialGradient id="gl"><stop offset=".45" stop-color="#ff9a4a" stop-opacity=".55"/><stop offset="1" stop-color="#ff4a7a" stop-opacity="0"/></radialGradient><linearGradient id="gd" x2="0" y2="1"><stop stop-color="#5c1230"/><stop offset=".5" stop-color="#1d0722"/><stop offset="1" stop-color="#0c0314"/></linearGradient><mask id="sm"><rect width="850" height="540" fill="white"/>'+''.join(f'<rect y="{y}" width="850" height="{t}" fill="#000"/>' for y,t in((214,3),(231,5),(249,7),(268,9),(289,12)))+'</mask></defs>'
    b+=f'<rect width="{W}" height="{H}" fill="url(#sky)"/>'+''.join(f'<circle cx="{R.random()*W:.0f}" cy="{R.random()**1.4*220:.0f}" r="{R.choice([.6,.9,1.3])}" fill="#fff" opacity="{R.uniform(.3,.9):.2f}" class="tw" style="animation-delay:-{R.random()*5:.1f}s"/>' for _ in range(0 if light else 90))
    b+='<circle cx="425" cy="205" r="230" fill="url(#gl)"/><circle cx="425" cy="200" r="138" fill="url(#sun)" mask="url(#sm)"/>'
    b+='<path d="M92 66q14-13 31-6 15 8 9 24-9 17-28 12-22-9-12-30z" fill="#d9a08c"/><path d="M92 66q14-13 31-6-20 4-20 20 0 10 6 17-28-5-17-31z" fill="#7d3f58"/><circle cx="110" cy="76" r="4" fill="#a3665f"/><circle cx="752" cy="82" r="9" fill="#e8b9a0"/><path d="M752 73a9 9 0 0 0 0 18 12 12 0 0 1 0-18z" fill="#7d3f58"/>'
    def ridge(y,amp,c,n,s):
        q=random.Random(s);p=f'M0 {H}V{y}';x=0
        while x<W:
            a=q.uniform(30,90);h_=q.uniform(.2,1)*amp;p+=f'L{x+a*.3:.0f} {y-h_:.0f}H{x+a*.75:.0f}L{x+a:.0f} {y-q.uniform(0,.25)*amp:.0f}';x+=a
        return f'<path d="{p}L{W} {y}V{H}Z" fill="{c}"/>'
    b+=ridge(312,46,'#8a1c4a',0,3)+ridge(322,26,'#5c1240',0,9)+f'<rect y="318" width="{W}" height="{H-318}" fill="url(#gd)"/>'
    b+='<g stroke="#ff4fa0" stroke-opacity=".5" fill="none">'+''.join(f'<path d="M{425+(k-15)*32} 318L{425+(k-15)*150} {H}"/>' for k in range(31))+''.join(f'<path d="M0 0H{W}" class="gr" style="animation-delay:-{k*.5}s"/>' for k in range(8))+'</g>'
    # neon sign, behind the towers
    for w_,o,c in((15,.13,'#ff2fa0'),(8,.25,'#ff2fa0'),(3.5,.55,'#ff7ac4')):b+=f'<text x="{W/2}" y="196" text-anchor="middle" class="monoton nf" font-size="122" fill="none" stroke="{c}" stroke-width="{w_}" stroke-opacity="{o}" stroke-linejoin="round" textLength="770" lengthAdjust="spacingAndGlyphs">LANGZHIBO</text>'
    b+=f'<text x="{W/2}" y="196" text-anchor="middle" class="monoton nf" font-size="122" fill="#fff4fb" textLength="770" lengthAdjust="spacingAndGlyphs">LANGZHIBO</text>'
    for k,(x,a) in enumerate(() if light else ((250,-1),(610,1))):b+=f'<path d="M{x} 400L{x-34} 40H{x+34}Z" fill="#8ff" opacity=".10" class="beam" style="transform-origin:{x}px 400px;animation-delay:-{k*4}s"/>'
    wx,wy,dx,dy=14.0,.5,6.2,10.6;ox,oy=30,374
    pt=lambda w,d:(ox+w*wx+d*dx,oy+w*wy+d*dy)
    c4=[pt(-.6,-.6),pt(53.4,-.6),pt(53.4,7.4),pt(-.6,7.4)]
    b+='<path d="M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in c4)+f'Z" fill="#160524" stroke="#2ff3ff" stroke-width="1.6"/><path d="M{c4[3][0]:.1f} {c4[3][1]:.1f}L{c4[2][0]:.1f} {c4[2][1]:.1f}v9L{c4[3][0]:.1f} {c4[3][1]+9:.1f}Z" fill="#0b6d8a"/>'
    s=.76;tiles=''
    for d,n,w,dd in DAYS:
        if not n:
            x,y=pt(w,dd);tiles+=f'M{x:.1f} {y:.1f}l{wx*s:.1f} {wy*s:.1f} {dx*s:.1f} {dy*s:.1f} {-wx*s:.1f} {-wy*s:.1f}z'
    b+=f'<path d="{tiles}" fill="#3a1450"/>'
    for d,n,w,dd in sorted(DAYS,key=lambda z:(z[3],-z[2])):
        if not n:continue
        x,y=pt(w,dd);h=min(9+n**.72*13,175);f,l,t=K[(w*3+dd)%4];ax,ay,bx,by=wx*s,wy*s,dx*s,dy*s
        g=f'<path d="M{x:.1f} {y:.1f}l{bx:.1f} {by:.1f}v{-h:.1f}l{-bx:.1f} {-by:.1f}z" fill="{l}"/><path d="M{x+bx:.1f} {y+by:.1f}l{ax:.1f} {ay:.1f}v{-h:.1f}l{-ax:.1f} {-ay:.1f}z" fill="#2a0c44"/><path d="M{x+bx:.1f} {y+by:.1f}l{ax:.1f} {ay:.1f}v{-h:.1f}l{-ax:.1f} {-ay:.1f}z" fill="{f}" opacity="{.78 if light else .5}"/><path d="M{x:.1f} {y-h:.1f}l{ax:.1f} {ay:.1f} {bx:.1f} {by:.1f} {-ax:.1f} {-ay:.1f}z" fill="{t}"/>'
        win=''
        for k in range(int((h-4)/6)):
            for c in(0,1):
                if R.random()<.75:win+=f'M{x+bx+1.8+c*4.6:.1f} {y+by-5.5-k*6+c*.5:.1f}h2.9v2.8h-2.9z'
        b+=f'<g class="up" style="animation-delay:{w*.035+dd*.04:.2f}s">{g}<path d="{win}" fill="#fff3b8"/>'+(f'<path d="M{x+ax/2+bx/2:.1f} {y-h+by/2:.1f}v-16" stroke="{t}" stroke-width="1.4"/><circle cx="{x+ax/2+bx/2:.1f}" cy="{y-h+by/2-17:.1f}" r="2.4" fill="#ff3b5c" class="tw"/>' if n>=9 else '')+'</g>'
    last=None
    for i,w in enumerate(range(0,len(DAYS),7)):
        m=DAYS[w][0].month
        if m!=last and i:
            x,y=pt(i,7.4);b+=T(round(x),round(y+25),MN[m-1],'chakra',13,'#9ff6ff')
        last=m
    for k,(p,c,du) in enumerate((('M-60 288C200 262 520 330 910 270','#9ff6ff',9),('M910 300C640 330 330 250 -60 312','#ff7ac4',12),('M-60 246C300 290 600 220 910 250','#ffd36b',15))):
        for j in range(3):b+=f'<g class="car" style="offset-path:path(\'{p}\');animation-duration:{du}s;animation-delay:-{du*j/3+k:.1f}s"><path d="M-26 0H0" stroke="{c}" stroke-width="2" stroke-linecap="round" opacity=".45"/><circle r="2.6" fill="#fff"/></g>'
    return b


HERO_CSS='.tw{animation:tw 3s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}.up{transform-box:fill-box;transform-origin:50% 100%;animation:up .9s cubic-bezier(.2,1.4,.4,1) both}@keyframes up{from{transform:scaleY(0)}}.nf{animation:nf 8s linear infinite}@keyframes nf{0%,2%,4%,55%,57%,100%{opacity:1}1%,3%,56%{opacity:.35}}.gr{animation:gr 4s linear infinite}@keyframes gr{0%{transform:translateY(319px);opacity:.2}25%{transform:translateY(334px)}50%{transform:translateY(368px)}75%{transform:translateY(430px)}100%{transform:translateY(545px);opacity:1}}.car{animation:ca 10s linear infinite}@keyframes ca{from{offset-distance:0%}to{offset-distance:100%}}.beam{animation:be 9s ease-in-out infinite alternate}@keyframes be{from{transform:rotate(-24deg)}to{transform:rotate(24deg)}}'


# --- the Mars base along the bottom of each card -----------------------------------------
SI,RM,WN='#1c0628','#ff7f9f','#ffd36a'   # silhouette, rim light, windows
def win(x,y,k,w=2.4,h=2.4):return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w}" height="{h}" rx=".8" fill="{WN}"'+(f' class="wi" style="animation-delay:-{k*1.3%6:.1f}s"' if k%3==0 else '')+'/>'
def rim(d,w=.9,o=.6):return f'<path d="{d}" fill="none" stroke="{RM}" stroke-width="{w}" stroke-opacity="{o}" stroke-linecap="round"/>'
def dome(x,g,r,t=None):
    t=t or r*.8;d=f'M{x-r} {g}A{r} {t:.1f} 0 0 1 {x+r} {g}'
    return f'<path d="{d}z" fill="{SI}"/>'+rim(d)+rim(f'M{x} {g-t:.1f}V{g}M{x} {g-t:.1f}Q{x-r*.62:.1f} {g-t*.8:.1f} {x-r*.55:.1f} {g}M{x} {g-t:.1f}Q{x+r*.62:.1f} {g-t*.8:.1f} {x+r*.55:.1f} {g}M{x-r*.86:.1f} {g-t*.5:.1f}H{x+r*.86:.1f}',.6,.35)+''.join(win(x+u*r*.27-1.2,g-4.2,int(x)+n) for n,u in enumerate((-2.7,-1,1,2.7)))
def hab(x,g,w):
    d=f'M{x+5} {g-2}a5 5 0 0 1 0-10h{w-10}a5 5 0 0 1 0 10z'
    return f'<path d="M{x+6} {g-3}v4M{x+w-6} {g-3}v4" stroke="{SI}" stroke-width="2"/><path d="{d}" fill="{SI}"/>'+rim(f'M{x+2} {g-10}a5 5 0 0 1 3-2h{w-10}a5 5 0 0 1 3 2')+''.join(win(x+7+k*6,g-8.4,int(x)+k) for k in range(int((w-12)//6)+1))
def tube(x,g,x2):return f'<rect x="{x}" y="{g-4.5}" width="{x2-x}" height="5" fill="{SI}"/>'+rim(f'M{x} {g-4.5}H{x2}',.8,.4)
def dish(x,g):return f'<path d="M{x-4} {g}L{x} {g-9}L{x+4} {g}z" fill="{SI}"/><g transform="rotate(-38 {x} {g-10})"><path d="M{x-8} {g-11}Q{x} {g-2} {x+8} {g-11}z" fill="{SI}"/>'+rim(f'M{x-8} {g-11}H{x+8}M{x} {g-11}v-5')+f'<circle cx="{x}" cy="{g-16.5}" r="1.3" fill="{WN}" class="wi"/></g>'
def solar(x,g,n):return ''.join(f'<path d="M{x+k*13+5} {g}v-5" stroke="{SI}" stroke-width="1.6"/><path d="M{x+k*13} {g-3}l4-7h9l-4 7z" fill="{SI}"/>'+rim(f'M{x+k*13} {g-3}l4-7h9M{x+k*13+6.5} {g-10}l-4 7M{x+k*13+2} {g-6.5}h9',.6,.5) for k in range(n))
def rocket(x,g):
    d=f'M{x} {g-38}q6 7 6 15v17h-12v-17q0-8 6-15z'
    return f'<path d="M{x-14} {g}h28M{x+12} {g}v-31M{x+17} {g}v-31M{x+12} {g-4}l5-6-5-6 5-6-5-6 5-3M{x+6} {g-22}h6" fill="none" stroke="{SI}" stroke-width="1.5"/><path d="{d}" fill="{SI}"/><path d="M{x-6} {g-15}l-5 9v5h5zM{x+6} {g-15}l5 9v5h-5zM{x-3} {g-6}h6l1.5 4h-9z" fill="{SI}"/>'+rim(f'M{x-6} {g-6}v-17q0-8 6-15M{x-6} {g-15}l-5 9')+f'<circle cx="{x}" cy="{g-24}" r="2" fill="{WN}"/><circle cx="{x+17}" cy="{g-33}" r="1.5" fill="#ff3b5c" class="wi"/>'
def mast(x,g,t=20):return f'<path d="M{x-3} {g}L{x} {g-t}L{x+3} {g}M{x-2} {g-6}h4M{x-1.4} {g-11}h2.8" fill="none" stroke="{SI}" stroke-width="1.3"/><circle cx="{x}" cy="{g-t}" r="1.6" fill="#ff3b5c" class="wi"/>'
def rover(g):return f'<g class="rv"><path d="M0 {g-4}h15l3-4h-3v-2h-9v3h-6zM3 {g-10}v-4h4v2h-3v2z" fill="#ff9a3e"/>'+''.join(f'<circle cx="{c}" cy="{g-2}" r="2.6" fill="#ff9a3e" stroke="{SI}" stroke-width="1.2"/>' for c in(2,8.5,15))+f'<circle cx="18" cy="{g-6.5}" r="1.2" fill="#ffffff"/></g>'
def base(i,w,h):
    g=h-7;q=random.Random(i+40)
    m=[tube(40,g,150)+dome(34,g,19)+hab(66,g,38)+dome(130,g,14)+solar(168,g,4)+mast(236,g,18)+dish(258,g)+rocket(388,g),
       hab(20,g,44)+tube(62,g,120)+dome(108,g,17)+dish(148,g)+rocket(226,g)+solar(262,g,3)+tube(330,g,376)+dome(384,g,20)+hab(322,g,32),
       solar(18,g,3)+tube(76,g,130)+dome(78,g,13)+hab(104,g,40)+mast(166,g,14)+dome(200,g,15,11)+tube(212,g,246)+hab(238,g,34)+dish(292,g)+dome(362,g,24)+mast(400,g,24),
       rocket(30,g)+tube(66,g,126)+dome(72,g,17)+hab(100,g,42)+solar(154,g,2)+dish(262,g)+tube(300,g,372)+dome(306,g,14)+hab(326,g,32)+dome(384,g,21)][i]
    x=0;p=f'M0 {h}V{g+1}'
    while x<w:u=q.randint(16,38);p+=f'q{u/2} {q.uniform(-4,2.5):.1f} {u} 0';x+=u
    return m+f'<path d="{p}V{h}z" fill="{SI}"/>'+(rover(g+5) if i in(1,2) else '')
HAIR=lambda w,h,c:f'<defs><linearGradient id="hr" x2="1" y2="1"><stop stop-color="{c}" stop-opacity=".85"/><stop offset=".45" stop-color="{c}" stop-opacity=".18"/><stop offset="1" stop-color="{c}" stop-opacity=".5"/></linearGradient></defs><rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="0" fill="none" stroke="url(#hr)" stroke-width="1.5"/>'
LC=['#ff5f9e','#29d7f5','#ffb35c','#a06bff']
def ico(n,x,y,c,s=1):return f'<path transform="translate({x} {y}) scale({s})" fill="{c}" fill-rule="evenodd" d="{ICONS[n]}"/>'
def arcs(langs,cx,cy,r,sw,cols,gap,extra=''):
    s='';o=0
    for (_,p),c in zip(langs,cols):
        s+=f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="{sw}" pathLength="100" stroke-dasharray="{max(p-gap,.5):.2f} {100-max(p-gap,.5):.2f}" stroke-dashoffset="{-o:.2f}" transform="rotate(-90 {cx} {cy})" {extra}/>';o+=p
    return s
def neon(d,c,t,w=2.2):return ''.join(f'<path d="{d}" fill="none" stroke="{k}" stroke-width="{v}" stroke-opacity="{o}" stroke-linejoin="round" stroke-linecap="round"/>' for k,v,o in((c,w*5,.14),(c,w*2.6,.32),(t,w,1)))
def mark():return f'<g transform="translate(274 56) scale(5.6)">{neon(ICONS["github"],"#ff9a3d","#ffe0a8",.36)}</g>'
def donut(langs):return arcs(langs,332,116,46,24,LC,4,'stroke-opacity=".16"')+arcs(langs,332,116,46,14,LC,4,'stroke-opacity=".4"')+arcs(langs,332,116,46,6,['#ffc2dc','#c8fbff','#ffe0a8','#e2d2ff'],4)+'<circle cx="332" cy="116" r="27" fill="none" stroke="#c8fbff" stroke-width="1.6" stroke-dasharray="3 7" class="o2" style="transform-origin:332px 116px"/>'
def badge(x,y,k):return f'<circle cx="{x}" cy="{y}" r="24" fill="{LC[k%4]}" opacity=".13"/><circle cx="{x}" cy="{y}" r="19" fill="{LC[k%4]}" opacity=".16"/>'
def ring(x,y):
    r=lambda w,o,c:f'<circle cx="{x}" cy="{y}" r="44" fill="none" stroke="{c}" stroke-width="{w}" stroke-opacity="{o}"/>'
    return r(16,.13,'#a06bff')+r(9,.32,'#a06bff')+r(3,1,'#e2d2ff')+f'<circle cx="{x}" cy="{y}" r="44" fill="none" stroke="#ffd36b" stroke-width="5" stroke-linecap="round" pathLength="100" stroke-dasharray="14 86" class="o1" style="transform-origin:{x}px {y}px"/><path d="M139 46V158M281 46V158" stroke="#e2d2ff" stroke-opacity=".35"/>'


def info(i,st):
    s='' if i==3 else T(24,40,NAMES[i],'chakra',22,'#fff')
    if i==0:
        s+=mark()
        for k,(n,l,v) in enumerate(st['rows']):
            y=74+k*25;s+=ico(n,24,y-13,'#ffc2dc')+T(50,y,l,'chakra',16,'#ffe3f2')+T(206,y,str(v),'chakra',17,'#fff','end')
    if i==1:
        s+=donut(st['langs'])
        for k,((n,p),c) in enumerate(zip(st['langs'],LC)):
            y=80+k*29;s+=f'<rect x="24" y="{y-12}" width="14" height="14" fill="{c}"/>'+T(48,y,n,'chakra',16.5,'#ffe3f2')+T(190,y,f'{p:.0f}%','chakra',16.5,'#fff','end')
    if i==2:
        for k,(d,n) in enumerate(TECH):
            r,c=divmod(k,4);x=(62 if r==0 else 111)+c*98.5;y=78+r*67
            s+=f'<g class="tk1" style="animation-delay:{k*.16:.2f}s">'+badge(x,y,k)+f'<g transform="translate({x-15} {y-15}) scale(1.25)" fill="#fff"><path d="{d}"/></g></g>'+T(x,y+34,n,'chakra',14,'#ffe3f2','middle')
    if i==3:
        s+=ring(210,82)
        for x,(v,l,u) in zip((70,210,347),st['streaks']):
            m=x==210;s+=T(x,93,str(v),'chakra',34,'#fff','middle')+T(x,152 if m else 126,l,'chakra',15.5,'#ffd36b' if m else '#ffe3f2','middle')+T(x,174 if m else 148,u,'chakra',13.5,'#e0b4d4','middle')
    return s


def card(i,st):
    w,h=420,214
    return (f'<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="#12041f"/><stop offset=".62" stop-color="#3d0b46"/><stop offset="1" stop-color="#8a1c4a"/></linearGradient></defs><rect width="{w}" height="{h}" fill="url(#g)"/>'
            +base(i,w,h)+HAIR(w,h,K[[2,1,0,3][i]][0])+info(i,st))


CARD_CSS='.tk1{animation:t1 4.5s ease-in-out infinite}@keyframes t1{0%,30%,100%{transform:none}12%{transform:translateY(-4px)}}.o1{animation:o1 6s linear infinite}@keyframes o1{to{transform:rotate(360deg)}}.o2{animation:o1 30s linear infinite}.o3{animation:o1 40s linear infinite reverse}'+'.rv{animation:rv 60s linear infinite}@keyframes rv{from{transform:translateX(-24px)}to{transform:translateX(424px)}}.wi{animation:wi 6s ease-in-out infinite}@keyframes wi{50%{opacity:.15}}'


def ticker(msg):
    h,L=112,len(msg)*30
    b=f'<rect width="{W}" height="{h}" fill="#1a0a10"/><g class="tk">'+''.join(f'<text x="{x}" y="75" class="monob" font-size="52" fill="{c}" textLength="{L}" lengthAdjust="spacingAndGlyphs" xml:space="preserve">{msg}</text>' for x,c in((20,'#ff9a3d'),(20+L,'#ff5f9e')))
    b+=f'</g><defs><pattern id="led" width="4" height="4" patternUnits="userSpaceOnUse"><path fill-rule="evenodd" d="M0 0h4v4h-4zM2 .4a1.6 1.6 0 1 0 0 3.2 1.6 1.6 0 1 0 0-3.2z" fill="#0c0314"/></pattern></defs><rect width="{W}" height="{h}" fill="url(#led)"/>'+HAIR(W,h,'#ff5f9e')
    return b,f'text{{white-space:pre}}.tk{{animation:tk 34s linear infinite}}@keyframes tk{{to{{transform:translateX(-{L}px)}}}}'


def summary(user,days,commits):
    """Numbers shown on the cards."""
    fmt=lambda d:f'{MN[d.month-1]} {d.day}'
    span=lambda s:'' if not s[0] else fmt(s[1]) if s[1]==s[2] else f'{fmt(s[1])} to {fmt(s[2])}'
    current,longest=streaks(days)
    first=min((d for d,n in days.items() if n),default=max(days))
    langs={}
    for item in user['contributionsCollection']['commitContributionsByRepository']:
        repo=item['repository'];lang=repo['primaryLanguage']
        if lang and not repo['isPrivate'] and repo['name']!=user['login']:  # skip this profile repo
            langs[lang['name']]=langs.get(lang['name'],0)+item['contributions']['totalCount']
    whole=sum(langs.values())
    return dict(
        rows=[('star','Total stars',sum(r['stargazerCount'] for r in user['repositories']['nodes'])),('commit','Total commits',commits),
              ('pr','Pull requests',user['pullRequests']['totalCount']),('issue','Issues',user['issues']['totalCount']),
              ('repo','Contributed to',user['repositoriesContributedTo']['totalCount'])],
        langs=[(n,100*c/whole) for n,c in sorted(langs.items(),key=lambda kv:-kv[1])[:4]],
        streaks=[(sum(days.values()),'Total',f'since {MN[first.month-1]} {first.year}'),(current[0],'Current streak',span(current)),(longest[0],'Longest streak',span(longest))])


def main(out):
    user,days,commits=fetch(os.environ['LOGIN'])
    today=max(days);sunday=today-timedelta(days=(today.weekday()+1)%7+52*7)  # same 53 columns as the GitHub calendar
    year=[(d,days.get(d,0),i//7,i%7) for i in range((today-sunday).days+1) for d in [sunday+timedelta(days=i)]]
    st=summary(user,days,commits)
    active=sum(n>0 for _,n,_,_ in year);peak=max(year,key=lambda d:d[1]);best=streaks({d:n for d,n,_,_ in year})[1][0]
    msg='   *   '.join([f'{sum(n for _,n,_,_ in year)} CONTRIBUTIONS',f'{active} ACTIVE DAYS',f'BEST STREAK {best} DAYS',f'PEAK {MN[peak[0].month-1].upper()} {peak[0].day} WITH {peak[1]}','DEEPSKYNORTH.COM',''])
    os.makedirs(out,exist_ok=True)
    for light in (False,True):
        save(out,'hero',W,H,hero(year,light),HERO_CSS,'LANGZHIBO: a neon city on Mars where each tower is a day of contributions',light,HM)
        for i,name in enumerate(FILES):save(out,name,420,214,card(i,st),CARD_CSS,NAMES[i],light,CM)
        body,css=ticker(msg);save(out,'activity',W,112,body,css,msg.strip(' *'),light,TM)


if __name__ == "__main__":
    main(sys.argv[1])
