src=open('icones.py').read().split("def gravura(b)")[0]
src=src.replace("gerar({'lasca'","0 and gerar({'lasca'");exec(src)
import sys
TEAL=np.array([.25,.95,.72]);BR=np.array([1.,.46,.10]);GE=np.array([.55,.85,1.])
def flecha(x,w,h,t): return f'<path fill="#fff" d="M{x},{200-h}L{x+t},{200-h}L{x+w+t},200L{x+t},{200+h}L{x},{200+h}L{x+w},200Z"/>'
raio=lambda n,a,b,w,cx=200,cy=200,f=0:''.join(fio([(cx+math.cos(q)*a,cy+math.sin(q)*a),(cx+math.cos(q)*(b if i%2 else b*.86),cy+math.sin(q)*(b if i%2 else b*.86))],lambda t:w*(1-t)+1) for i,q in enumerate([f+k*2*math.pi/n for k in range(n)]))
estrela=lambda x,y,r:'<polygon fill="#fff" points="'+' '.join('%.1f,%.1f'%(x+math.cos(-math.pi/2+i*math.pi/4)*(r if i%2==0 else r*.36),y+math.sin(-math.pi/2+i*math.pi/4)*(r if i%2==0 else r*.36)) for i in range(8))+'"/>'
mao=''
for i,(x,a,l) in enumerate(((150,-.34,60),(176,-.12,78),(204,.03,84),(231,.20,72),(120,-.95,46))):
    b=(200+(x-200)*.75,262 if i<4 else 285)
    p=b
    for k,s in enumerate((.50,.32,.24)):
        ln=l*s*1.75;aa=a*(1+.12*k);q=(p[0]+math.sin(aa)*ln,p[1]-math.cos(aa)*ln);mao+=osso(*p,*q,20-4*k);p=(q[0]+math.sin(aa)*3,q[1]-math.cos(aa)*3)
for x in(168,186,206,226): mao+=osso(200+(x-200)*.75,268,200+(x-200)*.45,330,15)
frag=lambda x,y,l,a:folha(x,y,l,a,.17)+folha(x,y,l,a,.0001)+'<polygon fill="#fff" points="%s"/>'%' '.join('%.1f,%.1f'%(x+math.cos(a)*u*l-math.sin(a)*v*l,y+math.sin(a)*u*l+math.cos(a)*v*l) for u,v in((0,0),(.3,.13),(1,0),(.3,-.13)))
gerar({'av_s':dict(w=T,h=T,s=flecha(186,66,104,42)+flecha(262,66,104,42)),
 'cova_m':dict(w=T,h=T,s=mao),
 'cova_b':dict(w=T,h=T,s=''.join('<ellipse cx="%.0f" cy="%.0f" rx="30" ry="19" fill="#fff"/>'%(200+math.cos(a)*122,300+math.sin(a)*40) for a in[i*2*math.pi/15 for i in range(15)])),
 'cova_v':dict(w=T,h=T,s=''.join(fio(bez((200+math.cos(a)*170,250+math.sin(a)*150),(200+math.cos(a+.3)*150,252+math.sin(a+.3)*120),(200+math.cos(a+.7)*130,262+math.sin(a+.7)*90),(200+math.cos(a+1)*104,280+math.sin(a+1)*50)),lambda t:4+15*t) for a in[math.pi+.05+i*.47 for i in range(6)])),
 'gelo':dict(w=T,h=T,s=''.join(frag(148+math.cos(a)*40,212+math.sin(a)*40,l,a) for a,l in((-.62,128),(-.38,172),(-.14,150),(.10,186),(.34,150),(.58,130)))),
 'vela':dict(w=T,h=T,s='<path fill="#fff" d="M150,150C170,140 230,140 250,150V352H150Z"/>'+''.join(f'<path fill="#fff" d="M{x-w},150V{y}A{w},{w} 0 0 0 {x+w},{y}V150Z"/>' for x,w,y in((160,9,236),(181,7,196),(241,8,216),(222,6,182)))),
 'vela2':dict(w=T,h=T,s='<path fill="#fff" d="M152,214C170,204 230,204 248,214V352H152Z"/>'+''.join(f'<path fill="#fff" d="M{x-w},214V{y}A{w},{w} 0 0 0 {x+w},{y}V214Z"/>' for x,w,y in((162,9,290),(184,7,250),(239,8,274)))),
 'fumo':dict(w=T,h=T,s=fio(bez((200,190),(150,150),(262,130),(206,96))+bez((206,96),(170,74),(196,48),(236,60))[1:]+bez((236,60),(262,72),(250,100),(228,90))[1:],lambda t:9+20*math.sin(t*math.pi*.92)**1.1)),
 'pavio':dict(w=T,h=T,s=fio([(200,206),(200,190),(205,176)],9)),
 'raios2':dict(w=T,h=T,s=raio(18,70,152,26,262,150)),'raios3':dict(w=T,h=T,s=raio(16,60,140,26,146,236,.1)),
 'astros':dict(w=T,h=T,s=estrela(86,128,40)+estrela(154,76,46)+estrela(246,76,46)+estrela(314,128,40)),
 'orbita':dict(w=T,h=T,s=fio([(200+math.cos(a)*140,150-math.sin(a)*62) for a in[math.pi*(-.08+1.16*i/40) for i in range(41)]],7)),
 'lume':dict(w=T,h=T,s='<path fill="#fff" d="M200,372C110,372 58,310 62,238C64,196 88,176 86,132C108,150 116,170 114,192C132,168 138,120 126,78C162,98 176,128 174,158C190,132 200,92 190,40C232,74 244,122 234,160C250,142 256,118 254,92C284,122 292,158 284,190C296,180 304,166 306,146C330,176 340,206 338,240C338,316 290,372 200,372Z"/>'),
 'sobe':dict(w=T,h=T,s=''.join(fio([(200+math.sin(a)*70,360),(200+math.sin(a)*230,360-math.cos(a)*300)],lambda t:44*t+3) for a in(-1.0,-.6,-.2,.2,.6,1.0)))})
