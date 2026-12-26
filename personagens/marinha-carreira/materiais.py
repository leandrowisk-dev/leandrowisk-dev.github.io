"""Marinha Carreira: que superfície vai em cada peça e onde a estrada gastou e empoeirou. Os pintores comuns estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dela.

    python3 personagens/marinha-carreira/materiais.py base cheia|leve                             a etapa `base` do comum (ver `base`)
    ... materiais.py variar cheia|leve CAPINHA SAIA CABELO FIO SAIDA.jpg                          o mapa de cor já tingido (nomes em design.json, `variacoes`)
"""
import json
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
if __name__ == "__main__":
    sys.path[:0] = [str(AQUI.parent / "camponeses"), str(AQUI.parents[1] / "estudio"), str(AQUI)]

import texturas as T
from comum import materiais as MT, pintura as PT
from comum.malha import lin, liso

SLUG = "marinha-carreira"
ARMAS = ("faca",)
QUALI = {"leve": dict(cor=92, normal=89, orm=82)}             # tecto: _leve.glb até 550 kB sem as ações

I = {}


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"], pasta=MT._pasta_base(SLUG, versao))
    I["m"] = dict(np.load(I["pasta"] / "marinha.npz"))


def poses_de_oclusao(PZ, c):
    """A parada e a corrida (levanta as pontas e abre as pernas). De caminho guarda o lugar de cada ponto no pano da capinha, as pregas da
    saia, o eixo da trança e as poses de prova, para as fotos."""
    import pecas as PE
    from comum import acabamento as AC
    versao = sys.argv[2]
    a, z = np.linspace(-np.pi, np.pi, 721), np.linspace(PE.Z_BARRA - .01, PE.ZC, 90)
    A, Z = np.meshgrid(a, z, indexing="ij")
    ca = c.capinha
    d = MT._pasta_base(SLUG, versao)
    np.savez(d / "marinha.npz", cap_P=np.asarray(ca.kd.data, np.float32), cap_c=ca.kc.astype(np.float32), eixo=c.eixo_tranca.astype(np.float32), joelho=np.float32(c.junta["LeftLeg"]),
             prega=AC.tabela_da_prega(c.saia, PE.Z_BARRA - .01, PE.ZS)(A.ravel(), Z.ravel()).reshape(A.shape).astype(np.float32))
    np.savez(d / "poses.npz", **{f"{q}|{o}": b for q, f in PZ.POSES.items() for o, b in f(c)[0].basis.items()})
    return [PZ.POSES[k](c)[0] for k in ("parada", "corrida")]


# ==========================================================================
# Cores: as de design.json["cores_pintadas"]. Aqui só se escolhe em que ponto entre vale, base e crista cada pano trabalha
# ==========================================================================
def _p(grupo, tom):
    return lin(I["p"][grupo][tom])


def _entre(grupo, a, b, t):
    return _p(grupo, a) * (1 - t) + _p(grupo, b) * t


def _po():
    return _p("capinha", "po")


# A lã rebate luz nela mesma nas pregas e a luz quente empurra o barro do design para o salmão: o mapa leva o mesmo tom com menos azul
BARRO = np.float32([.95, .91, .78])


def _po_barro():
    """O pó da capinha, na mesma claridade mas puxado ao barro: a máscara multiplica, e um pó bege saía verde no tom palha e azul no cinza."""
    c, l_ = _po(), np.float32([.2126, .7152, .0722])
    t = np.float32([1, .52, .265])
    return t * float(c @ l_) / float(t @ l_)


def _barro(tom):
    return _p("capinha", tom) * BARRO


def _X(F):
    return F.P.astype(np.float32) @ BURACO


BURACO = np.float32([[.80, .36, -.48], [-.60, .48, -.64], [0, .80, .60]])      # fora dos eixos: alinhado, o ruído faz quadrados
CY = -50.                                                    # eixo do tronco


def _ate(P, S, passo=1.):
    """Distância (mm) aos segmentos S (n, 2, 3)."""
    from scipy.spatial import cKDTree
    n = np.maximum((np.linalg.norm(S[:, 1] - S[:, 0], axis=1) / passo).astype(int), 1) + 1
    Q = np.concatenate([a + (b - a) * np.linspace(0, 1, k)[:, None] for (a, b), k in zip(S, n)])
    return cKDTree(Q).query(P, workers=2)[0].astype(np.float32)


def _corte(F, larg=5.):
    """1 em cima de qualquer corte da malha, 0 a `larg` mm: ali o fio, que segue a UV, não casa."""
    S = F.borda.get(F.peca)
    if S is None or not len(S):
        return np.zeros(len(F), np.float32)
    return liso(larg if not F.leve else 2.2 * larg, .5, _ate(F.P, np.asarray(S, float) * 1000)).astype(np.float32)


def _costura(F, fn, corte):
    """`fn(F, com_fio)`: junto do corte entra a versão sem fio, que só depende da posição."""
    q = fn(F, True)
    m = corte > .01
    if m.any() and not F.leve:
        G = F.so(m)
        r, w = fn(G, False), corte[m]
        for a in ("cor", "rug", "h"):
            t = w[:, None] if a == "cor" else w
            q[a][m] = q[a][m] * (1 - t) + r[a] * t
    return q


def _linha(F, d, w):
    return np.exp(-(d / (w if not F.leve else max(w, 3.2))) ** 2)


def empoeirar(F, q, k, cor=None, f=0., seme=71):
    """Pó da estrada: assenta em cima do fio e na crista, falha no fundo da dobra; em grão miúdo na cheia, em mancha larga na leve."""
    X = _X(F)
    a = PT.ruido(X, 26, seme, 3, texel=F.passo)
    b = 0. if F.leve else PT.ruido(X, 3.4, seme + 1, 2, texel=F.passo)
    m = np.clip(k * (1 + .28 * a + .22 * b + .16 * np.clip(f, -1, 1)), 0, .92)
    q["cor"] = PT.mix(q["cor"], _po() if cor is None else cor, m)
    q["rug"] = q["rug"] + (.98 - q["rug"]) * np.clip(1.4 * m, 0, 1)
    if not F.leve:
        q["h"] = q["h"] * (1 - .35 * m) + .10 * m * b
    return q


# ==========================================================================
# Capinha: lã pisada cor de barro
# ==========================================================================
def _lugar(F):
    """(dobra -1 a 1; 0 no pescoço, 1 na barra, 2 no fim da ponta; -1 a 1 de través na ponta; graus em volta)."""
    from scipy.spatial import cKDTree
    m = I["m"]
    if "kd" not in I:
        I["kd"] = cKDTree(m["cap_P"])
    d, i = I["kd"].query(F.P / 1000, k=4, workers=2)
    w = 1 / np.maximum(d, 1e-5) ** 2
    w /= w.sum(1, keepdims=True)
    h, f, l_, s, k = np.einsum("nk,nkd->nd", w, m["cap_c"][i]).T.astype(np.float32)
    return h, f, l_, np.degrees(np.arctan2(s, k))


