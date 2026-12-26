import numpy as np,math
from PIL import Image,ImageDraw,ImageFilter
from relevo import *; from orn import *
T=400;yy,xx=np.mgrid[0:T,0:T].astype(np.float32);rr=np.hypot(xx-200,yy-200);an=np.arctan2(yy-200,xx-200)
def R(n,esc=1,dx=0,dy=0,rot=0,flip=False):
    im=Image.open(f'o3/{n}.png').convert('RGBA')
    if flip: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    s=int(T*esc);im=im.resize((s,s),Image.LANCZOS)
    if rot: im=im.rotate(rot,Image.BICUBIC)
    o=Image.new('RGBA',(T,T));o.alpha_composite(im,(0,0)) if False else o.paste(im,(int((T-s)/2+dx),int((T-s)/2+dy)))
    return np.asarray(o).astype(np.float32)/255
def sobre(b,f,k=1.0):
    a=f[...,3:]*k;return np.dstack([f[...,:3]*a+b[...,:3]*(1-a),np.maximum(b[...,3:],a) ])
Z=lambda:np.zeros((T,T,4),np.float32)
gerar({'lasca':dict(w=T,h=T,s=''.join(f'<g transform="translate({x},{y}) rotate({r}) scale({s})"><path fill="#fff" d="M-120,6C-70,-20 -10,-24 40,-14L58,-34L66,-14C88,-16 104,-22 118,-10L112,2L124,14C104,26 86,18 66,18L50,34L40,18C-10,26 -70,26 -120,6Z"/></g>' for x,y,r,s in((205,195,-42,1.25),(120,150,-50,.62),(272,268,-34,.6)))),
 'raios':dict(w=T,h=T,s=''.join(fio([(200+math.cos(a)*r,200+math.sin(a)*r) for r in(95,l)],lambda t:22*(1-t)+1) for a,l in[(i*2*math.pi/14+.1*(i%3),(190 if i%2 else 160)) for i in range(14)])),
 'chama':dict(w=60,h=100,s='<path fill="#fff" d="M30,4C36,30 54,48 50,70C48,88 38,96 30,96C20,96 11,88 10,72C9,54 26,40 30,4Z"/>'),
 'racha':dict(w=T,h=T,s=fio([(236,60),(222,96),(240,120),(214,160),(228,186)],lambda t:12*(1-t*.8))+fio([(222,96),(196,112),(188,132)],lambda t:8*(1-t*.8))+fio([(240,120),(268,138)],lambda t:7*(1-t*.8))),
 'setas':dict(w=T,h=T,s=''.join(f'<path fill="#fff" d="M{x},96L{x+58},150L{x},204L{x+16},150Z"/>' for x in(238,284,330)))})
def chama(img,x,y,h,cor1,cor2):
    f=Image.fromarray((ler('masc/chama.png')*255).astype(np.uint8)).resize((max(4,int(h*.6)),int(h)),Image.LANCZOS);m=np.zeros((T,T),np.float32)
    f=np.asarray(f)/255.;hh,ww=f.shape;x0,y0=int(x-ww/2),int(y-hh)
    ys=max(0,-y0);m[max(0,y0):y0+hh,x0:x0+ww]=f[ys:,:]
    gl=np.clip(g(m,16)*1.6,0,1);mi=np.clip(g(m,2),0,1)
    out=img.copy();out[...,:3]=out[...,:3]+gl[...,None]*cor1*.75;out[...,3]=np.maximum(out[...,3],np.clip(gl*.7,0,1))
    c=lerp(cor1,cor2,np.clip(g(m,5)*1.5-.35,0,1)[...,None]);out[...,:3]=out[...,:3]*(1-mi[...,None])+c*mi[...,None]*1.15;out[...,3]=np.maximum(out[...,3],mi);return out
