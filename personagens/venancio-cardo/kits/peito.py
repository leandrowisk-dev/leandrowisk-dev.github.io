"""Encaixe `peito`: 2 ombreiras (calota + 2 telhas), arreio, peça do peito, vértebra-mestra e coluna com trilho.

Forma-base igual nos 6 níveis (`CALOTA`, `TELHAS`, folgas); o nível entra na beirada, no relevo, no material e no
que cresce na quina de fora. Tudo menos a coluna é modelado na pose de costura e levado ao descanso no fim.
Carta do ombro: a (mm) + = frente; b (mm) = 0 no pescoço, ~85 na quina do ombro, descendo pelo braço.
"""
from __future__ import annotations

import math

import numpy as np
from mathutils import Vector

import armadura as ARM
import comum as C
import volume as V
from volume import caixa2, gauss, liso, smax, smin

P = C.P
CALOTA = [(-87, 122), (-92, 100), (-90, 68), (-79, 32), (-60, 8), (-32, -2), (0, -4), (32, -2), (58, 7), (76, 30), (87, 66),
          (89, 98), (84, 120)]
FIM = {0: 138.0, 1: 173.0, 2: 206.0}             # onde acaba o meio de cada placa (b)
MEIA = {0: 88.0, 1: 88.0, 2: 77.0}
INICIO = {1: 122.0, 2: 158.0}
FOLGA = {0: 10.5, 1: 5.8, 2: 2.0}
ESP = {1: 7.0, 2: 10.0, 3: 4.0, 4: 5.0, 5: 5.0, 6: 6.0}
CHAPA = {1: "couro_gasto", 2: "ferro", 3: "aco", 4: "aco_escurecido", 5: "prata", 6: "metal_preto"}


# ==========================================================================
# Beirada de baixo de cada placa: b em função de a
# ==========================================================================
def beirada(n, k, a, sg):
    """Linha de baixo da placa k no nível n (mm em b para cada a)."""
    lg = MEIA[k]
    u = np.clip(a / lg, -1, 1)
    b = FIM[k] - (16 if k == 0 else 10) * u ** 2
    if n == 1:                                            # couro cortado à faca: mole e rasgado
        r = np.random.default_rng(40 + k + (sg > 0) * 7)
        for c, w, f in zip(np.linspace(-.8, .8, 5) + r.uniform(-.1, .1, 5), r.uniform(14, 30, 5), r.uniform(4, 13, 5)):
            t = r.uniform(-.6, .6) * w / 2
            x = a - c * lg
            b = b - f * np.clip(np.where(x < t, (x + w / 2) / (w / 2 + t), (w / 2 - x) / (w / 2 - t)), 0, 1)
        b = b + 1.6 * np.sin(a / 7.0 + k * 2) + 1.0 * np.sin(a / 3.1 + k)
    elif n == 3:                                          # a chapa recua: quem faz a beirada são as penas
        b = b - (12 if k == 0 else 16)
    elif n == 4:                                          # curva limpa que cai numa ponta só
        b = b - 2 + 14 * np.cos(np.clip(u, -1, 1) * math.pi / 2) ** 3
    elif n == 5:                                          # uma ponta suave de arco no meio
        b = b + 9 * np.clip(1 - np.abs(u) * 1.6, 0, 1) ** 1.3
    elif n == 6:                                          # três ganchos largos, virados para trás
        q = ((a + lg) / (2 * lg) * 3) % 1.0
        b = b - 5 + 17 * np.where(q < .72, (q / .72) ** 1.7, (1 - (q - .72) / .28) ** .8)
    return b


def penas_da_beira(ctx, c, nome, k, top, sg):
    """Nível 3: fila de penas telhadas. O cálamo entra sob o friso da beirada, cada pena cobre um terço da vizinha e a
    fila acompanha a placa de baixo; só a ponta abre um pouco para fora, e é ela que faz o contorno."""
    m, comp, larg, abre = {0: (9, 60, 34, 16), 1: (9, 60, 34, 17), 2: (8, 62, 34, 19)}[k]
    ps = []
    bm = float(c.b.max()) - 1
    for q, u in enumerate(np.linspace(-1, 1, m)):
        x = u * (MEIA[k] - 13)
        y = float(beirada(3, k, np.array([x]), sg)[0]) - 5.5
        h = float(C.no_campo(c, top, x, y - 3))
        L = comp * (1 - .20 * u * u - .18 * u ** 4 + (.05 if q % 2 else -.02))      # curta nas quinas: o braço erguido dobra a mozeta ali
        pts = []
        for t in np.linspace(0, 1, 7):
            a_, b_, hh = x + 13 * u * (1 - .6 * u * u) * t, y + L * t, h - .6 + 3.0 * math.sin(math.pi * min(t * 1.4, 1)) * (k < 2) + (abre + 7 * u ** 4) * t ** 2.4
            if b_ <= bm:
                p, nn = C.no_carta(c, a_, b_, hh)
            else:                                                      # passou do fim da carta: segue reto pela tangente
                p, nn = C.no_carta(c, a_, bm, hh)
                p0, _ = C.no_carta(c, a_, bm - 6, hh)
                p = p + (p - p0) / 6 * (b_ - bm)
            pts.append(p)
            if t == 0:
                n0 = nn
        ps.append(C.pena(pts, larg * (1 - .10 * abs(u)), n0 * .5 + nn * .5, alto=2.6, giro=.17, curta=True))
    return C.solido(f"{nome}_penas{k}", ps, ctx.mat("aco"), 24)


def contorno(n, k, sg):
    lg = MEIA[k]
    if k == 0:
        topo = np.array(CALOTA, float)
        lat = float(beirada(n, 0, np.array([-84.0]), sg)[0]), float(beirada(n, 0, np.array([82.0]), sg)[0])
        topo[0] = (-86, lat[0] - 8)
        topo[-1] = (84, lat[1] - 8)
        a1, a0 = 82, -84
    else:
        b0 = INICIO[k]
        e = float(beirada(n, k, np.array([-lg + 4.0]), sg)[0]), float(beirada(n, k, np.array([lg - 4.0]), sg)[0])
        topo = np.array([(-lg, e[0] - 8), (-lg + 1, b0 + 14), (-lg + 11, b0 + 2), (-lg * .4, b0), (lg * .4, b0), (lg - 11, b0 + 2),
                         (lg - 1, b0 + 14), (lg, e[1] - 8)], float)
        a1, a0 = lg - 4, -lg + 4
    x = np.linspace(a1, a0, 360)
    return np.vstack([V.curva(topo, .7), np.stack([x, beirada(n, k, x, sg)], 1)]), V.curva(topo, .7)


# ==========================================================================
# Ombreira
# ==========================================================================
def raios_ombro(sg):
    """Rachaduras do nível 6: três troncos que nascem no alto e continuam de placa em placa."""
    s = 11 if sg > 0 else 23
    out = {0: [], 1: [], 2: []}
    for q, (a0, a1, a2, a3) in enumerate(((-56, -44, -50, -34), (4, -4, 10, 16), (58, 50, 44, 50))):
        out[0] += C.raio_quebrado((a0 * .55, 8 + 6 * q % 9), (a1, 140), s + q, passo=24, ramos=1, comp_ramo=(16, 26), meia=4.6)
        out[1] += C.raio_quebrado((a1, 122), (a2, 178), s + 10 + q, passo=19, ramos=0, meia=4.4)
        out[2] += C.raio_quebrado((a2, 158), (a3, 208), s + 20 + q, passo=17, ramos=0, meia=4.0) if q != 1 else []
    return out


