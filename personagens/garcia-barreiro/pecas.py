"""As peças do Garcia, de dentro para fora: chama os módulos comuns com as medidas dele. O gibão está em gibao.py; o gorro e o chuço
vêm de props.py. Medidas em metros."""
import numpy as np

import gibao as GB
import props as PR
from comum import acabamento as AC, avental as AE, bocas as BO, cabeca_pano as CP, corpo as C, malha as M, mechas as K, rosto as RO, roupa as R
from comum.pose import palma

lin, liso, unit = M.lin, M.liso, M.unit
CY = GB.CY
Z1 = .900                                    # pivô da barra
Z_OLHO, Z_BOCA, Z_QUEIXO, X_OLHO = 1.6757, 1.6085, 1.5560, .0290
RAIO_HASTE = .0160
NO = GB.NO
# gorro: a beira do design (1694) tapava os olhos dele; sobe, encolhe para a cabeça que tem e encosta para trás
BEIRA, ESCALA_GORRO, INCLINA = np.array([0., -.0535, 1.7065]), (.895, .970, .885), 5.

ALVOS = {"torso/measure-shoulder-dist-incr": .35, "torso/torso-vshape-incr": .20, "neck/neck-scale-horiz-incr": 1.0, "neck/measure-neck-circ-incr": .30, "neck/neck-scale-depth-incr": .40,
         "eyes/l-eye-scale-incr": .15, "eyes/r-eye-scale-incr": .15, "ears/l-ear-rot-forward": .30, "ears/r-ear-rot-forward": .30}

BARRA = ["sec_barra_FE", "sec_barra_FD", "sec_barra_TE", "sec_barra_TD"]
NOMES = ["sec_arma", "sec_faixa"] + BARRA
VOLTA = {"sec_arma": {"RightHand": 1}, "sec_faixa": {"Hips": 1}, "sec_barra_FE": {"LeftUpLeg": .65, "Hips": .35}, "sec_barra_FD": {"RightUpLeg": .65, "Hips": .35},
         "sec_barra_TE": {"LeftUpLeg": .45, "Hips": .55}, "sec_barra_TD": {"RightUpLeg": .45, "Hips": .55}}


def matriz_chuco(c):
    """O chuço na palma direita da T-pose, deitado ao longo de Y, o ferro do lado do polegar (é assim que as ações o pegam)."""
    p = palma(c, "Right", RAIO_HASTE)
    return np.array(PR.matriz(tuple(1000 * p), (0, -1, 0), (0, 0, 1)))


def matriz_gorro():
    a = np.radians(INCLINA)
    R_ = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]).T      # a frente sobe
    A = np.eye(4)
    A[:3, :3], A[:3, 3] = R_ @ np.diag(ESCALA_GORRO), BEIRA
    return A


def ossos(c):
    A = matriz_chuco(c)
    p = A[:3, 3]
    z = GB.Z_B                                               # os da barra nascem na anca: rodados como a coxa, cobrem-na sem deslocar
    return [("sec_arma", "RightHand", p, p + A[:3, 2] * .10, A[:3, 0]), ("sec_faixa", "Hips", NO + [.012, 0, -.010], NO + [.030, 0, -.240], None),
            *(("sec_barra_" + n, "Hips", c.junta[l_ + "UpLeg"], (x, y, z), None) for n, l_, x, y in (("FE", "Left", .125, -.190), ("FD", "Right", -.125, -.190), ("TE", "Left", .125, .130), ("TD", "Right", -.125, .130)))]


def cores(c, k):
    d = {n: lin(v) for n, v in c.design["cores_pintadas"][k].items()}
    b = d["base"]
    d.setdefault("vale", d.get("vinco", b * .5)), d.setdefault("crista", d.get("quina", b * 1.2))
    d["avesso"] = b * .42
    return d


# ==========================================================================
# Cabeça e mãos
# ==========================================================================
def borda_touca(V):
    """Reta na testa, à frente da orelha, por baixo dela até à nuca."""
    y = V[:, 1]
    return np.interp(y, [-.170, -.120, -.104, -.090, -.080, -.070, -.060, -.046, -.020, .010, .050], [1.7030, 1.7030, 1.7000, 1.6900, 1.6680, 1.6330, 1.6060, 1.5930, 1.5860, 1.5800, 1.5760])


def gola_de(c, leve=False):
    return CP.Gola(c, 1.452, 1.512, .0530, .0060, .0016, -.026, fundo=.045, colunas=15 if leve else 26, lado=.016)


def _peso_gola(c, gola):
    """Um peso por coluna da gola, já com 4 ossos: a tira de linho, a gola do gibão e a borda do decote andam juntas em qualquer pose."""
    th, r = gola.th, gola.raio()[1]
    W = C.pesos_da_pele(c, np.c_[np.sin(th) * r, gola.cy - np.cos(th) * r, gola.base(th) + .010], 40)
    for _ in range(3):
        W = (np.roll(W, 1, 0) + 2 * W + np.roll(W, -1, 0)) / 4
    k = c.i("Head")                                          # a gola não segue a cabeça
    W[:, c.i("Neck")] += W[:, k]
    W[:, k] = 0
    n = c.i("Neck")                                          # nem mais de um terço do pescoço: é grossa e está cosida ao tronco
    ex = np.maximum(W[:, n] - .34, 0)
    W[:, n] -= ex
    W[:, c.i("Spine2")] += ex
    W[W < np.sort(W, 1)[:, -4][:, None]] = 0
    return W / W.sum(1, keepdims=True)


OLHO_DENSO = (.60, .34)


