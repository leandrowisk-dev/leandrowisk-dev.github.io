import math,random,numpy as np
from PIL import Image
from relevo import *; from orn import *
M=lambda n:ler(f'masc/{n}.png')
ESC={**MAT['prata'],'c':'#33373c','f':'#08090b'}
def junta(cam):
    R=np.zeros_like(cam[0][0]);A=np.zeros_like(cam[0][1])
    for rgb,a in cam: a=np.clip(a,0,1);R=rgb*a[...,None]+R*(1-a[...,None]);A=a+A*(1-a)
    return R/np.maximum(A,1e-4)[...,None],A
def rel(m,mat,larg,alt,perf='redondo',**k): return acender(chanfro(m,larg,perf)*alt,m,mat,**k),m
def som(a,dy=3,s=3,k=.9): return np.zeros(a.shape+(3,),np.float32),np.clip(g(nd.shift(a,(dy,0),order=1),s)*k,0,1)
def sp(l,n,s=(0,4,5,.7)): salvar(*junta(l),f'arte/{n}.png',s)
# contorno da laje: 240, cantos côncavos
laj=lambda m,r,w=240,h=240:f'<path fill="#fff" d="M{m+r},{m}H{w-m-r}A{r},{r} 0 0 0 {w-m},{m+r}V{h-m-r}A{r},{r} 0 0 0 {w-m-r},{h-m}H{m+r}A{r},{r} 0 0 0 {m},{h-m-r}V{m+r}A{r},{r} 0 0 0 {m+r},{m}Z"/>'
J={'laje':dict(w=240,h=240,s=laj(12,22)),
 'laje_f':dict(w=240,h=240,s=laj(26,18).replace('fill="#fff"','fill="none" stroke="#fff" stroke-width="3"')),
 'laje_o':dict(w=240,h=240,s=osso(34,12,206,12,17)+osso(34,228,206,228,17)),
 'laje_o2':dict(w=240,h=240,s=osso(34,12,206,12,13)+osso(34,228,206,228,13)+osso(12,34,12,206,13)+osso(228,34,228,206,13)),
 'espinha':dict(w=60,h=200,s=''.join(f'<path fill="#fff" d="M14,{y+6}C22,{y-2} 38,{y-2} 46,{y+6}L58,{y+13}L45,{y+22}C40,{y+30} 20,{y+30} 15,{y+22}L2,{y+13}Z"/>' for y in range(4,200,40))),
 'costela':dict(w=240,h=100,s=fio(bez((236,30),(170,0),(90,14),(10,84)),lambda t:22*(1-t*.55))+disco(232,30,13)),
 'gema':dict(w=64,h=64,s='<path fill="#fff" d="M32,4L58,32L32,60L6,32Z"/>'),
 }