def ombreira(n, ctx, c, lado):
    """[(k, [objetos])] na pose atual."""
    sg = ARM.LADOS[lado][2]
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    nome = f"omb_{lado}"
    es = ESP[n]
    aco = ctx.mat(CHAPA[n])
    saida = {0: [], 1: [], 2: []}
    bossa = {1: 13.0, 2: 27.0, 6: 24.0}.get(n, 20.0) * gauss(b - 80, 42) * gauss(a - 2, 84) + (30.0 * gauss(b - 88, 44) * gauss(a, 76) if n == 4 else 0)
    aba = {1: (0, 3, 4), 2: (8, 12, 17), 3: (0, 0, 0), 4: (0, 18, 28), 5: (0, 4, 6), 6: (0, 5, 8)}[n]          # a beira de baixo de cada placa abre para fora
    trincas = raios_ombro(sg) if n == 6 else None
    topos = {}
    for k in (0, 1, 2):
        pol, _ = contorno(n, k, sg)
        e = c.contorno(pol)
        lb = beirada(n, k, a, sg) - b                                # mm até a beirada de baixo (medida em b)
        dn = FOLGA[k] + (bossa - 2.0 * liso(26, 4, b) if k == 0 else 0) + 0 * b
        b0, b1, lg = (0, FIM[0], MEIA[0]) if k == 0 else (INICIO[k], FIM[k], MEIA[k])
        v = np.clip((b - b0) / (b1 - b0), 0, 1)
        dn = dn + aba[k] * v ** 2
        rel = np.zeros_like(b)
        furo = None
        if k:
            rel += 1.6 * np.clip(1 - ((v - .5) / .62) ** 2, 0, 1)      # lombo da lâmina
        if n == 1:                                                    # couro: onda mole, beira que esgarça para fora
            rel += .8 * V.ruido(a.shape, 26, 5 + k) + 2.2 * liso(16, 0, np.abs(e)) * (.6 + .5 * V.ruido(a.shape, 14, 8 + k))
            if k == 0:                                                # a rachadura costurada
                r0 = V.curva([(26, 22), (17, 48), (24, 70), (9, 92), (13, 112)], .6)
                x, t = c.dist(r0, True)
                furo = x - 3.4 * np.sin(np.pi * np.clip(t, .02, .98)) ** .6
                rel += 1.8 * gauss(x - 4, 4)
        elif n == 2:                                                  # ferro batido: mossas de martelo e beira dobrada
            r = np.random.default_rng(9 + k)
            pt = np.stack([r.uniform(-95, 95, 260), r.uniform(-8, 212, 260)], 1)
            from scipy.spatial import cKDTree
            d, _ = cKDTree(pt).query(np.stack([a.ravel(), b.ravel()], 1))
            rel += .10 * np.minimum(d.reshape(a.shape), 9) + 1.8 * liso(6.5, 5, np.abs(e)) * liso(0, 1.5, np.abs(e))
        elif n == 3 and k == 0:                                       # chapa lisa com uma aresta viva da gola à quina
            rel += 5.0 * np.clip(1 - np.abs(a - 2) / 46, 0, 1) * liso(4, 40, b)
        elif n == 4 and k == 0:                                       # cinco gomos que abrem do pescoço para a quina
            fi = np.degrees(np.arctan2(a, b + 74))
            g = ((fi + 33) / 66 * 5) % 1.0
            rel += 10.0 * (np.abs(np.sin(np.pi * g)) ** .75 - .35) * liso(-8, -22, e) * liso(4, 30, b)
        elif n == 6:
            rel += 1.4 * liso(12, 2, np.abs(e))
        if n == 4 and k == 0:
            jan = C.quatro_lobos(a + 2, b - 62, 33)
            furo = jan
        if n == 6:
            tr = C.rachaduras(c, trincas[k])
            rel = rel - 3.4 * liso(3.0, .2, tr)
        d2 = e if furo is None else smax(e, -furo, .6)
        top = dn + es + rel
        topos[k] = top
        tr_n = {0: (780, 520, 420, 720, 520, 690), 1: (290, 260, 170, 160, 180, 280), 2: (260, 230, 150, 150, 200, 300)}[k][n - 1]
        rach, barra, cheio = [], [], top
        if n == 1:                                                    # onde a corda entra no couro: rachadura e barra
            rach = [(float(np.interp(y, r0[:, 1], r0[:, 0])), y) for y in (34, 54, 74, 94)] if k == 0 else []
            barra = [(x, float(beirada(1, k, np.array([x]), sg)[0])) for x in np.linspace(-lg * .76, lg * .76, 4 if k == 0 else 3)]
            cheio = C.furos(c, C.furos_x(c, top, rach, 27, 13, 6), [(x - 7, y - 17) for x, y in barra], 5.5)
        saida[k].append(C.folha(f"{nome}_p{k}", c, d2, dn, cheio, aco, tr_n, boleado=3.2 if n == 1 else (.7 if n in (3, 6) else 1.2),
                                vivo=48 if n == 1 else 36))
        # ---- o que é do nível
        s = saida[k]
        if n == 1:
            cordas = []
            for x, y in rach:
                cordas += C.ponto_x(c, x, y, 27, 13, top, 6)
            for x, y in barra:                                        # barra chuleada: sai do furo e dobra na beira
                cordas.append(C.corda(np.array([C.no_carta(c, x + dx, y + dy, top + dh)[0] for dx, dy, dh in
                                                ((-7.2, -17.5, -6), (-6.8, -16.5, .3), (-5, -12, 2.4), (-1, -3, 2.2), (2.5, 3.6, -2.5), (4, 1, -es - 4))]), 5.5))
            s.append(C.cordas(f"{nome}_corda{k}", cordas, ctx.mat("corda")))
        if n == 2:
            if k == 0:                                                # aba levantada junto ao pescoço: chapa em pé, de beira dobrada
                x = np.linspace(-80, 80, 60)
                u = np.linspace(-1, 1, 17)
                s.append(C.friso(f"{nome}_aba", c, np.stack([x, 17 + 40 * (x / 80) ** 2], 1), 2.6, 3 + 33 * np.clip(1 - np.abs(u) ** 4, 0, 1) ** .8, top, aco, fechada=False, n=17,
                                 perfil=[(-1, None), (-1, .84), (-1.9, .88), (-1.6, 1), (1.6, 1), (1.9, .88), (1, .84), (1, None)]))
                p = C.no_carta(c, 0, 17, 40)[0]
                print(f"[kits] aba do ombro {lado}: |x| {abs(p[0]) * 1000:.0f}, z {p[2]:.3f}")
            if k == 0:                                                # duas cintas do pescoço à beirada
                for q, x0 in enumerate((-46, 40)):
                    cin = np.maximum(np.abs(a - x0 - (b - 60) * .10 * np.sign(x0)) - 11, np.maximum(6 - b, 3 - lb))
                    s.append(C.folha(f"{nome}_cinta{q}", c, cin, top - .5, top + 3.4, aco, 130, boleado=.8))
                pr = [(x0 + (y - 60) * .10 * np.sign(x0), y) for x0 in (-46, 40) for y in (18, 56, 92, 122)]
                s.append(C.rebites(f"{nome}_reb{k}", c, pr, top + 3.4, ctx.mat("rebite"), 10, lados=6))
            else:
                y = (b0 + b1) / 2 + 9
                s.append(C.rebites(f"{nome}_reb{k}", c, [(x, y - 8 * (x / lg) ** 2) for x in (-lg + 12, -lg * .3, lg * .3, lg - 12)], top,
                                   ctx.mat("rebite"), 10, lados=6))
        if n == 3:
            s.append(C.friso(f"{nome}_fio{k}", c, C.recuar(pol, 3.2), 3.4, 2.4, top, ctx.mat("latao"), n=36 if k == 0 else 26, perfil=[(-1, None), (-.6, .9), (.6, .9), (1, None)]))
            s.append(penas_da_beira(ctx, c, nome, k, top, sg))
        if n == 4:
            larg = 12.0 if k == 0 else 10.0
            s.append(C.friso(f"{nome}_friso{k}", c, C.recuar(pol, larg / 2 - .5), larg / 2, 4.2, dn + es, ctx.mat("ouro"), n=44 if k == 0 else 30, saia=5))
            if k == 0:
                for q in range(6):                                    # nervura no fundo de cada sulco, do pescoço à beirada
                    f_ = math.radians(-33 + 66 * q / 5)
                    y = np.linspace(3, FIM[0] - 8, 60)
                    x = np.tan(f_) * (y + 74)
                    bom = (C.quatro_lobos(x + 2, y - 62, 33) > 3) & (np.abs(x) < 79 - 14 * (y > 105)) & (y < beirada(4, 0, x, sg) - 8)
                    for t in np.split(np.arange(60), np.flatnonzero(~bom)):
                        t = t[bom[t]]
                        if len(t) > 9:
                            s.append(C.friso(f"{nome}_ner{q}{t[0]}", c, np.stack([x[t], y[t]], 1), 3.2, 3.6, top, ctx.mat("ouro"), fechada=False, n=8,
                                             perfil=[(-1, None), (-.4, 1), (.4, 1), (1, None)], macio=1))
                s.append(C.friso(f"{nome}_aro", c, C.linha_quatro_lobos(36, -2, 62), 5.5, 6.0, dn + es + 2, ctx.mat("ouro"), n=44, saia=6))
                s.append(C.folha(f"{nome}_fundo", c, jan - 3, dn - .5, dn + 1.2, ctx.mat("fundo_janela"), 90, dentro_ate=2))
                s.append(osso_da_mao(ctx, f"{nome}_osso", c, -2, 62, 46, dn + 1.5, -.5 * sg))
        if n == 5:
            s.append(C.friso(f"{nome}_mold{k}", c, C.recuar(pol, 3.6), 3.8, 3.2, top, aco, n=46 if k == 0 else 32, perfil=[(-1, None), (-.55, 1), (.55, 1), (1, None)]))
            if k == 0:
                og = C.ogiva(a, 112 - b, 40, 8, 98)
                s.append(C.folha(f"{nome}_campo", c, og, top - 1, top + .9, ctx.mat("esmalte"), 150, dentro_ate=3))
                s.append(C.folha(f"{nome}_mold_og", c, np.abs(og - 1.5) - 3.2, top - 1, top + 3.8, aco, 200, boleado=1.6, dentro_ate=3))
                sinal = np.minimum(np.abs(np.hypot(a, b - 66) - 17) - 3.4,                   # sinal do livro: roda e haste em cruz fina
                                   np.maximum(np.minimum(np.abs(a), np.abs(b - 66)) - 2.6, np.abs(b - 66) + np.abs(a) - 32))
                s.append(C.folha(f"{nome}_sinal", c, np.maximum(sinal, og + 5), top + .4, top + 1.9, ctx.mat("runa"), 240, dentro_ate=2))
            else:
                y0 = (b0 + 14 + b1) / 2 + 5
                arc = b - (y0 - 10 * (a / lg) ** 2)
                fx = np.maximum(np.abs(arc) - 12, np.abs(a) - lg + 11)
                s.append(C.folha(f"{nome}_faixa{k}", c, fx, top - 1, top + .8, ctx.mat("esmalte"), 130, dentro_ate=3))
                s.append(C.folha(f"{nome}_luz{k}", c, runas(a, arc, 8.5, np.abs(a) - lg + 16), top + .3, top + 1.7, ctx.mat("runa"), 330,
                                 dentro_ate=2))
        if n == 6:
            s.append(C.folha(f"{nome}_luz{k}", c, np.maximum(tr, e + 1.5), dn + es - 4.5, dn + es - .4 + (rel + 3.4 * liso(3.0, .2, tr)) * .9,
                             ctx.mat("luz"), 250 if k == 0 else 115, boleado=.4, dentro_ate=2, passo=.7))
            esp = {0: [(-36, 100, 58), (0, 88, 72), (38, 100, 52)], 1: [(-28, 148, 50), (26, 148, 50)], 2: [(-22, 182, 40), (22, 182, 40)]}[k]
            ps = []
            for x, y, L in esp:
                p, nn = C.no_carta(c, x, y, top - 1)
                fora = np.array([sg, 0, 0])
                dr = nn * .75 + fora * .55 + np.array([0, -x / 160, .10 if k == 0 else -.45])
                ps.append(C.espinho(p, dr, L, 36 - 4 * k, cima=(0, 0, 1) if k == 0 else (sg * .2, 0, -1), curva=.30))
            s.append(C.solido(f"{nome}_esp{k}", ps, ctx.mat("osso_negro"), 28))
            s.append(C.friso(f"{nome}_quina{k}", c, C.recuar(pol, 1.6), 1.7, 1.6, top, ctx.mat("quina"), n=36 if k == 0 else 26, macio=1, perfil=[(-1, None), (0, 1), (1, None)]))
    # ---- o que cresce na quina de fora
    if n == 2:
        saida[0] += velas_do_ombro(ctx, c, nome, topos, sg, saida)
    if n == 5:
        ps = []
        for x, y, alt, dm in ((-34, 88, 42, 22), (0, 84, 64, 28), (32, 90, 38, 18)):
            p, nn = C.no_carta(c, x, y, topos[0] - 1)
            ps.append((p, nn, alt, dm, x))
        dr = [np.array([sg * .80, -x / 90, .75]) for *_, x in ps]
        saida[0].append(C.solido(f"{nome}_cristais", [C.cristal(p, d, al, dm) for (p, _, al, dm, _), d in zip(ps, dr)], ctx.mat("cristal"), 20))
        saida[0].append(C.solido(f"{nome}_gar", [C.varrer(np.array([p - d * .006, p + d * .003, p + d * .009]), np.array([1.35, 1.35, 1.12]) * dm / 2,
                                                          C.HEXA, ref=(0, 1, 0), ponta=False) for (p, _, al, dm, _), d in
                                                 ((q, d / np.linalg.norm(d)) for q, d in zip(ps, dr))], aco, 30))
    return [(k, [o for o in v if o]) for k, v in saida.items()]