def pele(c, leve, gola):
    p = c.design["cores_pintadas"]["pele"]
    base, claro, vale = (lin(p[k]) for k in ("base", "crista", "vale"))
    quei = base * .80 + vale * .16
    olho = lambda V: np.exp(-(np.linalg.norm((np.abs(V) * [1, 0, 1] + V * [0, 1, 0] - [X_OLHO + .003, -.127, Z_OLHO]) * [1, .5, 1.5], axis=1) / .020) ** 4)  # noqa: E731

    def ajuste(V):
        V = gola.recuar(V)
        al = V[:, 2] - borda_touca(V)
        k = (.006 * liso(.006, .022, al) + .007 * liso(.002, .010, al) * liso(-.05, -.01, V[:, 1])) * (V[:, 2] > 1.57)      # na nuca, mais: o pescoço torce por baixo do linho
        return V - unit(V - np.array([0, -.050, 1.66])) * k[:, None]
    cab, _ = C.cabeca(c, 740 if leve else 2350, 1.400, ajuste=ajuste, esconder=lambda V: liso(.006, .022, V[:, 2] - borda_touca(V)) - OLHO_DENSO[bool(leve)] * olho(V), orelha=0.)
    alto = cab.V[:, 2] - borda_touca(cab.V)
    cab = cab.filtra(~(alto[np.maximum(cab.F, 0)] > .014).all(1))
    ce = cab.centros()
    gola.decote(ce)
    fora = np.hypot(ce[:, 0], ce[:, 1] - gola.cy) > np.interp(np.arctan2(ce[:, 0], -(ce[:, 1] - gola.cy)), gola.th, gola._r0, period=2 * np.pi) - .002
    cab = cab.filtra((ce[:, 2] > gola.labio_z(ce) - gola.fundo - .012) & (abs(ce[:, 0]) < .115) & ~(fora & (ce[:, 2] < gola.labio_z(ce) + (-.020 if leve else .006))))
    th = np.arctan2(cab.V[:, 0], -(cab.V[:, 1] - gola.cy))   # o que sobrou do trapézio fica sempre por dentro da tira
    rv = np.hypot(cab.V[:, 0], cab.V[:, 1] - gola.cy)
    lim = np.interp(th, gola.th, gola._r0, period=2 * np.pi) - (.0085 if leve else .0060)
    ab = cab.V[:, 2] - gola.labio_z(cab.V)
    k = np.where(ab < .010, np.minimum(1, lim / np.maximum(rv, 1e-6)), 1)
    G_ = _peso_gola(c, gola)
    q = np.maximum(liso(-.004, -.026, ab), 0)[:, None]
    cab.W = cab.W * (1 - q) + np.stack([np.interp(th, gola.th, w, period=2 * np.pi) for w in G_.T], 1) * q
    cab.V[:, 0] *= k
    cab.V[:, 1] = gola.cy + (cab.V[:, 1] - gola.cy) * k
    cts = [np.array(k) for k in M.contornos(cab)]
    boca = [k for k in cts if abs(cab.V[k][:, 0].mean()) < .01 and abs(cab.V[k][:, 2].mean() - Z_BOCA) < .014 and cab.V[k][:, 1].mean() < -.11 and np.ptp(cab.V[k][:, 2]) < .02]
    print("boca:", [np.round(1000 * cab.V[k].mean(0), 1).tolist() for k in boca] or [np.round(1000 * cab.V[k].mean(0)).tolist() for k in cts], flush=True)
    for k in boca:
        z = cab.V[k][:, 2].mean()
        cab.V[k, 2] = z + (cab.V[k, 2] - z) * (.25 if leve else .08)
    if leve:
        M.tampar(cab, .15, .06, base, lambda q: abs(q[:, 2].mean() - Z_BOCA) > .012 or np.ptp(q[:, 0]) < .02)
    cab.cor[:] = base
    pinta = RO.pintar(base, quei, vale, claro, z_olho=Z_OLHO, z_boca=Z_BOCA, z_queixo=Z_QUEIXO, x_olho=X_OLHO, barba=lin("#54463A"), forca_barba=.42, velho=.50, semente=9, x_boca=.0235, lado_fundo=1)

    def tinta(P, cor):
        cor = pinta(P, cor)
        x, y, z = P.T
        g = lambda v, m_, s_: np.exp(-((v - m_) / s_) ** 2)  # noqa: E731
        cor = cor * (1 - .34 * liso(1.556, 1.530, z) * liso(-.02, -.06, y))[:, None]      # sombra do queixo no pescoço
        cor = cor * (1 - .55 * liso(-.006, .004, z - borda_touca(P)))[:, None]            # sombra da touca
        cor = cor * (1 - .30 * g(z, Z_OLHO + .0165, .006) * (y < -.09))[:, None]          # arcada pesada debaixo do ferro
        cc = g(x - .5 * (z - 1.640), .047, .0011) * liso(1.627, 1.632, z) * liso(1.652, 1.647, z)      # cicatriz velha na maçã esquerda
        return M.mistura(cor, np.tile(claro * 1.12, (len(P), 1)), .55 * cc)
    cab.tinta = tinta
    c.rosto_bvh = cab.bvh()
    out = {"cabeca": cab}
    out["olho_E"], out["olho_D"] = C.olhos(c, 16 if leve else 36, cores={"branco": "#A89D8E", "iris": c.design["cores_pintadas"]["olhos"]["base"], "pupila": "#0E0C0A"})
    out["olho_E"], out["olho_D"] = (AC.olho_ao_canto(out[k]) for k in ("olho_E", "olho_D"))
    m, _ = C.mao_antebraco(c, "Left", 196 if leve else 860, GB.X_PUNHO - .034)
    nos = [c.junta[f"LeftHand{d}{i}"] for d in ("Index", "Middle", "Ring", "Pinky") for i in (1, 2, 3)]
    jh = c.junta["LeftHand"]
    rm = M.Ruido(9, .012, 2)
    pontas = [c.ponta[f"LeftHand{d}3"] for d in ("Index", "Middle", "Ring", "Pinky")] + [c.ponta["LeftHandThumb3"]]
    barro = lin(c.design["cores_pintadas"]["gibao"]["barro"])

    def mao(P, cor):
        """Mãos de telheiro: secas, nós escuros, barro claro nas unhas e nas pregas."""
        t = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
        n = sum(np.exp(-(np.linalg.norm(P - q, axis=1) / .0090) ** 2) for q in nos)
        un = sum(np.exp(-(np.linalg.norm(P - q, axis=1) / .0095) ** 2) for q in pontas)
        pal = liso(jh[2] - .002, jh[2] - .016, P[:, 2])
        cor = M.mistura(t(base * .66 + quei * .34), t(claro), .30 * pal)
        cor = M.mistura(cor, t(vale), .48 * np.clip(n, 0, 1) * (1 - .4 * pal) + .22 * pal * np.clip(rm(P) + .3, 0, 1))
        cor = M.mistura(cor, t(barro), .45 * np.clip(un, 0, 1) + .32 * liso(.35, .85, rm(P * 1.3)) * liso(jh[0] + .05, jh[0] + .10, P[:, 0]))
        return cor
    m.tinta = mao
    out["mao_E"], out["mao_D"] = m, m.espelhar(c.ossos)
    pc = cores(c, "cabelo")
    so = K.sobrancelhas(c.rosto_bvh, .0105, .0520, lambda u: Z_OLHO + .0122 + .0026 * np.sin(np.pi * (.10 + .74 * u)) - .0036 * u, .0088, (.0026, -.0002), pc["base"] * .55, 4 if leve else 9, y=-.27)
    so.W = c.w(len(so.V), Head=1)
    out["sobrancelha"] = so
    return out