def monta(s,l):
    TEAL=np.array([.25,.95,.72]);BR=np.array([1.,.48,.12]);OU=np.array([1.,.72,.3])
    luz={'a':OU,'b':BR,'c':TEAL}[l];b=Z()
    if s=='estilhaco':
        m=ler('masc/lasca.png');im=Z();im[...,:3]=acender(chanfro(m,26)*22,m,'osso',seed=3,cor_mapa=None);im[...,3]=m
        tr=Z();st=nd.gaussian_filter1d(m,30,axis=0);
        d=np.zeros((T,T),np.float32)
        for k in range(1,16): d=np.maximum(d,nd.shift(m,(k*7,-k*7),order=1)*(1-k/16)*.55)
        tr[...,:3]=luz;tr[...,3]=g(d,2);b=sobre(b,tr);b=sobre(b,im)
    if s=='avancar':
        f=R('sk_foice_'+l,1.0,-10,30);f[...,:3]*=1.35;f2=R('sk_cr_'+l,.62,-66,52)
        m=ler('masc/setas.png');im=Z();im[...,:3]=lerp(luz,np.ones(3),.35);im[...,3]=m
        gl=Z();gl[...,:3]=luz;gl[...,3]=np.clip(g(m,14)*1.2,0,1);b=sobre(b,gl);b=sobre(b,im)
        f=R('sk_foice_'+l,.95,-40,46);f[...,:3]*=1.5;b=sobre(b,f);c=R('sk_cr_'+l,.72,-62,40);b=sobre(b,c)
    if s=='estalar':
        m=ler('masc/raios.png');im=Z();im[...,:3]=lerp(luz,np.ones(3),.3);im[...,3]=m;gl=Z();gl[...,:3]=luz;gl[...,3]=np.clip(1.15-rr/170,0,1)*.9
        b=sobre(b,gl);b=sobre(b,im);c=R('sk_cr_'+l,.98,0,6);b=sobre(b,c);r=ler('masc/racha.png')
        gg=np.clip(g(r,7)*1.3,0,1)*c[...,3];b[...,:3]=b[...,:3]*(1-gg[...,None])+luz*gg[...,None]*1.1;b[...,:3]=b[...,:3]*(1-r[...,None]*c[...,3:])+lerp(luz,np.ones(3),.7)*r[...,None]*c[...,3:]
    if s=='cortejo':
        for e,x,y,k in((.62,-92,-8,.5),(.62,92,-8,.5),(.92,0,28,1)):
            c=R('sk_cr_'+l,e,x,y);sh=Z();sh[...,3]=np.clip(g(c[...,3],9)*.9,0,1);b=sobre(b,sh);c[...,:3]*=k;
            b=sobre(b,c)
    if s=='trevas':
        c=R('sk_trevas_'+l,1.0,0,34);b=sobre(b,c);A=c[...,3]
        cor2=np.array([1,.95,.75]) if l!='c' else np.array([.85,1,.95])
        col=[x for x in range(40,360) if (A[:,x]>.6).any()];tops=[int(np.argmax(A[:,x]>.6)) for x in col]
        # picos locais = pontas dos pavios
        pic=[];
        for i,x in enumerate(col):
            w=[tops[j] for j in range(max(0,i-14),min(len(col),i+15))]
            if tops[i]==min(w) and (not pic or x-pic[-1][0]>16): pic.append((x,tops[i]))
        for x,y in pic[:7]: b=chama(b,x+2,y+6,64,luz,cor2)
    if s=='atacar': b=sobre(b,R('sk_atacar_'+l,.84,2,0))
    if s=='esquiva':
        c=R('sk_corre_'+l,.95,-22,4);d=np.zeros((T,T),np.float32)
        for k in range(1,20): d=np.maximum(d,nd.shift(c[...,3],(0,k*8),order=1)*(1-k/20)*.6)
        d*=(.45+.55*(np.sin(yy/7.)>0));im=Z();im[...,:3]=luz;im[...,3]=g(d,1.2);b=sobre(b,im);c[...,:3]=np.clip(c[...,:3]*1.35,0,1);b=sobre(b,c)
    if s=='pocao': b=sobre(b,R('frasco_vida',.86,0,-2))
    if s=='livro':
        im=Image.open('o3/livro.png').convert('RGBA');mk=Image.new('L',(800,800),0);k=800/200
        ImageDraw.Draw(mk).polygon([(q[0]*k,q[1]*k) for q in((49,46),(65,36),(159,36),(159,183),(68,187),(49,172))],fill=255)
        im.putalpha(mk);im=im.crop((130,110,700,770)).resize((345,400),Image.LANCZOS);o=Image.new('RGBA',(T,T));o.paste(im,(27,0));b=np.asarray(o).astype(np.float32)/255;b=b.copy();b[...,:3]=np.clip(b[...,:3]**.8*1.25,0,1)
    return b
