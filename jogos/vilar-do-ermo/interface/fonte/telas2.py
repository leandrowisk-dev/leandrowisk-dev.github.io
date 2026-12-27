import sys,math
import telas as T_
from telas import *
from simbolos import si,SI
import numpy as np
from PIL import Image
t=T['c'];LEG=RAR['lendario'];VERDE='#5fe6b8';OURO='#ffd36a';BRASA='#ff9a5a';OSSO='#f0ead8'
im0=T_.im
def np9(n,x,y,w,h,cut,esc,st='',ext='png'):
    c=cut if isinstance(cut,tuple) else(cut,)*4;b=' '.join(f'{k*esc}px' for k in c)
    return f'<div class=p style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-style:solid;border-color:transparent;border-width:{b};border-image:url(arte/{n}.{ext}) {" ".join(map(str,c))} fill stretch;{st}"></div>'
laje=lambda x,y,w,h,e='':np9('c_laje'+('_'+e if e else ''),x,y,w,h,60,.5)
def placa(x,y,w,h,e=''): return np9('c_placa'+('_'+e if e else ''),x,y,w,h,(70,150,70,150),.5)
def im(n,x,y,w,h=None,st='',ext='png'):
    h=h or w
    if n=='c_aba': return laje(x,y,w,h)
    if n=='c_aba_s': return laje(x,y,w,h,'viva')
    if n=='c_placa': return placa(x,y,w,h)
    return im0(n,x,y,w,h,st,ext)
T_.im=im
def bot(txt,x,y,w,h,e='',s=None,fs=27,cor=None):
    k=0;r=laje(x,y,w,h,e);c={'fechada':'#8d908c'}.get(e,t['claro'])
    if s: k=30;r+=f'<div class="p t sm" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;display:flex;align-items:center;justify-content:center;gap:10px;font-size:{fs}px;color:{cor or c}">{si(s,0,0,30).replace("class=p","").replace("left:0px;top:0px;","")}<span>{txt}</span></div>'
    else: r+=f'<div class="p t sm" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;display:flex;align-items:center;justify-content:center;font-size:{fs}px;line-height:{fs}px;color:{cor or c};text-align:center">{txt}</div>'
    return r
def principal(txt,x=928,y=608,w=336,h=100,fs=42,e=''):
    return placa(x,y,w,h,e)+f'<div class="p t" style="left:{x}px;top:{y-2}px;width:{w}px;height:{h}px;display:flex;align-items:center;justify-content:center;font-size:{fs}px;color:{"#2a1a0c" if e!="fechada" else "#b9b4a6"};text-shadow:{"0 1px 0 #fff8,0 -1px 0 #0006" if e!="fechada" else "0 2px 2px #000"}">{txt}</div>'
def selo(x,y,n,D=28): return f'<div class=p style="left:{x}px;top:{y}px;width:{D}px;height:{D}px;border-radius:50%;background:#ffd36a;border:2px solid #1c0f06;color:#1c0f06;text-align:center;font:700 {D*.72}px/{D-4}px \'{t["num"]}\';font-variant-numeric:lining-nums">{n}</div>'
grosso=lambda x,y,w,h,st='':quadro('c',x,y,w,h,'c_chapa','c_canto',.32,m=11,st=st)
fino=lambda x,y,w,h,st='',esc=.17:quadro('c',x,y,w,h,'c_chapa','c_canto',esc,m=6,st=st)
dinheiro=lambda o='1.240',f='52':si('moeda',876,19,32,'#ffcf5a')+tx(o,914,21,90,'n sm','font-size:25px;line-height:29px')+si('ferro',1008,18,34,'#cfd8de')+tx(f,1050,21,60,'n sm','font-size:25px;line-height:29px')
LIVRO=(('Herói',128),('Habilidades',182),('Mapa',116),('Missões',146))
def cabeca(abas,sel,din=True,fundo='c_fundo',eng=True):
    s=cab('c')+im0(fundo,0,0,1280,720,ext='jpg');x=22
    for i,(n,w) in enumerate(abas):
        s+=laje(x,3,w,70,'viva' if i==sel else '')+tx(n,x,25,w,'c t sm',f'font-size:27px;line-height:30px;color:{t["abas"] if i==sel else t["aba"]}');x+=w+6
    if din: s+=dinheiro()
    if eng: s+=laje(1118,4,68,66)+si('engrenagem',1136,21,32,OSSO)
    return s+laje(1192,4,68,66)+si('fecha',1211,22,30,OSSO)
