import sys,math,random,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from relevo import *; from orn import *
quais=sys.argv[1:] or list('abc')
pi=math.pi
V={k:v for k,v in dict(verde='#43d6a8').items()}
J={}
W0=400;C=200
# ---------- máscaras: botões (400), orbe(400), minimapa(420), espaço(200), escolhido(240)
if 'a' in quais:
    # coroa de couro com filete e folhas
    J['a_bt_couro']=dict(w=400,h=400,s=anel(200,200,142,184))
    J['a_bt_ouro']=dict(w=400,h=400,s=anel(200,200,139,146)+anel(200,200,180,187)+''.join(disco(200+math.cos(i*pi/12)*163,200+math.sin(i*pi/12)*163,5.5) for i in range(24)))
    s=anel(200,200,134,143)+anel(200,200,176,183)
    for i in range(8):
        a=i*pi/4+.2;x,y=200+math.cos(a)*160,200+math.sin(a)*160
        s+=ramo(x,y,a+pi/2-.25,52,1,13,8,folhas=2)+folha(200+math.cos(a)*180,200+math.sin(a)*180,18,a,.5)
    J['a_atk_ouro']=dict(w=400,h=400,s=s)
    s=anel(200,200,139,147)+anel(200,200,164,169)
    for i in range(24):
        a=i*pi/12;l=30 if i%2 else 20;s+=folha(200+math.cos(a)*166,200+math.sin(a)*166,l,a,.36)
    J['a_ult_ouro']=dict(w=400,h=400,s=s)
    J['a_orbe_latao']=dict(w=400,h=400,s=anel(200,200,160,186)+lobos(200,200,186,4,17,pi/4)+lobos(200,200,186,4,12,0))
    s=''
    for k in range(4):
        a=k*pi/2+pi/4;x,y=200+math.cos(a)*173,200+math.sin(a)*173
        s+=ramo(x,y,a+pi/2,88,1,13,8,folhas=3)+ramo(x,y,a-pi/2,88,-1,13,8,folhas=3)
    J['a_orbe_orn']=dict(w=400,h=400,s=s)
    J['a_cel']=dict(w=200,h=200,s=moldura(200,200,10,9,8))
    J['a_cel_in']=dict(w=200,h=200,s=ret(14,14,172,172,6))
    s='';
    for (x,y,a) in((26,26,pi/4),(214,26,3*pi/4),(214,214,-3*pi/4),(26,214,-pi/4)):
        s+=ramo(x,y,a-pi/4,54,1,11,9,folhas=2)+ramo(x,y,a+pi/4,54,-1,11,9,folhas=2)+disco(x,y,11)
    J['a_sel']=dict(w=240,h=240,s=s+moldura(240,240,20,6,8))
    # canto da moldura grande (600) em ouro: um quarto, espelha-se
    s=fio([(20,20+i*5) for i in range(117)],5)+fio([(20+i*5,20) for i in range(117)],5)+fio([(36,36+i*5) for i in range(113)],3)+fio([(36+i*5,36) for i in range(113)],3)
    J['a_filete']=dict(w=600,h=600,s=s)
    s=ramo(30,30,pi/4-.5,120,1,30,13,folhas=3)+ramo(30,30,pi/4+.5,120,-1,30,13,folhas=3)+ramo(120,42,.12,150,1,24,10,folhas=4)+ramo(42,120,pi/2-.12,150,-1,24,10,folhas=4)+ramo(260,50,.05,130,-1,18,8,folhas=4)+ramo(50,260,pi/2-.05,130,1,18,8,folhas=4)+disco(30,30,17)
    J['a_canto']=dict(w=600,h=600,s=s)
    # selo de cera: borda irregular
    r=random.Random(4);pts=[]
    def bolha(w,h,m,am,seed,n=160):
        r=random.Random(seed);f=[(r.uniform(0,6.3),r.randint(2,9),r.uniform(.2,1)) for _ in range(7)];P=[]
        for i in range(n):
            t=i/n*2*pi;c,s=math.cos(t),math.sin(t);e=.32 if w!=h else 1
            x=math.copysign(abs(c)**e,c);y=math.copysign(abs(s)**e,s);d=am*sum(k*math.sin(q*t+p) for p,q,k in f)/3
            P.append((w/2+x*(w/2-m)+c*d,h/2+y*(h/2-m)+s*d))
        return '<path fill="#fff" d="M'+'L'.join('%.1f,%.1f'%p for p in P)+'Z"/>'
    J['a_selo']=dict(w=600,h=190,s=bolha(600,190,18,7,5));J['a_selo_in']=dict(w=600,h=190,s=ret(40,36,520,118,40))
    J['a_selor']=dict(w=300,h=300,s=bolha(300,300,22,9,8));J['a_selor_in']=dict(w=300,h=300,s=disco(150,150,100))
    s=anel(150,150,72,82)+fio([(150,60),(150,240)],9)+fio([(60,150),(240,150)],9)+fio([(108,98),(150,205),(192,98)],10)+fio(bez((122,120),(122,172),(178,172),(178,120)),8)
    J['sinete']=dict(w=300,h=300,s=s)