def gravura(b):
    """vira tinta: contorno e hachura, com lavado de cor"""
    a=b[...,3];lum=(b[...,:3]*[.3,.6,.1]).sum(-1);lum=np.clip((g(lum,1)-.02)*1.55,0,1)**.8
    u=(xx*.5+yy)+6*np.sin(xx/38);v=(xx-yy*.45)
    h1=.5+.5*np.sin(u*2*math.pi/8.5);h2=.5+.5*np.sin(v*2*math.pi/9.5)
    t=np.where(h1<np.clip((.80-lum)*1.35,0,1),1.,0.);t=np.maximum(t,np.where(h2<np.clip((.42-lum)*1.9,0,1),1.,0.))
    ed=np.clip(np.hypot(nd.sobel(g(lum*a,1.4),0),nd.sobel(g(lum*a,1.4),1))*1.1-.25,0,1);co=np.clip(np.hypot(nd.sobel(g(a,1.6),0),nd.sobel(g(a,1.6),1))*1.2,0,1)
    ink=np.clip(np.maximum(np.maximum(g(t,.7),ed),co),0,1)*np.clip(g(a,1)*1.3,0,1)
    sat=b[...,:3].max(-1)-b[...,:3].min(-1)
    lav=np.clip(b[...,:3]*1.1+.12,0,1);A=np.clip(a*(.75+sat*1.1),0,1)
    papel=np.array([.95,.87,.68]);wash=lerp(papel,lav,np.clip(sat*1.7,0,1)[...,None])
    Af=np.maximum(ink,np.maximum(A,a*.9));rgb=wash*(1-ink[...,None])+cor('#1c0f08')*ink[...,None]
    return np.dstack([rgb,Af])
for l in 'abc':
    for s in('estilhaco','avancar','estalar','cortejo','trevas','atacar','esquiva','pocao','livro'):
        b=monta(s,l)
        if l=='a' and s not in('pocao','livro'): b=gravura(b)
        else:
            sh=np.clip(g(nd.shift(b[...,3],(6,0),order=1),8)*.8,0,1);A=b[...,3]+sh*(1-b[...,3]);b=np.dstack([b[...,:3]*(b[...,3]/np.maximum(A,1e-4))[...,None],A])
        if s not in('livro',): b[...,3]*=np.clip((156-rr)/6,0,1) if s!='pocao' else 1
        Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)).save(f'arte/ic_{s}_{l}.png')
# líquidos
def liquido(nome,c1,c2,c3,nivel,l,seed):
    n=ruido(T,T,6,5,seed);n2=ruido(T,T,5,8,seed+1);w=ruido(T,T,5,6,seed+2);d=n+.35*np.sin((xx*.02+w*9));r=np.clip(rr/152,0,1)
    topo=200+152-2*152*nivel+5*np.sin(xx/24)+3*np.sin(xx/11+1);dentro=np.clip(topo*0+yy-topo,0,1)
    base=lerp(cor(c1),cor(c2),np.clip(d*1.1-.25,0,1)[...,None]);base=lerp(base,cor(c3),np.clip((n2-.72)*3,0,.35)[...,None])
    base=base*(1.15-.85*r[...,None]**2.6)
    vazio=lerp(cor('#0c0a0c'),cor('#241f22'),(1-r)[...,None])
    men=np.exp(-((yy-topo-2)/4.)**2)[...,None];img=vazio*(1-dentro[...,None])+base*dentro[...,None];img=img+men*(cor(c3)*.8)
    if l=='b':
        an2=((an+math.pi/8)%(math.pi/4));k=np.floor((an+math.pi)/(math.pi/8));kk=np.random.default_rng(3).random(20)[k.astype(int)];rad=np.floor(rr/50)
        kk2=np.random.default_rng(5).random(400)[(k*4+rad).astype(int)];img=img*(.72+.62*kk2[...,None])
        q=ruido(T,T,2,26,seed+4)[...,None];img=img*(.8+.4*q)
    # vidro
    e1=np.exp(-(((xx-140)/52)**2+((yy-112)/26)**2)*1.2);rim=np.clip((rr-128)/24,0,1)**2*np.clip(-(np.sin(an+.7)),0,1)
    k={'a':.55,'b':.18,'c':.5}[l];img=img+e1[...,None]*k+rim[...,None]*.18
    ar=np.exp(-((rr-138)/5.)**2)*np.clip(np.sin(an-.5),0,1)*.35;img=img+ar[...,None]*cor(c3)
    A=np.clip(157-rr,0,1);Image.fromarray((np.clip(np.dstack([img,A]),0,1)*255).astype(np.uint8)).save(f'arte/{nome}_{l}.png')
for l in 'abc':
    liquido('vida','#4a0608','#c4201c','#ff6a4a',.74,l,11);liquido('mana','#071a4a','#2360d8','#7fc0ff',.58,l,12)
# crânio de remate e lacaio pequeno
for l in 'abc':
    im=Image.open(f'o3/sk_cr_{l}.png');im.crop(im.getbbox()).save(f'arte/cranio_{l}.png')
