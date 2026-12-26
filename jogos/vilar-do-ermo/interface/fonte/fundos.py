import math,random,numpy as np
from PIL import Image
from relevo import *; from orn import *
W,H=2560,1440
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def sv(rgb,n): Image.fromarray((np.clip(rgb,0,1)*255).astype(np.uint8)).save(f'arte/{n}.jpg',quality=93)
J={}
# extras: abas, botões calados, moldura do chefe
aba='<path fill="#fff" d="M14,140V40C14,20 30,12 60,12H240C270,12 286,20 286,40V140Z"/>'
J['a_aba']=dict(w=300,h=150,s='<path fill="#fff" d="M12,0H288V104L276,140H24L12,104Z"/>');J['a_aba_c']=dict(w=300,h=150,s=''.join(ret(26+i*14,8,8,3)+ret(26+i*14,120,8,3) for i in range(18)))
J['b_aba']=dict(w=300,h=150,s='<path fill="#fff" d="M12,144V52L30,30L60,24L150,6L240,24L270,30L288,52V144Z"/>');J['b_aba_i']=dict(w=300,h=150,s='<path fill="#fff" d="M28,130V58L44,42L150,22L256,42L272,58V130Z"/>')
J['c_aba']=dict(w=300,h=150,s='<path fill="#fff" d="M36,14H264A24,24 0 0 0 288,38V112A24,24 0 0 0 264,136H36A24,24 0 0 0 12,112V38A24,24 0 0 0 36,14Z"/>');J['c_aba_i']=dict(w=300,h=150,s='<path fill="none" stroke="#fff" stroke-width="4" d="M46,28H254A20,20 0 0 0 274,48V102A20,20 0 0 0 254,122H46A20,20 0 0 0 26,102V48A20,20 0 0 0 46,28Z"/>')
J['c_aba_o']=dict(w=300,h=150,s=osso(40,136,260,136,17)+osso(40,14,260,14,17))
J['a_q']=dict(w=300,h=150,s=ret(12,12,276,126,14));J['a_q_l']=dict(w=300,h=150,s=moldura(300,150,20,4,8))
# faixa do chefe 1000x120
J['a_chefe']=dict(w=1000,h=130,s='<path fill="#fff" d="M70,30C260,18 740,18 930,30L986,52L960,72L986,96L930,100C740,88 260,88 70,100L14,96L40,72L14,52Z"/>')
J['a_chefe_o']=dict(w=1000,h=130,s=ramo(80,30,.05,130,-1,15,8,folhas=4)+f'<g transform="translate(1000,0) scale(-1,1)">'+ramo(80,30,.05,130,-1,15,8,folhas=4)+'</g>')
J['b_chefe']=dict(w=1000,h=130,s='<path fill="#fff" fill-rule="evenodd" d="M60,34H440L470,16H530L560,34H940L980,65L940,96H560L530,114H470L440,96H60L20,65ZM78,50L56,65L78,80H922L944,65L922,50Z"/>')
J['b_chefe_r']=dict(w=1000,h=130,s=''.join(disco(x,y,6) for x in(200,340,660,800) for y in(41,89)))
J['c_chefe']=dict(w=1000,h=130,s=osso(60,42,484,42,20)+osso(516,42,940,42,20)+osso(60,94,484,94,20)+osso(516,94,940,94,20)+disco(40,68,17)+disco(960,68,17))
J['c_chefe_p']=dict(w=1000,h=130,s=moldura(1000,130,40,6,10))
# margens do livro
r=random.Random(3);s='';y=1330
for (x,y,d) in((58,1390,1),):
    p=[(x,y-i*12) for i in range(100)];p=[(a+10*math.sin(i/9.)*d,b) for i,(a,b) in enumerate(p)];s+=fio(p,lambda t:9*(1-t*.6))
    for i in range(8,96,9):
        k=1 if (i//9)%2 else -1;s+=ramo(p[i][0],p[i][1],-math.pi/2+k*.9,34,k,13,6,folhas=2)
J['a_margem']=dict(w=W,h=H,s=s)
gerar(J);M=lambda n:ler(f'masc/{n}.png')
def junta(cam):
    R=np.zeros_like(cam[0][0]);A=np.zeros_like(cam[0][1])
    for rgb,a in cam: a=np.clip(a,0,1);R=rgb*a[...,None]+R*(1-a[...,None]);A=a+A*(1-a)
    return R/np.maximum(A,1e-4)[...,None],A
def sp(cam,n,s=(0,5,6,.8)): rgb,a=junta(cam);salvar(rgb,a,f'arte/{n}.png',s)
def som(a,dy=3,s=3,k=.8): return np.zeros(a.shape+(3,),np.float32),np.clip(g(nd.shift(a,(dy,0),order=1),s)*k,0,1)
def rel(m,mat,l,al,perf='redondo',**k): return acender(chanfro(m,l,perf)*al,m,mat,**k),m
perg_c={**MAT['couro'],'c':'#c2a46e','f':'#7a5b33','gume':'#e8d3a0','esp':.05,'asp':.35}
# --- A
sp([rel(M('a_aba'),'couro',9,7,seed=2),som(M('a_aba_c'),2,1,.8),rel(M('a_aba_c'),'ouro',2,3)],'a_aba')
sp([rel(M('a_aba'),perg_c,7,4,seed=3),(np.zeros((150,300,3))+cor('#3a2412'),M('a_aba_c')*.9)],'a_aba_s')
sp([rel(M('a_q'),'couro',10,8,seed=4),som(M('a_q_l'),2,1,.8),rel(M('a_q_l'),'latao',3,3)],'a_q')
m=M('a_chefe');rgb=acender(chanfro(m,8)*5,m,perg_c,seed=6);rgb*= (1-.35*np.clip((np.abs(np.mgrid[0:130,0:1000][1]-500)-420)/60,0,1))[...,None]
sp([(rgb,m),som(M('a_chefe_o'),2,2,.6),rel(M('a_chefe_o'),'ouro',4,5)],'a_chefe')
n=ruido(H,W,7,6,1);n2=ruido(H,W,4,3,2);fib=ruido(H,W,3,260,5,asp=.25)
couro=acender(np.zeros((H,W),np.float32),None,'couro',seed=9,rug=1.3)*.75
pg=np.zeros((H,W),np.float32);SP=836
def folha_pg(x0,x1,y0,y1,seed):
    a=np.zeros((H,W),np.float32);d=ruido(H,1,5,20,seed)[:,0]*9;e=ruido(W,1,5,30,seed+1)[:,0]*9 if False else ruido(1,W,2,30,seed)[0]*0
    a[int(y0):int(y1),:]=1;L=x0+(d if x0<SP else d*0);Rr=x1-(d if x1>SP else d*0);return a*np.clip(xx-L[:,None],0,1)*np.clip(Rr[:,None]-xx,0,1)
out=couro.copy()
for k in range(5,0,-1): # corte das folhas
    m=folha_pg(30-k*3.5,SP,152+k*1.5,1408+k*2,20+k);m=np.maximum(m,folha_pg(SP,2530+k*3.5,152+k*1.5,1408+k*2,30+k))
    out=lerp(out,lerp(cor('#6d5330'),cor('#a68a58'),.3+.12*k*(k%2))[None,None],m[...,None]);
m=np.maximum(folha_pg(32,SP,152,1406,3),folha_pg(SP,2528,152,1406,4))
sh=np.clip(g(m,18),0,1);out=out*(1-.0*sh[...,None])
v=np.clip(.30+.62*n+.28*(n2-.5)+.14*(fib-.5),0,1);pag=lerp(cor('#7d6239'),cor('#cdb27e'),v[...,None])
manch=np.clip((ruido(H,W,5,7,44)-.60)*4,0,1);pag*=(1-.28*manch)[...,None]
b=np.minimum(np.minimum(np.abs(xx-32),np.abs(2528-xx)),np.minimum(np.abs(yy-152),np.abs(1406-yy)));pag=lerp(pag,cor('#3a2611')*(.6+v[...,None]),(np.clip(1-(b+60*(n-.5))/95,0,1)**1.6*.85)[...,None])
ds=xx-SP;curv=1-.62*np.exp(-np.abs(ds)/52)+.10*np.exp(-((np.abs(ds)-120)/60)**2);pag*=curv[...,None]
mg=M('a_margem')*(.4+.6*fib);pag=lerp(pag,cor('#3d2412'),(mg*.55)[...,None])
som_=np.clip(g(np.maximum(m,0),22),0,1);out=out*(1-.0)
out=lerp(out*(1-.55*np.clip(som_*2*(1-m),0,1))[...,None],pag,m[...,None]);sv(out,'a_fundo')
# velino claro do cartão e pergaminho do título; e o fundo de iluminura (azul-noite, losangos de ouro)
w,h=640,1040;nn=ruido(h,w,6,8,71);f2=ruido(h,w,3,160,72,asp=.3);c=lerp(cor('#b89a63'),cor('#e6d2a2'),np.clip(.35+.6*nn+.15*(f2-.5),0,1)[...,None])
Y,X=np.mgrid[0:h,0:w];b=np.minimum(np.minimum(X,w-X),np.minimum(Y,h-Y));c=lerp(c,cor('#7a5a2e'),(np.clip(1-(b+30*(nn-.5))/40,0,1)**2*.7)[...,None]);sv(c,'a_velino')
w,h=700,1000;Y,X=np.mgrid[0:h,0:w].astype(np.float32);u=(X+Y)/62;v_=(X-Y)/62;ln=np.maximum(np.exp(-((u-np.round(u))/.028)**2),np.exp(-((v_-np.round(v_))/.028)**2))
pt=np.exp(-(((u+.5-np.round(u+.5))**2+(v_+.5-np.round(v_+.5))**2)/.012));nn=ruido(h,w,6,8,75);az=lerp(cor('#0c1630'),cor('#25406e'),(.2+.8*nn)[...,None]);gd=np.clip(np.maximum(ln*.55,pt)*(.5+.7*nn),0,1)
c=lerp(az,cor('#d9a94a'),(gd*.75)[...,None]);d=np.hypot((X-w/2)/w,(Y-h*.42)/h);c*=(1.25-1.3*np.clip(d,0,.75))[...,None];sv(c,'a_noite')
# --- B
glow=np.zeros((150,300),np.float32);i=M('b_aba_i');Y,X=np.mgrid[0:150,0:300];q=(np.exp(-((Y-140)/60.)**2)*i)[...,None]*np.array([1,.68,.32])*.72
hh=chanfro(M('b_aba'),9,'macio')*9-chanfro(i,6,'macio')*5
sp([(acender(hh,None,'ferro',seed=2),M('b_aba'))],'b_aba');sp([(acender(hh,None,'ferro',seed=2)+q,M('b_aba'))],'b_aba_s')
sp([rel(M('b_chefe'),'ferro',7,8,'macio',seed=5),som(M('b_chefe_r'),2,2,.9),rel(M('b_chefe_r'),'ferro',6,7)],'b_chefe')
alt=np.zeros((H,W),np.float32);tom=np.zeros((H,W),np.float32);rg=np.random.default_rng(8);y=-30
while y<H:
    hb=int(rg.integers(120,175));x=-int(rg.integers(0,200))
    while x<W:
        wb=int(rg.integers(200,420));Y0,Y1=max(0,y),min(H,y+hb);X0,X1=max(0,x),min(W,x+wb)
        if Y1>Y0 and X1>X0:
            a=yy[Y0:Y1,X0:X1];b_=xx[Y0:Y1,X0:X1];d=np.minimum(np.minimum(a-y,y+hb-a),np.minimum(b_-x,x+wb-b_));t=np.clip((d-3)/11,0,1);alt[Y0:Y1,X0:X1]=t*(2-t)*(9+rg.uniform(0,5));tom[Y0:Y1,X0:X1]=rg.uniform(.72,1.12)
        x+=wb
    y+=hb
alt+=ruido(H,W,6,14,91)*7;pa=acender(alt,None,'pedra_esc',seed=92,rug=.8)*tom[...,None]
lum=np.exp(-(((xx-428)/520)**2+((yy-560)/560)**2));pa=pa*(.42+.35*lum+.1*np.clip(1-yy/H,0,1))[...,None]+pa*lum[...,None]*np.array([.75,.42,.18])*1.1
pa*=np.clip(1.1-.55*np.hypot((xx-W/2)/W,(yy-H/2)/H)*1.4,0,1)[...,None];sv(pa,'b_fundo')
w,h=640,1040;nn=ruido(h,w,6,8,71);c=lerp(cor('#0b0a0a'),cor('#262220'),(.2+.8*nn)[...,None]);Y,X=np.mgrid[0:h,0:w];b=np.minimum(np.minimum(X,w-X),np.minimum(Y,h-Y));c*=(.55+.45*np.clip(b/50,0,1))[...,None];sv(c,'b_chapa')
# --- C
do=0
for k,(a,f_,ph) in enumerate(((.35,150,0),(.25,83,2),(.2,260,1),(.12,47,4))): do=do+a*np.sin((xx+90*np.sin(yy/420+ph)+60*n)/f_*2+ph)
hv=do*46;gy,gx=np.gradient(g(hv,3));lz=np.clip(.42-gx*1.25-gy*.5,0,1);bri=np.clip(np.abs(gx)*1.9,0,1)**2
fel=ruido(H,W,3,700,95);ve=lerp(cor('#0d0710'),cor('#3d1f3d'),(lz*(.62+.4*fel)*.85)[...,None])+bri[...,None]*cor('#6a4468')*.35
lum=np.exp(-(((xx-428)/430)**2+((yy-620)/560)**2));ve=ve*(.75+.3*lum)[...,None]+lum[...,None]*np.array([.02,.16,.13])
ve*=np.clip(1.15-.8*np.hypot((xx-W/2)/W,(yy-H/2)/H),0,1)[...,None];sv(ve,'c_fundo')
sp([rel(M('c_aba'),{**MAT['prata'],'c':'#33373c','f':'#08090b'},8,6,seed=4),(np.zeros((150,300,3)),M('c_aba_i')*.55)],'c_aba')
Y,X=np.mgrid[0:150,0:300];q=(np.exp(-(((Y-75)/45.)**2+((X-150)/130.)**2)))[...,None]*np.array([.08,.52,.40])
sp([(acender(chanfro(M('c_aba'),8)*6,None,{**MAT['prata'],'c':'#33373c','f':'#08090b'},seed=4)+q,M('c_aba')),som(M('c_aba_o'),3,3,.95),rel(M('c_aba_o'),'osso',7,9,seed=5)],'c_aba_s')
sp([rel(M('c_chefe_p'),'prata',5,5,seed=6),som(M('c_chefe'),3,3,.95),rel(M('c_chefe'),'osso',9,11,seed=7)],'c_chefe')
w,h=640,1040;nn=ruido(h,w,6,8,71);es=ruido(h,w,3,300,73,asp=.05);c=lerp(cor('#0c0e11'),cor('#262b30'),np.clip(.2+.65*nn+.3*(es-.5),0,1)[...,None]);Y,X=np.mgrid[0:h,0:w];b=np.minimum(np.minimum(X,w-X),np.minimum(Y,h-Y));c*=(.5+.5*np.clip(b/60,0,1))[...,None];sv(c,'c_chapa')
# fundo da luta: um pouco mais noite
f=np.asarray(Image.open('f_fundo/v0.png').convert('RGB')).astype(np.float32)/255;v=np.hypot((xx-W*.5)/W,(yy-H*.45)/H);l=(f*[.3,.59,.11]).sum(-1,keepdims=True);f=lerp(l,f,.88)*np.array([.86,.9,1.0])
f=f*(.92-.75*np.clip(v-.22,0,1)*1.5)[...,None];f*=(1-.35*np.clip((yy-1080)/360,0,1))[...,None];sv(f,'luta')

# moldura de nove partes: o canto espelhado quatro vezes, com o meio esticável
for n,cut in(('a_canto',430),('a_canto_tinta',430),('b_canto',200),('c_canto',400)):
    im=Image.open(f'arte/{n}.png').convert('RGBA').crop((0,0,cut,cut));L=cut*2+40;o=Image.new('RGBA',(L,L));F=Image.open(f'arte/{n}.png').convert('RGBA')
    faixa=F.crop((560,0,561,cut)).resize((40,cut));fx2=F.crop((0,560,cut,561)).resize((cut,40))
    o.paste(im,(0,0));o.paste(im.transpose(0),(cut+40,0));o.paste(im.transpose(1),(0,cut+40));o.paste(im.transpose(0).transpose(1),(cut+40,cut+40))
    o.paste(faixa,(cut,0));o.paste(faixa.transpose(1),(cut,cut+40));o.paste(fx2,(0,cut));o.paste(fx2.transpose(0),(cut+40,cut));o.save(f'arte/{n}9.png')
