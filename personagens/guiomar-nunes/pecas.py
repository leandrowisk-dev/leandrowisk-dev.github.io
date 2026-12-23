"""As peças da Guiomar, de dentro para fora: chama os módulos comuns com as medidas dela."""
import numpy as np

import props as PR
from comum import acabamento as AC, avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, panos as N_, rosto as RO, roupa as R, saia_perna as SP
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
ZC, CY = .985, -.034                         # cinto, eixo do tronco
Z_BARRA, Z_ATRAS = .012, .010                # a barra pousa no chão
Z1, Z2 = .760, .440                          # pivôs dos ossos da saia
RAIO_CABO, RAIO_PEGA = .0140, .0140          # cutelo (32 x 24) e pega da tampa (Ø 28)
X_OM = .234                                  # casca do ombro
X_ROLO, ALT_ROLO = .374, .055                # fim do rolo escuro, acima do cotovelo (x 390)
X_CAMISA = .540                              # fim da manga clara, 60 antes do punho (x 600)
CHAVES = (-.050, -.2715, .975)               # alto da argola (pivô de sec_chaves): 15 à frente do pano. O design estimava y -225; a barriga dela chega a -241
VEU = np.array([0, .105, 1.400])             # pivô da queda
Z_VEU = 1.060
Z_OLHO, Z_BOCA, X_OLHO = 1.4825, 1.4195, .0300

# Os alvos do design davam corpo de homem velho. Aqui: cheia, em pera, com busto baixo, barriga e quadril; rosto cheio que começa a cair,
# queixo estreito com papada. Chave repetida vale sobre a do design
ALVOS = {"torso/measure-shoulder-dist-decr": .40, "torso/measure-bust-circ-incr": .55, "torso/measure-waist-circ-incr": 1., "torso/measure-hips-circ-incr": .60, "hip/hip-scale-horiz-incr": .65, "buttocks/buttocks-volume-incr": .50,
         "stomach/stomach-pregnant-incr": .20, "neck/neck-scale-horiz-incr": 0., "neck/neck-double-incr": .70, "chin/chin-prominent-incr": .10, "chin/chin-width-decr": .75, "chin/chin-bones-decr": .40,
         "head/head-fat-incr": .25, "head/head-age-incr": .80, "head/head-oval": .50, "mouth/mouth-upperlip-volume-decr": .10, "mouth/mouth-lowerlip-volume-decr": 0., "mouth/mouth-lowerlip-volume-incr": .20, "mouth/mouth-scale-horiz-decr": .20,
         "nose/nose-scale-horiz-incr": .15, "nose/nose-scale-vert-decr": .20, "cheek/l-cheek-volume-incr": .60, "cheek/r-cheek-volume-incr": .55,
         **{k.format(s): v for s in "lr" for k, v in {"cheek/{}-cheek-trans-down": .40, "cheek/{}-cheek-bones-incr": .40, "eyes/{}-eye-scale-decr": 0., "eyes/{}-eye-scale-incr": .20}.items()}}
MACROS = {"cupsize": .90, "firmness": .25}

NOMES = ["sec_arma", "sec_tampa", "sec_veu", "sec_chaves"] + SP.NOMES
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_tampa": {"LeftHand": 1}, "sec_veu": {"Neck": 1}, "sec_chaves": {"Hips": 1}, **SP.VOLTA}


def ossos(c):
    d, e = palma(c, "Right", RAIO_CABO), palma(c, "Left", RAIO_PEGA)
    L = [("sec_arma", "RightHand", d, d + [0, 0, .10], (0, -1, 0)), ("sec_tampa", "LeftHand", e, e + [0, .10, 0], (0, 0, 1)),
         ("sec_veu", "Neck", VEU, (0, .200, Z_VEU), None), ("sec_chaves", "Hips", CHAVES, (CHAVES[0], CHAVES[1], .76), None)]
    return L + SP.ossos(.115, .190, (-.235, -.295, -.370), (.175, .250, .335), Z1, Z2, Z_BARRA)


def cores(p, k):
    d = p[k]
    b = lin(d["base"])
    g = lambda n, r: lin(d[n]) if n in d else r  # noqa: E731
    return dict(base=b, vale=g("vale", b * .45), crista=g("crista", b * 1.2), avesso=g("avesso", b * .35))


def pesos_saia(c, V):
    return SP.pesos(c, V, CY, Z1, Z2, .180, .200)


# ==========================================================================
# Cabeça
# ==========================================================================
def borda_veu(V):
    """Reta na testa, 30 acima da sobrancelha; passa por trás das orelhas e desce à nuca."""
    return np.interp(V[:, 1], [-.165, -.128, -.103, -.080, -.060, -.045, -.034, -.020, 0., .030], [1.5420, 1.5400, 1.5300, 1.5160, 1.5030, 1.4960, 1.4820, 1.4550, 1.4260, 1.4080])