def la_pisada(F, b, v, c, f, fio):
    """Lã batida no pisão: a sarja afoga-se no feltro. O que se lê é a pelagem em tufos curtos, e a trama só onde o uso a despiu."""
    q = PT.pano(F, b, v, c, 1.8, "sarja", .955, .085 * fio, .16 * fio, .045, "caban" if fio else None, 230, f, dob=.90, k_foto=.9 * fio)
    if F.leve:
        return q
    X = _X(F)
    # pelo curto deitado para baixo, em três direções que se revezam: é o que o pisão faz à lã
    p1 = PT.ruido(X, 2.3, 1101, 1, (1, 1, 6)) + PT.ruido(X @ BURACO, 2.3, 1102, 1, (1, 6, 1))
    p2 = PT.ruido(X, 9, 1104, 2, texel=F.passo)
    d1, _, val = T.voronoi3(F.P.astype(np.float64), 8.5, 1103)      # borboto
    bo = liso(.17, .06, d1) * (val > .70)
    q["cor"] = q["cor"] * (1 + .070 * p1 + .035 * p2 + .10 * bo)[:, None]
    q["h"] = q["h"] + .09 * p1 + .05 * p2 + .28 * bo
    return q


def capinha(F, nm):
    import capinha as CA
    le = F.leve
    X = _X(F)
    h, f, l_, g = _lugar(F)
    lado = np.abs(g)
    F.h0 = 0 * F.h0                                           # o relevo provisório tinha caroços de 18 mm que liam como couro amarrotado
    n1, n2, n3 = PT.ruido(X, 95, 1111, 2), PT.ruido(X, 34, 1112, 3, texel=F.passo), PT.ruido(X, 11, 1113, 2, texel=F.passo)
    hh = np.where(f < 1, .35 * h + .65 * CA.relevo(g, np.minimum(f, 1)), h)
    b, v, c = _barro("base"), _barro("vale"), _barro("crista")
    av = nm == "capinha_avesso"
    if av:
        b = _barro("avesso")
        v, c, hh = b * .55, b * 1.12, np.clip(hh, -1, .3)
    fo = np.clip((1.25 if le else 1.10) * hh + .10 * n2, -1.1, 1.1).astype(np.float32)
    corte = _corte(F, 4.)
    q = _costura(F, lambda G, fio: la_pisada(G, b, v, c, fo if fio else fo[corte > .01], float(fio)), corte)
    # o fundo da dobra guarda a tinta: mais escuro e mais cheio, nunca cinzento
    q["cor"] = q["cor"] * (1 - np.clip(-hh - .10, 0, 1)[:, None] * np.float32([.34, .46, .54]))
    # tinta de casca, que pegou desigual: malhas mais barrentas, outras mais lavadas
    q["cor"] = q["cor"] * (1 + np.clip(.6 * n1 + .5 * n2, -1, 1)[:, None] * np.float32([.045, -.035, -.085]))
    if av:
        return empoeirar(F, q, .40 * liso(1.35, 1.95, f), _po_barro(), f=hh)
    leque = f <= 1.001
    # ---- onde o sol e a correia comem: alto do ombro e crista
    des = liso(.55, .20, f) * liso(.04, .14, f) * liso(-.55, .55, n2 + .5 * hh + .3) * liso(150, 110, lado)
    des = des + .40 * liso(.35, 1., hh + .3 * n3) * liso(-.4, .5, n1)
    q["cor"] = PT.mix(q["cor"], _barro("desbotado"), np.clip(.55 * des, 0, .6))
    # ---- beira virada de 10 com pesponto; o pelo levanta na aresta
    k = 1. if not le else 1.9
    db = np.where(leque, (1 - f) * 175, 99.)                  # mm até à barra
    dl = np.where(f > 1.02, (1 - np.abs(l_)) * np.interp(f, [1, 2], [65, 17.5]), 99.)
    db = np.where(leque & (lado > 118) & (lado < 166), 99., db)
    d = np.minimum(db, dl)
    su = PT.g_(d, 11., 1.5 * k)
    q["cor"], q["h"] = q["cor"] * (1 - (.34 if le else .30) * su)[:, None], q["h"] + 1.1 * liso(13, 9, d) - .9 * su
    if not le:
        s = np.where(leque, np.radians(g) * 235, f * 560)
        pt, _ = PT.pontos_de_linha(d, s, 9., 9.5, 5., .95)
        PT.pinta(q, v * .75, .55 * pt)
        q["h"] = q["h"] - .5 * pt
    pu = liso(4.5 * k, .3, d + 1.8 * n3)
    PT.pinta(q, c * 1.06, .55 * pu)
    # o pano da esquerda monta no da direita: a sombra da junta
    ju = np.exp(-((g - 6.2) / (3.2 - 1.9 * np.minimum(f, 1))) ** 2) * leque * liso(.02, .10, f)
    q["cor"], q["h"] = q["cor"] * (1 - .50 * ju)[:, None], q["h"] - 1.8 * ju
    # suor no pescoço
    PT.pinta(q, v, .30 * liso(.10, .01, f) * leque)
    # relevo largo da dobra
    q["h"] = q["h"] + (2.6 if not le else 3.2) * np.clip(hh, -1, 1)
    # ---- pó: um véu na barra, e nas pontas, que arrastam no ar atrás dela, em degradê até ao nó
    ve = .22 * liso(34, 4, db + 14 * n2) * np.clip(.7 + .5 * n1, 0, 1)
    ponta = liso(1.22, 1.98, f + .07 * n2) ** 1.25 * .66
    return empoeirar(F, q, np.maximum(ve, ponta), _po_barro(), f=hh)


def nos(F, nm):
    """O nó da ponta: o mesmo pano, apertado, o mais sujo de pó."""
    b, v, c = _barro("base"), _barro("vale"), _barro("crista")
    z = F.z
    f = np.clip(F.curva * 3 + .4 * PT.ruido(_X(F), 9, 1121, 2, texel=F.passo) - .1, -1, 1)
    q = la_pisada(F, b, v, c, f, 1.)
    q["cor"] = q["cor"] * (1 - .45 * PT.g_(z, 507, 5 if not F.leve else 8))[:, None]      # o aperto
    return empoeirar(F, q, np.full(len(F), .56, np.float32), _po_barro(), f=f)