def runas(x, y, meia, fora):
    """Fila cheia de letras entrelaçadas (rascunho: hastes, travessas e diagonais que se repetem)."""
    m = 17.0
    i = np.floor(x / m)
    u = x - (i + .5) * m
    t = (i % 4).astype(int) if isinstance(i, np.ndarray) else 0
    h = np.abs(u) - 1.7
    hh = np.minimum(np.abs(u + 5) - 1.6, np.abs(u - 5) - 1.6)
    dg = np.abs(u * .82 + y * .57) - 1.6
    tr = np.maximum(np.abs(y) - 1.6, np.abs(u) - 6.6)
    ch = np.maximum(np.abs(np.abs(y) - meia + 2) - 1.7, np.abs(u) - 6.6)
    r = np.select([t == 0, t == 1, t == 2, t == 3], [np.minimum(hh, dg), np.minimum(h, tr), np.minimum(hh, tr), np.minimum(h, ch)])
    return np.maximum(np.maximum(r, np.abs(y) - meia), fora)


def velas_do_ombro(ctx, c, nome, topos, sg, saida):
    """Dois tocos na quina de fora, com prato; a cera escorre pela calota e pelas telhas."""
    out, cer, pav, pra = [], [], [], []
    t0 = topos[0]
    lug = [(-22, 80, 64, 35, 3), (22, 88, 44, 31, 5)]
    for x, y, alt, dm, sm in lug:
        p, _ = C.no_carta(c, x, y, t0)
        eixo = np.array([sg * .10, 0, 1.0])
        p = p - np.array([0, 0, .002])
        pra.append(C.varrer(np.array([p + [0, 0, z] for z in (-.012, .000, .004, .0055)]), np.array([.45, 1.35, 1.5, 1.42]) * dm / 2, C.circulo(11),
                            ref=(0, 1, 0), ponta=False))
        v, bp = C.vela(p + np.array([0, 0, .004]), alt, dm, eixo, sm, lados=11)
        cer.append(v)
        pav.append(C.pavio(bp, 10, 4.2, eixo))
    out += [C.solido(nome + "_velas", cer, ctx.mat("cera"), 50), C.solido(nome + "_pavios", pav, ctx.mat("pavio")),
            C.solido(nome + "_pratos", pra, ctx.mat("ferro"), 30)]
    # escorridos: trilhas de b crescente, cortadas em cada placa
    tri = [(-30, 70, 118, 11), (-19, 74, 170, 13), (-8, 78, 104, 8), (14, 82, 150, 10), (25, 84, 188, 12), (34, 84, 112, 8)]
    for k in (0, 1, 2):
        a, b = c.a, c.b
        e = c.contorno(contorno(2, k, sg)[0])
        d = np.full(a.shape, 99.0, np.float32)
        for q, (x, y0, y1, r) in enumerate(tri):
            y = np.linspace(y0, y1, 40)
            cx = x + 3.5 * np.sin(b / 17 + q) + (b - y0) * .03 * q
            rr = np.interp(b, [y0, y0 + 14, y1 - 14, y1 - 5], [r * 1.25, r * .72, r * .60, r * .95])
            corpo = np.where(b < y0, np.hypot(a - cx, b - y0) - rr, np.where(b > y1 - rr, np.hypot(a - cx, b - y1 + rr) - rr, np.abs(a - cx) - rr))
            d = smin(d, corpo.astype(np.float32), 5.0)
            del y
        d = np.maximum(d, e + (.5 if k else -1.5))
        cima = topos[k] + 3.6 * np.sqrt(np.clip(-d / 7, 0, 1)) + .2
        o = C.folha(f"{nome}_cera{k}", c, d, topos[k] - 1.2, cima, ctx.mat("cera"), 240 if k == 0 else 125, boleado=1.5, dentro_ate=2)
        if o:
            (out if k == 0 else saida[k]).append(o)
    return out