def borda_cabelo(V):
    """> 0 onde há cabelo: 18 à mostra, repartido ao meio, alisado para trás da orelha."""
    x, y = V[:, 0], V[:, 1]
    z = np.interp(y, [-.165, -.128, -.110, -.097, -.086, -.077, -.066, -.052, -.038, -.020, 0., .025], [1.5260, 1.5230, 1.5030, 1.4840, 1.4680, 1.4620, 1.4720, 1.4830, 1.4700, 1.4300, 1.4100, 1.4020])
    fr = liso(-.095, -.125, y)
    return V[:, 2] - z - (.010 * np.exp(-(x / .012) ** 2) - .010 * liso(.012, .050, abs(x))) * fr + .0012 * np.sin(x * 150 + .6) * fr


def gola_de(c):
    return CP.Gola(c, 1.296, 1.350, .016, .0040, .0016, -.034, colunas=22, lado=.012)


def sob_o_veu(V):
    """O couro cabeludo coberto entra 7: na malha reduzida ele furava o pano."""
    a = V[:, 2] - borda_veu(V)
    k = .007 * liso(.006, .022, a) * (V[:, 2] > 1.40)
    k = np.maximum(k, .0040 * liso(.003, .010, borda_cabelo(V)) * liso(-.070, -.095, V[:, 1]) * (V[:, 2] > 1.47))
    return V - unit(V - np.array([0, -.054, 1.472])) * k[:, None]


