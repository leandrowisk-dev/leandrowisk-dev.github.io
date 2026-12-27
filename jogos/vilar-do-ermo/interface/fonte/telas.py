import sys
T={
'a':dict(tit='GrenzeGotisch-500',txt='Alegreya-700',num='Alegreya-700',tinta='#24140a',fraca='#331f0e',claro='#f3e4c0',leg='#782a00',mais='#0d4f3d',menos='#7a1d10',aba='#e9d3a0',abas='#24140a'),
'b':dict(tit='Texturina-700',txt='Faustina-700',num='Faustina-700',tinta='#efe6d8',fraca='#c4b8a6',claro='#efe6d8',leg='#ff9a4a',mais='#86e0a0',menos='#ff9d8a',aba='#cfc4b4',abas='#fff3df'),
'c':dict(tit='Almendra-700',txt='AlegreyaSans-700',num='AlegreyaSans-800',tinta='#f0ead8',fraca='#bfc3bd',claro='#f0ead8',leg='#ff9d45',mais='#5fe6b8',menos='#ffa08c',aba='#c9ccc6',abas='#f4fff9'),
}
RAR=dict(comum='#ffffff',magico='#6FA8FF',raro='#FFD84A',lendario='#FF8A2A');PT=dict(comum=0,magico=1,raro=2,lendario=3)
def cab(d):
    t=T[d];ff=''.join(f"@font-face{{font-family:'{n}';src:url(fontes/{n}.ttf)}}" for n in{t['tit'],t['txt'],t['num']})
    escuro='0 2px 3px #000,0 0 6px #000,0 0 2px #000'
    return f"""<!doctype html><meta charset=utf-8><style>{ff}
*{{margin:0;padding:0;box-sizing:border-box}}body{{width:1280px;height:720px;overflow:hidden;position:relative;background:#000;font-family:'{t['txt']}';color:{t['tinta']};font-size:22px;line-height:1.12;font-variant-numeric:lining-nums}}
.p{{position:absolute}}.p>img,.i{{position:absolute;left:0;top:0;width:100%;height:100%}}
.t{{font-family:'{t['tit']}';font-weight:400}}.c{{text-align:center}}.r{{text-align:right}}.sm{{text-shadow:{escuro};color:{t['claro']}}}
.fr{{color:{t['fraca']}}}.leg{{color:{t['leg']}}}.mais{{color:{t['mais']}}}.menos{{color:{t['menos']}}}.n{{font-family:'{t['num']}';font-variant-numeric:lining-nums}}
</style><body>"""
def im(n,x,y,w,h=None,st='',ext='png'): h=h or w;return f'<img class=p src="arte/{n}.{ext}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{st}">'
def tx(s,x,y,w,cl='',st=''): return f'<div class="p {cl}" style="left:{x}px;top:{y}px;width:{w}px;{st}">{s}</div>'
def bt(d,cx,cy,D,ic,arte='bt',estado='',st=''):
    """D = diâmetro que se toca; o desenho tem 400 para um aro de 376"""
    E=D*400/374;x,y=cx-E/2,cy-E/2;k=E*.78;s=''
    if estado=='pronta': s+=f'<div class=p style="left:{cx-E*.8}px;top:{cy-E*.8}px;width:{E*1.6}px;height:{E*1.6}px;background:radial-gradient(circle,{ {"a":"#ffcf6a","b":"#ff7a26","c":"#37ffc0"}[d]}88 34%,transparent 66%)"></div>'
    s+=im(f'{d}_{arte}',x,y,E);f='filter:grayscale(1) brightness(.5);' if estado in('volta','semmana') else ''
    if estado=='volta' and 0: f=''
    s+=im(f'ic_{ic}_{d}',cx-k/2,cy-k/2,k,st=f)
    R=E*.345
    if estado=='volta':
        s+=f'<div class=p style="left:{cx-R}px;top:{cy-R}px;width:{2*R}px;height:{2*R}px;border-radius:50%;background:conic-gradient(#000c 0 62%,transparent 62%)"></div>'
        s+=tx('4',cx-40,cy-24,80,'c n sm','font-size:42px;line-height:48px;color:#fff')
    if estado=='semmana':
        s+=f'<svg class=p style="left:{cx-15}px;top:{cy+R-22}px" width=30 height=38 viewBox="0 0 30 38"><path d="M15 2C19 12 27 18 27 25a12 11 0 0 1-24 0C3 18 11 12 15 2Z" fill="#2f74ee" stroke="#050a18" stroke-width="3"/><path d="M4 33L26 9" stroke="#fff" stroke-width="4"/><path d="M4 33L26 9" stroke="#050a18" stroke-width="1.4"/></svg>'
    return s