# ==========================================================================
# Burel: saia com corpo e cinta, escuro e quente; calça, claro e frio
# ==========================================================================
def _burel_saia(F, f, com_fio=True, avesso=False):
    b, v, c = _entre("saia", "base", "vale", .54), _p("saia", "vale") * .92, _entre("saia", "base", "crista", .0) * .96
    if avesso:
        b, c, v = b * .58, b * .72, v * .7
    if not com_fio:
        q = PT.pano(F, b, v, c, 2.0, "tafeta", .96, 0., 0., .045, None, 274, f, dob=1., k_foto=0.)
        q["cor"] = PT.mix(q["cor"], c * 1.10, .42 * np.clip(f, 0, 1) ** 1.3)
        return q
    q = PT.burel(F, b, v, c, f)
    if not F.leve:                                            # pelo grosso: lã de ovelha escura fiada com alguma branca
        X = _X(F)
        t, alt = PT._fio_a_fio(F, 3.0, "tafeta")             # fio grosso, fiado em casa, meio afogado no feltro
        me = PT.ruido(X, 5., 1202, 2, (1, 1, 2.2), F.passo)   # mescla de lãs
        q["cor"], q["h"] = q["cor"] * (1 + .13 * t + .085 * me)[:, None], q["h"] + .26 * alt + .12 * me
        br = PT.ruido(X, 2.4, 1201, 1, (1, 1, 4.5))
        q["cor"] = PT.mix(q["cor"], _p("saia", "crista") * 1.12, .16 * liso(.72, 1.15, br))
        q["cor"] = q["cor"] * (1 - .14 * liso(.6, 1.1, -br))[:, None]
    return q


def _prega(x, y, z):
    from scipy.ndimage import map_coordinates
    t = I["m"]["prega"]
    a = np.arctan2(x, -(y - CY))
    return map_coordinates(t, [(a + np.pi) / (2 * np.pi) * (t.shape[0] - 1), np.clip((z - 420) / (963 - 420), 0, 1) * (t.shape[1] - 1)], order=1, mode="nearest").astype(np.float32), a


def barra(a):
    return 430 + 5 * np.sin(2 * a + 1) + 4 * np.sin(5 * a)


def saia(F, nm):
    x, y, z = F.P.T
    le = F.leve
    X = _X(F)
    h, a = _prega(x, y, z)
    s = a * 225
    d = z - barra(a)                                          # altura acima da barra
    n1, n2, n3 = PT.ruido(X, 110, 1211, 2), PT.ruido(X, 40, 1212, 3, texel=F.passo), PT.ruido(X, 12, 1213, 3, texel=F.passo)
    f = np.clip(1.15 * h + .10 * n2, -1.1, 1.1).astype(np.float32)
    corte = _corte(F, 4.)
    q = _costura(F, lambda G, fio: _burel_saia(G, f if fio else f[corte > .01], fio), corte)
    # as coxas roçam por dentro a cada passada: a crista da frente perde o pelo
    uso = liso(.25, .95, h + .3 * n3) * liso(-.6, .5, n1 + .6 * n2) * liso(CY + 60, CY - 60, y) * np.exp(-((z - 640) / 150) ** 2)
    q["cor"] = PT.mix(q["cor"], _p("saia", "crista"), .55 * np.clip(uso, 0, 1))
    # franzido na cinta
    fr = np.sin(a * 34 + 1.8 * np.sin(5 * a)) * liso(890, 945, z)
    q["cor"], q["h"] = q["cor"] * (1 + .12 * fr - .34 * liso(928, 950, z))[:, None], q["h"] + 1.5 * fr
    # bainha de 16
    k = 1. if not le else 1.8
    su = PT.g_(d, 16., 1.6 * k)
    q["cor"], q["h"] = q["cor"] * (1 - .34 * su)[:, None], q["h"] + 1.0 * liso(18, 14, d) - .9 * su
    if not le:
        pt, _ = PT.pontos_de_linha(d, s, 13.5, 10., 5.5, .95)
        PT.pinta(q, _p("linho", "vale"), .55 * pt)
        for z0, a0, li in ((560, -1.0, 17), (612, 1.3, 13), (530, .55, 19), (505, 2.5, 15), (586, -2.3, 18)):      # fio puxado pelas silvas: laçada clara e o franzido dela
            u, w = (np.remainder(a - a0 + np.pi, 2 * np.pi) - np.pi) * 225, z - z0
            t = np.exp(-((w - 2.5 * np.sin(u * .19 + z0)) / .8) ** 2) * liso(li, li - 6, np.abs(u))
            fz = np.exp(-(w / 6) ** 2) * liso(li + 14, li - 6, np.abs(u)) * np.sin(u * .9)
            PT.pinta(q, _p("saia", "crista") * 1.05, .42 * t)
            q["cor"], q["h"] = q["cor"] * (1 + .10 * fz)[:, None], q["h"] + .5 * t + .35 * fz
    # ---- pó: o que os pés levantam. Cheio na barra, em línguas; atrás sobe mais
    on = PT.ruido(np.c_[s, 0 * s], 85, 1221, 3)
    alto = 120 + 34 * on + 26 * liso(CY, CY + 80, y) + 10 * h
    k = liso(alto, -.12 * alto, d + 9 * n2) ** 1.6 * .80
    q = empoeirar(F, q, k, f=h)
    if not le:                                                # salpicos de terra seca, soltos
        d1, _, val = T.voronoi3(F.P.astype(np.float64), 19., 1225)
        sp = liso(.15, .07, d1 / (.35 + val)) * (val > .5) * liso(170, 30, d)
        PT.pinta(q, _po() * 1.05, .55 * sp)
        q["h"] = q["h"] + .3 * sp
    return q


def corpete(F, nm):
    x, y, z = F.P.T
    X = _X(F)
    p = I["p"]["saia"]
    n2, n3 = PT.ruido(X, 40, 1231, 3, texel=F.passo), PT.ruido(X, 12, 1232, 3, texel=F.passo)
    f = np.clip(PT.dobra(F, lin(p["base"]), lin(p["vale"]), lin(p["crista"])) + .20 * n2, -1.1, 1.)
    corte = _corte(F, 4.)
    q = _costura(F, lambda G, fio: _burel_saia(G, f if fio else f[corte > .01], fio), corte)
    # onde a correia roça, à direita, o pelo já foi
    ro = np.exp(-(((x + 115) * .6 + (z - 1010)) / 26) ** 2) * (x < -40)
    q["cor"] = PT.mix(q["cor"], _p("saia", "crista"), .30 * ro * liso(-.4, .5, n2 + .5 * n3))
    return q


def cinta(F, nm):
    """A mesma lã, dobrada em tira: beiras claras de uso, para a cintura se ler."""
    x, y, z = F.P.T
    n = PT.ruido(_X(F), 22, 1241, 3, texel=F.passo)
    f = np.clip(.25 + .4 * n + np.clip(F.curva * 2.5, -1, 1), -1, 1).astype(np.float32)
    q = _burel_saia(F, f)
    q["cor"] = PT.mix(q["cor"], _p("saia", "crista"), .34 + .22 * np.clip(n, 0, 1))
    e = np.abs(z - 963)
    a = np.arctan2(x, -(y - CY))
    tira = (np.abs(a - np.radians(38)) > .12) * (e < 16)
    k = 1. if not F.leve else 1.8
    q["cor"], q["h"] = q["cor"] * (1 - .30 * PT.g_(e, 8.5, 1.3 * k) * tira)[:, None], q["h"] - .5 * PT.g_(e, 8.5, 1.3 * k) * tira
    return q


