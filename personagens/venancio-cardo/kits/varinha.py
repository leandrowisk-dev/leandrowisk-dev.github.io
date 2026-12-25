"""Varinha "Osso torcido" (design-varinha-grimorio.md, secção 1, forma A): uma arma, um visual só.

  python3 kits/varinha.py --base <base.blend> --campos <pasta>          kits/glb/arma_varinha_t1.glb, pintada
  python3 kits/varinha.py --leve --campos <pasta> --receitas <pasta>    kits/glb_leve/arma_varinha_t1.glb
  python3 kits/varinha.py --rodar                                       só acerta o ângulo na palma dos dois .glb já feitos (NA_PALMA)

Mesmo contrato da gadanha.py: metros no referencial da pega, +Z = ponta, tudo rígido na mão direita. Medidas em mm, z 0 no meio da pega.
A peça modela-se atravessada na palma, como as outras armas; o último passo roda-a no osso (`na_palma`), sem mexer em malha, pintura nem pesos.
O contorno é o da prancha aprovada, conceitos/varinha_grimorio.py (EIXO_A e ossos_A): dois ossos de asa em espiral, abertos em volta de uma conta acesa.
"""
import argparse
import contextlib
import functools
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
import gadanha as GA  # noqa: E402

NOME, TAU = "arma_varinha_t1", 2 * math.pi
Z = CJ.PEGA_Z                                                                # os campos caj_p contam o z como no báculo: o meio da pega fica em 1156
# z, distância do eixo de cada osso ao centro, grossura do osso; o que fica entre -52 e 52 está debaixo do couro
RAIO = ((-101, 15), (-96, 15), (-84, 15), (-72, 13), (-58, 7.2), (0, 7.2), (54, 7.4), (64, 8.4), (84, 11), (150, 11), (235, 11), (265, 26), (300, 46), (335, 53), (370, 47),
        (405, 30), (435, 14), (456, 14))
GROSSURA = ((-101, 6), (-96, 20), (-84, 28), (-72, 24), (-58, 16.5), (0, 16.5), (54, 17), (64, 18.6), (84, 23), (150, 23), (235, 22), (265, 22), (300, 22), (335, 20), (370, 18),
            (405, 14), (435, 10), (456, 4))
VOLTAS = ((-101, -.30), (-58, -.27), (60, 0), (235, 1.25), (265, 1.40), (335, 1.72), (440, 2.25), (456, 2.29))
FASE = 101.0                                                                 # graus: de frente vê-se a conta inteira entre os dois ossos
CONTA, CONTA_Z = 29.2, 335.0
TIRO = (0.0, 0.0, 470.0)                                                     # de onde sai o tiro
OSSOS = ("osso_claro", "osso_escuro")
NA_PALMA = 42.0                                                              # graus que a varinha roda na palma, do polegar para os dedos; igual ao de acoes_novas.py
MEIO_DA_PEGA = (-0.034, 0.089, 0.012)                                        # no osso da mão direita, em metros: o ponto em volta do qual roda