def osso_da_mao(ctx, nome, c, a0, b0, comp, h, giro=0.0):
    """Falange deitada na janela: duas cabeças e a cana fina."""
    s = np.linspace(-1, 1, 9)
    r = 3.4 + 3.6 * np.abs(s) ** 3.2
    r[0] = r[-1] = 4.6
    cg, sg = math.cos(giro), math.sin(giro)
    pts = np.array([C.no_carta(c, a0 + x * comp / 2 * sg, b0 + x * comp / 2 * cg, h + 5.5)[0] for x in s])
    n = C.no_carta(c, a0, b0, h)[1]
    return C.solido(nome, [C.varrer(pts, np.stack([r, r * .8], 1), C.OSSO_CHATO, ref=n, ponta=False)], ctx.mat("osso_limpo"), 40)


# ==========================================================================
# Arreio
# ==========================================================================
# onde a tira da frente se prende na peça do peito: (x, y) mm na carta do peito, lado esquerdo dele. No 2 ela passa sob a
# barra do triângulo e dobra por cima; no 3 entra sob a chapa; no 4 e no 5 entra na moldura, por um passante de metal
ENGATE = {2: (11.0, 22.5), 3: (15.0, 37.0), 4: (21.0, 21.0), 5: (27.5, 22.0)}


def arreio(n, ctx, t, cantos, zc):
    meia, mat, esp = {1: (19, "couro_gasto", 4.6), 2: (14, "couro_marrom", 3.4), 3: (12, "couro_escuro", 3.3), 4: (14, "aco_escurecido", 4.0),
                      5: (14, "esmalte", 3.6), 6: (8, "osso_negro", 9.0)}[n]
    m = ctx.mat(mat)
    pf = [(-meia, .3, .5), (-meia, esp * .72, 1), (-meia + 1.6, esp, .9), (meia - 1.6, esp, .9), (meia, esp * .72, 1), (meia, .3, .5)]
    pecas, fins = [], []

    def faixa(nome, c):
        L = float(c.a[-1, 0])
        if n in (4, 5):                                    # faixa contínua com friso nas duas bordas (no 5, linha de luz no meio)
            x = np.linspace(0, L, max(7, int(L / 17)))
            pecas.append(V.tira(nome, c, x, [(-meia, .3, .3), (-meia, esp, .3), (meia, esp, .3), (meia, .3, .3)], m, base=False))
            for s in (-1, 1):
                y = s * (meia - 1.8)
                pecas.append(V.tira(f"{nome}_fr{s}", c, x, [(y - 3, .3, .6), (y - 2, esp + 2.2, 1), (y + 2, esp + 2.2, 1), (y + 3, .3, .6)],
                                    ctx.mat("ouro" if n == 4 else "prata"), base=False))
            if len(nome) > 10:                             # passante de metal que prende a tira à moldura (só nas da frente)
                q, w = L - (35 if n == 4 else 27), meia + 2.2
                pecas.append(V.tira(nome + "_pas", c, [q, q + 9], [(-w, .3, 1), (-w, esp + 3.0, 1), (-w + 1.8, esp + 4.6, .8), (w - 1.8, esp + 4.6, .8), (w, esp + 3.0, 1), (w, .3, 1)],
                                    ctx.mat("ouro" if n == 4 else "prata"), base=False))
            if n == 5:
                pecas.append(V.tira(nome + "_luz", c, x, [(-2.6, esp - 1, 0), (-2.2, esp + .9, 0), (2.2, esp + .9, 0), (2.6, esp - 1, 0)], ctx.mat("runa"), base=False))
        elif n == 6:                                       # tendão de osso: nós de vértebra ao longo do fio
            x = np.linspace(0, L, max(8, int(L / 11)))
            r = 4.6 + 3.8 * np.abs(np.sin(x / 34 * math.pi)) ** 6
            i, j = c.ij(x, 0 * x)
            pts, nn = c.mundo(i, j, np.full(len(x), 3.2)), c.normal(i, j)
            pecas.append(C.solido(nome, [C.varrer(pts, np.stack([r * 1.5, r], 1), C.OSSO_CHATO, ref=nn.mean(0), ponta=False)], m, 30))
        else:
            pecas.append(V.tira(nome, c, np.linspace(0, L, max(7, int(L / (14 if n != 2 else 19)))), pf, m, base=False))
            if n == 1:                                     # fivela de bronze: aro e fuso
                b_ = c.recorte(18, 62, -30, 30, .8) if L > 70 else None
                if b_ is not None and meia <= 28:
                    a, b = b_.a - 40, b_.b
                    d = np.abs(caixa2(a, b, 14, 23, 5) + 3.2) - 3.2
                    d = np.minimum(d, np.maximum(np.abs(b) - 2.6, np.abs(a) - 14))
                    pecas.append(C.folha(nome + "_fiv", b_, d, esp - .5, esp + 4.8, ctx.mat("bronze"), 260, boleado=2.0, dentro_ate=2))
            else:
                pecas.append(C.rebites(nome + "_reb", c, [(10, -5), (10, 5)], esp, ctx.mat("rebite" if n == 2 else "latao"), 7))
        return c
    for lado, (_, _, sg) in ARM.LADOS.items():
        p = cantos[lado]["frente"]
        dx, zf = {1: (.024, zc + .018), 2: (.030, zc + .030), 3: (.022, zc + .040), 4: (.034, zc + .026), 5: (.026, zc + .034), 6: (.030, zc + .034)}[n]
        fim = (sg * dx, -.2, zf)
        if n in ENGATE:
            pe = ctx.cache["peito"]
            i, j = pe.ij([sg * ENGATE[n][0]], [ENGATE[n][1]])
            fim = tuple(float(q) for q in pe.mundo(i, j, np.zeros(1))[0])
            fins.append(Vector(fim))
            zf = fim[2]
        m1 = (p[0] * .55 + fim[0] * .45, p[1] * .4 - .2 * .6, p[2] * .45 + zf * .55)
        faixa(f"arreio_{lado}", ARM._carta_faixa(t, [p, m1, fim], meia=max(14, meia + 2)))
    e, d = cantos["Left"]["tras"], cantos["Right"]["tras"]
    zt = 1.352
    for lado, q in (("E", e), ("D", d)):                   # duas metades: somem sob a vértebra-mestra
        faixa(f"arreio_t{lado}", ARM._carta_faixa(t, [q, (q[0] * .55, .06, (q[2] + zt) / 2 - .006), (q[0] * .12, .10, zt)], meia=max(14, meia + 2)))
    pecas = [o for o in pecas if o]
    V.ao_raios(pecas, [t], n=18)
    for o in pecas:                                        # só a aresta da correia gasta, e pouco
        V.atributo(o, "quina", V.ler(o, "quina") * .55)
    pontas = [(P + ld + "Shoulder", Vector(q)) for ld in ARM.LADOS for q in cantos[ld].values()]

    pontas += [(P + "Spine2", q) for q in fins]            # a ponta da frente anda com a peça do peito, que é do Spine2

    def ancora(co):
        return [(nn, float(liso(.070, .015, (co - q).length))) for nn, q in pontas if (co - q).length < .070]
    troca = {P + ld + b: P + ld + "Shoulder" for ld in ARM.LADOS for b in ("Arm", "ForeArm")}
    # junta por material antes de vestir: o skinning inverso é por vértice e custa por objeto
    por_mat = {}
    for x in pecas:
        por_mat.setdefault(x.data.materials[0].name, []).append(x)
    out = [ARM._juntar(v, f"arreio_{i}") for i, v in enumerate(por_mat.values())]
    for x in out:
        V.vestir_na_pose(x, ctx.solta("mozeta"), ctx.arm, troca, ancora)
    return out


