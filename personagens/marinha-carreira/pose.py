"""Poses da Marinha: parada do design (quase a ir), as das ações e as de prova.

`faca` leva a palma direita a um ponto, com a lâmina numa direção; `fim` abre a saia só o que as pernas pedem, deixa cair a trança e as pontas
da capinha a prumo (ou voando, na corrida) e afasta-as do que tiverem por baixo."""
import numpy as np
from mathutils import Vector

import pecas as PE
import props as PR
from comum import malha as M, pose as PO
from comum.malha import unit

X, Y, Z = np.eye(3)
EIXOS = {"sec_saia_FE": (.55, -.835), "sec_saia_FD": (-.55, -.835), "sec_saia_F": (0, -1), "sec_saia_T": (0, 1)}
TETO = {"sec_saia_FE": 95, "sec_saia_FD": 95, "sec_saia_F": 75, "sec_saia_T": 70}
MINIMO = {"Index": (24, 38, 20), "Middle": (28, 42, 22), "Ring": (30, 42, 22), "Pinky": (32, 42, 22), "Thumb": (24, 36, 20)}
ORDEM = ["Index", "Middle", "Ring", "Pinky"]
RAIO = PE.RAIO_CABO
LIVRE = dict(lat=(-60, 100), frente=(-80, 110), obliqua=30, punho=55)


def uni(*v):
    return unit(np.array([v], float))[0]


def base(c):
    if not hasattr(c, "palma"):
        c.palma = {k: PO.palma(c, k, RAIO) for k in ("Left", "Right")}
        c.pele_palma = {k: PO.palma(c, k, -.004) for k in ("Left", "Right")}
        c.arma0 = PE.matriz_faca(c)
    return PO.Pose(c)


# ==========================================================================
# Faca, mãos, braços
# ==========================================================================
def matriz(palma_mm, direcao, fio=(0, 0, -1)):
    """Faca no mundo: a palma em `palma_mm`, a ponta para `direcao`, o fio o mais perto de `fio`."""
    z = uni(*direcao)
    y = -np.array(fio, float)
    y = unit((y - z * (y @ z))[None])[0]
    A = np.eye(4)
    A[:3, 0], A[:3, 1], A[:3, 2], A[:3, 3] = np.cross(y, z), y, z, np.array(palma_mm, float) / 1000
    return A


def faca(ps, palma_mm, direcao, fio=None, **kw):
    """Leva a palma direita ao cabo e fecha os dedos. O fio segue os nós dos dedos, como numa mão fechada; `fio` só diz qual a mão prefere."""
    kw = {**LIVRE, **kw}
    e = uni(*direcao)
    r = PO.braco(ps, "Right", np.array(palma_mm, float) / 1000, e, ps.c.palma["Right"], polegar=1, dedos=fio, **kw)
    r["braco_roda"] = alivia(ps, "Right")
    f = ps.delta("RightHand")[:3, :3] @ -X
    mt = matriz(palma_mm, direcao, f)
    ps.matriz("sec_arma", mt @ np.linalg.inv(ps.c.arma0) @ ps.rest["sec_arma"])
    d = _fecha(ps, "Right", mt[:3, 3], e)
    q = (mt @ np.array([0, 0, PR.PONTA / 1000, 1.]))[:3]
    r.update(dedos=d, ponta=(q * 1000).round().tolist())
    return {"Right": r}


def alivia(ps, lado, limite=38.):
    """O braço que a IK deixou muito rodado sobre si torce a capinha no ombro: devolve ao antebraço o que passar de `limite` graus. O cotovelo e a
    mão ficam onde estavam."""
    from mathutils import Matrix
    D, Df, Dh = (ps.delta(lado + k)[:3, :3].copy() for k in ("Arm", "ForeArm", "Hand"))
    q = Matrix((ps.delta("Spine2")[:3, :3].T @ D).tolist()).to_quaternion()
    g = np.degrees(2 * np.arctan2(q.x, q.w))
    g = (g + 180) % 360 - 180
    sobra = np.sign(g) * max(abs(g) - limite, 0) * .8
    if sobra:
        ps.orientar(lado + "Arm", PO.rot(D @ X, -sobra) @ D), ps.orientar(lado + "ForeArm", Df), ps.orientar(lado + "Hand", Dh)
    return [round(float(g)), round(float(g - sobra))]


