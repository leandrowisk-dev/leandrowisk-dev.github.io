import os,json,subprocess,sys,numpy as np
from PIL import Image
from relevo import *
from simbolos import SI
I='/home/user/leandrowisk-dev.github.io/jogos/vilar-do-ermo/interface/pecas';os.makedirs(I,exist_ok=True)
for d in('moldura','laje','botao','casa','orbe','habilidade','simbolo','item','mapa','queda','fundo','retrato'): os.makedirs(f'{I}/{d}',exist_ok=True)
R=[]
def poe(n,src,w,h=None,uso='',marg='',org='',ext='png'):
    im=Image.open(src) if isinstance(src,str) else src;h=h or round(w*im.height/im.width)
    im=im.convert('RGBA' if ext=='png' else 'RGB');
    if im.size!=(w,h): # reduz com o alfa multiplicado, para a borda não escurecer
        if ext=='png':
            a=np.asarray(im).astype(np.float32)/255;a[...,:3]*=a[...,3:];ch=[Image.fromarray(a[...,i]).resize((w,h),Image.LANCZOS) for i in range(4)];a=np.dstack([np.asarray(c) for c in ch]);a[...,3]=a[...,3].clip(0,1);a[...,:3]=np.where(a[...,3:]>.002,a[...,:3]/np.maximum(a[...,3:],.002),0);im=Image.fromarray((a.clip(0,1)*255+.5).astype(np.uint8))
        else: im=im.resize((w,h),Image.LANCZOS)
    p=f'{I}/{n}.{ext}'
    if ext=='png': im.save(p,optimize=True)
    else: im.save(p,quality=90)
    R.append((f'{n}.{ext}',f'{w}x{h}',uso,marg,org,os.path.getsize(p)))
G='gera.py, relevo.py'; PC='pecas_c.py'
c9=Image.open('arte/c_canto9.png')
poe('moldura/grossa',c9,538,538,'Cartão em foco, um por tela. Passa 11 da borda','256',G);poe('moldura/fina',c9,286,286,'Quadros normais. Passa 6','136',G);poe('moldura/fio',c9,202,202,'Quadros baixos (menos de 160) e fotos. Passa 5','96',G)
for n,s,u in(('normal','c_laje','Botão calado, aba fechada, cartão de escolha'),('tocada','c_laje_tocada','Dedo em cima, ou carta que se está a ler'),('fechada','c_laje_fechada','Ainda não abriu'),('viva','c_laje_viva','Aba aberta'),('escolhida','c_laje_escolhida','Escolha comprada, herói escolhido')): poe('laje/'+n,f'arte/{s}.png',240,uso=u,marg='60',org=PC)
for n,s in(('normal','c_placa'),('tocada','c_placa_tocada'),('fechada','c_placa_fechada')): poe('botao/principal_'+n,f'arte/{s}.png',600,uso='A ação da tela. Largura mínima 270, altura 96 a 100',marg='150 aos lados, 70 em cima e embaixo',org=G if n=='normal' else PC)
poe('botao/redondo','arte/c_bt.png',202,uso='Aro de habilidade, poção, esquiva, marco vencido',org=G);poe('botao/atacar','arte/c_atk.png',334,uso='Aro do Atacar',org=G);poe('botao/suprema','arte/c_ult.png',240,uso='Aro da Suprema, da transformação e da fortaleza por vencer',org=G)
poe('casa/fundo','arte/c_cel_in.png',200,uso='Fundo de toda casa de peça',org=G)
for q in('vazia','comum','magico','raro','lendario'): poe('casa/'+q,f'arte/c_cel_{"n" if q=="vazia" else q}.png',200,uso='Aro da casa',org=G)
poe('casa/escolhida','arte/c_sel.png',240,uso='Cantos de osso por cima da casa, 1,2 vez o tamanho; em nove, serve a qualquer cartão',marg='90',org=G)
# esferas em partes
yy,xx=np.mgrid[0:400,0:400].astype(np.float32);rr=np.hypot(xx-200,yy-200);an=np.arctan2(yy-200,xx-200);r=np.clip(rr/152,0,1);A=np.clip(157-rr,0,1)
def liq(c1,c2,c3,seed):
    n=ruido(400,400,6,5,seed);n2=ruido(400,400,5,8,seed+1);w=ruido(400,400,5,6,seed+2);d=n+.35*np.sin((xx*.02+w*9));b=lerp(cor(c1),cor(c2),np.clip(d*1.1-.25,0,1)[...,None]);b=lerp(b,cor(c3),np.clip((n2-.72)*3,0,.35)[...,None]);return b*(1.15-.85*r[...,None]**2.6)
