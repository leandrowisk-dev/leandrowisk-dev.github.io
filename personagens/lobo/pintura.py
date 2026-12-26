"""A pelagem do lobo ibérico: onde fica cada cor, para que lado cresce o pelo, e as três marcas (beiço claro, risca nos braços, cauda marcada)."""
from __future__ import annotations

import numpy as np

from animais import pelo as PL
from animais.pelo import lin, liso, lum, mix
from .forma import CAB_D, CAB_O, CAB_U, DEDOS, PATAS
from .malha import LABIO, OLHO, eixos_do_olho

# sentido do pelo por osso (lado esquerdo; o direito espelha)
SENTIDO = dict(pelvis=(0, .92, -.38), lombo=(0, 1, -.22), peito=(0, .95, -.30), pescoco_1=(.10, .80, -.60), pescoco_2=(.12, .85, -.50), cabeca=-CAB_D + [0, 0, -.12], queixo=-CAB_D,
               orelha=(.18, -.08, 1), cauda_1=(0, .62, -.78), cauda_2=(0, .28, -.96), cauda_3=(0, .08, -1), escapula=(0, .55, -.83), umero=(0, .60, -.80), radio=(0, .12, -1), mao=(0, -.10, -1), dedos_mao=(0, -.95, -.35),
               femur=(0, .50, -.86), tibia=(0, .62, -.78), metatarso=(0, -.05, -1), dedos_pe=(0, -.95, -.35))
PATA = .115                                                   # luminância do pelo das patas: de cima apanham mais luz do que a canela
ALVO = dict(claro=.55, fulvo=.18, flanco=.215, dorso=.036)       # luminância linear média de cada zona (design, secção 1)


def _c2(a, b):
    return a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]


def _g(x, s):
    return np.exp(-(x / s) ** 2)