grau=lambda x,y,n,tot,peca=0,L=30,p=34:''.join(im0('c_grau' if i<n else 'c_grau_peca' if i<n+peca else 'c_grau_vazio',x+i*p,y,L) for i in range(tot+peca if peca else tot))
# ---------------------------------------------------------------- habilidades
def habilidades():
    s=cabeca(LIVRO,1,din=False)
    G=(('Básica','osso',2),('Principal','lasca',3),('Exército','cranio',3),('Corpos','cova',5),('Frio e brasa','meio',1),('Suprema','suprema',1))
    for i,(n,k,q) in enumerate(G):
        y=88+i*77;v=i==3;s+=laje(14,y,178,70,'viva' if v else '')+si(k,28,y+20,30,OSSO if v else '#c9ccc6')+tx(n,66,y+21,112,'t sm',f'font-size:{24 if n!="Frio e brasa" else 21}px;line-height:28px;color:{t["abas"] if v else t["aba"]}')
    s+=fio('c',22,551,162)
    s+=laje(14,570,178,64)+si('elo',28,587,28,'#c9ccc6')+tx('Especial',64,588,120,'t sm',f'font-size:24px;line-height:28px;color:{t["aba"]}')
    s+=laje(14,642,178,64)+si('guarda',28,659,28,'#c9ccc6')+tx('Builds',64,660,124,'t sm',f'font-size:24px;line-height:28px;color:{t["aba"]}')
    cx=561
    # escolher habilidade
    for x,w,n,ic,v in((206,226,'Estalar','estalar',1),(440,246,'Cova antiga','cova',0)):
        s+=laje(x,86,w,82,'viva' if v else '')+bt('c',x+46,127,70,ic)+tx(n,x+88,113,w-92,'t sm',f'font-size:{25}px;line-height:28px;color:{t["abas"] if v else t["aba"]}')
    s+=im0('c_grau',716,90,46)+tx('3',764,82,40,'n sm','font-size:50px;line-height:58px')+tx('pontos',798,102,130,'t sm','font-size:28px;line-height:32px')+tx('Trocar é grátis',716,140,200,'fr sm','font-size:21px;line-height:24px')
    # a habilidade: cabeça da espinha
    for y in(280,380): s+=f'<img class=p src="arte/c_espinha.png" style="left:{cx-15}px;top:{y}px;width:30px;height:100px">'
    s+=bt('c',cx,226,112,'estalar','ult')
    s+=tx('Estalar ossos',206,192,286,'t sm','font-size:39px;line-height:42px')+si('cova',207,240,22,t['fraca'])+tx('Gasta 1 corpo',234,239,200,'fr sm','font-size:21px;line-height:24px')
    s+=tx('Grau <span class=n>3</span>',636,186,180,'t sm','font-size:27px;line-height:30px')+grau(632,222,3,5)+laje(822,184,94,84,'tocada')+si('mais',850,207,38,OSSO)
    # costelas e ajustes
    A=((292,('Alcança mais longe','grupo','grupo',1),('Mais forte no centro','alvo','um alvo',0)),(376,('Estoura e se ergue','cranio','exército',0),('Grupo dá mana','mana','mana',1)))
    for y,*cs in A:
        for j,(n,k,tg,v) in enumerate(cs):
            x=206 if j==0 else 630
            s+=im0('c_costela'+('' if v else '_apagada'),482 if j==0 else 570,y+8,70,34,'' if j==0 else 'transform:scaleX(-1);')
            s+=laje(x,y,286,76,'escolhida' if v else '')+si(k,x+16,y+21,34,VERDE if v else '#c9ccc6')+tx(n,x+60,y+13,222,'t sm',f'font-size:24px;line-height:28px;color:{t["abas"] if v else t["claro"]}')+tx(tg,x+60,y+42,200,'sm',f'font-size:20px;line-height:22px;color:{"#c8f5e4" if v else t["fraca"]}')
            if v: s+=si('certo',x+250,y+44,22,VERDE)
    # transformação
    for i,(n,ic,k,tg) in enumerate((('Atordoa','atordoa','defesa','defesa'),('Estoura duas vezes','duasvezes','alvo','um alvo'),('Vira fogo','fogo','fogo','fogo, grupo'))):
        x=206+i*241;v=i==2;s+=laje(x,462,228,150,'tocada' if v else '')
        if v: s+=np9('c_sel',x-10,452,248,170,90,.42)
        s+=bt('c',x+114,508,84,ic,'ult')+tx(n,x,555,228,'c t sm',f'font-size:25px;line-height:28px')
        s+=f'<div class="p sm" style="left:{x}px;top:582px;width:228px;display:flex;justify-content:center;gap:6px;font-size:20px;line-height:22px;color:{t["claro"] if v else t["fraca"]}">{si(k,0,0,20).replace("class=p","").replace("left:0px;top:0px;","")}{tg}</div>'
    # barra
    s+=tx('Na barra',206,630,80,'t fr sm','font-size:23px;line-height:26px')
    for i,ic in enumerate(('estilhaco','avancar','estalar','cortejo')): s+=bt('c',318+i*80,666,68,ic)
    s+=bt('c',650,666,78,'trevas','ult')
    s+=si('defesa',722,644,36,BRASA)+tx('Falta defesa',766,634,150,'t sm',f'font-size:25px;line-height:28px;color:{BRASA}')+tx('na sua barra',766,664,150,'fr sm','font-size:21px;line-height:24px')
    # painel
    X,W=944,320;s+=grosso(X,96,W,408)
    s+=bt('c',X+60,154,76,'fogo','ult')+tx('Vira fogo',X+108,120,W-114,'t','font-size:36px;line-height:38px')+tx('Transformação',X+108,159,W-114,'fr','font-size:21px;line-height:24px')
    s+=tx('O estouro passa a ser de fogo e deixa todos com Queimadura.',X+22,202,W-40,'','font-size:24px;line-height:28px')
    s+=f'<div class=p style="left:{X+18}px;top:300px;width:{W-36}px;height:100px;background:#0008"></div>'
    s+=tx('Dano',X+24,307,120,'c fr','font-size:20px;line-height:22px')+tx('20 <span class=mais>▸ 22</span>',X+24,330,120,'c n','font-size:31px;line-height:34px')
    s+=tx('Queima',X+160,307,130,'c fr','font-size:20px;line-height:22px')+tx('0 <span class=mais>▸ 3 s</span>',X+160,330,130,'c n','font-size:31px;line-height:34px')
    s+=tx('com 1 ponto',X+18,372,W-36,'c fr','font-size:20px;line-height:22px')
    s+=si('elo',X+22,416,32,VERDE)+tx('Combina com Apagar',X+62,412,W-70,'t mais','font-size:25px;line-height:28px')+tx('Ele cobra quem arde.',X+62,441,W-70,'','font-size:22px;line-height:25px')
    return s+bot('Provar uma luta',928,524,336,74)+principal('Usar <span class=n style="font-size:41px;margin:0 9px">1</span> ponto',fs=39)
