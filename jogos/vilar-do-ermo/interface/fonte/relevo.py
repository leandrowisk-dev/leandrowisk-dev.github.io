"""Relevo por mapa de altura: máscara -> chanfro -> luz. Tudo sai em RGBA."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
def ruido(h,w,oit=5,base=4,seed=0,pers=.5,asp=1.0):
    r=np.random.default_rng(seed);o=np.zeros((h,w),np.float32);a=1;t=0
    for i in range(oit):
        n=base*2**i;gy=max(2,int(n*h/max(h,w)*asp)+2);gx=max(2,int(n*w/max(h,w))+2)
        g=r.random((gy,gx)).astype(np.float32)
        im=np.asarray(Image.fromarray(g).resize((w,h),Image.BICUBIC));o+=a*im;t+=a;a*=pers
    o/=t;return (o-o.min())/(o.max()-o.min()+1e-6)
def g(a,s): return nd.gaussian_filter(a,s)
def lerp(a,b,t): return a+(b-a)*t
def cor(c): c=c.lstrip('#');return np.array([int(c[i:i+2],16)/255 for i in(0,2,4)],np.float32)
def chanfro(m,larg,perfil='redondo'):
    d=nd.distance_transform_edt(m>.5);t=np.clip(d/larg,0,1)
    if perfil=='redondo': t=np.sqrt(np.clip(1-(1-t)**2,0,1))
    elif perfil=='macio': t=t*t*(3-2*t)
    elif perfil=='gota': t=np.sin(t*np.pi/2)**.7
    return t.astype(np.float32)
MAT={ # cor clara, cor funda, brilho, dureza, metal, aspereza
 'ferro':dict(c='#4b4a4b',f='#131213',esp=.5,exp=20,met=.55,asp=.5,gume='#b4aca3',ferr='#4c2c1a'),
 'pedra':dict(c='#77736c',f='#2b2927',esp=.05,exp=8,met=0,asp=1.6,gume='#a9a498'),
 'pedra_esc':dict(c='#45433f',f='#161514',esp=.05,exp=8,met=0,asp=1.6,gume='#7a766c'),
 'ouro':dict(c='#c9963f',f='#3f240c',esp=.9,exp=26,met=.8,asp=.35,gume='#ffe9a8'),
 'latao':dict(c='#94713a',f='#2a1a0b',esp=.7,exp=22,met=.7,asp=.5,gume='#e9cd8c'),
 'prata':dict(c='#7f8488',f='#15181b',esp=.95,exp=30,met=.85,asp=.3,gume='#eef4f4'),
 'osso':dict(c='#d9c9a1',f='#5a4526',esp=.22,exp=14,met=0,asp=.55,gume='#fff6dc'),
 'cera':dict(c='#2c6e60',f='#0a2a26',esp=.75,exp=34,met=0,asp=.18,gume='#7fd3bd'),
 'couro':dict(c='#4a2f20',f='#170d08',esp=.22,exp=12,met=0,asp=1.1,gume='#8a5f41'),
 'veludo':dict(c='#3a2236',f='#120a12',esp=.0,exp=8,met=0,asp=.5,gume='#6c4a66'),
}
def acender(h,alfa,mat,seed=1,escala=1.0,quente=None,cor_mapa=None,rug=1.0,luz=(-.45,-.75,.62),gasto=1.0):
    """h em pixels de altura. devolve RGB float"""
    M={**MAT[mat]} if isinstance(mat,str) else {**{k:v for k,v in MAT['ferro'].items() if k!='ferr'},**mat}
    H,W=h.shape
    n1=ruido(H,W,6,max(6,int(max(H,W)/40)),seed);n2=ruido(H,W,3,max(10,int(max(H,W)/5)),seed+7)
    hh=h+M['asp']*rug*(n1*3.2+n2*.8)*escala
    if mat=='ferro': # marteladas
        n3=ruido(H,W,2,max(5,int(max(H,W)/26)),seed+3);hh=hh+np.minimum(n3,.55)*3.2*rug
    if mat=='osso':
        n4=ruido(H,W,4,max(4,int(max(H,W)/60)),seed+9,asp=5);hh=hh+n4*1.6
    gy,gx=np.gradient(g(hh,.7));k=1.0
    nx,ny,nz=-gx*k,-gy*k,np.ones_like(hh);l=np.sqrt(nx*nx+ny*ny+nz*nz);nx/=l;ny/=l;nz/=l
    L=np.array(luz,np.float32);L/=np.linalg.norm(L)
    dif=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1)
    Hf=L+np.array([0,0,1]);Hf/=np.linalg.norm(Hf)
    esp=np.clip(nx*Hf[0]+ny*Hf[1]+nz*Hf[2],0,1)**M['exp']
    L2=np.array([.6,.55,.5]);L2/=np.linalg.norm(L2);reb=np.clip(nx*L2[0]+ny*L2[1]+nz*L2[2],0,1)
    borr=g(h,7*escala);cav=np.clip((borr-h)/(6*escala),0,1);cri=np.clip((h-g(h,2.2*escala))/(1.5*escala),0,1)
    ao=1-.72*cav
    c,f,gm=cor(M['c']),cor(M['f']),cor(M['gume'])
    v=np.clip(.25+.75*(1-cav)+(n1-.5)*.55+(n2-.5)*.25,0,1)[...,None]
    alb=f*(1-v)+c*v
    if cor_mapa is not None: alb=cor_mapa*(.6+.5*v)
    if 'ferr' in M:
        r=np.clip((ruido(H,W,5,8,seed+21)-.56)*5+cav*.8,0,1)[...,None]*.42;alb=alb*(1-r)+cor(M['ferr'])*r*.7
    # reflexo de ambiente (metal): faixa clara no alto, escura no horizonte
    a=ny*-.9+nx*-.35;amb=.28+.5*np.clip(a,0,1)**1.2+.18*np.exp(-((a+.45)/.16)**2)
    met=M['met'];base=alb*((.30+.95*dif+.10*reb)[...,None])*(1-met)+alb*((.12+1.05*dif*.55+1.7*amb*np.clip(.4+dif,0,1))[...,None])*met
    out=base*ao[...,None]+esp[...,None]*M['esp']*lerp(np.ones(3),c/c.max(),met)
    out=out*(1-(cri*.45*gasto)[...,None])+gm*((cri*.45*gasto)[...,None])*(.35+.8*dif[...,None])
    if quente is not None: out=out+quente
    return np.clip(out,0,1.5)
def salvar(rgb,alfa,nome,sombra=None):
    H,W=alfa.shape;rgb=np.clip(rgb,0,1);a=np.clip(alfa,0,1)
    if sombra: # (dx,dy,borrão,força)
        dx,dy,s,k=sombra;sh=g(nd.shift(a,(dy,dx),order=1),s)*k;A=a+sh*(1-a);rgb=rgb*(a/np.maximum(A,1e-4))[...,None];a=A
    Image.fromarray((np.dstack([rgb,a])*255+.5).astype(np.uint8)).save(nome)
def ler(n): return np.asarray(Image.open(n).convert('L')).astype(np.float32)/255
def lerc(n): return np.asarray(Image.open(n).convert('RGBA')).astype(np.float32)/255