def pontos(q,x,y,r=5):
    return ''.join(f'<div class=p style="left:{x+i*(2*r+3)}px;top:{y}px;width:{2*r}px;height:{2*r}px;transform:rotate(45deg);background:{RAR[q]};border:1.5px solid #120a06;box-shadow:0 1px 2px #000"></div>' for i in range(PT[q]))
def cela(d,x,y,L,peca=None,q='n',poder='',sel=False,seta='',tranca=False):
    s=im(f'{d}_cel_in',x,y,L);
    if peca:
        s+=f'<div class=p style="left:{x+L*.1}px;top:{y+L*.1}px;width:{L*.8}px;height:{L*.8}px;background:radial-gradient(circle at 50% 55%,{RAR[q]}{"30" if q=="comum" else "55"},transparent 72%)"></div>'
        s+=f'<img class=p src="o3/{peca}.png" style="left:{x+L*.06}px;top:{y+L*.06}px;width:{L*.88}px;height:{L*.88}px;filter:brightness(1.18) drop-shadow(0 3px 3px #000)">'
    s+=im(f'{d}_cel_{q}',x,y,L)
    if peca:
        s+=pontos(q,x+L*.13,y+L*.13)
        s+=tx(str(poder),x,y+L-L*.13-22,L*.88,'r n sm','font-size:20px;line-height:22px;color:#fff')
        if seta: s+=f'<svg class=p style="left:{x+L*.12}px;top:{y+L-L*.13-19}px" width=18 height=18><path d="M9 1L17 11H12V17H6V11H1Z" fill="#6ff0bd" stroke="#04150f" stroke-width="1.6"/></svg>'
    if sel: E=L*1.2;s+=im(f'{d}_sel',x-(E-L)/2,y-(E-L)/2,E)
    return s
def quadro(d,x,y,w,h,fundo,canto,esc=.5,m=0,st=''):
    s=f'<div class=p style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;box-shadow:0 5px 14px #000a;background:url(arte/{fundo}.jpg) center/100% 100%;{st}"></div>'
    cut=dict(a_canto=430,a_canto_tinta=430,b_canto=200,c_canto=400)[canto];B=cut*esc
    s+=f'<div class=p style="left:{x-m}px;top:{y-m}px;width:{w+2*m}px;height:{h+2*m}px;border:{B}px solid transparent;border-image:url(arte/{canto}9.png) {cut} stretch"></div>'
    return s
def fio(d,x,y,w):
    c={'a':'#3a2010','b':'#8b8178','c':'#a9b0ad'}[d];o={'a':'<path d="M{m} 2L{p} 8L{m} 14L{q} 8Z" fill="#a8741f" stroke="#3a2010"/>','b':'<path d="M{m} 1L{p} 8L{m} 15L{q} 8Z" fill="#6a625b" stroke="#111"/>','c':'<circle cx="{m}" cy="8" r="5" fill="#e4d6b0" stroke="#111"/>'}[d].format(m=w/2,p=w/2+9,q=w/2-9)
    return f'<svg class=p style="left:{x}px;top:{y}px" width={w} height=16><path d="M0 8L{w/2-14} 6.6V9.4ZM{w} 8L{w/2+14} 6.6V9.4Z" fill="{c}"/>{o}</svg>'
