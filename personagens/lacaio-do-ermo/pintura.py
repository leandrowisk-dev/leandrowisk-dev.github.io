"""Pintura do Lacaio do Ermo: cor, rugosidade, metal, emissão e relevo fino de cada peça (usado por materiais.py).

Tudo em mm e em cor linear. `F` traz, por ponto do atlas: pos (mm, na malha alta), n (normal), rel (relevo a 1,5, 5 e
14 mm: + sai, - afunda), perto e longe (oclusão), peca, comp, zona. Cada pintor devolve cor, rug, met e alt (relevo
fino em mm, que vira normal). As tiras de junco, a corda, o avesso e o corte são desenhados em 2D.
"""
import math

import numpy as np

import texturas as T

liso = T.suave_degrau
RG = np.random.default_rng


def lin(h):
    return np.array([T.linear(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)], np.float32)


C = {k: lin(v) for k, v in dict(
    # osso (design) + os tons do osso velho do Venâncio, para parecer do mesmo mundo
    osso="#CBBE9C", quina="#DDD2B4", fundo="#8E8060", cavidade="#4C412F", porosa="#B3A482", cartilagem="#9A8C6C", cha="#9C8156", cera="#BDAA7C", cinza="#B4AD98",
    dente="#D2C296", gengiva="#7A6A49", terra="#625A4D",
    tinta="#1F1E24", tinta_brilho="#35333A", luz="#22F4B0", luz_beira="#0CB27C", tinta_verde="#0D3B30",
    junco="#928C78", crista="#A39C86", vale="#4E4A3F", breu="#25221C", dentro="#3C3930", amarracao="#6E6857", corte="#BFB590", palha="#BBAF88", ocre="#8C7A55", oliva="#82836A", murcho="#6C6351",
    linho="#66635E", dobra="#45433F", borda="#7A766F", linho_breu="#2C2A28",
    ferro="#8A8C90", fio="#C2C5C8", encaixe="#3A3B3F", carepa="#2F2F33", ferrugem="#6B4630", ferro_vivo="#B4B7BC", fio_vivo="#D6D9DC",
    madeira="#6B5A44", veio="#3E3226", pega="#87704F", seca="#877858", breu_madeira="#241C16").items()}


def mist(a, b, w):
    """Mistura a -> b pelo peso w. Com cor (último eixo = 3), o peso é por ponto."""
    w = np.asarray(w, np.float32)
    cor = any(np.ndim(v) and np.shape(v)[-1] == 3 for v in (a, b))
    m = max(np.ndim(a), np.ndim(b))
    if cor and w.ndim and (m == 1 or w.ndim < m):
        w = w[..., None]
    return a + (b - a) * w


def r3(p, cel, s, oit=3, estica=None):
    """Ruído 3D 0..1 com média ~0,5 e contraste normalizado; `estica` = (eixo, fator) alonga num eixo."""
    q = p / 1000
    if estica is not None:
        q = q / np.where(np.arange(3) == estica[0], estica[1], 1.0)
    a = T.ruido3(q.astype(np.float32), cel / 1000, s, oit)
    return np.clip((a - .5) * 1.75 + .5, 0, 1)


def gauss(x, s):
    return np.exp(-.5 * (x / s) ** 2)


# ==========================================================================
# Osso
# ==========================================================================
def _eixo_da_peca(nome):
    return {"femures": 2, "canelas": 2, "coluna": 2, "pescoco": 2, "umeros": 0, "antebracos": 0, "maos": 0, "pes": 1}.get(nome)


