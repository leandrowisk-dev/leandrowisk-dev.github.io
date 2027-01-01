"""Cena comum às três propostas do Caçador: cabeça viva, cabelo e barba, luz, chão, fotografias, contornos e folha de prova."""
import math
import pathlib

import numpy as np

import homem as Hm
import base as Ba
import cabelo as H
import cena as Z
import comum as K
import couros
from base import C, gauss, liso, ruido, unit
from homem import A3, B, Corpo

AQUI = pathlib.Path(__file__).resolve().parent
NEVOA, NOITE = "#525A69", "#1E2128"
K.NEVOA, K.NOITE, Z.NEVOA = NEVOA, NOITE, NEVOA
CONTRA = "#D5D0E2"
MIRA = 8.5                                                               # distância da câmera grande (m)


# --------------------------------------------------------------------------
# Cabeça
# --------------------------------------------------------------------------
BOCA, NARIZ = 1656., 1684.


def cara(f, olhar):
    """Pele da cabeça e do pescoço, com rugas, vento no nariz e sombra de barba; olhos virados para o alvo."""
    import bpy
    ps = f.pose
    q0 = ps.V0 * 1000
    F = ps.F[(ps.mi == 0) & (q0[:, 2] > 1530)[ps.F].all(1) & (np.abs(q0[:, 0]) < 130)[ps.F].all(1)]
    us, inv = np.unique(F, return_inverse=True)
    F = inv.reshape(-1, 3)

    def densa(V):
        o = Z.malha("_d", V, F, None)
        m = o.modifiers.new("s", "SUBSURF")
        m.levels = m.render_levels = 2
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        X = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", X)
        me.calc_loop_triangles()
        G = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", G)
        bpy.data.objects.remove(o, do_unlink=True)
        return X.reshape(-1, 3), G.reshape(-1, 3)
    V, G = densa(ps.pele()[us])
    V0, _ = densa(ps.V0[us])
    q = V0 * 1000
    ol = np.unique(ps.F[ps.mi == 1])
    olhos = q0[ol]
    ce = {k: olhos[olhos[:, 0] * k > 0].mean(0) for k in (-1, 1)}
    ax = np.abs(q[:, 0])
    x, z = ax - ce[1][0], q[:, 2] - ce[1][2]
    fr = liso(-60, -100, q[:, 1]) * (q[:, 2] > 1600)
    e = lambda x0, z0, a, b: np.exp(-((x - x0) / a) ** 2 - ((z - z0) / b) ** 2)  # noqa: E731
    tr = lambda v, w: np.exp(-(v / w) ** 2)  # noqa: E731
    d = np.min([np.linalg.norm(q - ce[k], axis=1) - np.linalg.norm(olhos[olhos[:, 0] * k > 0] - ce[k], axis=1).max() for k in (-1, 1)], 0)
    som = fr * np.clip(.9 * liso(2.4, .4, d) + .55 * e(0, 1, 21, 13) + .45 * e(-10, -15, 12, 5), 0, 1)
    ru = np.zeros(len(q))
    for k, z0 in enumerate((34, 44, 54)):
        ru += tr(z - z0 - 2.5 * np.sin(q[:, 0] / 13. + k) + .0018 * q[:, 0] ** 2, 1.1) * liso(52, 26, ax) * .5
    for x0 in (5, -6):
        ru += .8 * tr(q[:, 0] - x0 - .08 * (z - 14), 1.1) * liso(4, 9, z) * liso(30, 18, z)
    for a in (-24, -4, 16, 34):
        dx, dz = x - 21, z + 1
        an, rr = np.degrees(np.arctan2(dz, dx)), np.hypot(dx, dz)
        ru += .8 * tr((an - a) * rr / 57, .9) * liso(3, 6, rr) * liso(22, 11, rr) * (dx > 0)
    ru *= fr
    rub = fr * np.clip(.7 * e(8, -30, 20, 15) + .8 * np.exp(-(ax / 12) ** 2 - ((q[:, 2] - NARIZ) / 14) ** 2), 0, 1)
    lab = fr * liso(1.15, .8, np.sqrt((q[:, 0] / 25.) ** 2 + ((q[:, 2] - BOCA) / 7.) ** 2))
    V = V - C.normais(V, G) * (ru * .0004)[:, None]
    f.panos.append(("pele", V, G, "pele", dict(loc=V0, rubor=rub, labio=lab, sombra=som, ruga=ru, barba=_barba(q)), 0))
    alvo = ps.R["Head"].T @ unit(np.asarray(olhar, float) - ps.p["Head"])
    Fo = np.searchsorted(ol, ps.F[ps.mi == 1])
    di = unit(olhos - np.where(olhos[:, :1] > 0, ce[1], ce[-1]))
    ang = np.degrees(np.arccos(np.clip(di @ alvo, -1, 1)))
    f.panos.append(("olho", ps.pele()[ol], Fo, "olho", dict(loc=ps.V0[ol], iris=ang / 25.), 2))