def mapa(d,cx,cy,R):
    """minimapa: forte, ruas, casas; destino, evento, elite, por fazer"""
    f,r,c,a,tr=dict(a=('#b79b66','#8a6c3e','#5a3d20','#3a6c74','#2c1a0c'),b=('#1c1b1c','#57504a','#37312d','#27394a','#0a0909'),c=('#141a1e','#4c5b5c','#2a3438','#1d4a4e','#050708'))[d]
    casas=''.join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" transform="rotate({g} {x} {y})" fill="{c}" stroke="{tr}" stroke-width="1.5"/>' for x,y,w,h,g in((28,40,24,16,-12),(58,28,20,15,-8),(108,30,24,16,14),(134,54,18,24,10),(26,72,16,24,6),(30,116,26,16,14),(64,132,22,16,6),(104,130,24,15,-8),(136,106,18,22,-6),(84,24,16,14,0)))
    return f'''<svg class=p style="left:{cx-R}px;top:{cy-R}px;border-radius:50%;box-shadow:inset 0 0 20px #000" width={2*R} height={2*R} viewBox="0 0 170 170"><rect width=170 height=170 fill="{f}"/><path d="M-5 150C40 176 90 150 175 168" stroke="{a}" stroke-width="13" fill="none"/>
<path d="M85 175V88M0 92H85L172 78M85 88L96 0" stroke="{r}" stroke-width="11" fill="none"/><circle cx=85 cy=86 r=21 fill="{r}"/>{casas}<path d="M20 26L90 12L158 34L162 124L96 154L18 140Z" fill="none" stroke="{tr}" stroke-width="4" stroke-dasharray="9 3"/>
<g stroke="#120a06" stroke-width="2.5"><path d="M112 58L121 67L112 76L103 67Z" fill="#ffcf3a"/><circle cx=46 cy=98 r=6.5 fill="#ff6a2a"/><path d="M85 74L95 98L85 92L75 98Z" fill="#53f0c0"/></g><rect width=170 height=170 fill="url(#v{d})"/><defs><radialGradient id="v{d}"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/></radialGradient></defs></svg>'''
def orbe(d,cx,cy,D,qual,num):
    E=D*400/376;s=f'<div class=p style="left:{cx-E*.6}px;top:{cy-E*.5}px;width:{E*1.2}px;height:{E*1.2}px;background:radial-gradient(circle,#000b 40%,transparent 68%)"></div>'
    k=.93 if d=='a' else .88 if d=='c' else .84;k=E*k
    s+=im(f'{qual}_{d}',cx-k/2*(1 if d!='b' else 1),cy-k/2,k)+im(f'{d}_orbe',cx-E/2,cy-E/2,E)
    return s+tx(num,cx-60,cy-19,120,'c n sm','font-size:34px;line-height:38px;color:#fff')
def luta(d):
    t=T[d];s=cab(d)+im('luta',0,0,1280,720,ext='jpg')
    s+='<div class=i style="background:radial-gradient(ellipse 560px 150px at 640px 740px,#000b,transparent),radial-gradient(ellipse 420px 330px at 1290px 730px,#0009,transparent),radial-gradient(ellipse 330px 220px at 1270px 0,#0008,transparent),radial-gradient(ellipse 420px 110px at 640px 0,#0009,transparent)"></div>'
    # chefe, em cima no meio
    if d=='a':
        s+=im('a_chefe',395,12,490,64)+tx('O Cepo',395,23,490,'c t','font-size:34px;line-height:36px;color:#24140a')
        s+=f'<div class=p style="left:440px;top:78px;width:400px;height:17px;background:#150c07;border:2px solid #b98a3c;border-radius:3px;box-shadow:0 2px 6px #000"><div style="width:68%;height:100%;background:linear-gradient(#e2512f,#8c1710)"></div></div>'
    else:
        bx=dict(b=(388,40,504,66),c=(388,40,504,66))[d]
        ins=dict(b=(39,24.6,426,16),c=(40,27,424,14))[d]
        s+=f'<div class=p style="left:{bx[0]+ins[0]}px;top:{bx[1]+ins[1]}px;width:{ins[2]}px;height:{ins[3]}px;background:#0c0708"><div style="width:68%;height:100%;background:linear-gradient(#ee5a34,#8c1710)"></div></div>'
        s+=im(f'{d}_chefe',*bx)+tx('O Cepo',bx[0],8,bx[2],'c t sm','font-size:34px;line-height:38px')
    # minimapa e livro
    mx,my,D=1180,92,150;E=D*400/374;R=E*.352
    s+=im(f'{d}_bt',mx-E/2,my-E/2,E)+mapa(d,mx,my,R)
    s+=im(f'ic_livro_{d}',1004,24,84,97,'filter:drop-shadow(0 4px 6px #000)')
    s+=f'<div class=p style="left:1070px;top:16px;width:32px;height:32px;border-radius:50%;background:#ffd36a;border:2.5px solid #1c0f06;box-shadow:0 2px 5px #000;color:#1c0f06;text-align:center;font:700 21px/27px \'{t["num"]}\';font-variant-numeric:lining-nums">2</div>'
    s+=tx('Fortaleza de Vilar',960,172,296,'r t sm','font-size:27px;line-height:30px')+tx('Derrube o Cepo',960,203,296,'r sm','font-size:23px')
    # conjunto de baixo: vida, exército, mana
    s+=orbe(d,500,640,136,'vida','151')+orbe(d,780,640,136,'mana','84')
    # travessa entre os orbes
    if d=='a': s+=im('a_q',560,648,160,60,'')
    if d=='b': s+=im('b_barra_q',556,646,168,62)
    if d=='c': s+=im('c_aba',560,646,160,62)
    s+=im(f'cranio_{d}',590,655,30,42,'filter:drop-shadow(0 2px 3px #000)')+tx('6<span style="font-size:22px;opacity:.85"> de 7</span>',626,658,90,'n sm','font-size:32px;line-height:36px;color:#fff')
    s+=f'<div class=p style="left:572px;top:709px;width:136px;height:6px;background:#0c0806;border:1px solid #7d6a48"><div style="width:44%;height:100%;background:#e8c66a"></div></div>'
    # mão direita
    s+=bt(d,1174,612,156,'atacar','atk')+bt(d,1024,642,100,'esquiva')+bt(d,918,600,94,'pocao')
    s+=bt(d,1036,530,94,'estilhaco')+bt(d,1114,458,94,'avancar',estado='volta')+bt(d,1220,458,94,'estalar')+bt(d,1026,388,94,'cortejo',estado='semmana')+bt(d,934,466,112,'trevas','ult','pronta')
    s+=f'<div class=p style="left:940px;top:618px;width:34px;height:34px;border-radius:50%;background:#1a0f0a;border:2px solid #d9b56a;color:#fff;text-align:center;font:700 23px/29px \'{t["num"]}\';font-variant-numeric:lining-nums">4</div>'
    # polegar esquerdo
    s+=f'<div class=p style="left:118px;top:500px;width:150px;height:150px;border-radius:50%;border:3px solid {t["claro"]}44;background:#0003"></div>'+im({'a':'a_selor','b':'b_bt','c':'c_bt'}[d],178,512,72,st='opacity:.8')
    return s