# ==========================================================================
# Forma
# ==========================================================================
@functools.lru_cache(None)
def linha(i):
    """O osso `i`, por milímetro: z, linha do meio, os dois eixos do corte, grossura, mm ao longo e a torção a desfazer."""
    from scipy.interpolate import PchipInterpolator
    z = np.linspace(-101, 456, 2400)
    raio, gr, v = (PchipInterpolator(*np.array(t, float).T)(z) for t in (RAIO, GROSSURA, VOLTAS))
    a = TAU * v + math.pi * i + math.radians(FASE)
    er = np.stack([np.cos(a), np.sin(a), 0 * a], 1)
    c = er * raio[:, None] + np.array([0, 0, 1.0]) * z[:, None]
    t = np.gradient(c, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    e = er - (er * t).sum(1, keepdims=True) * t
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    b = np.cross(t, e)
    solta = -np.r_[0, np.cumsum((np.diff(e, axis=0) * (b[1:] + b[:-1]) / 2).sum(1))]           # quanto o corte tem de rodar para trás para a malha não torcer
    return z, c, e, b, gr, s, solta


def aneis(i, zs, k, cheio=1.0):
    """Anéis (n, k, 3) do osso `i` nas alturas `zs`, em mm, e os campos (mm ao longo, ângulo do corte: 0 = para fora)."""
    import texturas as T
    sd = T.suave_degrau
    z, c, e, b, gr, s, solta = linha(i)
    ao = lambda x: np.stack([np.interp(zs, z, x[:, j]) for j in range(3)], 1)                    # noqa: E731
    c, e, b, gr, s = ao(c), ao(e), ao(b), np.interp(zs, z, gr), np.interp(zs, z, s)
    q = np.arange(k) * TAU / k + np.interp(zs, z, solta)[:, None]
    r = (gr * (1 + .05 * np.sin(zs / 17) * sd(62, 80, zs)))[:, None] / 2 * cheio
    r = r * (1 + .06 * np.cos(2 * q + i) + .05 * np.cos(3 * q))
    r *= 1 + sd(-66, -82, zs)[:, None] * (.10 * np.cos(2 * q + 1) - .16 * np.exp(-(np.cos(q - .5) / .3) ** 2))
    for zj in botoes(i):                                                     # os botões onde as penas se prendiam
        r += 1.9 * np.exp(-((zs[:, None] - zj) / 3.6) ** 2 - (np.angle(np.exp(1j * q)) / .42) ** 2)
    P = c[:, None] + e[:, None] * (r * np.cos(q))[..., None] + b[:, None] * (r * np.sin(q))[..., None]
    return P, np.stack([np.broadcast_to(s[:, None], r.shape), q], -1)


def botoes(i):
    return np.arange(84, 236, 25.0) + 9 * i


def estacoes(i, z0, z1, n, botao=0.0):
    """`n` alturas repartidas metade pelo comprimento, metade por quanto o osso vira; `botao` puxa mais anéis para os botões."""
    z, c, _, _, _, s, _ = linha(i)
    q = (z >= z0) & (z <= z1)
    t = np.gradient(c, s, axis=0)
    k = np.linalg.norm(np.gradient(t, s, axis=0), axis=1)[q]
    z, ds = z[q], np.gradient(s)[q]
    w = ds * (1 / ds.sum() + k / (k * ds).sum())
    for zj in botoes(i):
        w = w * (1 + botao * np.exp(-((z - zj) / 5) ** 2))
    f = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2)]
    return np.interp(np.linspace(0, 1, n), f / f[-1], z)


def torno(perfil, k, giro=0.0):
    """Perfil ((raio, z), ...) -> anéis em mm."""
    a = np.arange(k) * TAU / k + giro
    return np.array([[(r * math.cos(q), r * math.sin(q), z) for q in a] for r, z in perfil])


def perfil_da_conta(n):
    f = np.linspace(.10, math.pi - .10, n)
    return [(CONTA * math.sin(x), CONTA_Z - CONTA * math.cos(x)) for x in f]


ESPIGAO = ((5, 238), (4.6, 290), (8, 303), (13, 309.5))
CORDAO = ((17.2, -4.6), (21.0, -3.2), (21.8, .6), (20.4, 3.8), (17.2, 4.6))


def _m(p):
    return np.asarray(p, float) / 1000


def _osso(i, m):
    """Um osso: em baixo a cabeça nodosa, em cima a haste, que se abre em volta da conta e acaba aparada como pena."""
    partes, P, C = [], [], []
    for zs, k in ((np.array([-101, -98.5, -94, -87, -79, -71, -63, -54.0]), 10), (estacoes(i, 52, 456, 66, 2.2), 8)):
        an, c = aneis(i, zs, k)
        partes.append(GA._loft(_m(an)))
        P.append(_m(an).reshape(-1, 3))
        C.append(c.reshape(-1, 2))
    ob = GA._solido(OSSOS[i], partes, m[OSSOS[i]], 50)
    P, C = np.vstack(P), np.vstack(C)
    from scipy.spatial import cKDTree
    C = C[cKDTree(P).query(CJ._coords(ob).astype(float))[1]]
    return CJ._marca(ob, 94 + i, c=np.stack([C[:, 0] / 1000, np.cos(C[:, 1]), np.sin(C[:, 1])], 1), l=np.stack([C[:, 0] / 1000, C[:, 0] * 0 + i], 1))


def _aberto(nome, an, mat, vivo=60):
    """Sólido de torno sem tampas."""
    V_, F = GA._loft(_m(an))
    ob = GA._solido(nome, [(V_, F[:(an.shape[0] - 1) * an.shape[1] * 2])], mat, vivo)
    co = CJ._coords(ob).astype(float)
    return CJ._marca(ob, 97, c=co, l=np.zeros((len(co), 2)))


