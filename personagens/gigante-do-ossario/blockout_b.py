"""Boneco de volumes da FORMA B do Gigante do Ossário: o arco que virou corpo. Mesmo método e mesma cena de blockout.py.

    python3 blockout_b.py            # blockout_b.jpg (folha de prova)
    python3 blockout_b.py conceito   # conceito_b.png
    python3 blockout_b.py escolha    # escolha.jpg: A (a proposta de blockout.py) e B lado a lado
    python3 blockout_b.py medir      # os números de blockout_b.md

Frente = -Y, esquerda dele = +X, metros. 22 ossos, cada bloco rígido num só.
"""
import math
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import blockout as A  # noqa: E402
from blockout import BL, DESIGN, bloco, bola, por, rot, torno  # noqa: E402

MEIA = 1.12                                                  # meia largura da verga; depois vem o tambor do ombro
OMBRO, COTOVELO, PUNHO = (1.40, .02, 2.74), (1.40, .02, 1.58), (1.40, .02, .50)
ANCA, JOELHO, TORNOZELO = (.40, .10, 1.32), (.40, .10, .80), (.40, .10, .32)
NICHO = (.24, .28)


def _d(p):
    return (-p[0], p[1], p[2])


OSSOS = [("root", None, (0, 0, 0)), ("quadril", "root", (0, .10, 1.32)), ("tronco", "quadril", (0, .10, 1.56)), ("ombros", "tronco", (0, 0, 2.45)),
         ("verga_E", "ombros", (.42, 0, 2.9)), ("verga_D", "ombros", (-.42, 0, 2.9))]
for _l, _f in (("E", lambda p: p), ("D", _d)):
    OSSOS += [("braco_" + _l, "verga_" + _l, _f(OMBRO)), ("antebraco_" + _l, "braco_" + _l, _f(COTOVELO)), ("punho_" + _l, "antebraco_" + _l, _f(PUNHO)),
              ("coxa_" + _l, "quadril", _f(ANCA)), ("canela_" + _l, "coxa_" + _l, _f(JOELHO)), ("pe_" + _l, "canela_" + _l, _f(TORNOZELO))]
OSSOS += [("solto_1", "ombros", (.7, .1, 3.3)), ("solto_2", "ombros", (.2, .1, 3.5)), ("solto_3", "ombros", (-.3, .15, 3.5)), ("solto_4", "verga_D", (-.95, 0, 3.0))]


def esqueleto():
    ad = bpy.data.armatures.new("esqueleto_b")
    arm = bpy.data.objects.new("gigante_b", ad)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for n, pai, c in OSSOS:
        b = ad.edit_bones.new(n)
        b.head, b.tail = c, Vector(c) + Vector((0, 0, .15))
        if pai:
            b.parent = ad.edit_bones[pai]
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm


# ----------------------------------------------------------------------------------------------- forma
def perfil(x):
    """Corte da verga em x: (miolo [(y, z)] a partir da beira de baixo da frente, telhado [frente, cume, costas], centro da fiada, graus para cima)."""
    u = min(1, abs(x) / MEIA)
    t = 3.50 - .42 * u ** 2 - (.12 * min(1, (-.5 - x) / .2) if x < -.5 else 0)
    b, q = 2.40 + .06 * u, -.30 * max(0, math.cos(u * math.pi / 2)) ** 1.2
    h, e = t - b, 1 - .12 * u
    c = [(-.36 * e + .8 * q, b), (-.48 * e + q, b + .27 * h), (-.16 * e + q, b + .72 * h), (.14 + .6 * q, t), (.46 * e + .2 * q, b + .62 * h), (.38 * e + .2 * q, b)]
    (y0, z0), (y1, z1) = c[1], c[2]
    m = .46
    cima = math.degrees(math.atan2(y1 - y0, z1 - z0))
    a = (y0 + (y1 - y0) * .80, z0 + (z1 - z0) * .80 + .04)
    return c, [a, (c[3][0], t + .03), (c[4][0] + .04, c[4][1] + .03)], (y0 + (y1 - y0) * m, z0 + (z1 - z0) * m), cima


def parte(x):
    return "ombros" if abs(x) < .42 else ("verga_E" if x > 0 else "verga_D")


def varrer(m, xs, corte, cor, o):
    C = [corte(x) for x in xs]
    n = len(C[0])
    V = [(x, y, z) for x, c in zip(xs, C) for y, z in c]
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(xs) - 1) for j in range(n)]
    m.mais(V, F + [tuple(range(n))[::-1], tuple(range((len(xs) - 1) * n, len(xs) * n))], cor, o, False)


def cava(x, fundo=.11, luz=False):
    """O corte da verga com o nicho cavado na face dos crânios (como em blockout.py)."""
    c, _, (y, z), _ = perfil(x)
    d = (Vector(c[2]) - Vector(c[1])).normalized()
    dentro = Vector((d.y, -d.x))
    q0, q1 = Vector((y, z)) - d * NICHO[1] / 2, Vector((y, z)) + d * NICHO[1] / 2
    if luz:
        e = .012
        return [tuple(q) for q in (q0 + d * e, q0 + dentro * (fundo - e) + d * e, q1 + dentro * (fundo - e), q1 + dentro * (fundo - .002), q0 + dentro * (fundo - .002) + d * .002, q0 + d * .002)]
    return c[:2] + [tuple(q0), tuple(q0 + dentro * fundo), tuple(q1 + dentro * fundo), tuple(q1)] + c[2:]