def _fecha(ps, lado, p, e):
    f = PO.fechar(ps, lado, p - e * .1, p + e * .1, RAIO, minimo=MINIMO)
    ok = [k for k in ORDEM if f[k][1] < 88]
    for k in ORDEM:
        if f[k][1] >= 88 and ok:
            v = min(ok, key=lambda j: abs(ORDEM.index(j) - ORDEM.index(k)))
            for q, x in zip("123", f[v][:3]):
                ps.local(f"{lado}Hand{k}{q}", 0, 0, -PO.LADOS[lado] * (x + 3))
            f[k] = [*f[v][:3], "como " + v]
    return f


def segura(ps):
    """A faca fica como nasceu na mão direita; só fecha os dedos."""
    mt = ps.delta("RightHand") @ ps.c.arma0
    return {"Right_dedos": _fecha(ps, "Right", mt[:3, 3], mt[:3, 2])}


def larga(ps, palma_mm, d, fio=(1, 0, 0)):
    """A faca fora da mão."""
    ps.matriz("sec_arma", matriz(palma_mm, d, fio) @ np.linalg.inv(ps.c.arma0) @ ps.rest["sec_arma"])


def palma_em(ps, lado, alvo, dedos_, polegar, cotovelo, prona=.55):
    """Palma em `alvo`; `dedos_` e `polegar`: direções do mundo; `cotovelo`: para onde ele aponta."""
    c, s = ps.c, PO.LADOS[lado]
    R0 = PO.base3((s, 0, 0), (0, -1, 0))
    Dh = PO.base3(np.asarray(dedos_, float), np.asarray(polegar, float)) @ R0.T
    ob, fb, hb = (ps.rest[PO.P + lado + n] for n in ("Arm", "ForeArm", "Hand"))
    L1, L2 = np.linalg.norm(fb[:3, 3] - ob[:3, 3]), np.linalg.norm(hb[:3, 3] - fb[:3, 3])
    S = ps.cabeca(lado + "Arm")
    d = np.asarray(alvo, float) - Dh @ (c.pele_palma[lado] - hb[:3, 3]) - S
    L = np.linalg.norm(d)
    falta = max(0., L - (L1 + L2) * .9985)
    L, u = min(L, (L1 + L2) * .9985), unit(d[None])[0]
    a = (L1 * L1 - L2 * L2 + L * L) / (2 * L)
    e = np.asarray(cotovelo, float)
    E = S + u * a + unit((e - u * (e @ u))[None])[0] * np.sqrt(max(L1 * L1 - a * a, 0))
    U, G = (E - S) / L1, (S + u * L - E) / L2
    fl = G - U * (G @ U)
    ang = np.arccos(np.clip(U @ G, -1, 1))
    f0 = unit(fl[None])[0]
    Da, Df = PO.base3(U, f0) @ R0.T, PO.base3(G, f0 * np.cos(ang) - U * np.sin(ang)) @ R0.T
    x0 = np.array([s, 0, 0.])

    def torce(D):
        q = D.T @ Dh
        f_, p_ = q @ x0, q @ np.array([0, -1., 0])
        v, k = np.cross(f_, x0), float(f_ @ x0)
        t = p_ * k + np.cross(v, p_) + v * (v @ p_) / max(1 + k, 1e-6)
        return np.degrees(np.arctan2(-t[2], -t[1])) * s
    T0 = torce(Df)
    gs = min((k * T0 for k in (1, -1)), key=lambda g: abs(torce(PO.rot(G, g * prona) @ Df)))
    ps.orientar(lado + "Arm", Da), ps.orientar(lado + "ForeArm", PO.rot(G, gs * prona) @ Df), ps.orientar(lado + "Hand", Dh)
    q = ps.delta(lado + "ForeArm")[:3, :3].T @ Dh
    return dict(torcao=round(float(torce(PO.rot(G, gs * prona) @ Df)), 1), dobra=round(float(np.degrees(np.arccos(np.clip((q @ x0) @ x0, -1, 1)))), 1), cotovelo=round(float(np.degrees(ang)), 1), falta_mm=round(falta * 1000, 1), cotovelo_em=[round(float(x) * 1000) for x in E])