# ==========================================================================
# Touca, gorro, gola de linho
# ==========================================================================
def touca(c, leve):
    li = cores(c, "linho")
    ru = M.Ruido(31, .035, 2)

    def volume(V):
        x, y, z = abs(V[:, 0]), V[:, 1], V[:, 2]
        return .0025 * liso(1.70, 1.74, z) + .004 * np.exp(-(((y - .05) / .03) ** 2 + ((z - 1.62) / .03) ** 2)) + .0015 * ru(V)

    def tinta(P, _c):
        x, y, z = P.T
        k = np.exp(-(x / .0030) ** 2) * (z > 1.60)           # costura do meio
        b = z - borda_touca(P)
        fr = np.sin((y * 1.0 + .5 * z) * 2 * np.pi / .012 + 3 * ru(P)) * liso(.045, .008, b) * liso(-.09, -.05, y)      # franzido que nasce da barra, do lado
        nu = np.sin(x * 2 * np.pi / .013 + 2 * ru(P)) * liso(1.63, 1.59, z) * liso(.0, .03, y)
        cor = R._cor_prega(np.clip(.7 * fr + .7 * nu - .5 * k + .25 * ru(P * .6), -1, 1), li)
        suor = liso(-.10, -.14, y) * liso(1.722, 1.708, z)
        cor = M.mistura(cor, np.tile(li["vale"], (len(P), 1)), .30 * suor)
        cor = cor * (1 - .40 * np.exp(-((b - .011) / .0013) ** 2))[:, None]
        return cor, .0009 * fr + .0009 * nu + .0006 * k - .0004 * np.exp(-((b - .011) / .0013) ** 2)
    ba, bo, alta, campo = CP.justo(c, borda_touca, volume, "linho", li["base"], 190 if leve else 560, barra=.012, esp=.0024, n_barra=16 if leve else 32, folga=.0042, nome="touca", passo_liso=30,
                                   peso=lambda V, b: .25 + .55 * b)
    z = ba.centros()[:, 2]                                   # o que o ferro tapa para sempre não existe
    alto = lambda P: P[:, 2] - (BEIRA[2] + np.tan(np.radians(INCLINA)) * -(P[:, 1] - BEIRA[1]))  # noqa: E731
    ba = ba.filtra(alto(ba.centros()) < .022)
    del z
    ax, s_ = abs(ba.V[:, 0]), np.sign(ba.V[:, 0])            # a orelha por baixo do linho: um alto brando, sem quinas
    k = .0745
    ba.V[:, 0] = s_ * np.where(ax > k, k + (ax - k) * .34, ax)
    ba.tinta = tinta
    o = {"touca": ba, "touca_barra": bo}
    # atilho por baixo do queixo, com nó
    b = M.juntar([M.Malha(c.alta.V, c.alta.F, sup="?"), M.Malha(ba.V, ba.F, sup="?")]).bvh()
    g = np.array([(.0700, -.064, 1.620), (.0675, -.070, 1.600), (.0560, -.077, 1.572), (.0330, -.090, 1.550), (.0, -.098, 1.541), (-.0330, -.090, 1.550), (-.0560, -.077, 1.572), (-.0675, -.070, 1.600), (-.0700, -.064, 1.620)])
    Q, N = AE.assentar(g, b, .0016, 9 if leve else 17, voltas=7, puxa=.35)
    f = AE.correia(Q, N, .0100, .0020, "linho", li["base"] * .95, leve, nome="atilho")
    f.W = C.pesos_da_pele(c, f.V, 6)
    ms = [f]
    if not leve:
        k = len(Q) // 2 + 3
        ms.append(R.no(Q[k] + N[k] * .003, N[k], .0062, "linho", li["base"] * .92))
        for dx, dz in ((-.004, -.030), (.010, -.026)):
            q = np.linspace(0, 1, 4)[:, None]
            L = Q[k] + N[k] * .004 + np.array([dx, -.004, dz]) * q + np.array([0, -.004, 0]) * np.sin(np.pi * q)
            ms.append(M.varrer(L, [(-.0032, 0), (0, .0016), (.0032, 0)], np.tile(N[k], (4, 1)), "linho", li["base"] * .98))
        for m in ms[1:]:
            m.W = np.tile(C.pesos_da_pele(c, Q[k][None], 6), (len(m.V), 1))
    o["atilho"] = M.juntar(ms, "atilho")
    for k in ("touca", "touca_barra"):
        W = o[k].W                                           # a touca vai com o crânio; só a nuca cede um pouco
        h = c.i("Head")
        q = liso(1.605, 1.575, o[k].V[:, 2])[:, None]
        o[k].W = W * q + c.w(len(W), Head=1) * (1 - q)
        del h
    return o