def modelar(nivel, contexto=None):
    """{parte: [objetos]} no referencial da pega."""
    import arma as A
    ctx = contexto or {}
    pal = ctx.get("paleta") or paleta()
    faz = ctx.get("material") or (lambda k, d: A.material_simples(f"{NOME}_{k}", d))
    m = {k: faz(k, pal[k]) for k in (*OSSOS, "couro_cru", "ferro_velho", "vidro")}
    tira = CJ.pega({"cinza_mortalha__couro": m["couro_cru"]}, Z - 60, Z + 60)[:1]
    cordao = [_aberto("cordao", torno([(r, z + s) for r, s in CORDAO], 12), m["couro_cru"]) for z in (-60, 60)]
    conta = GA._solido("vidro", [GA._loft(_m(torno(perfil_da_conta(11), 18)))], m["vidro"], 80)
    esp = GA._solido("espigao", [GA._loft(_m(torno(ESPIGAO, 7)))], m["ferro_velho"], 50)
    for ob, cod in ((conta, 98), (esp, 99)):
        co = CJ._coords(ob).astype(float)
        CJ._marca(ob, cod, c=co, l=np.zeros((len(co), 2)))
    r = {"ossos": [_osso(0, m), _osso(1, m)], "pega": tira + cordao, "conta": [esp, conta]}
    for obs in r.values():
        for ob in obs:
            A._marcar(ob)
    return r


# ==========================================================================
# Pintura
# ==========================================================================
MARFIM, FERRO, TERRA, COURO = "#CABD97", "#474D56", "#5C4830", "#94604A"        # as cores são as da prancha aprovada
VERDE = "#3DFFC4"
FORCA = 1.0                                                                  # a imagem de luz já traz a cor: a 1,0 o mais claro da conta fica verde-água e não rebenta em branco
CHAPA = .35                                                                  # o ferro só é metal em parte: no jogo não há mapa de ambiente


def paleta():
    pal = json.loads((AQUI / "design-armas-novas.json").read_text(encoding="utf-8"))["paleta"]
    return dict(pal, osso_claro=dict(hex=MARFIM, metalico=0, rugosidade=.65), osso_escuro=dict(hex=FERRO, metalico=1, rugosidade=.36),
                vidro=dict(hex="#0C3B33", metalico=0, rugosidade=.35), couro_cru=dict(hex=COURO, metalico=0, rugosidade=.66))


def desenrolado(g):
    """mm ao longo do osso, ângulo do corte (0 = para fora) e a posição desenrolada em metros, sem emenda."""
    s, c, d = g["caj_c"].T
    n = np.maximum(np.hypot(c, d), 1e-6)
    return s * 1000, np.arctan2(d, c), np.stack([.0112 * c / n, .0112 * d / n, s], 1).astype(np.float32)


def clarao(g):
    """0 a 1: quanto da luz da conta bate em cada ponto. Só os ossos que passam à volta dela, e só do lado de dentro."""
    import texturas as T
    P = np.c_[g["caj_p"] - np.array([0, 0, Z], np.float32), np.ones(len(g["pos"]), np.float32)]
    q = np.random.default_rng(1).choice(len(P), min(len(P), 6000), replace=False)
    A = np.linalg.lstsq(P[q], g["pos"][q], rcond=None)[0]                    # mm do desenho -> onde a peça está
    v = np.array([0, 0, CONTA_Z, 1]) @ A - g["pos"]
    d = np.linalg.norm(v, axis=1)
    vira = np.clip(((v * g["nrm"]).sum(1) / np.maximum(d, 1e-6) + .30) / 1.30, 0, 1)
    return (vira ** 1.2 * np.clip((.046 / np.maximum(d, .03)) ** 2.4, 0, 1) * T.suave_degrau(225, 262, g["caj_p"][:, 2] - Z)).astype(np.float32)