# ==========================================================================
# Peça do peito (Spine2) e vértebra-mestra (um ponto da mozeta)
# ==========================================================================
def campo_vertebra2(x, y, W, HH):
    """Vértebra vista de trás (campo 2D, mm): corpo, asas caídas, facetas e a ponta do espinho para baixo."""
    ax = np.abs(x)
    corpo = np.hypot(x / 1.05, y - .02 * HH) - .25 * HH
    asa = np.hypot(np.maximum(ax - .36 * W, 0), y - (.10 * HH - .20 * (ax - .1 * W))) - np.interp(ax, [0, .30 * W, .42 * W], [.13 * HH, .10 * HH, .145 * HH])
    asa = np.maximum(asa, ax - .5 * W)
    fac = np.hypot(ax - .15 * W, y - .33 * HH) - .13 * HH
    fac2 = np.hypot(ax - .13 * W, y + .22 * HH) - .12 * HH
    esp = np.maximum(ax - np.interp(y, [-.5 * HH, -.36 * HH, 0], [.030 * W, .085 * W, .10 * W]), np.maximum(-.5 * HH - y, y))
    f = smin(smin(corpo, asa, 9), fac, 6)
    return smin(smin(f, fac2, 6), esp, 7)


def altura_vertebra(x, y, W, HH, h):
    """Relevo da vértebra (0 a h): crista do espinho, cova dos dois lados, lombo das asas."""
    ax = np.abs(x)
    cr = gauss(ax, .055 * W) * liso(.34 * HH, .1 * HH, y)
    asa = gauss(y - (.10 * HH - .20 * (ax - .1 * W)), .11 * HH) * liso(.04 * W, .16 * W, ax)
    fac = gauss(np.hypot(ax - .15 * W, y - .33 * HH), .11 * HH) + gauss(np.hypot(ax - .13 * W, y + .22 * HH), .10 * HH)
    return h * (.30 + .70 * np.clip(np.maximum(np.maximum(cr, .62 * asa), .60 * fac), 0, 1))


def bico(x, y, W, HH):
    """Bico de pena (campo 2D): ombros largos em cima, ponta embaixo."""
    v = np.clip((HH / 2 - y) / HH, 0, 1)
    meia = W / 2 * np.interp(v, [0, .06, .30, .55, .80, 1], [.62, .66, 1.0, .82, .38, .02])
    return np.maximum((np.abs(x) - meia) * .9, np.abs(y) - HH / 2)


def peca_do_peito(n, ctx, c):
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    o = []
    if n == 1:
        r = np.hypot(a, b)
        o.append(C.folha("argola", c, np.abs(r - 21.5) - 5.5, 1.5 + 0 * a, 12.5 - .16 * (r - 21.5) ** 2 + .5 * V.ruido(a.shape, 9, 4), ctx.mat("bronze"), 620,
                         boleado=3, dentro_ate=None))
        cs = []
        for s in (-1, 1):                                  # o couro abraça a argola
            q = [(s * 30, 26), (s * 21, 18), (s * 13, 11)]
            cs.append(C.varrer(np.array([C.no_carta(c, x, y, h)[0] for (x, y), h in zip([q[0], q[0], q[1], q[2], q[2]], (4, 9, 15.5, 11, 2))]),
                               np.array([[16, 2.4]] * 5), [(1, 1), (-1, 1), (-1, -1), (1, -1)], ref=C.no_carta(c, 0, 0, 0)[1], ponta=False))
        o.append(C.solido("lacos", cs, ctx.mat("couro_gasto"), 40))
    elif n == 2:
        # triângulo vazado, com a barra de martelo, e três tocos de cera
        A = np.array([(-45, -38), (45, -38), (0, 46)], float)
        d = np.full(a.shape, 99., np.float32)
        for i in range(3):
            p, q = A[i], A[(i + 1) % 3]
            u = q - p
            t = np.clip(((a - p[0]) * u[0] + (b - p[1]) * u[1]) / (u @ u), 0, 1)
            d = np.minimum(d, np.hypot(a - p[0] - t * u[0], b - p[1] - t * u[1]) - 6.2)
        o.append(C.folha("castical", c, d, 3.5, 11.5 + .5 * V.ruido(a.shape, 7, 3), ctx.mat("ferro"), 420, boleado=1.6, dentro_ate=4))
        o.append(C.rebites("cast_reb", c, [(-45, -38), (45, -38), (0, 46)], 11.5, ctx.mat("rebite"), 10))
        lc = []                                            # a tira do arreio passa sob a barra, dobra por cima e volta para o rebite
        for s in (-1, 1):
            q = [(20, 3.4), (14, 6.4), (8.2, 12.6), (0, 14.2), (-7.6, 12.4), (-8.6, 3.0)]
            lc.append(C.varrer(np.array([C.no_carta(c, s * (12.6 + .85 * u), 22.5 + .52 * u, h)[0] for u, h in q]), np.array([[10.5, 1.3]] * 6),
                               [(1, 1), (-1, 1), (-1, -1), (1, -1)], ref=C.no_carta(c, 0, 20, 0)[1], ponta=False))
        o.append(C.solido("lacos", lc, ctx.mat("couro_marrom"), 40))
        o.append(C.rebites("lacos_reb", c, [(s * (12.6 + .85 * 15.5), 22.5 + .52 * 15.5) for s in (-1, 1)], 7.0, ctx.mat("rebite"), 8, lados=6))
        ve, pv = [], []
        for x, y, h in ((-24, 6, 15), (0, 46, 20), (24, 6, 15)):
            p, nn = C.no_carta(c, x, y, 11)
            v, bp = C.vela(p + np.array([0, -.002, .004]), h, 15, (0, 0, 1), int(x) + 60, lados=10, afunda=4)
            ve.append(v)
            pv.append(C.pavio(bp, 7, 3))
        o.append(C.solido("tocos", ve, ctx.mat("cera"), 50))
        o.append(C.solido("tocos_pavio", pv, ctx.mat("pavio")))
        ce = np.minimum(np.hypot(a + 26, np.maximum(np.abs(b + 6) - 9, 0)) - 4.5, np.hypot(a - 22, np.maximum(np.abs(b + 2) - 7, 0)) - 4)
        o.append(C.folha("cast_cera", c, ce, 9, 14.0, ctx.mat("cera"), 150, boleado=3, dentro_ate=2))
    elif n == 3:
        o += pena_bico(ctx, "bico_peito", c, a, b, 64, 104, 4.0, 11)
    elif n == 4:
        q = C.quatro_lobos(a, b, 46)
        o.append(C.folha("medalhao", c, np.maximum(q, -(q + 11)), 2.5, 13.5 + 2.2 * gauss(q + 5.5, 2.2), ctx.mat("ouro"), 720, boleado=1.6, dentro_ate=5))
        o.append(C.folha("med_fundo", c, q + 9, 2.5, 4.5, ctx.mat("fundo_janela"), 130, dentro_ate=2))
        o.append(osso_da_mao(ctx, "med_osso", c, 0, 0, 50, 4.5, .5))
    elif n == 5:
        o += lanterna(ctx, "lant_peito", c, a, b, 86, 106, 48, 76)
    elif n == 6:
        o += esterno(ctx, c, a, b)
    return [x for x in o if x]


def pena_bico(ctx, nome, c, a, b, W, HH, h0, alto):
    d = bico(a, b, W, HH)
    v = (HH / 2 - b) / HH
    furo = np.hypot(a, b - HH * .02) - 5.5
    fenda = np.where(b < HH * .02, np.abs(a) - 1.1, 9)
    u = a / (W / 2)
    top = h0 + 3.6 + alto * np.clip(1 - u ** 2, 0, 1) * np.interp(v, [0, .3, 1], [1, .9, .35])
    o = [C.folha(nome, c, smax(d, -np.minimum(furo, fenda), .4), h0, top, ctx.mat("aco"), 620, boleado=.7, dentro_ate=9)]
    gola = np.maximum(d - 1.5, np.abs(b - HH * .40) - HH * .065)
    o.append(C.folha(nome + "_gola", c, gola, h0, top + 2.6, ctx.mat("latao"), 220, boleado=1.4, dentro_ate=4))
    if nome == "bico_peito":                               # os 2 rebites que prendem as tiras do arreio sob a chapa
        o.append(C.rebites(nome + "_reb", c, [(-15, HH * .40), (15, HH * .40)], top + 2.6, ctx.mat("latao"), 7, lados=6))
    o.append(C.folha(nome + "_furo", c, np.abs(furo - 1.2) - 1.5, top - 1, top + 1.5, ctx.mat("latao"), 160, boleado=.8, dentro_ate=2))
    return o