gerar(J)
m=M('laje');f=M('laje_f');o=M('laje_o');o2=M('laje_o2')
Y,X=np.mgrid[0:240,0:240].astype(np.float32);cen=(np.clip((nd.distance_transform_edt(m>.5)-15)/26,0,1)**.8*(1.08-.35*np.abs(Y-112)/100))[...,None]
VER=np.array([.08,.52,.40]);n0=np.zeros((240,240,3),np.float32)
base=lambda k=1.:np.clip(acender(chanfro(m,8)*6,m,ESC,seed=4,asperez=None) if 0 else acender(chanfro(m,8)*6,m,ESC,seed=4),0,1)*k
sp([(base(),m),(n0,f*.55)],'c_laje')
sp([(base(1.32)+np.array([.02,.07,.06]),m),(n0,f*.6)],'c_laje_tocada')
sp([(base(.55),m*.85),(n0,f*.4)],'c_laje_fechada',(0,2,2,.4))
sp([(base()+cen*VER*.36,m),som(o,3,3,.95),rel(o,'osso',7,9,seed=5)],'c_laje_viva')          # aba aberta
sp([(base()+cen*VER*.27,m),som(o2,3,3,.95),rel(o2,'osso',6,8,seed=5)],'c_laje_escolhida')    # carta escolhida
sp([rel(M('espinha'),'osso',12,13,seed=6)],'c_espinha',(0,3,3,.7))
sp([rel(M('costela'),'osso',10,11,seed=7)],'c_costela',(0,3,3,.7))
c=np.concatenate([M('costela')]);sp([(acender(chanfro(c,10)*11,c,'osso',seed=7)*np.array([.30,.34,.36]),c)],'c_costela_apagada',(0,3,3,.5))
gm=M('gema');V=np.broadcast_to(cor('#2fe0a8'),(64,64,3))
sp([(np.clip(acender(chanfro(gm,14)*12,gm,'prata',seed=2,cor_mapa=V)*1.25,0,1),gm)],'c_grau',(0,1,3,.8));sp([(acender(chanfro(gm,8)*-5+5,gm,ESC,seed=2)*.6,gm)],'c_grau_vazio',(0,1,1,.5))
O=np.broadcast_to(cor('#ffb93a'),(64,64,3));sp([(np.clip(acender(chanfro(gm,14)*12,gm,'ouro',seed=2,cor_mapa=O)*1.2,0,1),gm)],'c_grau_peca',(0,1,3,.8))
# carrega: placa em nove, com os enfeites nas pontas
im=Image.open('arte/c_placa.png');print(im.size)
for n,k in(('c_placa_tocada',.84),('c_placa_fechada',.42)):
    a=np.asarray(im).astype(np.float32)/255;l=(a[...,:3]*[.3,.6,.1]).sum(-1,keepdims=True);a[...,:3]=np.clip((a[...,:3] if k>.5 else lerp(a[...,:3],l,.8))*k,0,1);Image.fromarray((a*255).astype(np.uint8)).save(f'arte/{n}.png')