def gorro(c, versao):
    from comum import montar as MO
    return MO.de_prop(PR.gorro(versao), c, "Head", matriz_gorro(), PR.pintor_gorro)


def chuco(c, versao):
    from comum import montar as MO
    return MO.de_prop(PR.chuco(versao), c, "sec_arma", matriz_chuco(c), PR.pintor_chuco)


# ==========================================================================
# Gibão, faixa, laços
# ==========================================================================
def cerzir(tl, mg, nm, j, cor, boca):
    """O tronco e a manga têm números de pontos diferentes na cava: triângulos finos tapam o que a corda deixa fora do anel."""
    ang = lambda P: np.arctan2(P[:, 2] - j[2], P[:, 1] - j[1]) % (2 * np.pi)  # noqa: E731
    A, WA = mg.V[nm: 2 * nm], mg.W[nm: 2 * nm]
    B, WB = tl.V[boca], tl.W[boca]
    _, u = np.unique(np.round(B, 5), axis=0, return_index=True)
    B, WB = B[u], WB[u]
    o = np.argsort(ang(B))
    B, WB, fb, fa = B[o], WB[o], ang(B)[o], ang(A)
    V, W, F, x = [], [], [], np.sign(j[0])
    for i in range(len(B)):
        k = (i + 1) % len(B)
        v = (fb[k] - fb[i]) % (2 * np.pi)
        d = (fa - fb[i]) % (2 * np.pi)
        q = np.where((d > 1e-3) & (d < v - 1e-3))[0]
        q = q[np.argsort(d[q])]
        if not len(q):
            continue
        n = len(V)
        V += [B[i], *A[q], B[k]]
        W += [WB[i], *WA[q], WB[k]]
        F += [[n, n + t, n + t + 1, -1] for t in range(1, len(q) + 1)]
    if not F:
        return mg
    f = M.Malha(np.array(V), np.array(F), None, "gibao", cor, np.array(W))
    N = np.cross(f.V[f.F[:, 1]] - f.V[f.F[:, 0]], f.V[f.F[:, 2]] - f.V[f.F[:, 0]])
    vira = N[:, 0] * x > 0                                   # a manga passa da corda: o degrau olha para o pescoço
    f.F[vira] = f.F[vira][:, [2, 1, 0, 3]]
    f.UV[:, :3] = f.V[f.F[:, :3]][:, :, 1:]
    f.Nc = unit(np.c_[np.zeros(len(f.V)), f.V[:, 1] - j[1], f.V[:, 2] - j[2]])
    r = M.juntar([mg, f], mg.nome)
    r.tinta = mg.tinta
    return r