def lanterna(ctx, nome, c, a, b, W, HH, cw, ch):
    og = C.ogiva(a, b, W / 2, -HH / 2, HH / 2)
    og2 = np.maximum(og + 9.5, -9.)
    o = [C.folha(nome, c, np.maximum(og, -(og + 9.5)), 2.5, 13.0 + 2.6 * gauss(og + 4.5, 2.4), ctx.mat("prata"), 420, boleado=1.4, dentro_ate=5),
         C.folha(nome + "_campo", c, og2, 2.5, 4.4, ctx.mat("esmalte"), 130, dentro_ate=2)]
    x, y = np.abs(a), b + HH * .02
    v = np.clip((y + ch / 2) / ch, 0, 1)
    meia = cw / 2 * np.interp(v, [0, .10, .52, 1], [.62, .80, 1.0, .03])
    d = np.maximum((x - meia) * .9, np.abs(y) - ch / 2)
    faces = np.maximum(0, 1 - x / np.maximum(meia, 1))                      # três facetas ao longo
    top = 6 + 13 * np.minimum(faces * 1.9, 1) * np.interp(v, [0, .1, .6, 1], [.7, 1, 1, .25])
    o.append(C.folha(nome + "_cristal", c, d, 4, top, ctx.mat("cristal"), 160, boleado=.3, dentro_ate=2, vivo=18))
    ch_ = np.maximum(np.hypot(a / .42, (b + ch * .10) / 1.25) - 11, -99)
    o.append(C.folha(nome + "_chama", c, ch_, top - 1, top + .8, ctx.mat("chama"), 60, boleado=.4, dentro_ate=2))
    return o


def esterno(ctx, c, a, b):
    """Nível 6: esterno partido ao meio com o núcleo aceso no fundo e 3 pares de costelas que se erguem do pano."""
    z0, z1 = -105, 54
    v = np.clip((b - z0) / (z1 - z0), 0, 1)
    meia = np.interp(v, [0, .10, .30, .55, .80, .93, 1], [3, 13, 24, 25, 34, 44, 30])
    d = np.maximum((np.abs(a) - meia) * .9, np.maximum(z0 - b, b - z1))
    zz = 4.0 * np.sin(b / 7.5) + 2.4 * np.sin(b / 3.3 + 1)
    fen = np.abs(a - zz) - np.interp(b, [-72, -52, -10, 26, 36], [0, 9, 14.5, 9, 0])
    fen = np.where((b > -74) & (b < 38), fen, 9)
    ent = 3.0 * liso(5, 0, np.abs(((b + 200) % 26) - 13) - 0) * liso(8, 20, np.abs(a))
    top = 5 + 12 * np.sqrt(np.clip(1 - (a / 52) ** 2, 0, 1)) - ent + 3.0 * liso(7, 0, fen) - 2.5 * liso(.86, 1, v)
    o = [C.folha("esterno", c, smax(d, -fen, .5), 1.0, top, ctx.mat("metal_preto"), 700, boleado=1.0, dentro_ate=20)]
    o.append(C.folha("nucleo", c, np.maximum(fen - 2, d + 3), 2.0, 7.5, ctx.mat("nucleo"), 200, boleado=.6, dentro_ate=2))
    ossos, luz = [], []
    for z, xm, hp in ((1.350, 84, 20), (1.306, 104, 26), (1.262, 92, 28)):
        y = z * 1000 - 1325
        for s in (-1, 1):
            u = np.linspace(0, 1, 9)
            x = 16 + (xm - 16) * u                                   # sai do esterno para cima, faz a curva e desce ao pano
            yy = y + 34 * np.sin(u * math.pi * .62) - 46 * u ** 2.6
            hh = 7 + hp * np.sin(u * math.pi) ** .8
            p = np.array([C.no_carta(c, s * i, j, k)[0] for i, j, k in zip(x, yy, hh)])
            nn = C.no_carta(c, s * 60, y, 0)[1]
            r = np.interp(u, [0, .12, .5, .8, 1], [12.5, 11, 9.5, 6.5, .8])
            ossos.append(C.varrer(p, np.stack([r, r * .62], 1), C.OSSO_CHATO, ref=nn))
            luz.append(C.varrer(p[:-1] - nn * r[:-1, None] * .62e-3, np.stack([r * .50, r * .28], 1)[:-1], C.LOSANGO, ref=nn))
    o.append(C.solido("costelas_peito", ossos, ctx.mat("osso_negro"), 30))
    o.append(C.solido("costelas_luz", luz, ctx.mat("luz")))
    return o


def vertebra_mestra(n, ctx, c):
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    W, HH = 100., 84.
    o = []
    if n in (1, 2, 6):
        d = campo_vertebra2(a, b, W, HH)
        h = {1: 15, 2: 14, 6: 17}[n]
        top = 3 + altura_vertebra(a, b, W, HH, h)
        m = {1: "osso_cru", 2: "ferro", 6: "osso_negro"}[n]
        if n == 6:
            tr = C.rachaduras(c, C.raio_quebrado((-34, 14), (30, -8), 5, passo=12, ramos=2, comp_ramo=(10, 18)) + C.raio_quebrado((4, 30), (-3, -30), 8, passo=12, ramos=0))
            top = top - 4 * liso(3, .2, tr)
        o.append(C.folha("mestra", c, d, 1.0, top, ctx.mat(m), 520, boleado=2.6, dentro_ate=8))
        if n == 1:
            cs = []
            for s in (-1, 1):
                for dx in (0, 7):
                    q = [(s * (30 + dx), 34, 1), (s * (27 + dx), 21, 13), (s * (25 + dx), 8, 17), (s * (24 + dx), -8, 12), (s * (25 + dx), -20, 1)]
                    cs.append(C.corda([C.no_carta(c, *x)[0] for x in q], 6.5))
            cs.append(C.corda([C.no_carta(c, *x)[0] for x in ((-30, 14, 15), (-12, 5, 18), (0, 1, 21), (12, 5, 18), (30, 14, 15))], 6.5))
            o.append(C.cordas("mestra_corda", cs, ctx.mat("corda")))
        if n == 2:
            o.append(C.rebites("mestra_reb", c, [(-41, 8), (41, 8), (-14, 27), (14, 27)], top, ctx.mat("rebite"), 9))
            p, nn = C.no_carta(c, 0, 8, 10)
            v, bp = C.vela(p, 20, 30, nn * .25 + np.array([0, 0, 1]), 12, lados=12, afunda=10)
            o += [C.solido("mestra_vela", [v], ctx.mat("cera"), 50), C.solido("mestra_pavio", [C.pavio(bp, 8, 4)], ctx.mat("pavio"))]
            ce = np.full(a.shape, 99., np.float32)
            for x, y1, r in ((-15, -14, 6), (-3, -34, 8), (11, -22, 6), (20, -2, 5)):
                ce = smin(ce, (np.hypot(a - x, np.maximum(np.abs(b - (y1 + 10) / 2) - (10 - y1) / 2, 0)) - r).astype(np.float32), 6)
            o.append(C.folha("mestra_cera", c, ce, top - 2, top + 3.4, ctx.mat("cera"), 320, boleado=2.4, dentro_ate=2))
        if n == 6:
            o.append(C.folha("mestra_luz", c, np.maximum(tr, d + 2), 2, top + 1.5, ctx.mat("luz"), 260, boleado=.4, dentro_ate=2))
            p, nn = C.no_carta(c, 0, 4, 14)
            ps = [C.espinho(p, nn + np.array([0, 0, -.55]), 30, 22, (0, 0, -1), .35)]
            for s in (-1, 1):
                p, nn = C.no_carta(c, s * 42, 10, 8)
                ps.append(C.espinho(p, nn * .8 + np.array([s * -1 * np.sign(c.S[-1, 0, 0] - c.S[0, 0, 0]) * -.9, 0, .1]), 22, 15, (0, 0, -1), .3))
            o.append(C.solido("mestra_esp", ps, ctx.mat("osso_negro"), 28))
    elif n == 3:
        o += pena_bico(ctx, "bico_costas", c, a, b, 96, 84, 2.5, 10)
    elif n == 4:
        q = C.quatro_lobos(a, b, 44)
        o.append(C.folha("mestra", c, np.maximum(q, -(q + 11)), 1, 12.5 + 2.2 * gauss(q + 5.5, 2.2), ctx.mat("ouro"), 720, boleado=1.6, dentro_ate=5))
        o.append(C.folha("mestra_fundo", c, q + 9, 1, 3.2, ctx.mat("fundo_janela"), 130, dentro_ate=2))
        o.append(osso_da_mao(ctx, "mestra_osso", c, 0, 0, 48, 3.2, -.5))
    elif n == 5:
        o += lanterna(ctx, "lant_costas", c, a, b, 92, 84, 40, 64)
    return [x for x in o if x]