# as rugas da canela (pecas.pernas): (altura, fundo, largura, inclinação, fase). A malha leve só tem a primeira
RUGAS = [(-30, 7.0, 15, 12, np.pi), (20, 6.0, 15, -10, np.pi + .5), (300, 5.0, 18, 14, 2.4), (225, 7.0, 15, -10, .7), (182, 8.5, 12, 8, 3.4), (156, 7.5, 11, -6, 1.2)]
Z_ATA = 120.


def calca(F, nm):
    x, y, z = F.P.T
    le = F.leve
    X = _X(F)
    zk, sg = float(I["m"]["joelho"][2]) * 1000, 1 if nm[-1] == "E" else -1
    # eixo da perna, por fatias
    zz = np.linspace(z.min(), z.max(), 24)
    q_ = np.clip(np.digitize(z, zz) - 1, 0, 22)
    ce = np.array([[(x[q_ == i].min() + x[q_ == i].max()) / 2, (y[q_ == i].min() + y[q_ == i].max()) / 2] if (q_ == i).any() else [np.nan] * 2 for i in range(23)])
    zc, ok = (zz[1:] + zz[:-1]) / 2, np.isfinite(ce[:, 0])
    th = np.arctan2((x - np.interp(z, zc[ok], ce[ok, 0])) * sg, -(y - np.interp(z, zc[ok], ce[ok, 1])))
    h = 0 * z
    for i, (z0, a, w, inc, fase) in enumerate(RUGAS):
        z0 = z0 + zk if i < 2 else z0
        m = .12 + .88 * (.5 + .5 * np.cos(th - fase)) ** 1.5
        u = (z - z0 - inc * np.cos(th - fase)) / w
        h = h + a / 10 * m * (np.exp(-((u - 1) / .75) ** 2) - np.exp(-(u / .55) ** 2) + .8 * np.exp(-((u + 1) / .75) ** 2))
    n1, n2, n3 = PT.ruido(X, 90, 1301, 2), PT.ruido(X, 30, 1302, 3, texel=F.passo), PT.ruido(X, 10, 1303, 2, texel=F.passo)
    f = np.clip((1.25 if le else 1.0) * h + .16 * n2, -1.1, 1.1).astype(np.float32)
    b, v, c = _entre("calca", "base", "crista", .62), _entre("calca", "vale", "base", .12), _p("calca", "crista") * 1.10
    corte = _corte(F, 4.)

    def pano(G, fio):
        g = f if fio else f[corte > .01]
        return PT.pano(G, b, v, c, 2.0, "sarja", .95, .115 * fio, .28 * fio, .05, "caban" if fio else None, 274, g, dob=.95, k_foto=1.1 * fio)
    q = _costura(F, pano, corte)
    if le:                                                    # as rugas saíram da malha: ficam na cor e na normal
        q["h"] = q["h"] + 2.2 * np.clip(h, -1, 1)
    if not le:                                                # mescla de lã branca e parda
        me = PT.ruido(np.c_[F.u, F.v], 2.3, 1304, 1, (1, 8))
        q["cor"] = q["cor"] * (1 + .060 * me * (1 - corte))[:, None]
    # ---- joelho gasto: ralo, claro no meio, com a trama à vista e o encardido em volta
    fr = liso(-45, -85, y)
    jo = np.exp(-((z - zk + 6) / 44) ** 2) * fr
    PT.pinta(q, _p("calca", "vale"), .30 * np.exp(-((jo - .32) / .16) ** 2) * fr)
    PT.pinta(q, _p("linho", "base"), .52 * np.clip(jo * (1 + .35 * n2 + .25 * n3), 0, 1))
    if not le:
        q["h"] = q["h"] + .22 * jo * PT.ruido(np.c_[F.u, F.v], 2.4, 1305, 1, (9, 1))
    # ---- pó: do tornozelo à barriga da perna
    q = empoeirar(F, q, .46 * liso(265, 100, z + 16 * n2 + 10 * n1) ** 1.3, f=h)
    # ---- atadura de linho em três voltas, no aperto do tornozelo
    s = th * 48
    d = z - Z_ATA - 3.5 * np.sin(th + .8)
    faixa = liso(15.5 if not le else 18, 13 if not le else 14, np.abs(d))
    vo = np.zeros(len(F), np.float32)
    for d0, inc in ((-5.2, 1.6), (4.6, -2.0)):
        vo = np.maximum(vo, np.exp(-((d - d0 - inc * np.sin(th - 1)) / (1.0 if not le else 2.6)) ** 2))
    li = PT.linho(F, _p("linho", "base"), _p("linho", "vale"), _p("linho", "crista") * 1.05, np.clip(.3 * n2 + .45, -1, 1).astype(np.float32), .91, 1.4, .8)
    li["cor"] = li["cor"] * (1 - .42 * vo)[:, None]
    li = empoeirar(F, li, np.clip(.16 + .30 * n2 + .22 * liso(8, -14, d), .0, .6) * (1 if not le else .5))
    for k_ in ("cor", "rug", "h"):
        t = faixa[:, None] if k_ == "cor" else faixa
        q[k_] = q[k_] * (1 - t) + (li[k_] - (0 if k_ != "h" else .8 * vo - .6)) * t
    q["cor"] = q["cor"] * (1 - (.42 if not le else .55) * PT.g_(np.abs(d), 17.5 if not le else 22., 2.2 if not le else 5.))[:, None]      # sombra dos dois lados do aperto
    del s
    return q