def tinta_da_conta(pos):
    """Cor linear da tinta acesa que se enrola dentro do vidro: fitas em redemoinho, do verde fundo ao verde-água claro."""
    import texturas as T
    d = (pos - pos.mean(0)) / (CONTA / 1000)
    a, b = np.array([.35, -.55, .76]), np.array([.90, .43, -.10])
    a = a / np.linalg.norm(a)
    b = b - a * (a @ b)
    b /= np.linalg.norm(b)
    e = np.cross(a, b)
    q = np.stack([T.ruido3(d.astype(np.float32), .75, 1501 + k, 2) for k in range(3)], 1) - .5
    d = d + .62 * q
    h, x, y = d @ a, d @ b, d @ e
    giro = 2.6 * h + 3.0 * np.exp(-((x - .35) ** 2 + (y + .30) ** 2) / .30)                      # um olho de redemoinho, fora do centro
    x, y = x * np.cos(giro) - y * np.sin(giro), x * np.sin(giro) + y * np.cos(giro)
    largo = T.ruido3(np.stack([h, .55 * x, .55 * y], 1).astype(np.float32), .36, 1505, 3)
    fino = T.ruido3(np.stack([h, .16 * x, .16 * y], 1).astype(np.float32), .085, 1506, 3)
    f = .62 * largo + .38 * fino
    lo, hi = np.percentile(f, [4, 97])
    f = np.clip((f - lo) / (hi - lo), 0, 1)
    c = [T.lin_hex(k) for k in ("#0F6B53", "#25C892", "#A9FFE4")]
    k = f[:, None]
    return np.where(k < .55, c[0] + (c[1] - c[0]) * k / .55, c[1] + (c[2] - c[1]) * (np.maximum(k - .55, 0) / .45) ** 1.3).astype(np.float32)


def osso_velho(g, p, pal):
    """Osso de asa: grão ao comprido, poros nas pontas, fendas finas, terra na fresta; e a luz da conta pintada do lado de dentro."""
    import texturas as T
    sd, L = T.suave_degrau, T.lin_hex
    s, _, C = desenrolado(g)
    z = g["caj_p"][:, 2] - Z
    m1, m2, m3 = T.ruido3(g["pos"], .030, 1511, 3), T.ruido3(g["pos"], .009, 1512, 3), T.ruido3(g["pos"], .0026, 1513, 2)
    veio = T.ruido3(C * np.array([1, 1, .06], np.float32), .0032, 1514 + p["sem"], 3)
    ponta = np.clip(sd(-66, -84, z) + .5 * sd(425, 455, z), 0, 1)
    d1, _, ident = T.voronoi3(C * np.array([1, 1, .55], np.float32), .0024, 1515 + p["sem"])
    poro = sd(.32, .12, d1) * (ident < .10 + .5 * ponta)
    d1, d2, _ = T.voronoi3(C * np.array([1, 1, .13], np.float32) + .0012 * (m3[:, None] - .5), .013, 1516 + p["sem"])
    fenda = sd(.06, .012, d2 - d1) * sd(.50, .62, m1)
    k = p["claro"] * (1 + .22 * (veio - .5) + .20 * (m1 - .5) + .14 * (m2 - .5))
    c = L(p["hex"])[None] * k[:, None]
    largo = T.ruido3(C * np.array([1, 1, .10], np.float32), .0075, 1521, 3)                     # os veios castanhos que correm ao comprido
    risca = np.clip(sd(.53, .70, .55 * largo + .45 * veio) * sd(.36, .56, m1 + .10), 0, 1)
    c = c * (1 - .55 * risca[:, None]) + L("#9C8258")[None] * .55 * risca[:, None]
    fresta = np.clip(.55 * g["cav"] + .9 * sd(.62, .18, g["ao"]) + .8 * np.exp(-(g["junta"] / .0022) ** 1.3), 0, 1)
    suja = np.clip(p["sujo"] * sd(.50, .74, .6 * m2 + .4 * m1) + .85 * fresta + .55 * poro + .8 * fenda + .5 * sd(425, 456, z), 0, .94)
    c = c * (1 - suja[:, None]) + L(p["terra"])[None] * (.6 + .8 * m3)[:, None] * suja[:, None]
    aresta = np.clip(.8 * g["quina"] + .5 * sd(.60, .78, m2), 0, 1) * (1 - suja) * p["gasto"]
    c = c * (1 - aresta[:, None]) + L(p["quina"])[None] * aresta[:, None]
    c = c * (.34 + .66 * g["ao"])[:, None]
    f = clarao(g)[:, None]
    c = c * (1 - .72 * f) + L("#63DDB4")[None] * (.55 + .45 * (veio[:, None] - .5)) * .72 * f
    return dict(cor=np.clip(c, 0, 1).astype(np.float32), rug=np.clip(p["rug"] + .10 * (veio - .5) + .15 * suja, .3, .97).astype(np.float32),
                met=np.zeros(len(s), np.float32), h=(.18 * veio + .30 * m2 - .30 * poro - .45 * fenda).astype(np.float32))