if 'b' in quais:
    def rebites(R,n,r,rot=0): return lobos(200,200,R,n,r,rot)
    J['b_bt_ferro']=dict(w=400,h=400,s=f'<g fill-rule="evenodd"><path fill="#fff" d="M'+'L'.join('%.1f,%.1f'%(200+math.cos(pi/8+i*pi/4)*192,200+math.sin(pi/8+i*pi/4)*192) for i in range(8))+f'Z M60,200a140,140 0 1 0 280,0a140,140 0 1 0 -280,0Z"/></g>')
    J['b_bt_aro']=dict(w=400,h=400,s=anel(200,200,136,150))
    J['b_bt_reb']=dict(w=400,h=400,s=rebites(170,8,9.5,pi/8))
    s='<path fill="#fff" fill-rule="evenodd" d="'
    P=[]
    for i in range(16):
        a=i*pi/8;R=196 if i%2==0 else 172;P.append((200+math.cos(a)*R,200+math.sin(a)*R))
    J['b_atk_ferro']=dict(w=400,h=400,s=s+'M'+'L'.join('%.1f,%.1f'%p for p in P)+'Z M58,200a142,142 0 1 0 284,0a142,142 0 1 0 -284,0Z"/>')
    # suprema: agulhas góticas
    s=anel(200,200,138,166)
    for i in range(12):
        a=i*pi/6-pi/2;R=196 if i%3==0 else 182
        s+=f'<polygon fill="#fff" points="{200+math.cos(a-.12)*160:.1f},{200+math.sin(a-.12)*160:.1f} {200+math.cos(a)*R:.1f},{200+math.sin(a)*R:.1f} {200+math.cos(a+.12)*160:.1f},{200+math.sin(a+.12)*160:.1f}"/>'
    J['b_ult_ferro']=dict(w=400,h=400,s=s)
    # rosácea da vida: chumbo do vitral
    s=anel(200,200,150,192);J['b_orbe_ferro']=dict(w=400,h=400,s=s)
    s=anel(200,200,40,48)+anel(200,200,143,152)
    for i in range(8):
        a=i*pi/4+pi/8;x,y=200+math.cos(a)*97,200+math.sin(a)*97
        s+=fio([(200+math.cos(a+pi/8)*44,200+math.sin(a+pi/8)*44),(200+math.cos(a+pi/8)*150,200+math.sin(a+pi/8)*150)],7)
        b=i*pi/4+pi/4
        s+=fio(bez((200+math.cos(b)*96,200+math.sin(b)*96),(200+math.cos(b+.1)*135,200+math.sin(b+.1)*135),(200+math.cos(b+.25)*142,200+math.sin(b+.25)*142),(200+math.cos(b+pi/8)*148,200+math.sin(b+pi/8)*148)),5)
        s+=fio(bez((200+math.cos(b)*96,200+math.sin(b)*96),(200+math.cos(b-.1)*135,200+math.sin(b-.1)*135),(200+math.cos(b-.25)*142,200+math.sin(b-.25)*142),(200+math.cos(b-pi/8)*148,200+math.sin(b-pi/8)*148)),5)
    J['b_orbe_chumbo']=dict(w=400,h=400,s=s)
    J['b_cel']=dict(w=200,h=200,s='<path fill="#fff" fill-rule="evenodd" d="M22,8H178L192,22V178L178,192H22L8,178V22ZM26,26V174H174V26Z"/>')
    J['b_cel_in']=dict(w=200,h=200,s=ret(24,24,152,152))
    J['b_cel_reb']=dict(w=200,h=200,s=''.join(disco(x,y,5.5) for x in(18,182) for y in(18,182)))
    s=''
    for (x,y,sx,sy) in((0,0,1,1),(240,0,-1,1),(240,240,-1,-1),(0,240,1,-1)):
        s+=f'<g transform="translate({x},{y}) scale({sx},{sy})"><path fill="#fff" d="M8,8H92L80,22H22V80L8,92Z"/><path fill="#fff" d="M22,22L58,30L44,44L30,58Z"/></g>'
    J['b_sel']=dict(w=240,h=240,s=s)
    # canto grande: cantoneira de ferro com flor-de-lis cortada
    s='<path fill="#fff" d="M10,10H600V34H10ZM10,10V600H34V10Z"/><path fill="#fff" d="M10,10H190C170,44 130,40 120,62C146,70 150,92 134,108C118,96 104,104 100,120L74,74L120,100C104,104 96,118 108,134C92,150 70,146 62,120C40,130 44,170 10,190Z"/>'
    J['b_canto']=dict(w=600,h=600,s=s)
    J['b_canto_reb']=dict(w=600,h=600,s=disco(40,40,11)+disco(150,24,8)+disco(24,150,8)+disco(330,22,7)+disco(22,330,7)+disco(520,22,7)+disco(22,520,7))
    # portal: três arquivoltas
    J['b_portal1']=dict(w=900,h=1120,s=ogiva(450,1120,860,500,k=.72));J['b_portal2']=dict(w=900,h=1120,s=ogiva(450,1120,770,505,k=.72));J['b_portal3']=dict(w=900,h=1120,s=ogiva(450,1120,690,510,k=.72))
    # barra de botão
    J['b_barra']=dict(w=600,h=190,s='<path fill="#fff" d="M46,14H554L586,46V144L554,176H46L14,144V46Z"/>');J['b_barra_in']=dict(w=600,h=190,s='<path fill="#fff" d="M58,36H542L564,58V132L542,154H58L36,132V58Z"/>')
    J['b_barra_reb']=dict(w=600,h=190,s=''.join(disco(x,y,8) for x in(36,564) for y in(36,154)))
    # rosácea grande do fundo
    s=anel(500,500,440,490)+anel(500,500,90,112)+anel(500,500,268,282)
    for i in range(12):
        a=i*pi/6;f=lambda r,b:(500+math.cos(b)*r,500+math.sin(b)*r)
        s+=fio([f(100,a),f(275,a)],14)+fio([f(275,a+pi/12),f(450,a+pi/12)],14)+anel(*f(365,a),54,64)+fio(bez(f(275,a-pi/12),f(330,a-pi/12),f(330,a-.05),f(300,a)),9)+fio(bez(f(275,a+pi/12),f(330,a+pi/12),f(330,a+.05),f(300,a)),9)+anel(*f(205,a+pi/12),32,40)
    J['b_rosa']=dict(w=1000,h=1000,s=s)