def linha(num,txt): return f'<div style="display:flex;gap:9px;margin:0 0 7px;align-items:baseline"><span class=n style="font-size:25px;min-width:58px;text-align:right;white-space:nowrap">{num}</span><span style="font-size:21px;line-height:22px">{txt}</span></div>'
def bolsa(d):
    t=T[d];s=cab(d)+im(f'{d}_fundo',0,0,1280,720,ext='jpg')
    # abas
    x=22;ay={'a':0,'b':3,'c':3}[d]
    for i,(n,w,av) in enumerate((('Herói',128,0),('Habilidades',182,1),('Mapa',116,0),('Missões',146,0))):
        q=i==0;h=70 if not(d=='a' and q) else 82
        s+=im(f'{d}_aba'+('_s' if q else ''),x,ay,w,h)+tx(n,x,ay+(22 if d!='a' else 17 if not q else 28),w,'c t'+('' if d=='a' and q else ' sm'),f'font-size:{27 if d!="b" else 24}px;line-height:30px;color:{t["abas"] if q else t["aba"]}')
        if av: s+=f'<div class=p style="left:{x+w-26}px;top:4px;width:28px;height:28px;border-radius:50%;background:#ffd36a;border:2px solid #1c0f06;color:#1c0f06;text-align:center;font:700 20px/24px \'{t["num"]}\';font-variant-numeric:lining-nums">1</div>'
        x+=w+6
    s+=f'<svg class=p style="left:880px;top:20px" width=30 height=30><circle cx=15 cy=15 r=12.5 fill="#d9a531" stroke="#3a2208" stroke-width=2.5 /><circle cx=15 cy=15 r=7.5 fill="none" stroke="#fbe08a" stroke-width=2 /></svg>'+tx('1.240',914,21,90,'n sm','font-size:25px;line-height:29px')
    s+=f'<svg class=p style="left:1008px;top:22px" width=36 height=26><path d="M8 4H28L35 22H1Z" fill="#9aa4ad" stroke="#1a1d20" stroke-width=2.5 /><path d="M10 7H26L28 12H8Z" fill="#dfe6ea"/></svg>'+tx('52',1050,21,50,'n sm','font-size:25px;line-height:29px')
    for x,k in((1118,'M15 9.5a5.5 5.5 0 1 0 .01 0ZM13 1h4l1 4 3 1.4 3.6-2 2.8 2.8-2 3.6L27 13l4 1v4l-4 1-1.4 3 2 3.6-2.8 2.8-3.6-2-3 1.4-1 4h-4l-1-4-3-1.4-3.6 2-2.8-2.8 2-3.6L3 19l-4-1v-4l4-1 1.4-3-2-3.6 2.8-2.8 3.6 2 3-1.4Z'),(1192,'M3 0L15 11L27 0L31 4L20 16L31 28L27 32L15 21L3 32L-1 28L10 16L-1 4Z')):
        s+=im({'a':'a_q','b':'b_aba','c':'c_aba'}[d],x,4,68,66)+f'<svg class=p style="left:{x+18}px;top:{21}px" width=32 height=32 viewBox="-2 -1 34 34"><path fill-rule=evenodd d="{k}" fill="{t["claro"]}" stroke="#000" stroke-width=".8"/></svg>'
    # herói
    cx=214
    if d=='a':
        s+=quadro(d,74,100,280,476,'a_noite','a_canto',.36,m=8)
    if d=='b':
        s+=im('b_rosa',24,84,380,380,'opacity:.75')+f'<div class=p style="left:24px;top:84px;width:380px;height:490px;background:radial-gradient(circle 210px at 190px 190px,#ff9a4055,transparent)"></div>'+im('b_portal',-1,82,430,502)
    if d=='c':
        s+=f'<div class=p style="left:14px;top:80px;width:400px;height:510px;background:radial-gradient(ellipse 200px 250px at 50% 50%,#1fae8a88,transparent 75%)"></div>'+im('c_amendoa',9,82,410,506)+im('cranio_c',195,84,38,54,'filter:drop-shadow(0 4px 5px #000)')
    hh=482;hw=hh*1100/1500;s+=f'<div class=p style="left:{cx-150}px;top:540px;width:310px;height:44px;background:radial-gradient(ellipse,#000c,transparent 68%)"></div>'
    s+=f'<img class=p src="o3/heroi_{d}.png" style="left:{cx-hw/2-2}px;top:92px;width:{hw}px;height:{hh}px;filter:drop-shadow(0 0 5px #000a) brightness(1.12)">'
    L=84;xe,xd=20,324
    for i,(p,q) in enumerate((('cabeca_manto_t1','raro'),('peito_manto_t1','raro'),('bracos_manto_t1','magico'))): s+=cela(d,xe,126+i*140,L,p,q,20)
    for i,(p,q) in enumerate((('arma_t5','raro'),('pernas_manto_t1','raro'),('pes_manto_t1','comum'))): s+=cela(d,xd,126+i*140,L,p,q,20 if q!='comum' else 10,sel=False)
    # números
    if d!='a': s+=quadro(d,20,596,388,104,f'{d}_chapa',f'{d}_canto',{'b':.2,'c':.12}[d],m={'b':2,'c':5}[d])
    else: s+=fio(d,40,590,350)
    for i,(n,v) in enumerate((('Dano','61'),('Vida','202'),('Resistir','322'),('Exército','35'))):
        s+=tx(v,26+i*94,602 if d!='a' else 604,94,'c n','font-size:32px;line-height:34px')+tx(n,26+i*94,635 if d!='a' else 637,94,'c fr','font-size:20px;line-height:22px')
    s+=tx('Atributos ▸',26,664 if d!='a' else 664,376,'c t','font-size:22px;line-height:26px')
    # vestida
    y0=92;H=508
    vx,vw=434,184;nx,nw=628,294
    if d=='a':
        s+=tx('Vestida',vx,y0+10,vw,'c t fr','font-size:24px')
    else:
        s+=quadro(d,vx,y0+8,vw,H-16,f'{d}_chapa',f'{d}_canto',{'b':.24,'c':.17}[d],m={'b':3,'c':6}[d],st='filter:brightness(.8)')+tx('Vestida',vx,y0+18,vw,'c t fr','font-size:23px')
    s+=cela(d,vx+vw/2-39,y0+48,78,'arma_t5','raro',20)
    s+=tx('Lanterna dos Mortos',vx+6,y0+134,vw-12,'c t','font-size:26px;line-height:27px')+tx('Cajado raro',vx,y0+190,vw,'c fr','font-size:21px')
    s+=fio(d,vx+16,y0+217,vw-32)
    s+='<div class=p style="left:%dpx;top:%dpx;width:%dpx">'%(vx+6,y0+240,vw-10)+(linha('+14%','dano')+linha('+10%','mana')+linha('+1,8%','crítico')+linha('+6%','habilidades')+'</div>').replace('font-size:21px','font-size:20px').replace('gap:9px','gap:7px')
    # nova
    s+=quadro(d,nx,y0,nw,H,{'a':'a_velino','b':'b_chapa','c':'c_chapa'}[d],{'a':'a_canto_tinta','b':'b_canto','c':'c_canto'}[d],{'a':.24,'b':.44,'c':.32}[d],m={'a':-5,'b':6,'c':11}[d])
    if d=='c': s+=im('cranio_c',nx+nw/2-19,y0-22,38,54,'filter:drop-shadow(0 4px 5px #000)')
    tp=y0+(30 if d=='a' else 24 if d=='b' else 36)
    if d=='a':
        s+=f'<div class=p style="left:{nx+26}px;top:{tp}px;width:64px;height:64px;background:url(arte/a_noite.jpg) center/300%;border:3px solid #a8741f;outline:2px solid #2a180c"></div>'+tx('B',nx+26,tp-1,64,'c t','font-size:62px;line-height:62px;color:#f0c766;text-shadow:0 2px 2px #000')
        s+=tx('áculo do Abade',nx+96,tp+2,nw-106,'t','font-size:31px;line-height:32px')+tx('Cajado lendário',nx+97,tp+36,180,'leg','font-size:22px')
        y=tp+80
    else:
        s+=tx('Báculo do Abade',nx+8,tp,nw-16,'c t',f'font-size:{31 if d=="b" else 34}px;line-height:36px;color:{RAR["lendario"]}')+tx('Cajado lendário',nx,tp+38,nw,'c leg','font-size:22px')
        y=tp+70
    bg={'a':'#3a20101c','b':'#0008','c':'#0008'}[d]
    s+=f'<div class=p style="left:{nx+20}px;top:{y}px;width:{nw-40}px;height:92px;background:{bg}"></div>'
    for i,(n,a,b,k) in enumerate((('Poder','30','▲ 10','mais'),('Exército','49','▲ 14','mais'),('Dano','58','▼ 3','menos'))):
        X=nx+20+i*85;s+=tx(a,X,y+5,85,'c n','font-size:34px;line-height:35px')+tx(b,X,y+39,85,f'c n {k}','font-size:24px;line-height:25px')+tx(n,X,y+66,85,'c fr','font-size:20px;line-height:22px')
    y+=106
    s+=f'<div class=p style="left:{nx+26}px;top:{y}px;width:{nw-46}px">'+linha('+36%','dano dos lacaios')+linha('+8%','dano')+linha('+2,4%','chance de crítico')+'</div>'
    y+=106;s+=fio(d,nx+28,y,nw-56);y+=20
    s+=tx('Lâmina larga',nx+30,y,nw-56,'t leg','font-size:28px;line-height:30px')
    s+=tx('No Avançar, cada golpe de lacaio pega <b class=n>mais 1</b>, com <b class=n>62%</b> do dano.',nx+30,y+31,nw-54,'','font-size:24px;line-height:27px')
    # bolsa
    gx,gy,C,g_=936,96,74,7
    if d!='a': s+=quadro(d,gx-10,gy-8,C*4+g_*3+20,C*6+g_*5+34+16,f'{d}_chapa',f'{d}_canto',{'b':.24,'c':.15}[d],m={'b':3,'c':6}[d])
    I=[('arma_t4','lendario',30,1,1),('peito_t4','raro',30,0,1),('arma_t6','raro',20,0,0),('cabeca_t5','raro',20,0,1),('bracos_t4','magico',20,0,0),('pernas_t3','magico',20,0,0),('cabeca_cova_t1','magico',20,0,0),('pes_cova_t1','magico',10,0,0),('bracos_t1','comum',10,0,0),('arma_t1','comum',10,0,0),('pes_t1','comum',10,0,0)]
    for i in range(24):
        x,y=gx+(i%4)*(C+g_),gy+(i//4)*(C+g_)
        if i<len(I): p,q,po,se,up=I[i];s+=cela(d,x,y,C,p,q,po,False,up)
        else: s+=f'<div style="opacity:.5">'+cela(d,x,y,C)+'</div>'
    s+=im(f'{d}_sel',gx-8,gy-8,C+16)
    s+=tx('11 de 24',gx,gy+6*C+5*g_+4,C*4+g_*3-8,'r fr','font-size:21px')+tx('Mais fortes primeiro ▾',gx+6,gy+6*C+5*g_+4,230,'fr','font-size:21px')
    # ações
    q={'a':'a_q','b':'b_barra_fria','c':'c_aba'}[d]
    for x,w,n in((434,184,'Trancar'),(628,294,'Desmanchar')): s+=im(q,x,622,w,76)+tx(n,x,622+22,w,'c t sm','font-size:27px;line-height:32px')
    v={'a':'a_selo','b':'b_barra','c':'c_placa'}[d]
    s+=im(v,928,608,336,100)+tx('Vestir',928,634,336,'c t'+(' sm' if d!='c' else ''),f'font-size:42px;line-height:46px;color:{ {"a":"#f4ecd0","b":"#fff1dc","c":"#2a1a0c"}[d]};'+('text-shadow:0 1px 0 #fff8,0 -1px 0 #0006' if d=='c' else ''))
    return s

NOME=dict(a='Livro do Venâncio',b='Ferro e pedra',c='Relicário')
DIZ=dict(a='As telas são páginas do livro dele',b='Igreja gótica, ferro forjado e vela',c='Osso, prata e a luz verde dos mortos')
def folha(d):
    t=T[d];s=cab(d).replace('width:1280px;height:720px;overflow:hidden','width:1280px;height:1802px;overflow:hidden').replace('background:#000;','background:#131010;')
    s+=tx(d.upper(),30,10,80,'t sm','font-size:78px;line-height:80px;color:#ffd98a')+tx(NOME[d],112,12,900,'t sm','font-size:46px;line-height:48px')+tx(DIZ[d],113,60,900,'sm','font-size:25px')
    s+=f'<img class=p src="{d}1.png" style="left:0;top:104px;width:1280px;height:720px"><img class=p src="{d}2.png" style="left:0;top:836px;width:1280px;height:720px">'
    y=1660
    for x,n,ic,ar,e,D in((110,'Pronto','estalar','bt','',116),(300,'Carregando','avancar','bt','volta',116),(490,'Falta mana','cortejo','bt','semmana',116),(700,'Suprema pronta','trevas','ult','pronta',122)):
        s+=bt(d,x,y,D,ic,ar,e)+tx(n,x-100,1738,200,'c sm','font-size:24px')
    s+=f'<div style="filter:brightness(1.35)">'+bt(d,910,y+3,108,'estalar')+'</div>'+tx('Tocado',810,1738,200,'c sm','font-size:24px')
    for i,(q,n) in enumerate((('comum','Comum'),('magico','Mágico'),('raro','Raro'),('lendario','Lendário'))):
        X=1010+(i%2)*130;Y=1580+(i//2)*104;s+=cela(d,X,Y,74,['pes_t1','bracos_t4','cabeca_t5','arma_t4'][i],q,10*(i+1) if i<3 else 30)+tx(n,X-28,Y+76,130,'c sm','font-size:20px')
    return s
def escolha():
    s=cab('c').replace('width:1280px;height:720px','width:3880px;height:1660px').replace('background:#000;','background:#100d0e;')
    for n in('GrenzeGotisch-500','Texturina-700','Almendra-700'): s=s.replace('<style>',f"<style>@font-face{{font-family:'{n}';src:url(fontes/{n}.ttf)}}",1)
    for i,d in enumerate('abc'):
        x=20+i*1290;s+=f'<div class="p sm" style="left:{x}px;top:18px;width:1260px;font-family:{T[d]["tit"]};color:#ffd98a;font-size:150px;line-height:150px">{d.upper()}<span style="font-size:92px;color:#f4ead2;margin-left:34px">{NOME[d]}</span></div>'
        s+=f'<img class=p src="{d}1.png" style="left:{x}px;top:182px;width:1260px;height:709px"><img class=p src="{d}2.png" style="left:{x}px;top:911px;width:1260px;height:709px">'
    return s
if __name__=='__main__':
    for d in 'abc':
        open(f'{d}1.html','w').write(luta(d));open(f'{d}2.html','w').write(bolsa(d));open(f'{d}3.html','w').write(folha(d))
    open('esc.html','w').write(escolha())