# ---------------------------------------------------------------- mapa
mx=lambda x:14+(x-18)*916/868
my=lambda y:84+(y-24)*622/548
def marco(tipo,x,y,D,nome='',sel=False,dx=0,extra=''):
    X,Y=mx(x),my(y);s=''
    cor={'vencer':'#ff8a4a','vencida':VERDE,'base':VERDE,'porta':OSSO,'circulo':OURO,'mare':'#9fd0ff'}[tipo];sy={'vencer':'torre','vencida':'torre','base':'abadia','porta':'porta','circulo':'circulo','mare':'mare'}[tipo]
    if sel: s+=f'<div class=p style="left:{X-D}px;top:{Y-D}px;width:{2*D}px;height:{2*D}px;background:radial-gradient(circle,#ffe2a0aa 30%,transparent 66%)"></div>'
    E=D*400/374
    if tipo in('circulo','mare'):
        k=D*.72;s+=f'<div class=p style="left:{X-k/2}px;top:{Y-k/2}px;width:{k}px;height:{k}px;transform:rotate(45deg);background:linear-gradient(135deg,#3a3320,#14110a);border:3px solid {cor};box-shadow:0 3px 8px #000,inset 0 0 0 2px #0008"></div>'+si(sy,X-D*.26,Y-D*.26,D*.52,cor)
    elif tipo=='porta': s+=np9('c_laje',X-D/2,Y-D/2,D,D,60,.32)+si(sy,X-D*.29,Y-D*.29,D*.58,cor)
    else: s+=im0('c_ult' if tipo=='vencer' else 'c_bt',X-E/2,Y-E/2,E)+si(sy,X-D*.21,Y-D*.22,D*.42,cor)
    if tipo in('vencida',): s+=f'<div class=p style="left:{X+D*.2}px;top:{Y+D*.16}px;width:26px;height:26px;border-radius:50%;background:#0d4a3a;border:2px solid {VERDE}"></div>'+si('certo',X+D*.2+4.5,Y+D*.16+5,17,'#fff')
    if tipo in('base','vencida'): s+=si('vela',X-D*.62,Y+D*.02,26,'#ffd98a')
    if nome: s+=f'<div class=p style="left:{X+dx-len(nome)*6.5-22}px;top:{Y+D*.5+(5 if tipo in("circulo","mare") else -2)}px;width:{len(nome)*13+44}px;height:36px;background:radial-gradient(ellipse 50% 62% at 50% 50%,#08090bee 45%,transparent)"></div>'+tx(nome,X-130+dx,Y+D*.5+(8 if tipo in('circulo','mare') else 1),260,'c t sm','font-size:25px;line-height:27px')
    if extra: s+=tx(extra,X-130+dx,Y+D*.5+(34 if nome else 6),260,'c n sm',f'font-size:22px;line-height:24px;color:{cor}')
    return s
def foto(n,x,y,w,h,pos='center'): return f'<div class=p style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:url(arte/{n}.jpg) {pos}/cover;box-shadow:inset 0 0 40px #000"></div><div class=p style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-shadow:inset 0 0 34px 6px #000c"></div>'+quadro_vazio(x,y,w,h)
def quadro_vazio(x,y,w,h,esc=.12,m=5): B=400*esc;return f'<div class=p style="left:{x-m}px;top:{y-m}px;width:{w+2*m}px;height:{h+2*m}px;border:{B}px solid transparent;border-image:url(arte/c_canto9.png) 400 stretch"></div>'
premio=lambda x,y,s_,txt,cor=OSSO,w=250,fs=24:si(s_,x,y,30,cor)+tx(txt,x+42,y+1,w,'',f'font-size:{fs}px;line-height:28px')
def mapa_tela(vencida=False):
    s=cabeca(LIVRO,2,din=False)
    s+=im0('c_mapa',14,84,916,622,ext='jpg')+quadro_vazio(14,84,916,622,.17,5)
    s+=marco('vencer',235,160,92,'Pedralva da Feira',not vencida)+marco('vencer',638,236,84,'Vilar do Ermo')
    s+=marco('vencida',200,446,80,'Casal do Souto',vencida,dx=6)+marco('base',428,507,88,'São Romão')
    s+=marco('porta',96,392,58,'Masmorra')+marco('circulo',727,408,62,'Círculo',extra='4:12')+marco('mare',524,430,62,'Maré',extra='12 min')
    X,Y=mx(330),my(484);s+=f'<div class=p style="left:{X-24}px;top:{Y-24}px;width:48px;height:48px;border-radius:50%;background:radial-gradient(circle,#5fffd0aa,transparent 68%)"></div>'+si('voce',X-15,Y-16,32,'#fff','transform:rotate(-70deg);')
    # dois dedos: a única dica
    X,W=944,320;s+=grosso(X,96,W,488)
    if not vencida:
        s+=foto('lugar_pedralva',X+18,116,W-36,138)+tx('Pedralva da Feira',X+10,264,W-20,'c t','font-size:34px;line-height:38px')
        s+=si('torre',X+62,306,24,BRASA)+tx('Fortaleza por vencer',X+92,305,220,'',f'font-size:23px;line-height:26px;color:{BRASA}')
        s+=fio('c',X+28,340,W-56)
        s+=tx('Perigo',X+26,364,90,'fr','font-size:23px;line-height:26px')+''.join(si('cranio',X+128+i*36,361,30,'#ff8a4a' if i<3 else '#4a4f52') for i in range(5))
        s+=tx('Quem a vence ganha',X+30,402,280,'t','font-size:26px;line-height:30px')
        s+=premio(X+36,440,'suprema','1 peça Lendária',LEG)+premio(X+36,480,'vela','Viagem e mercador','#ffd98a')+premio(X+36,520,'porta','Uma masmorra')
        s+=principal('Ir até lá')
    else:
        s+=foto('lugar_casal',X+18,116,W-36,138)+tx('Casal do Souto',X+10,264,W-20,'c t','font-size:34px;line-height:38px')
        s+=si('certo',X+66,307,24,VERDE)+tx('Fortaleza vencida',X+98,305,220,'mais','font-size:23px;line-height:26px')
        s+=fio('c',X+28,340,W-56)+tx('Lá você encontra',X+30,366,280,'t','font-size:26px;line-height:30px')
        s+=premio(X+36,406,'balanca','Mercador')+premio(X+36,446,'martelo','Ferreiro')+premio(X+36,486,'bau','Baú')
        s+=premio(X+36,526,'porta','Masmorra ao lado',VERDE)
        s+=principal('Viajar')
    return s
# ---------------------------------------------------------------- missões
def barrinha(x,y,w,n,tot): 
    g_=4;k=(w-g_*(tot-1))/tot;return ''.join(f'<div class=p style="left:{x+i*(k+g_)}px;top:{y}px;width:{k}px;height:14px;background:{"linear-gradient(#7df5cd,#1f9c78)" if i<n else "#0c0e10"};border:1.5px solid {"#0a3a2c" if i<n else "#4c5356"}"></div>' for i in range(tot))