def osso(F, nome, mancha=1.0):
    import ossos as O
    p, n = F["pos"], F["n"]
    N = len(p)
    ex = _eixo_da_peca(nome)
    est = None if ex is None else (ex, 3.2)
    fino, meio, largo = F["rel"].T
    # nas hastes finas tudo é convexo: tira a mediana da peça
    meio, largo = meio - np.median(meio), largo - np.median(largo)
    if nome == "cranio":
        largo = largo * np.where(largo < 0, .55, 1)                              # a fossa da têmpora é forma, não sujeira
    # --- 1. degraus largos de tom: é o que se vê de cima
    a, b, c_ = r3(p, 95, 1, 3, est), r3(p, 60, 2, 4, est), r3(p, 34, 3, 3, est)
    cor = np.broadcast_to(C["osso"], (N, 3)).copy()
    cor = mist(cor, C["cera"], .75 * liso(.50, .60, a))                          # osso amarelado, borda definida
    cor = mist(cor, C["cinza"], .60 * liso(.60, .68, b) * liso(.62, .48, a))     # lavado de chuva
    cor = mist(cor, C["cha"], mancha * .55 * liso(.60, .76, .6 * b + .4 * c_ + .10 * liso(1, -3, largo)))   # mancha de terra antiga, como chá
    cor *= (1 + .20 * (r3(p, 16, 4, 3, est) - .5))[:, None]
    # --- 2. ponta porosa: mais escura, quente e áspera que a haste
    J = O.J
    jun = [(J["quadril"], 44), (J["joelho"], 62), (J["tornozelo"], 46), (J["cotovelo"], 46), (J["punho"], 40), (J["ombro"], 40)]
    q = p * [1, 1, 1]
    q[:, 0] = np.abs(q[:, 0])
    pt = np.zeros(N, np.float32)
    for jj, rr in jun:
        pt = np.maximum(pt, liso(rr, rr * .55, np.linalg.norm(q - jj, axis=1) + 12 * (c_ - .5)))
    if nome in ("bacia", "costelas", "cranio", "pescoco"):
        pt *= .0
    if nome == "bacia":                                                          # crista, encaixe, púbis: osso esponjoso
        pt = np.maximum(liso(946, 968, p[:, 2] + 14 * (c_ - .5)) * (q[:, 0] > 48), liso(46, 30, np.linalg.norm(q - J["quadril"], axis=1)))
    if nome in ("maos", "pes"):
        pt = np.maximum(pt * .5, .5 * liso(.2, 1.4, meio))
    if nome == "coluna":
        pt = np.full(N, .35, np.float32)
    cor = mist(cor, C["porosa"] * .92, .80 * pt)
    d1, _, vl = T.voronoi3((p / 1000).astype(np.float32), .0052, 9)
    poro = liso(.44, .16, d1) * (vl > .35) * np.clip(pt * 1.2, 0, 1)
    poro *= .25 if nome in ("maos", "antebracos") else 1.0
    poro_f = liso(.40, .15, T.voronoi3((p / 1000).astype(np.float32), .0030, 11)[0]) * liso(.45, .75, r3(p, 26, 12))
    cor *= (1 - .42 * poro - .20 * poro_f * (1 - pt))[:, None]
    # --- 3. côncavo escuro, quina clara
    fundo = np.clip(liso(.0, -2.2, largo) * .75 + liso(-.10, -.9, meio) * .75, 0, 1)
    cor = mist(cor, C["fundo"], .85 * fundo)
    cor = mist(cor, C["cavidade"], .55 * np.clip(liso(-1.0, -5.5, largo) + liso(-.8, -2.2, meio), 0, 1))
    qn = np.clip(liso(.35, 1.5, meio) * .8 + liso(2.0, 5.5, largo) * .35, 0, 1) * liso(.25, .55, c_ * .5 + .5 * r3(p, 9, 6))
    cor = mist(cor, C["quina"], .72 * qn * (1 - .5 * pt))
    # --- 4. cartilagem seca
    cart = np.zeros(N)
    if nome == "costelas":
        cart = liso(-84, -100, p[:, 1]) * liso(1216, 1194, p[:, 2])
        cart = np.maximum(cart, liso(114, 100, q[:, 0]) * liso(1102, 1086, p[:, 2]) * liso(0, -30, p[:, 1]))
    if nome == "bacia":
        cart = liso(10, 4, q[:, 0]) * liso(-18, -34, p[:, 1])
    if nome == "coluna":
        for v in O.VERT:
            _, tt = O._no_eixo(v[1])
            z = p[:, 2] - v[1] - (p[:, 1] - O._no_eixo(v[1])[0][1]) * -tt[1] / tt[2]
            cart = np.maximum(cart, gauss(z, 3.0) * (p[:, 1] < O._no_eixo(v[1])[0][1] + 22))
    cor = mist(cor, C["cartilagem"] * .78, .88 * cart)
    # --- 5. uma rachadura fina por osso longo
    alt = .22 * (r3(p, 5, 21, 2) - .5) - .30 * poro - .12 * poro_f
    rug = .70 + .13 * pt - .12 * qn + .06 * (b - .5) * 2 + .06 * fundo
    if ex is not None and nome in ("femures", "canelas"):
        for lado in (-1, 1):
            m = (np.sign(p[:, 0]) == lado) & (p[:, 2] > 150)
            if nome == "canelas":
                m &= q[:, 0] < np.interp(p[:, 2], [66, 455], [189, 156])         # só a tíbia
            if m.sum() < 50 or (nome, lado) in (("femures", 1), ("canelas", -1)):       # uma no fêmur direito, outra na tíbia esquerda
                continue
            i = np.nonzero(m)[0]
            z = p[i, 2]
            zs = np.linspace(z.min(), z.max(), 24)
            cx = np.interp(z, zs, [np.median(p[i][np.abs(z - v) < 14, 0]) if (np.abs(z - v) < 14).any() else 0 for v in zs])
            z0 = {("femures", 1): 735, ("femures", -1): 640, ("canelas", 1): 330, ("canelas", -1): 270}[nome, lado]
            u = (z - z0) / 62
            tr = 4.5 * lado + 5.0 * u * lado + 3.2 * np.sin(z / 9.0 + lado) + 1.6 * np.sin(z / 3.7)
            rc = np.where((n[i, 1] < .15) & (np.abs(u) < 1), gauss(p[i, 0] - cx - tr, .95 * np.sqrt(np.clip(1 - u ** 2, 0.02, 1))), 0)
            cor[i] = mist(cor[i], C["cavidade"] * .55, .72 * rc)
            alt[i] -= .8 * rc
    # --- 6. canela e pé mais escuros; terra só na sola e nos dedos
    if nome in ("canelas", "pes"):
        cor = cor * (1 - .20 * liso(470, 120, p[:, 2]))[:, None]
        cor = mist(cor, cor * lin("#E6DAC0") / lin("#E6E6E6").mean(), .25 * liso(430, 100, p[:, 2]))
    if nome == "pes":
        te = np.clip(liso(-.35, -.85, n[:, 2]) + liso(-150, -205, p[:, 1]) * liso(20, 8, p[:, 2] + 16 * (c_ - .5)) + .7 * liso(14, 3, p[:, 2] + 14 * (b - .5)), 0, 1)
        cor = mist(cor, C["terra"] * .8, .70 * te)
        rug += .12 * te
    if nome == "coluna" or nome == "pescoco" or nome == "costelas":
        cor *= .90
    # --- 7. oclusão na cor (parte; o resto vai no mapa)
    cor = cor * (1 - .42 * (1 - F["longe"]) ** 1.1 - .30 * (1 - F["perto"]))[:, None]
    return dict(cor=cor, rug=np.clip(rug, .5, .92), met=np.zeros(N), alt=alt)