if 'c' in quais:
    # coroa de falanges: ossos encadeados
    def coroa(R,n,w,rot=0,gap=.10):
        s=''
        for i in range(n):
            a=rot+i*2*pi/n;b=a+2*pi/n*(1-gap);s+=osso(200+math.cos(a)*R,200+math.sin(a)*R,200+math.cos(b)*R,200+math.sin(b)*R,w)
        return s
    J['c_bt_osso']=dict(w=400,h=400,s=coroa(170,12,25))
    J['c_bt_prata']=dict(w=400,h=400,s=anel(200,200,134,150)+anel(200,200,184,190))
    J['c_atk_osso']=dict(w=400,h=400,s=coroa(168,14,26)+''.join(folha(200+math.cos(i*2*pi/14)*178,200+math.sin(i*2*pi/14)*178,20,i*2*pi/14,.4) for i in range(14)))
    s=''
    for i in range(14): # costelas em garra para dentro/fora
        a=i*2*pi/14-pi/2;f=lambda r,b:(200+math.cos(b)*r,200+math.sin(b)*r)
        s+=fio(bez(f(148,a),f(172,a+.02),f(190,a+.1),f(197,a+.27)),lambda t:17*(1-t*.85))
    J['c_ult_osso']=dict(w=400,h=400,s=s+anel(200,200,142,158))
    s=''
    for k in range(4):
        a0=k*pi/2+pi/4
        for q in(-1,1):
            f=lambda r,b:(200+math.cos(b)*r,200+math.sin(b)*r)
            for j,(da,l) in enumerate(((.10,.55),(.24,.42))):
                s+=fio([f(168+j*13,a0+q*(da*.3+t/20*l)) for t in range(21)],lambda t:15*(1-t*.75))
        s+=disco(200+math.cos(a0)*178,200+math.sin(a0)*178,17)
    J['c_orbe_osso']=dict(w=400,h=400,s=s)
    J['c_orbe_prata']=dict(w=400,h=400,s=anel(200,200,154,170))
    J['c_cel']=dict(w=200,h=200,s='<path fill="#fff" fill-rule="evenodd" d="M34,10H166A24,24 0 0 0 190,34V166A24,24 0 0 0 166,190H34A24,24 0 0 0 10,166V34A24,24 0 0 0 34,10ZM40,22A24,24 0 0 1 22,40V160A24,24 0 0 1 40,178H160A24,24 0 0 1 178,160V40A24,24 0 0 1 160,22Z"/>')
    J['c_cel_in']=dict(w=200,h=200,s='<path fill="#fff" d="M38,18H162A24,24 0 0 0 182,38V162A24,24 0 0 0 162,182H38A24,24 0 0 0 18,162V38A24,24 0 0 0 38,18Z"/>')
    s=''
    for (x,y,a) in((30,30,-3*pi/4),(210,30,-pi/4),(210,210,pi/4),(30,210,3*pi/4)):
        for q in(-1,1):
            b=a+pi+q*.62;s+=fio(bez((x,y),(x+math.cos(b)*20,y+math.sin(b)*20),(x+math.cos(a+pi+q*.8)*48,y+math.sin(a+pi+q*.8)*48),(x+math.cos(a+pi+q*.72)*74,y+math.sin(a+pi+q*.72)*74)),lambda t:15*(1-t*.9)+1)
        s+=disco(x,y,12)
    J['c_sel']=dict(w=240,h=240,s=s)
    s=osso(60,30,330,30,24)+osso(30,60,30,330,24)+osso(350,30,600,30,22)+osso(30,350,30,600,22)
    J['c_canto']=dict(w=600,h=600,s=s)
    s=ramo(44,44,pi/4-.5,96,1,24,11,folhas=3)+ramo(44,44,pi/4+.5,96,-1,24,11,folhas=3)+ramo(150,52,.1,110,1,17,8,folhas=3)+ramo(52,150,pi/2-.1,110,-1,17,8,folhas=3)+disco(40,40,27)+fio([(54,54),(54,600)],5)+fio([(54,54),(600,54)],5)
    J['c_canto_prata']=dict(w=600,h=600,s=s)
    # amêndoa de costelas para o herói 900x1120
    s='';f=lambda t,q,k:(450+q*(math.sin(t*pi)**.8*330*k+40),70+t*1000)
    for q in(-1,1):
        s+=fio([f(i/60,q,1) for i in range(61)],lambda t:26)
        for i in range(1,11):
            t=i/11.5;x,y=f(t,q,1);
            s+=fio(bez((x,y),(x+q*34,y-26),(x+q*66,y-20),(x+q*84,y+26)),lambda u:22*(1-u*.8))
    J['c_amendoa']=dict(w=900,h=1120,s=s)
    J['c_amendoa_in']=dict(w=900,h=1120,s='<path fill="#fff" d="M'+'L'.join('%.1f,%.1f'%f(i/60,1,1) for i in range(61))+'L'+'L'.join('%.1f,%.1f'%f(i/60,-1,1) for i in range(60,-1,-1))+'Z"/>')
    J['c_placa']=dict(w=600,h=190,s='<path fill="#fff" d="M60,20C200,10 400,10 540,20A40,40 0 0 0 584,64C592,86 592,104 584,126A40,40 0 0 0 540,170C400,180 200,180 60,170A40,40 0 0 0 16,126C8,104 8,86 16,64A40,40 0 0 0 60,20Z"/>')
    s=moldura(600,190,34,5,16)
    for sx in(1,-1): s+=f'<g transform="translate({0 if sx>0 else 600},0) scale({sx},1)">'+ramo(66,95,-.9,40,1,14,8,folhas=2)+ramo(66,95,.9,40,-1,14,8,folhas=2)+'</g>'
    J['c_placa_inc']=dict(w=600,h=190,s=s)