# ==========================================================================
# Coluna com trilho (descanso)
# ==========================================================================
def lugares_da_coluna(z0=1.2141, z1=0.71):
    import props as PR
    pas = [(PR.PASSO_COLUNA[x] + PR.PASSO_COLUNA[y]) / 2 for x, y in zip(PR.COLUNA, PR.COLUNA[1:])]
    k = (z0 - z1) / sum(pas)
    z = [z0]
    for p in pas:
        z.append(z[-1] - p * k)
    return np.array(z)


OSSO = {1: "osso_cru", 2: "osso", 3: "osso_polido", 4: "osso_limpo", 5: "osso_prateado", 6: "osso_negro"}


TRIS_OSSO = {"cervical": 220, "toracica": 280, "lombar": 270, "sacro": 170}


def _pesos_da(ob, fonte):
    """Pesos de `fonte` (a coluna do modelo) pelos 3 vértices mais perto na altura do pano."""
    from scipy.spatial import cKDTree
    xz = lambda o: np.array([(v.co.x * .3, v.co.z) for v in o.data.vertices])             # noqa: E731  (a dobra corre em z)
    d, k = cKDTree(xz(fonte)).query(xz(ob), k=3)
    nomes = {g.index: g.name for g in fonte.vertex_groups}
    fv = [{nomes[g.group]: g.weight for g in v.groups} for v in fonte.data.vertices]
    ob.vertex_groups.clear()
    for i in range(len(d)):
        w = {}
        for x, j in zip(1 / (d[i] + 1e-4), k[i]):
            for q, y in fv[j].items():
                w[q] = w.get(q, 0) + x * y
        w = dict(sorted(w.items(), key=lambda q: -q[1])[:4])
        t = sum(w.values())
        for q, y in w.items():
            (ob.vertex_groups.get(q) or ob.vertex_groups.new(name=q)).add([i], y / t, "REPLACE")


def coluna(n, ctx):
    """Os ossos de hoje, na cor do nível, e o trilho: uma placa rígida por vértebra."""
    zs = lugares_da_coluna()
    pano = ctx.solta("escapulario_costas")
    t = V.arvore(pano)
    c = C.carta_plana(t, (0, .10, .92), (-1, 0, 0), (0, 0, 1), (-72, 72), (-345, 312), dentro=.30, alcance=.62, alisa=1.2, passo=1.35)
    a, b = c.a.astype(np.float32), c.b.astype(np.float32)
    out = []
    # ---- ossos
    import props as PR
    velha = ctx.solta("escapulario_coluna")
    info, _ = PR.coluna({"osso": ctx.mat(OSSO[n]), "tinta_preta": ctx.mat(OSSO[n])}, t, zs[0], zs[-1], zs[-1] - .076, tris=TRIS_OSSO, costura=False)
    o = ARM._juntar([x for q in info for x in q["objs"]], "coluna_ossos")
    for lay in list(o.data.uv_layers):
        o.data.uv_layers.remove(lay)
    _pesos_da(o, velha)
    out.append(o)
    # ---- trilho
    lim = np.r_[zs[0] + (zs[0] - zs[1]) / 2 - .004, (zs[:-1] + zs[1:]) / 2, zs[-1] - (zs[-2] - zs[-1]) / 2]
    placas = []                                            # (índice, objetos)
    r = np.random.default_rng(3)
    for i, z in enumerate(zs):
        b0, b1 = (lim[i + 1] - .92) * 1000 + 1, (lim[i] - .92) * 1000 - 1
        placas.append((z, _trecho(n, ctx, c, a, b, i, b0, b1, (z - .92) * 1000, r)))
    placas.append((.650, _sacro(n, ctx, c, a, b)))
    objs = [x for _, v in placas for x in v if x]
    V.ao_raios(objs + [o], [t], n=14)
    C.H._skin(o, ctx.arm)
    for z, v in placas:
        v = [x for x in v if x]
        if v:
            i, j = c.ij([0], [(z - .92) * 1000])
            C.prender_ponto(v, ctx.arm, C.pesos_do_ponto(pano, c.mundo(i, j, np.zeros(1))[0]), posado=False)
    return out + objs


def _janela_de(c, b0, b1, folga=8):
    """Recorte da carta em volta de um trecho (campos pequenos = rápido)."""
    j0, j1 = np.searchsorted(c.b[0], [b0 - folga, b1 + folga])
    k = V.Carta.__new__(V.Carta)
    k.S, k.N, k.a, k.b, k.passo, k._kd = c.S[:, j0:j1], c.N[:, j0:j1], c.a[:, j0:j1], c.b[:, j0:j1], c.passo, None
    return k