L=lambda n:ler(f'masc/{n}.png')
def cam(b,m,c,k=1.,brilho=0):
    if brilho: q=Z();q[...,:3]=c;q[...,3]=np.clip(g(m,brilho)*1.2,0,1);b=sobre(b,q)
    q=Z();q[...,:3]=c;q[...,3]=m*k;return sobre(b,q)
def relo(b,m,mat,larg,alt,mapa=None,seed=2):
    s=Z();s[...,3]=np.clip(g(nd.shift(m,(5,0),order=1),5)*.8,0,1);b=sobre(b,s);q=Z();q[...,:3]=acender(chanfro(m,larg)*alt,m,mat,seed=seed,cor_mapa=mapa);q[...,3]=m;return sobre(b,q)
cr=lambda e,x,y,k=1:(lambda f:np.dstack([f[...,:3]*k,f[...,3:]]))(R('sk_cr_c',e,x,y))
def soma(b,c,s=8): h=Z();h[...,3]=np.clip(g(c[...,3],s)*.9,0,1);return sobre(sobre(b,h),c)
def faz(n):
    b=Z()
    if n=='avancar':
        b=cam(b,L('av_s'),lerp(TEAL,np.ones(3),.45),1,12);b=soma(b,cr(.98,-62,4,1.12))
    if n=='cova':
        b=cam(b,L('cova_v'),lerp(TEAL,np.ones(3),.25),.95,8)
        poço=np.clip((1-np.hypot((xx-200)/120,(yy-300)/40))*14,0,1);q=Z();q[...,:3]=np.array([.02,.10,.08])+TEAL*np.exp(-((yy-330)/24.)**2)[...,None]*.6;q[...,3]=poço;b=sobre(b,q)
        pm=np.broadcast_to(cor('#77736c'),(T,T,3));bo=L('cova_b');b=relo(b,bo*(yy<305),'pedra',12,14);b=relo(b,L('cova_m'),'osso',9,10);b=relo(b,bo*(yy>=296),'pedra',12,14)
    if n=='sopro':
        m=L('gelo');c=Z();c[...,:3]=GE;c[...,3]=np.clip(g(m,20)*1.1,0,.8);b=sobre(b,c);b=relo(b,m,'prata',9,12,np.broadcast_to(np.array([.62,.88,1.]),(T,T,3)));b[...,:3]=np.clip(b[...,:3]*1.35,0,1)
        b=soma(b,cr(.86,-70,6,1.05))
    if n=='vela':
        gl=Z();gl[...,:3]=BR;gl[...,3]=np.clip(1-np.hypot(xx-200,yy-120)/150,0,1)**1.5*.85;b=sobre(b,gl);b=relo(b,L('vela'),'osso',22,20);b=cam(b,L('pavio')*0+np.clip(nd.shift(L('pavio'),(-56,0),order=1),0,1),cor('#120c08'));b=chama(b,202,150,124,BR,np.array([1,.94,.62]))
    if n=='apagar':
        b=cam(b,L('fumo'),np.array([.80,.86,.88]),.9,10);b=relo(b,L('vela2'),'osso',22,20);b=cam(b,L('pavio'),cor('#1a100a'));e=np.clip((9-np.hypot(xx-205,yy-177))/2,0,1);b=cam(b,e,np.array([1,.42,.1]),1,9)
    if n=='ergue':
        b=cam(b,L('sobe')*np.clip((370-yy)/250,0,1)*np.clip((yy-50)/120,0,1),TEAL,.8,6);c=R('sk_ergue_c',1.0,0,24);b=soma(b,c)
    if n=='atordoa':
        b=soma(b,cr(.86,0,44));o=np.array([1,.86,.36]);b=cam(b,L('orbita'),o,.9,5);b=relo(b,L('astros'),'ouro',12,12);b[...,:3]=np.clip(b[...,:3]*1.1,0,1)
    if n=='duasvezes':
        b=cam(b,L('raios2'),lerp(TEAL,np.ones(3),.2),.75,8);b=soma(b,cr(.62,62,-50,.75));b=cam(b,L('raios3'),lerp(TEAL,np.ones(3),.35),1,8);b=soma(b,cr(.74,-54,36,1.08))
    if n=='fogo':
        m=L('lume');q=Z();q[...,:3]=BR;q[...,3]=np.clip(g(m,16)*1.1,0,1)*.9;b=sobre(b,q);d=np.clip(nd.distance_transform_edt(m>.5)/30,0,1)
        q=Z();q[...,:3]=lerp(np.array([.93,.20,.02]),np.array([1.,.74,.20]),(d**1.2)[...,None]);q[...,3]=m;b=sobre(b,q)
        c=cr(.80,0,46);gg=np.clip((yy-190)/200,0,1)[...,None]*BR*.35;c[...,:3]=c[...,:3]*np.array([1.05,.95,.85])+gg*.5;b=soma(b,c,12)
    sh=np.clip(g(nd.shift(b[...,3],(6,0),order=1),8)*.8,0,1);A=b[...,3]+sh*(1-b[...,3]);b=np.dstack([b[...,:3]*(b[...,3]/np.maximum(A,1e-4))[...,None],A])
    b[...,3]*=np.clip((156-rr)/6,0,1);Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8)).save(f'arte/ic_{n}_c.png')
N=sys.argv[1:] or('avancar','cova','sopro','vela','apagar','ergue','atordoa','duasvezes','fogo')
for n in N: faz(n)
o=Image.new('RGB',(1500,430),(24,22,28))
for i,n in enumerate(('avancar','cova','sopro','vela','apagar','ergue','atordoa','duasvezes','fogo')):
    im=Image.open(f'arte/ic_{n}_c.png');im.thumbnail((300,300));p=im.resize((74,74));o.paste(im.resize((290,290)),(i%5*300,0),im.resize((290,290))) if i<5 else 0;
    o.paste(p,(i*100+10,320),p)
o2=Image.new('RGB',(1500,730),(24,22,28))
for i,n in enumerate(('avancar','cova','sopro','vela','apagar','ergue','atordoa','duasvezes','fogo')):
    im=Image.open(f'arte/ic_{n}_c.png').resize((300,300));o2.paste(im,(i%5*300,i//5*300),im);p=im.resize((74,74));o2.paste(p,(1200+i%4*75,300+i//4*90),p)
o2.crop((0,0,1500,600)).save('x.png')
