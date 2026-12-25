"""Matraca (design-armas-novas.md, secção 2): duas tábuas que se abrem em V. Uma malha para os seis níveis.

  python3 kits/matraca.py --base <base.blend> --campos <pasta>          kits/glb/arma_matraca_t1.glb, pintada
  python3 kits/matraca.py --osso                                        o osso `sec_matraca_1` nos dois corpo.glb (uma vez)
  python3 kits/matraca.py --leve --campos <pasta> --receitas <pasta>    kits/glb_leve/arma_matraca_t1.glb e niveis/arma_matraca_*

Desenho em mm, no referencial da pega: z 0 = meio da pega, +z = ponta, -y = frente, +x = lado do corpo. A tábua de trás, os botões e o elo do
meio vão no osso `sec_matraca_1` (pino em (0, 9, 95)); o resto na mão. O X do osso aponta para -x da arma: **ângulo positivo abre**.
A malha é feita, pintada e assada ABERTA (senão as faces de dentro nasciam pretas e a leve deitava-as fora) e fecha-se ao gravar.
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
import gadanha as GA  # noqa: E402

NOME, OSSO, MAO = "arma_matraca_t1", "sec_matraca_1", "mixamorig:RightHand"
PINO, ABERTA = (9.0, 95.0), 62.0                                            # (y, z) do eixo; graus em que se trabalha
MEIA, BASE, ALTO, CANTO = 65.0, 102.0, 395.0, 40.0                          # tábua: meia largura, pé, topo, raio dos cantos de cima
DENTRO, FORA = {"fixa": 7.5, "bate": 9.5}, {"fixa": -7.5, "bate": 24.5}     # y das faces
BOTOES = ((-36, 160), (36, 160), (0, 245), (-36, 330), (36, 330))
NERVOS = (188.0, 306.0)
LUZ = {5: ("#3DFFC4", 3.0), 6: ("#9A4DFF", 3.5)}


# ==========================================================================
# Forma: cada peça é (nome, superfície, vértices em mm com a matraca fechada, triângulos, vai no osso?, quina viva em graus)
# ==========================================================================
def _contorno(n):
    """Contorno da tábua em (x, z): cantos de cima boleados, os de baixo só quebrados. `n` = lados de cada canto de cima."""
    a = np.linspace(0, math.pi / 2, n + 1)
    p = [(MEIA - CANTO + CANTO * math.cos(q), ALTO - CANTO + CANTO * math.sin(q)) for q in a]
    p += [(-x, z) for x, z in p[::-1]]
    b = np.linspace(0, math.pi / 2, 3 if n > 5 else 2)
    baixo = [(-MEIA + 7 - 7 * math.cos(q), BASE + 7 - 7 * math.sin(q)) for q in b]
    return np.array(p + baixo + [(-x, z) for x, z in baixo[::-1]])


def _recuado(c, d):
    e = np.roll(c, -1, 0) - np.roll(c, 1, 0)
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    return c + np.stack([-e[:, 1], e[:, 0]], 1) * d


def _tampa(c, furos):
    """Triângulos (índices em c + furos) do contorno convexo `c` menos os furos redondos [(centro, pontos)]."""
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    P = np.vstack([c] + [q for _, q in furos])
    E, i = [], 0
    for q in [c] + [q for _, q in furos]:
        E += [(i + k, i + (k + 1) % len(q)) for k in range(len(q))]
        i += len(q)
    V_, _, F, orig, _, _ = delaunay_2d_cdt([Vector(p) for p in P.tolist()], E, [], 0, 1e-6)
    volta = [o[0] for o in orig]
    F = np.array([[volta[k] for k in f] for f in F])
    dono = np.repeat(np.arange(len(furos) + 1), [len(c)] + [len(q) for _, q in furos])[F]
    bom = ~((dono[:, 0] > 0) & (dono == dono[:, :1]).all(1))                 # as três pontas no mesmo furo: é o miolo dele
    return F[bom]


def _xz(p, y):
    p = np.asarray(p, float)
    return np.stack([p[:, 0], np.full(len(p), float(y)), p[:, 1]], 1)


def _roda(o, r, n, fase=0.0):
    a = np.arange(n) * 2 * math.pi / n + fase
    return np.stack([o[0] + r * np.cos(a), o[1] + r * np.sin(a)], 1)


def _fora(V_, F):
    """Vira as faces para fora (sólido fechado)."""
    a, b, c = (V_[F[:, i]] for i in range(3))
    return F if (np.cross(a, b) * c).sum() > 0 else F[:, ::-1]


def _tabua(qual, fino):
    """A tábua: face de dentro lisa (na fixa, com as cinco covas), quina de dentro viva e a de fora boleada."""
    c, yi, yo = _contorno(10 if fino else 5), DENTRO[qual], FORA[qual]
    s = np.sign(yo - yi)
    aneis = [(1.5, yi), (0, yi + s * 1.5), (0, yo - s * 3.4), (1.1, yo - s * 1.1), (3.4, yo)] if fino else [(.8, yi), (0, yi + s * 1.2), (0, yo - s * 2.6), (2.6, yo)]
    n = len(c)
    V_ = [_xz(_recuado(c, d), y) for d, y in aneis]
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + k) for i in range(len(aneis) - 1) for j in range(n) for k in ((j + 1) % n, j)]
    F = [f if k % 2 == 0 else (f[0], (f[1] // n) * n + n + (f[1] % n), f[2]) for k, f in enumerate(F)]
    ult = (len(aneis) - 1) * n
    F += [tuple(ult + k for k in f) for f in _tampa(_recuado(c, aneis[-1][0]), [])]
    furos, m = [], 14 if fino else 8
    if qual == "fixa":
        furos = [(o, _roda(o, 13.2, m)) for o in BOTOES]
    ind = list(range(n))
    k0 = len(aneis) * n
    for o, q in furos:
        ind += range(k0, k0 + m)
        V_ += [_xz(q, yi), _xz(_roda(o, 12.4, m), yi + s * 1.0), _xz(_roda(o, 11.0, m), yi + s * 7.0), _xz([o], yi + s * 7.4)]
        for i in range(2):
            F += [t for j in range(m) for t in ((k0 + i * m + j, k0 + i * m + (j + 1) % m, k0 + (i + 1) * m + (j + 1) % m),
                                                (k0 + i * m + j, k0 + (i + 1) * m + (j + 1) % m, k0 + (i + 1) * m + j))]
        F += [(k0 + 2 * m + j, k0 + 2 * m + (j + 1) % m, k0 + 3 * m) for j in range(m)]
        k0 += 3 * m + 1
    F += [tuple(ind[k] for k in f) for f in _tampa(_recuado(c, aneis[0][0]), furos)]
    return _coerente(np.vstack(V_), np.array(F))


def _coerente(V_, F):
    """Põe todas as faces no mesmo sentido (vizinhas de acordo) e viradas para fora."""
    F, viz = F.copy(), {}
    for i, f in enumerate(F):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            viz.setdefault((min(f[a], f[b]), max(f[a], f[b])), []).append(i)
    visto, fila = {0}, [0]
    while fila:
        i = fila.pop()
        f = F[i]
        for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
            for k in viz[min(a, b), max(a, b)]:
                if k not in visto:
                    g = F[k]
                    if (a, b) in ((g[0], g[1]), (g[1], g[2]), (g[2], g[0])):
                        F[k] = g[::-1]
                    visto.add(k)
                    fila.append(k)
    assert len(visto) == len(F), "malha solta"
    return V_, _fora(V_, F)


def _torno(perfil, n, eixo=2, centro=(0, 0, 0), fase=0.0):
    """Sólido de revolução: `perfil` = (posição no eixo, raio)."""
    a = np.arange(n) * 2 * math.pi / n + fase
    A = []
    for t, r in perfil:
        q = np.zeros((n, 3))
        o = [k for k in range(3) if k != eixo]
        q[:, eixo], q[:, o[0]], q[:, o[1]] = t, r * np.cos(a), r * np.sin(a)
        A.append(q + np.array(centro, float))
    V_, F = GA._loft(np.array(A))
    return V_, _fora(V_ - V_.mean(0), F)


def _tira(linha, x0, x1, meia=1.3, ponta=.55):
    """Chapa dobrada: `linha` em (y, z), de x0 a x1; estreita na ponta."""
    p = np.array(linha, float)
    e = np.gradient(p, axis=0)
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    n, xm, w = np.stack([-e[:, 1], e[:, 0]], 1), (x0 + x1) / 2, (x1 - x0) / 2
    A = []
    for i in range(len(p)):
        l = w * (ponta if i == len(p) - 1 else .92 if i == len(p) - 2 else 1)
        a, b = p[i] - n[i] * meia, p[i] + n[i] * meia
        A.append([(xm - l, *a), (xm + l, *a), (xm + l, *b), (xm - l, *b)])
    V_, F = GA._loft(np.array(A))
    return V_, _fora(V_ - V_.mean(0), F)


def _cabo(fino):
    """Miolo da pega e pescoço: redondo na mão, chato atrás do pino, entra no pé da tábua fixa."""
    n = 18 if fino else 10
    a = np.arange(n) * 2 * math.pi / n
    c, s = np.cos(a), np.sin(a)
    A = []
    for z, x, y, cy, k in ((-52, 16, 16, 0, 2), (70, 16, 16, 0, 2), (75, 16, 15.6, -.2, 2.1), (81, 16.6, 10.5, -3.6, 2.6), (87.5, 17.5, 5.7, -4.8, 3.6),
                           (101, 19, 5.7, -4.8, 4), (104, 19, 5.0, -4.2, 4), (113, 17, 3.0, -2.0, 4)):
        A.append(np.stack([x * np.sign(c) * np.abs(c) ** (2 / k), cy + y * np.sign(s) * np.abs(s) ** (2 / k), np.full(n, float(z))], 1))
    V_, F = GA._loft(np.array(A))
    return V_, _fora(V_ - V_.mean(0), F)


def pecas(fino=True):
    y0, z0 = PINO
    r = [("cabo", "madeira", *_cabo(fino), False, 40)]
    pomo = ((-81, 6), (-79.5, 14), (-75, 20.5), (-67, 23), (-60, 21), (-55.5, 16.8), (-53.5, 18.6), (-49.5, 18.6), (-48, 16.4))
    r.append(("pomo", "bronze", *_torno(pomo if fino else pomo[1:6] + ((-49, 18.6),), 18 if fino else 10), False, 50))
    if not fino:
        r.append(("pega", "couro_cru", *_torno(((-49, 18.2), (-46, 19.4), (68, 19.4), (72, 18.2)), 10), False, 60))
    for q, vai in (("fixa", False), ("bate", True)):
        r.append((q, "madeira", *_tabua(q, fino), vai, 30))
        s = np.sign(FORA[q] - DENTRO[q])
        for z in NERVOS:                                                     # nervos de lombada, por fora
            t = np.linspace(0, math.pi, 7 if fino else 4)
            A = [[(x, FORA[q] + s * (h * math.sin(k) * 3.4 - .5), z + 7.5 * (.55 + .45 * h) * math.cos(k)) for k in t]
                 for x, h in (((-63.5, .1), (-60, .75), (-55, 1), (55, 1), (60, .75), (63.5, .1)) if fino else ((-63, .2), (-57, 1), (57, 1), (63, .2)))]
            V_, F = GA._loft(np.array(A))
            r.append(("nervo_bate" if vai else "nervo", "madeira", V_, _fora(V_ - V_.mean(0), F), vai, 45))
    nb = 14 if fino else 8
    for o in BOTOES:
        V_, F = _torno(((10.2, 11.2), (3.9, 11.0), (2.2, 9.6), (1.5, 5.0)) if fino else ((10.2, 11.2), (3.2, 10.8), (1.5, 7.0)), nb, 1, (o[0], 0, o[1]))
        r.append(("botao", "madeira", V_, F, True, 40))
    m = 14 if fino else 8
    pino = ((-70, 4.5), (-69, 6), (-66, 6), (-65.5, 4.5), (65.5, 4.5), (66, 6), (69, 6), (70, 4.5))
    r.append(("pino", "bronze", *_torno(pino if fino else ((-70, 5.4), (70, 5.4)), 10 if fino else 6, 0, (0, y0, z0)), False, 40))
    frente = ((6, z0 - 6.2), (-3, 91), (-8.6, 97.5), (-8.7, 106), (-8.7, 142), (-8.7, 152))
    tras = ((12, z0 - 6.2), (20, 90.6), (25.6, 97.5), (25.7, 106), (25.7, 142), (25.7, 152))
    if not fino:
        frente, tras = frente[1:4] + frente[5:], tras[1:4] + tras[5:]
    for nome, x0, x1, li, vai in (("elo", -60, -27, frente, False), ("elo", 27, 60, frente, False), ("elo_bate", -20, 20, tras, True)):
        r.append((nome, "bronze", *_torno(((x0, 6), (x0 + 1, 7), (x1 - 1, 7), (x1, 6)) if fino else ((x0, 7), (x1, 7)), m, 0, (0, y0, z0)), vai, 40))
        r.append((nome, "bronze", *_tira(li, x0 + 2, x1 - 2), vai, 30))
        if fino:                                                             # dois cravos por chapa
            for z in (118, 136):
                y = li[-1][0]
                s = 1 if vai else -1
                V_, F = _torno(((y + s * .8, 4.4), (y + s * 2.2, 3.6), (y + s * 2.9, 1.6)), 8, 1, ((x0 + x1) / 2, 0, z))
                r.append(("cravo_bate" if vai else "cravo", "bronze", V_, F, vai, 60))
    return r


def abrir(P, graus=ABERTA):
    """Gira pontos (mm) em volta do pino: positivo abre (o topo vai para trás, +y)."""
    a, q = math.radians(graus), np.array(P, float)
    y, z = q[:, 1] - PINO[0], q[:, 2] - PINO[1]
    q[:, 1], q[:, 2] = PINO[0] + y * math.cos(a) + z * math.sin(a), PINO[1] - y * math.sin(a) + z * math.cos(a)
    return q


# ==========================================================================
# Cheia
# ==========================================================================
def paleta():
    return json.loads((AQUI / "design-armas-novas.json").read_text(encoding="utf-8"))["paleta"]


def modelar(nivel, contexto=None):
    """{parte: [objetos]} no referencial da pega, com a tábua de trás aberta. `matraca_bate` diz o que vai no osso."""
    import arma as A
    import comum as C
    ctx = contexto or {}
    pal = ctx.get("paleta") or paleta()
    faz = ctx.get("material") or (lambda k, d: A.material_simples(f"{NOME}_{k}", d))
    pal = dict(pal, madeira=pal["castanho_cru"])
    m = {k: faz(k, pal[k]) for k in ("madeira", "couro_cru", "bronze")}
    r = {}
    for nome, sup, V_, F, vai, vivo in pecas():
        ob = C.solido(nome, [((abrir(V_) if vai else V_) / 1000, F)], m[sup], vivo)
        q = CJ._coords(ob).astype(float) * 1000
        q = abrir(q, -ABERTA) if vai else q
        CJ._marca(ob, 0, c=q / 1000, l=np.zeros((len(q), 2)))                # caj_c = o desenho com ela fechada
        ob["matraca_bate"] = vai
        r.setdefault(nome, []).append(ob)
    r["pega"] = CJ.pega(dict(cinza_mortalha__couro=m["couro_cru"]), CJ.PEGA_Z - 48, CJ.PEGA_Z + 71)
    for obs in r.values():
        for ob in obs:
            A._marcar(ob)
    return r


def _no_osso(obs, arm):
    """Cria o osso no pino e prende-lhe o que bate. A arma já está na mão, em T-pose: o lugar sai dela."""
    import bpy
    import humano as H
    from mathutils import Vector
    D, P = [], []
    for o in obs:
        a = np.empty(len(o.data.vertices) * 3, np.float32)
        o.data.attributes["caj_p"].data.foreach_get("vector", a)
        D.append(a.reshape(-1, 3))
        P.append(np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]))
    D, P = np.vstack(D).astype(float) - np.array([0, 0, CJ.PEGA_Z / 1000]), np.vstack(P)
    A = np.linalg.lstsq(np.c_[D, np.ones(len(D))], P, rcond=None)[0]
    print("[matraca] erro do ajuste, mm:", round(float(np.abs(np.c_[D, np.ones(len(D))] @ A - P).max()) * 1000, 4))
    leva = lambda *p: Vector((np.array([*p, 1000.0]) / 1000 @ A).tolist())     # noqa: E731
    vai = [bool(o.get("matraca_bate")) for o in obs]
    bpy.ops.object.select_all(action="DESELECT")
    arm.hide_set(False)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    inv = arm.matrix_world.inverted()
    b = arm.data.edit_bones.new(OSSO)
    b.head, b.tail = inv @ leva(0, *PINO), inv @ leva(0, PINO[0], ALTO)
    b.align_roll(inv.to_3x3() @ (leva(0, 1000, 0) - leva(0, 0, 0)))          # Z do osso para trás; X para -x da arma: positivo abre
    b.parent, b.use_connect, b.use_deform = arm.data.edit_bones[MAO], False, True
    bpy.ops.object.mode_set(mode="OBJECT")
    for o, v in zip(obs, vai):
        if v:
            H.prender(o, arm, OSSO)


# ---- pintura
def zonas(c, nome):
    """(face de dentro, dentro da cova, distância ao centro da cova mais perto) por ponto; c em mm, matraca fechada."""
    import texturas as T
    x, y, z = c.T
    r = np.min([np.hypot(x - a, z - b) for a, b in BOTOES], 0)
    fixa, bate = nome == "fixa", nome == "bate"
    d = fixa * T.suave_degrau(6.7, 7.3, y) + bate * T.suave_degrau(10.3, 9.7, y)
    cova = fixa * (r < 12.9) * (y < 7.3) * (y > -.6) * 1.0
    return np.clip(d, 0, 1) * (1 - cova), cova, r


def veio(c, nome):
    """Veio da tábua, ao comprido e com dois nós: cerca de 1 em média; e o relevo dele (0 a 1)."""
    import texturas as T
    x, y, z = c.T / 1000
    s = (nome == "bate") * .7 + (nome == "cabo") * 1.9
    for a, b, f in ((.028, .345, 1), (-.031, .205, -1)):
        k = np.exp(-(((x - a) / .014) ** 2 + ((z - b) / .034) ** 2))
        x = x + f * .010 * k * np.sign(x - a + 1e-6)
    q = np.stack([x + s, y * 1.6, z * .055 + s], 1).astype(np.float32)
    q[:, 0] += .004 * (T.ruido3(np.stack([x + s, y, z], 1).astype(np.float32), .05, 1501, 2) - .5)
    a, b = T.ruido3(q, .0085, 1502, 3), T.ruido3(q, .0021, 1503, 2)
    linha = T.suave_degrau(.05, .0, np.abs(T.ruido3(q, .006, 1504, 2) - .5)) * T.suave_degrau(.45, .6, a)
    return 1 + 1.5 * (a - .5) + .45 * (b - .5) - .38 * linha, np.clip(.5 + 1.2 * (a - .5) + .5 * (b - .5) - .5 * linha, 0, 1)


def _racha(c, nome):
    """A racha da tábua da frente: mm até ela, mm até ao ponto de corda mais perto, e ao longo da corda."""
    x, _, z = c.T
    x0 = 21 + 5 * np.sin(z / 31) + 2.2 * np.sin(z / 9.5)
    d = np.where((nome == "fixa") & (z > 214), np.abs(x - x0) - .5 - 1.5 * (z - 214) / 180, 99.0)
    ponto, ao = np.full(len(x), 99.0), np.zeros(len(x))
    for k, zc in enumerate((236, 258, 280, 332, 354, 376)):
        a, b = np.array([21 + 5 * math.sin(zc / 31) - 13, zc - 5.0]), np.array([21 + 5 * math.sin(zc / 31) + 13, zc + 5.0])
        e = (b - a) / np.linalg.norm(b - a)
        u = np.clip((x - a[0]) * e[0] + (z - a[1]) * e[1], 0, np.linalg.norm(b - a))
        q = np.hypot(x - a[0] - u * e[0], z - a[1] - u * e[1])
        ao = np.where(q < ponto, u, ao)
        ponto = np.minimum(ponto, q)
    return d, np.where(nome == "fixa", ponto, 99.0), ao


def cor_de_dentro(c, nome, cov, r, m2, m3):
    """Madeira batida, sempre clara (níveis 1 a 4): cor linear antes da sombra. As covas ficam só um pouco mais fundas."""
    import texturas as T
    k, _ = veio(c, nome)
    cor = T.lin_hex("#B99A6C")[None] * (1.22 * (.72 + .28 * k) + .10 * (m2 - .5))[:, None]
    lustro = np.exp(-((r - 16.5) / 3.2) ** 2) * (nome != "botao")
    cor = cor * (1 + .16 * lustro - .10 * (m3 > .72))[:, None]
    return cor * (1 - .42 * cov)[:, None]


def tabua(g, p, pal):
    """Nível 1: castanho cru por fora, com uma racha cosida a corda; batido e claro por dentro."""
    import texturas as T
    L, sd = T.lin_hex, T.suave_degrau
    c, nome, pos = g["caj_c"] * 1000, g["nome"], g["pos"]
    m1, m2, m3 = T.ruido3(pos, .045, 1511, 3), T.ruido3(pos, .011, 1512, 3), T.ruido3(pos, .0025, 1513, 2)
    dentro, cov, r = zonas(c, nome)
    dentro = np.maximum(dentro, nome == "botao")
    k, alto = veio(c, nome)
    um = np.ones((len(pos), 1), np.float32)
    cor = L(pal["castanho_cru"]["hex"])[None] * (.80 * k + .30 * (m1 - .5) + .12 * (m3 - .5))[:, None]
    usado = np.exp(-(g["viva"] / .0030) ** 1.4) * (.35 + .9 * m2)
    cor = cor * (1 - .7 * usado)[:, None] + (L("#CDB083")[None] * um) * (.7 * usado)[:, None]
    sujo = np.clip(.75 * sd(.50, .72, .6 * m1 + .4 * m2) * .6 + .9 * np.exp(-(g["junta"] / .0028) ** 1.3) + .5 * g["cav"], 0, .9) * (1 - usado)
    cor = cor * (1 - .62 * sujo)[:, None]
    fundo, ponto, ao = _racha(c, nome)
    fora = (c[:, 1] < -6.0) * 1.0
    ra = sd(.4, -.4, fundo) * np.where(fora > 0, 1.0, .7) * (1 - dentro)
    cor = cor * (1 - .90 * ra - .35 * sd(3.0, .4, fundo) * (1 - ra) * fora)[:, None]
    fio = sd(3.2, 2.4, ponto) * fora
    torce = .5 + .5 * np.sin(ao * 1.45 + ponto * .9)
    cor = cor * (1 - .5 * sd(5.4, 3.0, ponto) * fora * (1 - fio))[:, None]
    lombo = np.sqrt(np.clip(1 - (ponto / 3.3) ** 2, 0, 1))
    cor = cor * (1 - fio)[:, None] + (L("#C9B890")[None] * ((.45 + .75 * torce) * (.35 + .75 * lombo))[:, None]) * fio[:, None]
    cor = cor * (1 - dentro - cov)[:, None] + cor_de_dentro(c, nome, cov, r, m2, m3) * (dentro + cov)[:, None]
    cor = cor * (.42 + .58 * g["ao"])[:, None]
    rug = (.80 + .10 * (.5 - alto) - .14 * usado) * (1 - dentro) + (.45 + .10 * (m2 - .5)) * dentro
    h = .22 * alto * (1 - dentro) + .05 * alto * dentro                      # a racha e a corda são só pintadas: o relevo serve aos seis níveis
    return dict(cor=cor.astype(np.float32), rug=np.clip(rug + .08 * fio, .2, .97).astype(np.float32), met=np.zeros(len(pos), np.float32), h=h.astype(np.float32))


@contextlib.contextmanager
def _pintura(PT, pal):
    """Empresta o pintor dos kits com as superfícies da matraca; devolve tudo no fim."""
    import materiais as MAT
    import pintura_b as PB
    guarda = PT.NIVEIS[1], PT.json, PT._campos

    def campos(c, cfg, guia, luzes, solidos, sup):
        g = guarda[2](c, cfg, guia, luzes, solidos, sup)
        g.update({"caj_" + k: v for k, v in MAT._caj(c).items()})
        PB.anotar(c, g, sup)
        return g
    sup = PB.anotando({
        "madeira": (tabua, {}),
        "couro_cru": (PT.couro, dict(cor="couro_cru", uso="#CDA878", beira="#CDA878", sujo="#6B4E30", rug=.82, corte=2.2, claro=.66, gasto=.26)),
        "bronze": (PT.metal_nobre, dict(cor="bronze", patina="#2F3427", beira="#C09A5E", rug=.60, claro=.62, escova=.05, mossa=1.2, mancha=.70)),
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


def gerar(base, saida=None, campos=None, cru=False, aberta=None):
    """Cena, mão, osso, pintura e exportação. `aberta`: onde fica a cópia aberta de que a leve precisa."""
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
    pal = dict(pal, madeira=pal["castanho_cru"])
    ctx = C.Contexto(arm, por, {"niveis": [{"paleta": pal}]}, 1)
    with PT.desenho_na_textura(C):
        obs = K.colocar_arma(sys.modules[__name__], 1, ctx)
    ctx.posar()
    _no_osso(obs, arm)
    C.acabar(obs, 1)
    n = {}
    for o in obs:
        n[o.name.split(".")[0]] = n.get(o.name.split(".")[0], 0) + K.tris(o)
    print("[matraca]", n, "=", sum(n.values()))
    pasta = pathlib.Path(saida).resolve() if saida else AQUI / "glb"
    if not cru:
        with _pintura(PT, pal):
            obs = PT.pintar_kit("arma", 1, obs)
        obs[0].data.materials[0].name = "kit1_matraca"
        PB.gravar(NOME, pasta, campos)
    ob = K.juntar(obs, NOME)
    ob.data.validate(verbose=True)
    arq = pasta / f"{NOME}.glb"
    K.exportar([ob], arm, arq, cor=cru)
    if campos and not cru:
        t = tela(campos)
        GA.por_luz(arq, GA._jpg(t.imagem(t.luz) ** (1 / 2.2), 90, vira=True))
    na_ordem(arq)
    (pathlib.Path(aberta or campos or pasta) / f"{NOME}_aberta.glb").write_bytes(arq.read_bytes())
    fechar(arq)
    print("[matraca]", K.tris(ob), "triângulos,", arq.stat().st_size // 1024, "kB")


# ==========================================================================
# O .glb: ordem dos ossos, fechar, e o osso novo no corpo
# ==========================================================================
def _ver(j, dados, i):
    """Vista gravável (n, componentes) de um acessor sobre `dados` (bytearray)."""
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
    t = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]
    return np.frombuffer(dados, t, a["count"] * n, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, n)


def _nomes(j):
    return [j["nodes"][i]["name"] for i in j["skins"][0]["joints"]]


def na_ordem(arq):
    """Os ossos da peça na ordem do corpo.glb, com o novo no fim: as contas dos kits casam-nos por número."""
    import acoes_novas as AN
    j, d = AN.ler_glb(arq)
    d = bytearray(d)
    corpo = [n for n in _nomes(AN.ler_glb(AQUI / "glb" / "corpo.glb")[0]) if n != OSSO] + [OSSO]
    tem = _nomes(j)
    assert sorted(corpo) == sorted(tem), set(corpo) ^ set(tem)
    de = [tem.index(n) for n in corpo]
    s = j["skins"][0]
    s["joints"] = [s["joints"][i] for i in de]
    ib = _ver(j, d, s["inverseBindMatrices"])
    ib[:] = ib[de].copy()
    para = np.argsort(de)
    for p in j["meshes"][0]["primitives"]:
        J, W = (_ver(j, d, p["attributes"][k]) for k in ("JOINTS_0", "WEIGHTS_0"))
        J[:] = np.where(W > 0, para[J], 0)
    AN.gravar_glb(arq, j, bytes(d))


def osso_na_cena(arm):
    """Para quem anima: cria o `sec_matraca_1` numa cena do Blender, no lugar que tem no kits/glb/corpo.glb. rotation x positivo abre."""
    import acoes_novas as AN
    import bpy
    from mathutils import Matrix, Quaternion, Vector
    if OSSO in arm.data.bones:
        return
    j, _ = AN.ler_glb(AQUI / "glb" / "corpo.glb")
    n = next(n for n in j["nodes"] if n["name"] == OSSO)
    x, y, z, w = n["rotation"]
    M = arm.data.bones[MAO].matrix_local @ Matrix.LocRotScale(Vector(n["translation"]), Quaternion((w, x, y, z)), None)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    arm.hide_set(False)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    b = arm.data.edit_bones.new(OSSO)
    b.head, b.tail = (0, 0, 0), (0, (ALTO - PINO[1]) / 1000, 0)
    b.matrix = M
    b.parent, b.use_connect, b.use_deform = arm.data.edit_bones[MAO], False, True
    bpy.ops.object.mode_set(mode="OBJECT")


def fechar(arq, graus=ABERTA):
    """Roda de volta, em T-pose, o que vai no osso da matraca: no descanso ela está fechada."""
    import acoes_novas as AN
    j, d = AN.ler_glb(arq)
    d = bytearray(d)
    k = _nomes(j).index(OSSO)
    B = np.linalg.inv(_ver(j, d, j["skins"][0]["inverseBindMatrices"])[k].reshape(4, 4).T.astype(float))
    a = math.radians(-graus)
    R = np.eye(4)
    R[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    R = B @ R @ np.linalg.inv(B)
    for p in j["meshes"][0]["primitives"]:
        at = p["attributes"]
        J, W = (_ver(j, d, at[q]) for q in ("JOINTS_0", "WEIGHTS_0"))
        v = ((J == k) & (W > 0)).any(1)
        P, N = _ver(j, d, at["POSITION"]), _ver(j, d, at["NORMAL"])
        P[v] = P[v].astype(float) @ R[:3, :3].T + R[:3, 3]
        N[v] = N[v].astype(float) @ R[:3, :3].T
        j["accessors"][at["POSITION"]].update(min=P.min(0).tolist(), max=P.max(0).tolist())
    AN.gravar_glb(arq, j, bytes(d))


def por_osso(arq, peca=None):
    """Acrescenta `sec_matraca_1` a um corpo.glb: nó, junta e matriz no fim. Tudo o que lá estava fica com os mesmos números e bytes."""
    import acoes_novas as AN
    j, d = AN.ler_glb(arq)
    if OSSO in _nomes(j):
        print("[matraca]", pathlib.Path(arq).parent.name, "já tem o osso")
        return
    pj, pd = AN.ler_glb(peca or AQUI / "glb" / f"{NOME}.glb")
    k = _nomes(pj).index(OSSO)
    no = {q: v for q, v in pj["nodes"][pj["skins"][0]["joints"][k]].items() if q in ("name", "translation", "rotation", "scale")}
    s = j["skins"][0]
    velho = AN.bytes_do_acessor(j, d, s["inverseBindMatrices"])
    j["nodes"].append(no)
    j["nodes"][next(i for i, n in enumerate(j["nodes"]) if n["name"] == MAO)]["children"].append(len(j["nodes"]) - 1)
    s["joints"].append(len(j["nodes"]) - 1)
    d = bytearray(d) + b"\0" * (-len(d) % 4)
    novo = velho + _ver(pj, bytearray(pd), pj["skins"][0]["inverseBindMatrices"])[k].tobytes()
    j["bufferViews"].append({"buffer": 0, "byteOffset": len(d), "byteLength": len(novo)})
    j["accessors"].append({"bufferView": len(j["bufferViews"]) - 1, "componentType": 5126, "count": len(s["joints"]), "type": "MAT4"})
    s["inverseBindMatrices"] = len(j["accessors"]) - 1
    AN.gravar_glb(arq, j, bytes(d + novo))
    print("[matraca]", pathlib.Path(arq).parent.name, len(s["joints"]), "ossos")


# ==========================================================================
# Níveis: só cor, brilho e metal, na mesma malha; e a imagem de luz, em cinza, do 5 e do 6
# ==========================================================================
NIVEL = {
    2: dict(madeira="#40382F", rug=.78, quina="#7A6A55", metal="#6A7077", mrug=.46, brilho="#B9C0C8", couro="#5A3B27"),
    3: dict(madeira="#2A2624", rug=.70, quina="#5C5048", metal="#C8A050", mrug=.28, brilho="#F3D596", couro="#3A281D"),
    4: dict(madeira="#17181C", rug=.50, quina="#3A3B42", metal="#D2A24C", mrug=.28, brilho="#FBE3AC", couro="#3A281D"),
    5: dict(madeira="#2B3038", rug=.55, quina="#5C6874", metal="#DDE5EA", mrug=.22, brilho="#FBFDFF", couro="#12363A"),
    6: dict(madeira="#342E3B", rug=.60, quina="#7A6E8C", metal="#1E1A24", mrug=.38, brilho="#7A6E8C", couro="#17131C"),
}
ORM = {2: 2, 3: 3, 4: 3, 5: 5, 6: 1}                                         # de que nível é a imagem de brilho e metal; 1 = a que vem no .glb


def tela(campos):
    import niveis_b as NB
    t = NB.Tela(campos, NOME)
    c = t.g["caj_c"] * 1000
    dentro, cov, r = zonas(c, t.nome)
    t.dentro, t.cova, t.r, t.c = dentro, cov, r, c
    t.luz = np.clip(.17 * np.maximum(dentro, .8 * (t.nome == "botao")) + NB.sd(.7, -.9, desenho_da_luz(t)) * dentro, 0, 1).astype(np.float32)
    return t


def desenho_da_luz(t):
    """mm até ao traço: seis linhas de escrita larga por tábua e uma argola em volta de cada cova. A mesma no 5 e no 6."""
    import niveis_b as NB
    x, _, z = t.c.T
    d = np.full(t.n, 99.0)
    for i in range(6):
        q = NB.escrita(x + 65, z - (112 + 46 * i), 130.0, 41 + i + 10 * (t.nome == "bate")[0], 42.0, 6.4)
        d = np.minimum(d, np.where((np.abs(x) < 54) & (z > 112 + 46 * i) & (z < 154 + 46 * i), q, 99.0))
    d = np.where(t.r < 21, 99.0, d)
    return np.minimum(d, np.abs(t.r - 17.0) - 1.9)


def _beira(c):
    """mm da beira da tábua para dentro, no plano dela."""
    x, _, z = c.T
    ax, az = np.abs(x) - (MEIA - CANTO), z - (ALTO - CANTO)
    return np.where((ax > 0) & (az > 0), CANTO - np.hypot(np.maximum(ax, 0), np.maximum(az, 0)), np.minimum(np.minimum(MEIA - np.abs(x), ALTO - z), z - BASE))


def nivel(t, n):
    """Pinta a tela `t` no nível `n`."""
    import niveis_b as NB
    import texturas as T
    sd, faixa, L = NB.sd, NB.faixa, NB.lin_hex
    q = NIVEL[n]
    x, y, z = t.c.T
    pau = t.sup == "madeira"
    tab = t.e("fixa", "bate")
    fora = pau * (1 - np.clip(t.dentro + t.cova, 0, 1)) * (~t.e("botao"))
    k, alto = veio(t.c, t.nome)
    t.alto = np.where(pau, alto, t.alto)
    # ---- por fora
    cor = L(q["madeira"])[None] * ({4: .94 + .22 * (t.m2 - .5) + .2 * (t.m3 - .5)}.get(n, .55 + .5 * k))[:, None] if n == 4 else L(q["madeira"])[None] * (.55 + .5 * k)[:, None]
    gasto = np.exp(-(t.g["viva"] * 1000 / 2.4) ** 1.5) * (.4 + .8 * t.m2)
    cor = cor * (1 - .7 * gasto)[:, None] + L(q["quina"])[None] * (.7 * gasto)[:, None]
    t.cor[pau], t.rug[pau], t.met[pau] = cor[pau], q["rug"], 0
    e = _beira(t.c)
    if n == 2:                                                               # cinta de ferro rebitada, cera pingada do topo
        c_ = tab * fora * faixa(z, 236, 258)
        t.por(c_, "#5A6067", .48, 1, forte=.12)
        t.por(tab * fora * (faixa(z, 236, 238) + faixa(z, 256, 258)), "#A4A9AF", .4, 1, forte=.1)
        for a in (-48, 0, 48):
            t.por(tab * fora * sd(5.6, 4.8, np.hypot(x - a, z - 247)), "#B4BAC0", .34, 1)
        cai = np.clip(1 - ((x + 18) / 36) ** 2, 0, 1) ** .5                 # morre a zero dos dois lados
        pinga = 398 - cai * (16 + 34 * np.clip(np.sin(x / 6.2 + 1.0), 0, 1) ** 2 + 14 * np.clip(np.sin(x / 3.1), 0, 1))
        t.por((t.nome == "fixa") * fora * sd(-1, 1, z - pinga) * (cai > 0), "#D8CDAE", .45, 0, forte=.2)
    if n in (3, 4):                                                          # cantos de metal, só os de cima e os de baixo
        canto = np.minimum(MEIA - np.abs(x), 200) + np.minimum(np.minimum(ALTO - z, z - BASE), 200)
        s = tab * fora * sd(47, 45.5, canto)
        t.por(s, {3: "#D0D6DD", 4: "#D2A24C"}[n], .24, 1, forte=.12, quina={3: "#FBFDFF", 4: "#FBE3AC"}[n])
        t.por(tab * fora * faixa(canto, 45.0, 48.0), "#0D0C0E", .7, 0, forte=.05)
        if n == 4:                                                           # trepadeira de ouro entre as beiras
            v = NB.trepadeira(z - BASE + 14 * (t.nome == "bate"), x + 41, 82, None, 14, passo=30.0)
            t.por(tab * fora * v * sd(49, 51, canto) * sd(5, 7, e) * (np.abs(y - 8.5) > 14), "#D2A24C", .42, .0, forte=.12)
    if n == 5:                                                               # moldura de prata
        t.por(tab * fora * sd(9.6, 8.6, e), "#DDE5EA", .22, 1, forte=.1, quina="#FBFDFF")
        t.por(tab * fora * faixa(e, 9.0, 11.0), "#12363A", .4, 0, forte=.05)
    if n == 6:                                                               # osso rachado de violeta
        a, b, _ = T.voronoi3(np.stack([x, y * .4, z * .55], 1).astype(np.float32) / 1000 + .006 * (t.m2[:, None] - .5), .052, 1520)
        r = (b - a) * 26
        t.por(tab * fora * sd(3.0, 1.0, r) * sd(.36, .46, t.m1), "#0B080F", .8, 0, forte=.05)
        t.por(tab * fora * sd(1.3, .4, r) * sd(.42, .50, t.m1), "#9A4DFF", .5, 0, forte=.05)
    ner = t.e("nervo", "nervo_bate")
    if n in (3, 4, 5):
        t.por(ner, {3: "#2A2624", 4: "#D2A24C", 5: "#2B3038"}[n], .5, 0, forte=.2, quina={3: "#C8A050", 4: "#FBE3AC", 5: "#DDE5EA"}[n], quina_mm=1.6)
    # ---- por dentro
    claro = np.clip(t.dentro + t.cova + t.e("botao"), 0, 1)
    if n < 5:
        c_ = cor_de_dentro(t.c, t.nome, t.cova, t.r, t.m2, t.m3)
        t.cor = t.cor * (1 - claro)[:, None] + c_ * claro[:, None]
        t.rug, t.met = t.rug * (1 - claro) + .45 * claro, t.met * (1 - claro)
    else:
        d = desenho_da_luz(t)
        t.por(claro, {5: "#12363A", 6: "#2E1450"}[n], .45, 0, forte=.1)
        t.por(t.cova, {5: "#081B1D", 6: "#0C0614"}[n], .6, 0, forte=.1)
        t.por(t.dentro * .7 * sd(5, .5, d), {5: "#0F7F66", 6: "#4A2290"}[n], .45, 0, forte=.05)
        t.por(t.dentro * sd(.5, -.5, d), LUZ[n][0], .45, 0, forte=.05)
    # ---- pega e metal
    t.por(t.sup == "couro_cru", q["couro"], .7, 0, forte=.6)
    t.por(t.sup == "bronze", q["metal"], q["mrug"], 1, forte=.3, quina=q["brilho"])


# ==========================================================================
# Leve: a mesma forma com menos lados, na mesma textura
# ==========================================================================
def _grupo(nomes):
    """Cada tábua assa-se da sua; o que é miúdo e encostado vai junto."""
    k = {"fixa": 1, "bate": 2, "botao": 3, "nervo": 4, "nervo_bate": 5, "elo": 6, "cravo": 6, "elo_bate": 7, "cravo_bate": 7, "pino": 8, "pomo": 9, "cabo": 10, "pega": 11, "cordao": 11}
    return np.array([k[n] for n in nomes])


def fazer_leve(a):
    import leve as L
    import leve_b as LB
    import leve_malha as M
    LB.guardar_receita(a.receitas)
    LB.ATUAL[0] = "arma_matraca"
    pasta = pathlib.Path(a.saida) if a.saida else L.LEVE
    g = M.Glb(pathlib.Path(a.campos) / f"{NOME}_aberta.glb")
    m = g.malha()
    nm = LB.nomes_das_faces(m, a.campos, NOME)
    m.g = _grupo(nm)
    z = np.load(pathlib.Path(a.campos) / f"{NOME}.npz")
    q = np.random.default_rng(1).choice(len(z["g_pos"]), 4000)
    A = np.linalg.lstsq(np.c_[z["g_caj_p"][q], np.ones(len(q))], z["g_pos"][q], rcond=None)[0]                       # desenho -> T-pose
    ms, dens = [], []
    for nome, _, V_, F, vai, _ in pecas(False):
        P = (abrir(V_) if vai else V_) + np.array([0, 0, CJ.PEGA_Z])
        W = np.zeros((len(P), len(g.ossos)), np.float32)
        W[:, g.ossos.index(OSSO if vai else "RightHand")] = 1
        x = M.Malha(np.c_[P, np.ones(len(P))] @ A, F, W)
        ms.append(x.junto(_grupo([nome] * len(F))))
        dens.append(np.full(len(F), {"fixa": 1.0, "bate": 1.0, "nervo": .8, "nervo_bate": .8, "botao": .7, "cabo": .5}.get(nome, .75)))
    b = M.somar(ms)
    print("[matraca] leve", {k: sum(len(x.F) for x in ms if x.g[0] == k) for k in np.unique(b.g).tolist()}, len(b.F))
    print("[matraca] leve", L.terminar(g, m, b, np.concatenate(dens), None, pasta / f"{NOME}.glb", NOME, 512, especular=.3, q=(86, 80, 80, 86)))
    fechar(pasta / f"{NOME}.glb")


def fazer_niveis(a):
    import io
    import pickle

    from PIL import Image

    import glb_b as G
    import leve as L
    import leve_malha as M
    import niveis_b as NB
    leve = pathlib.Path(a.saida) if a.saida else L.LEVE
    pasta, glb = leve / "niveis", leve / f"{NOME}.glb"
    pasta.mkdir(parents=True, exist_ok=True)
    g = M.Glb(pathlib.Path(a.campos) / f"{NOME}_aberta.glb")
    m = g.j["materials"][0]
    ic, io_ = (m["pbrMetallicRoughness"][k]["index"] for k in ("baseColorTexture", "metallicRoughnessTexture"))
    receita = pickle.loads((a.receitas / "arma_matraca.pkl").read_bytes())
    orm1 = np.asarray(g.imagem(io_))[..., :3].astype(np.float32) / 255
    t = tela(a.campos)
    luz = NB.assar(receita, g, {ic: G.srgb(t.imagem(t.luz)).astype(np.float32)}, 256)["cor"][..., 0]
    GA.por_luz(glb, GA._jpg(G.srgb(luz / max(float(luz.max()), 1e-6)), 84, vira=True))
    print("[matraca] luz", round(float(luz.max()), 2))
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
        cor, orm = pasta / f"arma_matraca_t{n}_cor.jpg", pasta / f"arma_matraca_t{ORM[n]}_orm.jpg"
        NB.jpg(cor, G.srgb(NB.brando(r["cor"], n)), 82)
        if ORM[n] == n:                                                      # zonas grandes e lisas: chega metade do lado
            b = io.BytesIO()
            NB.jpg(orm, r["orm"], 95)
            Image.open(orm).resize((256, 256), Image.BOX).save(b, "JPEG", quality=84)
            orm.write_bytes(b.getvalue())
        print("[matraca] nível", n, cor.name, cor.stat().st_size // 1024, "kB;", orm.name if ORM[n] > 1 else "orm do .glb", flush=True)
        if a.provas:
            a.provas.mkdir(parents=True, exist_ok=True)
            j, dados = G.abrir(glb)
            if n in LUZ:
                x = j["materials"][0]
                x["emissiveFactor"] = G.cor_de_luz(*LUZ[n])["emissiveFactor"]
                x["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] = LUZ[n][1]
            fontes = {k: i for k, (i, _) in NB.imagens_do_glb(glb).items()}
            G.gravar(a.provas / f"arma_matraca_t{n}.glb", j, dados, {fontes["cor"]: cor.read_bytes()} | ({fontes["orm"]: orm.read_bytes()} if ORM[n] > 1 else {}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base")
    ap.add_argument("--saida")
    ap.add_argument("--campos")
    ap.add_argument("--receitas", type=pathlib.Path)
    ap.add_argument("--osso", action="store_true")
    ap.add_argument("--leve", action="store_true")
    ap.add_argument("--niveis", default="2,3,4,5,6")
    ap.add_argument("--provas", type=pathlib.Path, help="pasta para um .glb leve por nível")
    ap.add_argument("--cru", action="store_true", help="sem pintura, para ver a forma")
    a_ = ap.parse_args()
    if a_.base:
        gerar(a_.base, a_.saida, a_.campos, a_.cru)
    if a_.osso:
        for v_ in ("glb", "glb_leve"):
            por_osso(AQUI / v_ / "corpo.glb")
    if a_.leve:
        fazer_leve(a_)
    if a_.receitas:
        fazer_niveis(a_)