def missoes():
    s=cabeca(LIVRO,3,din=False)
    C=(('torre','Fortaleza','Vencer Pedralva','Hordas vencidas',2,4,'2 de 4','lugar_pedralva',BRASA),
       ('rolo','Encomenda','Dez favores ao abade','Favores feitos',6,10,'6 de 10','lugar_patio',OURO),
       ('mare','Maré','Maré em Vilar','Acaba em',0,0,'12 min','lugar_nevoa','#9fd0ff'))
    for i,(k,tp,n,obj,a,b,pr,f,cor) in enumerate(C):
        x=24+i*418;w=396;v=i==0
        s+=grosso(x,98,w,492) if v else fino(x,98,w,492)
        s+=foto(f,x+18,116,w-36,146)
        s+=np9('c_laje',x+30,232,54,54,60,.32)+si(k,x+42,244,30,cor)+tx(tp,x+94,268,200,'',f'font-size:22px;line-height:25px;color:{cor}')
        if v: s+=si('marcador',x+w-140,268,22,VERDE)+tx('Seguindo',x+w-112,266,100,'mais','font-size:23px;line-height:26px')
        s+=tx(n,x+24,296,w-40,'t','font-size:33px;line-height:36px')
        s+=tx(obj,x+24,338,230,'fr','font-size:23px;line-height:26px')+tx(pr,x+w-174,336,150,'r n','font-size:27px;line-height:30px')
        if b: s+=barrinha(x+24,372,w-48,a,b)
        else: s+=f'<div class=p style="left:{x+24}px;top:372px;width:{w-48}px;height:14px;background:#0c0e10;border:1.5px solid #4c5356"><div style="width:40%;height:100%;background:linear-gradient(#bfe0ff,#3f78b8)"></div></div>'
        s+=fio('c',x+30,398,w-60)+tx('Prêmio',x+24,420,120,'t','font-size:26px;line-height:30px')
        if i==0: s+=im0('c_cel_in',x+24,456,88)+im0('c_cel_lendario',x+24,456,88)+si('suprema',x+46,476,46,LEG)+tx('1 peça Lendária',x+130,461,220,'leg','font-size:25px;line-height:28px')+premio(x+128,500,'porta','Uma masmorra')
        if i==1:
            for j,(sy,nm,co) in enumerate((('chave','Chave',OURO),('bau','Baú raro',RAR['raro']),('ferro','30 de ferro','#cfd8de'))):
                X=x+24+j*118;s+=laje(X,456,110,96)+si(sy,X+36,466,38,co)+tx(nm,X,516,110,'c','font-size:21px;line-height:24px')
            s+=tx('escolha 1 de 3',x+150,423,w-174,'r fr','font-size:22px;line-height:25px')
        if i==2: s+=cela('c',x+24,456,88,'pes_manto_t1','raro','')+tx('Baú de botas',x+130,461,220,'',f'font-size:25px;line-height:28px;color:{RAR["raro"]}')+premio(x+128,500,'troca','Pode trocar o tipo')
        s+=principal('Ir até lá',x+30,604,w-60,96,38) if v else bot('Seguir',x+30,612,w-60,80,fs=31)
    return s
# ---------------------------------------------------------------- loja
def retrato(quem,nome,oficio,recado):
    s=f'<div class=p style="left:14px;top:84px;width:300px;height:480px;background:radial-gradient(ellipse 150px 220px at 50% 50%,#1fae8a88,transparent 75%)"></div>'+im0('c_amendoa',4,86,320,472)
    h=390*(1.16 if quem=='rui' else 1);w=h*1000/1300
    s+=f'<div class=p style="left:14px;top:110px;width:300px;height:424px;-webkit-mask:linear-gradient(#000 80%,transparent)"><img src="o3/{quem}_c.png" style="position:absolute;left:{150-w/2}px;top:{-22 if quem=="rui" else 34}px;width:{w}px;height:{h}px;filter:drop-shadow(0 0 6px #000) brightness(1.1)"></div>'
    s+=im0('cranio_c',147,78,34,48,'filter:drop-shadow(0 4px 5px #000);')
    s+=fino(20,562,288,142,esc=.12)+tx(nome,20,578,288,'c t','font-size:36px;line-height:38px')+tx(oficio,20,616,288,'c fr','font-size:22px;line-height:25px')+fio('c',50,644,228)+tx(recado,24,664,280,'c','font-size:22px;line-height:25px')
    return s
def ficha(x,y,w,rot,linhas,cor=None,novo=False):
    s=tx(rot,x,y,w,'c t fr' if not novo else 'c t mais','font-size:26px;line-height:30px')
    for i,(a,b,d,k) in enumerate(linhas):
        Y=y+42+i*62;s+=f'<div class=p style="left:{x}px;top:{Y}px;width:{w}px;height:54px;background:#0008"></div>'+tx(a,x+14,Y+15,110,'fr','font-size:22px;line-height:25px')+tx(b,x+w-150,Y+9,(90 if d is not None else 138),'r n','font-size:33px;line-height:36px')
        if d is not None: s+=(si('sobe',x+w-52,Y+17,18,VERDE) if d[0]=='▲' else '')+tx(d.replace('▲',''),x+w-(30 if d[0]=='▲' else 40),Y+13,30,f'n {k}','font-size:25px;line-height:28px')
    return s