def ferro_polido(g, p, pal):
    """Ferro escuro batido e polido. O reflexo vai pintado: um risco claro ao longo da barriga de fora, outro mais fraco no lado, partidos pelas
    pancadas do martelo, e as quinas gastas quase brancas. Sem mapa de ambiente lê-se na mesma como metal."""
    import texturas as T
    sd, L = T.suave_degrau, T.lin_hex
    pos, z = g["pos"], g["caj_p"][:, 2] - Z
    m1, m2, m3 = T.ruido3(pos, .034, 1531, 3), T.ruido3(pos, .011, 1532, 3), T.ruido3(pos, .0030, 1533, 2)
    d1, _, cel = T.voronoi3(pos + .003 * (m3[:, None] - .5), .0095, 1534)
    n = len(z)
    c = L(FERRO)[None] * (1 + .75 * (m2 - .5) + .55 * (m1 - .5) + .45 * (cel - .5))[:, None]
    c = c * (1 - .45 * sd(.52, .68, .6 * m1 + .4 * m2))[:, None]                               # manchas de carepa polida
    brilho = np.zeros(n, np.float32)
    if p["osso"]:
        s, q, _ = desenrolado(g)
        volta = lambda a, w: np.exp(-(np.angle(np.exp(1j * (q - a - .9 * (m1 - .5)))) / w) ** 2)          # noqa: E731
        parte = .30 + .95 * sd(.38, .66, .6 * m2 + .4 * cel)
        brilho = np.clip(volta(.45, .34) * parte + .55 * volta(-1.55, .30) * parte, 0, 1)
        topo = np.zeros(n)
        for zj in botoes(1):
            topo = np.maximum(topo, np.exp(-((z - zj) / 5) ** 2 - (q / .5) ** 2))
        brilho = np.clip(brilho + .8 * topo + .9 * sd(415, 450, z) * (.4 + .6 * m2), 0, 1)
    quina = np.clip(np.exp(-(g["viva"] / .0014) ** 1.4) * (.4 + .9 * m2) + .5 * sd(.55, .95, g["quina"]), 0, 1)
    c = c * (1 - .62 * brilho[:, None]) + L("#AEBAC8")[None] * .62 * brilho[:, None]
    c = c * (1 - .7 * quina[:, None]) + L("#D3DBE4")[None] * .7 * quina[:, None]
    fresta = np.clip(.8 * sd(.55, .15, g["ao"]) + .7 * np.exp(-(g["junta"] / .0020) ** 1.3), 0, 1)
    c = c * (1 - .7 * fresta[:, None]) * (.40 + .60 * g["ao"])[:, None]
    f = clarao(g)[:, None]
    c = c * (1 - .60 * f) + L("#3FBF98")[None] * (.45 + .6 * (m2[:, None] - .3)) * .60 * f
    return dict(cor=np.clip(c, 0, 1).astype(np.float32), rug=np.clip(.36 + .22 * (m2 - .5) + .25 * fresta - .08 * quina, .2, .8).astype(np.float32),
                met=np.full(n, CHAPA, np.float32), h=(.45 * np.clip(d1 / .6, 0, 1) + .25 * m2).astype(np.float32))


def couro_da_pega(g, p, pal):
    """Couro avermelhado enrolado: cada volta monta na de baixo, com o beiço claro e a sombra logo por baixo dele."""
    import pintura as PT
    import texturas as T
    sd = T.suave_degrau
    r = PT.couro(g, p, pal)
    x, y, z = g["caj_p"].T
    m2 = T.ruido3(g["pos"], .010, 1541, 2)
    tira = g["nome"] == "pega"
    v = np.mod((z - Z + 60) / 21.5 - np.arctan2(y, x) / TAU, 1) * 21.5 + .8 * (m2 - .5)                # mm acima do beiço
    sombra = tira * np.maximum(sd(17.8, 20.6, v), sd(.5, 0, v))
    beico = tira * sd(.4, 1.2, v) * sd(3.6, 1.6, v)
    c = r["cor"] * (1 - .80 * sombra)[:, None]
    r["cor"] = (c * (1 - .45 * beico[:, None]) + T.lin_hex("#AA765C")[None] * .45 * beico[:, None]).astype(np.float32)
    r["h"] = (r["h"] * .6 + .9 * tira * sd(21.5, 0, v)).astype(np.float32)
    return r


def vidro(g, p, pal):
    """Só o vidro, escuro: a tinta de dentro é a imagem de luz. Claro aqui também, somava-se à luz e a conta ficava branca."""
    import texturas as T
    n = len(g["pos"])
    return dict(cor=(.10 * tinta_da_conta(g["pos"]) + .6 * T.lin_hex("#0C3B33")[None]).astype(np.float32), rug=np.full(n, .28, np.float32),
                met=np.zeros(n, np.float32), h=np.zeros(n, np.float32))