P=lambda rgb,a:Image.fromarray((np.clip(np.dstack([rgb,a]),0,1)*255).astype(np.uint8))
poe('orbe/vazio',P(lerp(cor('#0c0a0c'),cor('#241f22'),(1-r)[...,None]),A),256,uso='Fundo da esfera',org='exporta.py')
poe('orbe/vida',P(liq('#4a0608','#c4201c','#ff6a4a',11),A),256,uso='Líquido cheio; corta-se pelo nível',org='exporta.py');poe('orbe/mana',P(liq('#071a4a','#2360d8','#7fc0ff',12),A),256,uso='Líquido cheio; corta-se pelo nível',org='exporta.py')
e1=np.exp(-(((xx-140)/52)**2+((yy-112)/26)**2)*1.2)*.5;rim=np.clip((rr-128)/24,0,1)**2*np.clip(-(np.sin(an+.7)),0,1)*.25
poe('orbe/vidro',P(np.ones((400,400,3)),np.clip(e1+rim,0,1)*A),256,uso='Brilho por cima do líquido',org='exporta.py');poe('orbe/aro','arte/c_orbe.png',290,uso='Aro de costelas',org=G)
H={'atacar':260,'trevas':190}
NM=dict(atacar='Atacar',estilhaco='Estilhaço de osso',avancar='Toque de avançar',estalar='Estalar ossos',cortejo='Cortejo',cova='Cova antiga',sopro='Sopro frio',vela='Vela posta',apagar='Apagar',trevas='Ofício de trevas',ergue='Os mortos se erguem',esquiva='Esquiva',pocao='Poção',atordoa='Transformação: atordoa',duasvezes='Transformação: duas vezes',fogo='Transformação: vira fogo')
OR=dict(atacar='arma_t5',avancar='crânio do Lacaio',estalar='crânio do Lacaio',cortejo='crânio do Lacaio',trevas='arma_t2 (velas do Tenebrário)',ergue='Lacaio do Ermo',esquiva='Venâncio com Manto de Finados',pocao='frasco_vida',sopro='crânio do Lacaio',atordoa='crânio do Lacaio',duasvezes='crânio do Lacaio',fogo='crânio do Lacaio')
for k,n in NM.items(): poe('habilidade/'+k,f'arte/ic_{k}_c.png',H.get(k,160),uso=n,org=('modelo nosso: '+OR[k]+'; ' if k in OR else 'desenhado; ')+('icones2.py' if k in('avancar','cova','sopro','vela','apagar','ergue','atordoa','duasvezes','fogo') else 'icones.py'))
poe('habilidade/livro','arte/ic_livro_c.png',168,uso='Botão que abre o Livro',org='modelo nosso: livro do Venâncio; icones.py')
# itens
for f in sorted(os.listdir('o3')):
    n=f[:-4]
    if n.split('_')[0] in('arma','cabeca','peito','bracos','pernas','pes'): poe('item/'+n,'o3/'+f,192,uso='Peça na casa, na carta e no chão',org='modelo nosso: '+n+'.glb; r3d.js')