def roupa(c, leve, gola):
    k = cores(c, "gibao")
    co = {"encardido": k["encardido"], "barro": k["barro"], "burel": cores(c, "burel"), "linho": lin("#C9BFA6")}
    t = GB.Tronco(c, gola)
    ti = GB.Tinta(t, k, co, leve)
    o = {}
    tl, pa, ve = GB.corpo_gibao(t, leve, k, ti.tronco, k["avesso"])
    G_ = _peso_gola(c, gola)
    for s, lado in ((1, "Left"), (-1, "Right")):
        mg, nm, bo = GB.manga(t, lado, leve, k, ti.manga(lado), k["avesso"])
        mg = cerzir(tl, mg, nm, c.junta[lado + "Arm"], k["base"], R.costurar(tl, mg, nm, c.junta[lado + "Arm"]))
        x = "ED"[s < 0]
        o["manga_" + x], o["manga_boca_" + x] = mg, bo
    a = np.arctan2(tl.V[:, 0], -(tl.V[:, 1] - gola.cy))      # a borda do decote anda com a gola
    d = abs(np.hypot(tl.V[:, 0], tl.V[:, 1] - gola.cy) - t.rg(a)) + abs(tl.V[:, 2] - gola.base(a))
    q = liso(.055, .006, d)[:, None]
    tl.W = tl.W * (1 - q) + np.stack([np.interp(a, gola.th, w, period=2 * np.pi) for w in G_.T], 1) * q
    o["gibao_corpo"], o["gibao_beira"], o["gibao_avesso"] = tl, pa, ve
    o["gibao_gola"] = GB.gola_em_pe(t, leve, k, ti.gola, G_)
    li = cores(c, "linho")
    g_ = o["gola"] = gola.malha("linho", li["base"] * .97, leve=leve, desce=.034)
    g_.W[:] = np.tile(G_, (len(g_.V) // len(gola.th), 1))
    o.update(faixa(c, t, tl, leve))
    if not leve:
        o["lacos"] = lacos(c, t, tl)
    # o gibão afunda por baixo do meio da faixa: quando o ombro dobra, a almofada não rompe a lã
    d = t.kd_fx.query(tl.V)[0]
    w = t.larg_faixa(tl.V)
    cv = np.minimum(*(np.linalg.norm(tl.V[:, None] - (t.cava(np.linspace(0, 2 * np.pi, 72)) * [s, 1, 1])[None], axis=2).min(1) for s in (1, -1)))
    k_ = liso(w + .010, w - .008, d) * liso(.001, .010, cv) * liso(.012, .040, abs(np.hypot(tl.V[:, 0], tl.V[:, 1] - gola.cy) - t.rg(np.arctan2(tl.V[:, 0], -(tl.V[:, 1] - gola.cy)))) + np.maximum(0, 1.40 - tl.V[:, 2])) if leve else liso(w - .003, w - .016, d) * liso(.004, .016, cv)
    N_ = np.array([M.perto(t.base, v)[1] if q > 0 else (0, 0, 0) for v, q in zip(tl.V, k_)])
    tl.V = tl.V - N_ * (k_ * .013)[:, None]
    c.tronco = t
    return o


def _pesos_do_pano(pano, V):
    """Pesos do ponto exato do pano por baixo de cada vértice: em qualquer pose anda como a face em que assenta."""
    T = pano.tris()[0]
    b = pano.bvh()
    out = np.zeros((len(V), pano.W.shape[1]))
    for i, v in enumerate(V):
        q, _, t, _ = b.find_nearest(tuple(v))
        out[i] = M._bary(np.array(q), *pano.V[T[t]]) @ pano.W[T[t]]
    return out


def _por_fora(m, bvh, folga, mexe=None, voltas=14):
    """Cada face passa por fora do pano, também no meio dela. Devolve o que ainda enterra (mm)."""
    F = np.where(m.F >= 0, m.F, m.F[:, 2:3])
    B = np.array([[(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b] for a in (0, .25, .5, .75, 1) for b in (0, .25, .5, .75, 1)])
    _, junto = np.unique(np.round(m.V, 5), axis=0, return_inverse=True)
    junto = junto.ravel()
    F = F if mexe is None else F[mexe[F].all(1)]
    for _ in range(voltas):
        falta, dire, pior = np.zeros(junto.max() + 1), np.zeros((junto.max() + 1, 3)), 0.
        for f, P in zip(F, m.V[F]):
            for w, x in zip(B, B @ P):
                h, n, d = M.perto(bvh, x)
                if d < folga and np.linalg.norm(x - h) < .030:
                    pior = max(pior, folga - d)
                    for j in range(4):
                        if w[j] > .2 and folga - d > falta[junto[f[j]]]:
                            falta[junto[f[j]]], dire[junto[f[j]]] = folga - d, n
        if pior < .0004:
            break
        m.V += (dire * falta[:, None])[junto] * .8
    return round(max(pior - folga, 0) * 1000, 1)


def faixa(c, t, tl, leve):
    """Lã vinho com ourela crua dos dois lados, justa ao gibão; junta-se no ombro e no nó, com pregas ao comprido."""
    f = cores(c, "faixa")
    f["base"], f["crista"] = .70 * f["base"] + .30 * f["vale"], .72 * f["crista"] + .28 * f["vale"]      # com a luz do estúdio a base do design lia-se rosa
    our = f["ourela"]
    b = tl.bvh()
    i0 = int(np.linalg.norm(t.fx - NO, axis=1).argmin())
    Q = np.roll(t.fx, -i0, 0)
    n = 26 if leve else 46
    Q = M.reamostrar(Q, n=n, fechada=True)
    N = np.array([M.perto(t.base, q)[1] for q in Q])
    for _ in range(4):
        N = unit(N + .5 * (np.roll(N, 1, 0) + np.roll(N, -1, 0)))
    T = unit(np.roll(Q, -1, 0) - np.roll(Q, 1, 0))
    L = unit(np.cross(N, T))
    w = t.larg_faixa(Q)
    u = np.array([-1.0, -1.0, -.73, -.38, 0., .38, .73, 1.0, 1.0]) if not leve else np.array([-1., -1., 0., 1., 1.])
    m = len(u)
    junta = np.exp(-(np.linalg.norm(Q - NO, axis=1) / .13) ** 2) + .75 * np.exp(-(np.linalg.norm(Q - [-.136, 0, 1.485], axis=1) / .11) ** 2)
    P = np.zeros((n, m, 3))
    for i in range(n):
        for j, x in enumerate(u):
            p = Q[i] + L[i] * x * w[i]
            if p[2] > 1.40:                                  # a beira de dentro para ao pé da gola, sem lhe subir
                ry = p[:2] - [0, t.gola.cy]
                rr = np.linalg.norm(ry)
                p[:2] += ry / rr * max(0., float(t.rg(np.arctan2(p[0], -(p[1] - t.gola.cy)))) + .013 - rr)
            h = b.ray_cast(tuple(p + N[i] * .06), tuple(-N[i]), .12)
            p = np.array(h[0]) if h[0] is not None else M.perto(b, p)[0]
            canto = j in (0, m - 1)
            al = -.0010 if canto else .0036
            if leve and not canto:                           # o ombro dobra: a malha larga precisa de mais altura ali
                al += .0100 * float(np.exp(-(np.linalg.norm(p - [-.150, .02, 1.470]) / .11) ** 2))
            if not canto and not leve:
                al += (.0026 + .0065 * junta[i]) * (.5 - .5 * np.cos(np.pi * (x * 2.65 + .35)))      # pregas ao comprido
            P[i, j] = p + N[i] * al
    for _ in range(2):                                       # a lã estica por cima das almofadas
        P[:, 1:-1] = np.maximum(0, 1) * (.5 * P[:, 1:-1] + .25 * (np.roll(P, 1, 0) + np.roll(P, -1, 0))[:, 1:-1])
    g = M.grade(np.concatenate([P, P[:1]]), "faixa", f["base"], nome="faixa")
    g = M.limpar(g)
    nn = np.cross(g.V[g.F[:, 1]] - g.V[g.F[:, 0]], g.V[g.F[:, 2]] - g.V[g.F[:, 0]])
    if sum((x @ M.perto(b, y)[1]) for x, y in zip(nn, g.centros())) < 0:
        g.inverter()
    _, jj = np.unique(np.round(P.reshape(-1, 3), 6), axis=0, return_index=True)
    from scipy.spatial import cKDTree
    kd = cKDTree(P.reshape(-1, 3))
    canto = np.isin(kd.query(g.V)[1] % m, (0, m - 1))
    print("faixa enterra:", _por_fora(g, b, .0030 if leve else .0022, ~canto), "mm", flush=True)
    g.W = _pesos_do_pano(tl, g.V)
    g.angulo = 80.
    kq = cKDTree(np.vstack([M.reamostrar(Q + L * (x * w)[:, None], n=900, fechada=True) for x in (0.,)]))
    Qd = M.reamostrar(Q, n=900, fechada=True)
    Ld = unit(np.stack([np.interp(np.arange(900) / 900, np.arange(n + 1) / n, np.r_[L[:, a], L[0, a]]) for a in range(3)], 1))
    s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Qd, axis=0), axis=1))]
    ru = M.Ruido(41, .05, 3)

    def tinta(P_, _c):
        i = kq.query(P_)[1]
        x = ((P_ - Qd[i]) * Ld[i]).sum(1)
        wi = t.larg_faixa(Qd[i])
        q = np.clip(x / wi, -1.05, 1.05)
        jn = np.exp(-(np.linalg.norm(Qd[i] - NO, axis=1) / .13) ** 2) + .75 * np.exp(-(np.linalg.norm(Qd[i] - [-.136, 0, 1.485], axis=1) / .11) ** 2)
        n_ = len(P_)
        t_ = lambda v: np.tile(v, (n_, 1))  # noqa: E731
        o_ = .5 - .5 * np.cos(np.pi * (q * 2.65 + .35))
        r = ru(P_)
        cor = M.mistura(t_(f["base"]), t_(f["crista"]), np.clip(.25 + .35 * r + .45 * o_ * jn, 0, 1))
        cor = M.mistura(cor, t_(f["vale"]), np.clip((.10 + .85 * jn) * (1 - o_) ** 2 * .9, 0, .85))
        cor = M.mistura(cor, t_(f["crista"] * 1.10), .45 * np.exp(-(np.linalg.norm(Qd[i] - [-.136, 0, 1.485], axis=1) / .10) ** 2))      # desbotada no ombro
        be = wi * (1 - abs(q))
        ou = liso(.0165, .0150, be)
        cor = M.mistura(cor, t_(our) * (1 + .10 * r)[:, None], ou)
        cor = cor * (1 - .40 * np.exp(-((be - .0162) / .0011) ** 2) - .25 * np.exp(-(be / .0018) ** 2))[:, None]
        lista = np.exp(-((be - .0078) / .0011) ** 2)         # um fio vinho no meio da ourela
        cor = M.mistura(cor, t_(f["base"]), .65 * lista)
        return cor, .0007 * o_ * (1 - ou) - .0006 * np.exp(-((be - .0162) / .0012) ** 2)
    g.tinta = tinta
    o = {"faixa": g}
    # ---- nó achatado na anca e duas pontas a prumo ----
    h, n_, _ = M.perto(b, NO)
    n_ = unit((n_ * [1, 1, 0])[None])[0]
    pn = h + n_ * .012
    Tn = T[0] * (1 if T[0][1] < 0 else -1)
    no = AE.no_pano(pn, n_, unit((np.array([0, 0, 1.]) - .35 * np.array([0, Tn[1], 0]))[None])[0], (.066, .050, .034), "faixa", f, voltas=2, leve=leve, nome="faixa_no")
    no.W = np.tile(_pesos_do_pano(tl, h[None]), (len(no.V), 1))
    chao = M.juntar([M.Malha(tl.V, tl.F, sup="?")]).bvh()
    ms = []
    for comp, dy, larg, tr in ((.230, -.020, .056, .25), (.170, .026, .050, -.30)):
        q = np.linspace(0, 1, 4 if leve else 7)
        L_ = []
        for v in q:
            z = pn[2] - .014 - comp * v
            y = pn[1] + dy * (.35 + .65 * v)
            r = chao.ray_cast((.60, y, z), (-1, 0, 0), .5)
            x = r[0].x if r[0] is not None else pn[0]
            L_.append((max(x + .0075, 0), y, z))
        L_ = np.array(L_)
        L_[:, 0] = np.maximum.accumulate(np.r_[pn[0] + .002, L_[1:, 0]])      # cai a prumo do ponto mais saído
        pt = AE.fita_pano(L_, np.tile(unit(np.array([[1., -.15 * np.sign(dy) * 0 - .10, 0]]))[0], (len(q), 1)), lambda v, a=larg: a * (.55 + .45 * min(1, v * 2.2)), "faixa", f, esp=.0030, pregas=1,
                          fundo=lambda v: .0090 * (1 - .55 * v), leve=leve, torce=tr)
        z0 = pn[2] - .014 - comp
        pt.tinta = _tinta_ponta(f, our, z0)
        s = liso(0, .30, (pn[2] - .014 - pt.V[:, 2]) / comp)[:, None]
        pt.W = no.W[0] * (1 - s) + c.w(len(pt.V), sec_faixa=1) * s
        ms.append(pt)
    for k, pt in zip(("faixa_ponta_1", "faixa_ponta_2"), ms):
        o[k] = pt
    o["faixa_no"] = no
    del s_
    return o