PUNHO = {"Index": (54, 72, 40), "Middle": (58, 76, 42), "Ring": (62, 78, 42), "Pinky": (64, 78, 42)}      # fechado, na correia
CHAPA = {"Index": (5, 8, 4), "Middle": (5, 8, 4), "Ring": (6, 9, 5), "Pinky": (8, 10, 6)}      # aberta, de chapa no chão
SOLTA = {"Index": (14, 20, 10), "Middle": (18, 24, 12), "Ring": (22, 28, 14), "Pinky": (26, 30, 16)}


def dedos(ps, lado, d, polegar=(0, 0), fecha=0.):
    s = PO.LADOS[lado]
    for n, g in d.items():
        for k, x in zip("123", g):
            ps.local(f"{lado}Hand{n}{k}", 0, 0, -s * x)
    ps.local(lado + "HandThumb1", polegar[0], 0, s * polegar[1])
    for k in "23":
        ps.local(lado + "HandThumb" + k, 0, 0, s * fecha)


NA_CORREIA = (.052, -.172, 1.175)            # ponto do peito, sobre a correia, onde a esquerda pega


def na_correia(ps, r):
    """A esquerda agarra a correia do canudo no peito: o ponto anda com `Spine2`."""
    S = ps.delta("Spine2")
    a = (S @ np.r_[np.array(NA_CORREIA) + [0, -.020, 0], 1])[:3]
    r["Left"] = palma_em(ps, "Left", a, S[:3, :3] @ uni(-.93, .12, .30), S[:3, :3] @ uni(.30, -.10, .95), (.80, .10, -.75))
    r["Left"]["braco_roda"] = alivia(ps, "Left")
    dedos(ps, "Left", PUNHO, (0, -26), 40)


# ==========================================================================
# Corpo
# ==========================================================================
def _pes(ps, esq, dir_, fora=(8, 10), calc=(0, 0), joelhos=(0, 0)):
    """Tornozelos em (x, y, dz) m; `calc`: calcanhar no ar (graus); `joelhos`: graus para fora."""
    z = ps.rest["mixamorig:LeftFoot"][2, 3]
    r = {}
    for lado, (x, y, dz), f, k, q in (("Left", esq, fora[0], calc[0], joelhos[0]), ("Right", dir_, fora[1], calc[1], joelhos[1])):
        s, g = PO.LADOS[lado], np.radians(f + q)
        r["Pe_" + lado] = PO.perna(ps, lado, (x, y, z + dz), f, (s * np.sin(g), -np.cos(g), 0), pe_x=k)
    return r


def _tronco(ps, frente=0., direita=0., cabeca=0., lado=0., olha=1.):
    """`frente`: graus para a frente; `direita`: roda para a direita dela; `lado`: dobra para a direita; a cabeça volta `olha` do que o tronco roda."""
    for o, k in (("Spine", .35), ("Spine1", .35), ("Spine2", .30)):
        ps.girar(o, Z, -direita * k), ps.girar(o, X, frente * k), ps.girar(o, Y, -lado * k)
    ps.girar("Neck", X, -frente * .40 + cabeca * .4), ps.girar("Head", X, -frente * .55 + cabeca * .6)
    ps.girar("Neck", Z, direita * .4 * olha), ps.girar("Head", Z, direita * .5 * olha)
    ps.girar("Neck", Y, lado * .3), ps.girar("Head", Y, lado * .3)


def _braco_caido(ps, lado, frente=0., fora=10., dobra=20.):
    s = PO.LADOS[lado]
    ps.girar(lado + "Arm", Y, s * (90 - fora)), ps.girar(lado + "Arm", X, -frente)
    D = ps.delta(lado + "Arm")[:3, :3]
    ps.girar(lado + "ForeArm", unit(np.cross(D @ (X * s), [0, -1., 0])[None])[0], dobra)


# ==========================================================================
# Pano que cai: pontas da capinha, trança, saia
# ==========================================================================
def _bvh(ps, nomes, extra=()):
    p = ps.c.pecas
    ms = [M.Malha(ps.malha(p[k]), p[k].F, sup="?") for k in nomes if k in p]
    return M.juntar([*ms, *extra]).bvh() if ms or extra else None


def _dentro(ps, m, bv, folga, quais, alcance=.16):
    """Quanto (m) os pontos `quais` da malha entram no obstáculo, já com a folga."""
    V = ps.malha(m)[quais]
    pior = 0.
    for v in V:
        q, n, _, d = bv.find_nearest(Vector(v), alcance)
        if q is None:
            continue
        s = float((Vector(v) - q).dot(n))
        if s < folga and d < abs(s) * 1.35 + folga:
            pior = max(pior, folga - s)
    return pior