def _barba(q):
    """Onde cresce barba (0 a 1), em descanso (mm)."""
    ax, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
    topo = np.interp(ax, [0, 26, 34, 52, 72, 90], [1678, 1676, 1656, 1664, 1700, 1725])
    w = liso(0, -9, z - topo + 3 * ruido(np.asarray(q, np.float32), 16, 501)) * liso(1596, 1612, z + .25 * (y + 140)) * (y < -44)
    boca = np.sqrt((ax / 27.) ** 2 + ((z - BOCA) / 8.) ** 2)
    return w * liso(.85, 1.15, boca)


def _raizes(n, peso, sem):
    V0, F, *_, mi = B.descanso()
    V = V0 * 1000
    F = F[mi == 0]
    c = V[F].mean(1)
    F = F[(c[:, 2] > 1580) & (np.abs(c[:, 0]) < 110)]
    a, b, d = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    w = np.linalg.norm(np.cross(b - a, d - a), axis=1)
    rg = np.random.default_rng(sem)
    i = rg.choice(len(F), n * 5, p=w / w.sum())
    u, v = rg.random((2, n * 5))
    m = u + v > 1
    u[m], v[m] = 1 - u[m], 1 - v[m]
    P = a[i] + (b - a)[i] * u[:, None] + (d - a)[i] * v[:, None]
    return P[peso(P) > rg.random(len(P))][:n], rg


def _couro_cabeludo(P):
    d = P - A3(0, -50, 1745)
    fi = np.degrees(np.arctan2(np.abs(d[:, 0]), -d[:, 1]))
    z = np.interp(fi, [0, 22, 34, 48, 62, 76, 92, 112, 130, 180], [1797, 1796, 1802, 1786, 1752, 1716, 1752, 1716, 1660, 1632])
    ore = (np.abs(P[:, 0]) > 76) & (P[:, 2] < 1752) & (P[:, 1] > -64) & (P[:, 1] < 0)
    return liso(-2, 7, P[:, 2] - z - 4 * ruido(P.astype(np.float32), 22, 502)) * ~ore


def _cresce(P, rg, direcao, comp, alto, passos, junto=.20, sem=7):
    """Fios que saem da raiz e deitam pela direção pedida, a `alto` da pele; madeixas andam juntas."""
    pe = Corpo(0, "cabeca")
    g = lambda X: unit(np.stack([pe.h((X + e).astype(np.float32)) - pe.h((X - e).astype(np.float32)) for e in np.eye(3) * 3], 1))  # noqa: E731
    X = [P - g(P) * 1.0]
    ds = comp / (passos - 1)
    bal = np.stack([ruido(P.astype(np.float32), 15, sem + k) for k in range(3)], 1) * junto + rg.normal(0, .07, P.shape)
    for i in range(1, passos):
        p = X[-1]
        n = g(p)
        t = i / (passos - 1)
        d = direcao(p) + bal
        d = d - n * (d * n).sum(1, keepdims=True)
        hh = pe.h(p.astype(np.float32))
        al = alto * np.sin(min(1, t * 1.6) * math.pi / 2)
        d = unit(unit(d) + n * np.clip((al - hh) / 5., -.5, 1.1)[:, None])
        X.append(p + d * ds[:, None])
    return np.stack(X, 1)


def sobrancelhas(f):
    lv = lambda Y: f.leva("Head", Y.reshape(-1, 3)).reshape(Y.shape)  # noqa: E731
    X = H.pelos_da_cara(f.pose)
    H.poe(Z, "sobrancelha", lv(X), np.random.default_rng(2).uniform(0, .5, len(X)), r=.00024, afina=.2)