def _tinta_ponta(f, our, z0):
    ru = M.Ruido(43, .03, 2)

    def tinta(P, cor):
        d = P[:, 2] - z0
        n = len(P)
        cor = cor * (1 + .08 * ru(P))[:, None]
        cor = M.mistura(cor, np.tile(our, (n, 1)), .95 * liso(.0165, .0145, d))
        return cor * (1 - .35 * np.exp(-((d - .0155) / .0014) ** 2))[:, None]
    return tinta


def lacos(c, t, tl):
    """Pares de atilhos que fecham a frente; os que ficam debaixo da faixa não existem."""
    li = cores(c, "linho")
    b = tl.bvh()
    ms = []
    for i, z in enumerate(GB.LACOS):
        h = b.ray_cast((0, -.6, z), (0, 1, 0), .8)
        p = np.array(h[0])
        if t.kd_fx.query(p)[0] < .085:
            continue
        n = np.array([0, -1., 0])
        g = [M.varrer(np.array([p + [-.017, -.0015, .001], p + [0, -.0042, 0], p + [.017, -.0015, -.001]]), [(-.0028, 0), (0, .0016), (.0028, 0)], np.tile(n, (3, 1)), "linho", li["base"] * .92, tampas=False),
             R.no(p + n * .0075, n, .0055, "linho", li["base"])]
        for s, l_ in ((1, .052 - .006 * (i % 3)), (-1, .044 + .005 * (i % 2))):
            q = np.linspace(0, 1, 4)
            L = []
            for v in q:
                x, zz = s * (.003 + .012 * v ** .8), z - l_ * v ** 1.15
                r = b.ray_cast((x, -.6, zz), (0, 1, 0), .8)
                L.append((x, min(r[0].y - .0035, p[1] - .001), zz))
            g.append(M.varrer(np.array(L), [(-.0034, 0), (0, .0018), (.0034, 0)], np.tile(n, (4, 1)), "linho", li["base"] * (1 - .05 * (s > 0))))
        for m in g:
            m.W = np.tile(_pesos_do_pano(tl, p[None]), (len(m.V), 1))
        ms += g
    return M.juntar(ms, "lacos")