if __name__=='__main__':
    import sys
    if 'mapa' not in sys.argv: raise SystemExit
    W,H=1832,1244;S=W/868;px=lambda x,y:((x-18)*S,(y-24)*S*H/(548*S))
    r=random.Random(7)
    L=lambda P:[px(*p) for p in P]
    def suave(P,n=14):
        P=L(P);o=[]
        for i in range(len(P)-1):
            a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
            for k in range(n):
                t=k/n;o.append(tuple(.5*((2*b[j])+(-a[j]+c[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(-a[j]+3*b[j]-3*c[j]+d[j])*t**3) for j in(0,1)))
        return o+[P[-1]]
    rio=[(0,330),(120,334),(235,334),(330,341),(428,347),(530,340),(634,343),(760,336),(900,345)]
    est=[[(428,513),(330,490),(300,472),(265,446),(200,446),(200,390),(235,345),(236,250),(235,160)],[(428,513),(428,430),(428,300),(428,197)],[(345,160),(428,195),(498,240),(545,250),(585,234),(638,236)],[(428,513),(520,465),(600,410),(640,375),(634,330),(634,300),(638,236)],[(122,160),(100,210),(130,280),(190,300),(236,302)],[(200,446),(156,508)]]
    ruas=[[(x,72),(x+r.uniform(-4,4),160),(x+r.uniform(-4,4),252)] for x in(148,195,235,275,318)]+[[(123,y),(235,y+r.uniform(-4,4)),(345,y+r.uniform(-3,3))] for y in(87,125,160,200,238)]+[[(585,234),(700,243),(755,235)],[(545,250),(550,288),(585,268),(588,236)],[(634,300),(692,302),(728,285),(735,238)]]
    casas=[]
    livre=[]
    for P in ruas+est[4:5]:
        for a,b in zip(P,P[1:]):
            d=math.hypot(b[0]-a[0],b[1]-a[1]);q=6
            while q<d-4:
                t=q/d;an=math.atan2(b[1]-a[1],b[0]-a[0])
                for sd in(-1,1):
                    x=a[0]+(b[0]-a[0])*t-math.sin(an)*sd*10.5;y=a[1]+(b[1]-a[1])*t+math.cos(an)*sd*10.5
                    if P in est or r.random()<.12 or any(math.hypot(x-u,y-v)<11.5 for u,v,*_ in casas) or math.hypot(x-235,y-160)<30 or math.hypot(x-638,y-236)<26: continue
                    casas.append((x,y,r.uniform(8,11.5),r.uniform(7,9),an+r.uniform(-.1,.1)))
                q+=r.uniform(12,15)
    for a in(-2.6,-1.7,-.8,.35,2.5): casas.append((200+math.cos(a)*34,446+math.sin(a)*32,12,9,a))
    esc=''.join
    def casa(c,k):
        x,y=px(c[0],c[1]);w,h=c[2]*S*k,c[3]*S*k;return f'<rect x="{-w/2:.1f}" y="{-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" transform="translate({x:.1f},{y:.1f}) rotate({math.degrees(c[4]):.1f})" fill="#fff"/>'
    def cume(c):
        x,y=px(c[0],c[1]);w,h=c[2]*S,c[3]*S;return f'<rect x="{-w/2:.1f}" y="{-1.5:.1f}" width="{w:.1f}" height="3" transform="translate({x:.1f},{y:.1f}) rotate({math.degrees(c[4]):.1f})" fill="#fff"/>'
    ocup=[p for P in est+ruas+[rio] for p in [ (a[0]+(b[0]-a[0])*k/8,a[1]+(b[1]-a[1])*k/8) for a,b in zip(P,P[1:]) for k in range(9)]]
    arv=[]
    for cx,cy,sx,sy,n in((480,110,60,40,46),(760,120,70,50,60),(330,410,60,30,34),(650,470,120,50,86),(70,400,40,60,34),(520,390,50,24,26),(800,420,40,50,34),(60,60,30,40,20),(330,540,50,14,14),(560,150,34,24,18)):
        for _ in range(n):
            x,y=r.gauss(cx,sx*.6),r.gauss(cy,sy*.6)
            if 24<x<880 and 34<y<566 and all(math.hypot(x-u,y-v)>17 for u,v in ocup) and all(math.hypot(x-u,(y-v)*1.4)>8.5 for u,v in arv) and math.hypot(x-428,y-513)>58: arv.append((x,y))
    arv.sort(key=lambda p:p[1])
    def pinho(p):
        x,y=px(*p);h=r.uniform(20,30);w=h*.36;return f'<path fill="#fff" d="M{x},{y-h}L{x+w*.62},{y-h*.5}L{x+w*.36},{y-h*.5}L{x+w},{y-h*.08}H{x+2}V{y+3}H{x-2}V{y-h*.08}H{x-w}L{x-w*.36},{y-h*.5}L{x-w*.62},{y-h*.5}Z"/>'
    mur=lambda c,rx,ry,n:''.join(disco(*px(c[0]+math.cos(i*2*math.pi/n)*rx,c[1]+math.sin(i*2*math.pi/n)*ry),9) for i in range(n))
    mx,my=px(428,513)
    abadia=f'<g transform="translate({mx},{my-10})">'+ret(-58,-34,116,16)+ret(-58,-34,16,70)+ret(42,-34,16,70)+ret(-58,22,116,16)+ret(-74,-62,40,40)+'</g>'
    gerar({'m_rio':dict(w=W,h=H,s=fio(suave(rio),lambda t:64+10*math.sin(t*22))),
     'm_est':dict(w=W,h=H,s=''.join(fio(suave(P),15) for P in est)),'m_rua':dict(w=W,h=H,s=''.join(fio(suave(P,6),9) for P in ruas)+disco(*px(235,160),46)+disco(*px(638,236),36)+disco(*px(634,310),30)+disco(*px(200,446),34)),
     'm_casa':dict(w=W,h=H,s=''.join(casa(c,1) for c in casas)+abadia),'m_cume':dict(w=W,h=H,s=''.join(cume(c) for c in casas)),
     'm_arv':dict(w=W,h=H,s=''.join(pinho(p) for p in arv)),
     'm_ponte':dict(w=W,h=H,s=''.join(ret(px(x,y)[0]-19,px(x,y)[1]-44,38,88) for x,y in((235,335),(428,346),(634,343))))})
    ri,es,ru,ca,cu,ar,po=[M('m_'+k) for k in('rio','est','rua','casa','cume','arv','ponte')]
    n1=ruido(H,W,6,4,21);n2=ruido(H,W,5,14,22);h=n1*60+n2*22
    vale=g(np.maximum(np.maximum(ri,es),ru),26);h=h*(1-.75*np.clip(vale*1.6,0,1));h=h-g(ri,5)*13+chanfro(np.clip(es+ru,0,1),6)*2.2*(1-ri)+chanfro(ca,5)*7+chanfro(po,6)*12+chanfro(ar,5)*4
    pa=acender(h,None,{'c':'#3d464a','f':'#0f1416','gume':'#b9c6c6','esp':.14,'met':.1,'asp':.35,'exp':14},seed=9)
    agua=lerp(cor('#0a2b30'),cor('#1d5f63'),ruido(H,W,4,30,5,asp=6)[...,None]);pa=lerp(pa,agua*(.8+.5*n2[...,None]),(np.clip(ri*1.2-po,0,1)*.92)[...,None])
    mar=np.clip(g(ri,3)*4*(1-g(ri,3)),0,1)*(1-po);pa=pa+mar[...,None]*cor('#7fb7ad')*.25
    osso_=cor('#b9aa84');pa=lerp(pa,osso_*(.62+.45*n2[...,None]),(np.clip(np.maximum(es*.86,ru*.7),0,1)*(1-ca)*(1-ri*(1-po)))[...,None]);pa=lerp(pa,osso_*.85*(.7+.4*n2[...,None]),(po*.9)[...,None])
    pa=lerp(pa,pa*.45+cor('#1c1013')*.9,ca[...,None]*.85)+cu[...,None]*cor('#a5877a')*.45
    pa=lerp(pa,pa*.45+cor('#1a2f2b')*.55,ar[...,None]*.9)+np.clip(ar-nd.shift(ar,(2,2),order=1),0,1)[...,None]*cor('#8fb0a2')*.30
    jan=np.zeros((H,W),np.float32);rr=random.Random(2);yy,xx=np.mgrid[0:H,0:W]
    for lst,co in((casas,None),):
        for c in lst:
            x,y=px(c[0],c[1]);venc=math.hypot(c[0]-200,c[1]-446)<60
            k=np.exp(-((xx[max(0,int(y)-26):int(y)+26,max(0,int(x)-26):int(x)+26]-x)**2+(yy[max(0,int(y)-26):int(y)+26,max(0,int(x)-26):int(x)+26]-y)**2)/(170. if venc else 90.))[...,None]
            if venc or rr.random()<.45: pa[max(0,int(y)-26):int(y)+26,max(0,int(x)-26):int(x)+26]+=k*(np.array([.12,.75,.55]) if venc else np.array([1.,.48,.14]))*(.6 if venc else .5)
    for (x,y),rad,co,f in(((428,513),120,np.array([.10,.62,.46]),.55),((200,446),110,np.array([.10,.62,.46]),.40),((235,160),190,np.array([.75,.22,.05]),.20),((638,236),130,np.array([.75,.22,.05]),.18)):
        X_,Y_=px(x,y);pa+=np.exp(-((xx-X_)**2+(yy-Y_)**2)/rad**2)[...,None]*co*f
    # por descobrir: névoa a noroeste do rio alto e a leste
    nev=np.clip((xx-W*.80)/(W*.12)+(n1-.5)*1.6,0,1)*np.clip(1.2-(yy/H)*1.1,0,1);nev=np.clip(nev,0,1)*.88;pa=lerp(pa,cor('#141216')*(.7+.6*n2[...,None]),nev[...,None])
    b=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy));pa*=(.45+.55*np.clip(b/130,0,1))[...,None]
    Image.fromarray((np.clip(pa*1.12,0,1)*255).astype(np.uint8)).save('arte/c_mapa.jpg',quality=93)