@contextlib.contextmanager
def _pintura(PT, pal):
    """Empresta o pintor dos kits com a paleta e as superfícies da varinha; devolve tudo no fim."""
    import materiais as MAT
    import pintura_b as PB
    guarda = PT.NIVEIS[1], PT.json, PT._campos

    def campos(c, cfg, guia, luzes, solidos, sup):
        g = guarda[2](c, cfg, guia, luzes, solidos, sup)
        g.update({"caj_" + k: v for k, v in MAT._caj(c).items()})
        PB.anotar(c, g, sup)
        return g
    sup = PB.anotando({
        "osso_claro": (osso_velho, dict(hex=MARFIM, terra=TERRA, quina="#DDD3B4", rug=.66, claro=1.0, sujo=.12, gasto=.45, sem=0)),
        "osso_escuro": (ferro_polido, dict(osso=True)),
        "couro_cru": (couro_da_pega, dict(cor="couro_cru", uso="#A06A52", beira="#AA765C", sujo="#3E1B12", rug=.70, corte=1.6, claro=.80, gasto=.20)),
        "ferro_velho": (ferro_polido, dict(osso=False)),
        "vidro": (vidro, {}),
    })
    PT.NIVEIS[1] = dict(superficie=sup, derrama=None, teto="#FFFFFF", especular=.30)

    def ler(txt):
        d = json.loads(txt)
        return {"niveis": [{"paleta": pal}]} if isinstance(d, dict) and "niveis" in d else d
    PT._campos, PT.json = campos, types.SimpleNamespace(loads=ler, dumps=json.dumps)
    try:
        yield
    finally:
        PT.NIVEIS[1], PT.json, PT._campos = guarda