# ==========================================================================
# Calça e sapatos
# ==========================================================================
def pernas(c, leve):
    o = {}
    ca = cores(c, "burel")
    barro = lin(c.design["cores_pintadas"]["gibao"]["barro"])
    kz = c.junta["LeftLeg"][2]
    zs = [.90, .80, .70, .62, kz + .072, kz + .042, kz + .020, kz, kz - .020, kz - .044, .410, .330, .255, .215, .192, .172, .154, .136, .118, .100, .082] if not leve else [.84, .66, kz + .034, kz - .030, .370, .225, .165, .120, .084]
    fg = lambda Z: .0065 + .0035 * liso(.64, .50, Z) + .0060 * liso(.34, .21, Z) + .0080 * np.exp(-((Z - .140) / .042) ** 2)  # noqa: E731
    ru = M.Ruido(23, .025, 3)
    for lado, s in (("Left", 1), ("Right", 2)):
        dob = [(kz + .032, .0070, .015, .014, np.pi), (kz + .002, .0090, .016, -.011, np.pi + .3 * (s - 1.5)), (kz - .030, .0065, .015, .013, np.pi - .2), (.212, .0100, .015, .012, 2.4 + s), (.163, .0140, .015, -.010, .3 + s), (.122, .0090, .012, .008, 3.0 - s), (.760, .006, .018, .020, .4)]
        k = "ED"[s - 1]
        m = o["calca_" + k] = R.calca(c, lado, zs[0], zs[-1], 9 if leve else 15, zs, fg, "burel", ca, dob if not leve else dob[3:6], s, joelho=.0065, some=(.70, .82, .010))
        f0, jx = m.tinta, c.junta[lado + "Leg"]

        def tinta(P, cor, f0=f0, jx=jx):
            cor, rel = f0(P, cor)
            t = lambda k_: np.tile(k_, (len(P), 1))  # noqa: E731
            jo = np.exp(-((P[:, 2] - kz + .016) / .055) ** 2 - ((P[:, 0] - jx[0]) / .048) ** 2) * liso(jx[1] + .01, jx[1] - .03, P[:, 1])
            cor = M.mistura(cor, t(ca["crista"]), .50 * jo)
            cor = M.mistura(cor, t(barro), np.clip(.95 * jo * (.55 + .9 * ru(P)), 0, .72))      # barro seco do joelho
            return M.mistura(cor, t(barro * .8), .30 * liso(.20, .09, P[:, 2]) * np.clip(.7 + ru(P), 0, 1)), rel
        m.tinta = tinta
        o["calca_boca_" + k] = BO.labio(m, 9 if leve else 15, -1, .0028, .008, "burel", ca["vale"], .005)
    # fundilho: concha escura entre as pernas, para a abertura do gibão nunca mostrar o oco
    n = 8 if leve else 12
    t_ = np.linspace(0, 2 * np.pi, n, endpoint=False)
    aneis = [[(.166 * k * np.sin(a), -.022 - .122 * k * np.cos(a), .985 - .100 * np.sqrt(1 - k * k)) for a in t_] for k in ((1., .55) if leve else (1., .80, .42))]
    f = M.grade(np.array(aneis), "burel", ca["vale"] * .8, fechada=True, nome="fundilho")
    f = M.juntar([f, M.Malha(np.vstack([aneis[-1], [[0, -.022, .885]]]), [[k, (k + 1) % n, n, -1] for k in range(n)], None, "burel", ca["vale"] * .8)], "fundilho")
    q_ = np.maximum(f.F, 0)
    baixo = np.cross(f.V[q_[:, 1]] - f.V[q_[:, 0]], f.V[q_[:, 2]] - f.V[q_[:, 0]])[:, 2] < 0
    for k, idx in ((3, [2, 1, 0, 3]), (4, [3, 2, 1, 0])):
        u = ~baixo & ((f.F[:, 3] >= 0) == (k == 4))
        f.F[u], f.UV[u] = f.F[u][:, idx], f.UV[u][:, idx]
    f.W = c.w(len(f.V), Hips=1.)
    o["fundilho"] = f
    co = cores(c, "couro")
    to = c.junta["LeftFoot"]
    vi = [((to[0], -.082, .066), (0, .62, .78), .008, .0030, .050), ((to[0], -.152, .043), (0, .95, .3), .007, .0018, .05)]
    b, balta = R.calcado(c, "Left", .102, .0045, .0060, "couro", co["base"], 178 if leve else 380, 28 if leve else 80, vincos=vi, boca=lambda V: np.interp(V[:, 1], [to[1] - .085, to[1] - .05, to[1], to[1] + .05], [.092, .097, .100, .102] if leve else [.084, .092, .096, .100]), larg_sola=.0028, bico=.004)
    q_ = b.V[np.maximum(b.F, 0)]
    b.F, b.UV = b.F.copy(), b.UV.copy()
    u = (q_[:, :3, 2].max(1) < .002) & (np.cross(q_[:, 1] - q_[:, 0], q_[:, 2] - q_[:, 0])[:, 2] > 0) & (b.F[:, 3] < 0)      # a sola olha para baixo
    b.F[u], b.UV[u] = b.F[u][:, [2, 1, 0, 3]], b.UV[u][:, [2, 1, 0, 3]]
    # palmilha: na cava do pé o sapato afasta-se da sola e via-se o vazio
    L_ = next(k for k in M.contornos(b) if np.ptp(b.V[k][:, 2]) < 1e-6 and b.V[k][0, 2] > .004)
    n_ = len(L_)
    pl = M.Malha(b.V[L_], [[0, k, k + 1, -1] for k in range(1, n_ - 1)], None, "couro", co["base"] * .45, b.W[L_].copy())
    t_ = pl.V[pl.F[:, :3]]
    if np.cross(t_[:, 1] - t_[:, 0], t_[:, 2] - t_[:, 0])[:, 2].sum() < 0:
        pl.F = pl.F[:, [2, 1, 0, 3]]
    pl.UV[:, :3] = pl.V[pl.F[:, :3]][:, :, :2]
    tinta_, nome_ = b.tinta, b.nome
    b = M.juntar([b, pl], nome_)
    b.tinta = tinta_
    y0 = b.V[:, 1].min()
    b.cor = M.mistura(b.cor, np.tile(co["crista"], (len(b.V), 1)), .70 * liso(y0 + .050, y0, b.V[:, 1]) * (b.V[:, 2] > .008))
    f1 = b.tinta

    def ts(P, cor):
        r = f1(P, cor) if f1 else cor
        cor, rel = r if isinstance(r, tuple) else (r, 0 * P[:, 0])
        return M.mistura(cor, np.tile(barro * .9, (len(P), 1)), np.clip(.75 * liso(.034, .008, P[:, 2]) * (.6 + .8 * ru(P)), 0, .8)), rel      # barro no canto da sola
    b.tinta = ts
    o["sapato_E"], o["sapato_D"] = b, b.espelhar(c.ossos)
    if not leve:
        bb = balta.bvh()
        lp, ln = [], []
        for g in np.radians(np.linspace(-95, 95, 9)):
            e, d = np.array([to[0], to[1] - .058, .032]), np.array([np.sin(g), 0, np.cos(g)])
            r = M.mais_longe(bb, e, d, .12)
            lp.append(e + d * ((r if np.isfinite(r) else .035) + .0008))
            ln.append(d)
        T_ = M.juntar([M.varrer(np.array(lp), [(-.0050, -.001), (-.0042, .0024), (.0042, .0024), (.0050, -.001)], np.array(ln), "couro", co["base"] * .8, tampas=False), R.no(lp[6] + ln[6] * .004, ln[6], .0065, "couro", co["base"])], "tira")
        T_.W = C.pesos_da_pele(c, T_.V, 16)
        o["tira_E"], o["tira_D"] = T_, T_.espelhar(c.ossos)
    return o