custo=lambda itens,x=664,y=612,w=248,h=88:fino(x,y,w,h,esc=.12)+''.join(si(k,x+20+i*(w-20)/len(itens),y+28,34,c)+tx(v,x+60+i*(w-20)/len(itens),y+26,100,'n','font-size:31px;line-height:36px') for i,(k,v,c) in enumerate(itens))
def loja(q):
    if q=='ferreiro':
        s=cabeca((('Melhorar',150),('Trocar linha',180),('Gravar',124),('Desmanchar',176)),0)+retrato('rui','Rui Fragoso','Ferreiro','“Traga o ferro.”')
    else: s=cabeca((('Comprar',150),('Vender',130),('Recomprar',166)),0)+retrato('aldara','Aldara Tourém','Mercadora','Peças novas em 4:12')
    gx,gy,C,g_=340,100,74,7
    if q=='ferreiro':
        s+=fino(330,92,342,608)
        s+=tx('No corpo',346,106,200,'t','font-size:25px;line-height:28px');I=[('arma_t5','raro',20,2),('cabeca_manto_t1','raro',20,1),('peito_manto_t1','raro',20,3),('bracos_manto_t1','magico',20,0),('pernas_manto_t1','raro',20,0),('pes_manto_t1','comum',10,0)]
        J_=[('arma_t4','lendario',30,1),('peito_t4','raro',30,0),('arma_t6','raro',20,0),('cabeca_t5','raro',20,0),('bracos_t4','magico',20,0),('pernas_t3','magico',20,0),('cabeca_cova_t1','magico',20,0),('pes_cova_t1','magico',10,0),('bracos_t1','comum',10,0),('arma_t1','comum',10,0),('pes_t1','comum',10,0)]
        L=94;P_=104
        for i,(p,r,po,m) in enumerate(I): s+=cela('c',348+i%3*P_,140+i//3*P_,L,p,r,po,sel=i==0)
        s+=tx('Na bolsa',346,358,200,'t','font-size:25px;line-height:28px')
        for i in range(9): p,r,po,m=J_[i];s+=cela('c',348+i%3*P_,392+i//3*P_,L,p,r,po)
        nome,sub,pc,rar='Lanterna dos Mortos','Cajado raro','arma_t5','raro'
    else:
        s+=fino(330,92,342,608)
        s+=tx('Na banca',346,106,200,'t','font-size:25px;line-height:28px')
        for i,(p,r,po,pr) in enumerate((('arma_t4','magico',20,'1.000'),('cabeca_t4','raro',20,'600'),('peito_t3','magico',20,'200'),('bracos_t5','magico',20,'200'),('pernas_t4','magico',20,'200'),('pes_t6','magico',20,'200'))):
            pr={0:'200',1:'600'}.get(i,'200');x,y=352+i%2*156,142+i//2*186;s+=cela('c',x+12,y,118,p,r,po,sel=i==1,seta=i in(1,3,5))+si('moeda',x+30,y+130,26,'#ffcf5a')+tx(pr,x+62,y+127,80,'n','font-size:27px;line-height:32px')
    # comparação
    X,W=698,566;s+=grosso(X,100,W,484)
    if q=='ferreiro':
        s+=cela('c',X+24,126,110,'arma_t5','raro',20)+tx('Lanterna dos Mortos',X+152,128,W-160,'t',f'font-size:37px;line-height:40px;color:{RAR["raro"]}')+tx('Cajado raro',X+152,170,300,'fr','font-size:23px;line-height:26px')
        s+=grau(X+150,200,2,5)+tx('melhorada 2 vezes',X+328,206,220,'fr','font-size:21px;line-height:24px')
        s+=fio('c',X+40,250,W-80)
        s+=ficha(X+28,274,222,'Agora',(('Poder','20',None,''),('Dano','61',None,''),('Mana','110',None,'')))+ficha(X+W-250,274,222,'Depois',(('Poder','22','▲2','mais'),('Dano','66','▲5','mais'),('Mana','112','▲2','mais')),novo=True)
        s+=si('segue',X+W/2-20,370,40,VERDE)
        s+=tx('Nada se perde: a peça só melhora.',X,532,W,'c fr','font-size:23px;line-height:26px')
        s+=custo((('moeda','150','#ffcf5a'),('ferro','4','#cfd8de')),698,614,218,86)+principal('Melhorar')
    else:
        s+=cela('c',X+24,126,110,'cabeca_t4','raro',20)+tx('Capuz do Abade',X+152,128,W-160,'t',f'font-size:37px;line-height:40px;color:{RAR["raro"]}')+tx('Cabeça, rara',X+152,170,300,'fr','font-size:23px;line-height:26px')
        s+=si('sobe',X+152,204,26,VERDE)+tx('Melhor que o seu',X+186,203,300,'mais','font-size:24px;line-height:28px')
        s+=fio('c',X+40,250,W-80)
        s+=ficha(X+28,274,222,'No corpo',(('Poder','20',None,''),('Resistir','322',None,''),('Exército','35',None,'')))+ficha(X+W-250,274,222,'Com este',(('Poder','20','=','fr'),('Resistir','330','▲8','mais'),('Exército','41','▲6','mais')),novo=True)
        s+=si('segue',X+W/2-20,370,40,VERDE)
        s+=tx('+9% dano dos lacaios &nbsp;·&nbsp; +4% vida',X,530,W,'c','font-size:24px;line-height:28px')
        s+=custo((('moeda','600','#ffcf5a'),),698,614,218,86)+principal('Comprar')
    return s
# ---------------------------------------------------------------- prêmio
def premio_tela():
    s=cab('c')+im0('h40',0,0,1280,720,'filter:blur(7px) brightness(.34) saturate(.7);',ext='jpg')
    s+='<div class=i style="background:radial-gradient(ellipse 700px 420px at 640px 330px,#ff8a2a30,transparent 70%),radial-gradient(ellipse at center,transparent 50%,#000b)"></div>'
    s+=tx('Pedralva da Feira vencida',0,14,1280,'c t sm','font-size:46px;line-height:50px')+tx('Leve uma das três',0,64,1280,'c fr sm','font-size:25px;line-height:28px')
    D=(('arma_t4','Báculo do Abade','Cajado lendário','Lâmina larga','No Avançar, cada golpe de lacaio pega <b class=n>mais 1</b> pessoa.','avancar','Serve ao seu Avançar'),
       ('cabeca_t6','Capuz do Abismo','Cabeça lendária','Estouro em cadeia','Quem cai pelo Estalar estoura também: <b class=n>40%</b> do dano.','estalar','Serve ao seu Estalar'),
       ('bracos_t5','Braçais dos Mortos','Braços, lendários','Geada que passa','Quem cai congelado deixa <b class=n>lento</b> quem está perto.','sopro','Pede um golpe de gelo'))
    for i,(p,n,tp,pn,pt,ic,sv_) in enumerate(D):
        w=372;x=40+i*414;v=i==1;y=112 if v else 124;h=478 if v else 456
        s+=f'<div style="{"" if v else "filter:brightness(.9)"}">'+(grosso(x,y,w,h) if v else fino(x,y,w,h))
        s+=f'<div class=p style="left:{x+w/2-130}px;top:{y+0}px;width:260px;height:200px;background:conic-gradient(from 8deg at 50% 55%,'+','.join(f'#ff8a2a{"3a" if k%2 else "00"} {k*20-6}deg {k*20+6}deg' for k in range(0,19))+f');-webkit-mask:radial-gradient(circle at 50% 55%,#000 15%,transparent 60%)"></div><div class=p style="left:{x+w/2-110}px;top:{y+10}px;width:220px;height:190px;background:radial-gradient(circle,#ff8a2a77,transparent 66%)"></div>'
        s+=f'<img class=p src="o3/{p}.png" style="left:{x+w/2-84}px;top:{y+18}px;width:168px;height:168px;filter:brightness(1.2) drop-shadow(0 6px 6px #000)">'
        s+=tx(n,x,y+192,w,'c t',f'font-size:34px;line-height:38px;color:{LEG}')+pontos('lendario',x+w/2-112,y+240,6)+tx(tp,x+w/2-62,y+233,200,'leg','font-size:23px;line-height:26px')
        s+=fio('c',x+40,y+264,w-80)+tx(pn,x+28,y+288,w-50,'t leg','font-size:27px;line-height:30px')+tx(pt,x+28,y+320,w-52,'','font-size:24px;line-height:28px')
        s+=bt('c',x+52,y+h-46,58,ic)+tx(sv_,x+92,y+h-59,w-100,'t '+('mais' if i<2 else 'fr'),'font-size:24px;line-height:28px')+'</div>'
        if v: s+=np9('c_sel',x-26,y-26,w+52,h+52,90,.62)
    return s+principal('Ficar com esta',450,612,380,98,40)
# ---------------------------------------------------------------- luta
def fundo_luta(orig,nome,nivel=.92):
    f=np.asarray(Image.open(orig).convert('RGB')).astype(np.float32)/255;H,W=f.shape[:2];yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    v=np.hypot((xx-W*.5)/W,(yy-H*.45)/H);l=(f*[.3,.59,.11]).sum(-1,keepdims=True);f=l+(f-l)*.92;f=f*np.array([.9,.93,1.0])*(nivel-.62*np.clip(v-.24,0,1)*1.5)[...,None]
    Image.fromarray((np.clip(f,0,1)*255).astype(np.uint8)).save(f'arte/{nome}.jpg',quality=93)
def lutac(bg='luta',topo='chefe',H=720,m1='Fortaleza de Vilar',m2='Derrube o Cepo',corpos=6,lac=6,cooldown=True,antes='',vida=.74):
    d='c';e=H-720;s=cab('c').replace('height:720px',f'height:{H}px')+im0(bg,0,0,1280,H,ext='jpg')
    s+=f'<div class=i style="background:radial-gradient(ellipse 560px 150px at 640px {740+e}px,#000b,transparent),radial-gradient(ellipse 420px 330px at 1290px {730+e}px,#0009,transparent),radial-gradient(ellipse 330px 220px at 1270px 0,#0008,transparent),radial-gradient(ellipse 420px 110px at 640px 0,#0009,transparent)"></div>'+antes
    if topo=='chefe':
        s+=f'<div class=p style="left:428px;top:67px;width:424px;height:14px;background:#0c0708"><div style="width:68%;height:100%;background:linear-gradient(#ee5a34,#8c1710)"></div></div>'+im0('c_chefe',388,40,504,66)+tx('O Cepo',388,8,504,'c t sm','font-size:34px;line-height:38px')
    if topo=='onda':
        s+='<div class=p style="left:440px;top:0;width:400px;height:120px;background:radial-gradient(ellipse 200px 74px at 50% 42%,#000c 40%,transparent)"></div>'+tx('Ondas no adro',440,6,400,'c t sm','font-size:30px;line-height:34px')
        for i in range(5): s+=im0('c_grau' if i<3 else 'c_grau_vazio',555+i*35,40,30,st='' if i<3 else 'filter:brightness(2.6);')
        s+=tx(m2,440,74,400,'c sm','font-size:24px;line-height:28px')
    mx_,my_,D=1180,92,150;E=D*400/374
    s+=im0('c_bt',mx_-E/2,my_-E/2,E)+mapa(d,mx_,my_,E*.352)+im0('ic_livro_c',1004,24,84,97,'filter:drop-shadow(0 4px 6px #000);')+selo(1070,16,2,32)
    if topo!='onda': s+=tx(m1,900,172,356,'r t sm','font-size:27px;line-height:30px')+tx(m2,900,203,356,'r sm','font-size:23px')
    O=136 if H>=640 else 112;yo=H-(80 if H>=640 else 66)
    s+=orbe(d,500,yo,O,'vida','151')+orbe(d,780,yo,O,'mana','84')
    s+=laje(560,646+e,160,62)+im0('cranio_c',590,655+e,30,42,'filter:drop-shadow(0 2px 3px #000);')+tx(f'{lac}<span style="font-size:22px;opacity:.85"> de 7</span>',626,658+e,90,'n sm','font-size:32px;line-height:36px;color:#fff')
    s+=f'<div class=p style="left:572px;top:{709+e}px;width:136px;height:6px;background:#0c0806;border:1px solid #7d6a48"><div style="width:44%;height:100%;background:#e8c66a"></div></div>'
    s+=bt(d,1174,612+e,156,'atacar','atk')+bt(d,1024,642+e,100,'esquiva')+bt(d,918,600+e,94,'pocao')
    s+=bt(d,1036,530+e,94,'estilhaco')+bt(d,1114,458+e,94,'avancar',estado='volta')+bt(d,1220,458+e,94,'estalar')+bt(d,1026,388+e,94,'cortejo',estado='semmana')+bt(d,934,466+e,112,'trevas','ult','pronta')
    num=lambda x,y,n,c='#d9b56a':f'<div class=p style="left:{x}px;top:{y}px;width:34px;height:34px;border-radius:50%;background:#1a0f0a;border:2px solid {c};color:#fff;text-align:center;font:700 23px/29px \'{t["num"]}\';font-variant-numeric:lining-nums">{n}</div>'
    s+=num(940,618+e,4)+num(1241,476+e,corpos,VERDE)
    s+=f'<div class=p style="left:118px;top:{500+e}px;width:150px;height:150px;border-radius:50%;border:3px solid {t["claro"]}44;background:#0003"></div>'+im0('c_bt',178,512+e,72,st='opacity:.8;')
    return s
# estados novos: o ícone continua a ler-se
def bt2(d,cx,cy,D,ic,arte='bt',estado='',st=''):
    if d!='c' or estado not in('volta','semmana'): return bt_velho(d,cx,cy,D,ic,arte,estado,st)
    E=D*400/374;k=E*.78;R=E*.345;s=im0(f'c_{arte}',cx-E/2,cy-E/2,E)+im0(f'ic_{ic}_c',cx-k/2,cy-k/2,k,st='filter:grayscale(.85) brightness(.80);')
    if estado=='volta':
        s+=f'<div class=p style="left:{cx-R}px;top:{cy-R}px;width:{2*R}px;height:{2*R}px;border-radius:50%;background:conic-gradient(#000a 0 62%,transparent 62%)"></div>'
        n=D*.44;s+=f'<div class="p n" style="left:{cx-n/2}px;top:{cy+R-n*.62}px;width:{n}px;height:{n}px;border-radius:50%;background:#0b0a0d;border:2.5px solid #cfd8d6;color:#fff;text-align:center;font-size:{n*.74}px;line-height:{n-6}px;box-shadow:0 2px 5px #000">4</div>'
    else: s+=f'<svg class=p style="left:{cx-15}px;top:{cy+R-22}px" width=30 height=38 viewBox="0 0 30 38"><path d="M15 2C19 12 27 18 27 25a12 11 0 0 1-24 0C3 18 11 12 15 2Z" fill="#2f74ee" stroke="#050a18" stroke-width="3"/><path d="M4 33L26 9" stroke="#fff" stroke-width="4"/><path d="M4 33L26 9" stroke="#050a18" stroke-width="1.4"/></svg>'
    return s
bt_velho=T_.bt;T_.bt=bt=bt2
def queda():
    a=''
    def cai(x,y,p,q,nome='',L=46):
        c=RAR[q];o='';n=PT[q];hs={0:0,1:90,2:210,3:400}[n];lb={0:0,1:22,2:34,3:58}[n]
        o+=f'<div class=p style="left:{x-L*.8}px;top:{y-L*.22}px;width:{L*1.6}px;height:{L*.6}px;background:radial-gradient(ellipse,#000a,transparent 70%)"></div>'
        if n: o+=f'<div class=p style="left:{x-L*(.7+.4*n)}px;top:{y-L*(.26+.14*n)}px;width:{L*(1.4+.8*n)}px;height:{L*(.6+.3*n)}px;background:radial-gradient(ellipse,{c}{"99" if n<3 else "cc"},transparent 68%)"></div>'
        if n==3: o+=f'<svg class=p style="left:{x-86}px;top:{y-36}px" width=172 height=84 viewBox="-86 -42 172 84"><g fill="none" stroke="{c}"><ellipse rx=66 ry=30 stroke-width=4 /><ellipse rx=78 ry=36 stroke-width=1.5 /></g>'+''.join(f'<path transform="translate({math.cos(q_)*66:.1f},{math.sin(q_)*30:.1f})" d="M0-8L6 0L0 8L-6 0Z" fill="#ffe0b0"/>' for q_ in(0,2.09,4.19))+'</svg>'
        if hs: o+=f'<div class=p style="left:{x-lb/2}px;top:{y-hs}px;width:{lb}px;height:{hs+6}px;background:linear-gradient(90deg,transparent,{c}{["","88","bb","cc"][n]} 35%,{"#fff" if n==3 else c} 50%,{c}{["","88","bb","cc"][n]} 65%,transparent);-webkit-mask:linear-gradient(transparent,#000 70%);border-radius:0 0 50% 50%/0 0 12px 12px"></div>'
        o+=f'<img class=p src="o3/{p}.png" style="left:{x-L/2}px;top:{y-L*.72}px;width:{L}px;height:{L}px;filter:brightness(1.25) drop-shadow(0 0 1px #000) drop-shadow(0 3px 3px #000)">'
        if nome:
            w=len(nome)*(12.6 if n==3 else 11)+n*14+34;fs=26 if n==3 else 22
            o+=f'<div class="p t" style="left:{x-w/2}px;top:{y+L*.42}px;width:{w}px;height:{fs+12}px;background:radial-gradient(ellipse 54% 66% at 50% 50%,#0b0a0dee 50%,transparent);display:flex;align-items:center;justify-content:center;gap:10px;font-size:{fs}px;color:{c}"><span style="display:flex;gap:5px">'+f'<i style="width:10px;height:10px;background:{c};transform:rotate(45deg);display:inline-block"></i>'*n+f'</span>{nome}</div>'
        return o
    a+=cai(228,214,'pes_t1','comum',L=38)+cai(824,214,'bracos_t1','comum',L=38)+cai(120,330,'bracos_t4','magico','',46)+cai(716,560,'pernas_t3','magico','',48)+cai(262,392,'peito_t4','raro','Hábito do Abade',58)+cai(430,486,'arma_t6','lendario','Voz do Abismo',74)
    return lutac('luta',topo='',m1='Fortaleza de Vilar',m2='Abra o baú',antes=a)
# ---------------------------------------------------------------- início
def inicio(codigo=False):
    s=cab('c')+im0('c_fundo',0,0,1280,720,ext='jpg')+'<div class=i style="background:radial-gradient(ellipse 560px 420px at 470px 380px,#1fae8a2e,transparent 75%)"></div>'
    s+=tx('Vilar do Ermo',26,8,600,'t sm','font-size:62px;line-height:68px')+laje(1192,4,68,66)+si('engrenagem',1210,21,32,OSSO)
    H=(('heroi_c','Venâncio','Necromante','nível 12'),('heroi_abade','Frei Mudo','Necromante','nível 5'),(None,'Novo herói','',''))
    for i,(h,n,c_,nv) in enumerate(H):
        x=20+i*300;w=288;v=i==0;cx=x+w/2
        s+=f'<div style="{"" if v else "filter:brightness(.62) saturate(.7)" if h else "opacity:.9"}">'
        if v: s+=f'<div class=p style="left:{x}px;top:90px;width:{w}px;height:470px;background:radial-gradient(ellipse 150px 230px at 50% 50%,#1fae8aaa,transparent 75%)"></div>'
        s+=im0('c_amendoa',x-3,92,w+6,478)
        if h:
            hh=440;hw=hh*1100/1500;s+=f'<img class=p src="o3/{h}.png" style="left:{cx-hw/2-3}px;top:106px;width:{hw}px;height:{hh}px;filter:drop-shadow(0 0 5px #000a) brightness(1.12)">'
        else: s+=im0('c_bt',cx-70,250,140)+si('mais',cx-30,290,60,OSSO)
        if v: s+=im0('cranio_c',cx-19,80,38,54,'filter:drop-shadow(0 4px 5px #000);')
        s+='</div>'+laje(x+4,570,w-8,132 if h else 132,'escolhida' if v else '')
        if h: s+=tx(n,x,590,w,'c t sm','font-size:36px;line-height:40px')+tx(f'{c_}<br>{nv}',x,632,w,'c sm',f'font-size:23px;line-height:27px;color:{"#c8f5e4" if v else t["fraca"]}')
        else: s+=tx(n,x,610,w,'c t sm','font-size:34px;line-height:38px')+tx('Lugar livre',x,650,w,'c fr sm','font-size:22px;line-height:25px')
    X,W=944,320;s+=grosso(X,100,W,300)
    s+=tx('Venâncio',X,122,W,'c t','font-size:38px;line-height:42px')+fio('c',X+28,168,W-56)
    for i,(k,a,b) in enumerate((('abadia','Está em','São Romão'),('relogio','Jogou','4 h 10 min'),('cranio','Dificuldade','Normal'),('espada','Poder','20'))):
        y=188+i*45;s+=si(k,X+24,y,28,t['fraca'])+tx(a,X+62,y+1,130,'fr','font-size:22px;line-height:26px')+tx(b,X+W-160,y,140,'r','font-size:24px;line-height:28px')
    s+=bot('Código de cópia',928,424,336,78,s='copiar')+bot('Apagar',928,512,336,78,s='lixo',cor='#ffb09c')+principal('Continuar')
    if codigo:
        s+='<div class=i style="background:#050407cc"></div>'+grosso(250,120,780,440)+im0('cranio_c',621,96,38,54,'filter:drop-shadow(0 4px 5px #000);')
        s+=tx('Código do Venâncio',250,156,780,'c t','font-size:42px;line-height:46px')+tx('Guarde-o fora do celular. Com ele o herói volta em qualquer aparelho.',330,206,620,'c','font-size:24px;line-height:29px;text-wrap:balance')
        s+=f'<div class=p style="left:300px;top:284px;width:680px;height:120px;background:#0009;border:2px solid #5b6265"></div>'+tx('ERMO 7K2D PAX4 V9TR<br>LUME 31QF CRUZ 8H5N',300,298,680,'c n','font-size:42px;line-height:47px;letter-spacing:2px')
        s+=si('relogio',470,428,26,t['fraca'])+tx('Copiado pela última vez há 3 dias',506,428,440,'fr','font-size:23px;line-height:26px')
        s+=bot('Fechar',284,466,176,84,fs=28)+bot('Colar um código',472,466,244,84,fs=27)+principal('Copiar',728,460,270,96,38)
    return s
def bolsa_c():
    import re
    h=T_.bolsa('c');a=h.index('<svg class=p style="left:880px');b=h.index('</div>',h.index('left:1050px'))+6
    return h[:a]+dinheiro()+h[b:]
def estados():
    s=cab('c')+im0('c_fundo',0,0,1280,720,ext='jpg');Lb=lambda x,y,w,tt:tx(tt,x,y,w,'c fr sm','font-size:20px;line-height:23px')
    H=lambda x,y,tt:tx(tt,x,y,600,'t sm','font-size:28px;line-height:32px')
    s+=H(24,10,'Aba')
    for i,(e,n) in enumerate((('','Fechada'),('viva','Aberta'),('tocada','Tocada'))): s+=bot('Mapa',24+i*150,48,134,70,e)+Lb(24+i*150,120,134,n)
    s+=selo(24+116,44,2)
    s+=H(500,10,'Botão calado')
    for i,(e,n) in enumerate((('','Normal'),('tocada','Tocado'),('fechada','Não dá agora'))): s+=bot('Desmanchar',500+i*250,48,234,76,e)+Lb(500+i*250,126,234,n)
    s+=H(24,158,'Botão da tela, um só')
    for i,(e,n) in enumerate((('','Normal'),('tocada','Tocado'),('fechada','Falta 300 de ouro'))): s+=principal('Comprar',24+i*320,194,300,98,40,e)+Lb(24+i*320,294,300,n)
    s+=H(24,330,'Escolha')
    for i,(e,n,k,c,r) in enumerate((('','Pode comprar','grupo','#c9ccc6',''),('tocada','A que se lê','grupo',OSSO,''),('escolhida','Comprada','grupo',VERDE,'certo'),('fechada','Abre no nível','cadeado','#8d908c',''))):
        x=24+i*314;s+=laje(x,368,286,76,e)+si(k,x+16,389,34,c)+tx('Alcança mais longe',x+60,381,222,'t sm',f'font-size:24px;line-height:28px;color:{c if e=="fechada" else t["abas"]}')+tx('grupo' if e!='fechada' else 'nível 4',x+60,410,200,'sm',f'font-size:20px;line-height:22px;color:{"#c8f5e4" if e=="escolhida" else t["claro"] if e=="tocada" else t["fraca"]}')+Lb(x,446,286,n)
        if r: s+=si(r,x+250,412,22,VERDE)
        if e=='tocada': s+=np9('c_sel',x-10,358,306,96,90,.36)
    s+=H(24,478,'Habilidade na luta')
    for i,(ic,ar,e,n,D) in enumerate((('estalar','bt','','Pronta',94),('avancar','bt','volta','Carregando',94),('cortejo','bt','semmana','Sem mana',94),('trevas','ult','pronta','Suprema pronta',112))): s+=bt('c',80+i*136,574,D,ic,ar,e)+Lb(12+i*136,640,136,n)
    s+=H(610,478,'Casa')
    for i,(p,q,po,sl,st_,n) in enumerate(((None,'n','',0,0,'Vazia'),('pes_t1','comum',10,0,0,'Comum'),('bracos_t4','magico',20,0,0,'Mágica'),('peito_t4','raro',30,0,1,'Rara, melhor'),('arma_t4','lendario',30,1,0,'Escolhida'))): s+=cela('c',610+i*132,530,88,p,q,po,sl,st_)+Lb(588+i*132,640,132,n)
    return s+tx('Tocado: encolhe para 96% em 0,08 s. Nada fica só pela cor: cada estado tem forma, símbolo ou palavra.',24,682,1230,'fr sm','font-size:21px;line-height:24px')
TELAS={'estados':estados,'luta':lambda:lutac(),'bolsa':bolsa_c,'habilidades':habilidades,'mapa':mapa_tela,'mapa-viagem':lambda:mapa_tela(True),'missoes':missoes,'ferreiro':lambda:loja('ferreiro'),'mercador':lambda:loja('mercador'),
'premio':premio_tela,'queda':queda,'inicio':inicio,'inicio-codigo':lambda:inicio(True),
'horda-24':lambda:lutac('h24','onda',m1='Ondas no adro',m2='Faltam 23',corpos=9,lac=7),'horda-40':lambda:lutac('h40','onda',m1='Ondas no adro',m2='Faltam 39',corpos=12,lac=7),'luta-592':lambda:lutac('h592','onda',H=592,m1='Ondas no adro',m2='Faltam 23',corpos=11,lac=7)}
if __name__=='__main__':
    for n in sys.argv[1:] or TELAS: open(f'n_{n}.html','w').write(TELAS[n]())