def _apontar(ps, o, d):
    """Vira a cadeia para que o osso `o` aponte para `d` (mundo) pelo caminho mais curto."""
    n = ps.nome(o)
    a = ps.M[n][:3, 1]
    e = np.cross(a, d)
    if np.linalg.norm(e) > 1e-6:
        ps.girar(o, e, np.degrees(np.arctan2(np.linalg.norm(e), a @ d)))


CHAO_PONTA = ("saia_corpo", "saia_cintura", "cinta", "saia", "calca_E", "calca_D")


def pontas(ps, ergue=(0., 0.), quebra=(0., 0.), abre=4., livre=True, passo=4.):
    """Pontas da capinha: `ergue`: graus acima do prumo, para trás das costas dela; `quebra`: quanto a metade de baixo ainda cai. Depois sobe cada
    uma o que faltar para não entrar na saia, nas costas nem nas pernas."""
    p = getattr(ps.c, "pecas", None)
    tr = ps.delta("Hips")[:3, :3] @ np.array([0, 1., 0])
    tr = unit((tr * [1, 1, 0])[None])[0] if np.linalg.norm(tr[:2]) > .2 else np.array([0, 1., 0])
    rel = {}
    lado_ = np.cross([0, 0, 1.], tr)                         # para a direita dela
    bv = _bvh(ps, CHAO_PONTA) if p and livre and "saia" in p else None
    for k, s in (("E", -1), ("D", 1)):
        i = 0 if k == "E" else 1

        def poe(a, b):
            f = lambda g: unit((np.sin(np.radians(g)) * tr - np.cos(np.radians(g)) * Z + s * lado_ * np.sin(np.radians(abre)))[None])[0]  # noqa: E731
            _apontar(ps, f"sec_ponta_{k}1", f(a)), _apontar(ps, f"sec_ponta_{k}2", f(b))
        a, b = ergue[i], ergue[i] - quebra[i]
        poe(a, b)
        if bv is not None:
            c = ps.c
            sobe = 0.
            for nome in ("capinha", "capinha_nos"):
                m = p[nome]
                w1, w2 = m.W[:, c.i(f"sec_ponta_{k}1")], m.W[:, c.i(f"sec_ponta_{k}2")]
                for _ in range(16):
                    f2, f1 = (_dentro(ps, m, bv, .005, np.where(q)[0]) for q in (w2 > .6, (w1 > .6) & (w2 <= .6)))
                    if max(f1, f2) < .0008:
                        break
                    if f1 > .0008:
                        a += passo * min(1, f1 / .012)
                    b += passo * min(1, max(f1, f2) / .012)
                    sobe = max(sobe, b - ergue[i] + quebra[i])
                    poe(a, b)
            rel[k] = [round(a, 1), round(b, 1)]
    return rel


def tranca(ps, atras=0., lado=0., rigida=.25):
    """Trança a prumo a partir da nuca, desviada `atras` e `lado` graus; sobe o que for preciso para passar por fora da capinha e do canudo."""
    p = getattr(ps.c, "pecas", None)
    if not p or "tranca" not in p:
        return {}
    c = ps.c
    S = ps.delta("Spine2")[:3, :3]
    tr = S @ np.array([0, 1., 0])
    dr = S @ np.array([1., 0, 0])
    r1, r2 = (unit((c.junta_sec[b] - c.junta_sec[a])[None])[0] for a, b in (("sec_tranca_1", "sec_tranca_2"), ("sec_tranca_2", "fim")))
    dh = ps.delta("Head")[:3, :3]
    bv = _bvh(ps, ("capinha", "canudo"))

    def poe(a, b, q):
        # a metade de cima sai da nuca como nasceu, meio com as costas, meio a prumo; a de baixo cai
        g_ = -Z - tr * min(0., -Z @ tr) - S @ Z * .35                    # dobrada para a frente, a trança deita-se nas costas em vez de as furar
        cai = unit((g_ + tr * np.tan(np.radians(min(b, 85))) + dr * np.tan(np.radians(lado)))[None])[0]
        alto = unit((S @ r1 * (1 - rigida) + dh @ r1 * rigida)[None])[0]
        alto = PO.rot(dr, a) @ PO.rot(tr, q) @ alto
        _apontar(ps, "sec_tranca_1", alto), _apontar(ps, "sec_tranca_2", cai)
    a, b = 0., atras
    m = p["tranca"]
    w1, w2 = m.W[:, c.i("sec_tranca_1")], m.W[:, c.i("sec_tranca_2")]
    poe(a, b, lado * .5)
    for _ in range(24):
        f1, f2 = (_dentro(ps, m, bv, .002, np.where(q)[0], .10) for q in ((w1 > .6) & (m.V[:, 2] < 1.265), w2 > .5))
        if max(f1, f2) < .0012:
            break
        if f1 > .0012 and a < 34:
            a += 2.5 * min(1, f1 / .006)
        if f2 > .0012:
            b += 4 * min(1, f2 / .010)
        poe(a, b, lado * .5)
    return {"tranca": [round(a, 1), round(b, 1), round(max(f1, f2) * 1000, 1)]}