def suturas(P):
    """Distância (mm) à sutura mais próxima: as mesmas linhas do relevo em cranio.alto()."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    ax = np.abs(x)
    zz = 1.7 * np.sin(x / 1.9) + 1.1 * np.sin(x / .83 + 1)
    cor = np.abs(y + 22 - .22 * ax + zz) + 60 * (z < 4)
    zs = 1.6 * np.sin(y / 1.8) + 1.0 * np.sin(y / .8 + 2)
    sag = np.abs(x + zs) + 60 * ((y < -20) | (y > 66))
    lam = np.abs((z - 38) + .92 * ax + 1.9 * np.sin(ax / 1.9) + 1.1 * np.sin(ax / .8)) / 1.36 + 60 * ((y < 40) | (z < -30))
    esc = np.abs(np.hypot(y - 6, z + 40) - 47 + .8 * np.sin(y / 1.7)) + 60 * ((ax < 50) | (z < -30) | (y < -28))
    return np.minimum(np.minimum(cor, sag), np.minimum(lam, esc))


def risco_sdf(p, CR):
    """Pincelada: distância com sinal (mm) à borda acesa, posição ao longo do arco e comprimento do arco."""
    c0 = CR.CENTRO + [0, -6, -4]
    a0 = 180 - math.degrees(math.atan2(CR.CENTRO[2] + (-17 + 25) * .985 - c0[2], 92))
    a1 = math.degrees(math.atan2(CR.CENTRO[2] + (-14 + 20) - c0[2], 92))
    d = p - c0
    ang = np.degrees(np.arctan2(d[:, 2], d[:, 1]))
    ang = np.where(ang < -90, ang + 360, ang)
    r = np.hypot(d[:, 1], d[:, 2])
    g = np.linspace(-20, 200, 111)
    m = (np.abs(p[:, 0]) < 9) & (d[:, 2] > -25)
    rs = np.array([np.median(r[m & (np.abs(ang - v) < 4)]) if (m & (np.abs(ang - v) < 4)).sum() > 3 else np.nan for v in g])
    rs = np.interp(g, g[np.isfinite(rs)], rs[np.isfinite(rs)])
    s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(rs), np.radians(np.diff(g)) * (rs[1:] + rs[:-1]) / 2))])
    sa = np.interp(ang, g, s) - np.interp((a0 + a1) / 2, g, s)
    L = abs(np.interp(a0, g, s) - np.interp(a1, g, s))
    h = CR.RISCO_X
    fora = np.maximum(np.abs(sa) - (L / 2 - h), 0)
    return np.where(d[:, 2] > -30, np.hypot(p[:, 0], fora) - h, 99.0), sa, L


def cranio(F, versao):
    import cranio as CR
    r = osso(F, "cranio", .55)
    p, n = F["pos"], F["n"]
    cor, rug, alt = r["cor"], r["rug"], r["alt"]
    emi = np.zeros((len(p), 3), np.float32)
    P = ((p - CR.CENTRO) / CR.ESCALA).astype(np.float32)
    q = (p - CR.CENTRO).astype(np.float32)
    q[:, 0] = np.abs(q[:, 0])
    x, y, z = q.T
    # têmpora e base mais escuras, testa e maçã mais claras
    cor *= (1 - .16 * gauss(np.linalg.norm((q - [56, -30, -20]) / [1, 1.3, 1.2], axis=1), 24) - .16 * liso(-30, -75, z) * liso(-55, 0, y))[:, None]
    cor = mist(cor, C["quina"], .30 * gauss(np.linalg.norm((q - [46, -80, -60]) / [1.2, 1, .8], axis=1), 11) + .18 * gauss(np.linalg.norm((q - [28, -84, -4]) / [1.6, 1, .6], axis=1), 14))
    # suturas: linha escura fina com encardido em volta
    s = suturas(P)
    lg = 1.0 if versao == "cheia" else 1.9
    cor = mist(cor, C["cavidade"] * .8, .85 * gauss(s, lg))
    cor = mist(cor, C["fundo"], .42 * gauss(s, 5.0) * liso(.3, .6, r3(p, 22, 31)))
    # dentes: faixa mais clara, vãos escuros (relevo da alta), gengiva seca, linha da boca fechada
    zl = z / CR.ESCALA[2]
    fr = liso(-34, -48, y)
    faixa = liso(-91.5, -95.5, zl) * liso(-119, -115, zl) * fr
    fina, meio = F["rel"][:, 0], F["rel"][:, 1]
    cor = mist(cor, C["dente"] * (.90 + .16 * (r3(p, 9, 33, 1)[:, None] - .5)), .85 * faixa)
    cor = mist(cor, C["cavidade"] * .7, faixa * np.clip(liso(-.02, -.30, fina) + .5 * liso(.0, -.8, meio), 0, 1) * .85)
    cor = mist(cor, C["gengiva"], .60 * fr * (gauss(zl + 93.0, 2.2) + gauss(zl + 118.0, 2.2)))
    boca = gauss(zl + 104.9 + .5 * np.sin(p[:, 0] / 4.3), .95 if versao == "cheia" else 1.6) * liso(-36, -50, y)
    cor = mist(cor, C["cavidade"] * .28, .92 * boca)
    if versao == "leve":                                       # a malha leve tem a faixa lisa: vãos pintados
        t = np.arctan2(p[:, 0], -(p[:, 1] - CR.CENTRO[1] + 46)) * 33
        cor = mist(cor, C["cavidade"], .55 * faixa * liso(.80, .98, np.abs(np.cos(t / 7.6 * math.pi))))
    rug = rug * (1 - faixa) + (.50 + .25 * boca) * faixa
    # nariz e órbitas: afundam até a tinta preta
    nz = CR.nariz(q)
    cor = mist(cor, C["cavidade"] * .30, .94 * liso(-.5, -7.0, nz))
    q = (F["baixa"] - CR.CENTRO).astype(np.float32)               # na órbita vale a malha baixa: é o fundo que se vê
    q[:, 0] = np.abs(q[:, 0])
    x, y, z = q.T
    orb = CR.orbitas(q)
    prof = y - CR.ORBITA[1]
    den = liso(4.2, 1.6, orb) * liso(-4, 4, prof)
    preto = np.maximum(den * liso(0, 10, prof + 4 * (r3(p, 12, 35) - .5)), (orb < 6) * liso(12, 16, prof) * (np.hypot(x - 27, z + 37) < 17))
    cor = mist(cor, C["cavidade"] * .8, .7 * den)
    cor = mist(cor, C["tinta"] * .30, preto)
    rug = rug * (1 - preto) + .85 * preto
    # luz no fundo da órbita: Ø 16, 35% da força do risco, e um resto dela nas paredes
    eixo = (np.hypot(x - 26, z + 36.5) < 6) & (orb < 6) & (prof > 10)
    fd = float(np.median(prof[eixo])) if eixo.any() else 40.0
    dl = np.sqrt((x - 26) ** 2 + (z + 36.5) ** 2 + (prof - fd) ** 2)
    olho = preto * np.clip(1.15 * np.exp(-(dl / (7.0 if versao == "cheia" else 5.6)) ** 2.4) + .15 * np.exp(-dl / 9.0), 0, 1)
    emi += mist(C["luz_beira"], C["luz"], liso(.1, .6, olho)) * (.35 * olho)[:, None]
    cor = mist(cor, C["tinta_verde"] * .8, .8 * olho)
    # --- o risco: pincelada acesa sobre tinta preta
    d, sa, L = risco_sdf(p, CR)
    lado = np.sign(p[:, 0])
    w1 = 3.4 * (r3(np.c_[sa, lado * 40, 0 * sa], 26, 41, 2) - .5) + 1.7 * (r3(np.c_[sa, lado * 40, 0 * sa], 7, 42, 2) - .5)
    w2 = 3.0 * (r3(np.c_[sa, lado * 40 + 99, 0 * sa], 19, 43, 2) - .5) + 2.2 * (r3(np.c_[sa, lado * 40, 0 * sa], 5, 44, 2) - .5)
    fio = r3(np.c_[p[:, 0] * 11, sa * .55, 0 * sa], 24, 45, 2)                     # cerdas do pincel, ao longo do traço
    fim = liso(L / 2 - 46, L / 2 + 2, -sa * np.sign(sa[np.argmax(p[:, 1])]) * -1)  # 1 na nuca, onde a tinta acabou
    ace = d + w1 + 5.0 * fim * liso(.45, .85, fio)
    pre = d - CR.RISCO_TINTA + w2 + 6.0 * fim * liso(.5, .9, fio)
    bz = 1.0 if versao == "cheia" else 1.6
    tinta = liso(bz * .5, -bz * .5, pre) * (y < 200)
    cor = mist(cor, C["tinta"] * (.8 + .5 * fio[:, None]), .96 * tinta)
    rug = rug * (1 - tinta) + (.55 + .15 * fio) * tinta
    luz = liso(bz * .5, -bz * .5, ace) * tinta
    beira = liso(-.5, -6.0, ace)
    tom = mist(C["luz_beira"], C["luz"], beira * (.72 + .28 * fio)) * (.80 + .20 * liso(.2, .6, fio))[:, None]
    emi = emi * (1 - luz[:, None]) + tom * luz[:, None]
    cor = mist(cor, C["tinta_verde"], luz)
    rug = rug * (1 - luz) + .62 * luz
    alt = alt - .5 * gauss(s, 1.0) * (1 - tinta) + .35 * tinta * (fio - .5) + .25 * tinta
    r.update(cor=cor, rug=rug, alt=alt, emi=emi, risco=luz)
    return r


def linha(F):
    p = F["pos"]
    fino, meio, _ = F["rel"].T
    k = liso(np.percentile(meio, 12), np.percentile(meio, 85), meio)
    cor = mist(C["tinta"] * .45, C["tinta_brilho"] * 1.25, k * (.7 + .6 * (r3(p, 9, 51) - .5)))
    cor *= (.55 + .45 * F["perto"])[:, None]
    return dict(cor=cor, rug=.72 - .20 * k, met=0 * k, alt=0 * k)


def linha_pintada(F, r, O):
    """Leve: as 14 voltas são pintadas direto no rádio e na ulna do antebraço esquerdo."""
    p = F["pos"]
    x0 = O.J["cotovelo"][0] + 70
    t = p[:, 0] - x0
    m = liso(-2, 0, t) * liso(96, 94, t)
    v = .5 + .5 * np.cos(2 * math.pi * t / 13.4)               # uma volta sim, outra não: 6,7 mm não cabem em 512 px
    cor = mist(C["tinta"] * .5, C["tinta_brilho"] * 1.3, v)
    r["cor"] = mist(r["cor"], cor, m)
    r["rug"] = r["rug"] * (1 - m) + (.70 - .15 * v) * m
    r["alt"] = r["alt"] * (1 - m) + .8 * v * m
    return r


# ==========================================================================
# Linho
# ==========================================================================
def linho(F, versao):
    import linho as LN
    from campo import curva, quadro
    from scipy.spatial import cKDTree
    p, n = F["pos"], F["n"]
    N = len(p)
    fino, meio, largo = F["rel"].T
    a, w, L, onde = np.zeros(N), np.zeros(N), np.ones(N), np.full(N, -1)      # ao longo, na largura (-1..1), comprimento, ponta
    melhor = np.full(N, 1e9)
    for k in (0, 1):
        c = curva(LN._trilha(k), 2.2)
        ac = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
        _, _, bb = quadro(c, (0, -1, .001))
        lg = np.interp(ac / ac[-1], [0, .10, .30, .62, 1], [12, 13, 16, 26, LN.LARG])
        # a ilha certa é a mais perto na largura
        d, i = cKDTree(c).query(p)
        u = ((p - c[i]) * bb[i]).sum(1) / lg[i]
        nota = np.abs(u) + d / 60
        m = (p[:, 2] < 1326) & (nota < melhor)
        a[m], w[m], L[m], onde[m], melhor[m] = ac[i][m], u[m], ac[-1], k, nota[m]
    pt = onde >= 0
    th = np.degrees(np.arctan2(p[:, 0], -p[:, 1]))
    fa, fw = np.where(pt, a, th * 1.5), np.where(pt, w * 30, p[:, 2])
    uv = np.c_[fa, fw, onde * 50]
    # --- tom: fio grosso nos dois sentidos, desbotado em cima da dobra, encardido no fundo
    urd = r3(uv * [1 / 9, 1, 1], 3.2, 61, 2)
    tra = r3(uv * [1, 1 / 9, 1], 3.2, 62, 2)
    larga = r3(p, 60, 63, 3)
    cor = np.broadcast_to(C["linho"], (N, 3)) * (1 + .34 * (.5 * urd + .5 * tra - .5) + .26 * (larga - .5))[:, None]
    cor = mist(cor, C["borda"] * 1.12, .60 * liso(.35, 1.5, meio) + .35 * liso(2.5, 6.0, largo))
    cor = mist(cor, C["dobra"], .85 * liso(.0, -1.0, meio))
    cor = mist(cor, C["linho_breu"], .80 * liso(-.5, -2.4, meio) + .45 * liso(-1.0, -4.5, largo))
    # --- bainha: faixa dobrada mais clara, sombra na costura, pesponto claro
    aw = np.abs(w)
    lb = 1.6 if versao == "cheia" else 2.4
    dbeira, dbarra = np.where(pt, (1 - aw) * 31, 99), np.where(pt, L - a, 99)
    dmin = np.minimum(dbeira, dbarra - 6)
    lado = pt & (a / L > .22)
    cor = mist(cor, C["borda"], .55 * lado * liso(7, 5.5, dmin))
    cor = mist(cor, C["linho_breu"], .60 * lado * gauss(dmin - 7.4, lb * .6))
    ao_longo = np.where(dbeira < dbarra - 6, a, w * 33)
    trac = liso(-.25, .05, np.sin(ao_longo / 9.0 * 2 * math.pi))
    cor = mist(cor, lin("#A29A86"), .62 * lado * trac * gauss(dmin - 4.2, lb * .5))
    # --- ponta desfiada nos últimos 10
    fr = pt * liso(12, 8, dbarra)
    fios = r3(np.c_[w * 33, onde * 50, 0 * w], 2.6, 65, 1)
    cor = mist(cor, mist(C["linho_breu"], C["borda"], liso(.35, .65, fios)), .85 * fr)
    # --- nó: vincos; volta: anel escuro entre o crânio e a capa
    volta = ~pt
    dentro = liso(70, 58, np.hypot(p[:, 0], p[:, 1] + 6)) + liso(.15, .75, n[:, 2]) * .35
    cor *= (1 - volta * .42 * np.clip(dentro, 0, 1) - volta * .20)[:, None]
    cor *= (1 - .55 * (1 - F["longe"]) * np.where(pt, .55, 1) - .38 * (1 - F["perto"]))[:, None]
    alt = .16 * urd + .16 * tra + .25 * lado * liso(8, 6, dmin) - .35 * lado * trac * gauss(dmin - 4.2, .9) + .3 * fr * fios
    return dict(cor=cor, rug=.95 - .05 * liso(.3, 1.5, meio), met=np.zeros(N), alt=alt)


def gola(F):
    p = F["pos"]
    fino, meio, largo = F["rel"].T
    k = liso(-.5, 1.6, meio)
    tl = r3(p * [1, 1, 3.5], 7, 71, 2)
    cor = mist(C["breu"], C["amarracao"] * 1.1, k) * (1 + .5 * (tl - .5))[:, None]
    cor = mist(cor, C["palha"], .35 * liso(.62, .8, tl) * k)
    cor *= (.45 + .55 * F["gola"])[:, None]
    return dict(cor=cor, rug=.90 - .08 * k, met=0 * k, alt=.4 * (tl - .5))


# ==========================================================================
# Roçadoura
# ==========================================================================
def rocadoura(F, arma, versao):
    import props
    from scipy.spatial import cKDTree
    Z = props.ZONAS
    p, zona = F["pos"], F["zona"]
    N = len(p)
    l = (np.c_[p / 1000, np.ones(N)] @ arma.T)[:, :3] * 1000
    s, u, x = l[:, 2] + props.ORIGEM_S, -l[:, 1], l[:, 0]
    cor, rug, met, alt = np.zeros((N, 3), np.float32), np.zeros(N), np.zeros(N), np.zeros(N)
    # --- madeira --------------------------------------------------------------
    m = np.isin(zona, (Z["cabo"], Z["cabo_ponta"])) | ((zona == Z["escondido"]) & (s < props.ENC0 + 60))
    if m.any():
        S, U, X = s[m], u[m] - np.array([props._flecha(v) for v in s[m]]), x[m]
        fi = np.arctan2(X, U) * 17.0
        # anéis: distância a um miolo torto, esticada ao longo do cabo
        nos = [(190, math.radians(60)), (615, math.radians(200 if versao == "cheia" else 180))]
        desv = np.zeros(len(S))
        dn = np.full(len(S), 99.0)
        for sn, an in nos:
            da = (np.arctan2(X, U) - an + math.pi) % (2 * math.pi) - math.pi
            dd = np.hypot((S - sn) / 2.2, da * 17)
            dn = np.minimum(dn, dd)
            desv += 9 * gauss(S - sn, 34) * np.sign(da + 1e-6) * gauss(da * 17, 12)
        cyl = np.c_[np.cos(fi / 17) * 17 + 0 * S, np.sin(fi / 17) * 17, S / 14.0]
        cyl2 = np.c_[np.cos((fi + desv) / 17) * 17, np.sin((fi + desv) / 17) * 17, S / 16.0]
        v1, v2, larg = r3(cyl2, 5.0, 81, 3), r3(cyl2, 11.0, 82, 2), r3(np.c_[cyl[:, :2], S / 5], 40, 83, 3)
        c = np.broadcast_to(C["madeira"], (len(S), 3)).copy()
        c = mist(c, C["seca"], .50 * liso(.50, .66, larg))
        c = mist(c, C["veio"], .88 * liso(.50, .68, v1))
        c = mist(c, C["veio"] * .75, .70 * liso(.56, .70, v2))
        racha = liso(.80, .90, v1) * liso(.4, .6, r3(np.c_[cyl[:, :2] * 0, S], 120, 84, 1))
        c = mist(c, C["breu_madeira"], .8 * racha)
        # pega: polida de 250 a 1200, com mais brilho onde as mãos param
        pg = liso(225, 300, S + 40 * (larg - .5)) * liso(1215, 1180, S)
        mais = np.maximum(gauss(S - 1095, 95), .8 * gauss(S - 400, 90)) * pg
        c = mist(c, C["pega"] * (1.08 - .42 * liso(.50, .70, v1))[:, None], .42 * pg + .25 * mais)
        c *= (1 - .34 * gauss(S - 240, 26) * (.5 + larg))[:, None]                  # gordura que junta na beira da pega
        c = mist(c, C["breu_madeira"], .75 * liso(5.5, 3.0, dn) + .55 * gauss(dn - 9, 2.0))   # nós
        te = liso(70, 34, S + 40 * (r3(cyl, 14, 86) - .5))
        c = mist(c, C["terra"] * .75, .72 * te)
        c = mist(c, C["seca"] * 1.1, .7 * (zona[m] == Z["cabo_ponta"]) * liso(.35, .6, v2))
        c *= (1 - .55 * liso(1150, 1192, S) * liso(1300, 1190, S))[:, None]           # encardido junto do ferro
        cor[m] = c * .86
        rug[m] = np.clip(.82 - .27 * pg - .05 * mais + .08 * liso(.6, .8, v1) + .10 * te, .45, .95)
        alt[m] = .35 * (1 - liso(.52, .74, v1)) * (1 - .55 * pg) - .8 * racha + .3 * liso(6, 3, dn)
    # --- ferro ---------------------------------------------------------------------
    f = ~m
    S, U, X, zf = s[f], u[f], x[f], zona[f]
    q = np.c_[X * 3, U, S]
    pf = p[f]
    dist = lambda z: cKDTree(pf[zf == Z[z]]).query(pf, workers=2)[0] if (zf == Z[z]).any() else np.full(len(pf), 99.0)  # noqa: E731
    dfio, dcos = dist("fio"), dist("costas")
    lam = S > props.ENC1 + 2
    m1, m2, m3 = r3(q, 46, 91, 3), r3(q, 17, 92, 3), r3(q, 6, 93, 2)
    # Metal de verdade (0,95 a 1): a cor quase não varia; quem desenha a peça é o reflexo, pela rugosidade e pelo relevo.
    d1, d2, vl = T.voronoi3((q * [0, 1, .8] / 1000).astype(np.float32), .019, 94)   # marcas de martelo, do tamanho de ~20 mm
    d1, d2 = d1 * 19, d2 * 19
    borda_m = liso(3.2, .4, d2 - d1)                                                # crista entre duas marcas
    c = C["ferro_vivo"] * (.94 + .10 * (vl - .5) + .10 * (m1 - .5) + .15 * liso(6, .4, d2 - d1) - .10 * liso(6, 1, d1))[:, None]
    r = .35 + .07 * (vl - .5) + .07 * (m1 - .5) - .06 * borda_m
    mt = np.full(len(S), 1.0)
    # riscos da pedra de amolar: perpendiculares ao fio, só perto dele
    curva_ = np.arctan2(np.maximum(S - 1538, 0), np.maximum(U + 58, 5)) if lam.any() else 0 * S
    ang = np.where(S > 1538, curva_ * 95, S - 1538)
    ris = r3(np.c_[ang, U * .12 + 0 * S, np.sign(X) * 40], 4.2, 95, 2)
    amol = lam * liso(16, 12, dfio + 5 * (m2 - .5))
    c = mist(c, C["fio_vivo"], .85 * amol)
    r = r * (1 - amol) + (.235 + .10 * (ris - .5)) * amol
    fio = lam * (zf == Z["fio"])
    c = mist(c, C["fio_vivo"] * 1.04, .95 * fio)
    r = r * (1 - fio) + (.18 + .06 * (ris - .5)) * fio
    # costas, gancho e quinas: polidas de bater
    cost = lam * liso(5.0, .5, dcos + 2 * (m3 - .5))
    c = mist(c, C["fio_vivo"], .55 * cost)
    r = r * (1 - cost) + (.25 + .05 * (m3 - .5)) * cost
    # carepa preta: cobre o encaixe e sobe um pouco pela lâmina em línguas de borda seca
    borda = 1326 + 34 * (m1 - .5) * 2 + 26 * (m2 - .5) * 2 + 18 * liso(10, 60, dfio)
    car = liso(borda + 4, borda - 3, S)
    quina = np.maximum(liso(.16, .42, F["rel"][f][:, 1]), np.maximum(liso(5, .5, np.abs(S - props.ENC0 - 1)), liso(6, 1, np.abs(S - props.ENC1))))
    gasto = ~lam * np.clip(quina * liso(.25, .5, m2 * .5 + m3 * .5) + .85 * liso(.74, .82, m2 * .55 + m3 * .45), 0, 1)     # metal vivo nas quinas e batidas
    car = np.clip(car * (1 - gasto), 0, 1)
    c = mist(c, mist(C["carepa"], C["encaixe"] * 1.35, m3 * .6 + .4 * vl), car)
    r = r * (1 - .7 * gasto) + .30 * .7 * gasto
    r = r * (1 - car) + (.78 + .10 * (m3 - .5)) * car
    mt = mt * (1 - car)
    # ferrugem mínima: emenda, cravo e a junta com a madeira
    demenda, dcravo = dist("emenda"), dist("cravo")
    cravo = zf == Z["cravo"]
    fe = np.clip(liso(7, 1.5, demenda + 5 * (m3 - .5)) + liso(7, 3.5, dcravo) + .5 * liso(9, 2, np.abs(S - 1190)), 0, 1) * liso(.35, .65, m2 * .5 + m3 * .5) * ~cravo
    c = mist(c, C["ferrugem"] * .75, .65 * fe)
    r, mt = r * (1 - fe) + .9 * fe, mt * (1 - fe)
    esc = (zf == Z["emenda"]) | (zf == Z["escondido"])
    c = mist(c, C["carepa"] * .35, .9 * esc)
    mt[esc] = 0
    c[cravo], r[cravo], mt[cravo] = C["ferro_vivo"], .30, 1.0
    c *= (1 - .45 * (1 - F["arma"][f]))[:, None]
    cor[f], rug[f], met[f] = c, np.clip(r, .15, .95), mt
    # relevo: seção abaulada (o brilho anda pela face plana), marca de martelo côncava, faixa amolada caindo para o fio
    v = dfio / np.maximum(dfio + dcos, 1e-3)
    larg = np.minimum(dfio + dcos, 60)
    abaul = .42 * larg * v * (1 - v)                                                # ~20 graus na beirada
    golpe = .011 * np.minimum(d1, 11) ** 2 + 2.6 * (r3(q, 80, 97, 2) - .5)          # ~12 graus na crista, mais uma ondulação larga
    arco = -.0010 * (S - 1440) ** 2                                                 # curva ao comprido: ~12 graus na base e na ponta
    desce = -.15 * 3 * np.logaddexp(0, (13 - dfio) / 3)                             # mais 8 graus, com passagem de ~6 mm
    corpo = lam * (1 - car)
    alt[f] = (lam * (arco + abaul + desce) + corpo * golpe * liso(9, 17, dfio) * liso(0, 6, dcos) + .30 * car * (m3 - .3) + .10 * ~lam * (m3 - .5) - .05 * amol * ris)
    return dict(cor=cor, rug=rug, met=met, alt=alt)


# ==========================================================================
# Junco: tiras em 2D
# ==========================================================================
def _ruido1(x, passo, s, oit=2):
    out, a, t = 0, 1.0, 0
    for o in range(oit):
        g = RG(s * 7 + o).uniform(0, 1, 4096)
        out = out + a * np.interp(x / (passo / 2 ** o) + 50, np.arange(4096), g)
        t += a
        a *= .5
    return np.clip((out / t - .5) * 1.5 + .5, 0, 1)


def talos(larg, s0, s1, semente, camadas=((24, 0.0), (16, .7), (9, 1.3)), sx=9.0, sy=4.0, nos=True, amarra=(), tons=None, ponta=None):
    """Talos lado a lado em três camadas. Devolve altura (mm), cor linear e mapa de crista; linhas = s, colunas = largura."""
    rg = RG(semente)
    X, S = (np.arange(int(larg * sx)) + .5) / sx, s0 + (np.arange(int((s1 - s0) * sy)) + .5) / sy
    H = np.full((len(S), len(X)), -2.2, np.float32)
    A = np.broadcast_to(C["vale"] * .75, (*H.shape, 3)).copy()
    K = np.zeros_like(H)
    tons = tons or (("junco", 6), ("crista", 5), ("palha", 3), ("ocre", 2.2), ("oliva", 2), ("murcho", 3))
    nomes, pesos = [t[0] for t in tons], np.array([t[1] for t in tons], float)
    ant = None
    for camada, (n, base) in enumerate(camadas):
        ordem = np.arange(n)
        for i in ordem:
            c0 = (i + rg.uniform(.15, .85)) / n * larg
            r = rg.uniform(1.4, 2.2) if rg.random() < .8 else rg.uniform(2.2, 2.6)
            cx = c0 + 2.6 * (_ruido1(S, 95, int(rg.integers(1e6)), 2) - .5) * (1 + .6 * camada) + rg.uniform(-.018, .018) * (S - s0)
            al = base + rg.uniform(-.3, .3) + 1.1 * (_ruido1(S, 70, int(rg.integers(1e6)), 1) - .5)
            for t in amarra:
                al = al - 1.0 * gauss(S - t, 12)
            no, ani = np.zeros(len(S)), np.zeros(len(S))
            if nos:
                for z in np.arange(s0 + rg.uniform(0, 260), s1, rg.uniform(170, 300)):      # junco tem poucos nós; bambu, muitos
                    no += gauss(S - z, .9) * rg.uniform(.35, .8)
                    ani += gauss(S - z - 3.0, 2.0) * .4
            pw = pesos * (np.array([1, .9, .6, 1, 1, 1.6]) if camada == 0 and len(pesos) == 6 else 1)
            k = rg.choice(len(nomes), p=pw / pw.sum())
            while nomes[k] == ant:                             # vizinho nunca do mesmo tom
                k = rg.choice(len(nomes), p=pw / pw.sum())
            ant = nomes[k]
            tom = mist(C["junco"], C[nomes[k]], .72) * rg.uniform(.92, 1.09)
            seco = _ruido1(S, 46, int(rg.integers(1e6)), 3)
            corre = tom[None] * (1 + .34 * (seco - .5))[:, None]
            corre = mist(corre, C["murcho"] * .8, .5 * liso(.72, .85, _ruido1(S, 30, int(rg.integers(1e6)), 2)))
            corre = mist(corre, C["breu"] * 1.6, np.clip(.70 * no, 0, 1))
            corre = mist(corre, C["corte"], np.clip(.40 * ani, 0, 1))
            fim, ini = s1 + 9, s0 - 9
            if camada == 2 and rg.random() < .45:              # talo quebrado: acaba no meio, com a ponta clara
                fim = rg.uniform(s0 + .35 * (s1 - s0), s1 - 25)
                if any(abs(fim - t) < 22 for t in amarra):
                    fim = s1 + 9
            j0, j1 = max(int((cx.min() - 1.8 * r) * sx), 0), min(int((cx.max() + 1.8 * r) * sx) + 1, len(X))
            if j1 <= j0:
                continue
            f = (slice(None), slice(j0, j1))                   # só as colunas que este talo toca
            Hf, Kf, Af = H[f], K[f], A[f].copy()
            if ponta is not None and fim > s1:                 # na beirada cada talo acaba no seu lugar
                fim = ponta - (0 if rg.random() < .5 else rg.uniform(2, 15))
            d = (X[None, j0:j1] - cx[:, None]) / (r * (1 + .06 * no))[:, None]
            dentro = (np.abs(d) < 1) & (S[:, None] < fim + .6 * d) & (S[:, None] > ini)
            h = al[:, None] + r * np.sqrt(np.clip(1 - d ** 2, 0, 1)) + .14 * no[:, None]
            g = dentro & (h > Hf)
            crista = np.clip(1 - d ** 2, 0, 1) ** .55
            fibra = 1 + .14 * np.sin(d * 7 + i) * crista
            cc = corre[:, None] * ((.52 + .54 * crista) * fibra)[..., None]
            if fim < s1:
                cc = mist(cc, np.broadcast_to(C["corte"], cc.shape), .85 * liso(fim - 4.5, fim - 2.5, S)[:, None] * np.ones_like(d))
                sm = liso(fim + 7, fim, S)[:, None] * (np.abs(d) < 1.1) * (S[:, None] >= fim)
                Af *= (1 - .55 * sm)[..., None]
            # sombra do talo de cima no de baixo
            sb = liso(1.55, 1.0, np.abs(d)) * (S[:, None] < fim) * (h + .3 > Hf) * ~dentro
            Af *= (1 - .34 * sb)[..., None]
            H[f] = np.where(g, h, Hf)
            K[f] = np.where(g, crista, Kf * (1 - .4 * sb))
            A[f] = np.where(g[..., None], cc, Af)
    return X, S, H, A, K


def corda2d(larg_mm, alt_mm, voltas, sx, sy, fios=3):
    """Junco torcido em 3 fios (altura e cor). Colunas = comprimento; linhas = largura."""
    a = (np.arange(int(larg_mm * sx)) + .5) / sx / larg_mm * voltas
    w = ((np.arange(int(alt_mm * sy)) + .5) / sy - alt_mm / 2) / (alt_mm / 2)
    H = np.full((len(w), len(a)), -.4)
    A = np.broadcast_to(C["breu"], (*H.shape, 3)).copy()
    K = np.zeros_like(H)
    rg = RG(5)
    for j in range(fios):
        f = 2 * math.pi * (a + j / fios)
        d = (w[:, None] - .44 * np.sin(f)[None]) / .56
        g = (.5 + .5 * np.cos(f))[None] * .5 + .55 * np.sqrt(np.clip(1 - d ** 2, 0, 1))
        m = (np.abs(d) < 1) & (g > H)
        fib = .5 + .5 * np.cos((d * 3.2 + a[None] * 2.5 + j) * math.pi)
        k = np.clip(1 - d ** 2, 0, 1) ** .6
        tom = 1 + .30 * np.interp(a, np.linspace(0, voltas, voltas * 2 + 1), rg.uniform(-1, 1, voltas * 2 + 1))
        tom[:] = np.where(True, tom, tom)
        cc = mist(C["amarracao"], C["palha"] * .85, .45 * fib * k) * ((.28 + .85 * k) * (.72 + .36 * fib) * tom[None])[..., None]
        H = np.where(m, g + .06 * fib, H)
        A = np.where(m[..., None], cc, A)
        K = np.where(m, k, K)
    return H * 5.0, A, K


# as três tiras de cada camada têm personalidade: média, clara de palha, escura e molhada
TONS = (dict(junco=6, crista=5, palha=2, ocre=1.6, oliva=2.4, murcho=1.8), dict(junco=4, crista=6, palha=4.5, ocre=2.2, oliva=1, murcho=1.2), dict(junco=6, crista=2.5, palha=1.2, ocre=2.8, oliva=2.6, murcho=3.2))
GANHO = (1.0, 1.16, .84)


def tira(cam, k, versao, amarra, s_ponta, desenha_corda=True):
    """Uma tira de feixe. Devolve mapas (linhas = s crescente, colunas = v): cor, rug, H (mm), oc."""
    s0, s1 = (0.0, 345.0) if cam == "cima" else (200.0, 465.0)
    L = 66.0
    ties = [t for t in amarra if s0 < t < s1]
    X, S, H, A, K = talos(L, s0, s1, 300 + k + 10 * (cam == "baixo"), amarra=ties, tons=tuple(TONS[k].items()), ponta=s_ponta)
    v = X / L
    coroa = 1 - np.abs(2 * v - 1) ** 2.3
    vale = np.clip(coroa * 1.18, 0, 1)
    A = mist(A.mean(-1, keepdims=True) * lin("#928C78") / lin("#928C78").mean(), A, .74) * GANHO[k]      # mais cera e chuva, menos palha nova
    # --- crista do feixe clara, vale escuro (já nasce na cor)
    alto_ = .38 * liso(150, 70, S)[:, None] if cam == "cima" else 0          # no alto os feixes se apertam: vale mais raso, senão lê como tábua
    A = A * ((.13 + alto_) + (.87 - alto_) * vale[None] ** 1.15)[..., None]
    # grupos de 2 a 3 talos com tom próprio: ainda se separam onde a tira está espremida ou longe
    gr = _ruido1(X + 2.5 * (_ruido1(X, 30, 65 + k) - .5), 6.5, 60 + k + 7 * (cam == "baixo"), 2)
    A = A * (.74 + .40 * gr)[None, :, None]
    A = mist(A, A * lin("#E8E0C6") / lin("#C8C8C8").mean(), (.35 * liso(.75, 1.0, coroa))[None, :] * np.ones_like(H))
    # --- descorado de sol no ombro; estufa clara entre as amarrações; escuro ao entrar nelas
    onda = (6 * (_ruido1(X, 5, 40 + k) - .5) + 9 * (_ruido1(X, 17, 50 + k) - .5))[None]
    Sg = S[:, None] + onda
    if cam == "cima":
        A = A * (1 + .08 * liso(45, 90, Sg) * liso(210, 150, Sg))[..., None]
        A = A * (1 - .55 * liso(34, 6, Sg))[..., None]                       # some debaixo do linho
    aper = sum(gauss(Sg - t, 15) for t in ties)
    A = A * (1 - .50 * np.clip(aper, 0, 1))[..., None]
    # --- sombra pintada sob a camada de cima
    if cam == "baixo":
        A = A * (1 - .66 * liso(368, 322, Sg + 1.2 * onda))[..., None]
    # --- beirada: um pouco mais escura, talos se abrem, ponta cortada clara
    pt = s_ponta
    A = A * (1 - .16 * liso(pt - 34, pt - 14, Sg))[..., None]
    abre = liso(pt - 62, pt - 4, S)[:, None] * liso(.55, .18, K)
    A = mist(A, C["breu"], .75 * abre)
    H = H - 1.2 * abre
    rug = .90 - .15 * liso(.55, .95, K) * vale[None] + .04 * np.clip(aper, 0, 1)
    oc = np.clip(.45 + .55 * liso(-2.0, 2.4, H), 0, 1) * (.45 + .55 * vale)[None]
    if cam == "baixo":
        oc = oc * (1 - .45 * liso(360, 318, Sg))
    # --- a corda pintada: na cheia fica debaixo da corda de malha; na leve é ela que aparece
    if desenha_corda:
        for t in ties:
            hh, cc, kk = corda2d(L, 15.0, 3, 9.0, 4.0)
            i = int((t - 7.5 - s0) * 4)
            sel = slice(i, i + hh.shape[0])
            j = np.arange(H.shape[1]) % hh.shape[1]
            b = (hh[:, j] > .2)
            vv = (.35 + .65 * vale)[None, :, None]
            A[sel] = np.where(b[..., None], cc[:, j] * 1.05 * vv, A[sel] * .45)
            H[sel] = np.where(b, hh[:, j] + 2.2, H[sel])
            K[sel] = np.where(b, kk[:, j], K[sel])
            rug[sel] = np.where(b, .88, rug[sel])
            sob = (liso(t + 21, t + 7.5, S) * (S > t + 7.5))[:, None]          # sombra da corda embaixo dela
            A = A * (1 - .48 * sob)[..., None]
    return dict(cor=A, rug=rug, H=H, oc=oc, mm=(L, s1 - s0))


def avesso():
    X, S, H, A, K = talos(66.0, 0, 200, 77, camadas=((15, 0.0), (11, .7)), nos=False)
    v = X / 66
    b = (.45 + .55 * np.clip((1 - np.abs(2 * v - 1) ** 2.3) * 1.6, 0, 1))[None]
    esc = mist(1.0, .55, liso(140, 20, S))[:, None]                             # mais fundo perto da gola
    return dict(cor=A / C["junco"].mean() * C["dentro"] * (b * esc * .95)[..., None], rug=np.full(H.shape, .93), H=H * .7, oc=.55 * b * np.ones_like(H), mm=(66.0, 200.0))


def corte():
    """Paredes do feixe. v (0..1): 0,9 a 1 = face da ponta (talos cortados em pé: miolo claro, furo escuro)."""
    n, m = 400, 700
    u, v = (np.arange(n) + .5) / n, (np.arange(m) + .5) / m
    A = np.broadcast_to(C["murcho"], (m, n, 3)).copy()
    A = A * (.55 + .7 * _ruido1(v * 400, 9, 3, 2))[:, None, None]                 # camadas de talos deitados
    H = np.zeros((m, n))
    t = v > .905
    rg = RG(8)
    U, V = np.meshgrid(u, v[t])
    c = np.broadcast_to(C["breu"] * 1.6, (*U.shape, 3)).copy()
    for _ in range(90):
        cx, cy, r = rg.uniform(.14, .95), rg.uniform(.915, 1.0), rg.uniform(.030, .052)
        d = np.hypot((U - cx), (V - cy) * .5 * m / n * 2.0) / r
        tom = C["corte"] * rg.uniform(.75, 1.1)
        c = np.where((d < 1)[..., None], tom * (1 - .55 * liso(.45, .2, d))[..., None], c)
    A[t] = c * .80
    A[(v > .08) & (v < .22)] *= .35
    return dict(cor=A, rug=np.full((m, n), .90), H=H, oc=np.full((m, n), .8), mm=(12.0, 40.0))