def cabelo_e_barba(f):
    lv = lambda Y: f.leva("Head", Y.reshape(-1, 3)).reshape(Y.shape)  # noqa: E731
    P, rg = _raizes(17000, _couro_cabeludo, 11)
    cima = liso(1690, 1830, P[:, 2])
    comp = 26 + 46 * cima + rg.uniform(-5, 7, len(P))
    dr = lambda p: np.stack([p[:, 0] * .004 + .15 * np.sign(p[:, 0]), 1 - .95 * liso(-15, 40, p[:, 1]), .10 - 1.1 * np.maximum(liso(1790, 1700, p[:, 2]), liso(0, 50, p[:, 1]))], 1)  # noqa: E731
    X = _cresce(P, rg, dr, comp, 3.5 + 7.5 * cima + 2.5 * ruido(P.astype(np.float32), 24, 503), 13, .26)
    gris = liso(1815, 1700, P[:, 2]) * liso(70, -50, P[:, 1]) * .62 + .14
    H.poe(Z, "cabelo", lv(X), rg.beta(2, 1.6, len(P)), np.repeat(gris[:, None], 13, 1), r=.00030)
    P, rg = _raizes(9000, _barba, 12)
    dr = lambda p: np.stack([p[:, 0] * .006, np.full(len(p), -.25) + .5 * liso(50, 80, np.abs(p[:, 0])), np.full(len(p), -1.0)], 1)  # noqa: E731
    X = _cresce(P, rg, dr, rg.uniform(11, 18, len(P)), 4.5 + 0 * P[:, 0], 9, .30, 17)
    gris = .30 + .5 * gauss(np.abs(P[:, 0]) - 20, 12) * (P[:, 2] < 1655)
    H.poe(Z, "barba", lv(X), rg.beta(2, 1.6, len(P)), np.repeat(gris[:, None], 9, 1), r=.00028)


# --------------------------------------------------------------------------
# Luz
# --------------------------------------------------------------------------
def luzes(az, onde=(0, 0, 0), k=1.0, so=None, contra=1.0):
    """Principal neutra; duas contraluzes de prata que desenham braços e pernas; enchimento baixo à frente para abrir o couro."""
    d, f = K.direitos(az)
    p = Z.Vector(tuple(A3(*onde) + [0, 0, 1.1]))
    v = lambda x, y, z: p + Z.Vector(tuple(d * x + f * y + A3(0, 0, z)))  # noqa: E731
    o = [Z.luz("AREA", v(-2.5, -3.5, 2.7), p + Z.Vector((0, 0, .15)), 300 * k, 1.2, Z.lin("#F2EEE8")),
         Z.luz("AREA", v(2.8, 2.7, 2.2), p, 620 * k * contra, 1.1, Z.lin(CONTRA)),
         Z.luz("AREA", v(-3.0, 2.5, 1.8), p, 470 * k * contra, 1.1, Z.lin(CONTRA)),
         Z.luz("AREA", v(1.8, -4.4, -.2), p, 60 * k, 2.8, Z.lin("#E4E2EC"))]
    if so is not None:
        for x in o:
            x.light_linking.receiver_collection = so
    return o


def luar_perto(f, p, n, watts, tam=.03):
    """Luz fraca à frente de um corte: risca a roupa até uns 300 mm."""
    f.luzes.append((Z.Vector(tuple(np.asarray(p, float) + np.asarray(n, float) * .05)), watts, tam, couros.LUAR))


def cena(figura, aceso=True, **k):
    """figura(**k) -> Figura; devolve-a já montada."""
    Z.limpar()
    Z.NEVOA = NEVOA
    couros.materiais()
    f = figura(**k)
    f.monta(Z)
    if not aceso:
        couros.apaga()
        Z.tirar("luz_fogo")
    Z.bpy.context.view_layer.update()
    return f


def figs():
    return [o for o in Z.bpy.data.objects if o.name.startswith("fig_")]