gerar(J)
M=lambda n:ler(f'masc/{n}.png')
sv=lambda rgb,a,n,s=(0,7,8,.75):salvar(rgb,a,f'arte/{n}.png',s)
yy,xx=np.mgrid[0:400,0:400].astype(np.float32);rr=np.hypot(xx-200,yy-200)
def junta(cam): # [(rgb,alfa)] de baixo para cima
    R=np.zeros_like(cam[0][0]);A=np.zeros_like(cam[0][1])
    for rgb,a in cam:
        a=np.clip(a,0,1);R=rgb*a[...,None]+R*(1-a[...,None]);A=a+A*(1-a)
    return R/np.maximum(A,1e-4)[...,None],A
def rel(m,mat,larg,alt,perf='redondo',**k): return acender(chanfro(m,larg,perf)*alt,m,mat,**k),m
def sombra(a,dy=5,s=5,k=.8): return np.zeros(a.shape+(3,),np.float32),np.clip(g(nd.shift(a,(dy,0),order=1),s)*k,0,1)
np.random.seed(0)
if 'a' in quais:
    fundo=np.clip(155-rr,0,1);perg=ruido(400,400,6,8,3);
    base=lerp(cor('#24180f'),cor('#6e5532'),(.25+.75*perg*(1-np.clip(rr/170,0,1)**3))[...,None])
    for n,ex in(('bt',M('a_bt_ouro')),('atk',M('a_atk_ouro')),('ult',M('a_ult_ouro'))):
        c=M('a_bt_couro');disc=np.clip(188-rr,0,1) if n!='ult' else np.clip(168-rr,0,1)
        mc=np.clip(np.minimum(disc,rr-136),0,1)
        so=np.clip(1-(rr-118)/22,0,1);b=base*(.35+.65*so)[...,None]
        sv(*junta([(b,fundo),rel(mc,'couro',22,9,seed=4),sombra(ex,4,3,.8),rel(ex,'ouro',7,7,seed=5)]),'a_'+n)
    m=M('a_orbe_latao');o=M('a_orbe_orn');sv(*junta([rel(m,'latao',14,12,seed=2),sombra(o,3,3,.8),rel(o,'ouro',6,6,seed=6)]),'a_orbe')
    ci=M('a_cel_in');n=ruido(200,200,5,8,2)[...,None];dy=np.clip(nd.distance_transform_edt(ci>.5)/26,0,1)[...,None]
    inn=lerp(cor('#0f0c0e'),cor('#3a2f2b'),dy*(.45+.55*n))
    c=M('a_cel');sv(*junta([(inn,ci)]),'a_cel_in',None)
    for r,q in(('n','#6b5230'),('comum','#a9a49a'),('magico','#2f62bd'),('raro','#c99a18'),('lendario','#e0620c')):
        cm=np.broadcast_to(cor(q),(200,200,3));mat='latao' if r=='n' else 'ouro'
        a=c if r!='n' else c*.75
        sv(*junta([(acender(chanfro(c,4.5)*6,c,mat,seed=3,cor_mapa=None if r=='n' else cm),a)]),'a_cel_'+r,(0,2,2,.8))
    m=M('a_sel');sv(*rel(m,'ouro',6,6),'a_sel',(0,3,3,.9))
    m=M('a_canto');f=M('a_filete');sv(*junta([(np.zeros((600,600,3))+cor('#2a1a0e'),f*.85),rel(m,'ouro',7,6)]),'a_canto',(0,2,2,.7))
    # o mesmo canto, a tinta
    Image.fromarray((np.dstack([np.zeros((600,600,3))+cor('#2a180c'),np.clip(m*(.55+.45*ruido(600,600,4,40,3))+f*.9,0,1)])*255).astype(np.uint8)).save('arte/a_canto_tinta.png')
    for n,q in(('a_selo','cera'),('a_selor','cera')):
        m=M(n);i=M(n+'_in');h=chanfro(m,34,'redondo')*20-chanfro(i,9,'macio')*9
        if n=='a_selor': h=h+chanfro(M('sinete'),5)*7
        sv(acender(h,m,q,seed=3,gasto=.8),m,n,(0,6,7,.7))