def no_colo(ps, desce=0.):
    """Coxas dobradas a mais de 40 graus: o painel de cada lado vai com a coxa dele (giro e posição) e o do meio com a média das duas;
    `desce`: graus que o pano ainda cai sobre a coxa."""
    E, D = ps.delta("LeftUpLeg"), ps.delta("RightUpLeg")
    m = (E + D) / 2
    u, _, v = np.linalg.svd(m[:3, :3])
    m[:3, :3] = u @ v
    for o, mt in (("FE", E), ("FD", D), ("F", m)):
        ps.matriz("sec_saia_" + o, mt @ ps.rest["sec_saia_" + o])
        ps.girar("sec_saia_" + o, ps.delta("Hips")[:3, 0], desce)


def saia_a_prumo(ps):
    """Com a bacia inclinada, os painéis voltam a pender a prumo antes de as pernas os abrirem."""
    D = ps.delta("Hips")[:3, :3]
    v = D @ -Z
    e = np.cross(v, -Z)
    if np.linalg.norm(e) > 1e-4:
        g = np.degrees(np.arctan2(np.linalg.norm(e), v @ -Z))
        for o in PE.SAIA:
            ps.girar(o, e, g)


def fim(c, ps, r, chao=None, erguidas=(0., 0.), quebra=(0., 0.), abre=4., tr=(0., 0.), livre=True, deita=None):
    """Depois do corpo e dos braços, o pano. `chao`: {painel da saia: graus em X}, à mão, quando ela está no chão."""
    for o, g in (chao or {}).items():
        ps.girar("sec_saia_" + o, X, g)
    p = getattr(c, "pecas", None)
    if not chao and p and "saia" in p and "_pernas" in p:
        r["barra"] = PO.soltar_saia(ps, [p["saia"]], [p[k] for k in ("_pernas", "calca_E", "calca_D") if k in p], EIXOS, folga=.006, voltas=40, alav=.06, teto=TETO, centro=(0, PE.CY))
    r["pontas"] = pontas(ps, erguidas, quebra, abre, livre)
    r.update(tranca(ps, *tr) if not deita else {})
    for o, d in (deita or {}).items():                       # no chão, cada cadeia vai para onde o design a deixa
        _apontar(ps, o, uni(*d))
    return ps, r


# ==========================================================================
# As ações
# ==========================================================================
def corpo_parado(c):
    """Tronco 10 graus à frente, joelhos a 12, pé esquerdo 120 adiantado, pés a 240."""
    ps = base(c)
    ps.mover("Hips", np.array([-.006, .022, -.012]))
    ps.girar("Hips", X, 3)
    r = _pes(ps, (.120, -.105, 0), (-.120, .015, 0), (6, 14))
    _tronco(ps, 8, 0, 2)
    ps.girar("Neck", Z, -3), ps.girar("Head", Z, -5)
    return ps, r


KD = dict(lat=(8, 60), frente=(-35, 30), obliqua=25)
PARADA = ((-300, -180, 830), (27, -257, -81))


def parada(c):
    ps, r = corpo_parado(c)
    r.update(faca(ps, *PARADA, fio=(0, -.2, -1), **KD))
    na_correia(ps, r)
    return fim(c, ps, r)