# ==========================================================================
# Linho: mangas, gola, cordões
# ==========================================================================
def linho(F, nm):
    x, y, z = F.P.T
    ax = np.abs(x)
    le = F.leve
    X = _X(F)
    b, v, c = _p("linho", "base"), _p("linho", "vale"), _p("linho", "crista")
    n, n1 = PT.ruido(X, 28, 1401, 3, texel=F.passo), PT.ruido(X, 90, 1402, 2)
    if nm[:6] == "cordao" or nm[:7] == "atadura":
        q = PT.saida(np.broadcast_to(_entre("linho", "base", "vale", .35), (len(F), 3)) * (1 + .22 * np.sin((F.u + 1.3 * F.v) * 2 * np.pi / 3.6) * (not le))[:, None], .92, .25 * np.sin((F.u + 1.3 * F.v) * 2 * np.pi / 3.6) * (not le))
        ao = np.clip(1 - F.perto, 0, 1)
        q["cor"] = q["cor"] * (1 - .5 * ao)[:, None]
        return empoeirar(F, q, np.full(len(F), .40 if nm[:7] == "atadura" else .12, np.float32))
    f = np.clip(PT.dobra(F, b, v, c), -1, 1)
    q = PT.linho(F, b, v, c, np.clip((.95 if not le else 1.1) * f + .12 * n, -1, 1).astype(np.float32), .90, 1.4, .72)
    am = PT.ruido(X, 16, 1403, 2, texel=F.passo)              # amassado de pano fino
    q["cor"], q["h"] = q["cor"] * (1 + .035 * am)[:, None], q["h"] + .40 * am
    if nm == "gola":
        PT.pinta(q, _p("linho", "vale"), np.clip(.20 + .20 * n, 0, .45))      # suor
        return q
    e = I["junta"]["LeftForeArm"]
    suj = _entre("linho", "vale", "base", .10)
    # cotovelo: puído por fora, com o sujo de se encostar em todo o lado
    co = np.exp(-((ax - e[0]) / 46) ** 2) * liso(e[1] - 6, e[1] + 26, y)
    PT.pinta(q, suj * [.92, .88, .82], .50 * co * liso(-.6, .5, n))
    # punho: encardido e pó, em degradê do cordão para cima
    pu = liso(455, 585, ax + 14 * n) ** 1.5
    PT.pinta(q, suj * [.86, .80, .72], .46 * pu)
    q = empoeirar(F, q, .30 * pu + .10 * np.clip(n1, 0, 1), f=f)
    if not le:                                                # beira do franzido, puída
        pd = liso(.55, 1.05, PT.ruido(np.c_[F.u, F.v], 2.2, 1404, 1, (1, 10))) * (.8 * pu + co)
        q["cor"], q["h"] = PT.mix(q["cor"], c, .40 * np.clip(pd, 0, 1)), q["h"] + .2 * pd
    return q


def fio(F, nm):
    """Fio que ata a trança: linho cru, limpo, porque o jogo o tinge."""
    q = .5 + .5 * np.sin(F.z / 4.2 * 2 * np.pi + F.x * .09)
    if F.leve:
        q = .5 + .5 * np.sin(F.z / 15. * 2 * np.pi)
    return PT.saida(_p("linho", "base") * (.72 + .36 * q)[:, None], .88, 1.0 * q)


# ==========================================================================
# Couro
# ==========================================================================
def _couro_velho(F, X):
    """Couro de sebo: grão fechado, malhas largas de gordura, quina raspada. Sem os vincos em raiz do comum, que no pé pareciam veias."""
    n1, n2 = PT.ruido(X, 40, 1511, 2), PT.ruido(X, 13, 1512, 3, texel=F.passo)
    b, qu, vi = _entre("couro", "base", "vinco", .52), _p("couro", "quina"), _p("couro", "vinco")
    cor = PT.mix(np.broadcast_to(b, (len(F), 3)), vi, .55 * liso(.0, .9, .7 * n1 + .5 * n2))
    cr = np.clip(F.curva * 2.6, -1, 1)
    cl = liso(.25, .95, cr + .25 * n2)
    cor = PT.mix(cor, qu, .55 * cl + .12 * liso(.1, .9, -n1))
    h = .25 * n2
    if not F.leve:
        ft = PT.foto(F, "fabric_leather_02", 260)
        d1, d2, val = T.voronoi3(F.P.astype(np.float64), 2.2, 1513)
        po = liso(.16, .02, d2 - d1)
        cor = cor * (1 + .05 * ft + .12 * (val - .5) - .24 * po)[:, None]
        h = h + .08 * ft - .14 * po
    ao = .45 * F.perto + .55 * F.longe
    cor = PT.mix(cor, vi * .6, np.clip(1 - ao, 0, 1) ** 1.2 * .6)
    return PT.saida(cor, np.clip(.56 + .06 * n1 + .04 * n2 - .12 * cl, .42, .8), h)


def sapato(F, nm):
    """Couro escuro, de sebo, e o pó por cima: cheio na sola e no bico, a desaparecer no peito do pé."""
    x, y, z = F.P.T
    le = F.leve
    X = _X(F)
    k = 1. if not le else 2.2
    q = _couro_velho(F, X)
    n, n3 = PT.ruido(X, 24, 1501, 3, texel=F.passo), PT.ruido(X, 7, 1502, 2, texel=F.passo)
    y0 = float(y.min())
    # vincos onde o pé dobra, do peito para os lados
    vi = np.zeros(len(F), np.float32)
    for yc, am in ((y0 + 68, 1.), (y0 + 79, .8), (y0 + 91, .55)):
        vi = np.maximum(vi, am * np.exp(-((y - yc - 4 * np.sin(x * .10 + yc) - .10 * (60 - z)) / (1.3 * k)) ** 2))
    vi = vi * liso(18, 34, z) * liso(.1, .5, F.N[:, 2])
    q["cor"], q["h"] = q["cor"] * (1 - .50 * vi)[:, None], q["h"] - .8 * vi
    # sola: costura e quina
    so = PT.g_(z, 8.5, 1.4 * k) * (np.abs(F.N[:, 2]) < .8)
    baixo = F.N[:, 2] < -.6
    # pó
    bico = liso(y0 + 78, y0 + 4, y + 10 * n)
    po = .84 * liso(36 + 16 * n, 4, z) ** 1.2 + .50 * bico * liso(.0, .7, F.N[:, 2]) + .05 * liso(.2, .9, F.N[:, 2])
    po = np.clip(po * (1 + .30 * n3) , 0, .84) * (1 - .5 * vi) * (1 - .6 * baixo)
    q = empoeirar(F, q, po, f=0.)
    q["cor"], q["h"] = q["cor"] * (1 - .60 * so)[:, None], q["h"] - 1.0 * so
    if not le:                                                # bico esfolado por baixo do pó
        es = liso(.55, 1., n3 + .6 * bico) * bico * liso(-.2, .4, n)
        PT.pinta(q, _p("couro", "quina"), .45 * es)
        q["h"] = q["h"] - .25 * es
    return q


# ==========================================================================
# Pele e cabelo
# ==========================================================================
def _marcos():
    c = I["olho"]["olho_E"][0]
    return dict(olho=(c[0] + .2, c[2] + .3), sobr=1489., boca=(22.5, 1411.6), labio=(2.7, 4.2), palpebra=6.2, cilio=4.0, cilio_b=4.8, fecha=.62, x_orelha=72., frente=-96.,
                cor_labio="#965F50", corado="#A8704F", testa="#BD9172", frio="#94705A", sol=.30, sulco=.45)