def construir(arm, mats, reais=None, nome="malha_b"):
    m, rg = A.Malha(), np.random.default_rng(11)
    osso = (lambda c: (reais[1][0] * (1, c / .44, 1), reais[1][1])) if reais else A.osso_simples
    velho, terra = ("miolo", "miolo") if reais else ("osso_velho", "terra")
    nl, na = NICHO

    def topo(p, n, o, cor="osso_velho"):
        """Ponta de osso em p, virada para n."""
        n = Vector(n).normalized()
        r = Vector((0, 0, 1)) if abs(n.z) < .95 else Vector((1, 0, 0))
        x = r.cross(-n).normalized()                                  # a ponta olha para -Y
        R = np.array(Matrix((x, -n, x.cross(-n))).transposed())
        if reais:
            V, F = reais[2][int(rg.integers(2))]
            V = por(V * rg.uniform(.92, 1.06), (0, 0, 0), (rg.uniform(-5, 5), rg.uniform(-16, 16), rg.uniform(-5, 5)))
            m.mais(V @ R.T + np.asarray(p) + np.array(n) * .03, F, cor, o)
        else:
            V, F = bola(.042, .035, .042, 8, 5)
            m.mais(V @ R.T + np.asarray(p), F, cor, o)

    def coluna(c, perf, cor, o, ey=1.0, fiadas=True):
        """Bloco de giro em pé, à volta de c (x, y); no conceito, vestido de topos em fiadas."""
        V, F = torno(perf)
        m.mais(V * (1, ey, 1) + (c[0], c[1], 0), F, cor, o)
        if reais and fiadas:
            rs, zs = [p[0] for p in perf], [p[1] for p in perf]
            for j, z in enumerate(np.arange(zs[0] + .035, zs[-1] - .02, .072)):
                r = float(np.interp(z, zs, rs))
                if r < .19:
                    continue
                dr = (np.interp(z + .03, zs, rs) - np.interp(z - .03, zs, rs)) / .06
                k = max(8, round(2 * math.pi * r * (1 + ey) / 2 / .082))
                for i in range(k):
                    t = 2 * math.pi * (i + .5 * (j % 2)) / k
                    topo((c[0] + r * math.sin(t), c[1] - ey * r * math.cos(t), z), (math.sin(t), -math.cos(t) / ey, -float(np.clip(dr, -1, 1))), o)

    # ---- a verga: três blocos, nicho cavado, moldura de alto redondo
    for a, b, o in ((-MEIA, -.42, "verga_D"), (-.42, -nl / 2, "ombros"), (nl / 2, .42, "ombros"), (.42, MEIA, "verga_E")):
        varrer(m, np.linspace(a, b, 8), lambda x: perfil(x)[0], "miolo", o)
    varrer(m, np.linspace(-nl / 2, nl / 2, 3), cava, "miolo", "ombros")
    varrer(m, np.linspace(-nl / 2 + .004, nl / 2 - .004, 3), lambda x: cava(x, luz=True), "luz_dos_mortos", "ombros")
    _, _, (yc, zc), cima = perfil(0)
    an = np.linspace(-math.pi / 2, 1.5 * math.pi, 33)
    ex = lambda t, f: np.sign(f(t)) * abs(f(t)) ** (1 if math.sin(t) > 0 else .45)  # noqa: E731
    dentro = np.array([(nl * .43 * ex(t, math.cos), na * .46 * ex(t, math.sin)) for t in an])
    fora = np.array([(math.cos(t), math.sin(t)) for t in an])
    fora = fora / np.abs(fora).max(1, keepdims=True) * (nl / 2 + .015, na / 2 + .015)
    n = len(an)
    V = np.array([(a, y, b) for y in (-.012, .03) for q in (dentro, fora) for a, b in q])
    m.mais(por(V, (0, yc, zc), (-cima, 0, 0)), [(i + u, i + 1 + u, i + 1 + v, i + v) for u, v in ((n, 0), (2 * n, 3 * n), (0, 2 * n), (3 * n, n)) for i in range(n - 1)], "miolo", "ombros", False)

    # ---- fiada de crânios, virada para cima e a acompanhar a curva
    def cranio(em, giro, o):
        if reais:
            m.mais(por(reais[0][0], em, giro), reais[0][1], "osso_claro", o)
            return
        V, F = bola(.0725, .0925, .080)
        m.mais(por(V, em, giro), F, "osso_claro", o)
        for s in (-1, 1):
            V, F = bola(.021, .014, .023, 8, 5)
            m.mais(por(V + (s * .030, -.084, -.012), em, giro), F, "miolo", o)
    a, b = nl / 2 + .02, MEIA + .02
    for i in range(6):
        for s in (-1, 1):
            x = s * (a + (b - a) * (i + .5) / 6)
            _, _, (y, z), cima = perfil(x)
            g = math.radians(cima)
            cranio((x, y - .03 * math.cos(g), z + .03 * math.sin(g) + rg.uniform(-.01, .01)), (rg.uniform(-6, 6) - cima, rg.uniform(-7, 7), rg.uniform(-12, 12) + 20 * math.sin(x / MEIA * math.pi / 2)), parte(x))

    # ---- topos: fiadas por baixo dos crânios e nas costas
    for x in np.arange(-MEIA + .05, MEIA - .03, .088):
        c = perfil(x)[0]
        for (y0, z0), (y1, z1), fr in ((c[0], c[1], (.15, .5, .85) if reais else (.25, .7)), (c[1], c[2], (.05, .92) if reais else ()), (c[5], c[4], np.linspace(.08, .95, 9) if reais else (.35, .7))):
            nn = (0, z0 - z1, y1 - y0) if y0 < .1 else (0, z1 - z0, y0 - y1)
            for j, f in enumerate(fr):
                xx = x + .044 * (j % 2)
                if not (len(fr) == 2 and reais and abs(xx) < nl / 2 + .02 and f < .9 and f > .1):
                    topo((xx, y0 + (y1 - y0) * f, z0 + (z1 - z0) * f), nn, parte(xx))

    # ---- crina: ossos compridos em três filas; a de trás passa o cume, e uma quarta cai pelas costas
    nf = 11 if not reais else 17
    for camada in range(2):
        for i in range(nf):
            for lado in (0, 1, 2):
                comp = rg.uniform(.42, .48)
                x = float(np.clip(-MEIA + 2 * MEIA * (i + .25 + .5 * camada) / nf + rg.uniform(-.03, .03), -MEIA + .03, MEIA - .03))
                P, Q, R = [Vector(q) for q in perfil(x)[1]]
                if lado == 1:
                    d = (Q - R).normalized()
                    q = Q + d * rg.uniform(.03, .16) - d * comp / 2
                    g = math.degrees(math.atan2(-d.y, -d.x))
                else:
                    d = (Q - P).normalized()
                    q = P + d * (.22 * (lado == 2) + comp / 2 - rg.uniform(.02, .06))
                    g = math.degrees(math.atan2(d.y, d.x))
                inc = math.degrees(math.atan((perfil(x + .05)[0][3][1] - perfil(x - .05)[0][3][1]) / .1))
                V, F = osso(comp)
                V = por(V, (0, 0, 0), (0, rg.uniform(0, 360) if reais else 0, 180 * int(rg.integers(2))))
                m.mais(por(V, (x, q.x, q.y + .055 * camada + .04 * (lado == 2) + rg.uniform(-.012, .02)), (g + rg.uniform(-4, 4), -max(-40, min(40, inc)), rg.uniform(-10, 10) - 10 * x)), F, "osso_claro", parte(x))
    for o, x, k in (("solto_1", .72, 2), ("solto_2", .22, 3), ("solto_3", -.30, 2)):
        for i in range(k):
            q = perfil(x)[1][1]
            V, F = osso(.46)
            m.mais(por(V, (x + .08 * i - .06, q[0] + .10, q[1] + .10 + .02 * i), (38 + rg.uniform(-8, 8), 0, rg.uniform(-26, 26))), F, "osso_claro", o)
    for x, y, gx, gy, c in ((-.72, -.02, 14, -8, .46), (-.84, .20, -16, -20, .44), (-.95, -.06, 20, -34, .48), (-1.06, .14, -8, -48, .46)):   # o ombro por acabar
        V, F = osso(c)
        m.mais(por(por(V, (0, 0, 0), (90, 0, 0)), (x, y, perfil(x)[0][3][1] + .10), (gx, gy, 0)), F, "osso_claro", "solto_4")

    # ---- tronco curto e bacia
    coluna((0, .06), [(.21, 1.56), (.29, 1.66), (.33, 1.88), (.42, 2.15), (.50, 2.42)], velho, "tronco", .72)
    coluna((0, .10), [(.18, 1.545), (.18, 1.565)], "luz_dos_mortos", "tronco", .8, False)
    coluna((0, .10), [(.34, 1.10), (.43, 1.18), (.43, 1.33), (.35, 1.46), (.20, 1.545)], velho, "quadril", .72)

    # ---- braços: tambor no ombro, que gira livre no eixo da verga; dois blocos; punho em raio
    for s, L in ((1, "E"), (-1, "D")):
        cx, cy = s * OMBRO[0], OMBRO[1]
        V, F = torno([(.20, -.27), (.325, -.23), (.345, 0), (.325, .20), (.24, .25)], 24)
        eixo = lambda V: np.stack([s * V[:, 2], V[:, 1], V[:, 0]], 1)  # noqa: E731
        m.mais(eixo(V) + (cx, cy, OMBRO[2]), [f if s < 0 else f[::-1] for f in F], velho, "braco_" + L)
        V, F = torno([(.30, -.295), (.30, -.27)], 24)
        m.mais(eixo(V) + (cx, cy, OMBRO[2]), [f if s < 0 else f[::-1] for f in F], "luz_dos_mortos", "verga_" + L)
        if reais:
            for j, dx in enumerate(np.arange(-.20, .22, .075)):
                for i in range(25):
                    t = 2 * math.pi * (i + .5 * (j % 2)) / 25
                    if math.cos(t) > -.72 or dx > .15:
                        topo((cx + s * dx, cy + .335 * math.sin(t), OMBRO[2] + .335 * math.cos(t)), (0, math.sin(t), math.cos(t)), "braco_" + L)
            for r, k in ((.05, 3), (.13, 10), (.215, 17), (.29, 23)):
                for i in range(k):
                    t = 2 * math.pi * i / k
                    topo((cx + s * (.25 - .10 * max(0, r - .15)), cy + r * math.sin(t), OMBRO[2] + r * math.cos(t)), (s, 0, 0), "braco_" + L)
        for i in range(7):                                           # dragona: ossos compridos por cima do tambor
            t = math.radians(-70 + 24 * i + rg.uniform(-5, 5))
            V, F = osso(rg.uniform(.42, .48))
            V = por(V, (0, 0, 0), (0, 0, 90 + rg.uniform(-9, 9)))
            m.mais(por(V + (0, 0, .385), (cx + s * rg.uniform(0, .05), cy, OMBRO[2]), (math.degrees(t), 0, 0)), F, "osso_claro", "braco_" + L)
        ze, zp = COTOVELO[2], PUNHO[2]
        coluna((cx, cy), [(.17, ze + .015), (.26, ze + .13), (.275, ze + .5), (.25, OMBRO[2] - .22)], velho, "braco_" + L)
        coluna((cx, cy), [(.18, ze - .015), (.18, ze + .015)], "luz_dos_mortos", "antebraco_" + L, 1, False)
        junta(m, (cx, cy, ze), .172, "antebraco_" + L)
        coluna((cx, cy), [(.27, zp - .06), (.33, zp + .16), (.355, zp + .45), (.33, ze - .30), (.27, ze - .13), (.17, ze - .015)], velho, "antebraco_" + L)
        pata(m, osso, reais, (cx, cy - .03), PUNHO[2], 1.22, "punho_" + L)
        # pernas curtas e grossas
        x, y = s * ANCA[0], ANCA[1]
        coluna((x, y), [(.18, JOELHO[2] + .01), (.29, JOELHO[2] + .12), (.31, ANCA[2] - .10), (.26, ANCA[2] + .02)], velho, "coxa_" + L)
        coluna((x, y), [(.19, JOELHO[2] - .015), (.19, JOELHO[2] + .01)], "luz_dos_mortos", "canela_" + L, 1, False)
        junta(m, (x, y, JOELHO[2] - .002), .182, "canela_" + L)
        coluna((x, y), [(.23, .30), (.29, .42), (.30, .58), (.26, .69), (.18, JOELHO[2] - .015)], terra, "canela_" + L)
        pata(m, osso, reais, (x + s * .03, y - .05), .36, 1.0, "pe_" + L, est=1.16)
    return m.objeto(nome, arm, mats)