if 'b' in quais:
    esc=ruido(400,400,5,10,4);fundo=np.clip(146-rr,0,1);b=lerp(cor('#0c0b0c'),cor('#2b2624'),(.6*esc+.4*np.clip(1-rr/150,0,1))[...,None])
    for n in('bt','atk','ult'):
        m=M(f'b_{n}_ferro');ar=M('b_bt_aro');re=M('b_bt_reb')
        L=[(b,fundo),rel(m,'ferro',13,11,'macio',seed=5,rug=.6),sombra(ar,3,4,.7),rel(ar,'ferro',7,8,seed=8)]
        if n=='bt': L+=[sombra(re,3,2,.9),rel(re,'ferro',9,9,seed=9)]
        if n=='atk': rb=lobos(200,200,170,8,10);
        sv(*junta(L),'b_'+n)
    m=M('b_orbe_ferro');ch=M('b_orbe_chumbo');re=lobos(0,0,0,0,0)
    sv(*junta([rel(m,'ferro',16,15,'macio',seed=6),sombra(ch,3,3,.6),rel(ch,'ferro',5,6,seed=7)]),'b_orbe')
    c=M('b_cel');ci=M('b_cel_in');re=M('b_cel_reb');dy=np.clip(nd.distance_transform_edt(ci>.5)/22,0,1)[...,None]
    sv(lerp(cor('#060607'),cor('#24211f'),dy*(.4+.6*ruido(200,200,5,8,2)[...,None])),ci,'b_cel_in',None)
    for r,q in(('n',None),('comum','#d8d8d8'),('magico','#4a86f0'),('raro','#ffcf30'),('lendario','#ff7a18')):
        L=[rel(c,'ferro',7,7,'macio',seed=3),rel(re,'ferro',5,6)]
        rgb,a=junta(L)
        if q:
            fr=ci-(nd.binary_erosion(ci>.5,iterations=7)).astype(float);gl=np.clip(g(fr,9)*1.7,0,1)*ci
            rgb,a=junta([(np.zeros((200,200,3))+cor(q),gl*.75),(np.zeros((200,200,3))+lerp(cor(q),np.ones(3),.25),np.clip(fr,0,1)*.95),(rgb,a)])
        sv(rgb,a,'b_cel_'+r,None if q is None else None)
    m=M('b_sel');sv(*rel(m,{**MAT['ferro'],'c':'#d8c49a','gume':'#fff4d0','f':'#5a4a30','ferr':'#8a6a3a'},7,8,seed=2),'b_sel',(0,3,4,.9))
    m=M('b_canto');re=M('b_canto_reb');sv(*junta([rel(m,'ferro',9,9,'macio',seed=11),sombra(re,3,3,.9),rel(re,'ferro',9,9)]),'b_canto',(0,6,7,.8))
    m=M('b_barra');i=M('b_barra_in');re=M('b_barra_reb');sv(*junta([rel(m,'ferro',12,12,'macio',seed=12),sombra(re,3,3,.9),rel(re,'ferro',8,9)]),'b_barra_q')
    h=chanfro(m,12,'macio')*12-chanfro(i,8,'macio')*7
    glow=np.exp(-((np.mgrid[0:190,0:600][0]-150)/60.)**2)*i;
    for n,k in(('b_barra',1.0),('b_barra_fria',0)):
        q=(glow[...,None]*np.array([1,.62,.26])*.40*k*(.6+.6*ruido(190,600,4,14,3)[...,None]))
        sv(*junta([(acender(h,m,'ferro',seed=12)+q,m),sombra(re,3,3,.9),rel(re,'ferro',8,9)]),n)
    m=M('b_rosa');sv(*rel(m,'pedra_esc',10,13,'macio',seed=13),'b_rosa',(0,8,10,.8))
    ms=[M('b_portal1'),M('b_portal2'),M('b_portal3')]
    a1=np.clip(ms[0]-ms[1],0,1);a2=np.clip(ms[1]-ms[2],0,1)
    H=chanfro(a1,22)*22+chanfro(a2,16)*16
    sv(acender(H,ms[0],'pedra',seed=14),np.clip(ms[0]-ms[2],0,1),'b_portal',(0,6,14,.9))