def cabeca(F):
    import pecas as PE
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    k = np.where((ax < 6) & (z > 1425) & (z < 1465))[0]
    k = k[np.argmin(y[k])]                                    # ponta do nariz, medida
    M = dict(_marcos(), base=_entre("pele", "base", "crista", .35), queimado=_entre("pele", "base", "vale", .40), nariz=float(z[k]), y_nariz=float(y[k]))
    F.longe = .25 + .75 * F.longe
    q = PT.rosto(F, M)
    n, n2 = PT.ruido(F.P, 24, 1601, 3, texel=F.passo), PT.ruido(F.P, 6, 1602, 2, texel=F.passo)
    fr = liso(M["frente"], M["frente"] - 25, y)
    xo, zo = M["olho"]
    w = 1. if not F.leve else 2.1
    # nariz a descascar
    na = g(z, M["nariz"] + 4, 15) * g(x, 0, 12) * liso(M["y_nariz"] + 14, M["y_nariz"] + 5, y)
    PT.pinta(q, _p("pele", "crista") * 1.12, .42 * na * liso(.05, .4, n2) * (not F.leve))
    # vinco de franzir os olhos à estrada
    L = .8 * sum(g(z, zo + dz + (ax - xo - 15) * dz * .10, .8 * w) for dz in (-4.5, 0, 4)) * liso(xo + 14, xo + 17, ax) * liso(xo + 28, xo + 20, ax)
    L = L + .5 * g(ax, 5.0 + .05 * (z - M["sobr"]), .9 * w) * g(z, M["sobr"] + 1, 6) * fr
    q["cor"], q["h"] = q["cor"] * (1 - .13 * L)[:, None], q["h"] - .22 * L
    # pó da estrada na testa e no lado da cara, limpo onde ela passa a mão
    po = liso(-.1, .7, n) * fr * np.maximum(.8 * g(z, 1512, 14), g(ax, 48, 14) * g(z, 1440, 26))
    PT.pinta(q, _po(), .26 * po)
    q["rug"] = q["rug"] + .10 * po
    # raiz do cabelo: esbatida
    cc = PE.campo_cabelo(F.P / 1000) * 1000
    fi = 0 if F.leve else PT.ruido(np.c_[x, y + z], 1.8, 1603, 1, (1, 6))
    PT.pinta(q, _p("cabelo", "raiz"), .72 * liso(-7, 3, cc + 2.5 * fi))
    q["cor"] = q["cor"] * (1 - .26 * liso(1382, 1356, z))[:, None]      # a cara faz sombra no pescoço
    # menos vermelho: o pescoço e a cara vinham em brasa
    m = q["cor"].mean(1, keepdims=True)
    q["cor"] = (m + (q["cor"] - m) * [.95, .95, .95]) * [1., 1., .96]
    q["rug"] = np.clip(q["rug"] + .02, .5, .80)
    return q


def mao(F, nm):
    q = PT.mao(F, I["junta"], I["ponta"], _entre("pele", "base", "crista", .25), _entre("pele", "base", "vale", .45), .25, homem=False, unha="#BC9478", sujo="#5A4231")
    m = q["cor"].mean(1, keepdims=True)
    q["cor"] = m + (q["cor"] - m) * [.88, .92, .92]
    n = PT.ruido(F.P, 13, 1611, 3, texel=F.passo)
    J = I["junta"]
    po = .30 * liso(-.2, .7, n) * liso(0, .6, F.N[:, 2]) + .22 * liso(J["LeftHandMiddle2"][0] - 10, J["LeftHandMiddle3"][0] + 10, np.abs(F.x))
    return empoeirar(F, q, np.clip(po, 0, .4) * (.8 if not F.leve else .6))


def cabelo(F, nm):
    p = I["p"]["cabelo"]
    b, pt, rz = _p("cabelo", "base"), _p("cabelo", "ponta"), _p("cabelo", "raiz")
    if nm == "sobrancelha":
        return PT.sobrancelha(F, dict(base=p["raiz"], ponta=p["base"], raiz="#2A1D15"))
    if nm == "cabelo_solto":
        return PT.cabelo(F, p, .8)
    le = F.leve
    if nm == "tranca":
        q = PT.cabelo(F, p, 1.25, 1.1)
        esp = np.clip(F.cv[:, 1] / (b[1] * .8), .3, 1.3)      # a espinha das três madeixas, desenhada pelo Modelador
        q["cor"] = q["cor"] * (.52 + .46 * esp)[:, None]
        if le:
            E_ = I["m"]["eixo"] * 1000                        # na leve a trança é um tubo: a espinha das madeixas é toda pintada
            s = (F.x - np.interp(-F.z, -E_[:, 2], E_[:, 0])) / 22
            on = np.cos(2 * np.pi * (F.z - 17 * np.abs(s)) / 40.) * liso(925, 940, F.z)
            ve = liso(.25, .95, -on)
            q["cor"] = q["cor"] * (1.10 - .62 * ve - .18 * np.exp(-(s / .16) ** 2))[:, None]
            q["h"] = q["h"] + 2.6 * on
        q["rug"] = np.clip(q["rug"] - .05, .5, .8)
        return empoeirar(F, q, .22 * liso(1150, 900, F.z))
    # calota: o fio sai do começo da risca, abre pelos lados da cabeça e fecha na raiz da trança (meridianos entre os dois polos)
    import pecas as PE
    x, y, z = (PE.ref(F.P / 1000) * 1000).T
    ce, po = np.array([0, -32., 1440.]), np.array([0, 46., 1412.])
    ax = (po - ce) / np.linalg.norm(po - ce)
    e2 = np.cross(ax, [1., 0, 0])
    dd = F.P - ce
    a, t = np.arctan2(dd[:, 0], dd @ e2) * 78, dd @ ax
    a = a + 1.5 * PT.ruido(np.c_[a, t], 38, 1621, 2)
    Q = np.c_[a, t].astype(np.float32)
    k = 1. if not le else 3.4
    f1, f2, f3 = PT.ruido(Q, 1.9 * k, 1622, 1, (1, 40)), PT.ruido(Q, 5. * k, 1623, 1, (1, 26)), PT.ruido(Q, 15., 1624, 2, (1, 8))
    junto = liso(6, 34, np.hypot(dd[:, 0], dd @ e2))         # na raiz da trança os riscos apertam-se: some o contraste, senão faz estrela
    f1, f2, f3 = (w * (.25 + .75 * junto) for w in (f1, f2, f3))
    f = .42 * f1 + .46 * f2 + .40 * f3 if not le else .9 * f1 + .4 * f2 + .2 * f3
    cor = PT.mix(np.broadcast_to(rz * .85, (len(F), 3)), b * .92, liso(-.70, .45, f))
    cor = PT.mix(cor, pt, .50 * liso(.30, 1.05, f))
    ri = np.exp(-((x - 6) / (3.4 if not le else 6)) ** 2) * liso(-20, -60, y) * (z > 1660)
    cor = PT.mix(cor, _entre("pele", "base", "vale", .5), .45 * np.exp(-((x - 6) / 1.3) ** 2) * (ri > .05) * (not le))
    cor = cor * (1 - .52 * ri * (1 if le else .75))[:, None]
    alto = liso(1690, 1745, z)                                # o sol queima o alto; a testa e as têmporas ganham pó
    cor = PT.mix(cor, pt, .10 * alto)
    ao = .45 * F.perto + .55 * F.longe
    cor = PT.mix(cor, rz * .5, np.clip(1 - ao, 0, 1) ** 1.2 * .6)
    q = PT.saida(cor * [.97, .92, .82], np.clip(.72 - .10 * liso(.1, .9, f), .5, .85), .40 * f1 + .75 * f2 + .8 * f3 - 1.2 * ri)
    PE_f = PE.campo_cabelo(F.P / 1000) * 1000
    return empoeirar(F, q, .12 * liso(26, 4, PE_f) * (y < 0))


