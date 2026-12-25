"""Gadanha de feno (design-armas-novas.md, secção 1): arma nova, uma malha para os seis níveis.

  python3 kits/gadanha.py --base <base.blend> --campos <pasta>          kits/glb/arma_gadanha_t1.glb, pintada
  python3 kits/gadanha.py --leve --campos <pasta> --receitas <pasta>    kits/glb_leve/arma_gadanha_t1.glb e niveis/arma_gadanha_*

Mesmo contrato do arma.py e do arma_b.py: metros no referencial da pega, +Z = ponta; "sino" vai no osso `sec_campainha_1`, o resto na mão.
Desenho em mm: z a partir da ponteira, -y = frente, +x = lado do corpo; a lâmina fica no plano (u, z) do báculo, a 55 graus da frente
para a esquerda dele, que é para onde a `scythe_spin` a leva deitada. **A corda da lâmina sai a 115 graus do cabo e tem 0,89 m**: é o que
passou na prova com a lâmina de caixa (animacao.md); o design dizia 100.
"""
import argparse
import contextlib
import json
import math
import pathlib
import sys
import types

AQUI = pathlib.Path(__file__).resolve().parent
for _p in (AQUI, AQUI.parent, AQUI.parents[2] / "estudio"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np  # noqa: E402

import cajado as CJ  # noqa: E402

NOME = "arma_gadanha_t1"
_m, _marca = CJ._m, CJ._marca
LAMINA, NERVO, ARGOLA, CUNHA = 90, 91, 92, 93                               # códigos da pintura (caj_v)
TOPO = 2130.0
EIXO = ((0, 0, 0, 43),) + CJ.EIXO_HASTE + ((1850, 0, 0, 38.5), (2010, 0, 0, 37.5), (2130, 0, 0, 36))
# ---- a lâmina, na corda dela: t ao longo (0 a 1), h de flecha (mm)
ANGULO, CORDA, ORIGEM = 25.0, 890.0, (0.0, 2094.0)
FLECHA = ((.085, 41), (.16, 68), (.28, 93), (.42, 105), (.56, 101), (.70, 82), (.83, 53), (.93, 24), (1.0, 0))
ESPIGAO = ((23.0, 2012.0), (23.0, 2050.0), (23.5, 2085.0), (27.0, 2112.0), (39.0, 2138.0))
LARGURA = ((0, 100), (40, 106), (240, 98), (480, 80), (660, 58), (780, 38), (850, 20), (892, 5))        # por mm depois da barba
DENTES = ((214.0, 3.6), (438.0, 4.4), (607.0, 3.4))
GUME_FOSCO = .38                                                            # o gume só é metal em parte: acha a luz mesmo sem nada para refletir
FIO = 25.0                                                                  # largura do gume amolado, para se ler a 64 px


def linha(passo=1.0):
    """Costas da lâmina, do pé do espigão à ponta: pontos (u, z), mm ao longo, tangente, e onde a chapa começa."""
    import volume as V
    a = math.radians(ANGULO)
    t, h = np.array(FLECHA).T
    p = np.stack([ORIGEM[0] + t * CORDA * math.cos(a) - h * math.sin(a), ORIGEM[1] + t * CORDA * math.sin(a) + h * math.cos(a)], 1)
    c = V.curva(np.vstack([ESPIGAO, p]), passo)
    d = np.linalg.norm(np.diff(c, axis=0), axis=1)
    s = np.r_[0, np.cumsum(d)]
    g = np.gradient(c, s, axis=0)
    g /= np.linalg.norm(g, axis=1, keepdims=True)
    barba = s[np.argmin(np.linalg.norm(c - p[0], axis=1))] - 34.0
    return c, s, g, barba


def largura(x):
    """Largura da chapa a `x` mm da barba: nasce redonda no calcanhar, afina até à ponta, com três dentes rasos no fio."""
    a, b = np.array(LARGURA).T
    from scipy.interpolate import PchipInterpolator
    w = PchipInterpolator(a, b)(np.clip(x, 0, a[-1]))
    w = np.where(x < 34, w * np.sqrt(np.clip(1 - (1 - np.clip(x, 0, 34) / 34) ** 2.2, 0, 1)), w)
    for c, h in DENTES:
        w = w - h * np.clip(1 - np.where(x < c, (c - x) / 11.0, (x - c) / 7.0), 0, 1)
    return w


# ==========================================================================
# Malha
# ==========================================================================
def _loft(aneis):
    """Anéis (n, k, 3) em metros -> sólido fechado com tampas."""
    n, k = aneis.shape[:2]
    F = []
    for i in range(n - 1):
        for j in range(k):
            q = (j + 1) % k
            F += [(i * k + j, i * k + q, (i + 1) * k + q), (i * k + j, (i + 1) * k + q, (i + 1) * k + j)]
    for b, vira in ((0, True), ((n - 1) * k, False)):
        F += [((b, b + j, b + j + 1) if not vira else (b, b + j + 1, b + j)) for j in range(1, k - 1)]
    return aneis.reshape(-1, 3), np.array(F)


def _solido(nome, partes, mat, vivo=34):
    import comum as C
    P = []
    for V_, F in partes:                                                    # faces para fora
        a, b, c = (V_[F[:, i]] - V_.mean(0) for i in range(3))
        P.append((V_, F if (np.cross(a, b) * c).sum() > 0 else F[:, ::-1]))
    return C.solido(nome, P, mat, vivo)


def _uz(p, lado):
    return np.array([_m(CJ._uz(u, z, v)) for (u, z), v in zip(p, lado)])


def _nervo(m):
    """O espigão chato que sobe junto do cabo, dobra e vira o nervo das costas: uma peça de forja só."""
    c, s, g, barba = linha()
    pare = s[-1]
    st = np.unique(np.r_[0, np.linspace(8, barba, 13), np.linspace(barba, pare - 70, 24)[1:], pare - 45, pare - 22, pare - 6, pare])
    aneis = []
    for x in st:
        i = int(np.argmin(abs(s - x)))
        k = np.clip((x - 78) / 50, 0, 1)                                     # de espigão (20 x 8) a nervo (12 x 8)
        alto = np.interp(x, [0, 78, 130, pare - 200, pare], [8, 8, 14, 11.5, 3.0])
        lado = np.interp(x, [0, 78, 130, pare - 200, pare], [9.5, 9.5, 5.4, 4.6, 1.5])
        n = np.array([g[i, 1], -g[i, 0]])                                   # para baixo das costas (para o fio)
        ch = .28
        perfil = [(0, -1 + ch), (0, 1 - ch), (ch * .8, 1), (1 - .35 * (1 - k) - .25 * k, 1), (1, .45 + .3 * (1 - k)), (1, -.45 - .3 * (1 - k)), (1 - .35 * (1 - k) - .25 * k, -1), (ch * .8, -1)]
        q = np.array([c[i] + n * (a * alto - (1 - k) * 4) for a, _ in perfil])
        aneis.append(_uz(q, [b * lado for _, b in perfil]))
    ob = _solido("nervo", [_loft(np.array(aneis))], m["ferro_velho"], 40)
    return _campos_da_lamina(ob, NERVO)


def _para_o_fio(s, g, barba, x, preso=95.0):
    """Para onde a chapa cresce a `x` mm da barba. No calcanhar o rumo é um só: a curva ali é apertada, e a 100 mm as estações cruzavam-se."""
    k = np.clip(np.asarray(x, float) / preso, 0, 1)
    v = barba + np.where(k < 1, preso * (.72 + .28 * k ** 3), x)
    q = np.stack([np.interp(v, s, g[:, 1]), -np.interp(v, s, g[:, 0])], -1)
    return q / np.linalg.norm(q, axis=-1, keepdims=True)


def _chapa(m):
    """A chapa: 3 de grosso, um pouco côncava, com o gume chanfrado nas duas faces."""
    c, s, g, barba = linha()
    pare = s[-1]
    x = np.unique(np.round(np.r_[0.8, 4, 10, 19, 32, np.linspace(48, pare - barba - 60, 24), pare - barba - np.array([44, 30, 17, 7, 0]),
                                 np.array([[d - 11, d, d + 7] for d, _ in DENTES]).ravel()], 1))
    x = x[np.r_[True, np.diff(x) > 2.4]]
    aneis = []
    for a in x:
        i = int(np.argmin(abs(s - barba - a)))
        n = _para_o_fio(s, g, barba, a)
        w = max(float(largura(a)), 4.5)
        f = min(FIO, .42 * w)
        y = np.array([min(5.0, .5 * w), .5 * w, w - f, w, w - .15, w - f, .5 * w, min(5.0, .5 * w)])
        calc = max(0.0, 1 - a / 40)                                          # o calcanhar é cego: o gume só nasce depois dele
        t = np.array([1.5, 1.5, 1.5, 1.3 * calc, -1.3 * calc, -1.5, -1.5, -1.5]) * min(1, .35 + w / 90)
        cava = 5.0 * np.sin(np.pi * np.clip(y / w, 0, 1)) * w / 100 * min(1, a / 130)   # prato: a luz corre pela face
        aneis.append(_uz(c[i] + n * y[:, None], t + cava))
    ob = _solido("lamina", [_loft(np.array(aneis))], m["ferro_velho"], 12)
    return _campos_da_lamina(ob, LAMINA)


def _campos_da_lamina(ob, codigo):
    """Por vértice: c = (mm desde a barba, mm abaixo das costas, largura ali) / 1000; l = (m ao longo, 0 a 1)."""
    from scipy.spatial import cKDTree
    c, s, g, barba = linha()
    p = CJ._coords(ob).astype(float) * 1000 + np.array([0, 0, CJ.PEGA_Z])
    a, b = CJ.U_XY / np.hypot(*CJ.U_XY)
    q = np.stack([p[:, 0] * a + p[:, 1] * b, p[:, 2]], 1)
    k = cKDTree(c).query(q)[1]
    if codigo == LAMINA:                                                    # no calcanhar, a estação é a que passa pelo ponto, não a mais perto
        perto = np.flatnonzero((s > barba) & (s < barba + 140))
        nn = _para_o_fio(s, g, barba, s[perto] - barba)
        dif = q[:, None] - c[perto][None]
        fora = np.abs(dif[..., 0] * -nn[None, :, 1] + dif[..., 1] * nn[None, :, 0])
        j = perto[fora.argmin(1)]
        k = np.where((k < barba + 100) | (j < perto[len(perto) * 2 // 3]), j, k)
    x = s[k] - barba
    y = ((q - c[k]) * (_para_o_fio(s, g, barba, x) if codigo == LAMINA else np.stack([g[k, 1], -g[k, 0]], 1))).sum(1)
    return _marca(ob, codigo, c=np.stack([x, y, largura(np.maximum(x, 0))], 1) / 1000, l=np.stack([s[k] / 1000, s[k] / s[-1]], 1))


def _cabo(m):
    """A haste torta da família sem talhos, seguida até 2130; a emenda não se vê porque é o mesmo mapa de raios."""
    import volume as V
    tr = CJ.Tronco(EIXO)
    zd = np.arange(1.0, TOPO + 1, 3.0)
    aneis, CJ.ANEIS = CJ.ANEIS, ()
    try:
        R = CJ.raio_haste(zd, tronco=tr, topo=TOPO)
    finally:
        CJ.ANEIS = aneis
    Z = zd[:, None]
    alto = V.liso(1980, 2010, Z)
    R = R * (1 - alto) + np.minimum(R, tr.d(Z) / 2 + .3) * alto                # debaixo da argola o cabo foi aparado
    R = R - 4.5 * V.liso(230, 60, Z)                                          # pé afinado: a bainha da saia passa a milímetros dele no `hit`
    R = R - 5.0 * V.liso(TOPO - 9, TOPO + 1, Z) ** 2                          # topo boleado
    R = R - (3.6 + 1.2 * np.sin(np.arange(R.shape[1])[None] * 2 * np.pi / R.shape[1] * 3)) * V.liso(13, 0, Z) ** 1.5       # ponta gasta pelo chão
    sob = V.liso(1059, 1064, Z) * V.liso(1251, 1246, Z)
    R = R * (1 - sob) + np.minimum(R, 16.0) * sob
    ob = CJ._casca("haste", tr, zd, R, 2500, m["madeira"], manter=lambda z: (z < 1072) | (z > 1238), angulo_vivo=36)
    _marca(ob, "haste", l=np.zeros((len(ob.data.vertices), 2)))
    n = 14
    a = np.arange(n) * 2 * math.pi / n
    r = R[-1].mean() + .4
    aneis = np.array([[_m((q * math.cos(k), q * math.sin(k), z)) for k in a] for q, z in ((r, TOPO - 1), (r * .82, TOPO + 2.2), (r * .35, TOPO + 3.2))])
    topo = _solido("topo", [_loft(aneis)], m["madeira"], 60)
    r = R[0].mean() + .3
    aneis = np.array([[_m((q * math.cos(k), q * math.sin(k), z)) for k in a] for q, z in ((r, 1.4), (r * .8, .2), (r * .3, 0))])
    pe = _solido("ponta", [_loft(aneis)], m["madeira"], 60)
    return [ob, _eixo(topo, (0, 0, TOPO - 40), (0, 0, TOPO + 4)), _marca(pe, "haste", l=np.zeros((len(pe.data.vertices), 2)))]


def _eixo(ob, a, b, codigo="raiz"):
    """Grava a peça como madeira que corre de `a` a `b` (mm)."""
    p = _m(np.linspace(a, b, 40))
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    c, l, _ = CJ._ao_da_linha(CJ._coords(ob).astype(float), p, s, s / s[-1])
    return _marca(ob, codigo, c=c, l=l)


def _manipulos(m):
    """Dois tocos torneados que atravessam o cabo; do outro lado sai a cunha que os aperta."""
    tr, obs = CJ.Tronco(EIXO), []
    d = np.array([-.57, -.82, 0]) / math.hypot(.57, .82)
    e, k = np.array([d[1], -d[0], 0]), np.array([0, 0, 1.0])
    for z, i in ((1010.0, 0), (510.0, 1)):
        o = np.array([float(tr.cx(z)), float(tr.cy(z)), z])
        n = 14
        a = np.arange(n) * 2 * math.pi / n
        perfil = ((10, 11.0), (24, 11.5), (27, 14.5), (32, 14.8), (37, 12.6), (62, 14.0), (88, 13.2), (100, 14.2), (108, 17.0), (117, 17.0), (123, 13.0), (125, 6.0))
        aneis = np.array([[_m(o + d * s + (e * math.cos(q) + k * math.sin(q)) * r + k * (.8 * math.sin(s / 25 + i))) for q in a] for s, r in perfil])
        ob = _solido("manipulo", [_loft(aneis)], m["madeira"], 46)
        obs.append(_eixo(ob, o, o + d * 125))
        q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        aneis = np.array([[_m(o - d * s + e * (x * w) + k * (y * h + 1.5)) for x, y in q] for s, w, h in ((8, 4.5, 9), (24, 4.5, 9.5), (28.5, 3.4, 8.0))])
        obs.append(_eixo(_solido("cunha", [_loft(aneis)], m["madeira"], 30), o, o - d * 30))
    return obs


def _ferragem(m):
    """Argola de bronze que aperta o espigão contra o cabo, cunha batida por cima e seis voltas de corda por baixo."""
    import comum as C
    a_, b_ = CJ.U_XY / np.hypot(*CJ.U_XY)
    U, W = np.array([a_, b_, 0]), np.array([-b_, a_, 0])
    n = 22
    t = np.arange(n) * 2 * math.pi / n

    def volta(folga, meio=2.0):
        """Contorno que abraça o cabo (r 18,6) e o espigão (até u 31)."""
        c, s = np.cos(t), np.sin(t)
        ex = 2 / 2.5
        return meio * U[None] * 2 + (np.sign(c) * np.abs(c) ** ex * (25.5 + folga))[:, None] * U + (np.sign(s) * np.abs(s) ** ex * (20.2 + folga))[:, None] * W
    perfil = ((-15.5, .2), (-17.0, 2.6), (-16.0, 4.6), (-11.0, 5.0), (-9.0, 3.4), (9.0, 3.2), (11.0, 4.8), (16.0, 4.4), (17.0, 2.4), (15.5, .2))
    aneis = np.array([_m(volta(f) + np.array([0, 0, 2070 + z])) for z, f in perfil])
    V_, F = _loft(aneis)
    F = F[: (len(perfil) - 1) * n * 2]                                       # sem tampas: por dentro passa o cabo
    argola = _solido("argola", [(V_, F)], m["bronze"], 38)
    co = CJ._coords(argola).astype(float)
    _marca(argola, ARGOLA, c=co, l=np.zeros((len(co), 2)))
    # cunha: entra entre o cabo e a argola, do lado oposto ao espigão
    aneis = []
    for z, h, w in ((2046, 1.2, 8.0), (2072, 2.6, 9.0), (2096, 4.6, 9.5), (2100, 4.0, 8.6)):
        o = -U * 21.0 + np.array([0, 0, z])
        aneis.append([_m(o + U * (x * h) + W * (y * w)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    cunha = _eixo(_solido("cunha", [_loft(np.array(aneis))], m["madeira"], 30), (0, 0, 2040), (0, 0, 2100))
    # corda
    q = np.linspace(0, 6 * 2 * math.pi, 6 * 22)
    pts = []
    for a in q:
        c, s = math.cos(a + .4), math.sin(a + .4)
        z = 2009 + 36.5 * a / q[-1]
        rx = 21.8 + (8.0 if c > 0 else 0) * abs(c) ** 1.5
        pts.append(U * (rx * c) + W * (21.8 * s) + np.array([0, 0, z]))
    ponta = [U * 26 + W * 9 + np.array([0, 0, 2011]), U * 25 + W * 14 + np.array([0, 0, 2002]), U * 23 + W * 17 + np.array([0, 0, 1985]), U * 23 + W * 17 + np.array([0, 0, 1968])]
    corda = C.cordas("corda", [C.corda(_m(np.array(pts)), 6.4, 5, .34), C.corda(_m(np.array(ponta)), 5.4, 5, .2)], m["corda"])
    return {"argola": [argola], "cunha": [cunha], "corda": [corda]}


def modelar(nivel, contexto=None):
    """{parte: [objetos]} no referencial da pega."""
    import arma as A
    ctx = contexto or {}
    pal = ctx.get("paleta") or paleta()
    faz = ctx.get("material") or (lambda k, d: A.material_simples(f"{NOME}_{k}", d))
    m = {k: faz(k, pal[k]) for k in ("madeira", "couro_cru", "corda", "ferro_velho", "bronze")}
    mm = dict(m, cinza_mortalha__couro=m["couro_cru"], ferro=m["ferro_velho"])
    r = {"cabo": _cabo(m), "pega": CJ.pega(mm), "manipulos": _manipulos(m), **_ferragem(m), "lamina": [_nervo(m), _chapa(m)],
         "gancho": CJ.gancho(mm), "sino": A._sino(mm, "bronze")}
    for obs in r.values():
        for ob in obs:
            A._marcar(ob)
    return r


# ==========================================================================
# Pintura do nível 1
# ==========================================================================
def paleta():
    pal = json.loads((AQUI / "design-armas-novas.json").read_text(encoding="utf-8"))["paleta"]
    return dict(pal, corda=pal["corda_clara"])


def gume(c, m2, m3, largo=FIO):
    """0 a 1 no gume amolado, com a margem mordida pela pedra; `c` = campos da lâmina (m)."""
    import texturas as T
    x, y, w = c.T * 1000
    f = np.minimum(largo, .42 * w)
    return T.suave_degrau(-1.6, 1.6, y - (w - f) + 5.0 * (m2 - .5) + 2.5 * (m3 - .5)) * (y > 0) * T.suave_degrau(24, 52, x + 14 * (m2 - .5))


def ferro_da_lamina(g, p, pal):
    """Ferro velho: dorso escuro de forja com ferrugem picada, meio da chapa lavado pela erva, gume claro da pedra de amolar."""
    import pintura as PT
    import texturas as T
    sd, L, mix = T.suave_degrau, T.lin_hex, PT._mix
    r = PT.ferro_batido(g, p, pal)
    cod = np.round(g["caj_v"]).astype(int)
    q = np.isin(cod, (LAMINA, NERVO))
    if not q.any():
        return r
    pos, c = g["pos"], g["caj_c"]
    x, y, w = c.T * 1000
    m1, m2, m3 = T.ruido3(pos, .060, 1401, 3), T.ruido3(pos, .013, 1402, 3), T.ruido3(pos, .0028, 1403, 2)
    um = np.ones((len(x), 1), np.float32)
    velho, claro, ferrugem = L(pal["ferro_velho"]["hex"]), L(pal["ferro_limpo"]["hex"]), L("#6B4630")
    # as pancadas do martelo, em fila de través, e o risco da pedra, enviesado
    d1, d2, cel = T.voronoi3(np.stack([x / 1000, y / 1400, 0 * x], 1).astype(np.float32) + .0015 * (m3[:, None] - .5), .013, 1404)
    risco = T.ruido3(np.stack([(x + .55 * y) / 1000, (y - .55 * x) * 3e-5, 0 * x], 1).astype(np.float32), .0011, 1405, 2)
    fio = gume(c, m2, m3) * (cod == LAMINA)
    dorso = np.where(cod == NERVO, 1, sd(36, 12, y + 16 * (m1 - .5) + 8 * (m2 - .5)))
    k = .74 + .30 * (m1 - .5) + .22 * (cel - .5) - .18 * sd(.10, 0, d2 - d1) + .16 * (m3 - .5)
    cor = velho[None] * (k * (1 - .74 * dorso))[:, None]
    pic = np.clip(sd(.54, .74, .45 * m1 + .35 * m2 + .20 * m3 + .13 * dorso) + .7 * np.exp(-(g["junta"] / .003) ** 1.3), 0, 1) * (1 - .92 * fio)
    cor = mix(cor, ferrugem[None] * (.35 + .8 * m3)[:, None], .55 * pic)
    aresta = np.exp(-(g["viva"] / .0016) ** 1.4) * (cod == NERVO) * (.35 + .9 * m2)
    cor = mix(cor, claro[None] * um * .8, .55 * aresta)
    cor = mix(cor, claro[None] * (1.34 + .35 * (risco - .5) - .25 * (1 - sd(.2, .5, m2)))[:, None], fio)
    brilho = np.exp(-np.maximum(w - y, 0) / 2.2) * fio
    cor = mix(cor, L("#EDE9E1")[None] * um, .85 * brilho)
    cor = cor * (.45 + .55 * g["ao"])[:, None]
    q2 = q[:, None]
    r["cor"] = np.where(q2, cor, r["cor"]).astype(np.float32)
    r["rug"] = np.where(q, np.clip((.62 + .10 * pic + .10 * dorso - .10 * (cel - .5)) * (1 - fio) + (.33 + .10 * (risco - .5)) * fio, .2, .95), r["rug"]).astype(np.float32)
    r["met"] = np.where(q, (1 - .85 * pic * sd(.3, .8, pic)) * (1 - GUME_FOSCO * fio), r["met"]).astype(np.float32)
    r["h"] = np.where(q, (.30 * np.clip(d1 / .6, 0, 1) - .30 * pic * m3) * (1 - fio) + .05 * risco * fio, r["h"]).astype(np.float32)
    return r


def pau(g, p, pal):
    """A madeira do cajado, com o pé encardido de terra e as pegas polidas pela mão."""
    import pintura as PT
    import texturas as T
    r = PAU[0](g, p, pal)
    z, pos = g["caj_p"][:, 2], g["pos"]
    m2, m3 = T.ruido3(pos, .012, 1411, 3), T.ruido3(pos, .003, 1412, 2)
    pe = T.suave_degrau(170, 40, z + 90 * (m2 - .5)) * np.isin(g["nome"], ("haste", "ponta"))
    r["cor"] = PT._mix(r["cor"], T.lin_hex(pal["lama"]["hex"])[None] * (.55 + .9 * m3)[:, None], .85 * pe).astype(np.float32)
    r["rug"] = np.clip(r["rug"] + .1 * pe, 0, .97).astype(np.float32)
    return r


PAU = [None]


@contextlib.contextmanager
def _pintura(PT, pal):
    """Empresta o pintor dos kits com a paleta e as superfícies da gadanha; devolve tudo no fim."""
    import materiais as MAT
    import pintura_b as PB
    guarda = PT.NIVEIS[1], PT.json, PT._campos, PT.madeira

    def campos(c, cfg, guia, luzes, solidos, sup):
        g = guarda[2](c, cfg, guia, luzes, solidos, sup)
        g.update({"caj_" + k: v for k, v in MAT._caj(c).items()})
        PB.anotar(c, g, sup)
        return g
    PAU[0] = PT.madeira
    aneis, CJ.ANEIS = CJ.ANEIS, (-999.0,)                                    # sem anéis cavados nem talhos: esta não é a haste do báculo
    sup = PB.anotando({
        "madeira": (pau, dict(cor="madeira", clareia=1.25, tinge=.6)),
        "couro_cru": (PT.couro, dict(cor="couro_cru", uso="#CDA878", beira="#CDA878", sujo="#6B4E30", rug=.82, corte=2.2, claro=.66, gasto=.26)),
        "corda": (PT.corda, dict(cor="corda", beira="#D8C9A2", sujo="#3A2E1C")),
        "ferro_velho": (ferro_da_lamina, dict(cor="ferro_velho", beira="#A8A29A", sujo="#17130F", rug=.62, martelo=.014, fundo=.6, azul=.05, ferrugem=.9)),
        "bronze": (PT.metal_nobre, dict(cor="bronze", patina="#2F3427", beira="#C09A5E", rug=.60, claro=.62, escova=.05, mossa=1.2, mancha=.70)),
    })
    PT.NIVEIS[1] = dict(superficie=sup, derrama=None, teto="#FFFFFF", especular=.30)
    PT.madeira = sup["madeira"][0]                                           # o pintar_kit reconhece-a pela função, para lhe dar os campos crus

    def ler(txt):
        d = json.loads(txt)
        return {"niveis": [{"paleta": pal}]} if isinstance(d, dict) and "niveis" in d else d
    PT._campos, PT.json = campos, types.SimpleNamespace(loads=ler, dumps=json.dumps)
    try:
        yield
    finally:
        PT.NIVEIS[1], PT.json, PT._campos, PT.madeira = guarda
        CJ.ANEIS = aneis


def gerar(base, saida=None, campos=None, cru=False):
    """Cena, mão, acabamento, pintura e exportação: o caminho do kits.py, com a paleta das armas novas."""
    import bpy
    import comum as C
    import kits as K
    import pintura as PT
    import pintura_b as PB
    bpy.ops.wm.open_mainfile(filepath=base)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    if arm.animation_data:
        arm.animation_data.action = None
    K.H.pose_descanso(arm)
    bpy.context.view_layer.update()
    por, pal = K.separar(), paleta()
    ctx = C.Contexto(arm, por, {"niveis": [{"paleta": pal}]}, 1)
    with PT.desenho_na_textura(C):
        obs = K.colocar_arma(sys.modules[__name__], 1, ctx)
    ctx.posar()
    C.acabar(obs, 1)
    print("[gadanha]", {o.name: K.tris(o) for o in obs}, "=", sum(map(K.tris, obs)))
    pasta = pathlib.Path(saida).resolve() if saida else AQUI / "glb"
    if not cru:
        with _pintura(PT, pal):
            obs = PT.pintar_kit("arma", 1, obs)
        obs[0].data.materials[0].name = "kit1_gadanha"
        PB.gravar(NOME, pasta, campos)
    ob = K.juntar(obs, NOME)
    ob.data.validate(verbose=True)
    print("[gadanha]", K.tris(ob), "triângulos,", K.exportar([ob], arm, pasta / f"{NOME}.glb", cor=cru) // 1024, "kB")


# ==========================================================================
# Níveis: só cor, brilho e metal, na mesma malha (kits.json); e a imagem de luz, em cinza, do 5 e do 6
# ==========================================================================
NIVEL = {
    2: dict(ferro="#4C5056", rug=.48, dorso="#1B1D20", fio="#CDD1D6", nervo="#33363B", nervo_rug=.5, anel="#4C5056", sino="#4C5056", quina="#AEB6BF",
            madeira="#40382F", couro="#5A3B27", corda="#8F7F62"),
    3: dict(ferro="#C3CAD2", rug=.22, dorso="#D0D6DD", fio="#F4F7FA", nervo="#D0D6DD", nervo_rug=.28, anel="#C8A050", sino="#C8A050", quina="#F3D596",
            nervo_quina="#FBFDFF",                                           # dorso em aço claro: em latão confundia-se com o 4 a 64 px
            madeira="#2A2624", couro="#3A281D", corda="#A79F8C"),
    4: dict(ferro="#343942", rug=.36, dorso="#17181C", fio="#D3DAE2", nervo="#D2A24C", nervo_rug=.28, anel="#D2A24C", sino="#D2A24C", quina="#FBE3AC",
            madeira="#2E211C", couro="#3A281D", corda="#8F7F62"),
    5: dict(ferro="#B4C0C8", rug=.24, dorso="#6A7880", fio="#FBFDFF", nervo="#DDE5EA", nervo_rug=.20, anel="#DDE5EA", sino="#DDE5EA", quina="#FBFDFF",
            madeira="#2B3038", couro="#12363A", corda="#93A9B0"),
    6: dict(ferro="#1E1A24", rug=.34, dorso="#0C0A0F", fio="#B9ABD0", nervo="#2B2533", nervo_rug=.34, anel="#1E1A24", sino="#1E1A24", quina="#7A6E8C",
            madeira="#1E1A24", couro="#17131C", corda="#342E3B"),
}
LUZ = {5: ("#3DFFC4", 3.0), 6: ("#9A4DFF", 3.5)}
ESCRITA = (17.0, 24.0, 742.0)                                               # mm abaixo das costas, altura, até onde vai


def desenho_da_luz(t):
    """mm até ao traço da linha de escrita, junto do nervo: a mesma no 5 e no 6."""
    import niveis_b as NB
    x, y, w = t.g["caj_c"].T * 1000
    topo, alt, fim = ESCRITA
    d = NB.escrita(x, topo + alt - y, 1200.0, 31, alt)
    return np.where((t.nome == "lamina") & (x > 26) & (x < fim), d, 99.0)


def nivel(t, n):
    """Pinta a tela `t` (niveis_b.Tela) no nível `n`."""
    import niveis_b as NB
    sd, faixa = NB.sd, NB.faixa
    q = NIVEL[n]
    x, y, w = t.g["caj_c"].T * 1000
    lam, ner = t.e("lamina"), t.e("nervo")
    fio = gume(t.g["caj_c"], t.m2, t.m3) * lam
    ferro = (t.sup == "ferro_velho") & ~lam & ~ner
    t.alto[lam], t.fresta[lam] = (.60 + .5 * (t.m3 - .5))[lam], .3 * t.fresta[lam]      # a picada da ferrugem é do nível 1; nos outros a chapa é lisa
    # ---- madeira: o veio e os nós do nível 1, noutra cor
    pau = t.sup == "madeira"
    k = t.um["cor"].mean(1) / np.maximum(.38 + .62 * t.ao, .2)
    k = np.clip(k / np.median(k[pau]), 0, 1.7) if pau.any() else k
    t.cor[pau] = (NB.lin_hex(q["madeira"])[None] * (k * .95)[:, None])[pau]
    t.rug[pau], t.met[pau] = {6: .85, 4: .6}.get(n, .75), 0
    t.por(t.sup == "couro_cru", q["couro"], .6, 0, forte=.6)
    t.por(t.sup == "corda", q["corda"], .85, 0, forte=.7)
    # ---- a chapa
    t.por(lam, q["ferro"], q["rug"], 1, forte=.18)
    t.por(lam * .85 * sd(34, 13, y + 10 * (t.m1 - .5)), q["dorso"], min(q["rug"] + .12, .6), 1, forte=.15)
    h = np.maximum(w - FIO - 17, 8)                                          # entre o nervo e o gume
    if n == 2:                                                               # carepa que descasca e rebites: tudo pintado
        t.por(lam * .55 * sd(.54, .60, .6 * t.m1 + .4 * t.m2) * (1 - fio), "#23262B", .66, 1)
        for c in ((34, 30), (34, 58), (62, 30)):
            r = np.hypot(x - c[0], y - c[1])
            t.por(lam * sd(7.6, 7.0, r), "#17181A", .7, 1)
            t.por(lam * sd(5.6, 4.8, r), "#A4A9AF", .34, 1)
    if n == 3:
        meio = 16 + h * .55
        t.por(lam * faixa(y, meio - 3.4, meio + 3.4) * sd(30, 40, x) * sd(700, 680, x), "#6A727D", .4, 1, forte=.1)
    if n == 4:
        t.por(lam * NB.trepadeira(x, np.clip((y - 15) / h, -.2, 1.2) * 62, 62, None, 12, passo=25.0) * sd(20, 28, x) * sd(815, 800, x) * (y > 14), "#D2A24C", .28, 1, forte=.15)
    if n in LUZ:
        topo, alt, fim = ESCRITA
        d = desenho_da_luz(t)
        cor, _ = LUZ[n]
        if n == 5:                                                           # a faixa de esmalte, com filete de prata a fechá-la
            f = lam * faixa(y, topo - 4, topo + alt + 3) * sd(16, 20, x) * sd(fim + 12, fim + 6, x)
            t.por(f, "#12363A", .25, 0, forte=.15)
            t.por(lam * faixa(y, topo + alt + 3, topo + alt + 9) * sd(16, 20, x) * sd(fim + 12, fim + 6, x), "#FBFDFF", .2, 1, forte=.1)
        else:                                                                # duas rachas que descem da escrita para o gume
            r = np.full(t.n, 99.0)
            for c, a, b in ((210, .55, 0), (505, -.4, 2)):
                r = np.minimum(r, np.abs(x - c - a * (y - 30) - 6 * np.sin(y / 9 + b) - 2.5 * np.sin(y / 3.1)) - 4.2 * sd(w - 2, w * .45, y))
            t.por(lam * sd(1.4, -.2, r) * sd(26, 32, y), "#050407", .8, 0, forte=.05)
            t.por(lam * sd(-.7, -1.6, r) * sd(28, 36, y), "#9A4DFF", .5, 0, forte=.05)
        t.por(lam * .7 * sd(4.5, .5, d), {5: "#0F7F66", 6: "#3A1C66"}[n], .4, 0, forte=.05)
        t.por(lam * sd(.5, -.5, d), cor, .4, 0, forte=.05)
    t.por(fio, q["fio"], {3: .16, 5: .18}.get(n, .28), 1 - GUME_FOSCO, forte=.1)
    t.por(ner, q["nervo"], q["nervo_rug"], 1, forte=.2, quina=q.get("nervo_quina", q["quina"]), quina_mm=1.6)
    # ---- argola, gancho, sino
    arg = t.e("argola")
    t.por(ferro, q["anel"] if n != 5 else "#93A9B0", .34, 1, forte=.3, quina=q["quina"])
    t.por(t.sup == "bronze", q["sino"], {2: .48, 6: .34}.get(n, .28), 1, forte=.3, quina=q["quina"])
    if n == 2:                                                               # cera escorrida na argola, e quatro rebites
        px, py, pz = t.g["caj_p"].T
        g = np.arctan2(py, px)
        cai = 2087 - 30 * np.clip(1 - np.abs(((g + 1.9 + np.pi) % (2 * np.pi)) - np.pi) / .75, 0, 1) * (.65 + .5 * np.sin(9 * g + 1))
        t.por(arg * sd(-1, 1, pz - cai) * sd(.80, .70, np.abs(((g + 1.9 + np.pi) % (2 * np.pi)) - np.pi)), "#D8CDAE", .45, 0, forte=.2)
        for a in np.arange(4) * np.pi / 2 + .3:
            t.por(arg * sd(4.6, 3.8, np.hypot((((g - a + np.pi) % (2 * np.pi)) - np.pi) * 27, pz - 2070)), "#A4A9AF", .34, 1)
    if n == 6:
        px, py, pz = t.g["caj_p"].T
        g = np.arctan2(py, px)
        t.por(arg * sd(2.6, 1.4, np.abs((((g + 1.1 + np.pi) % (2 * np.pi)) - np.pi) * 27 - 5 * np.sin(pz / 5.0))), "#9A4DFF", .5, 0, forte=.05)


def por_luz(caminho, jpg):
    """Põe a imagem de luz no material, **apagada**: cor do nível 5 e força 0. No jogo muda-se a força (e a cor, no 6)."""
    import glb_b as G
    j, dados = G.abrir(caminho)
    m = j["materials"][0]
    if "emissiveTexture" in m:
        i = j["textures"][m["emissiveTexture"]["index"]]["source"]
        trocas = {i: jpg}
    else:
        dados, trocas = bytes(dados) + b"\0" * (-len(dados) % 4), {}
        j["bufferViews"].append({"buffer": 0, "byteOffset": len(dados), "byteLength": len(jpg)})
        dados += jpg
        j["images"].append({"bufferView": len(j["bufferViews"]) - 1, "mimeType": "image/jpeg", "name": "arma_gadanha_luz"})
        j["textures"].append({"sampler": 0, "source": len(j["images"]) - 1})
        m["emissiveTexture"] = {"index": len(j["textures"]) - 1}
    m["emissiveFactor"] = G.cor_de_luz(*LUZ[5])["emissiveFactor"]
    m.setdefault("extensions", {})["KHR_materials_emissive_strength"] = {"emissiveStrength": 0.0}
    j["extensionsUsed"] = sorted(set(j.get("extensionsUsed", [])) | {"KHR_materials_emissive_strength"})
    G.gravar(caminho, j, dados, trocas)


def _jpg(a, q=88, vira=False):
    import io

    from PIL import Image
    b = io.BytesIO()
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(a[::-1] if vira else a).save(b, "JPEG", quality=q)
    return b.getvalue()


def tela(campos):
    import niveis_b as NB
    t = NB.Tela(campos, NOME)
    t.luz = NB.sd(.6, -1.0, desenho_da_luz(t)).astype(np.float32)
    return t


def _voltas(m, campos, corda):
    """As seis voltas de corda, na leve: uma manga oval de 72 triângulos que lê o relevo delas. Reduzidas, viravam palha."""
    import leve_malha as M
    z = np.load(pathlib.Path(campos) / f"{NOME}.npz")
    q = np.random.default_rng(1).choice(len(z["g_pos"]), 4000)
    A = np.linalg.lstsq(np.c_[z["g_caj_p"][q], np.ones(len(q))], z["g_pos"][q], rcond=None)[0]                       # desenho -> T-pose
    a, b = CJ.U_XY / np.hypot(*CJ.U_XY)
    U, W, n = np.array([a, b, 0]), np.array([-b, a, 0]), 12
    P = []
    for h, r in ((2004.5, 21.0), (2008.5, 23.7), (2045.5, 23.7), (2050.0, 21.0)):
        for k in range(n):
            c, d = math.cos(2 * math.pi * (k + .5) / n), math.sin(2 * math.pi * (k + .5) / n)
            P.append(U * ((r + (8.0 * abs(c) ** 1.5 if c > 0 else 0)) * c) + W * (r * d) + np.array([0, 0, h]))
    F = np.array([f for i in range(3) for k in range(n) for e in [(k + 1) % n] for f in ((i * n + k, i * n + e, (i + 1) * n + e), (i * n + k, (i + 1) * n + e, (i + 1) * n + k))])
    V_ = np.c_[P, np.ones(len(P))] @ A
    nf = np.cross(V_[F[:, 1]] - V_[F[:, 0]], V_[F[:, 2]] - V_[F[:, 0]])
    F = F if (nf * (V_[F].mean(1) - V_.mean(0))).sum() > 0 else F[:, ::-1]
    return M.Malha(V_, F, np.repeat(m.W[m.F[corda]].mean((0, 1))[None], len(V_), 0))


def fazer_leve(a):
    """Como leve.fazer_peca, com a corda refeita e os triângulos repartidos à mão: a lâmina é o que se vê a 64 px."""
    import leve as L
    import leve_b as LB
    import leve_malha as M
    L.TRAB = a.trab or L.TRAB
    LB.guardar_receita(a.receitas)
    LB.ATUAL[0] = "arma_gadanha"
    pasta = pathlib.Path(a.saida) if a.saida else L.LEVE
    g, gc = M.Glb(L.CHEIA / f"{NOME}.glb"), M.Glb(L.CHEIA / "corpo.glb")
    m, corpo = g.malha(), gc.malha()
    nm = LB.nomes_das_faces(m, a.campos, NOME)
    corda = nm == "corda"
    il = m.ilhas()
    ponta = corda & (np.bincount(il)[il] < .3 * corda.sum())
    vis = L.sem_retalhos(m, M.crescer(m, L.faces_vistas(g, m, NOME, outra=corpo, passo=.8))) & ~corda
    m.g = il + 1
    m.g[corda] = 0
    pr = L.chave_poses(gc)
    nt = L.guardado(f"nota_{NOME}", m, lambda: M.nota(m, pr[::2], outra=corpo))
    voltas = _voltas(m, a.campos, corda & ~ponta)
    guarda = np.select([nm == k for k in GUARDA], list(GUARDA.values()), 0.0)
    b = M.reduzir(m.faces(vis), TRIS - len(voltas.F) - ponta.sum(), pr[:4], guarda=guarda[vis], peso=np.clip(nt[vis] * 4, .12, 1))
    b.g = L.da_ilha(m, b)
    fim = m.faces(ponta)
    voltas.g, fim.g = np.zeros(len(voltas.F), int), np.zeros(len(fim.F), int)
    gs = np.concatenate([b.g, voltas.g, fim.g])
    b = M.somar([b, voltas, fim])
    b.g = gs
    nb = M.nota(b, pr[::2], outra=corpo)
    fora = M.coladas(b, nb)
    b, nb = b.faces(~fora), nb[~fora]
    nl = LB.nomes_das_faces(b, a.campos, NOME)
    dens = np.clip(nb / .2, .3, 1) * np.where(np.isin(nl, ("lamina", "nervo")), 1.25, 1)
    print("[gadanha] leve", {k: int((nl == k).sum()) for k in np.unique(nl)})
    r = L.terminar(g, m, b, dens, None, pasta / f"{NOME}.glb", NOME, 512, especular=.3, q=(87, 82, 80, 86))
    print("[gadanha] leve", r)


def fazer_niveis(a):
    import pickle

    import glb_b as G
    import leve as L
    import leve_malha as M
    import niveis_b as NB
    leve = pathlib.Path(a.saida) if a.saida else L.LEVE
    pasta, glb = leve / "niveis", leve / f"{NOME}.glb"
    pasta.mkdir(parents=True, exist_ok=True)
    g = M.Glb(L.CHEIA / f"{NOME}.glb")
    m = g.j["materials"][0]
    ic, io_ = (m["pbrMetallicRoughness"][k]["index"] for k in ("baseColorTexture", "metallicRoughnessTexture"))
    receita = pickle.loads((a.receitas / "arma_gadanha.pkl").read_bytes())
    orm1 = np.asarray(g.imagem(io_))[..., :3].astype(np.float32) / 255
    t = tela(a.campos)
    luz = NB.assar(receita, g, {ic: G.srgb(t.imagem(t.luz)).astype(np.float32)})["cor"][..., 0]
    luz = _jpg(G.srgb(luz / max(float(luz.max()), 1e-6)), vira=True)
    por_luz(glb, luz)
    orm = {}
    for n in [int(x) for x in a.niveis.split(",")]:                          # o nível 1 é o que já vem no .glb
        t = tela(a.campos)
        nivel(t, n)
        t.fim()
        q = {ic: G.srgb(t.imagem(t.cor)).astype(np.float32)}
        if ORM[n] == n:
            o = t.imagem(np.stack([t.rug, t.rug, t.met], 1))
            o[..., 0] = orm1[..., 0]
            q[io_] = o.astype(np.float32)
        r = NB.assar(receita, g, q)
        orm[ORM[n]] = pasta / f"arma_gadanha_t{ORM[n]}_orm.jpg"
        cor = pasta / f"arma_gadanha_t{n}_cor.jpg"
        NB.jpg(cor, G.srgb(NB.brando(r["cor"], n)), 82)
        if ORM[n] == n:
            NB.jpg(orm[n], r["orm"], 80)
        print("[gadanha] nível", n, cor.name, cor.stat().st_size // 1024, "kB;", orm[ORM[n]].name, orm[ORM[n]].stat().st_size // 1024, "kB", flush=True)
        if a.provas:
            a.provas.mkdir(parents=True, exist_ok=True)
            j, dados = G.abrir(glb)
            if n in LUZ:
                x = j["materials"][0]
                x["emissiveFactor"] = G.cor_de_luz(*LUZ[n])["emissiveFactor"]
                x["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] = LUZ[n][1]
            G.gravar(a.provas / f"arma_gadanha_t{n}.glb", j, dados, {i: dict(cor=cor, orm=orm[ORM[n]])[k].read_bytes() for k, (i, _) in NB.imagens_do_glb(glb).items()})


ORM = {2: 2, 3: 3, 4: 3, 5: 3, 6: 2}                                         # de que nível é a imagem de brilho e metal: só duas, para pesar menos
TRIS, GUARDA = 2360, {"lamina": .75, "nervo": .45}                              # triângulos da leve; quanto cada parte guarda da cheia


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--saida")
    ap.add_argument("--campos")
    ap.add_argument("--receitas", type=pathlib.Path)
    ap.add_argument("--leve", action="store_true")
    ap.add_argument("--niveis", default="2,3,4,5,6")
    ap.add_argument("--trab", type=pathlib.Path)
    ap.add_argument("--provas", type=pathlib.Path, help="pasta para um .glb leve por nível")
    ap.add_argument("--cru", action="store_true", help="sem pintura, para ver a forma")
    a_ = ap.parse_args()
    if a_.base:
        gerar(a_.base, a_.saida, a_.campos, a_.cru)
        if a_.campos and not a_.cru:                                         # a imagem de luz da cheia sai dos mesmos campos
            t_ = tela(a_.campos)
            por_luz((pathlib.Path(a_.saida) if a_.saida else AQUI / "glb") / f"{NOME}.glb", _jpg(t_.imagem(t_.luz) ** (1 / 2.2), 90, vira=True))
    if a_.leve:
        fazer_leve(a_)
    if a_.receitas:
        fazer_niveis(a_)