def gerar(base, saida=None, campos=None, cru=False):
    """Cena, mão, acabamento, pintura e exportação, como na gadanha.py."""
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
    print("[varinha]", {o.name: K.tris(o) for o in obs}, "=", sum(map(K.tris, obs)))
    pasta = pathlib.Path(saida).resolve() if saida else AQUI / "glb"
    if not cru:
        with _pintura(PT, pal):
            obs = PT.pintar_kit("arma", 1, obs)
        obs[0].data.materials[0].name = "kit1_varinha"
        PB.gravar(NOME, pasta, campos)
    ob = K.juntar(obs, NOME)
    ob.data.validate(verbose=True)
    print("[varinha]", K.tris(ob), "triângulos,", K.exportar([ob], arm, pasta / f"{NOME}.glb", cor=cru) // 1024, "kB")


# ==========================================================================
# Luz: a imagem leva a cor (é o que mostra o redemoinho); o material só leva a força
# ==========================================================================
def tela(campos):
    import niveis_b as NB
    t = NB.Tela(campos, NOME)
    ossos, v = t.e(*OSSOS), t.e("vidro")
    t.luz = np.zeros((t.n, 3), np.float32)
    t.luz[v] = tinta_da_conta(t.pos[v])
    f = clarao({k: t.g[k][ossos] for k in ("pos", "nrm", "caj_p")})
    t.luz[ossos] = .10 * f[:, None] * NB.lin_hex(VERDE)[None]                # o osso perto da conta também devolve um pouco, à noite
    return t


def por_luz(caminho, jpg, forca=FORCA):
    """Põe a imagem de luz no material, já acesa."""
    import glb_b as G
    GA.por_luz(caminho, jpg)
    j, dados = G.abrir(caminho)
    m = j["materials"][0]
    m["emissiveFactor"] = [1.0, 1.0, 1.0]
    m["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] = forca
    j["images"][j["textures"][m["emissiveTexture"]["index"]]["source"]]["name"] = "arma_varinha_luz"
    G.gravar(caminho, j, dados)


# ==========================================================================
# Na palma: a varinha segue a diagonal da mão, do pulso ao indicador, para continuar o antebraço sem o punho cair
# ==========================================================================
def no_osso(p, graus=NA_PALMA):
    """Um ponto da peça direita (no osso da mão, em metros) depois de a varinha rodar `graus` na palma."""
    c, s = math.cos(math.radians(graus)), math.sin(math.radians(graus))
    m = np.array(MEIO_DA_PEGA)
    return m + np.array([[1, 0, 0], [0, c, s], [0, -s, c]]) @ (np.asarray(p, float) - m)


def na_palma(caminho, graus=NA_PALMA, saida=None):
    """Deixa a peça do .glb rodada `graus` na palma. O ângulo que já tem está em extras.na_palma: correr outra vez não a roda mais."""
    import glb_b as G
    j, dados = G.abrir(caminho)
    malha, dados = j["meshes"][0], bytearray(dados)
    falta = graus - malha.get("extras", {}).get("na_palma", 0.0)
    a = j["accessors"]

    def onde(k):
        v = j["bufferViews"][a[k]["bufferView"]]
        assert a[k]["componentType"] == 5126 and "byteStride" not in v
        return v.get("byteOffset", 0) + a[k].get("byteOffset", 0)
    pele = j["skins"][0]
    i = [j["nodes"][n]["name"] for n in pele["joints"]].index("mixamorig:RightHand")
    ao_osso = np.frombuffer(bytes(dados), "<f4", 16, onde(pele["inverseBindMatrices"]) + 64 * i).reshape(4, 4).T.astype(float)
    R = np.eye(4)
    R[:3, 3] = no_osso((0, 0, 0), falta)
    R[:3, :3] = np.stack([no_osso(e, falta) for e in np.eye(3)], 1) - R[:3, 3:]
    M = np.linalg.inv(ao_osso) @ R @ ao_osso
    for p in malha["primitives"]:
        assert "TANGENT" not in p["attributes"]
        for nome, w in (("POSITION", 1.0), ("NORMAL", 0.0)):
            k = p["attributes"][nome]
            v = np.frombuffer(bytes(dados), "<f4", 3 * a[k]["count"], onde(k)).reshape(-1, 3) @ M[:3, :3].T + w * M[:3, 3]
            v = v.astype("<f4")
            dados[onde(k):onde(k) + v.nbytes] = v.tobytes()
            if "min" in a[k]:
                a[k]["min"], a[k]["max"] = v.min(0).tolist(), v.max(0).tolist()
    malha.setdefault("extras", {})["na_palma"] = graus
    G.gravar(saida or caminho, j, bytes(dados))


@contextlib.contextmanager
def cheia_direita():
    """Pasta com a cheia outra vez atravessada na palma, como está nos campos da pintura; é dela que se faz a leve."""
    import tempfile

    import leve as L
    antes = L.CHEIA
    with tempfile.TemporaryDirectory() as d:
        na_palma(antes / f"{NOME}.glb", 0.0, pathlib.Path(d) / f"{NOME}.glb")
        L.CHEIA = pathlib.Path(d)
        try:
            yield
        finally:
            L.CHEIA = antes


# ==========================================================================
# Leve: os mesmos ossos com menos anéis, feitos de novo e não reduzidos, para a espiral não ganhar quinas
# ==========================================================================
def malha_leve(m, campos):
    import leve_malha as M
    P, F, g = [], [], []

    def poe(an, grupo, tampas=3):
        """`tampas`: 1 só em baixo, 2 só em cima, 3 as duas; o que o couro tapa fica aberto."""
        V_, f = GA._loft(np.asarray(an, float))
        n, k = (an.shape[0] - 1) * an.shape[1] * 2, an.shape[1] - 2
        f = np.vstack([f[:n], *([f[n:n + k]] if tampas & 1 else []), *([f[n + k:]] if tampas & 2 else [])])
        c = V_.mean(0)
        if (np.cross(V_[f[:, 1]] - V_[f[:, 0]], V_[f[:, 2]] - V_[f[:, 0]]) * (V_[f].mean(1) - c)).sum() < 0:
            f = f[:, ::-1]
        F.append(f + sum(map(len, P))), P.append(V_), g.append(np.full(len(f), grupo))
    for i in (0, 1):
        poe(aneis(i, np.array([-100, -92, -80, -66, -54.0]), 6, 1.06)[0], 1 + i, 1)
        poe(aneis(i, estacoes(i, 52, 456, 33), 5, 1.12)[0], 1 + i, 2)
    poe(torno(((17.2, -64), (21.6, -60.5), (18.9, -55), (18.9, 55), (21.6, 60.5), (17.2, 64)), 8), 3, 0)
    poe(torno(perfil_da_conta(6), 12), 4)
    poe(torno((ESPIGAO[0], ESPIGAO[1], ESPIGAO[3]), 4), 5, 0)
    A = GA_do_desenho(campos)
    P = np.vstack(P) + np.array([0, 0, Z])
    V_, F = np.c_[P, np.ones(len(P))] @ A, np.concatenate(F)
    if np.linalg.det(A[:3]) < 0:
        F = F[:, ::-1]
    r = M.Malha(V_, F, np.repeat(m.W[m.F[0, 0]][None], len(V_), 0))
    r.g = np.concatenate(g)
    return r


def GA_do_desenho(campos):
    """Matriz (4, 3) que leva os mm do desenho à T-pose, tirada dos campos da pintura."""
    z = np.load(pathlib.Path(campos) / f"{NOME}.npz")
    q = np.random.default_rng(1).choice(len(z["g_pos"]), 4000)
    return np.linalg.lstsq(np.c_[z["g_caj_p"][q], np.ones(len(q))], z["g_pos"][q], rcond=None)[0]


GRUPO = {"osso_claro": 1, "osso_escuro": 2, "pega": 3, "cordao": 3, "vidro": 4, "espigao": 5}


def fazer_leve(a):
    import leve as L
    import leve_b as LB
    import leve_malha as M
    L.TRAB = a.trab or L.TRAB
    LB.guardar_receita(a.receitas)
    LB.ATUAL[0] = "arma_varinha"
    pasta = pathlib.Path(a.saida) if a.saida else L.LEVE
    g = M.Glb(L.CHEIA / f"{NOME}.glb")
    m = g.malha()
    m.g = np.array([GRUPO[x] for x in LB.nomes_das_faces(m, a.campos, NOME)])
    b = malha_leve(m, a.campos)
    dens = np.array([0, 1, 1, .8, 1.2, .4])[b.g]
    print("[varinha] leve", len(b.F), {k: int((b.g == v).sum()) for k, v in GRUPO.items()})
    print("[varinha] leve", L.terminar(g, m, b, dens, None, pasta / f"{NOME}.glb", NOME, 512, especular=.3, q=(87, 82, 80, 86)))


def luz_da_leve(a):
    """A imagem de luz da cheia passada para a UV da leve."""
    import pickle

    import glb_b as G
    import leve as L
    import leve_malha as M
    import leve_textura as X
    import niveis_b as NB
    from scipy import ndimage as ndi
    g = M.Glb(L.CHEIA / f"{NOME}.glb")
    ic = g.j["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    t = tela(a.campos)
    receita = pickle.loads((a.receitas / "arma_varinha.pkl").read_bytes())
    luz = NB.assar(receita, g, {ic: G.srgb(t.imagem(t.luz)).astype(np.float32)})["cor"]
    cheio = ndi.binary_dilation(X._raster(receita[2], len(luz))[0] >= 0, iterations=2)
    luz = np.where(cheio[..., None], luz, 0)                                            # fora das peças fica preto: em cinza, ao longe, sujava de verde o pomo
    por_luz((pathlib.Path(a.saida) if a.saida else L.LEVE) / f"{NOME}.glb", GA._jpg(G.srgb(luz), vira=True))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--saida")
    ap.add_argument("--campos")
    ap.add_argument("--receitas", type=pathlib.Path)
    ap.add_argument("--leve", action="store_true")
    ap.add_argument("--trab", type=pathlib.Path)
    ap.add_argument("--rodar", action="store_true")
    ap.add_argument("--cru", action="store_true", help="sem pintura, para ver a forma")
    a_ = ap.parse_args()
    if a_.base:
        gerar(a_.base, a_.saida, a_.campos, a_.cru)
        cheia_ = (pathlib.Path(a_.saida) if a_.saida else AQUI / "glb") / f"{NOME}.glb"
        if a_.campos and not a_.cru:                                         # a imagem de luz da cheia sai dos mesmos campos
            t_ = tela(a_.campos)
            por_luz(cheia_, GA._jpg(t_.imagem(t_.luz) ** (1 / 2.2), 90))
        na_palma(cheia_)
    if a_.leve:
        with cheia_direita():
            fazer_leve(a_)
            luz_da_leve(a_)
        na_palma((pathlib.Path(a_.saida) if a_.saida else AQUI / "glb_leve") / f"{NOME}.glb")
    if a_.rodar:
        for pasta_ in ("glb", "glb_leve"):
            na_palma(AQUI / pasta_ / f"{NOME}.glb")
    if a_.base or a_.leve or a_.rodar:
        print("[varinha] na palma", NA_PALMA, "graus; tiro", no_osso((MEIO_DA_PEGA[0], MEIO_DA_PEGA[1], MEIO_DA_PEGA[2] + TIRO[2] / 1000)).round(3).tolist(),
              "conta", no_osso((MEIO_DA_PEGA[0], MEIO_DA_PEGA[1], MEIO_DA_PEGA[2] + CONTA_Z / 1000)).round(3).tolist())