def pintar(M, UV, TSN, Nv, px, cp, sem):
    """Devolve (cor, normal, ORM, medidas). `cp` = cores_pintadas do design."""
    f = M["forma"].rapida()
    T = PL.Texels(M, UV, px, sem).forma(f, Nv)
    T.oclusao(f)
    # a frente e os lados da pata, rente ao chão, olham para fora e não para baixo (o mesmo que `modelo.normais`)
    Vf = M["V"][M["F"][T.tri]]
    fz = PL.un(np.cross(Vf[:, 1] - Vf[:, 0], Vf[:, 2] - Vf[:, 0]))[:, 2]
    k = (liso(26, 14, T.P[:, 2]) * (fz > -.8) * T.pele)[:, None]
    T.N = PL.un(T.N * (1 - k) + PL.un(T.N * [1, 1, 0] + [0, 0, .12]) * k)
    T.ao = np.maximum(T.ao, .8 * k[:, 0])
    n = len(T.P)
    P, N, W, I = T.Ps, T.N, T.W, T.oss.i
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    par = T.parte
    e = lambda *q: np.isin(par, q)  # noqa: E731
    peso = lambda *q: sum(W[:, I[k + s]] for k in q for s in ("", "_E", "_D") if k + s in I)  # noqa: E731
    cabeca, cauda, orelha = e("cabeca", "queixo"), e("cauda") | (e("ponta") & (y > 400) & (z < 400)), e("orelha", "orelha_dentro")
    perna = np.char.find(par.astype(str), "_") == 5
    perna |= np.char.startswith(par.astype(str), "perna")
    bra = np.char.startswith(par.astype(str), "braco")
    s, h = (P - CAB_O) @ CAB_D, (P - CAB_O) @ CAB_U
    r1, r2, r3 = PL.ruido3(P / 1000, .070, 11, 3) - .5, PL.ruido3(P / 1000, .028, 12, 3) - .5, PL.ruido3(P / 1000, .20, 13, 2) - .5
    T.sentido(SENTIDO)
    # garganta e peito: o pelo desce e abre; em cima do lombo, a direito
    T.D += .5 * np.c_[np.sign(P[:, 0]) * .8, np.zeros(n), -np.ones(n)] * (liso(-.25, -.8, N[:, 1]) * liso(-300, -400, y) * ~cabeca)[:, None]
    T.deitar()

    # --- mechas: grandes no corpo, curtas nas pernas e na cara
    curto = np.clip(liso(.35, .95, peso("radio", "mao", "dedos_mao", "tibia", "metatarso", "dedos_pe")) + liso(.5, 1, peso("queixo")) + cabeca * liso(30, 105, s) + orelha, 0, 1)
    G, gs = PL.sobrepostas(T, 13, 70, 21)
    F1 = PL.mechas(T, 6.5, 62, 22, 23, 2)
    C, cs = PL.sobrepostas(T, 7., 20, 23)
    F2 = PL.mechas(T, 4.2, 18, 24, 7, 1)
    alto = (G * .26 + F1 * .72) * (1 - curto) + (C * .30 + F2 * .55) * curto
    somb = gs * (1 - curto) + cs * .6 * curto
    a = np.clip(.5 + alto * (.25 - .06 * curto) - somb * .15, 0, 1)            # 0 = raiz, 1 = crista
    # pernas sem degrau na virilha nem na axila: manda o peso do osso, que é contínuo
    pt, bt = liso(.12, .65, peso("femur", "tibia", "metatarso", "dedos_pe")), liso(.12, .65, peso("umero", "radio", "mao", "dedos_mao"))
    mt = np.maximum(pt, bt)

    def pelagem(base, vale, crista, forca=1.):
        b, v, c = (lin(q) if isinstance(q, str) else q for q in (base, vale, crista))
        k = .5 + (a - .5) * forca
        return mix(mix(v, b, liso(0, .52, k)), c, liso(.60, 1.05, k))
    c = {k: {q: lin(w) for q, w in v.items()} for k, v in cp.items()}
    cz = lambda q, k: mix(q, lum(q)[..., None] * [1.04, .995, .89], k)  # noqa: E731     puxa ao cinzento sem mudar a luz
    c["flanco"], c["fulvo"] = ({q: cz(w, k) for q, w in c[n_].items()} for n_, k in (("flanco", .40), ("fulvo", .38)))
    c["dorso"] = {q: cz(w, .60) for q, w in c["dorso"].items()}
    fla = pelagem(c["flanco"]["base"], mix(c["flanco"]["vale"], c["flanco"]["base"], .35), c["flanco"]["crista"])
    dor = pelagem(c["dorso"]["raiz"], c["dorso"]["ponta"], c["dorso"]["base"] * 1.5)
    pon = np.tile(c["dorso"]["ponta"], (n, 1)) * (.45 + .5 * a)[:, None]
    cla = pelagem(c["claro"]["base"], c["claro"]["vale"], c["claro"]["crista"], .85)
    ful = pelagem(mix(c["fulvo"]["base"], c["flanco"]["base"], .62), mix(c["fulvo"]["vale"], c["fulvo"]["base"], .35), c["fulvo"]["base"] * 1.25)
    foc = pelagem(c["fulvo"]["focinho"], c["fulvo"]["vale"] * .8, c["fulvo"]["base"], .8)
    esc = np.tile(c["escuro"]["base"], (n, 1)) * (.75 + .6 * a)[:, None]
    nar = np.tile(c["escuro"]["nariz"], (n, 1))

    # cada pelagem à luminância que o design pede (contando com a sombra de contacto)
    acerta = lambda q, al: q * al / (.93 * lum(q).mean())  # noqa: E731
    fla, dor, cla, ful = acerta(fla, ALVO["flanco"]), acerta(dor, ALVO["dorso"] * 1.12), acerta(cla, ALVO["claro"]), acerta(ful, ALVO["fulvo"])

    # --- corpo -----------------------------------------------------------
    corpo = ~orelha & (~cabeca | (s < 20)) & ~e("queixo")
    ang = np.degrees(np.arctan2(x, np.maximum(z - np.interp(y, [-520, -420, -300, 0, 300], [690, 625, 556, 552, 585]), -200) + 1e-6))   # 0 no alto do dorso, 90 a meio do lado
    farpa = r2 * 24 + (a - .5) * 34                                                                                    # a borda segue as mechas
    borda = np.interp(y, [-520, -430, -330, -240, -150, 0, 130, 230, 330], [64, 76, 84, 80, 60, 50, 50, 54, 50]) + r1 * 26 + farpa
    # o "V": a sela desce pelos ombros ao longo do degrau da juba e estreita até à ponta do ombro
    DV = np.array([-96., -300.]) / np.hypot(96, 300)
    q = P[:, 1:] - [-222, 720]
    t, atras = q @ DV, q @ [-DV[1], DV[0]]                                                                              # ao longo da borda; > 0 para trás dela
    vv = liso(8, -6, atras + farpa * .5) * liso(0, 14, atras + np.interp(t, [0, 120, 250], [115, 88, 36]) + farpa * .7) * liso(264, 226, t + r2 * 50)
    sela = np.maximum(liso(7, -7, ang - borda), vv) * corpo * ~cauda
    cor = mix(fla, dor, sela)
    zona = np.where(sela > .6, 2, 1)
    # pontas negras dos pelos longos na sela, e a linha do dorso
    fio = liso(-.3, 1.3, F1 * .8 + G * .35 + r2 * 1.5 + r1 * 2.)
    risca = _g(x, 27 + r2 * 16) * liso(600, 660, z) * liso(-500, -440, y) * corpo * ~cauda
    cor = mix(cor, pon, np.clip(sela * (.10 + .45 * fio) + .75 * risca * (.65 + .35 * fio), 0, .95))
    # logo atrás da juba o pelo é mais claro: recorta o "V"
    cor = mix(cor, cla, .34 * _g(atras - 34 + r1 * 30, 24) * liso(60, 110, t) * liso(330, 270, t) * (1 - sela) * corpo * (1 - pt))
    # lado do pescoço e ombro mais ruivos, coxa também
    cor = mix(cor, ful, .40 * (1 - sela) * liso(.3, .9, peso("pescoco_1", "pescoco_2", "umero")) * corpo)
    # pernas fulvas
    q = np.clip(liso(490, 390, z + r1 * 70) * mt, 0, 1)
    cor = mix(cor, ful, q)
    zona = np.where(q > .8, 3, zona)
    # claro: barriga, peito, por dentro das pernas, nádega
    dentro = -N[:, 0] * np.sign(P[:, 0])
    k = liso(-.42, -.80, N[:, 2] + r2 * .5) * liso(640, 560, z) * (1 - mt) * ~cauda * corpo
    k = np.maximum(k, liso(.30, .80, dentro + r2 * .4) * mt * liso(60, 150, z) * (.80 - .55 * liso(340, 430, z)))
    k = np.maximum(k, liso(.50, .85, N[:, 1] + r2 * .4) * liso(300, 335, y) * liso(400, 470, z) * liso(620, 560, z) * .55 * ~cauda)
    garg = (1 - .85 * vv) * liso(-.12, -.62, N[:, 2] * .5 + N[:, 1] * .65 + r2 * .35 + r1 * .3) * liso(-330, -395, y) * liso(400, 470, z) * corpo * (1 - .6 * bt)
    k = np.clip(np.maximum(k, garg), 0, 1)
    cor = mix(cor, cla, k)
    zona = np.where(k > .8, 4, zona)
    # risca escura à frente de cada braço, do cotovelo ao pulso
    xe = np.interp(z, [30, 130, 235, 350], [59, 56, 60, 68])
    rs = _g(x - xe - 2 + r2 * 7, 12.5 + 3 * liso(300, 180, z)) * liso(.15, .50, -N[:, 1]) * liso(400, 345, z + r2 * 50) * liso(66, 98, z) * bra
    rs = np.clip(rs * 1.7 * (.82 + .30 * a), 0, 1)
    cor = mix(cor, esc * .72, rs)
    # atrás do jarrete, um pouco de escuro
    cor = mix(cor, dor, .5 * liso(.3, .8, N[:, 1]) * liso(150, 200, z) * liso(330, 260, z) * perna * ~bra)

    # --- cauda: alto escuro, mancha a um terço, ponta negra
    alto_c = liso(-.15, .55, N[:, 1] * .85 + N[:, 2] * .5 + r2 * .5)
    co = mix(mix(fla, cla, .35 * liso(.1, .8, -N[:, 1])), dor, alto_c * .95)
    co = mix(co, pon, np.clip(.75 * _g(np.hypot(x / 1.1, (z - 545) * .9 + r2 * 20), 30) * liso(0, .5, N[:, 1]) + alto_c * (.15 + .55 * fio), 0, .9))
    pn = liso(352, 296, z + r2 * 46 + (a - .5) * 26)
    co = mix(co, esc, pn)
    cor = np.where(cauda[:, None], co, cor)
    zona = np.where(cauda, 0, zona)

    # --- patas: sulcos entre dedos, unhas, almofadas
    al, zm = np.zeros(n), T.P[:, 2]                          # por baixo manda a malha: a forma lisa é mais redonda que ela
    unha = np.zeros(n)
    farpa_p = r2 * 34 + (a - .5) * 26
    p_ = pelagem(cz(c["flanco"]["base"], .72), cz(c["flanco"]["vale"], .72) * .75, cz(c["flanco"]["base"], .72) * 1.25, .9)
    p_ = p_ * np.clip(1 + .26 * PL.mechas(T, 2.8, 15, 41, 7, 1), .45, 1.6)[:, None]                               # pelo curto e fino, a direito para os dedos
    p_ = p_ * PATA / lum(p_).mean()
    vao = np.zeros(n)
    xm, ym = np.abs(T.P[:, 0]), T.P[:, 1]                    # os dedos são peças: vale a posição na malha
    for m_, (cx, y0, comp, larg, alto_p) in ((bra, PATAS[0]), (perna & ~bra, PATAS[1])):
        t = (y0 + comp - ym) / comp
        u = (xm - cx - t * comp * .087) / larg
        sobe = zm + farpa_p * 1.0
        cor = mix(cor, p_, m_ * liso(132, 62, sobe) * (1 - .8 * rs))                                          # o pelo da canela desce para a pata, sem meia clara
        m_ = m_ * liso(74, 52, zm)
        # entre os dedos o pelo entra e fica escuro: cunha que nasce a meio da pata e alarga para a frente
        for g in (-.2385, 0, .2385):
            k = _g(u - g - r2 * .03, np.interp(t, [.45, .70, .84, .96], [.020, .044, .044, .026])) * liso(.44, .66, t + (a - .5) * .22)
            vao = np.maximum(vao, k * m_)
        vao = np.maximum(vao, m_ * liso(.52, .60, np.abs(u)) * liso(14, 5, zm) * .6)
        perto_ = np.min([np.abs(u - g) for g, _ in DEDOS], axis=0)
        cor = cor * (1 - .35 * liso(.06, .125, perto_) * liso(.58, .75, t) * liso(.95, .84, t) * m_)[:, None]                        # cada dedo escurece para os lados
        # rente ao chão, terra e sombra
        cor = mix(cor, dor, (.18 * liso(.45, .2, a) + .25 * liso(9, 2, zm)) * m_)
        for g, r in DEDOS:
            cor = cor * (1 + .75 * _g((u - g) / .11, 1) * liso(r - .34, r - .16, t) * m_)[:, None]                   # nó do dedo mais claro: destaca a unha
            w = np.interp(t, [r - .13, r - .01], [.050, .030])                                                  # unha curta: larga na raiz, fina na ponta
            unha = np.maximum(unha, liso(w + .012, w - .012, np.abs(u - g)) * liso(r - .145, r - .120, t) * m_ * liso(1.5, 4, zm))
        cor = mix(cor, nar, .9 * liso(-.60, -.92, T.Nm[:, 2]) * m_ * (fz < -.8))
    cor = mix(cor, esc * .55, np.clip(vao * 1.25, 0, .95) * (1 - unha))
    cor = mix(cor, nar * .15, unha)

    # --- cabeça ------------------------------------------------------------
    lab = np.interp(s, *LABIO)
    d = h - lab
    s = np.interp(s, [-400, 108, 247, 400], [-400, 108, 259, 412])                                                     # as marcas do focinho estão medidas num mais comprido
    cc = mix(fla, dor, .80 * liso(16, 40, h + r2 * 30 + (a - .5) * 20) * liso(124, 60, s))                                              # testa e nuca grisalhas
    cc = mix(cc, pon, .40 * fio * liso(24, 48, h) * liso(110, 30, s))
    cc = mix(cc, cla, .28 * liso(.45, .8, a) * liso(10, 30, h) * liso(135, 100, s))                          # pontas claras: testa grisalha
    cc = mix(cc, ful, .12 * liso(45, -10, h + r1 * 40) * liso(-30, 20, s))
    ruc = liso(112, 140, s + r2 * 20) * liso(-6, 5, h + r2 * 12)                                                              # alto do focinho mais ruço
    cc = mix(cc, mix(foc, fla, .75), ruc * .50)
    cc = mix(cc, cz(cc, .60) * .90, liso(100, 140, s))                                                                 # focinho pardo-cinzento, não cor de pele
    cc = mix(cc, dor, .72 * _g(x, 17) * liso(96, 150, s) * liso(8, 18, h))
    # beiço de cima e bochecha claros, a subir para trás por baixo do olho
    alt = np.interp(s, [-30, 0, 30, 60, 90, 118, 150, 200, 240, 252], [2, 14, 20, 16, 7, 0, 0, 1, -1, -6]) + r2 * 9 + (a - .5) * 9
    mas = liso(4, -5, h - alt) * liso(258, 246, s) * liso(-44, -26, s + (h + 20) * .22 + farpa * .5)
    cc = mix(cc, cla, mas)
    # vinco escuro a contornar a bochecha, por trás
    cc = mix(cc, dor, .85 * _g(s + 50 + (h + 20) * .22 + r2 * 16, 13) * liso(40, 20, h) * liso(-110, -80, h))
    # garganta entre os queixos: cinza clara
    cc = mix(cc, cla, .75 * liso(-.35, -.8, N[:, 2]) * liso(-60, 0, s))
    # sobrancelha clara, contorno do olho e risca até ao canto do nariz
    oc, on, oe, ob_ = eixos_do_olho(M["forma"])
    v = np.c_[x, y, z] - oc
    eu, ev, en = v @ oe, v @ ob_, v @ on
    cc = mix(cc, cla, .80 * _g((eu + 3) / 14, 1) * _g((ev - 14) / 6.5, 1) * (np.abs(en) < 25))
    r_o = np.hypot(eu / (OLHO["comp"] + 4.2), ev / (OLHO["alto"] + 3.6))
    cc = mix(cc, esc, .96 * liso(1.22, .86, r_o) * (np.abs(en) < 16))
    cc = mix(cc, esc, .80 * _g((ev + 1.5 + (eu + 17) * .10) / 2.6, 1) * liso(-31, -14, eu) * liso(-6, -12, eu) * (np.abs(en) < 16))
    cc = mix(cc, esc, .60 * _g((ev - 2 - (eu - 14) * .15) / 2.6, 1) * liso(26, 14, eu) * liso(7, 12, eu) * (np.abs(en) < 16))
    al -= 1.2 * _g(r_o - 1.15, .22) * (np.abs(en) < 16)
    # nariz, narinas, beiços escuros, sobre o queixo claro
    nz = np.maximum(liso(246.5, 250, s) * liso(-12, -9, h), liso(238, 243, s) * liso(10, 15, h)) * e("cabeca")
    cc = mix(cc, nar, nz)
    na = _g(np.hypot((x - 9.5) / 4.6, (h - 2) / 5.), 1) * liso(250, 254, s) * e("cabeca")
    cc = mix(cc, nar * .25, na)
    al -= 2. * na
    cc = mix(cc, nar, .85 * _g(x, 1.3) * liso(249, 253, s) * liso(-8, -10, h) * e("cabeca"))
    cc = mix(cc, esc, .92 * _g(d * np.where(d > 0, 1.0, .62), 3.0) * liso(88, 104, s) * liso(256, 246, s))
    big = _g((np.mod(s, 9) - 4.5) / 1.6, 1) * _g((np.mod(h + 40, 8) - 4) / 1.6, 1) * liso(165, 180, s) * liso(236, 225, s) * liso(2, -4, h) * (d > 5)
    cc = mix(cc, esc, .34 * big)
    q = cabeca
    # a cabeça entra no pescoço sem degrau: as duas pinturas valem dos dois lados da costura
    j = liso(-72, -34, s + r1 * 24) * (q | (corpo & ~cauda & (z > 540) & (y < -400)))
    j = np.where(e("queixo"), 1, j)
    cor = mix(cor, cc, j)
    zona = np.where(q, np.where((mas > .85) & (np.abs(d) > 7) & (s > 20), 4, 0), zona)

    # --- orelhas
    ho = np.where(orelha, liso(780, 842, z), 0)
    co = mix(mix(ful, dor, .60 + .25 * ho), pon, .25 * fio + .50 * liso(.80, 1., ho))
    di = mix(mix(cla, ful, .60), c["escuro"]["base"], .22 + .28 * _g((x - 74) / 13, 1) * liso(840, 790, z) + .35 * liso(806, 784, z) + .75 * liso(.80, 1., ho))
    cor[e("orelha")], cor[e("orelha_dentro")] = co[e("orelha")], di[e("orelha_dentro")]

    # --- pontas de malha: a cor de onde nascem, mais escuras no fim em cima e mais claras em baixo
    # (a zona sai da posição encostada à pele, por isso não há emenda)

    cor = cor * (1 + r3 * .22 + r1 * .10)[:, None]            # manchado largo: nenhum lado fica liso

    # --- o que não é pelo
    rug = np.full(n, .88) + (.5 - a) * .07
    rug = np.where(nz * cabeca > .5, .62, rug)
    rug = np.where(unha > .6, .70, rug)
    q = e("olho")
    ir = np.hypot(eu, ev - .8) / 6.3                                                   # a pálpebra de cima corta a íris: olhar fixo, não de susto
    ang_ = np.arctan2(ev, eu)
    iris = mix(lin("#C79A42") * 1.3, lin("#6B4A1C"), liso(.55, .95, ir))
    iris = iris * (1 + .22 * np.sin(ang_ * 13) * liso(.35, .6, ir))[:, None]
    ol = mix(iris, nar * .4, np.maximum(liso(.46, .38, ir), liso(.93, 1.08, ir)))
    ol = mix(ol, lin("#E8E2D2"), .7 * _g(np.hypot(eu - 1.4, ev - 2.6), .9))                                             # brilho pintado: ao tamanho do jogo o reflexo some
    cor[q], rug[q] = ol[q], .30
    q = e("boca", "lingua")
    bo = np.tile(lin("#7A4A45"), (n, 1)) * (.55 + .45 * liso(70, 200, s))[:, None] * (1 + .5 * r2)[:, None]
    cor[q], rug[q] = bo[q], .55
    q = e("lingua")
    cor[q] = (bo * np.array([1.35, 1.12, 1.1]))[q]
    q = np.char.startswith(par.astype(str), "dente")
    de = mix(lin("#CFC3A8"), lin("#7A4A45"), .8 * liso(6, 2, np.abs(d) * 0 + 9))
    de = de * (1 - .55 * _g((np.mod(s, 10) - 5) / 1.2, 1) * ~e("dente"))[:, None]
    cor[q], rug[q] = de[q], .42

    # --- sombra de contacto na cor, relevo
    ao = np.where(e("olho", "dente", "dente_fora", "dente_dentro"), 1, T.ao)
    T.ao = np.where(e("boca", "lingua"), .7, .35 + .65 * ao)
    cor = cor * (.60 + .40 * ao)[:, None]
    pele = T.pele | orelha
    al = al + np.where(pele, (alto * (1.25 * (1 - curto) + .45 * curto) - somb * .9) * (1 - np.clip(nz * cabeca + unha, 0, 1)), 0)
    al = al - vao * 1.1 + unha * .5 + np.where(bra | perna, alto * .55 * liso(110, 60, zm) * (1 - unha), 0)               # patas: pelo curto em relevo, vãos fundos
    U = UV[T.tri]
    V = M["V"][M["F"][T.tri]]
    au = np.abs(_c2(U[:, 1] - U[:, 0], U[:, 2] - U[:, 0])) * px * px
    ppm = np.sqrt(au / np.maximum(np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1), 1e-6))
    out = PL.gravar(T, cor, rug, al * .7, TSN, ppm)
    fim = {k: round(float(lum(cor[(zona == i) & T.pele]).mean()), 3) for i, k in ((4, "claro"), (3, "fulvo"), (1, "flanco"), (2, "dorso"))}
    fim["marcas"] = round(float(lum(cor[(rs > .8) & bra]).mean()), 3) if ((rs > .8) & bra).any() else None
    return (*out, dict(luminancia=fim, cobertura=round(float(T.cheio.mean()), 3), mm_por_texel=round(float(1 / np.median(ppm)), 2)))