def junta(m, c, r, o):
    """Bola de miolo dentro do anel: a junta dobrada mostra só um fio de luz, não um disco."""
    V, F = bola(r, r, r, 16, 10)
    m.mais(V + c, F, "miolo", o)


def pata(m, osso, reais, c, z, k, o, est=1.0, terra="terra"):
    """A roda raiada dos pés de A, `k` vezes maior: miolo de terra, nove ossos em raio e quatro omoplatas. z = altura do cimo."""
    z0 = z - .36 * k
    V, F = torno([(.33, 0), (.355, .05), (.31, .14), (.25, .26), (.23, .36)])
    m.mais(V * k * (1, est, 1) + (*c, z0), F, terra, o)
    for i in range(9):
        V, F = osso(.38)
        q = por(por(V, (0, 0, 0), (42, 0, 0)) + (0, -.335, .195), (0, 0, 0), (0, 0, 40 * (i + .5)))
        m.mais(q * k * (1, est, 1) + (*c, z0), F, "osso_claro", o)
        if reais:                                                    # conceito: mais uma volta de ossos, sujos, entre os de fora
            q = por(por(osso(.30)[0], (0, 0, 0), (50, 0, 0)) + (0, -.285, .215), (0, 0, 0), (0, 0, 40 * i))
            m.mais(q * k * (1, est, 1) + (*c, z0), F, "osso_velho", o)
    for i in range(4):
        V, F = bloco(.24, .22, .035, .015)
        m.mais(por(por(V, (0, -.255, .275), (46, 0, 0)), (0, 0, 0), (0, 0, 90 * i + 45)) * k + (*c, z0), F, terra, o, False)


