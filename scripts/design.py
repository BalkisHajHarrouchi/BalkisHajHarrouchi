"""Generate the original, dependency-free Neural Atelier visual system."""
from pathlib import Path
from math import sin, cos, pi, sqrt
import random
from html import escape

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)

C = dict(bg="#15131C", panel="#1C1925", ivory="#F8F2E9", muted="#BBB4C8", lavender="#C4B5FD", peach="#F3BBA5", line="#373043", purple="#8976B2")
FONT = "Arial, Helvetica, sans-serif"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "'Courier New', monospace"

def svg(w,h,body,title,description):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>{body}</svg>\n'

def txt(x,y,content,size=18,color=None,weight=400,font=FONT,extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{color or C["ivory"]}" {extra}>{escape(content)}</text>'

def line(x1,y1,x2,y2,stroke=None,extra=""):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{stroke or C["line"]}" fill="none" {extra}/>'

def circle(x,y,r,fill,extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'

def poly(points,fill,extra=""):
    return '<polygon points="' + ' '.join(f'{x:.1f},{y:.1f}' for x,y in points) + f'" fill="{fill}" {extra}/>'

def base(w,h):
    return f'<rect width="{w}" height="{h}" rx="18" fill="{C["bg"]}"/><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" stroke="{C["line"]}"/>'

def star(x,y,s,stroke=None):
    return line(x-s,y,x+s,y,stroke or C["lavender"]) + line(x,y-s,x,y+s,stroke or C["lavender"])

def orb(cx,cy,scale=1):
    """Triangulated, sculptural sphere in an orbital field; no portrait claim."""
    rng=random.Random(27)
    out=f'<g transform="translate({cx} {cy}) scale({scale})">'
    # Interrupted orbital paths, in front of a quiet, stippled field.
    for i in range(17):
        ang=i*11-55
        out+=f'<ellipse rx="{100+i*4.2:.1f}" ry="{41+i*1.8:.1f}" transform="rotate({ang})" stroke="{C["lavender"]}" stroke-width=".8" opacity="{.13+(i%3)*.035}" fill="none"/>'
    out+='<circle r="126" stroke="#51445F" fill="none" stroke-dasharray="2 9"/>'
    # 3D triangulated surface, face-wise depth ordering.
    pts=[(0,0,1),(0,0,-1)]
    for j in range(1,8):
        phi=pi*j/8
        for k in range(16):
            a=2*pi*(k+0.5*(j%2))/16
            pts.append((sin(phi)*cos(a),sin(phi)*sin(a),cos(phi)))
    rings=[[2+(j-1)*16+k for k in range(16)] for j in range(1,8)]
    faces=[]
    for k in range(16):
        q=(k+1)%16
        faces.append((0,rings[0][k],rings[0][q]))
        faces.append((1,rings[-1][q],rings[-1][k]))
        for j in range(6):
            a,b=rings[j][k],rings[j][q]
            c,d=rings[j+1][k],rings[j+1][q]
            faces.extend([(a,b,c),(b,c,d)])
    def rot(p):
        x,y,z=p
        a=.48; x,z=x*cos(a)+z*sin(a),-x*sin(a)+z*cos(a)
        a=-.29; y,z=y*cos(a)-z*sin(a),y*sin(a)+z*cos(a)
        return x,y,z
    P=[rot(p) for p in pts]
    palette=['#302A48','#42355C','#584675','#756098','#9D87C0','#C1AFE2','#E3D6F3','#F3BBA5','#FAE6D3']
    for f in sorted(faces,key=lambda f:sum(P[i][2] for i in f)/3):
        pp=[P[i] for i in f]
        if sum(z for x,y,z in pp)<0: continue
        x,y,z=[sum(p[i] for p in pp)/3 for i in range(3)]
        lum=max(0,min(.999, .50+.40*(-x-y)/sqrt(2)+.13*z+rng.uniform(-.14,.14)))
        color=palette[int(lum*len(palette))]
        out+=poly([(p[0]*93,p[1]*93) for p in pp],color,'stroke="#1E182B" stroke-opacity=".40" stroke-width=".8"')
    # Deliberate accent facets and orbital satellites, not random flashing.
    for x,y,r,k in [(-123,34,4,'peach'),(95,-80,5,'lavender'),(148,18,3,'peach'),(-52,-132,3,'ivory')]:
        out+=circle(x,y,r+6,'none',f'stroke="{C[k]}" opacity=".35"')
        out+=circle(x,y,r,C[k])
    out+=f'<g><circle cx="0" cy="-126" r="3" fill="{C["peach"]}"/><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="24s" repeatCount="indefinite"/></g>'
    out+='</g>'
    return out

def hero():
    w,h=1000,354
    b=base(w,h)
    b+='<defs><radialGradient id="ambient"><stop stop-color="#403153" stop-opacity=".72"/><stop offset="1" stop-color="#15131C" stop-opacity="0"/></radialGradient><clipPath id="frame"><rect x="2" y="2" width="996" height="350" rx="16"/></clipPath></defs>'
    b+='<g clip-path="url(#frame)"><circle cx="798" cy="175" r="260" fill="url(#ambient)"/>'
    rng=random.Random(12)
    for i in range(125):
        x=rng.randint(550,990); y=rng.randint(9,347)
        b+=circle(x,y,rng.choice([.6,.8,1.1]),C['muted'],f'opacity="{rng.uniform(.10,.30):.2f}"')
    b+=orb(791,172,1.02)
    b+='</g>'
    b+=line(42,53,552,53,C['line'])
    b+=circle(46,32,3,C['peach'])
    b+=txt(58,36,'NEURAL ATELIER',15,C['lavender'],700,MONO,'letter-spacing="3"')
    b+=txt(42,112,'Balkis',61,C['ivory'],400,SERIF,'letter-spacing="-2.5"')
    b+=txt(40,170,'Haj Harrouchi',58,C['ivory'],400,SERIF,'letter-spacing="-2"')
    b+=txt(45,214,'AI & SOFTWARE ENGINEER',20,C['lavender'],700,FONT,'letter-spacing="1.8"')
    b+=txt(45,257,'From raw data to intelligent, reliable systems.',20,C['muted'])
    b+=line(45,292,552,292,C['line'])
    b+=txt(45,316,'TUNISIA  /  AI SYSTEMS  /  SOFTWARE',14,C['peach'],400,MONO,'letter-spacing=".7"')
    return svg(w,h,b,'Balkis Haj Harrouchi, AI and Software Engineer','Neural Atelier: a warm ivory name mark and a geometric lavender neural sphere on a dark background.')

def map_art():
    w,h=1000,420
    b=base(w,h)
    b+=txt(38,39,'ENGINEERING UNIVERSE',16,C['lavender'],700,MONO,'letter-spacing="2"')
    b+=line(38,57,962,57)
    specs=[
      (34,83,'AI & MODELS','ML / DL','NLP · model evaluation','lavender'),
      (34,194,'RETRIEVAL','Hybrid RAG','Reranking · query rewriting','lavender'),
      (34,305,'AGENTIC SYSTEMS','LangGraph','Tools · workflow orchestration','peach'),
      (676,83,'BACKEND & DATA','FastAPI · SQL','PostgreSQL · pgvector','peach'),
      (676,194,'APPLICATIONS','Angular · React','TypeScript · UI integration','lavender'),
      (676,305,'PRODUCTION','Docker · Redis','Async jobs · auth · evaluation','peach')
    ]
    # Routes drawn beneath nodes; solid curves show thematic connections, dotted indicate overlap.
    for i,(x,y,k,t,desc,col) in enumerate(specs):
        left=x<500; a=324 if left else 676; z=430 if left else 570; endy=y+40
        b+=f'<path d="M{a} {endy} C{(a+z)//2} {endy} {(a+z)//2} 237 {z} 237" fill="none" stroke="{C[col]}" stroke-width="1.75" opacity=".62"/>'
        b+=circle(a,endy,3,C[col])
    for r in (83,95,105):
        b+=f'<circle cx="500" cy="237" r="{r}" fill="none" stroke="#51445F" stroke-dasharray="2 7" opacity=".6"/>'
    b+=f'<circle cx="500" cy="237" r="70" fill="#292136" stroke="{C["lavender"]}" stroke-width="1.5"/>'
    b+=txt(500,231,'AI',31,C['ivory'],400,SERIF,'text-anchor="middle"')
    b+=txt(500,254,'SYSTEMS',13,C['lavender'],700,MONO,'letter-spacing="1.3" text-anchor="middle"')
    for x,y,k,t,d,col in specs:
        b+=f'<rect x="{x}" y="{y}" width="290" height="80" rx="6" fill="{C["panel"]}" stroke="{C["line"]}"/><rect x="{x}" y="{y}" width="4" height="80" rx="2" fill="{C[col]}"/>'
        b+=txt(x+16,y+19,k,12,C[col],700,MONO,'letter-spacing=".7"')
        b+=txt(x+16,y+44,t,20,C['ivory'],700)
        b+=txt(x+16,y+65,d,15,C['muted'])
    return svg(w,h,b,'Engineering universe','Six interconnected domains: machine learning, retrieval and RAG, agentic systems, backend and data, applications and production engineering.')

def signature():
    w,h=1000,108
    b=base(w,h)
    b+=star(50,54,11,C['peach'])
    b+=txt(82,63,'Curiosity, translated into code.',29,C['ivory'],400,SERIF)
    b+=txt(955,59,'BALKIS H.',15,C['lavender'],700,MONO,'text-anchor="end" letter-spacing="2"')
    return svg(w,h,b,'Curiosity, translated into code','Neural Atelier signature.')

def emblem():
    w=h=420
    b=f'<rect width="{w}" height="{h}" rx="210" fill="{C["bg"]}"/>'
    b+=orb(210,210,1.12)
    return svg(w,h,b,'Neural Atelier geometric emblem','An abstract faceted neural sphere. This is not a portrait.')

if __name__=="__main__":
    for name,contents in [('hero',hero()),('engineering-universe',map_art()),('signature',signature()),('emblem',emblem())]:
        (ASSETS/f'{name}.svg').write_text(contents,encoding='utf-8')

def flagship():
    w,h=1000,210
    b=base(w,h)
    b+=txt(36,37,'OPPORTUNITY INTELLIGENCE  /  SYSTEM FLOW',15,C["lavender"],700,MONO,'letter-spacing="1.3"')
    b+=line(36,54,964,54)
    stages=[('Document intake','PDF · DOCX · PPTX','peach'),('Hybrid retrieval','Semantic + keyword','lavender'),('Agent workflows','Match · adapt','lavender'),('Validated results','Review · dashboard','peach')]
    for i,(a,d,k) in enumerate(stages):
        x=36+i*238
        b+=f'<rect x="{x}" y="73" width="212" height="100" rx="7" fill="{C["panel"]}" stroke="{C["line"]}"/>'
        # One original line icon per stage.
        ix=x+16; iy=86; cl=C[k]
        if i==0:
            b+=f'<path d="M{ix} {iy} h14 l6 6 v18 h-20 z M{ix+14} {iy} v6 h6 M{ix+4} {iy+13} h12 M{ix+4} {iy+18} h10" fill="none" stroke="{cl}" stroke-width="1.5"/>'
        elif i==1:
            b+=circle(ix+10,iy+10,8,'none',f'stroke="{cl}" stroke-width="1.5"')+line(ix+16,iy+16,ix+24,iy+24,cl,'stroke-width="2"')
        elif i==2:
            for a1,a2 in [((0,10),(12,0)),((0,10),(12,23)),((12,0),(25,10)),((12,23),(25,10))]:
                b+=line(ix+a1[0],iy+a1[1],ix+a2[0],iy+a2[1],cl)
            for a1,a2 in [(0,10),(12,0),(12,23),(25,10)]: b+=circle(ix+a1,iy+a2,2.8,cl)
        else:
            b+=f'<path d="M{ix} {iy+12} l7 7 14 -15" stroke="{cl}" fill="none" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
        b+=txt(x+16,137,a,19,C['ivory'],700)
        b+=txt(x+16,158,d,15,C['muted'])
        if i<3:
            b+=line(x+212,123,x+237,123,C[k],'stroke-width="1.5"')
            b+=poly([(x+237,123),(x+231,119),(x+231,127)],C[k])
    b+=txt(36,192,'Asynchronous processing  ·  deterministic checks  ·  access control',14,C['muted'],400,MONO)
    return svg(w,h,b,'Intelligent Opportunity Management Platform','High-level system flow through document intake, hybrid retrieval, agent workflows and validated results.')

if __name__=="__main__":
    (ASSETS/"flagship.svg").write_text(flagship(),encoding="utf-8")