def pele(c, leve, gola):
    p = c.paleta["pele"]
    base, vale, mao, mancha, cl = (lin(p[k]) for k in ("base", "vale", "mao", "mancha", "crista"))
    cab, _ = C.cabeca(c, 760 if leve else 2380, 1.225, ajuste=lambda V: sob_o_veu(gola.recuar(V)), esconder=lambda V: liso(.010, .03, V[:, 2] - borda_veu(V)), orelha=.30 if leve else .50)
    alto = cab.V[:, 2] - borda_veu(cab.V)
    cab = cab.filtra(~(alto[np.maximum(cab.F, 0)] > .016).all(1))
    ce = cab.centros()
    fundo = gola.labio_z(ce) - gola.fundo - .012             # abaixo do fundo da gola não há pele: a roupa cobre
    gola.decote(ce)
    por_fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > fundo) & (abs(ce[:, 0]) < .115) & ~(por_fora & (ce[:, 2] < gola.labio_z(ce) + .010)))
    zb = Z_BOCA
    if leve:
        for ct in M.contornos(cab):
            q = cab.V[ct]
            if len(ct) > 5 and abs(q[:, 2].mean() - zb) < .008 and np.ptp(q[:, 0]) > .02:
                cab.V[ct, 2] = zb + (q[:, 2] - zb) * .30
        M.tampar(cab, .13, .06, base, lambda q: abs(q[:, 2].mean() - zb) > .008 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    labio = lin("#A0605A")
    cab.tinta = AC.mulher(RO.pintar(base, M.mistura(base[None], mao[None], np.array([.40]))[0], vale, z_olho=Z_OLHO, z_boca=zb, z_queixo=1.385, x_olho=X_OLHO, velho=.72, semente=8, x_boca=.0225), labio, zb, .0230, mao, Z_OLHO, X_OLHO, .80, .50)
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#A99D90", "iris": c.paleta["olhos"]["base"], "pupila": "#0E0A08"})
    out["olho_E"], out["olho_D"] = (AC.olho_ao_canto(out[k]) for k in ("olho_E", "olho_D"))
    m, _ = C.mao_antebraco(c, "Left", 200 if leve else 920, .500)
    m.cor[:] = base
    nos = [c.junta[f"LeftHand{d}{i}"] for d in ("Index", "Middle", "Ring", "Pinky") for i in (1, 2, 3)]
    zc = c.junta["LeftHand"][2]
    ru = M.Ruido(17, .011, 2)

    def velha(P, cor):
        """Mão de caneca e barril: mais corada que o rosto, manchas de idade no dorso."""
        n_ = len(P)
        cor = M.mistura(np.tile(base, (n_, 1)), np.tile(mao, (n_, 1)), .25 + .65 * liso(.54, .64, P[:, 0]))
        n = sum(np.exp(-(np.linalg.norm(P - q, axis=1) / .0095) ** 2) for q in nos)
        cor = M.mistura(cor, np.tile(vale, (n_, 1)), .40 * np.clip(n, 0, 1) * liso(zc - .012, zc + .004, P[:, 2]))
        return M.mistura(cor, np.tile(mancha, (n_, 1)), .65 * liso(.45, .62, ru(P)) * liso(zc - .004, zc + .008, P[:, 2]))
    m.tinta = velha
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    return out


def pelos(c, leve):
    """Dois bandós grisalhos: da risca do meio para trás da orelha."""
    p = c.paleta["cabelo"]
    b, pt, ra = lin(p["base"]), lin(p["ponta"]), lin(p["raiz"])
    a = sob_o_veu(c.alta.V)
    campo = lambda V: np.minimum(borda_cabelo(V), borda_veu(V) + (.013 if leve else .024) - V[:, 2])  # noqa: E731
    risca = lambda V: np.exp(-((V[:, 0] - .002) / .0035) ** 2) * liso(-.09, -.12, V[:, 1])  # noqa: E731
    cal, alta = K.calota(c, campo, lambda V: .0090 + .0060 * liso(.030, .060, abs(V[:, 0])) * liso(-.045, -.07, V[:, 1]) - .0060 * risca(V), "cabelo", b, 90 if leve else 340, telha=(.014, .11, .5, .0022, 6), voltas=2, alisar=2, sombra=.40, V=a)
    ru = M.Ruido(5, .010, 2)

    def tinta(P, cor):
        """Fios que nascem na risca e correm para trás: um em três é escuro."""
        x, y, z = P.T
        u = z + .55 * abs(x) * (abs(x) < .07) - .35 * (y + .10)
        f = np.sin(u / .0019 * 2 * np.pi + 1.4 * ru(P))
        cor = M.mistura(np.tile(b, (len(P), 1)), np.tile(ra, (len(P), 1)), .60 * (.5 - .5 * f) ** 2)
        cor = M.mistura(cor, np.tile(pt, (len(P), 1)), .6 * (np.sin(u / .0113 * 2 * np.pi + ru(P * 2)) > .35))
        return cor * (1 - .55 * risca(P))[:, None], .0006 * f
    cal.tinta = tinta
    so = K.sobrancelhas(c.parte("cabeca"), .0145, .0490, lambda u: 1.5040 + .0090 * np.sin(np.pi * (.12 + .68 * u)) - .0070 * u, .0044, (.0010, .0), b * .80, 4 if leve else 9, y=-.26)
    o = {"cabelo": cal, "sobrancelha": so}
    cal.W, so.W = C.pesos_da_pele(c, cal.V, 8), c.w(len(so.V), Head=1)
    return o


def veu(c, leve, cabelo, chao):
    """Lã fina: justo no alto, as duas pontas da frente torcidas na nuca, e a queda pelas costas. `chao`: o que está por baixo da queda."""
    from mathutils import Vector
    co = cores(c.paleta, "veu")
    g = lambda V, c_, s_: np.exp(-(((V - np.array(c_)) / np.array(s_)) ** 2).sum(-1))  # noqa: E731
    volume = lambda V: .034 * liso(1.422, 1.455, V[:, 2]) * g(V, (0, .025, 1.474), (.052, .050, .042)) + .008 * g(V, (0, .0, 1.565), (.08, .09, .05)) + .0030 * liso(1.41, 1.45, V[:, 2]) + .0045 * liso(.0, .03, V[:, 2] - borda_veu(V)) * liso(1.41, 1.45, V[:, 2]) + .004 * liso(1.53, 1.58, V[:, 2])  # noqa: E731

    def tinta(P, _c):
        """Vinco da dobra no meio; rugas que correm da têmpora para a nuca, onde o pano é torcido."""
        x, y, z = P.T
        d = P - np.array([0, .030, 1.427])
        a = np.degrees(np.arctan2(d[:, 2], np.hypot(x * .9, d[:, 1]) + 1e-6))
        h = np.zeros(len(x))
        for a0, w, f in ((22, 7., 1.), (44, 8., .9), (64, 8., .6)):
            q = (a - a0 + 5 * np.sign(x)) / w
            h += f * (np.exp(-q * q) - .8 * np.exp(-((q - 1.6) / .9) ** 2)) * liso(.018, .045, np.linalg.norm(d, axis=1)) * liso(-.075, -.030, y)
        cor = R._cor_prega(np.clip(h, -1, 1), co)
        vin = np.exp(-(x / .0016) ** 2) * liso(1.46, 1.50, z)
        return cor * (1 - .18 * vin)[:, None], .0036 * h - .0006 * vin
    ba, bo, alta, _ = CP.justo(c, borda_veu, volume, "veu", co["base"], 210 if leve else 650, barra=.016, esp=.0026, n_barra=12 if leve else 32, folga=.006, dobras=1, nome="veu", peso=lambda V, b: .32 + .35 * b)
    for m in (alta, ba):
        m.V = m.V + m.normais(1) * np.clip(tinta(m.V, None)[1], -.003, .004)[:, None] * (0 if leve else .8)
    ba.tinta = alta.tinta = tinta
    # fresta entre a barra e o cabelo
    a = c.alta.copia()
    a.V = sob_o_veu(a.V)
    cab = M.juntar([M.Malha(x.V, x.F, sup="?") for x in (a.filtra((c.peso("Head", "Neck")[np.maximum(a.F, 0)] > .5).all(1)), cabelo)]).bvh()
    Qb = M.reamostrar(alta.V[max(M.contornos(alta), key=len)], n=16 if leve else 34)
    nb = np.array([M.perto(alta.bvh(), x)[1] for x in Qb])
    den = unit(np.array([0, -.043, 1.507]) - Qb)
    fu = np.array([M.perto(cab, x + [0, 0, .010] + d_ * .004)[0] + d_ * .003 for x, d_ in zip(Qb, den)])
    tf = AC.tapa_fresta(Qb - nb * .0033 + [0, 0, .001], fu, "cabelo", lin(c.paleta["cabelo"]["raiz"]), (0, 0, -1), "veu_fresta")
    tf.W = c.w(len(tf.V), Head=1)
    # rolo da nuca: as duas pontas enroladas uma na outra
    z = 1.427
    y = M.perto(alta.bvh(), np.array([0, .06, z]))[0][1] + .010
    nu, nf = (7, 6) if leve else (11, 8)
    u, f = np.linspace(-1, 1, nu), np.linspace(0, 2 * np.pi, nf, endpoint=False)
    U, F_ = np.meshgrid(u, f, indexing="ij")
    r = .017 * np.sqrt(np.clip(1 - .86 * U ** 4, .05, 1)) * (1 + (0 if leve else .20) * np.cos(2 * F_ - 5.0 * U)) * (.86 + .14 * np.abs(U) ** .5)
    G = np.stack([U * .045, y - .022 * U ** 2 + r * np.cos(F_), z + .003 * U ** 2 + r * np.sin(F_)], -1)
    s = np.cos(2 * F_ - 5.0 * U)
    ro = M.grade(G, "veu", R._cor_prega(s * .9, co), fechada=True, nome="veu_rolo")
    if (ro.normais()[nf * (nu // 2):nf * (nu // 2) + nf] * (G[nu // 2] - G[nu // 2].mean(0))).sum() < 0:
        ro.inverter()
    ro = M.tampar(ro)
    ro.ilha[:] = 0
    ro.W = c.w(len(ro.V), Head=1)
    # a queda: cinco pregas que nascem no rolo; a ponta direita desce 30 a mais
    ch = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (*chao, alta, a.filtra((c.peso('Head', 'Neck')[np.maximum(a.F, 0)] > .5).all(1)))]).bvh()
    q = N_.queda(ch, z + .002, Z_VEU, (.128, .440), 3 if leve else 5, "veu", co["base"], co["vale"], folga=.010, fundo=.016, linhas=6 if leve else 11, por=3 if leve else 4, solta=.006)
    li, nc = (6, 3 * 3 + 1) if leve else (11, 5 * 4 + 1)      # a última fileira da frente dobra para dentro e furaria a prega: o verso novo a substitui
    q = M.juntar([q.filtra((q.ilha == 0) & (q.F < (li + 1) * (nc + 2)).all(1)), _verso_da_queda(q, li, nc, 7 if leve else 11, co["vale"] * 1.02)], "veu_queda")
    q.tinta = None
    q.V[:, 2] -= .030 * liso(.02, -.20, q.V[:, 0]) * liso(z, Z_VEU, q.V[:, 2])
    k = liso(z - .010, z - .075, q.V[:, 2])
    q.W = c.w(len(q.V), Head=1 - k, sec_veu=k)
    q.angulo = 70.
    return {"veu": ba, "veu_barra": bo, "veu_rolo": ro, "veu_queda": q, "veu_fresta": tf}, alta


def _verso_da_queda(q, linhas, n, cols, cor):
    """Verso colado na beira da frente, linha por linha: sem fresta dos lados. No meio fica 3 atrás do fundo das pregas."""
    S = q.V[:(linhas + 2) * (n + 2)].reshape(linhas + 2, n + 2, 3)[:linhas + 1]
    ks = np.linspace(1, n, cols).round().astype(int)
    L = [S[:, 0]]
    for i, k in enumerate(ks[1:-1], 1):
        P = S[:, k].copy()
        P[:, 1] = S[:, ks[i - 1]:ks[i + 1] + 1, 1].min(1) - .003
        L.append(P)
    m = M.grade(np.stack([*L, S[:, -1]], 1), "veu", np.tile(cor, (linhas + 1, cols, 1)), nome="veu_queda")
    if m.normais()[:, 1].sum() > 0:
        m.inverter()
    m.ilha[:] = 1
    return m


# ==========================================================================
# Saia-sino
# ==========================================================================
class Sino:
    """Mesma chamada de roupa.Saia. Dos lados e atrás abre logo no quadril; na frente cai a prumo da barriga e só abre abaixo das chaves."""

    def __init__(self, lados, frente):
        self.a, self.b = lados, frente
        self.zt, self.c, self.zbarra, self.colunas = lados.zt, lados.c, lados.zbarra, lados.colunas

    def __call__(self, th, t):
        th, t = np.broadcast_arrays(np.asarray(th, float), np.asarray(t, float))
        P1, h1 = self.a(th, t)
        P2, h2 = self.b(th, t)
        k = liso(np.radians(85), np.radians(35), np.abs((th + np.pi) % (2 * np.pi) - np.pi))
        return P1 * (1 - k)[..., None] + P2 * k[..., None], h1 * (1 - k) + h2 * k


# ==========================================================================
# Roupa
# ==========================================================================
def _manga(c, lado, s, leve, ta):
    """Manga do vestido, do ombro ao rolo."""
    x1 = X_ROLO - ALT_ROLO + .008
    xs = [.205, .232, .242, .254, .266, .280, .294, .308, x1] if not leve else [.205, .232, .285, x1]
    nm = 8 if leve else 16
    fg = lambda X: .010 + .005 * liso(.22, .28, X) - .003 * liso(.29, x1, X) - .010 * liso(.222, .207, X)  # noqa: E731
    dob = [(.300, .9, .011, .006, .6 + s), (.274, .9, .012, .008, 2.6 * s), (.244, .7, .015, .010, 3.4 - s)]
    g = R.manga(c, lado, xs[0], xs[-1], nm, np.array(xs), fg, dob if not leve else dob[1:2], "tabaco", ta, s)
    j = c.junta[lado + "Arm"]
    x = abs(g.V[:, 0])
    g.V[:, 2] -= liso(0, -.045, g.V[:, 2] - j[2]) * .008 * liso(.21, .27, x) * liso(.325, .30, x)
    g.W = C.pesos_da_pele(c, g.V, 12)
    return g, nm


def roupa(c, leve, gola):
    p = c.paleta
    ta, li = cores(p, "tabaco"), cores(p, "linho")
    o, alto = {}, {}
    # ---- vestido, corpo ----
    dentro = lambda V: np.minimum(np.minimum(V[:, 2] - (ZC - .035), X_OM - abs(V[:, 0])), 1.40 - V[:, 2])  # noqa: E731

    def campo_v(V):
        perto = np.hypot(V[:, 0], V[:, 1] - gola.cy) < .135
        return np.minimum(dentro(V), np.where(perto, gola.decote(V, -.002), gola.base(np.arctan2(V[:, 0], -(V[:, 1] - gola.cy))) + .030 - V[:, 2]))
    t = R.casca_pano(c, dentro, .008, "tabaco", ta["base"], voltas=34, campo=campo_v, nome="vestido_corpo")
    # sob o busto o pano não volta para dentro: alisa até a dobra abrir, senão a casca se cruza consigo mesma
    b = t.copia()
    b.alisar(260, .5)
    k = (liso(ZC - .02, ZC + .02, t.V[:, 2]) * liso(1.255, 1.205, t.V[:, 2]) * liso(.215, .180, abs(t.V[:, 0])) * liso(CY + .03, CY - .02, t.V[:, 1]))[:, None]
    t.V = t.V * (1 - k) + b.V * k
    ce = t.centros()
    an = AE.Anel([t.filtra((abs(ce[:, 0]) < .195) | (ce[:, 2] < 1.09))], ZC - .03, 1.25, CY, nz=36, nt=72)
    an.esticar(ZC - .03, 1.20)                                # reto do peito à barriga: não marca o busto
    th, rr = np.arctan2(t.V[:, 0], -(t.V[:, 1] - CY)), np.hypot(t.V[:, 0], t.V[:, 1] - CY)
    k = liso(1.200, 1.140, t.V[:, 2]) * np.maximum(liso(.205, .18, abs(t.V[:, 0])), liso(1.10, 1.07, t.V[:, 2]))
    nu = AE.Anel(c.parte("tronco_pernas"), ZC - .05, 1.25, CY, nz=36, nt=72)      # e nunca por dentro do corpo
    r2 = rr + np.maximum(np.maximum(an(th, t.V[:, 2]), nu(th, t.V[:, 2]) + .008) - rr, 0) * k
    perto_do_cinto = abs(t.V[:, 0]) < .24
    r2 = r2 + .006 * np.exp(-((t.V[:, 2] - ZC) / .020) ** 2) * perto_do_cinto
    r2 = r2 - .008 * liso(ZC - .010, ZC - .024, t.V[:, 2])
    t.V[:, 0], t.V[:, 1] = np.sin(th) * r2, CY - np.cos(th) * r2

    def dobras(P, _c):
        """Franzido curto acima do cinto, rugas da axila, costura do ombro e da gola."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = np.zeros(len(x))
        for s in (1, -1):
            for w0, zz, dx, dz, w in ((1., 1.164, -.84, -.54, .010), (.8, 1.139, -.70, -.71, .010), (.6, 1.189, -.97, -.25, .009)):
                u, v = (s * x - .177) * dx + (z - zz) * dz, -(s * x - .177) * dz + (z - zz) * dx
                v = v + 1.3 * u * u
                h += w0 * (np.exp(-(v / w) ** 2) - .9 * np.exp(-((v - 1.5 * w) / w) ** 2)) * liso(-.02, .02, u) * liso(.12, .03, u)
        f = a * 17 / (2 * np.pi) + .3 * np.sin(2 * a + 1) + .1 * np.sin(z * 17)
        alt = ZC + .05 + .10 * np.abs(np.sin(np.floor(f) * 12.99 + 1) * 43758.5 % 1)
        h += 1.1 * (R.onda(f) - .72) * liso(alt, ZC + .02, z)
        cor = R._cor_prega(np.clip(h, -1, 1), ta)
        ombro = liso(1.27, 1.30, z) * liso(.06, .10, abs(x))
        cor = M.mistura(cor, np.tile(ta["crista"], (len(x), 1)), .55 * ombro)
        so = np.exp(-((gola.decote(P, -.002) - .010) / .0017) ** 2) * (np.hypot(x, y - gola.cy) < .13)
        return cor * (1 - .30 * so)[:, None], .0046 * h - .0010 * so
    h = dobras(t.V, None)[1]
    t.V += t.normais(2) * (np.clip(h, -.004, .006) * 1.2 * liso(1.23, 1.14, t.V[:, 2]))[:, None]
    tl = M.reduzir(t, 372 if leve else 1260, .25 + .35 * liso(.13, .19, abs(t.V[:, 0])), uv=False)
    tl = M.desdobrar(tl, (tl.centros()[:, 1] > -.03).astype(int))
    t.tinta = tl.tinta = dobras
    o["vestido_corpo"], alto["vestido"] = tl, t
    tb = t.bvh()
    bg = [k for k in M.contornos(t) if t.V[k][:, 2].mean() > 1.25 and abs(t.V[k][:, 0].mean()) < .05]
    Q = M.reamostrar(t.V[max(bg, key=len)], n=12 if leve else 28)
    nn = np.array([M.perto(tb, q)[1] for q in Q])
    if leve:                                                 # a borda do pano vai para a corda da gola, senão a gola de doze lados abre dentes
        for k in M.contornos(tl):
            if tl.V[k][:, 2].mean() > 1.25 and abs(tl.V[k][:, 0].mean()) < .05:
                A, D = Q, np.roll(Q, -1, 0) - Q
                for i in k:
                    s_ = np.clip(((tl.V[i] - A) * D).sum(1) / (D * D).sum(1), 0, 1)
                    P = A + D * s_[:, None]
                    P = P[np.linalg.norm(P - tl.V[i], axis=1).argmin()]
                    igual = np.linalg.norm(tl.V - tl.V[i], axis=1) < 1e-6
                    tl.V[igual] = P
    gs = [M.varrer(Q, [(s * .004, -.0075), (-s * .0015, .0010), (s * .0010, .0038 if leve else .0030), (s * .0080, .0018)], nn, "tabaco", ta["base"], fechada=True, nome="vestido_gola") for s in (1, -1)]
    g = max(gs, key=lambda m: m.V[:, 2].max())
    g.cor = ta["base"] * np.tile([.45, .95, 1.25, 1.], len(Q))[:, None]
    g.W = AE.pesos_de(t, g.V, 4)
    o["vestido_gola"] = g
    a = np.arctan2(Q[:, 0], -(Q[:, 1] - gola.cy))            # do decote do vestido à gola da camisa
    r0 = np.interp(a, gola.th, gola._r0, period=2 * np.pi) + .0005
    tf = AC.tapa_fresta(Q - nn * .0025, np.c_[np.sin(a) * r0, gola.cy - np.cos(a) * r0, np.minimum(Q[:, 2] - .010, gola.base(a) + .004)], "tabaco", ta["vale"], (0, 0, 1), "vestido_fresta")
    tf.W = AE.pesos_de(t, tf.V, 4)
    tf.W[len(Q):] = C.pesos_da_pele(c, tf.V[len(Q):], 24)
    o["vestido_fresta"] = tf
    o["gola"] = gola.malha("linho", li["base"], leve=leve)
    # ---- mangas: vestido, rolo escuro, camisa clara com três rugas, punho dobrado ----
    pun = lin(p["linho"]["punho"])
    for lado, s in (("Left", 1), ("Right", 2)):
        k = "ED"[s - 1]
        mg, nm = _manga(c, lado, s, leve, ta)
        AC.costura(tl, mg, nm, c.junta[lado + "Arm"])
        o["manga_" + k] = mg
        ro = M.juntar(R.rolo_manga(c, lado, X_ROLO, ALT_ROLO, .018, "tabaco", ta, None, None, .0, 8 if leve else 12, leve, s, justo=.7), "rolo")
        o["rolo_" + k] = ro
        x2 = X_CAMISA - .023
        dc = [(.418, 1.2, .012, .008, 1.2 + s), (.452, 1.1, .012, -.009, 3.8 + s), (.486, 1.2, .011, .008, .2 + s)]
        xc = np.array([.352, .372, .386, .398, .410, .422, .434, .446, .458, .470, .482, .494, .506, x2]) if not leve else np.array([.355, .395, .418, .452, .486, x2])
        cm = R.manga(c, lado, xc[0], x2, 8 if leve else 14, xc, lambda X: .005 + .010 * liso(.375, .41, X) - .008 * liso(.488, .515, X), dc if not leve else dc[::2], "linho", li, s + 4)
        j = c.junta[lado + "Arm"]
        cm.V[:, 2] -= liso(0, -.040, cm.V[:, 2] - j[2]) * .014 * liso(.375, .43, abs(cm.V[:, 0])) * liso(x2, .49, abs(cm.V[:, 0]))      # sobra embaixo do braço
        f0 = cm.tinta

        def umida(P, cor, f0=f0):
            cor, rel = f0(P, cor) if f0 is not None else (cor, np.zeros(len(P)))
            return M.mistura(cor, np.tile(pun, (len(P), 1)), .8 * liso(.47, .53, abs(P[:, 0]))), rel
        cm.tinta = umida if f0 is not None else None
        o["camisa_" + k] = cm
        pu = M.juntar(R.rolo_manga(c, lado, X_CAMISA, .025, .0080, "linho", dict(li, base=pun), None, None, .0, 8 if leve else 13, True, s + 6), "punho")
        pu.W = C.pesos_da_pele(c, pu.V, 16)
        o["punho_" + k] = pu
        o["punho_boca_" + k] = _fecha_punho(c, lado, pu, 8 if leve else 13, li["vale"] * .7)
    # ---- saia ----
    rq = AE.Anel(c.parte("tronco_pernas"), .10, 1.06, CY, nz=48, nt=72)
    rq.pendurar(1.02)
    zb = lambda a: Z_BARRA + (Z_ATRAS - Z_BARRA) * (1 - np.cos(np.asarray(a))) / 2  # noqa: E731
    topo = lambda a: np.maximum(an(a, np.full(np.shape(a), ZC - .012)), nu(a, np.full(np.shape(a), ZC - .012)) + .008) - .005  # noqa: E731
    pr = lambda a, z: np.minimum(rq(a, np.maximum(z, .60)), .290)  # noqa: E731
    calma = lambda a, t_: np.broadcast_to(.50 + .50 * liso(35, 80, np.abs(np.degrees((np.asarray(a) + np.pi) % (2 * np.pi) - np.pi))), np.shape(a))  # noqa: E731
    com = dict(z_topo=ZC - .012, z_barra=zb, topo=topo, barra=(.430, .370, -.010), n_pregas=10 if leve else 14, fundo=.045, semente=9, centro=(0, CY), nasce=.20, irregular=.36, calma=calma, perna=pr)
    sa = Sino(R.Saia(expoente=.68, folga_perna=.014, **com), R.Saia(expoente=1.75, folga_perna=.0060, **com))
    fo, de = R.malha_saia(sa, 3 if leve else 5, 8 if leve else 19, "tabaco", "tabaco__avesso", ta, virada=.020, dentro=.12, esp=.006 if leve else .0035, nome="vestido_saia")
    ha = AC.tabela_da_prega(sa, .0, ZC)
    po, pc = lin(p["tabaco"]["poeira"]), lin(p["tabaco"]["poeira_crista"])

    def tinta(P, _c):
        """Vale escuro, crista clara; pó de 40 a 70 na barra, em dente irregular, mais forte na aresta e atrás."""
        x, y, z = P.T
        a = np.arctan2(x, -(y - CY))
        h = ha(a, z)
        cor = R._cor_prega(np.clip(h * 1.25, -1, 1), ta)
        n = .055 + .014 * np.sin(5 * a + 1) * np.sin(13 * a) + .006 * np.sin(41 * a + 2) + .012 * (1 - np.cos(a)) / 2
        d = z - zb(a)
        kp = liso(n + .012, n * .25, d) * (.80 + .20 * np.clip(h, -1, 1))
        cor = M.mistura(cor, M.mistura(np.tile(po, (len(x), 1)), np.tile(pc, (len(x), 1)), liso(.012, .0, d)), np.clip(kp, 0, 1) * .95)
        fz = R.onda(a * 40 / (2 * np.pi) + .3 * np.sin(5 * a)) - .70
        k2 = fz * liso(ZC - .085, ZC - .02, z)
        ps = np.exp(-((d - .0205) / .0018) ** 2)
        return cor * (1 - .28 * np.clip(-k2, 0, 1))[:, None] * (1 - .20 * ps)[:, None], .0030 * k2 - .0008 * ps
    fo.tinta = tinta
    for m in (fo, de):
        m.W = pesos_saia(c, m.V)
    o["vestido_saia"], o["saia_avesso"], alto["saia"] = fo, de, fo
    o.update(_cinto(c, t, fo, p, leve))
    o.update(_pes(c, p, li, leve))
    return o, alto


def _fecha_punho(c, lado, pu, nm, cor):
    """Do lábio do punho para dentro, até o braço."""
    s = 1 if lado == "Left" else -1
    j = c.junta[lado + "Arm"]
    xb = X_CAMISA + .0002
    th, Rb = R.raios_braco(c, lado, [X_CAMISA - .012], nm)
    r1 = Rb[0]
    L = []
    q = pu.V[abs(abs(pu.V[:, 0]) - X_CAMISA) < .004]
    ang = np.arctan2(q[:, 1] - j[1], q[:, 2] - j[2]) % (2 * np.pi)
    rq = np.hypot(q[:, 1] - j[1], q[:, 2] - j[2])
    r0 = np.array([np.max(np.r_[rq[np.abs((ang - a + np.pi) % (2 * np.pi) - np.pi) < .5], 0]) for a in th]) - .0015
    for x, r in ((xb - .002, r0), (X_CAMISA - .012, r1 - (.006 if nm < 10 else .002))):
        L.append(np.c_[np.full(nm, s * x), j[1] + r * np.sin(th), j[2] + r * np.cos(th)])
    m = M.grade(np.array(L), "linho", np.array([1., .7])[:, None, None] * np.ones((2, nm, 1)) * cor, fechada=True, nome="punho_boca")
    n = np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]])
    if n[:, 0].sum() * s < 0:
        m.inverter()
    m.W = C.pesos_da_pele(c, m.V, 16)
    return m


def _cinto(c, t, saia, p, leve):
    """Couro de 30 com o passador da argola, feito junto; nó atrás, sob o véu."""
    cou, qui, vin = (lin(p["couro"][k]) for k in ("base", "quina", "vinco"))
    tudo = AE.Anel([t.filtra(abs(t.centros()[:, 0]) < .23), saia], ZC - .026, ZC + .026, CY, nz=9, nt=120)
    rz = lambda a, z: tudo(a, np.clip(z, ZC - .025, ZC + .025))  # noqa: E731
    puxa = lambda a: -.004 * np.exp(-((a - (2 * np.pi - .24)) / .14) ** 2)  # noqa: E731  # o peso das chaves baixa o cinto ali
    ci = R.cinto(rz, ZC, .030, .0035, "couro", cou, 14 if leve else 32, (0, CY), ondula=.0015, leve=leve, tomba=puxa)
    ci.W = AE.pesos_de(t, ci.V, 8)
    # passador: tira de 20 que abraça o cinto e prende a argola
    x, yp, zp = CHAVES
    a = np.arctan2(x, -(yp - CY))
    q = ci.V[(abs(np.arctan2(ci.V[:, 0], -(ci.V[:, 1] - CY)) - a) < (.24 if leve else .16))]
    yb, z0, z1 = q[:, 1].min(), q[:, 2].min(), q[:, 2].max()
    r = PR.ARO_FIO / 1000 * 1.12 + .0012
    P_ = [(yb + .0060, z1 - .006), (yb + .0035, z1 + .0022), (yb - .0018, z1 + .0010), (yb - .0030, (z0 + z1) / 2)]
    P_ += [(yp - r * np.cos(g), zp + r * np.sin(g)) for g in np.radians([55, 5, -50, -95])]
    P_ += [(yp + r * .95, zp + .0015), ((yb - .0012 + yp + r) / 2 + .001, zp + .0075), (yb + .0045, z0 + .0035)]
    P_ = np.array(P_) if not leve else np.array(P_)[[1, 2, 4, 6, 8, 10]]
    C_ = np.c_[np.full(len(P_), x), P_]
    T = unit(np.gradient(C_, axis=0))
    N = np.cross(T, [1., 0, 0])
    if (N[2 if not leve else 1] * [0, -1, 0]).sum() < 0:
        N = -N
    w = .010
    pa = M.varrer(C_, [(-w, 0), (-w, .0020), (w, .0020), (w, 0)], N, "couro", cou, tampas=True, nome="passador")
    k = liso(zp + .010, zp - .004, pa.V[:, 2])
    pa.cor = M.mistura(np.tile(qui, (len(pa.V), 1)), np.tile(vin, (len(pa.V), 1)), .55 * k)
    pa.W = AE.pesos_de(t, pa.V, 8)
    pa.angulo = 60.
    # nó e duas pontas nos rins
    y0 = ci.V[abs(ci.V[:, 0]) < .03][:, 1].max()
    co = dict(base=cou, vale=vin, crista=qui)
    no = np.array([0, y0 + .006, ZC])
    nm = AE.no_pano(no, (0, 1, 0), (0, 0, 1), (.040, .036, .020), "couro", co, leve=True, nome="cinto_no")
    ch = M.juntar([M.Malha(m.V, m.F, sup="?") for m in (saia, ci)]).bvh()
    ms = [nm]
    for s, comp in ((1, .105), (-1, .080)):
        Q = AE.queda_de_ponta(no + [s * .010, .004, -.010], ch, comp, s * .030, folga=.004, n=3 if leve else 5, solta=.004)
        ms.append(AE.fita_pano(Q, np.tile([0, 1., .06], (len(Q), 1)), lambda x: .024, "couro", co, esp=.0040, pregas=1, fundo=.002, leve=leve, torce=.15 * s))
    n_ = M.juntar(ms, "cinto_no")
    n_.W = AE.pesos_de(t, n_.V, 8)
    return {"cinto": ci, "passador": pa, "cinto_no": n_}


def _pes(c, p, li, leve):
    """Sapatos fechados de cano 70 e meias: só aparecem na corrida (a ponta) e na morte (as solas)."""
    couro = lin(p["couro"]["base"])
    o = {}
    to = c.junta["LeftFoot"]
    b, balta = R.calcado(c, "Left", .078, .005, .005, "couro", couro, 60 if leve else 240, 20 if leve else 60, vincos=[((to[0], -.135, .040), (0, .95, .3), .006, .0015, .045)],
                         boca=lambda V: np.interp(V[:, 1], [to[1] - .085, to[1] - .05, to[1], to[1] + .05], [.062, .068, .070, .074]), larg_sola=.003)
    y0 = b.V[:, 1].min()

    def tinta(P, cor):
        z = P[:, 2]
        cor = M.mistura(np.tile(couro, (len(P), 1)), np.tile(lin(p["couro"]["quina"]), (len(P), 1)), .5 * liso(y0 + .05, y0 + .005, P[:, 1]) * (z > .03))
        cor = M.mistura(cor, np.tile(lin(p["tabaco"]["poeira"]), (len(P), 1)), .35 * liso(.035, .008, z))
        return cor * (1 - .5 * np.exp(-((z - .0075) / .0022) ** 2))[:, None]
    b.tinta = tinta
    o["sapato_E"], o["sapato_D"] = b, b.espelhar(c.ossos)
    me = R.calca(c, "Left", .40, .055, 6 if leve else 8, [.40, .22, .055] if leve else [.40, .30, .20, .12, .055], .003, "linho", dict(li, base=li["base"] * .80), [], 1, nome="meia")
    o["meia_E"], o["meia_D"] = me, me.espelhar(c.ossos)
    return o