if 'c' in quais:
    fundo=np.clip(144-rr,0,1);v=ruido(400,400,5,10,4);b=lerp(cor('#0b0a10'),cor('#2c2436'),(.45*v+.55*np.clip(1-rr/150,0,1))[...,None])
    for n in('bt','atk','ult'):
        m=M(f'c_{n}_osso');p=M('c_bt_prata') if n!='ult' else np.clip(np.minimum(150-rr,rr-134),0,1)
        faixa=np.clip(np.minimum(189-rr,rr-140),0,1) if n!='ult' else np.clip(np.minimum(166-rr,rr-140),0,1)
        sv(*junta([(b,fundo),rel(faixa,{**MAT['prata'],'c':'#2c3034','f':'#08090b'},10,6,seed=3),rel(p,'prata',6,7,seed=4),sombra(m,4,4,.95),rel(m,'osso',11,13,seed=5)]),'c_'+n)
    m=M('c_orbe_osso');p=M('c_orbe_prata');sv(*junta([rel(p,'prata',8,9,seed=6),sombra(m,4,4,.95),rel(m,'osso',9,12,seed=7)]),'c_orbe')
    c=M('c_cel');ci=M('c_cel_in');dy=np.clip(nd.distance_transform_edt(ci>.5)/24,0,1)[...,None]
    sv(lerp(cor('#08070b'),cor('#2e2436'),dy*(.45+.55*ruido(200,200,5,8,2)[...,None])),ci,'c_cel_in',None)
    for r,q in(('n',None),('comum','#a8a8a8'),('magico','#2f6bd0'),('raro','#d8a81e'),('lendario','#ea660c')):
        k={} if q is None else dict(cor_mapa=np.broadcast_to(cor(q),(200,200,3)))
        rgb,a=rel(c,'prata' if q else {**MAT['prata'],'c':'#4b5054'},6,7,seed=3,**k)
        if q:
            gl=np.clip(g(c,10)*1.3,0,1)*ci*.6;rgb,a=junta([(np.zeros((200,200,3))+cor(q),gl),(rgb,a)])
        sv(rgb,a,'c_cel_'+r,(0,2,3,.8))
    m=M('c_sel');sv(*rel(m,'osso',7,10),'c_sel',(0,4,4,.95))
    m=M('c_canto');p=M('c_canto_prata');sv(*junta([rel(p,'prata',7,7,seed=8),sombra(m,4,5,.95),rel(m,'osso',11,14,seed=9)]),'c_canto',(0,5,7,.85))
    m=M('c_amendoa');sv(*rel(m,'osso',11,14,seed=10),'c_amendoa',(0,7,9,.95))
    m=M('c_placa');i=M('c_placa_inc');h=chanfro(m,20)*16-chanfro(i,4,'macio')*4.5
    rgb=acender(h,m,'osso',seed=11);rgb=rgb*(1-.55*np.clip(g(i,1.2),0,1))[...,None];sv(rgb,m,'c_placa',(0,6,8,.9))