def grande(arq, az, px, am, costas=(-1.06, .30), vira=180., centro=(-.53, .95), fov=15.0, el=4, k=1.0):
    """Frente e costas na mesma imagem, quase à mesma escala, cada uma com a sua luz."""
    d, fu = K.direitos(az)
    onde = d * costas[0] + fu * costas[1]
    K.atras = lambda P: onde                                               # aplana o chão também debaixo da segunda figura
    K.chao(Z, None)
    fr = figs()
    lu = [o for o in Z.bpy.data.objects if o.name.startswith("luz_fogo")]
    cop = K.copia(Z, onde, vira)
    ch = [o for o in Z.bpy.data.objects if o.name.startswith("chao")]
    del lu
    luzes(az, k=k, so=K.colecao("frente", fr + ch))
    luzes(az, onde, k, K.colecao("tras", [o for o in cop if o.type != "LIGHT"]))
    Z.ambiente("#8A90A2", .24, NEVOA, NOITE)
    al = Z.Vector(tuple(d * centro[0] + A3(0, 0, centro[1])))
    Z.camera(al + Z.orbita(az, el, MIRA), al, fov=fov)
    Z.render(arq, px, am, .25)


def sozinho(arq, az, px, am, el=5, alvo=(0, 0, .97), fov=14.5, k=1.0, com_chao=True, contra=1.0, dist=8.5):
    Z.tirar("luz")
    if com_chao and "chao" not in Z.bpy.data.objects:
        K.atras = lambda P: A3(0, 0, 0)
        K.chao(Z, None)
    luzes(az, k=k, contra=contra)
    Z.ambiente("#8A90A2", .24, NEVOA, NOITE)
    al = Z.Vector(tuple(map(float, alvo)))
    Z.camera(al + Z.orbita(az, el, dist), al, fov=fov)
    Z.render(arq, px, am, .25)


def contorno(arq, az, el):
    for n in ("chao", "chao_pedras"):
        if n in Z.bpy.data.objects:
            Z.bpy.data.objects[n].hide_render = True
    K.recorte(Z, arq, az, el)
    for n in ("chao", "chao_pedras"):
        if n in Z.bpy.data.objects:
            Z.bpy.data.objects[n].hide_render = False


def vizinhos(trab):
    """Os três já prontos, à mesma escala: frente e câmera do jogo."""
    for slug in ("venancio-cardo", "cavaleiro-da-morte", "bruxa-do-fogo"):
        if (trab / f"v_{slug}j.png").exists():
            continue
        Z.limpar()
        Z.mat_negro()
        Z.personagem(slug, "idle-loop", .3, (0, 0, 0), 0)
        for s, az, el in (("", 20, 5), ("j", 200, 42)):
            K.recorte(Z, trab / f"v_{slug}{s}.png", az, el)


def halo(orig, dest, forca=.30, vinheta=.20):
    """Brilho curto só no luar e beiras mais escuras."""
    from PIL import Image
    from scipy import ndimage as ndi
    a = np.asarray(Image.open(orig).convert("RGB")).astype(np.float32) / 255
    h, w, _ = a.shape
    m = np.clip((a.min(-1) - .74) / .2, 0, 1)
    b = sum(p * ndi.gaussian_filter(m, k * h) for k, p in ((.0035, .5), (.010, .6)))
    a = 1 - (1 - a) * (1 - np.clip(b * forca, 0, .6)[..., None] * np.array([.86, .82, 1.0]))
    y, x = np.mgrid[0:h, 0:w]
    r = np.hypot((x / w - .5) * 1.25, (y / h - .5) * 1.1)
    a *= (1 - vinheta * np.clip((r - .30) / .45, 0, 1) ** 1.6)[..., None]
    im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
    im.save(dest)
    return im


