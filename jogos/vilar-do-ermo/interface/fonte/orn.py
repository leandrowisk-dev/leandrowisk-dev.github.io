import math,random,json,subprocess,os
def fio(pts,w,fecha=False,fill='#fff'):
    """traço de largura variável (pena). pts=[(x,y)], w=lista ou função de 0..1"""
    n=len(pts);L=[];R=[]
    for i,(x,y) in enumerate(pts):
        a=pts[max(0,i-1)];b=pts[min(n-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];l=math.hypot(dx,dy) or 1
        ww=(w(i/(n-1)) if callable(w) else w)/2;L.append((x-dy/l*ww,y+dx/l*ww));R.append((x+dy/l*ww,y-dx/l*ww))
    P=L+R[::-1];return '<path fill="%s" d="M%sZ"/>'%(fill,'L'.join('%.1f,%.1f'%p for p in P))
def bez(p0,p1,p2,p3,n=30):
    o=[]
    for i in range(n+1):
        t=i/n;u=1-t;o.append(tuple(u**3*a+3*u*u*t*b+3*u*t*t*c+t**3*d for a,b,c,d in zip(p0,p1,p2,p3)))
    return o
def voluta(x,y,r,ang,sent=1,voltas=1.6,n=70):
    """começa no raio r em ang e enrola para o centro (x,y)"""
    return [(x+math.cos(ang+sent*t*voltas*2*math.pi)*r*(1-t)**.85,y+math.sin(ang+sent*t*voltas*2*math.pi)*r*(1-t)**.85) for t in[i/n for i in range(n+1)]]
def folha(x,y,l,ang,larg=.42,fill='#fff'):
    c,s=math.cos(ang),math.sin(ang);f=lambda a,b:(x+(a*c-b*s)*l,y+(a*s+b*c)*l)
    p=[f(0,0),f(.18,larg*.9),f(.62,larg*.8),f(1,0),f(.62,-larg*.35),f(.2,-larg*.5)]
    return '<path fill="%s" d="M%.1f,%.1fC%.1f,%.1f %.1f,%.1f %.1f,%.1fC%.1f,%.1f %.1f,%.1f %.1f,%.1fZ"/>'%((fill,)+tuple(v for q in p+[p[0]] for v in q))
def ramo(x,y,ang,l,sent,r,w0,fill='#fff',folhas=3):
    """gavinha: haste curva que acaba em voluta, com folhas"""
    ex,ey=x+math.cos(ang)*l,y+math.sin(ang)*l
    cx,cy=ex-math.sin(ang)*r*sent,ey+math.cos(ang)*r*sent
    a0=math.atan2(ey-cy,ex-cx);v=voluta(cx,cy,r,a0,sent)
    k=l*.45;b=bez((x,y),(x+math.cos(ang-.25*sent)*k,y+math.sin(ang-.25*sent)*k),(ex-math.cos(ang)*k*.7,ey-math.sin(ang)*k*.7),(ex,ey),24)
    pts=b+v[1:];s=fio(pts,lambda t:w0*(1-t*.72),fill=fill);cx2,cy2=v[-1];s+='<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>'%(cx2,cy2,w0*.75,fill)
    for i in range(folhas):
        q=b[int(6+i*16/max(1,folhas-1)) if folhas>1 else 14];s+=folha(q[0],q[1],r*.75,ang-sent*(1.0-.1*i),fill=fill)
    return s
def osso(x0,y0,x1,y1,w,fill='#fff'):
    a=math.atan2(y1-y0,x1-x0);l=math.hypot(x1-x0,y1-y0);n=24
    pts=[(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n) for i in range(n+1)]
    s=fio(pts,lambda t:w*(.62+.5*abs(2*t-1)**2.4),fill=fill)
    for (x,y,d) in((x0,y0,1),(x1,y1,-1)):
        for k in(-1,1):s+='<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>'%(x-math.sin(a)*k*w*.36,y+math.cos(a)*k*w*.36,w*.42,fill)
    return s
def anel(cx,cy,r0,r1,fill='#fff'):
    return f'<path fill="{fill}" fill-rule="evenodd" d="M{cx-r1},{cy}a{r1},{r1} 0 1 0 {2*r1},0a{r1},{r1} 0 1 0 {-2*r1},0ZM{cx-r0},{cy}a{r0},{r0} 0 1 0 {2*r0},0a{r0},{r0} 0 1 0 {-2*r0},0Z"/>'
def disco(cx,cy,r,fill='#fff'): return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>'
def lobos(cx,cy,r,n,rr,rot=0,fill='#fff'):
    return ''.join(disco(cx+math.cos(rot+2*math.pi*i/n)*r,cy+math.sin(rot+2*math.pi*i/n)*r,rr,fill) for i in range(n))
def poli(cx,cy,r,n,rot=0,fill='#fff'):
    return f'<polygon fill="{fill}" points="'+' '.join('%.1f,%.1f'%(cx+math.cos(rot+2*math.pi*i/n)*r,cy+math.sin(rot+2*math.pi*i/n)*r) for i in range(n))+'"/>'
def ret(x,y,w,h,r=0,fill='#fff'): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"/>'
def moldura(w,h,m,e,r=0,fill='#fff'):
    return f'<rect x="{m+e/2}" y="{m+e/2}" width="{w-2*m-e}" height="{h-2*m-e}" rx="{r}" fill="none" stroke="{fill}" stroke-width="{e}"/>'
def ogiva(cx,base,larg,alt,fill='#fff',k=1.0):
    """porta em arco quebrado: base em y=base, arco nasce em base-alt"""
    x0,x1=cx-larg/2,cx+larg/2;y=base-alt;R=larg*k
    return f'<path fill="{fill}" d="M{x0},{base}L{x0},{y}A{R},{R} 0 0 1 {cx},{y-math.sqrt(max(R*R-(R-larg/2)**2,1)):.1f}A{R},{R} 0 0 1 {x1},{y}L{x1},{base}Z"/>'
def gerar(J,pasta='masc'):
    os.makedirs(pasta,exist_ok=True);json.dump(J,open('m.json','w'))
    subprocess.run(['node','masc.js','m.json',pasta],check=True,env={**os.environ,'NODE_PATH':subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip()})