def passo(c):
    """`walk-loop`: contato do passo de 560, tronco 8 à frente; pontas a 10 graus."""
    ps = base(c)
    ps.mover("Hips", np.array([0, 0, -.026]))
    r = _pes(ps, (.080, -.275, .014), (-.080, .270, .090), (4, 6), (-14, 30))
    _tronco(ps, 8, 6)
    r.update(faca(ps, (-300, -200, 850), (.05, -.95, -.30), fio=(0, -.3, -1), **KD))
    na_correia(ps, r)
    return fim(c, ps, r, erguidas=(14, 8), quebra=(4, 4), tr=(6, 4))


def _braco_de_corrida(ps, r, frente, dir_=(.10, .72, -.68)):
    """Braço direito a 90 graus, a faca baixa ao lado, ponta para trás; `frente`: quanto o cotovelo vai à frente (graus)."""
    r.update(faca(ps, frente, dir_, fio=(-.2, -.6, -.75), lat=(8, 42), frente=(-75, 40), obliqua=30, punho=60))


def corrida(c):
    """`run-loop`, contato do pé esquerdo: 300 à frente, tronco 18, joelho de trás a subir; a esquerda na correia; as pontas voam."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.020, -.040]))
    ps.girar("Hips", X, 6)
    r = _pes(ps, (.060, -.300, .012), (-.070, .420, .290), (2, 2), (-10, 72))
    _tronco(ps, 12, 10, -2)
    _braco_de_corrida(ps, r, (-315, -300, 960), (.10, -.80, -.55))
    na_correia(ps, r)
    return fim(c, ps, r, erguidas=(58, 46), quebra=(-6, 10), abre=24, tr=(28, 10))


def voo(c):
    """`run-loop`, no ar: coxa esquerda a 45 à frente, perna direita estendida atrás com o joelho a dobrar."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.020, .014]))
    ps.girar("Hips", X, 6)
    r = _pes(ps, (.060, -.330, .150), (-.065, .480, .270), (2, 2), (-4, 78))
    _tronco(ps, 12, 8, -2)
    _braco_de_corrida(ps, r, (-330, -260, 960), (.10, -.80, -.55))
    na_correia(ps, r)
    return fim(c, ps, r, erguidas=(48, 50), quebra=(10, 0), abre=24, tr=(20, -12))