# ==========================================================================
# Canudo, correia e faca: o desenho é o de Props; aqui mudam o valor, o brilho e a matéria
# ==========================================================================
def prop(nm, F, c):
    import props as PR
    cor, rug, met, h = getattr(PR, "pintor_" + nm)(c)
    q = PT.saida(cor, rug, h, met)
    q = dict(canudo=canudo, correia=correia, faca=faca)[nm](F, c, q, PR)
    if nm != "faca":
        ao = .45 * F.perto + .55 * F.longe
        q["cor"] = PT.mix(q["cor"], q["cor"] * .42, np.clip(1 - ao, 0, 1) * .55)
    return q


def _couro_dela(F, L, q, m):
    """Poro e vinco no couro das tampas e da correia."""
    n1, n2 = PT.ruido(L, 34, 1701, 2), PT.ruido(L, 9, 1702, 3, texel=F.passo)
    if not F.leve:
        d1, d2, val = T.voronoi3(L.astype(np.float64), 2.0, 1703)
        po = liso(.16, .02, d2 - d1) * m
        q["cor"] = q["cor"] * (1 + (.12 * (val - .5)) * m - .28 * po)[:, None]
        q["h"] = q["h"] - .15 * po
    q["cor"] = np.where(m[:, None], q["cor"] * [.88, .84, .82], q["cor"])
    q["rug"] = np.where(m, np.clip(q["rug"] + .04 + .05 * n1, .40, .85), q["rug"])
    return n1, n2


def canudo(F, c, q, PR):
    L, le = c["loc"].astype(np.float32), F.leve
    w = c["mat"] == "couro"
    k = ~w
    z, a = L[:, 2], np.arctan2(L[:, 1], L[:, 0])
    n1, n2 = _couro_dela(F, L, q, w & (c["zona"] != PR.ZONAS["lacre"]) & (c["zona"] != PR.ZONAS["cordel"]))
    # cana: palha seca, manchada, com a pele encerada só onde a mão a apanha; o resto já está baço
    q["cor"] = np.where(k[:, None], q["cor"] * [1.03, .97, .90], q["cor"])
    pega = np.exp(-((z + 20) / 95) ** 2) * liso(-.6, .4, np.cos(a) + .3 * n1)
    ma = liso(.15, .85, PT.ruido(L, 42, 1711, 3, (1, 1, 1.8), F.passo) + .3 * n2)
    q["cor"] = PT.mix(q["cor"], _p("cana", "vale"), .34 * ma * k)
    q["cor"] = PT.mix(q["cor"], _p("cana", "crista"), .22 * pega * k)
    if le:                                                    # os dois nós, largos o bastante para um ponto de 5 mm
        for zn in PR.NOS:
            q["cor"] = q["cor"] * (1 - .50 * np.exp(-((z - zn - 6) / 4.5) ** 2) * k + .14 * np.exp(-((z - zn + 5) / 6) ** 2) * k)[:, None]
    if not le:
        ra = np.exp(-(PT.ruido(np.c_[a * 33, z], 9, 1712, 1, (1, 34)) / .045) ** 2) * liso(.1, .5, n1)      # racha seca, ao comprido
        q["cor"], q["h"] = q["cor"] * (1 - .50 * ra * k)[:, None], q["h"] - .5 * ra * k
    q["rug"] = np.where(k, np.clip(q["rug"] + .10 + .10 * ma - .10 * pega, .40, .72), q["rug"])
    po = .34 * liso(-150, -290, z + 18 * n1) + .12 * liso(-.2, .6, n1)
    return empoeirar(F, q, po)


def correia(F, c, q, PR):
    L = c["loc"].astype(np.float32)
    n1, n2 = _couro_dela(F, L, q, np.ones(len(F), bool))
    q["rug"] = np.maximum(q["rug"] + .14, .60)
    u = np.abs(c["rel"][:, 0])
    k = 1. if not F.leve else 2.
    topo = c["zona"] == PR.ZONAS["correia"]
    PT.pinta(q, _p("couro", "quina"), .55 * liso(8.5 - .8 * k, 11, u + n2) * topo)      # beiras raspadas
    mao_ = np.exp(-(np.linalg.norm(F.P - [52, -172, 1175], axis=1) / 60) ** 2)      # onde a mão a segura sempre
    q["cor"] = q["cor"] * (1 - .14 * mao_)[:, None]
    q["rug"] = np.clip(q["rug"] - .16 * mao_, .42, .88)
    return empoeirar(F, q, .12 * liso(-.1, .7, n1))