def folha_prova(trab, dest, quadros, com_contorno=True):
    """quadros: (ficheiro, legenda, largura, altura, x, y). O quadro dos contornos é o último: (None, legenda, l, a, x, y)."""
    from PIL import Image, ImageDraw
    import folha
    L = max(q[4] + q[2] for q in quadros) + 18
    A = max(q[5] + q[3] for q in quadros) + 18
    T = Image.new("RGB", (L, A), folha.FUNDO)
    d = ImageDraw.Draw(T)
    for arq, leg, l, a, x, y in quadros:
        if arq:
            T.paste(folha.recorta(Image.open(trab / arq).convert("RGB"), l, a), (x, y))
            d.text((x + 16, y + 12), leg, font=folha.letra(24), fill=folha.CLARO)
            continue
        M = np.full((a, l), 255, np.uint8)
        esc = 64 / (1.90 / 2.9 * 720)
        for li, s in enumerate(("", "j")):
            for c, q in enumerate(("v_venancio-cardo", "c", "v_cavaleiro-da-morte", "v_bruxa-do-fogo")):
                g = Image.open(trab / f"{q}{s}.png").convert("L")
                n = round(g.width * esc)
                b = np.asarray(g.resize((n, n), Image.LANCZOS))
                i, j = np.where(b < 200)
                b = b[max(i.min() - 1, 0):i.max() + 2, max(j.min() - 1, 0):j.max() + 2]
                for im, cx, ba in ((b, l * (c + .5) / 4 + (li * 2 - 1) * 42, 140), (np.kron(b, np.ones((4, 4), np.uint8)), l * (c + .5) / 4, (450, 760)[li])):
                    h, w = im.shape
                    x0, y0 = int(cx - w / 2), int(ba - h)
                    M[y0:y0 + h, x0:x0 + w] = np.minimum(M[y0:y0 + h, x0:x0 + w], im)
        T.paste(Image.fromarray((M[..., None] / 255. * np.array([0xE9, 0xE6, 0xDE])).astype(np.uint8)), (x, y))
        d.text((x + 16, y + 12), leg, font=folha.letra(24), fill="#15171D")
    folha.grava(T, dest, 2.6e6)


# --------------------------------------------------------------------------
# O programa das propostas 2 e 3
# --------------------------------------------------------------------------
def programa(n, figura, az, az_c, alvo=(0, 0, .97), retrato=(24, 5, (0, 0, 1.45), 6.6), perto=(), legenda="de perto"):
    """perto: (nome, azimute, elevação, alvo, campo) de cada pormenor de trabalho."""
    import argparse
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--so", nargs="*", default=["grande", "jogo", "contorno", "apagada", "retrato", "vizinhos", "prancha"])
    a.add_argument("--amostras", type=int, default=40)
    a.add_argument("--escala", type=float, default=1.0)
    a = a.parse_args()
    trab = pathlib.Path(a.trab)
    trab.mkdir(parents=True, exist_ok=True)
    k, am = a.escala, a.amostras
    px = lambda x, y: (int(x * k), int(y * k))  # noqa: E731
    if {"previa", "perto", "jogo", "contorno", "retrato"} & set(a.so):
        cena(figura)
    if "previa" in a.so:
        for q, z, el in (("a", az, 5), ("b", az_c, 5), ("c", 285, 5)):
            sozinho(trab / f"p_{q}.png", z, px(760, 1100), am, el, alvo, 14.5)
    if "perto" in a.so:
        for q, z, el, al, fov in perto:
            sozinho(trab / f"z_{q}.png", z, px(1000, 1000), am, el, al, fov)
    if "jogo" in a.so:
        sozinho(trab / "jogo.png", az_c, px(1010, 770), am, 42, (0, 0, .90), 8.8, dist=14)
    if "retrato" in a.so:
        z, el, al, fov = retrato
        sozinho(trab / "retrato.png", z, px(640, 800), am, el, al, fov)
    if "contorno" in a.so:
        contorno(trab / "c.png", az, 5)
        contorno(trab / "cj.png", az_c, 42)
    if "apagada" in a.so:
        cena(figura, aceso=False)
        grande(trab / "apagada.png", az, px(1010, 770), am, vira=az - az_c)
    if "grande" in a.so:
        cena(figura)
        grande(trab / "grande.png", az, px(2300, 1800), am, vira=az - az_c)
    if "vizinhos" in a.so:
        vizinhos(trab)
    if "prancha" in a.so:
        import folha
        folha.grava(halo(trab / "grande.png", trab / "_grande.png"), AQUI / f"proposta_{n}.png", 4.8e6)
        V, L = 18, 1010
        folha_prova(trab, AQUI / f"prova_{n}.jpg", [
            ("jogo.png", "câmera do jogo, 42°, costas", L, 770, V, V), ("apagada.png", "luar apagado", L, 770, 2 * V + L, V),
            ("retrato.png", legenda, 640, 800, V, 2 * V + 770), (None, "64 px: Venâncio, Caçador, Cavaleiro, Bruxa", 2 * L + V - 640 - V, 800, 2 * V + 640, 2 * V + 770)])