poe('retrato/rui','o3/rui_c.png',500,uso='Janela do Ferreiro',org='modelo nosso: rui-fragoso; r3d.js');poe('retrato/aldara','o3/aldara_c.png',500,uso='Janela da Mercadora',org='modelo nosso: aldara-tourem; r3d.js')
poe('moldura/amendoa','arte/c_amendoa.png',820,uso='Janela de costelas: herói, lojista, início',org=G);poe('moldura/cranio','arte/cranio_c.png',76,uso='Remate no alto do que está em foco',org='modelo nosso: crânio do Lacaio; icones.py')
poe('moldura/chefe','arte/c_chefe.png',1008,132,'Barra do chefe; a vida corre atrás, em x 80 a 928, y 54 a 82',org='fundos.py')
poe('moldura/espinha','arte/c_espinha.png',60,uso='Espinha da árvore; repete de 200 em 200',org=PC);poe('moldura/costela','arte/c_costela.png',240,uso='Liga a espinha à escolha comprada; espelha-se',org=PC);poe('moldura/costela_apagada','arte/c_costela_apagada.png',240,uso='O mesmo, sem comprar',org=PC)
poe('casa/grau','arte/c_grau.png',64,uso='Grau comprado, onda vencida, melhoria',org=PC);poe('casa/grau_vazio','arte/c_grau_vazio.png',64,uso='Por comprar',org=PC);poe('casa/grau_peca','arte/c_grau_peca.png',64,uso='Grau que vem de uma peça',org=PC)
poe('fundo/veludo','arte/c_fundo.jpg',1920,1080,'Atrás de toda tela cheia',org='fundos.py',ext='jpg');poe('fundo/chapa','arte/c_chapa.jpg',480,780,'Dentro das molduras, esticada',org='fundos.py',ext='jpg');poe('fundo/mapa','arte/c_mapa.jpg',1374,933,'O vale. Ocupa 916x622',org=PC+' (geografia lida do mapa de hoje)',ext='jpg')
# por SVG, branco para tingir
J={'S_'+k:dict(w=96,h=96,vb='-1 -1 50 50',t=1,bg='transparent',s=f'<g fill="#fff" color="#fff">{v}</g>') for k,v in SI.items()}
J['S_losango']=dict(w=32,h=32,t=1,bg='transparent',s='<path fill="#fff" d="M16 2L30 16L16 30L2 16Z"/>')
J['D_fio']=dict(w=640,h=32,t=1,bg='transparent',s='<path d="M0 16L292 13.2V18.8ZM640 16L348 13.2V18.8Z" fill="#a9b0ad"/><circle cx="320" cy="16" r="10" fill="#e4d6b0" stroke="#111" stroke-width="2"/>')
J['D_aviso']=dict(w=64,h=64,t=1,bg='transparent',s='<circle cx="32" cy="32" r="29" fill="#ffd36a" stroke="#1c0f06" stroke-width="4"/>')
J['D_conta']=dict(w=68,h=68,t=1,bg='transparent',s='<circle cx="34" cy="34" r="31" fill="#1a0f0a"/><circle cx="34" cy="34" r="31" fill="none" stroke="#fff" stroke-width="4"/>')
J['D_semmana']=dict(w=60,h=76,vb='0 0 30 38',t=1,bg='transparent',s='<path d="M15 2C19 12 27 18 27 25a12 11 0 0 1-24 0C3 18 11 12 15 2Z" fill="#2f74ee" stroke="#050a18" stroke-width="3"/><path d="M4 33L26 9" stroke="#fff" stroke-width="4"/><path d="M4 33L26 9" stroke="#050a18" stroke-width="1.4"/>')
J['D_evento']=dict(w=128,h=128,t=1,bg='transparent',s='<path d="M64 6L122 64L64 122L6 64Z" fill="#1a1710" stroke="#fff" stroke-width="6"/>')
J['D_aro']=dict(w=344,h=168,vb='-86 -42 172 84',t=1,bg='transparent',s='<g fill="none" stroke="#fff"><ellipse rx="66" ry="30" stroke-width="4"/><ellipse rx="78" ry="36" stroke-width="1.5"/></g>')
json.dump(J,open('m2.json','w'));os.makedirs('sv',exist_ok=True)
subprocess.run(['node','masc.js','m2.json','sv'],check=True,env={**os.environ,'NODE_PATH':subprocess.run(['npm','root','-g'],capture_output=True,text=True).stdout.strip()})
for k in SI: poe('simbolo/'+k,f'sv/S_{k}.png',64,uso='Branco: a cor vem do código',org='simbolos.py')
poe('simbolo/losango','sv/S_losango.png',32,uso='Raridade: 1, 2 ou 3 deles',org='exporta.py')
poe('moldura/fio_divisor','sv/D_fio.png',640,uso='Separa blocos dentro do cartão',org='exporta.py')
poe('botao/aviso','sv/D_aviso.png',64,uso='Número do que há por ver, 28 a 32',org='exporta.py');poe('botao/conta','sv/D_conta.png',68,uso='Recarga, corpos, poções. Aro branco, tingir',org='exporta.py');poe('botao/sem_mana','sv/D_semmana.png',60,uso='Pé do botão, sem mana',org='exporta.py')
poe('mapa/evento','sv/D_evento.png',128,uso='Marco de evento. Tingir',org='exporta.py');poe('queda/aro','sv/D_aro.png',344,uso='Aro no chão do Lendário. Tingir',org='exporta.py')
h,w=512,64;Y,X=np.mgrid[0:h,0:w].astype(np.float32);x=np.abs(X-31.5)/32;a=(np.exp(-(x/.5)**2)*.62+np.exp(-(x/.13)**2)*.38)*np.clip(1-x,0,1)**.5*np.clip(Y/h/.75,0,1)**1.3
poe('queda/feixe',P(np.ones((h,w,3)),a),64,512,'Luz da queda. Tingir; largura e altura pela raridade',org='exporta.py');Y,X=np.mgrid[0:128,0:128].astype(np.float32);d=np.hypot(X-63.5,Y-63.5)/64
poe('queda/halo',P(np.ones((128,128,3)),np.clip(1-d,0,1)**1.7),128,uso='Brilho no chão, achatado; e brilho atrás da Suprema pronta',org='exporta.py')
T=sum(r[5] for r in R)
s='# Peças do Relicário\n\nGerado por `../fonte/exporta.py`. Como usar: [`../guia.md`](../guia.md).\n\n**Tamanho:** todas têm o dobro da medida de desenho, menos os fundos, que têm uma vez e meia. "Margem" é o corte de nove partes, em píxeis do arquivo.\n**Origem:** tudo foi feito aqui. "Modelo nosso" é foto de um modelo do Estúdio de Personagens; o resto é desenho por código. Nada veio de outro jogo nem de banco de imagens.\n\n'
s+=f'{len(R)} arquivos, {T/1e6:.1f} MB.\n\n| Arquivo | Tamanho | Uso | Margem | Origem |\n|---|---|---|---|---|\n'
agr=[r for r in R if not r[0].startswith(('simbolo/','item/'))]
s+=''.join(f'| `{a}` | {b} | {c} | {m} | {o} |\n' for a,b,c,m,o,_ in agr)
s+='\n## Símbolos\n64x64, brancos, para tingir. Origem: `simbolos.py`.\n\n'+', '.join(f'`{k}`' for k in SI)+', `losango` (32x32).\n'
s+='\n## Peças de vestir\n192x192. Foto do modelo de mesmo nome, por `r3d.js`.\n\n'+', '.join(f'`{r[0][5:-4]}`' for r in R if r[0].startswith('item/'))+'.\n'
s+='\n`bracos_t0` não tem malha nenhuma no modelo recebido, por isso não há foto.\n'
open(f'{I}/LISTA.md','w').write(s);print(len(R),T/1e6)