def faca(F, c, q, PR):
    """Lâmina de mato: corpo com a casca preta da forja, bisel de pedra acetinado, fio claro e estreito. O brilho vem do reflexo quebrado
    pelos riscos e pela batida, e não de pintar branco."""
    L, zn, Z = c["loc"].astype(np.float32), c["zona"], PR.ZONAS
    le = F.leve
    w = c["mat"] == "ferro"
    n1, n2 = _couro_dela(F, L, q, ~w & (zn != Z["cordao"]))
    y, z = L[:, 1], L[:, 2]
    yf = -27.0 + 3.2 * np.exp(-((z - 158) / 30) ** 2) + 7.0 * np.clip((z - (PR.PONTA - 26)) / 26, 0, 1) ** 2
    d = np.maximum(y - yf, 0)
    dorso = zn == Z["dorso"]
    m1, m2, m3 = PT.ruido(L, 26, 1721, 3, texel=F.passo), PT.ruido(L, 9, 1722, 2, texel=F.passo), PT.ruido(L, 3.2, 1723, 2, texel=F.passo)
    e = 1. if not le else 1.25
    bis = liso(17 * e, 13.5 * e, d + 1.6 * m2) * ~dorso
    fi = liso(5.2 * e, 3.4 * e, d + .8 * m2) * ~dorso
    clar = liso(-.1, .8, m1 + .35 * m2 + .45 * liso(120, 250, z))      # clareira: a casca saiu com o uso
    co = PT.mix(np.broadcast_to(_p("ferro", "vale"), (len(F), 3)), _p("ferro", "base"), .20 + .60 * clar)
    co = PT.mix(co, _entre("ferro", "base", "fio", .14), bis)
    co = PT.mix(co, _entre("ferro", "base", "fio", .48), fi)
    co = PT.mix(co, _entre("ferro", "base", "fio", .15), .6 * dorso)
    ru = .60 - .10 * clar
    ru = ru * (1 - bis) + .47 * bis
    ru = ru * (1 - fi) + .39 * fi + .04 * m2
    h = (1.0 * PT.ruido(L, 17, 1724, 1) + .10 * m3) * (1 - bis) - .5 * np.exp(-((d - 15.5) / 1.2) ** 2) * ~dorso
    if le:
        h = 1.4 * PT.ruido(L, 34, 1724, 1) * (1 - .6 * fi)
    else:
        r1 = PT.ruido(np.c_[z + .35 * y, y], 1.5, 1725, 1, (1, 14)) + .6 * PT.ruido(np.c_[z - .2 * y, y], 3.6, 1726, 1, (1, 9))      # pedra, de través
        r2 = PT.ruido(np.c_[y, z], 1.7, 1727, 1, (1, 24))                                                        # uso, ao comprido
        co = co * (1 + (.13 * r1 * bis + .10 * r2 * (1 - bis)))[:, None]
        ru = ru + .05 * r1 * bis + .04 * r2 * (1 - bis)
        h = h + .12 * r1 * bis + .10 * r2 * (1 - bis) + .5 * PT.ruido(L, 20, 1728, 1) * bis      # o bisel feito à mão nunca é plano
    # ferrugem rasa junto do cabo e em pintas; seiva seca no corpo
    fe = liso(.05, .95, .30 * m2 + .35 * m1 + .12 * m3 + 1.15 * liso(118, 58, z) - .30) * (1 - .8 * bis)
    fc = PT.mix(np.broadcast_to(_p("couro", "vinco"), (len(F), 3)), _entre("couro", "base", "quina", .5) * [.96, 1., .92], liso(-.4, .7, m2))      # castanha e contínua: vermelha e em pingos parecia sangue
    co = PT.mix(co, fc, .72 * fe)
    me = (.95 - .10 * (1 - bis) * (1 - clar)) * (1 - .85 * fe)
    q["cor"] = np.where(w[:, None], co, q["cor"])
    q["rug"] = np.where(w, np.clip(ru + (.88 - ru) * fe, .32, .92), q["rug"])
    q["met"], q["h"] = np.where(w, me, 0), np.where(w, h + .15 * m3 * fe, q["h"])
    return q


# ==========================================================================
def peca(nm, F):
    if nm in ("capinha", "capinha_beira", "capinha_avesso"):
        return capinha(F, nm)
    if nm == "capinha_nos":
        return nos(F, nm)
    if nm == "saia":
        return saia(F, nm)
    if nm == "saia_avesso":
        q = _burel_saia(F, np.full(len(F), -.2, np.float32), True, True)
        return empoeirar(F, q, .42 * liso(540, 430, F.z))
    if nm in ("saia_corpo", "saia_cintura"):
        return corpete(F, nm)
    if nm == "cinta":
        return cinta(F, nm)
    if nm[:5] == "calca":
        return calca(F, nm)
    if nm == "gola" or nm[:5] == "manga" or nm[:6] == "cordao" or nm[:7] == "atadura":
        return linho(F, nm)
    if nm == "tranca_fio":
        return fio(F, nm)
    if nm[:6] == "sapato":
        return sapato(F, nm)
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        F = F.so(np.ones(len(F), bool))
        F.leve = False                                        # a íris dela é escura: aumentada, como na leve dos outros, enchia o olho de preto
        return PT.olho(F, np.array(c) - [0, 0, .3], r, I["p"]["olhos"]["base"], (-.27, .24))
    if nm[:3] == "mao":
        return mao(F, nm)
    if nm in ("cabelo", "cabelo_solto", "sobrancelha", "tranca"):
        return cabelo(F, nm)
    if nm == "alfinete":
        q = PT.saida(np.broadcast_to(_p("cana", "vale"), (len(F), 3)) * (.95 + .22 * PT.ruido(F.P, 2.4, 1801, 1, (6, 1, 1)))[:, None], .55, 0.)
        return q
    if nm == "forro":
        return forro(F, np.array(F.nomes)[F.sup])
    raise ValueError(f"peça sem material: {nm}")


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * .6, .95)
    f = np.full(len(F), -.3, np.float32)
    for x in np.unique(s):
        k = s == x
        g = x.split("__")[0]
        G = F.so(k)
        if g == "capinha":
            b = _barro("avesso")
            r = la_pisada(G, b, b * .55, b * 1.1, f[k], 1.)
        elif g == "saia":
            r = _burel_saia(G, f[k], True, True)
        elif g in ("calca", "linho"):
            b = _p(g, "vale")
            r = PT.pano(G, b, b * .6, b * 1.15, 1.8, "sarja", .95, .08, .2, .04, None, 274, f[k])
        else:
            continue
        for a in q:
            q[a][k] = r[a]
    return q


# ==========================================================================
# Etapa `base` e variações
# ==========================================================================
def base(versao):
    """A etapa `base` do comum lê, em cada prop, o osso de cada face (serve aos dedais); a correia dela tem os pesos na malha e não no
    objeto, e a leitura parava ali. Aqui os props vão sem o objeto, que nenhum pintor dela usa."""
    modelo = MT._modelo

    def sem_objeto(slug):
        X, PZ = modelo(slug)
        gerar = X.gerar

        def g(*a, **k):
            r = gerar(*a, **k)
            for _, _, p in r[2].props:
                p["ob"] = None
            return r
        X.gerar = g
        return X, PZ
    MT._modelo = sem_objeto
    MT.base(SLUG, versao)


def variar(versao, capinha_, saia_, cabelo_, fio_, saida):
    """A conta que o jogo faz com a máscara: vermelho, verde e azul escolhem o tom; branco (os três) é o fio da trança."""
    from PIL import Image
    tons = json.loads((AQUI / "design.json").read_text(encoding="utf-8"))["variacoes"]["tons"]
    c = T.linear(np.asarray(Image.open(MT.imagem(MT.mapas(SLUG, versao), "cor")).convert("RGB"), np.float32) / 255)
    m = np.asarray(Image.open(AQUI / f"{MT.nome(SLUG, versao)}_mascara.png").convert("RGB"), np.float32) / 255
    br = m.min(-1)
    for i, (k, t) in enumerate((("tom_capinha", capinha_), ("tom_saia", saia_), ("tom_cabelo", cabelo_))):
        c = c * (1 + ((m[..., i] - br)[..., None]) * (np.float32(tons[k][t]) - 1))
    c = c * (1 + br[..., None] * (np.float32(tons["tom_fio"][fio_]) - 1))
    Image.fromarray((np.clip(T.srgb(np.clip(c, 0, 1)), 0, 1) * 255 + .5).astype(np.uint8)).save(saida, quality=92, subsampling=0, optimize=True)


if __name__ == "__main__":
    {"base": base, "variar": variar}[sys.argv[1]](*sys.argv[2:])