# ----------------------------------------------------------------------------------------------- poses
def posar(arm, giros=None, membros=None, raiz=(0, 0, 0), soltos=None):
    """giros: {osso: (x, y, z)} graus, somados ao pai. membros: {"braco_E": (onde fica a ponta, para onde dobra, giro da ponta no mundo)}.
    raiz: quanto o quadril anda. soltos: {osso: (centro, onde, giros)}, bloco largado."""
    giros, membros, soltos = giros or {}, membros or {}, soltos or {}
    H = {n: Vector(c) for n, _, c in OSSOS}
    G, T = {}, Matrix.Translation
    for n, pai, _ in OSSOS:
        P = G[pai] if pai else Matrix.Identity(4)
        h = H[n]
        if n in soltos:
            c, onde, g = soltos[n]
            G[n] = T(Vector(onde)) @ rot(*g) @ T(-Vector(c))
            continue
        if n in G:
            continue
        G[n] = P @ T(h) @ rot(*giros.get(n, (0, 0, 0))) @ T(-h)
        if n == "quadril":
            G[n] = T(Vector(raiz)) @ G[n]
        if n in membros:
            L = n[-1]
            b, c = ("antebraco_" + L, "punho_" + L) if n.startswith("braco") else ("canela_" + L, "pe_" + L)
            alvo, polo, gira = membros[n]
            alvo, pa = Vector(alvo), P @ h
            l1, l2 = (H[b] - h).length, (H[c] - H[b]).length
            d = alvo - pa
            if d.length > (l1 + l2) * .999:
                print(f"  aviso: {n} não chega ({d.length:.2f} de {l1 + l2:.2f} m)")
                d = d.normalized() * (l1 + l2) * .999
            u = d.normalized()
            w = Vector(polo) - u * Vector(polo).dot(u)
            w.normalize()
            k = (l1 ** 2 - l2 ** 2 + d.length ** 2) / (2 * d.length)
            cot = pa + u * k + w * math.sqrt(max(0, l1 ** 2 - k ** 2))
            fim = pa + d
            R = P.to_3x3()
            R1 = (R @ (H[b] - h)).rotation_difference(cot - pa).to_matrix() @ R
            R2 = (R1 @ (H[c] - H[b])).rotation_difference(fim - cot).to_matrix() @ R1
            G[n] = T(pa) @ R1.to_4x4() @ T(-h)
            G[b] = T(cot) @ R2.to_4x4() @ T(-H[b])
            G[c] = T(fim) @ (rot(*gira) if gira is not None else R2.to_4x4()) @ T(-H[c])
    for b in arm.data.bones:
        rp = (b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else b.matrix_local
        pp = (G[b.parent.name] @ b.parent.matrix_local) if b.parent else Matrix.Identity(4)
        arm.pose.bones[b.name].matrix_basis = rp.inverted() @ pp.inverted() @ G[b.name] @ b.matrix_local
    bpy.context.view_layer.update()
    return G


def _pe(x, y, z=.32, g=(0, 0, 0)):
    return (x, y, z), (0, -1, 0), g


def pose_parada(arm, p=None):
    """Punho direito plantado à frente, com o peso; o esquerdo atrás, solto do chão, pronto. Ombros torcidos, ombro esquerdo mais alto."""
    return posar(arm, {"quadril": (2, 0, -4), "tronco": (13, -5, 13), "ombros": (-7, -3, 4)},
                 {"braco_D": ((-1.58, -.86, .44), (-.5, .9, 0), (0, 0, 10)), "braco_E": ((1.74, -.26, 1.00), (.7, .8, 0), (-20, -14, 0)),
                  "coxa_E": _pe(.56, -.24, g=(0, 0, 10)), "coxa_D": _pe(-.54, .42, g=(0, 0, -14))}, (-.02, .08, -.12))


def pose_aviso(arm, p=None):
    """0,35 a 0,62 s: o punho direito parado no alto; o esquerdo e os pés seguram o peso."""
    return posar(arm, {"quadril": (0, 0, 8), "tronco": (4, -7, 16), "ombros": (-6, -7, 6)},
                 {"braco_D": ((-1.62, -.30, 4.45), (-.7, .7, 0), (-72, 0, 6)), "braco_E": ((1.86, -.62, 1.22), (.5, .9, 0), (-24, -12, -10)),
                  "coxa_E": _pe(.56, -.26, g=(0, 0, 10)), "coxa_D": _pe(-.54, .38, g=(0, 0, -14))}, (.05, .04, -.12))


def pose_baque(arm, p=None):
    """0,70 s: o punho no chão, à frente e quase ao meio."""
    return posar(arm, {"quadril": (10, -3, 6), "tronco": (26, -8, 8), "ombros": (-12, -4, 4)},
                 {"braco_D": ((-.85, -1.20, .44), (-.8, .5, .2), (0, 0, 10)), "braco_E": ((1.85, -.05, 1.25), (.6, .8, 0), (-14, -12, 0)),
                  "coxa_E": _pe(.56, -.26, g=(0, 0, 10)), "coxa_D": _pe(-.54, .38, g=(0, 0, -14))}, (-.05, .06, -.22))


def pose_aviso_pe(arm, p=None):
    """Para comparar: a mesma pisada feita com o pé."""
    return posar(arm, {"quadril": (2, 6, 0), "tronco": (12, 6, -6), "ombros": (-8, 3, 0)},
                 {"braco_D": ((-1.60, -.70, .95), (-.5, .9, 0), (0, 0, 10)), "braco_E": ((1.72, -.45, .46), (.7, .8, 0), (-16, -14, 0)),
                  "coxa_D": _pe(-.62, -.30, .72, (-8, 0, -14)), "coxa_E": _pe(.42, .10, g=(0, 0, 10))}, (.16, .06, -.04))


def pose_passo(arm, p=None):
    """À beira do baque: pé esquerdo e punho direito à frente, pés 1,05 m um do outro."""
    return posar(arm, {"quadril": (6, 0, 5), "tronco": (14, 2, -10), "ombros": (-8, 2, -6)},
                 {"braco_D": ((-1.52, -.95, .50), (-.5, .9, 0), (-6, 0, 8)), "braco_E": ((1.66, .30, .56), (.6, .8, 0), (14, 0, 0)),
                  "coxa_E": _pe(.50, -.50, .36), "coxa_D": _pe(-.50, .55, .32)}, (0, -.02, -.23))


def pose_nascer(arm, p=None):
    """Meio do nascer (0,80 s): os ombros fora da terra, um punho já apoiado, o outro a romper para o alto."""
    return posar(arm, {"quadril": (0, 0, 0), "tronco": (14, -10, 14), "ombros": (-6, -8, 6)},
                 {"braco_D": ((-1.95, -.95, .44), (-.6, .5, .9), (0, 0, 12)), "braco_E": ((1.72, -.60, 3.05), (.9, .4, 0), (-80, 0, -8))}, (0, .10, -1.60))


def pose_monte(arm, p=None):
    """Fim da queda: blocos largados à mão, só para medir o que cabe."""
    v = lambda c, o, g: (c, o, g)  # noqa: E731
    s = {"quadril": v((0, .1, 1.24), (.10, .55, .20), (12, 0, 20)), "tronco": v((0, .06, 1.96), (.02, .45, .42), (100, 0, 30)), "ombros": v((0, -.15, 2.95), (0, -.25, .42), (48, 5, 8)),
         "verga_E": v((.77, -.05, 2.9), (.86, -.20, .32), (62, 22, -20)), "verga_D": v((-.77, -.05, 2.85), (-.84, -.28, .30), (70, -18, 24))}
    for l, k in (("E", 1), ("D", -1)):
        s |= {"braco_" + l: v((k * 1.40, .02, 2.3), (k * 1.10, .48, .32), (84, 0, k * 70)), "antebraco_" + l: v((k * 1.40, .02, 1.05), (k * 1.36, -.45 - .1 * k, .33), (90, 0, k * 24)),
              "punho_" + l: v((k * 1.40, 0, .28), (k * 1.62, .22, .24), (24, k * 14, 0)), "coxa_" + l: v((k * .40, .10, 1.0), (k * .45, .85, .28), (90, 0, k * 60)),
              "canela_" + l: v((k * .40, .10, .5), (k * .72, -.85, .27), (90, 0, k * 40)), "pe_" + l: v((k * .43, .05, .18), (k * 1.05, -.92, .18), (10, k * 10, 0))}
    s |= {"solto_1": v((.72, .1, 3.5), (.52, .10, .68), (20, 0, 50)), "solto_2": v((.2, .1, 3.6), (.10, -.98, .12), (0, 0, 70)),
          "solto_3": v((-.3, .1, 3.6), (-.40, .20, .70), (-15, 0, -40)), "solto_4": v((-.9, .06, 3.2), (-.60, -.70, .30), (70, 0, 20))}
    return posar(arm, soltos=s)


POSES = [(pose_aviso, "aviso: punho no alto"), (pose_baque, "baque: 0,70 s"), (pose_passo, "passo"), (pose_nascer, "nascer: a meio"), (pose_monte, "monte")]


# ----------------------------------------------------------------------------------------------- provas
class Prova:
    def __init__(s, mats, gente, com_a=False):
        s.gente = gente
        s.luz = mats["luz_dos_mortos"]
        s.arm = esqueleto()
        s.ob = construir(s.arm, mats)
        s.a = None
        if com_a:
            a = A.esqueleto()
            s.a = (a, A.construir(A.PROPOSTA, a, mats, nome="malha_a"))
            A.pose_parada(a, A.PROPOSTA)

    def usar(s, pose=pose_parada, az=0, com=((-2.25, .25), (2.35, .35)), a=False):
        pose(s.arm)
        b = s.luz.node_tree.nodes["Principled BSDF"]                 # desfeito, a luz já se apagou (0,25 s)
        cor = BL.hex_para_linear(DESIGN["paleta"]["miolo" if pose is pose_monte else "luz_dos_mortos"])
        b.inputs["Base Color"].default_value, b.inputs["Emission Color"].default_value = cor, cor
        s.ob.hide_render = a
        for arm in [s.arm] + ([s.a[0]] if s.a else []):
            arm.rotation_euler = (0, 0, math.radians(az))
        if s.a:
            s.a[1].hide_render = not a
        for (raiz, malhas), onde, g in zip(s.gente, com or (None, None), (18, -18)):
            for q in malhas:
                q.hide_render = onde is None
            if onde:
                raiz.location, raiz.rotation_euler = (*onde, 0), (0, 0, math.radians(g))
        bpy.context.view_layer.update()


CAIXA = (390, 56, 890, 596)                                    # 500 x 540 pixels do jogo


def folha(saida=AQUI / "blockout_b.jpg"):
    mats, _ = A.cena()
    P = Prova(mats, A.acompanhantes())
    L = 8 * (CAIXA[2] - CAIXA[0])
    faixa = lambda t: A.escrever(Image.new("RGB", (L, 46), "#15171D"), t, 24)  # noqa: E731

    def linha(ims, w=L, fundo="#15171D"):
        T = Image.new("RGB", (w, max(i.height for i in ims)), fundo)
        x = 0
        for i in ims:
            T.paste(i, (x, 0))
            x += i.width
        return T
    I = []
    for az, t in A.DIRECOES:
        P.usar(az=az)
        I.append(A.escrever(A.foto(CAIXA), t, 26))
    l = [faixa("1. Forma B. Câmera do jogo (42 graus, 14 m), duas vezes maior do que na tela"), linha(I[:4]), linha(I[4:]),
         faixa("2. No tamanho do jogo (1280 x 720)"), linha([i.resize((500, 540), Image.LANCZOS) for i in I])]
    r = []
    for f, t in POSES + [(pose_aviso_pe, "para comparar: aviso com o pé")]:
        P.usar(f, 25)
        r.append(A.escrever(A.foto(CAIXA, 4 / 3), t, 24))
    l += [faixa("3. Poses, virado 25 graus"), linha(r)]
    r = []
    for t, az, com in (("atrás, a 1,5 m", 0, ((-.55, 1.5), (.55, 1.5))), ("atrás, a 2 m", 0, ((-.55, 2.0), (.55, 2.0))), ("atrás, a 3 m", 0, ((-.55, 3.0), (.55, 3.0))),
                       ("virado 45, atrás a 1,5 m", 45, ((-.55, 1.5), (.55, 1.5))), ("de lado, atrás a 1,5 m", 90, ((-.55, 1.5), (.55, 1.5))), ("aviso de lado", 90, ((-2.25, .25), (2.35, .35)))):
        P.usar(pose_aviso if t.startswith("aviso") else pose_parada, az, com)
        r.append(A.escrever(A.foto(CAIXA, 4 / 3), t, 24))
    l += [faixa("4. Quem fica atrás"), linha(r)]
    r = []
    for f, az, t in [(pose_parada, a, t) for a, t in A.DIRECOES] + [(f, 25, t.split(":")[0]) for f, t in POSES]:
        P.usar(f, az)
        w = L // 13
        c, c2 = A.foto(CAIXA, .52, contorno=True), A.foto(CAIXA, .7, contorno=True)
        T = Image.new("RGB", (w, 34 + c2.height + c.height), "#E9E6DE")
        T.paste(c2.crop(((c2.width - w + 6) // 2, 0, (c2.width + w - 6) // 2, c2.height)), (3, 34))
        T.paste(c, ((w - c.width) // 2, 34 + c2.height))
        ImageDraw.Draw(T).text((8, 6), t, fill="#222", font=A.fonte(20))
        r.append(T)
    l += [faixa("5. Contorno preto. Em baixo, no tamanho da prova dura: 64 px por homem"), linha(r, fundo="#E9E6DE")]
    T = Image.new("RGB", (L, sum(i.height for i in l)))
    y = 0
    for i in l:
        T.paste(i, (0, y))
        y += i.height
    T.save(saida, quality=80, optimize=True)


VIRADO, RECUO = 15, .30                                      # menos virado do que A (32) e 0,30 mais para trás: maior, só assim cabe na mesma câmera
LUGARES = ((-2.3, -.72), (2.33, -.30))                         # onde ficam o Venâncio e o lacaio no conceito


def conceito(saida, larg=1600, am=96):
    """A mesma cena, luz e câmera do conceito de blockout.py, com a forma B."""
    mats, chao = A.cena()
    gente = A.acompanhantes()
    reais = A.ossos_de_verdade()
    arm = esqueleto()
    construir(arm, mats, reais, "malha_conceito")
    A.materiais_conceito(mats)
    mats["luz_dos_mortos"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.0
    pose_parada(arm)
    arm.rotation_euler, arm.location = (0, 0, math.radians(VIRADO)), (0, RECUO, 0)
    for (raiz, _), onde, g in zip(gente, LUGARES, (24, -22)):
        raiz.location, raiz.rotation_euler = (*onde, 0), (0, 0, math.radians(g))
    s = bpy.context.scene
    ch = BL.material("chao", "#55565A", .9).node_tree                  # fundo neutro: claro no meio, escuro nas beiras
    co, gr, mr = ch.nodes.new("ShaderNodeTexCoord"), ch.nodes.new("ShaderNodeVectorMath"), ch.nodes.new("ShaderNodeMapRange")
    gr.operation = "LENGTH"
    ch.links.new(co.outputs["Object"], gr.inputs[0])
    ch.links.new(gr.outputs["Value"], mr.inputs[0])
    for i, v in ((1, 1.5), (2, 9), (3, .12), (4, .018)):
        mr.inputs[i].default_value = v
    ch.links.new(mr.outputs[0], ch.nodes["Principled BSDF"].inputs["Base Color"])
    w = s.world.node_tree.nodes["Background"]
    w.inputs[1].default_value = .30
    bpy.data.objects["chave"].rotation_euler = [math.radians(g) for g in (48, -38, 0)]
    bpy.data.lights["chave"].energy = 3.6
    bpy.data.lights["contra"].energy = 2.0
    bpy.data.objects["contra"].rotation_euler = [math.radians(g) for g in (-58, 30, 0)]
    y, z = perfil(0)[2]
    l = bpy.data.lights.new("nicho", "POINT")
    l.energy, l.color, l.shadow_soft_size = 14, BL.hex_para_linear(DESIGN["paleta"]["luz_dos_mortos"])[:3], .06
    o = bpy.data.objects.new("nicho", l)
    s.collection.objects.link(o)
    bpy.context.view_layer.update()
    o.location = arm.matrix_world @ arm.pose.bones["ombros"].matrix @ arm.data.bones["ombros"].matrix_local.inverted() @ Vector((0, y - .16, z + .05))
    s.cycles.max_bounces = 6
    im = A.foto((0, 0, 1600, 1200), larg / 1600, am, cam=27, longe=15, mira=(.0, 0, 1.58), tela=(1600, 1200), campo=17)
    im.save(saida, optimize=True)


def mapa(s_ob, caixa=CAIXA):
    """Um raio por pixel do jogo. 0 chão; 1 a 5 as cores; 6 o nicho."""
    s, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    e = math.radians(A.CAMERA)
    d = Vector((0, -math.cos(e), math.sin(e)))
    o, R, f = Vector((0, 0, A.MIRA)) + d * A.LONGE, d.to_track_quat("Z", "Y").to_matrix(), 360 / math.tan(math.radians(A.CAMPO / 2))
    x0, y0, x1, y1 = caixa
    nomes, M = list(DESIGN["paleta"]), np.zeros((y1 - y0, x1 - x0), int)
    me = s_ob.data
    grupo = {g.index: g.name for g in s_ob.vertex_groups}
    for j in range(y0, y1):
        for i in range(x0, x1):
            ok, _, _, k, ob, _ = s.ray_cast(dg, o, R @ Vector((i + .5 - 640, 360 - j - .5, -f)))
            if ok and ob.name == s_ob.name:
                p = me.polygons[k]
                c = me.materials[p.material_index].name
                M[j - y0, i - x0] = 6 if c == "luz_dos_mortos" and grupo[me.vertices[p.vertices[0]].groups[0].group] in ("ombros", "pelvis") else 1 + nomes.index(c)
    return M


def medir():
    """Vão, nicho, tamanho e quem fica atrás, para a B e para a proposta de A, com a mesma régua."""
    mats, _ = A.cena()
    P = Prova(mats, [], com_a=True)
    s = bpy.context.scene
    for letra, ob in (("A", P.a[1]), ("B", P.ob)):
        print("FORMA", letra)
        P.ob.hide_viewport, P.a[1].hide_viewport = letra == "A", letra == "B"
        for az in range(0, 360, 15):
            P.usar(az=az)
            M = mapa(ob)
            B = M > 0
            ys, xs = np.nonzero(B)
            furo = [(~l[q[0]:q[-1] + 1]).sum() for l in B for q in [np.nonzero(l)[0]] if len(q)]
            furo = np.array(furo)
            print(f"  {az:3d}: {np.ptp(xs) + 1} x {np.ptp(ys) + 1} px; cheio {B.sum()}; chão entre os membros {furo.sum()} px2, {100 * furo.sum() / (B.sum() + furo.sum()):.0f}%, linhas com mais de 20 px: {(furo > 20).sum()}; nicho {(M == 6).sum()}")
        e = math.radians(A.CAMERA)
        o = Vector((0, 0, A.MIRA)) + Vector((0, -math.cos(e), math.sin(e))) * A.LONGE
        for az in (0, 45, 90):
            P.usar(az=az)
            dg = bpy.context.evaluated_depsgraph_get()
            for y in (1.0, 1.5, 2.0, 2.5, 3.0, 3.5):
                l = []
                for x in (-1.3, -.93, -.5, 0, .5, .93, 1.3):
                    h = [s.ray_cast(dg, o, Vector((x + w, y, z)) - o, distance=(Vector((x + w, y, z)) - o).length)[0] for z in np.linspace(.1, 1.75, 12) for w in np.linspace(-.22, .22, 5)]
                    l.append(100 * np.mean(h))
                print(f"  virado {az}, atrás a {y} m: média {np.mean(l):.0f}%;", " ".join(f"{v:.0f}" for v in l))


def escolha(saida=AQUI / "escolha.jpg"):
    """A à esquerda, B à direita: os dois conceitos e, por baixo, os dois no tamanho do jogo, de frente, a 45 graus e de lado."""
    mats, _ = A.cena()
    gente, reais = A.acompanhantes(), A.ossos_de_verdade()
    a, b = A.esqueleto(), esqueleto()
    oa, ob = A.construir(A.PROPOSTA, a, mats, reais, "malha_a"), construir(b, mats, reais, "malha_b")
    A.materiais_conceito(mats)
    A.pose_parada(a, A.PROPOSTA)
    pose_parada(b)
    L, H = 1500, 1125
    w, h = L // 3, 540
    T = Image.new("RGB", (2 * L + 24, 150 + H + 24 + h), "#ECEAE4")
    d = ImageDraw.Draw(T)
    for k, (letra, f) in enumerate((("A", "conceito_proposta.png"), ("B", "conceito_b.png"))):
        x = k * (L + 24)
        d.text((x + L / 2, 78), letra, fill="#1B1C20", font=A.fonte(130), anchor="mm")
        T.paste(Image.open(AQUI / f).convert("RGB").resize((L, H), Image.LANCZOS), (x, 150))
        oa.hide_render, ob.hide_render = letra == "B", letra == "A"
        for i, az in enumerate((0, 45, 90)):
            a.rotation_euler = b.rotation_euler = (0, 0, math.radians(az))
            for (raiz, _), onde, g in zip(gente, ((-2.25, .25), (2.35, .35)), (18, -18)):
                raiz.location, raiz.rotation_euler = (*onde, 0), (0, 0, math.radians(g))
            bpy.context.view_layer.update()
            T.paste(A.foto(CAIXA, 1, am=64), (x + i * w, 150 + H + 24))
    T.save(saida, quality=88, optimize=True)


def teste(fora):
    mats, _ = A.cena()
    P = Prova(mats, A.acompanhantes())
    r = []
    for f, az in ((pose_parada, 0), (pose_parada, 45), (pose_parada, 90), (pose_parada, 315), (pose_aviso, 25), (pose_baque, 25), (pose_passo, 25), (pose_nascer, 25), (pose_monte, 25)):
        P.usar(f, az)
        r.append(A.foto(CAIXA, 1.4, am=8))
    w, h = r[0].size
    T = Image.new("RGB", (w * 3, h * 3))
    for i, q in enumerate(r):
        T.paste(q, (i % 3 * w, i // 3 * h))
    T.save(fora)


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "folha"
    if modo == "conceito":
        conceito(sys.argv[2] if len(sys.argv) > 2 else AQUI / "conceito_b.png", *[int(v) for v in sys.argv[3:]])
    elif modo == "teste":
        teste(sys.argv[2])
    elif modo == "medir":
        medir()
    elif modo == "escolha":
        escolha()
    elif modo == "folha":
        folha()