def _trecho(n, ctx, c, a, b, i, b0, b1, bz, r):
    k = _janela_de(c, b0 - 26, b1 + 8)
    a, b = k.a.astype(np.float32), k.b.astype(np.float32)
    m, h = (b0 + b1) / 2, (b1 - b0) / 2
    o = []
    if n == 1:                                             # retalho torto, costurado no de baixo
        g = r.uniform(-.09, .09)
        w = 35 + r.uniform(-3.5, 2.5)
        d = caixa2(a + r.uniform(-2, 2) + (b - m) * g, b - m - a * g * .6, w, h + 2.2, 3) + .9 * np.sin(a / 5 + i) * liso(3, 0, np.abs(np.abs(b - m) - h - 2))
        o.append(C.folha(f"trilho{i}", k, d, .4, 3.2 + .7 * (i % 2) + .5 * V.ruido(a.shape, 9, i), ctx.mat("couro_gasto"), 56, boleado=1.6, dentro_ate=2))
        if i % 2 == 0:
            o.append(C.cordas(f"trilho_corda{i}", C.ponto_x(k, -26 if i % 4 else 26, b0, 13, 13, 3.6, 4.4), ctx.mat("corda")))
    elif n == 2:
        d = caixa2(a, b - m, 35, h, 2.5)
        top = 3.4 + 1.4 * liso(5, 2, -d) + .35 * V.ruido(a.shape, 6, i)
        o.append(C.folha(f"trilho{i}", k, d, .4, top, ctx.mat("ferro"), 56, boleado=.8, dentro_ate=2))
        o.append(C.rebites(f"trilho_reb{i}", k, [(-28, m), (28, m)], 3.6, ctx.mat("rebite"), 9, lados=5))
        ce = np.maximum(np.abs(a - 15 - 2.5 * np.sin(b / 13)) - 3.8 - 1.4 * np.sin(b / 9 + 1), np.abs(b - m) - h)
        if i % 3 != 2:
            o.append(C.folha(f"trilho_cera{i}", k, ce, 3, 6.6, ctx.mat("cera"), 36, boleado=2, dentro_ate=1))
    elif n == 3:                                           # espinha de peixe: um par de penas curtas
        for s in (-1, 1):
            g = math.radians(35)
            x = s * a - 4
            y = b - (bz + 7)
            u, v = x * math.cos(g) - y * math.sin(g), x * math.sin(g) + y * math.cos(g)
            t_ = np.clip(u / 48, 0, 1)
            meia = 9.5 * np.interp(t_, [0, .12, .55, .85, 1], [.35, .8, 1, .62, .02])
            d = np.maximum((np.abs(v) - meia) * .92, np.maximum(-u, u - 48))
            d = smax(d, -np.where(u > 30, np.abs(v) - .6, 9), .3)
            o.append(C.folha(f"pena{i}{s}", k, d, 1.2 + 3.0 * t_, 3.0 + 3.4 * t_ + 1.6 * gauss(v, 1.7) + 1.2 * (1 - np.abs(v) / 10), ctx.mat("aco"), 60,
                             boleado=.4, dentro_ate=4))
    elif n == 4:
        d = caixa2(a, b - m, 35, h, 2)
        o.append(C.folha(f"trilho{i}", k, d, .4, 3.4, ctx.mat("aco_escurecido"), 40, boleado=.8, dentro_ate=2))
        o.append(C.folha(f"trilho_friso{i}", k, np.maximum(d - .4, 9 - (35 - np.abs(a)) - 0 if False else np.abs(np.abs(a) - 30.5) - 4.5), 2.4, 5.8,
                         ctx.mat("ouro"), 44, boleado=1.3, dentro_ate=2))
    elif n == 5:
        d = caixa2(a, b - m, 35, h, 2)
        o.append(C.folha(f"trilho{i}", k, d, .4, 3.2, ctx.mat("esmalte"), 40, boleado=.8, dentro_ate=2))
        o.append(C.folha(f"trilho_friso{i}", k, np.maximum(d - .4, np.abs(np.abs(a) - 31.5) - 3.5), 2.4, 5.4, ctx.mat("prata"), 70, boleado=1.3, dentro_ate=2))
        o.append(C.folha(f"medula{i}", k, np.maximum(np.abs(a) - 8, np.abs(b - m) - h - 1), 2.8, 4.2, ctx.mat("runa"), 20, dentro_ate=1))
        let = np.maximum(np.maximum(np.minimum(np.abs(np.abs(a) - 19) - 1.7, np.abs(b - m - (4 if i % 2 else -4)) - 1.6), np.abs(b - m) - h + 6), np.abs(np.abs(a) - 19) - 6)
        o.append(C.folha(f"letra{i}", k, let, 2.8, 4.2, ctx.mat("runa"), 36, dentro_ate=1))
    elif n == 6:
        o.append(C.folha(f"medula{i}", k, np.maximum(np.abs(a - 1.5 * np.sin(b / 5)) - 15 - 2.5 * np.sin(b / 7 + i), np.abs(b - m) - h - 1), .3, 2.2,
                         ctx.mat("luz"), 36, dentro_ate=1))
        pp = 130 - 46 * i / 13
        if b0 + 920 < 960:
            pp = min(pp, 100)
        ps = []
        for s in (-1, 1):
            u = np.linspace(0, 1, 5)
            x = 9 + (pp / 2 - 9) * np.sin(u * math.pi / 2)
            y = bz + 5 + 5 * np.sin(u * math.pi) - 25 * u ** 2.0
            if i == 0:
                y = y - 4
            hh = 7 + 9 * np.sin(u * math.pi * .62) + 4 * u
            rr = np.interp(u, [0, .2, .6, .8, 1], [7.6, 7.2, 6.8, 5.0, .6])
            p = np.array([C.no_carta(c, s * q, w, z)[0] for q, w, z in zip(x, y, hh)])
            ps.append(C.varrer(p, np.stack([rr, rr * .72], 1), C.OSSO_CHATO, ref=C.no_carta(c, 0, bz, 0)[1]))
        o.append(C.solido(f"costela{i}", ps, ctx.mat("osso_negro"), 30))
        if i % 2 == 0:
            p, nn = C.no_carta(c, 0, bz - 2, 15)
            o.append(C.solido(f"esp_col{i}", [C.espinho(p, nn * .8 + np.array([0, 0, -.8]), 24 - .5 * i, 13, (0, 0, -1), .3)], ctx.mat("osso_negro"), 28))
    return o


def _sacro(n, ctx, c, a, b):
    """Contorno de 8 em volta do triângulo do sacro, no material do trilho."""
    k = _janela_de(c, -345, -215)
    a, b = k.a.astype(np.float32), k.b.astype(np.float32)
    y = b + 270
    w = np.interp(y, [-62, 34, 44], [0, 48, 44])
    d = np.maximum((np.abs(a) - w + 0) * .86, y - 40)
    d = np.maximum(d, -62 - y)
    m = {1: "couro_gasto", 2: "ferro", 3: "aco", 4: "ouro", 5: "prata", 6: "metal_preto"}[n]
    o = [C.folha("sacro_aro", k, d - 7, .4, 3.6 + 1.6 * liso(6, 2, np.abs(d - 3.5)), ctx.mat(m), 120, boleado=1.2 if n != 1 else 1.8, dentro_ate=2)]
    if n in (5, 6):
        o.append(C.folha("sacro_luz", k, np.abs(d + 1) - 2.2, 3.4, 5.4, ctx.mat("runa" if n == 5 else "luz"), 120, dentro_ate=1))
    return o


# ==========================================================================
def _juntar_por_material(obs, nome):
    g = {}
    for o in obs:
        g.setdefault(o.data.materials[0].name, []).append(o)
    return [ARM._juntar(v, f"{nome}_{i}") for i, v in enumerate(g.values())]


def modelar(n, ctx):
    arm = ctx.arm
    ctx.posar(ARM.POSE_COSTURA)
    ARM.REF_BRACO.update({ld: tuple(ARM._dir_braco(arm, ld)) for ld in ARM.LADOS})
    t_pano = ctx.arvore("mozeta", "capuz")
    t_res = ctx.arvore("habito_tronco", "corpo")
    if "ombro" not in ctx.cache:
        cartas, cantos = {}, {}
        for ld, (_, _, sg) in ARM.LADOS.items():
            c = ARM.carta_ombro(t_pano, t_res, np.array(arm.pose.bones[P + ld + "Arm"].head), sg)
            # metade da resolução na volta: 1 célula ~ 1,3 mm
            k = V.Carta(c.S[::1], c.a, c.b, fora=np.array(arm.pose.bones[P + ld + "Arm"].head) + [0, 0, -.06])
            i, j = k.ij([70, -76], [24, 26])
            q = k.mundo(i, j, np.array([4.0, 4.0]))
            cantos[ld] = {m: tuple(float(y) for y in x) for m, x in zip(("frente", "tras"), q)}
            cartas[ld] = k
        t_m = V.arvore(ctx.solta("mozeta"), ctx.solta("capuz"), filtro_face=lambda me, f: f.center.z < 1.46)
        ctx.cache["ombro"] = cartas, cantos, t_m
        ctx.cache["peito"] = C.carta_plana(t_m, (0, -.20, 1.325), (1, 0, 0), (0, 0, 1), (-125, 125), (-112, 62), dentro=.17, alcance=.40, alisa=3.2)
        ctx.cache["costas"] = C.carta_plana(t_m, (0, .09, 1.323), (-1, 0, 0), (0, 0, 1), (-62, 62), (-56, 56), dentro=.12, alcance=.34, alisa=3.0, passo=1.1)
    cartas, cantos, t_m = ctx.cache["ombro"]
    out = []
    # ---- ombreiras
    for ld in ARM.LADOS:
        pl = ombreira(n, ctx, cartas[ld], ld)
        todos = [o for _, v in pl for o in v]
        V.ao_raios(todos, [t_pano], n=18)
        for k, v in pl:
            g = _juntar_por_material(v, f"omb_{ld}_{k}")
            for o in g:
                ARM._prender_telha(o, arm, ld, k)
            out += g
    # ---- arreio, peito e costas
    out += arreio(n, ctx, t_m, cantos, 1.325)
    pe = peca_do_peito(n, ctx, ctx.cache["peito"])
    V.ao_raios(pe, [t_m], n=20)
    out += C.prender_na_pose(_juntar_por_material(pe, "peca_peito"), arm, P + "Spine2")
    cc = ctx.cache["costas"]
    me = vertebra_mestra(n, ctx, cc)
    V.ao_raios(me, [t_m], n=20)
    i, j = cc.ij([0], [0])
    w = C.pesos_do_ponto(ctx.solta("mozeta"), cc.mundo(i, j, np.zeros(1))[0])
    out += C.prender_ponto(_juntar_por_material(me, "mestra"), arm, w)
    ctx.posar()
    out += coluna(n, ctx)
    return out