def apoio(c):
    """`run-loop`, meio do apoio: perna direita debaixo dela, joelho esquerdo a 100 graus e a coxa a vir para a frente; o cotovelo direito atrás."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.010, -.050]))
    ps.girar("Hips", X, 6)
    r = _pes(ps, (.070, .230, .330), (-.055, -.040, 0), (2, 4), (70, 0))
    _tronco(ps, 12, -8, -2)
    _braco_de_corrida(ps, r, (-330, -80, 900), (.06, -.90, -.42))
    na_correia(ps, r)
    return fim(c, ps, r, erguidas=(52, 52), quebra=(0, 0), abre=24, tr=(24, 0))


def arma(c):
    """`attack`, quadro 7: agacha 80, bacia e tronco 25 para a direita; a faca atrás da anca."""
    ps = base(c)
    ps.mover("Hips", np.array([-.020, .020, -.080]))
    ps.girar("Hips", Z, -10), ps.girar("Hips", X, 6)
    r = _pes(ps, (.120, -.105, 0), (-.125, .040, 0), (4, 22))
    _tronco(ps, 14, 16)
    r.update(faca(ps, (-360, -20, 765), (-.45, -.45, -.77), fio=(0, -.8, -.4), lat=(5, 80), frente=(-90, 40), obliqua=30, punho=60))
    na_correia(ps, r)
    return fim(c, ps, r, erguidas=(4, 4), tr=(0, 8))


def golpe(c):
    """`attack`, quadro 13: contacto com o meio da lâmina em (-30, -940, 1266); pé direito 280 à frente, tronco 25 para a esquerda."""
    ps = base(c)
    ps.mover("Hips", np.array([0, -.120, -.050]))
    ps.girar("Hips", Z, 10), ps.girar("Hips", X, 10)
    r = _pes(ps, (.120, .060, .084), (-.100, -.340, 0), (14, 2), (34, 0))
    _tronco(ps, 18, -18)
    r.update(faca(ps, (-130, -780, 1200), (.5, -.8, .33), fio=(.8, -.5, .2)))
    _braco_caido(ps, "Left", -22, 26, 60), dedos(ps, "Left", PUNHO, (0, -26), 40)
    return fim(c, ps, r, erguidas=(24, 34), quebra=(8, 4), tr=(14, 14))


def segue(c):
    """`attack`, quadro 17: a lâmina acaba à esquerda, alta."""
    ps = base(c)
    ps.mover("Hips", np.array([.010, -.110, -.050]))
    ps.girar("Hips", Z, 18), ps.girar("Hips", X, 6)
    r = _pes(ps, (.120, .020, .068), (-.100, -.320, 0), (14, 2), (26, 0))
    _tronco(ps, 10, -30, olha=.9)
    r.update(faca(ps, (200, -560, 1330), (.82, .10, .56), fio=(.5, .2, .8)))
    _braco_caido(ps, "Left", -26, 34, 50), dedos(ps, "Left", PUNHO, (0, -26), 40)
    return fim(c, ps, r, erguidas=(30, 18), quebra=(4, 10), tr=(8, 26))


def dano(c):
    """`hit`: dobra-se para a direita, sobre o golpe, e salta 60 para trás com os dois pés."""
    ps = base(c)
    ps.mover("Hips", np.array([.020, .075, -.045]))
    ps.girar("Hips", X, 6)
    r = _pes(ps, (.120, -.040, .054), (-.120, .085, .050), (6, 12), (20, 18))
    _tronco(ps, 16, 8, 6, lado=16)
    r.update(faca(ps, (-290, -250, 800), (.10, -.86, -.45), fio=(0, -.3, -1), **LIVRE))
    na_correia(ps, r)
    return fim(c, ps, r, erguidas=(10, 22), tr=(0, -14))


def alerta(c):
    """`alert`, quadro 13: baixa-se para a partida: bacia a 640, pé direito 420 atrás, tronco 45, mão esquerda quase no chão, faca recolhida atrás."""
    ps = base(c)
    ps.mover("Hips", np.array([.0, .010, -.205]))
    ps.girar("Hips", X, 26)
    r = _pes(ps, (.110, -.150, 0), (-.110, .330, .110), (6, 8), (0, 48), (6, 6))
    _tronco(ps, 24, 6, -6)
    r["Left"] = palma_em(ps, "Left", (.150, -.430, .500), uni(-.10, -.35, -.93), uni(-.92, .10, .05), (.75, .55, .25))
    dedos(ps, "Left", SOLTA, (6, -8))
    r.update(faca(ps, (-350, 20, 700), (-.40, -.30, -.86), fio=(0, -.8, -.4), lat=(0, 90), frente=(-120, 20), obliqua=30, punho=60))
    return fim(c, ps, r, erguidas=(46, 34), quebra=(12, 6), tr=(10, 6))


def cabeca(c, lado=1):
    """Prova da gola e da trança: cabeça a 40 graus para um lado e 25 para baixo."""
    ps, r = corpo_parado(c)
    ps.girar("Neck", Z, 16 * lado), ps.girar("Head", Z, 24 * lado)
    D = ps.delta("Head")[:3, :3]
    ps.girar("Neck", D @ X, 10), ps.girar("Head", D @ X, 15)
    r.update(faca(ps, *PARADA, fio=(0, -.2, -1), **KD))
    na_correia(ps, r)
    return fim(c, ps, r)


def erguidos(c):
    """Prova: os dois braços 48 graus acima da T-pose."""
    ps = base(c)
    ps.girar("LeftShoulder", Y, -14), ps.girar("RightShoulder", Y, 14)
    ps.girar("LeftArm", Y, -48), ps.girar("RightArm", Y, 48)
    ps.local("LeftForeArm", 25), ps.local("RightForeArm", 25)
    return fim(c, ps, segura(ps))


def ajoelhada(c):
    """`death`, quadros 21 a 25: joelho direito no chão, mão esquerda a apoiar; a faca já caiu à direita, à frente."""
    ps = base(c)
    kz = ps.rest["mixamorig:LeftLeg"][2, 3]
    ps.mover("Hips", np.array([0, .10, -(kz - .062) - .095]))
    for lado, s, a, k in (("Right", -1, -30, 119), ("Left", 1, -34, 122)):
        ps.girar(lado + "UpLeg", X, a), ps.girar(lado + "Leg", X, k), ps.girar(lado + "Foot", X, 82), ps.girar(lado + "UpLeg", Z, 10 * s)
    ps.girar("Hips", X, 52)
    for lado in ("Left", "Right"):
        ps.girar(lado + "UpLeg", X, -52)
    _tronco(ps, 40, -10, 22)
    Oe, Od = ps.cabeca("LeftArm"), ps.cabeca("RightArm")
    r = {"Left": palma_em(ps, "Left", (Oe[0] + .03, Oe[1] - .10, .024), uni(-.10, -.99, 0), uni(-.99, .10, 0), (.9, .3, .2)), "Right": palma_em(ps, "Right", (Od[0] - .09, Od[1] - .16, Od[2] - .33), uni(.10, -.70, -.70), uni(.95, -.10, .25), (-.9, .4, .1))}
    dedos(ps, "Left", CHAPA, (6, -8)), dedos(ps, "Right", SOLTA, (6, -8))
    larga(ps, (-440, -760, 16), (-.35, -.93, 0))
    no_colo(ps, 4)
    for o, g in (("FE", -11), ("FD", 11)):                   # de joelhos, a saia abre para os lados
        ps.girar("sec_saia_" + o, Y, g)
    return fim(c, ps, r, chao={"T": -34}, erguidas=(56, 50), tr=(0, 24))


def deitada(c):
    """`death`, repouso: peito no chão, cara virada para a esquerda, ancas tombadas para a direita, pernas juntas e dobradas para esse lado."""
    ps = base(c)
    ps.girar("Hips", X, 90)                                  # de bruços, a cabeça para -Y
    ps.girar("Hips", Y, -78)                                 # as ancas rolam: o lado direito fica no chão, o esquerdo por cima
    for o, k in (("Spine", 23), ("Spine1", 22), ("Spine2", 21)):
        ps.girar(o, Y, k)
    R_ = ps.delta("Hips")[:3, :3]
    fr, la = R_ @ np.array([0, -1., 0]), R_ @ X
    for lado, a, k, q in (("Right", 36, 78, -2), ("Left", 46, 82, 13)):
        ps.girar(lado + "UpLeg", la, -a), ps.girar(lado + "Leg", la, k), ps.girar(lado + "Foot", la, 30), ps.girar(lado + "UpLeg", fr, -q)
    ps.mover("Hips", np.array([0, 0, -ps.cabeca("Hips")[2] + .190]))
    ps.girar("Neck", Y, -26), ps.girar("Head", Y, -44)
    Oe, Od = ps.cabeca("LeftArm"), ps.cabeca("RightArm")
    r = {"Left": palma_em(ps, "Left", (Oe[0] + .17, Oe[1] - .20, .024), uni(-.25, -.97, 0), uni(-.97, .25, 0), (1, .5, .1)),
         "Right": palma_em(ps, "Right", (Od[0] - .20, Od[1] - .34, .024), uni(-.10, -.99, 0), uni(.99, -.10, 0), (-1, .5, .1))}
    dedos(ps, "Left", CHAPA, (6, -8)), dedos(ps, "Right", SOLTA, (6, -8))
    larga(ps, (-470, -980, 16), (-.35, -.93, 0))
    no_colo(ps, 4)
    for o, g in (("FD", -20), ("F", -4), ("FE", 12)):        # a barra é mais larga que a anca: o lado de baixo sobe para o chão, o de cima cai nas pernas
        ps.girar("sec_saia_" + o, Y, g)
    S = ps.delta("Spine2")[:3, :3]
    b = S @ -Z                                               # ao longo das costas, para as ancas
    b = b * [1, 1, 0]
    return fim(c, ps, r, chao={"T": 8}, livre=False, deita={"sec_ponta_E1": b + [.52, 0, .11], "sec_ponta_E2": b + [.84, 0, -.24], "sec_ponta_D1": b + [-.34, 0, -.03], "sec_ponta_D2": b + [-.60, 0, -.22], "sec_tranca_1": (.62, -.55, -.10), "sec_tranca_2": (.30, -.80, -.50)})


POSES = {"parada": parada, "passo": passo, "corrida": corrida, "voo": voo, "apoio": apoio, "arma": arma, "golpe": golpe, "segue": segue, "dano": dano, "alerta": alerta, "cabeca": cabeca,
         "cabeca_dir": lambda c: cabeca(c, -1), "erguidos": erguidos, "ajoelhada": ajoelhada, "deitada": deitada}
