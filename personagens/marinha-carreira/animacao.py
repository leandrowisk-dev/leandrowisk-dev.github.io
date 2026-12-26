"""Animações da Marinha (setor Animador): sete ações a 30 fps, iguais nas duas versões. Código comum em ../camponeses/comum/animacao.py.

    python3 personagens/marinha-carreira/animacao.py base TRAB                 # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py bracos TRAB [ação ...]                                     # ombro, cotovelo e punho dentro do alcance humano
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py saltos TRAB [ação ...]                                     # quanto cada junta e cada pano anda por quadro
    ... animacao.py contorno TRAB [ação ...]                                   # quanto muda o contorno a 42 graus, na leve
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final

Os braços dela vão pelas juntas (ombro, cotovelo, punho), nunca por um caminho da mão: entre duas poses humanas o caminho também é. A faca é rígida na mão
direita, com a pega da pose parada, em todos os quadros; só a `death` a larga. Pontas da capinha e trança são cordas de dois troços com peso, vento e atraso (`cordas`).
"""
import math
import os
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402
from scipy.interpolate import CubicSpline  # noqa: E402

import modelo as X  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
from comum import animacao as A, articulado as AR  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, tr, vez  # noqa: E402

RASCUNHO = "SEM_PANO" in os.environ
PROVADAS = ("parada", "passo", "corrida", "voo", "apoio", "arma", "golpe", "segue", "dano", "alerta", "ajoelhada", "deitada")
VEL = {"walk-loop": 1.29, "run-loop": 3.6}
SAIA, PERNAS = ["saia"], ["calca_E", "calca_D"]
DEDOS = [f"Hand{d}{k}" for d in ("Thumb", "Index", "Middle", "Ring", "Pinky") for k in (1, 2, 3)]
PARADO = dict(quadril=(-.006, .022, -.012), quadril_r=(3, 0, 0), sp0=(2.8, 0, 0), sp1=(2.8, 0, 0), sp2=(2.4, 0, 0), pesc=(-2.4, 0, -3), cabeca=(-3.2, 0, -5), peL=(.120, -.105), peR=(-.120, .015), girL=6, girR=14)
LA = dict(ar=.92, k=dict(atrito=15., amassa=30., toca=300000., chao=220000., piso=.010, escala_armado=.8, lim_d=.12), passos=5)              # lã de meia roda: abre com a coxa e volta logo


def base_extra(c):
    """A faca na T-pose, no referencial de quem a fez, e as poses provadas pelo Modelador."""
    d = {}
    for k in PROVADAS:
        ps, _ = PZ.POSES[k](c)
        d |= {f"P_{k}|{o}": ps.delta(o) for o in ps.n}
    return d | {"arma0": np.array(c.arma0)}


# ==========================================================================
# Braços pelas juntas, faca rígida na mão
# ==========================================================================
class Cena(A.Cena):
    def __init__(self, ficha, trab):
        self.margem = (0, 0)
        super().__init__(ficha, trab)
        p = {k.split("|")[1]: v for k, v in self.base.items() if k.startswith("P_parada|")}
        self.pega = np.linalg.inv(p[P + "RightHand"]) @ p["sec_arma"]            # da mão para a faca
        p1 = {k: v[None] for k, v in p.items()}
        self.x0 = {l: junta_de(self, p1, l, 1) for l in A.LADOS}
        R = self.pega[:3, :3]
        self.na_mao = np.stack([R @ [0, -1., 0], R @ [-1., 0, 0]])               # lâmina e fio, vistos da mão

    def bracos(self, C, *a, **k):
        return {l: np.zeros((C.T, 3)) for l in A.LADOS}

    def alcancar(self, C, b, *a, **k):
        return b

    def montar(self, C, b):
        M, _, rel = self.corpo(C)
        xs = {}
        for l in A.LADOS:
            xs[l] = trilho(self, M, C, l)
            C.fica = {**getattr(C, "fica", {}), l: xs[l]}
            poe_braco(self, M, l, xs[l])
            dedos(self, M, C, l)
        M["sec_arma"] = M[P + "RightHand"] @ self.pega
        if hasattr(C, "arma_livre"):
            C.arma_livre(self, M)
        if not hasattr(self, "x_idle"):
            self.x_idle = xs
        return M, rel

    def acao(self, C, entra=3, sai=8, **k):
        self.idle()
        self.margem = (entra, sai)
        try:
            return super().acao(C, entra=entra, sai=sai, **k)
        finally:
            self.margem = (0, 0)


def junta_de(c, M, l, q):
    """(8,): quaternion do úmero no peito e cotovelo, antebraço e punho (graus / 60) do braço no quadro q."""
    Ru, an = AR._da_pele(c, M, l, q)
    return np.r_[quat(Ru[None])[0], an / 60]


def mao_da_faca(c, lam, fio):
    """Dedos e palma da direita para a lâmina ir em `lam` com o fio para `fio`."""
    b = lambda a, f: A.base(np.asarray(a, float), np.asarray(f, float))  # noqa: E731
    D = b(lam, fio) @ b(*c.na_mao).T
    return D @ [-1., 0, 0], D @ [0, 0, -1.]


def chave(c, M, l, q, al, ant):
    """Uma pose-chave do braço. None = parada; (8,) = juntas prontas; dict = alvo de `articulado` (com `lam` e `fio` para a faca)."""
    if al is None:
        return c.x0[l]
    if isinstance(al, np.ndarray):
        return al
    if isinstance(al, tuple):                                                    # (frente, fora, roda, dobra, prona, flete, desvia) no peito
        return braco_fk(l, *al)[0]
    al = dict(al)
    if "lam" in al:
        al["ded"], al["pal"] = mao_da_faca(c, al.pop("lam"), al.pop("fio", (0, -.3, -1)))
    al.setdefault("vira", 2.2)
    if al.pop("segue", "U" not in al):
        al |= {k: v for k, v in AR._partida(l, A.de_quat(ant[:4]), ant[4:] * 60).items() if k not in al}
    al.setdefault("cot", .02), al.setdefault("pulso", .02)
    Ru, an = AR._resolve(c, M, l, q, al)
    x = np.r_[quat(Ru[None])[0], an / 60]
    if os.environ.get("VE"):
        E_ = AR._pose(c, {k_: M[k_][int(round(q)) - 1:int(round(q))] for k_ in (P + "Spine2", P + l + "Shoulder")}, l, M[P + "Spine2"][int(round(q)) - 1:int(round(q))], Ru[None], [np.array([v_]) for v_ in an])
        print(f"   {l} {q:.1f}: cotovelo {E_['E'][0].round(3).tolist()} palma {E_['G'][0].round(3).tolist()} lâmina {(E_['Rh'][0] @ c.na_mao[0]).round(2).tolist()} dobra {an[0]:.0f} prona {an[1]:.0f} flete {an[2]:.0f} desvia {an[3]:.0f}")
    return x


def trilho(c, M, C, l):
    """(T, 8): as juntas do braço em cada quadro. `C.braco[l]`: (T, 8) já feito ou [(quadro, chave)]; sem nada, o braço da parada."""
    ks, T = getattr(C, "braco", {}).get(l), C.T
    if ks is None:
        x = np.tile(c.x0[l], (T, 1))
    elif isinstance(ks, np.ndarray):
        x = ks.copy()
    else:
        v, ant = [], c.x0[l]
        for q, al in ks:
            ant = chave(c, M, l, q, al, ant)
            ant = np.r_[ant[:4] * (-1 if v and v[-1][:4] @ ant[:4] < 0 else 1), ant[4:]]
            v.append(ant)
        if C.ciclos:
            v[-1] = v[0]
            x = CubicSpline([k[0] for k in ks], np.array(v), bc_type="periodic")(np.arange(1, T + 1))
        else:
            x = np.stack([C.curva(*[(k[0], u[j]) for k, u in zip(ks, v)]) for j in range(8)], -1)
    if hasattr(C, "treme") and l in C.treme:
        x = x + C.treme[l]
    e, s = c.margem
    if hasattr(c, "x_idle") and (e or s > 0):
        I, q = c.x_idle[l], np.arange(T)
        n = len(I) - 1
        w = (1 - suave(0, e, q))[:, None]
        x = x + w * (I[q % n] - c.x0[l])
        if s > 0:
            w = suave(T - 1 - s, T - 1, q)[:, None]
            x = x * (1 - w) + w * I[(q - (T - 1)) % n]
    return np.c_[A.nrm(x[:, :4]), x[:, 4:]]


def poe_braco(c, M, l, x, limite=38.):
    r = AR._pose(c, M, l, M[P + "Spine2"], A.de_quat(x[:, :4]), [x[:, j] * 60 for j in range(4, 8)])
    D = r["Arm"][:, :3, :3]                                                      # o que o úmero roda sobre si além de `limite` passa para o antebraço: senão a capinha torce no ombro
    q = quat(tr(M[P + "Spine2"][:, :3, :3]) @ D)
    g = np.degrees(2 * np.arctan2(q[:, 1], q[:, 0]))
    g = np.degrees(np.unwrap(np.radians((g + 180) % 360 - 180)))
    sobra = np.sign(g) * np.log1p(np.exp((np.abs(g) - limite) / 5)) * 5 * .8
    e = vez(D, np.array([1., 0, 0]))
    o = A.apl(r["Arm"], c.m.cab[P + l + "Arm"])[:, 0]
    R = A.eixo_ang(e, -sobra) @ D
    M[P + l + "Arm"] = A.afim(R, o - vez(R, c.m.cab[P + l + "Arm"]))
    M[P + l + "ForeArm"], M[P + l + "Hand"] = r["ForeArm"], r["Hand"]


def mao_no_chao(c, M, C, l, x, folga=.002, voltas=16):
    """O corpo assenta pelos joelhos; onde a mão ou a manga furaria o chão, é o braço que cede: cotovelo, ombro e punho, o menos possível, sem saltos."""
    suf = "E" if l == "Left" else "D"
    pec, d, eps = [f"mao_{suf}", f"manga_{suf}"], np.zeros((C.T, 5)), 3 / 60
    peso = np.array([1., 1., .5, 1.3, .8])                                       # úmero (3 eixos no peito), cotovelo, punho; em unidades de 60 graus

    def poe(d):
        g = d[:, :3] * np.pi / 3
        a = np.linalg.norm(g, axis=1)
        R = A.eixo_ang(np.where(a[:, None] > 1e-9, g / np.maximum(a, 1e-9)[:, None], [1., 0, 0]), np.degrees(a)) @ A.de_quat(x[:, :4])
        y = np.c_[quat(R), x[:, 4:]]
        y[:, 4], y[:, 6] = np.clip(x[:, 4] + d[:, 3], 6 / 60, 138 / 60), np.clip(x[:, 6] + d[:, 4], -74 / 60, 60 / 60)
        poe_braco(c, M, l, y)
        dedos(c, M, C, l)
        return c.mais_baixo(M, pec) - folga
    for v in range(voltas):
        z = poe(d)
        falta = np.clip(-z, 0, .05)
        if falta.max() < .002:
            break
        J = np.stack([(poe(d + eps * np.eye(5)[j]) - z) / eps for j in range(5)], 1) * peso
        d = d + J * peso * (falta / ((J ** 2).sum(1) + .004))[:, None]
        if v < voltas - 4:
            d = A.gauss(d, .7)
    z = poe(d)
    print(f"   {l}: o braço cede no chão até (graus)", np.abs(d * 60).max(0).round().astype(int).tolist(), "; sobra (mm)", round(float(z.min() * 1000), 1))


def dedos(c, M, C, l):
    """Dedos das poses provadas: `C.dedos[l]` = [(quadro, pose)]. Sem nada, a da parada (faca na direita, correia na esquerda)."""
    ks = getattr(C, "dedos", {}).get(l, [(1, "parada")])
    hd, T = P + l + "Hand", C.T
    for d in DEDOS:
        n = P + l + d
        pai = c.m.pai[n]
        L = [c.base[f"P_{t}|{pai}"][:3, :3].T @ c.base[f"P_{t}|{n}"][:3, :3] for _, t in ks]
        R = np.broadcast_to(L[0], (T, 3, 3))
        for (a, _), (b, _), Rb in zip(ks, ks[1:], L[1:]):
            R = A.slerp(R, np.broadcast_to(Rb, (T, 3, 3)), suave(a, b, np.arange(1, T + 1)))
        R = M[pai][:, :3, :3] @ R
        o = A.apl(M[pai], c.m.cab[n])[:, 0]
        M[n] = A.afim(R, o - vez(R, c.m.cab[n]))
    assert hd in M


def braco_fk(l, frente, fora, roda, dobra, prona=0., flete=0., desvia=0.):
    """(T, 8) de ângulos no referencial do peito: `frente` e `fora` graus do úmero a partir do pendurado."""
    s = A.LADOS[l]
    a = np.broadcast_arrays(*[np.atleast_1d(np.asarray(v, float)) for v in (frente, fora, roda, dobra, prona, flete, desvia)])
    f, o = np.radians(a[0]), np.radians(a[1])
    U = np.stack([s * np.sin(o), -np.sin(f) * np.cos(o), -np.cos(f) * np.cos(o)], -1)
    q = quat(AR.umero(U, a[2], s))
    return np.c_[q, np.stack(a[3:], -1) / 60]


# ==========================================================================
# Pontas da capinha e trança: cordas de dois troços
# ==========================================================================
CORDAS = {
    "E": dict(o=("sec_ponta_E1", "sec_ponta_E2"), pai="Spine2", pecas=("capinha", "capinha_nos"), toca=("saia_corpo", "saia_cintura", "cinta", "saia", "calca_E", "calca_D", "manga_E"), folga=.005, teto=58., lado=1, sobe=40.),
    "D": dict(o=("sec_ponta_D1", "sec_ponta_D2"), pai="Spine2", pecas=("capinha", "capinha_nos"), toca=("saia_corpo", "saia_cintura", "cinta", "saia", "calca_E", "calca_D", "manga_D"), folga=.005, teto=32., lado=-1, sobe=40.),
    "T": dict(o=("sec_tranca_1", "sec_tranca_2"), pai="Head", pecas=("tranca",), toca=("capinha", "canudo"), folga=.002, teto=75., lado=0, sobe=22.)}


def _bvh(m, V, pecas):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(V.tolist(), m.tris(*[p for p in pecas if p in m.peca]).tolist())


def _pele(c, m, M, t):
    """Malha do quadro t, guardada enquanto se resolvem as cordas da mesma ação."""
    k = (id(M), m.versao, t)
    if k not in c.guardado:
        c.guardado[k] = m.pele(M, t)
    return c.guardado[k]


def _limita(d, eixo, g):
    """`d` a no máximo `g` graus de `eixo` (unitários)."""
    c = float(np.clip(d @ eixo, -1, 1))
    if c >= math.cos(math.radians(g)):
        return d
    p = d - eixo * c
    p /= max(np.linalg.norm(p), 1e-9)
    return eixo * math.cos(math.radians(g)) + p * math.sin(math.radians(g))


def corda(c, M, k, ciclo, vento, rufla=None, passos=10, k_ar=1.05, freio=3.2):
    """(T, 2, 3): direções dos dois troços no mundo. Pivô preso ao corpo, peso no nó, ar que arrasta, e o corpo e a saia por baixo."""
    d_, m, T = CORDAS[k], c.m, len(M[P + "Hips"])
    o1, o2 = d_["o"]
    c0, c1, c2 = m.cab[o1], m.cab[o2], m.cauda[o2]
    L1, L2 = np.linalg.norm(c1 - c0), np.linalg.norm(c2 - c1)
    pai, S = M[P + d_["pai"]], M[P + "Spine2"][:, :3, :3]
    piv = A.apl(pai, c0)[:, 0]
    baixo, tras = -S[:, :, 2], S[:, :, 1]
    n = T - 1
    seq = (list(range(n)) * 6 if ciclo else [0] * 25 + list(range(T)))
    q = np.arange(T)
    sp = CubicSpline(q, piv, bc_type="periodic") if ciclo else CubicSpline(q, piv, bc_type="clamped")
    if ciclo:
        piv[-1] = piv[0]
    r1 = A.nrm(c1 - c0)
    guia = A.nrm(vez(S, r1) * .75 + vez(pai[:, :3, :3], r1) * .25) if k == "T" else None
    arv = {}

    def obst(t):
        if t not in arv:
            arv[t] = _bvh(m, _pele(c, m, M, t), d_["toca"])
        return arv[t]
    x1, x2 = piv[0] + (guia[0] if k == "T" else np.array([0, .1, -1.])) * L1, None
    x2 = x1 + np.array([0, 0, -1.]) * L2
    v1, v2 = np.zeros(3), np.zeros(3)
    dt, out = 1 / A.FPS / passos, np.zeros((T, 2, 3))
    volta = np.zeros((2, n, 2, 3))                                               # as duas últimas voltas do ciclo: uma acaba na outra
    g = np.array([0, 0, -9.8])
    from mathutils import Vector
    for i, t in enumerate(seq):
        ant = seq[i - 1] if i else t
        for s in range(1, passos + 1):
            f = s / passos
            tt = ant + ((t - ant) % n if ciclo else t - ant) * f
            p0 = sp(tt % n if ciclo else tt)
            mix = lambda a: a[ant] * (1 - f) + a[t] * f  # noqa: E731, B023
            w, bx, tz, lat = mix(vento), A.nrm(mix(baixo)), A.nrm(mix(tras)), A.nrm(mix(S[:, :, 0]))
            if rufla is not None:
                w = w + mix(rufla)
            ac = []
            for v in (v1, v2):
                vr = w - v
                ac.append(g + k_ar * np.linalg.norm(vr) * vr - freio * v)
            d1 = A.nrm(x1 - p0)
            ac[1] = ac[1] + 60 * (x1 + d1 * L2 - x2) * (.35 if k != "T" else .15)
            if k == "T":
                ac[0] = ac[0] * .3 + 900 * (p0 + A.nrm(mix(guia)) * L1 - x1) - 22 * v1
            n1, n2 = x1 + v1 * dt + ac[0] * dt * dt, x2 + v2 * dt + ac[1] * dt * dt
            e1, e2 = np.zeros(3), np.zeros(3)
            for _ in range(3):
                d1 = _limita(A.nrm(n1 - p0), bx, d_["teto"]) if k != "T" else A.nrm(n1 - p0)
                if k != "T" and d1 @ tz < .02:                                   # nunca dentro das costas
                    d1 = A.nrm(d1 + tz * (.02 - d1 @ tz))
                n1 = p0 + d1 * L1
                d2 = _limita(A.nrm(n2 - n1), d1, 60. if k == "T" else 34.)
                if k != "T":                                                     # as duas pontas não se cruzam
                    x_ = lat * d_["lado"]
                    d1, d2 = (A.nrm(d + x_ * max(0., -.04 - d @ x_)) for d in (d1, d2))
                    n1 = p0 + d1 * L1
                n2 = n1 + d2 * L2
                b = obst(t if f > .5 else ant)
                for a_, w1, w2 in ((n1, 1., 0.), ((n1 + n2) / 2, .5, .5), (n2, 0., 1.)):
                    h = b.find_nearest(Vector(a_), .13)
                    if h[0] is None:
                        continue
                    s_ = float((Vector(a_) - h[0]).dot(h[1]))
                    if s_ < .012 and h[3] < abs(s_) * 1.35 + .012:
                        e = np.array(h[1]) * (.012 - s_)
                        n1, n2 = n1 + e * w1, n2 + e * w2
                        e1, e2 = e1 + e * w1, e2 + e * w2
                for a_ in (n1, n2):
                    a_[2] = max(a_[2], .018)
            v1, v2 = np.clip((n1 - x1 - .97 * e1) / dt, -6, 6), np.clip((n2 - x2 - .97 * e2) / dt, -6, 6)   # o encosto afasta, não atira
            x1, x2 = n1, n2
        if ciclo and i >= len(seq) - 2 * n:
            volta[(i - (len(seq) - 2 * n)) // n, t] = A.nrm(x1 - p0), A.nrm(x2 - x1)
        elif not ciclo and i >= len(seq) - T:
            out[t] = A.nrm(x1 - p0), A.nrm(x2 - x1)
    if ciclo:
        w = suave(n * .45, n, np.arange(n))[:, None, None]
        out[:-1] = A.nrm(volta[1] * (1 - w) + volta[0] * w)
        out[-1] = out[0]
    return out


def _curto(a, b):
    """Giro mais curto de a (T, 3) para b (T, 3)."""
    return AR._curto(A.nrm(a), A.nrm(b))


def poe_corda(c, M, k, D):
    d_ = CORDAS[k]
    o1, o2 = d_["o"]
    pai = M[P + d_["pai"]]
    r = [A.nrm(c.m.cab[o2] - c.m.cab[o1]), A.nrm(c.m.cauda[o2] - c.m.cab[o2])]
    ant = pai
    for o, r_, d in zip((o1, o2), r, (D[:, 0], D[:, 1])):
        R = _curto(vez(ant[:, :3, :3], np.broadcast_to(r_, d.shape)), d) @ ant[:, :3, :3]
        p = A.apl(ant, c.m.cab[o])[:, 0]
        ant = M[o] = A.afim(R, p - vez(R, c.m.cab[o]))


def desenterra(c, M, k, D, ciclo, peso=None):
    """Malha contra malha, nas duas versões: cada troço sobe (para longe das costas) o que faltar, com curva lisa no tempo."""
    from mathutils import Vector
    d_, T = CORDAS[k], len(D)
    o1, o2 = d_["o"]
    S = M[P + "Spine2"][:, :3, :3]
    tras = S[:, :, 1]
    G, sobra = np.zeros((T, 2)), np.zeros(T)
    mundo = []
    for m in (c.m, c.leve):
        i1, i2 = m.ossos.index(o1), m.ossos.index(o2)
        v = m.verts(*d_["pecas"])
        W = m.W[v]
        v, W = v[(W[:, i1] + W[:, i2]) > .6], None
        if k == "T":
            v = v[m.V[v][:, 2] < 1.265]
        b2 = m.W[v][:, i2] > .5
        mundo.append((m, v, b2, [_bvh(m, _pele(c, m, M, t), d_["toca"]) for t in range(T)]))

    def gira(d, t, g):
        e = np.cross(d, tras[t])
        n = np.linalg.norm(e)
        return d if n < 1e-6 else A.eixo_ang(e / n, np.array(min(g, math.degrees(math.asin(min(n, 1.))) if d @ tras[t] > 0 else 90.))) @ d
    pai = M[P + d_["pai"]]
    r = [A.nrm(c.m.cab[o2] - c.m.cab[o1]), A.nrm(c.m.cauda[o2] - c.m.cab[o2])]
    D0, Lt = D.copy(), np.zeros(T)

    def lado(d, t, g):
        return A.eixo_ang(tras[t], np.array(float(g))) @ d

    def fundo(t, a, b):
        d1, d2 = gira(D[t, 0], t, a), gira(D[t, 1], t, b)
        N, ant = {}, pai[t]
        for o, r_, d in zip((o1, o2), r, (d1, d2)):
            R = _curto((ant[:3, :3] @ r_)[None], d[None])[0] @ ant[:3, :3]
            X_ = np.eye(4)
            X_[:3, :3], X_[:3, 3] = R, ant[:3, :3] @ c.m.cab[o] + ant[:3, 3] - R @ c.m.cab[o]
            N[o] = ant = X_
        f = [0., 0.]
        for m, v, b2, bv in mundo:
            Q = m.pele({**{o: M[o][t:t + 1] for o in M}, **{o: x[None] for o, x in N.items()}}, 0, v)
            for p, q2 in zip(Q, b2):
                h = bv[t].find_nearest(Vector(p), .16)
                if h[0] is None:
                    continue
                s = float((Vector(p) - h[0]).dot(h[1]))
                if s < d_["folga"] and h[3] < abs(s) * 1.35 + d_["folga"]:
                    f[int(q2)] = max(f[int(q2)], d_["folga"] - s)
        return f
    for t in range(T - 1 if ciclo else T):
        h = []
        for g in ((0, 8, 16, 24, -8, -16, 32) if k == "T" else (0,)):                         # a trança também foge para o lado baixo do canudo (a direita dela)
            D[t] = [lado(D0[t, 0], t, g), lado(D0[t, 1], t, g)]
            a = b = 0.
            for _ in range(16):
                f1, f2 = fundo(t, a, b)
                h.append((max(f1, f2), a, b, g))
                if max(f1, f2) < .001:
                    break
                if f1 > .001:
                    a = min(a + 4 * min(1, f1 / .012), d_["sobe"])
                b = min(b + 4 * min(1, max(f1, f2) / .012), 60)
            if min(x[0] for x in h) < .0025:
                break
        pior = min(x[0] for x in h)                                              # o que subir mais já não resolve não se sobe
        x = next(x for x in h if x[0] <= pior + .002)
        G[t], Lt[t], sobra[t] = x[1:3], x[3], pior
    if ciclo:
        G[-1], Lt[-1], D0[-1] = G[0], Lt[0], D0[0]
    Lt = A.gauss(Lt, 2.5, ciclo) * (1 if peso is None else peso)
    D = np.array([[lado(D0[t, 0], t, Lt[t]), lado(D0[t, 1], t, Lt[t])] for t in range(T)])
    G = np.stack([A.envelope(G[:, j], 1, 1.1, ciclo) for j in range(2)], 1)
    if peso is not None:
        G = G * peso[:, None]
    N = np.array([[gira(D[t, 0], t, G[t, 0]), gira(D[t, 1], t, G[t, 1])] for t in range(T)])
    if os.environ.get("VE"):
        print("   ", k, "entra (mm)", np.round(sobra * 1000).astype(int).tolist(), "sobe", np.round(G[:, 1]).astype(int).tolist(), "lado", np.round(Lt).astype(int).tolist())
    return A.nrm(N), G.max(0).round(1), round(float(sobra.max()) * 1000, 1)


def cordas(c, M, ciclo=False, vento=None, rufla=None, entra=3, sai=6, quais="EDT"):
    """Escreve pontas e trança, depois da saia."""
    T = len(M[P + "Hips"])
    S = M[P + "Spine2"][:, :3, :3]
    v0 = np.zeros((T, 3)) if vento is None else np.broadcast_to(vento, (T, 3))
    if RASCUNHO:
        for k in quais:
            for o in CORDAS[k]["o"]:
                M[o] = M[P + CORDAS[k]["pai"]].copy()
        return
    guarda, c.guardado = {}, {}
    for d_ in CORDAS.values():
        for o in d_["o"]:
            M.setdefault(o, M[P + d_["pai"]].copy())
    for k in quais:
        D = corda(c, M, k, ciclo, v0 + ((rufla or {}).get("abre", 0) * CORDAS[k]["lado"]) * np.array([1., 0, 0]), (rufla or {}).get(k))
        D = A.nrm(A.gauss(D.reshape(T, 6), .7, ciclo).reshape(T, 2, 3))
        w = np.ones(T)
        if not ciclo and hasattr(c, "corda_idle"):
            q, I = np.arange(T), c.corda_idle[k]
            n = len(I) - 1
            w = suave(0, entra, q) * (1 - suave(T - 1 - sai, T - 1, q) if sai > 0 else 1)
            j = np.where(q < T / 2, q % n, (q - (T - 1)) % n)
            D = A.nrm(np.einsum("tab,tkb->tka", S, I[j]) * (1 - w)[:, None, None] + D * w[:, None, None])
        D, g, s = desenterra(c, M, k, D, ciclo, None if ciclo else w)
        poe_corda(c, M, k, D)
        a = np.degrees(np.arccos(np.clip(-D[..., 2], -1, 1)))
        print(f"   corda {k}: do prumo {a[:, 0].min():.0f} a {a[:, 0].max():.0f} e {a[:, 1].min():.0f} a {a[:, 1].max():.0f} graus; subiu {g}; entra {s} mm")
        guarda[k] = np.einsum("tba,tkb->tka", S, D)
    if ciclo and not hasattr(c, "corda_idle"):
        c.corda_idle = guarda


# ==========================================================================
# Queda: pontas e trança caem com ela e ficam pousadas; o joelho debaixo da saia
# ==========================================================================
LARGA = 20                                                                       # último quadro em que as cordas ainda são as de `cordas`
TOCA_QUEDA = ("cabeca", "cabelo", "mao_E", "mao_D", "manga_E", "manga_D", "saia_corpo", "saia_cintura", "cinta", "saia", "calca_E", "calca_D", "sapato_E", "sapato_D", "canudo", "correia", "capinha")
# mola: (rigidez, arrasto) por segundo; raio do pano (m); fora: peças onde a raiz nasce; dobra: máximo no nó do meio (graus); assenta: folga por baixo do fim e do meio (m);
# cai: para onde cada troço pende, no mundo, por quadro (de gatas do 24 ao 32, deitada do 37 em diante)
QUEDA = {
    "E": dict(mola=(300., 22.), raio=.012, fora=("capinha",), dobra=70., assenta=(.004, .012), cai=[(20, (.02, .9, .1), (.05, .8, -.3)), (24, (.04, .24, -.12), (.12, .13, -.22)), (31, (.04, .24, -.12), (.12, .13, -.22)), (34, (.085, .235, -.05), (.12, .2, -.12)), (37, (.096, .235, .055), (.11, .255, -.03))]),
    "D": dict(mola=(190., 15.), raio=.012, fora=("capinha",), dobra=70., assenta=(.004, .060), cai=[(20, (-.02, .9, 0), (-.05, .8, -.3)), (24, (-.05, .18, -.115), (-.09, .13, -.19)), (32, (-.05, .18, -.115), (-.09, .13, -.19)), (37, (-.10, .155, -.125), (-.10, .21, -.085))]),
    "T": dict(mola=(420., 27.), raio=.019, fora=(), dobra=95., assenta=None, cai=[(19, (-.3, .6, .7), (-.4, .3, .8)), (21.5, (-.8, 0, .45), (-.9, .1, .3)), (24, (-.55, -.75, -.1), (-.6, -.5, -.6)), (26.5, (-.11, -.17, -.13), (0, -.05, -1)), (31, (-.12, -.16, -.13), (-.05, -.05, -1)), (33, (-.17, -.12, -.12), (-.05, -.05, -1)), (38, (-.092, -.163, -.157), (.04, -.226, -.01))])}


def _solta(m):
    """Vértices das pontas e da trança."""
    return m.W[:, [m.ossos.index(o) for d in CORDAS.values() for o in d["o"]]].sum(1) > .02


def _sem_cordas(m, fora):
    f = m.tris(*[p for p in TOCA_QUEDA if p not in fora])
    return f[~_solta(m)[f].any(1)]


def tomba(c, M, k, fatias=3, passos=8):
    """(T, 2, 3): direções dos dois troços. Até `LARGA` as que vinham; depois uma mola com arrasto leva cada nó para onde o pano pende (`cai`), com a velocidade
    que trazia e por cima do corpo e do chão. O encosto afasta sem atirar; do 41 ao 47 a velocidade morre."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    d_, u, m = CORDAS[k], QUEDA[k], c.m
    o1, o2 = d_["o"]
    j = [A.apl(M[o], p)[:, 0] for o, p in ((o1, m.cab[o1]), (o2, m.cab[o2]), (o2, m.cauda[o2]))]
    piv, D = j[0], np.stack([A.nrm(j[1] - j[0]), A.nrm(j[2] - j[1])], 1)
    L1, L2 = np.linalg.norm(m.cab[o2] - m.cab[o1]), np.linalg.norm(m.cauda[o2] - m.cab[o2])
    T, de = len(D), LARGA - 1
    f, V = _sem_cordas(m, u["fora"]).tolist(), [m.pele(M, t) for t in range(de, T)]
    arv = [BVHTree.FromPolygons((V[t] * (1 - s / fatias) + V[t + 1] * s / fatias).tolist(), f) for t in range(T - 1 - de) for s in range(fatias)] + [BVHTree.FromPolygons(V[-1].tolist(), f)]
    x1, x2, v1, v2 = j[1][de], j[2][de], (j[1][de] - j[1][de - 1]) * A.FPS, (j[2][de] - j[2][de - 1]) * A.FPS
    K, r, (mola, arrasto), dt = u["cai"], u["raio"], u["mola"], 1 / A.FPS / fatias / passos
    for i in range((T - 1 - de) * fatias * passos):
        t, s = de + i // (fatias * passos), (i % (fatias * passos) + 1) / (fatias * passos)
        b, q = arv[i // passos + 1], t + 1 + s                                   # q: quadro da ação
        p0, vp = piv[t] * (1 - s) + piv[t + 1] * s, (piv[t + 1] - piv[t]) * A.FPS
        n = max([a for a in range(len(K) - 1) if q > K[a][0]] or [0])
        h = suave(K[n][0], K[n + 1][0], q)
        a1, a2 = (A.nrm(A.nrm(np.array(K[n][a], float)) * (1 - h) + A.nrm(np.array(K[n + 1][a], float)) * h) for a in (1, 2))
        w = suave(LARGA, LARGA + 2, q)
        ac = [w * (mola * (alvo - x) - arrasto * (v - vp)) + (1 - w) * (np.array([0, 0, -13.]) - 5 * v) for x, v, alvo in ((x1, v1, p0 + a1 * L1), (x2, v2, x1 + a2 * L2))]
        n1, n2, e1, e2, toca = x1 + v1 * dt + ac[0] * dt * dt, x2 + v2 * dt + ac[1] * dt * dt, np.zeros(3), np.zeros(3), False
        for _ in range(5):
            n1 = p0 + A.nrm(n1 - p0) * L1
            e = A.nrm(n2 - n1) * L2 - (n2 - n1)
            n2, n1 = n2 + e * .7, p0 + A.nrm(n1 - e * .3 - p0) * L1
            n2 = n1 + _limita(A.nrm(n2 - n1), A.nrm(n1 - p0), u["dobra"]) * L2
            for troco, a in ((1, .5), (1, .8), (1, 1.), (2, .25), (2, .5), (2, .75), (2, 1.)):
                x = p0 + (n1 - p0) * a if troco == 1 else n1 + (n2 - n1) * a
                rr, emp, h = r * (.6 if troco == 1 and a < .9 else 1), np.zeros(3), b.find_nearest(Vector(x), .10)
                if h[0] is not None:
                    s_ = float((Vector(x) - h[0]).dot(h[1]))
                    if s_ >= 0 and h[3] < rr:
                        emp = np.array((Vector(x) - h[0]) / h[3]) * (rr - h[3]) if h[3] > 1e-6 else np.array(h[1]) * rr
                    elif s_ < 0 and h[3] < .07:
                        emp = np.array(h[1]) * (rr - s_)
                emp[2] = max(emp[2], r - x[2])
                if emp.any():
                    toca = True
                    g = (1 / max(a, .3), 0) if troco == 1 else ((1 - a) / ((1 - a) ** 2 + a * a), a / ((1 - a) ** 2 + a * a))
                    n1, n2, e1, e2 = n1 + emp * g[0], n2 + emp * g[1], e1 + emp * g[0], e2 + emp * g[1]
        n1 = p0 + A.nrm(n1 - p0) * L1
        n2 = n1 + A.nrm(n2 - n1) * L2
        v1, v2 = (n1 - x1 - e1) / dt, (n2 - x2 - e2) / dt
        if toca:                                                                 # encostado, anda com o corpo
            v1, v2 = (vp + (v - vp) * math.exp(-14 * dt) for v in (v1, v2))
        morre = math.exp(-2 * dt * max(q - 41, 0))
        v1, v2 = (v * morre * min(1, 5 / max(np.linalg.norm(v), 1e-9)) for v in (v1, v2))
        x1, x2 = n1, n2
        if (i + 1) % (fatias * passos) == 0:
            D[t + 1] = A.nrm(x1 - p0), A.nrm(x2 - x1)
    return np.concatenate([D[:de], A.nrm(A.gauss(D.reshape(T, 6), .8).reshape(T, 2, 3))[de:]])


def pousa(c, M, k, D, folga=.002, voltas=10, liso=6., custo=.05, quieta=46):
    """Malha contra malha, nas duas versões: os troços giram o mínimo, liso no tempo, para nada da corda entrar no corpo nem no chão; do 38 ao 44 o que
    ainda paira desce até tocar (`assenta`). Do quadro `quieta` em diante nada mexe."""
    from mathutils.bvhtree import BVHTree
    d_, u, de = CORDAS[k], QUEDA[k], LARGA - 1
    o1, o2 = d_["o"]
    n, pai = len(D) - de, M[P + d_["pai"]][de:]
    r = [A.nrm(c.m.cab[o2] - c.m.cab[o1]), A.nrm(c.m.cauda[o2] - c.m.cab[o2])]
    eixo, malhas = A.nrm(c.m.cauda[o2] - c.m.cab[o1]), []
    for m in (c.m, c.leve):
        v = np.nonzero(m.W[:, [m.ossos.index(o) for o in (o1, o2)]].sum(1) > .6)[0]
        ao = (m.V[v] - c.m.cab[o1]) @ eixo
        v, ao = v[ao > (.05 if k == "T" else .07)], ao[ao > (.05 if k == "T" else .07)]
        f = _sem_cordas(m, u["fora"] + (() if k == "T" else ("cinta",))).tolist()        # a ponta nasce rente ao cinto: contra ele não se mede
        malhas.append((m, v, [BVHTree.FromPolygons(m.pele(M, t).tolist(), f) for t in range(de, len(D))], [np.nonzero(ao > ao.max() - .05)[0], np.nonzero((ao > ao.max() - .32) & (ao < ao.max() - .20))[0]]))

    def poe(D_):
        N, ant = {o: M[o][de:] for o in M}, pai
        for o, r_, d in zip((o1, o2), r, (D_[:, 0], D_[:, 1])):
            R = _curto(vez(ant[:, :3, :3], np.broadcast_to(r_, d.shape)), d) @ ant[:, :3, :3]
            ant = N[o] = A.afim(R, A.apl(ant, c.m.cab[o])[:, 0] - vez(R, c.m.cab[o]))
        return [x[0].pele_lote(N, x[1]) for x in malhas]
    D0 = D[de:]
    a = A.nrm(np.cross(D0, np.where(np.abs(D0[..., 2:3]) < .9, [0., 0, 1], [1., 0, 0])))
    lados = np.stack([a, np.cross(D0, a)], 2)
    vira = lambda x: A.nrm(D0 + np.einsum("tkj,tkjc->tkc", x.reshape(n, 2, 2), lados))  # noqa: E731
    d2 = np.diff(np.eye(n), 2, axis=0)
    S = np.kron(custo * np.eye(n) + liso * d2.T @ d2 + np.diag(np.r_[1e5, np.zeros(n - 1)]), np.eye(4))      # o primeiro quadro não muda
    x, linhas = np.zeros((n, 4)), []
    for _ in range(voltas):
        Q, assenta, pior = poe(vira(x)), [], 0
        J = np.stack([np.concatenate([(b_ - a_) / 1e-3 for a_, b_ in zip(Q, poe(vira(x + np.eye(4)[j] * 1e-3)))], 1) for j in range(4)], -1)      # (n, vértices, 3, 4)
        desvio = 0
        for (m, v, arv, grupos_), X_ in zip(malhas, Q):
            for t in range(n):
                for i, p in enumerate(X_[t].tolist()):
                    g = J[t, desvio + i]
                    if p[2] < .003:
                        linhas.append((t, g[2], .001 - p[2] + g[2] @ x[t]))
                    h = arv[t].find_nearest(p, .06)
                    if h[0] is None:
                        continue
                    s = float((np.array(p) - np.array(h[0])) @ np.array(h[1]))
                    if s > folga + .002 or s < -.030 or abs(s) < .9 * h[3]:      # beirada, ou o outro lado do pano: a normal não diz nada
                        continue
                    g = np.array(h[1]) @ g
                    pior = max(pior, -s)
                    linhas.append((t, g, folga - s + g @ x[t]))
                w = float(suave(38, 44, t + LARGA)) if u["assenta"] else 0
                for gr, ate in zip(grupos_, u["assenta"] or ()):
                    if w > 0:
                        h = [arv[t].ray_cast(X_[t, i].tolist(), (0, 0, -1)) for i in gr]
                        vao = [min(h_[3] if h_[0] is not None else 9., X_[t, i, 2]) for h_, i in zip(h, gr)]
                        i = int(np.argmin(vao))
                        if vao[i] > ate:
                            g = J[t, desvio + gr[i], 2]
                            assenta.append((t, g * w * .3, (ate - vao[i] + g @ x[t]) * w * .3))
            desvio += len(v)
        todas = linhas + assenta
        if not todas:
            break
        tt, gg, bb = (np.array(z) for z in zip(*todas))
        y = x.ravel()
        for _ in range(8):
            liga = (bb > (gg * y.reshape(n, 4)[tt]).sum(1)) | (np.arange(len(bb)) >= len(linhas))
            H, b = S.copy(), np.zeros(4 * n)
            for t in range(n):
                z, e = liga & (tt == t), slice(4 * t, 4 * t + 4)
                H[e, e] += gg[z].T @ gg[z] * 30
                b[e] += gg[z].T @ bb[z] * 30
            y = np.linalg.solve(H, b)
        x = np.clip(y.reshape(n, 4), -.6, .6)
    y, w = vira(x), suave(quieta - 6, quieta, np.arange(n) + LARGA)[:, None, None]
    y = A.nrm(y * (1 - w) + y[quieta - LARGA] * w)
    N = np.degrees(np.arccos(np.clip((y * D0).sum(-1), -1, 1)))
    print(f"   corda {k}, a cair: a malha pediu até {N.max():.0f} graus; ficava {pior * 1000:.1f} mm dentro na última volta")
    return np.concatenate([D[:de], y])


def tomba_cordas(c, M):
    """Do quadro `LARGA` em diante, na `death`: as pontas caem para os lados da saia e a trança por cima do ombro direito; no fim a direita e a trança ficam no chão e a esquerda na saia."""
    if RASCUNHO:
        return
    for k in "EDT":
        D = pousa(c, M, k, tomba(c, M, k))
        N = dict(M)
        poe_corda(c, N, k, D)
        for o in CORDAS[k]["o"]:                                                 # até `LARGA`, bit a bit o que era
            M[o] = np.concatenate([M[o][:LARGA], N[o][LARGA:]])


def tapa_joelho(c, M, w):
    """Deitada, o joelho de cima furava o painel esquerdo da saia: acha-se o menor desvio na última pose e ele entra com peso `w` (T,), junto com as ancas a tombar."""
    if RASCUNHO:
        return
    F, hp, o = {k: np.repeat(v[-1:], 5, 0) for k, v in M.items()}, P + "Hips", "sec_saia_FE"
    antes = F[o].copy()
    r = c.desencosta(F, SAIA, PERNAS, [o, "sec_saia_F"], folga=.010, custo=.1, liso=0., voltas=14, alcance=.13, fundo=.095)
    Hi, L = np.linalg.inv(F[hp][:1]), np.linalg.inv(M[hp]) @ M[o]
    K, w = Hi @ F[o][:1] @ np.linalg.inv(Hi @ antes[:1]), w[:, None, None]
    M[o] = np.where(w > 0, M[hp] @ (L * (1 - w) + K @ L * w), M[o])
    print("   joelho tapado (mm, graus):", r)


# ==========================================================================
# Receitas
# ==========================================================================
def chega(c, C, ate=.996):
    """O pé no chão manda: onde falta perna, a bacia desce."""
    n = np.arange(C.T)
    w = 1. if C.ciclos else suave(0, 3, n) * (1 - suave(C.T - 4, C.T - 1, n))      # a primeira e a última pose são as do parado
    for _ in range(5):
        r = c.corpo(C)[2]
        f = np.maximum(r["Left"]["perna"], r["Right"]["perna"]) - ate
        if f.max() < 1e-4:
            break
        C["quadril"][:, 2] -= w * A.envelope(np.maximum(f, 0) * .8, 1, 1.0, bool(C.ciclos))
    print("   perna: falta %.1f / %.1f; joelhos até %.0f / %.0f; bacia %.0f a %.0f" % (r["Left"]["falta_pe"].max(), r["Right"]["falta_pe"].max(), r["Left"]["joelho"].max(), r["Right"]["joelho"].max(), C["quadril"][:, 2].min() * 1000, C["quadril"][:, 2].max() * 1000))


def saia_por_fora(c, M, ciclo=False, folga=.010, custo=.3, liso=3., voltas=5, peso=None, volta=7):
    """O que os quatro ossos da saia ainda deixam furar pelo joelho sai com o menor desvio, liso no tempo (e na volta do ciclo)."""
    if RASCUNHO:
        return
    os_ = list(c.f.saia["cima"])
    if ciclo:
        n = len(M[P + "Hips"]) - 1
        i = np.arange(-volta, n + volta) % n
        N = {o: M[o][i].copy() for o in M}
        r = c.desencosta(N, SAIA, PERNAS, os_, folga=folga, custo=custo, liso=liso, voltas=voltas, alcance=.13, fundo=.095)
        for o in os_:
            x, k = N[o][volta:volta + n], volta
            w = suave(-k, k, np.arange(-k, k))[:, None, None]                    # no fim do ciclo, a solução de um lado passa à do outro
            y = x.copy()
            a = np.concatenate([N[o][volta + n - k:volta + n], N[o][volta + n:volta + n + k]])
            b = np.concatenate([N[o][:k], N[o][k:2 * k]])
            m_ = a * (1 - w) + b * w
            y[n - k:], y[:k] = m_[:k], m_[k:]
            M[o] = np.concatenate([y, y[:1]])
    else:
        r = c.desencosta(M, SAIA, PERNAS, os_, folga=folga, custo=max(custo, .8), liso=liso, voltas=voltas, alcance=.09, fundo=.06, peso=peso)
    print("   saia por fora das pernas (mm, graus):", r)


def saia_assente(c, M, prumo=4., atraso=1.5, frente=.040, voltas=44, segue=.62, onda_=2.5):
    """A frente da saia de um ciclo rápido, sem simulação: cada painel cai a prumo (puxado `prumo` graus para trás pelo vento), a coxa que sobe empurra-o e ele
    volta com `atraso` quadros. Proibido: perna a furar, borda mais de `frente` m além da perna mais avançada, borda mais comprida do que a parada, e bicos.
    Quem cede é a altura da bainha (o pano amontoa-se na coxa). O painel de trás fica como veio."""
    if RASCUNHO:
        return
    from mathutils.bvhtree import BVHTree
    os_ = ["sec_saia_FE", "sec_saia_FD", "sec_saia_F"]
    lado = {"sec_saia_FE": ("Left",), "sec_saia_FD": ("Right",), "sec_saia_F": ("Left", "Right")}
    n, hp, I = len(M[P + "Hips"]) - 1, P + "Hips", c.idle()[0]
    N = {o: x[:n] for o, x in M.items()}
    H, Hi = N[hp], np.linalg.inv(N[hp])
    esc = np.r_[np.radians([12., 6., 6.]), .012, .012, .012, .10]                # unidades de cada incógnita: giros, passos (m), altura
    eixo = np.stack([A.nrm(c.m.cauda[o] - c.m.cab[o]) for o in os_])
    J, K = len(os_), 7

    def ossos(x):                                                                # (n, J, 7) em unidades -> matrizes no referencial das ancas
        x = x * esc
        g = np.linalg.norm(x[..., :3], axis=-1)
        R = A.eixo_ang(np.where(g[..., None] > 1e-9, x[..., :3] / np.maximum(g, 1e-9)[..., None], [1., 0, 0]), np.degrees(g))
        S = np.eye(3) + x[..., 6, None, None] * (eixo[:, :, None] * eixo[:, None, :])[None]
        L = R @ S
        G = np.zeros(L.shape[:2] + (4, 4))
        G[..., :3, :3], G[..., 3, 3] = L, 1
        cab = np.stack([c.m.cab[o] for o in os_])
        G[..., :3, 3] = cab + x[..., 3:6] - np.einsum("tjab,jb->tja", L, cab)
        return H[:, None] @ G
    # para onde cada painel cai: a prumo, com o vento, ou na coxa de há `atraso` quadros
    cox = {}
    for l in A.LADOS:
        d = tr(H[:, :3, :3]) @ N[P + l + "UpLeg"][:, :3, :3] @ A.nrm(c.m.cab[P + l + "Leg"] - c.m.cab[P + l + "UpLeg"])[:, None]
        cox[l] = np.degrees(np.arctan2(-d[:, 1, 0], -d[:, 2, 0]))
    chao = tr(H[:, :3, :3]) @ np.array([0, 0, -1.])
    prum = np.degrees(np.arctan2(-chao[:, 1], -chao[:, 2]))
    t_ = np.arange(n)
    x0 = np.zeros((n, J, K))
    for j, o in enumerate(os_):
        rep = np.degrees(np.arctan2(-eixo[j, 1], -eixo[j, 2]))
        a = np.mean([np.interp((t_ - atraso) % n, np.arange(n + 1), np.r_[cox[l], cox[l][:1]]) for l in lado[o]], 0)
        solto = prum - prumo + onda_ * np.cos(2 * np.pi * (2 * t_ / n - .30))
        alvo = np.logaddexp(solto / 6, (a * segue + 6) / 6) * 6
        x0[:, j, 0] = -np.radians(alvo - rep) / esc[0]
        x0[:, j, 6] = -.4
    x0 = A.gauss(np.concatenate([x0, x0[:1]]), .8, True)[:n]
    # a malha: pano adensado contra as pernas; e a borda, para o comprimento, o avanço e os bicos
    dados = []
    for m in (c.m, c.leve):
        V, W, _ = m.densa(m.tris("saia"), 2 if m is c.m else 4)
        io = [m.ossos.index(o) for o in os_]
        k = W[:, io].sum(1) > .10
        _, u = np.unique(np.round(V[k], 4), axis=0, return_index=True)
        V, W = V[k][u], W[k][u]
        arv = []
        for p in ("calca_E", "calca_D", "atadura_E", "atadura_D", "saia_corpo"):
            if p in m.peca:
                f = m.tris(p)
                v = np.unique(f)
                mp = np.zeros(len(m.V), int)
                mp[v] = np.arange(len(v))
                Y = m.pele_lote(N, v)
                arv.append([BVHTree.FromPolygons(Y[t].tolist(), mp[f].tolist()) for t in range(n)])
        # vizinhos da mesma fiada: um painel não passa por cima do outro
        vs = m.verts("saia")
        X = m.V[vs]
        az = np.degrees(np.arctan2(X[:, 0], -(X[:, 1] + .02)))
        pares = []
        for z0 in np.unique(np.round(X[:, 2] / .045)):
            f_ = np.nonzero((np.round(X[:, 2] / .045) == z0) & (np.abs(az) < 95))[0]
            f_ = f_[np.argsort(az[f_])]
            for a_, i in enumerate(f_):
                for k_ in f_[a_ + 1:]:
                    if 7 < az[k_] - az[i] < 13:
                        pares.append((vs[i], vs[k_]))
                        break
        pares = np.array(pares)
        pares = pares[m.W[pares][:, :, io].sum((1, 2)) > .5]
        zero = {**N, **{o: np.zeros((n, 4, 4)) for o in os_}}
        rg = regua_da_bainha(m)
        c0 = bainha_de(m, {o: v[:1] for o, v in I.items()}, rg)[0][0]
        ib = rg["b"]
        fs = m.tris("saia")
        fs = fs[(m.V[fs][:, :, 1].mean(1) < .02) & (m.V[fs][:, :, 2].min(1) < .86)]
        pn = m.densa(np.concatenate([m.tris(p) for p in ("calca_E", "calca_D", "atadura_E", "atadura_D") if p in m.peca]), 2)
        up = np.unique(np.round(np.c_[pn[0], pn[1].argmax(1)], 4), axis=0, return_index=True)[1]
        aq = np.degrees(np.arctan2(V[:, 0], -(V[:, 1] + .02)))
        sai = A.nrm(np.c_[.7 * np.sin(np.radians(aq)), -np.cos(np.radians(aq)), 0 * aq + .15])
        dados.append(dict(fs=fs, fv=m.V[fs], fw=m.W[fs][:, :, io], fF=m.pele_lote(zero, fs.reshape(-1)).reshape(n, len(fs), 3, 3), leg=m.pele_lote(N, V=pn[0][up], W=pn[1][up]), sai=np.einsum("tab,nb->tna", H[:, :3, :3], sai), frente=np.abs(aq) < 80, V=V, w=W[:, io], fixo=m.pele_lote(zero, V=V, W=W), arv=arv, Vb=m.V[ib], wb=m.W[ib][:, io], fb=m.pele_lote(zero, ib), cin=m.pele_lote(N, rg["t"]), rg=rg, c0=c0,
                          av=m.pele_lote(N, rg["pernas"])[:, :, 1].min(1), e=m.V[pares[:, 1]] - m.V[pares[:, 0]], pa=[(m.V[i], m.W[i][:, io], m.pele_lote(zero, i)) for i in pares.T]))

    def pele(G, V, w, fixo):
        return fixo + np.einsum("nj,tjab,nb->tna", w, G, np.c_[V, np.ones(len(V))])[..., :3]

    def fiada(G, d):
        a, b = (pele(G, *u) for u in d["pa"])
        e = np.einsum("tba,tnb->tna", H[:, :3, :3], b - a)                       # no referencial das ancas
        l2 = np.linalg.norm(d["e"], axis=1)
        t = d["e"] / l2[:, None]
        ao = (e * t).sum(2)                                                      # ao longo da fiada: nunca se dobra sobre si
        fora = np.linalg.norm(e - ao[..., None] * t, axis=2)                     # degrau entre vizinhos
        sm = lambda u: np.logaddexp(0, u / .002) * .002  # noqa: E731
        return np.concatenate([sm(.55 * l2 - ao) / .004, sm(fora - .9 * l2) / .008], 1) / math.sqrt(len(l2) / 60)

    def borda(G, d):
        B = pele(G, d["Vb"], d["wb"], d["fb"])
        L = np.linalg.norm(B - d["cin"], axis=2)
        k = bico_de(d["rg"], L) - bico_de(d["rg"], d["c0"][None])
        sm = lambda u: np.logaddexp(0, u / .003) * .003  # noqa: E731
        return np.concatenate([sm(d["av"][:, None] - frente - B[:, :, 1]) / .006, sm(L - d["c0"]) / .006, sm(d["c0"] * .66 - L) / .012, sm(k - .012) / .006], 1) / math.sqrt(len(d["Vb"]) / 100)
    x, folga = x0.copy(), np.full(n, .014)
    for v in range(voltas):
        fura = np.zeros(n)
        G = ossos(x)
        plano = []
        for d in dados:
            Q = pele(G, d["V"], d["w"], d["fixo"])
            for a in d["arv"]:
                for t in range(n):
                    for i, q in enumerate(Q[t].tolist()):
                        h = a[t].find_nearest(q, .12)
                        if h[0] is not None:
                            q, nn, u = np.array(q), np.array(h[1]), d["sai"][t, i]
                            f = nn @ (q - np.array(h[0]))
                            if d["frente"][i] and nn @ u < .15:                   # atrás ou debaixo da perna: a saída é para a frente dela, não para trás
                                o, f = q, 1.
                                for _ in range(6):
                                    h = a[t].ray_cast(o.tolist(), u.tolist(), .30)
                                    if h[0] is None:
                                        break
                                    o = np.array(h[0]) + u * 1e-4
                                    if np.array(h[1]) @ u > .15:
                                        nn = np.array(h[1])
                                        f = nn @ (q - np.array(h[0]))
                            if f < folga[t]:
                                plano.append((d["V"][i], d["w"][i], d["fixo"][t, i], t, nn, f, 1.))

            # e ao contrário: a perna que aflora no meio de uma face do pano
            nf = len(d["fs"])
            S_ = pele(G, d["fv"].reshape(-1, 3), d["fw"].reshape(-1, J), d["fF"].reshape(n, -1, 3)).reshape(n, nf, 3, 3)
            for t in range(n):
                av = BVHTree.FromPolygons(S_[t].reshape(-1, 3).tolist(), np.arange(nf * 3).reshape(-1, 3).tolist())
                u = A.nrm(H[t, :3, :3] @ np.array([0, -1., .15]))
                for q in d["leg"][t].tolist():
                    h = av.ray_cast(q, (-u).tolist(), .035)                      # pano logo atrás deste ponto da perna: furou
                    if h[0] is not None and np.array(h[1]) @ u > .15:
                        fura[t] = max(fura[t], h[3])
                    if h[0] is None:
                        h = av.ray_cast(q, u.tolist(), .005)                     # ou à frente, mas rente demais
                        if h[0] is None:
                            continue
                    if np.array(h[1]) @ u < .15:
                        continue
                    a_, b_, c_ = S_[t, h[2]]
                    w_ = np.linalg.lstsq(np.stack([a_, b_, c_], 1), np.array(h[0]), rcond=None)[0]
                    nn = np.array(h[1])
                    plano.append((w_ @ d["fv"][h[2]], w_ @ d["fw"][h[2]], w_ @ d["fF"][t, h[2]], t, nn, float(nn @ (np.array(h[0]) - np.array(q))) + .008, .35))

        if v > 8 and v % 4 == 0:                                                 # onde ainda aflora, mais folga; e só aí
            folga = np.minimum(folga + np.where(fura > .0005, .005, 0), .040)

        def res(x):
            G = ossos(x)
            o = [np.concatenate([g_(G, d) for d in dados for g_ in (borda, fiada)], 1)]
            o.append(((x - x0) * [.8, 1., 1., 1., 1., 1., .5]).reshape(n, -1))
            o.append(((x[:, :2] - x[:, 2:]) * [.45, .3, .3, .5, .5, .5, .7]).reshape(n, -1))
            return np.concatenate(o, 1)
        R0 = res(x)
        Jc = np.zeros(R0.shape + (J * K,))
        eps = 1e-3
        dG = []
        for a in range(J * K):
            y = x.copy()
            y[:, a // K, a % K] += eps
            Jc[..., a] = (res(y) - R0) / eps
            dG.append((ossos(y)[:, a // K] - G[:, a // K]) / eps)
        AtA, Atb = np.einsum("tra,trb->tab", Jc, Jc), np.einsum("tra,tr->ta", Jc, R0)
        if plano:
            Vp, wp, tp = np.stack([p[0] for p in plano]), np.stack([p[1] for p in plano]), np.array([p[3] for p in plano])
            nn, f = np.stack([p[4] for p in plano]), np.array([p[5] for p in plano])
            Vh = np.c_[Vp, np.ones(len(Vp))]
            pp = np.array([p[6] for p in plano])
            jp = np.stack([wp[:, a // K] * np.einsum("ia,iab,ib->i", nn, dG[a][tp][:, :3], Vh) for a in range(J * K)], 1) / .002 * pp[:, None]
            rp = np.minimum(f - folga[tp], 0) / .002 * pp
            for t in range(n):
                k = tp == t
                AtA[t] += jp[k].T @ jp[k] / 5
                Atb[t] += jp[k].T @ rp[k] / 5
        # liso no tempo, em anel
        D = np.zeros((n, n))
        for t in range(n):
            D[t, [t, (t + 1) % n, (t - 1) % n]] = -2, 1, 1
        S = 3.0 * D.T @ D
        m_ = J * K
        big = np.kron(S, np.eye(m_))
        b = big @ x.reshape(-1) + Atb.reshape(-1)
        for t in range(n):
            big[t * m_:(t + 1) * m_, t * m_:(t + 1) * m_] += AtA[t] + np.eye(m_) * .3
        dx = np.linalg.solve(big, -b).reshape(n, J, K)
        x = x + np.clip(dx, -1.2, 1.2) * (1. if v < voltas - 8 else .6)
    G = ossos(x)
    for j, o in enumerate(os_):
        M[o] = np.concatenate([G[:, j], G[:1, j]])
    pior = min([p[5] for p in plano] or [0]) * 1000
    print("   perna que aflora (mm)", (fura * 1000).round(1).tolist(), "folga (mm)", (folga * 1000).round().astype(int).tolist())
    print(f"   saia assente: {len(plano)} pontos encostados, o pior a {pior:.1f} mm; painéis à frente (graus)", {o[9:]: np.degrees(-x[:, j, 0] * esc[0]).round().astype(int).tolist() for j, o in enumerate(os_)}, "altura", (1 + x[:, :, 6] * esc[6]).min(0).round(2).tolist())


def fim(c, C, pernas=True, saia=None, corda_=None, entra=3, sai=8, sai_panos=6, **kw):
    if pernas:
        chega(c, C)
    M, rel = c.acao(C, entra=entra, sai=sai, sai_panos=sai_panos, entra_panos=3, saia=LA | (saia or {}), **kw)
    n = np.arange(C.T)
    saia_por_fora(c, M, peso=suave(0, 3, n) * (1 - suave(C.T - 1 - max(sai_panos, 1), C.T - 1, n)))
    cordas(c, M, entra=entra, sai=sai_panos if sai >= 0 else 0, **(corda_ or {}))
    return M, rel


def fim_ciclo(c, C, vento, rufla=None, saia=None, assente=None, **kw):
    M, rel = c.ciclo(C, vento=np.tile([0, vento, 0.], (C.T, 1)), saia=LA | (saia or {}), **kw)
    saia_por_fora(c, M, ciclo=True)
    if assente is not None:
        saia_assente(c, M, **assente)
    cordas(c, M, ciclo=True, vento=np.array([0, vento, 0.]), rufla=rufla)
    return M, rel


def idle(c):
    """Não sabe estar parada: passa o peso para a esquerda no 14, para a direita no 46, levanta o calcanhar do pé solto, e a meio olha para a saída."""
    T = 70
    C = Canais(T, c.f.parado)
    z = np.zeros(T)
    p = C.curva((1, 0), (13, 1), (29, .88), (45, -1), (60, -.88), (T, 0))                    # peso: 1 = todo no pé esquerdo
    ar = onda(T, (2, 1, -.2))
    C.soma("quadril", np.c_[.030 * p, -.006 * p + .003 * ar, -.006 * np.abs(p) + .002 * ar])
    C.soma("quadril_r", np.c_[z, -2.4 * p, 3.0 * p])
    C.soma("sp0", np.c_[z, 1.4 * p, -1.2 * p]), C.soma("sp1", np.c_[-.9 * ar, 1.6 * p, -1.4 * p]), C.soma("sp2", np.c_[-.7 * ar, .8 * p, -1.0 * p])
    g = C.curva((1, 0), (27, 0), (33, -25), (43, -25), (50, 0), (T, 0))                      # a saída, à direita dela
    C.soma("pesc", np.c_[.5 * ar, -.8 * p, .38 * g]), C.soma("cabeca", np.c_[.4 * ar, -1.0 * p, .62 * g])
    C["incR"] = C.curva((1, 0), (6, 0), (13, -17), (18, -13), (22, -17), (27, -14), (35, 0), (T, 0))[:, None]
    C["incL"] = C.curva((1, 0), (38, 0), (46, -15), (50, -11), (54, -15), (60, -12), (67, 0), (T, 0))[:, None]
    x = np.zeros((T, 8))                                                                     # a faca dá uma volta curta: só o punho
    v = suave(6, 14, np.arange(T)) * (1 - suave(52, 62, np.arange(T)))
    f = np.arange(T) / (T - 1)
    x[:, 5], x[:, 6], x[:, 7] = 9 * v * np.sin(2 * np.pi * 3 * f) / 60, 9 * v * np.cos(2 * np.pi * 3 * f) / 60, 4.5 * v * np.sin(2 * np.pi * 3 * f) / 60
    x[:, 4] = 5 * v * np.sin(2 * np.pi * 3 * f - .8) / 60
    C.treme = {"Right": x}
    return C


def andar(c):
    """Passo ligeiro de quem anda léguas: calcanhar, rola, empurra. A esquerda não larga a correia; a direita balança a faca baixa."""
    T = 27
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    passada(C, "R", 0, v, .60, -.010, -.078, .060, 14, -30, -42, fora=7, abre=.006)
    passada(C, "L", .5, v, .60, -.010, .078, .060, 14, -30, -42, fora=5, abre=.006)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.020 * k(1, .30), -.004 + .003 * k(2, .1), z]
    C["quadril_r"] = np.c_[4 + .8 * k(2, .16), 3.4 * k(1, .27), 7.5 * k(1, .02)]
    C["sp0"] = np.c_[1.4 + .6 * k(2, .20), -1.6 * k(1, .28), -4.4 * k(1, .05)]
    C["sp1"] = np.c_[1.4 + .8 * k(2, .24), -1.5 * k(1, .30), -5.0 * k(1, .08)]
    C["sp2"] = np.c_[1.2 + .8 * k(2, .28), -.5 * k(1, .32), -4.0 * k(1, .11)]
    C["pesc"] = np.c_[-2.6 - .8 * k(2, .30), .4 * k(1, .34), 2.6 * k(1, .13)]
    C["cabeca"] = np.c_[-4.0 - .9 * k(2, .36), .4 * k(1, .38), 2.4 * k(1, .16)]
    C["ombR"] = np.c_[z, -1 - 1.0 * k(2, .30), 2.5 * k(1, .10)]
    _bacia_do_ciclo(c, C, faixa=(-.050, .010), media=-.022)
    fr = [(-.300, -.050, .800), (-.302, -.095, .806), (-.300, -.215, .845), (-.298, -.275, .868), (-.300, -.225, .850), (-.302, -.100, .808)]
    lam = [(.03, -.93, -.36), (.03, -.94, -.34), (.05, -.96, -.26), (.05, -.97, -.22), (.05, -.96, -.26), (.03, -.94, -.34)]
    qs = np.linspace(1, T, 7)
    C.braco = {"Right": [(q, dict(mao=m, lam=l, fio=(0, -.25, -1))) for q, m, l in zip(qs + 0, fr, lam)] + [(T, None)]}
    return fim_ciclo(c, C, 1.29, saia=dict(ar=.90, veste=.6 * np.ones(T)))


def _bacia_do_ciclo(c, C, faixa=(-.040, .012), boa=4., media=-.012, rigor=1.5):
    """Num ciclo, a altura da bacia de cada quadro: a perna de apoio quase direita, sem nunca esticar de todo, e o sobe e desce liso."""
    from scipy.optimize import minimize
    T, z0 = C.T, C["quadril"].copy()
    g, J = np.arange(faixa[0], faixa[1] + 1e-6, .003), []
    for h in g:
        C["quadril"] = z0 + [0, 0, h]
        r = c.corpo(C)[2]
        j = 0.
        for l in ("Left", "Right"):
            j = j + (np.maximum(boa - r[l]["joelho"], 0) / 1.5) ** 2 + (r[l]["falta_pe"] / 1.0) ** 2 + (np.maximum(r[l]["perna"] - .996, 0) * 900) ** 2
        J.append(j + ((h - media) / .012) ** 2)
    J, t = np.array(J)[:, :-1], np.arange(T - 1)

    def custo(x):
        x = np.clip(x, g[0], g[-1])
        i = np.clip(np.searchsorted(g, x) - 1, 0, len(g) - 2)
        u = (x - g[i]) / (g[i + 1] - g[i])
        y = np.roll(x, -1) - 2 * x + np.roll(x, 1)
        return (J[i, t] * (1 - u) + J[i + 1, t] * u).sum() + rigor * ((y / .0012) ** 2).sum()
    x = minimize(custo, A.gauss(np.r_[g[J.argmin(0)], g[J.argmin(0)][:1]], 2., True)[:-1], method="L-BFGS-B", options=dict(maxiter=300, maxfun=60000)).x
    x = np.clip(x, g[0], g[-1])
    C["quadril"] = z0 + np.c_[np.zeros((T, 2)), np.r_[x, x[:1]]]
    r = c.corpo(C)[2]
    print("   bacia (mm):", np.round(C["quadril"][:, 2] * 1000).astype(int).tolist(), "falta pé %.1f %.1f" % (r["Left"]["falta_pe"].max(), r["Right"]["falta_pe"].max()), "joelho até %.0f" % r["Left"]["joelho"].max())


def _pe_que_corre(C, k, fase, v, x0, D, chaves, fora):
    """Um pé da corrida: no chão recua a `v`; no ar segue `chaves` (quadro depois do contacto, y, altura, inclinação), a sair e a chegar com a velocidade do chão."""
    n = C.T - 1
    ap = D / v * A.FPS                                                           # quadros de apoio
    q = (np.arange(C.T) + fase * n) % n
    ks = np.array(chaves, float)
    dy = v / A.FPS
    y = CubicSpline(np.r_[ap, ks[:, 0], n], np.r_[D / 2, ks[:, 1], -D / 2], bc_type=((1, dy), (1, dy)))
    alt = CubicSpline(np.r_[ap, ks[:, 0], n], np.r_[0, ks[:, 2], 0], bc_type=((1, .02), (1, -.022)))
    inc = CubicSpline(np.r_[0, 1.3, ap - 2.2, ap, ks[:, 0], n], np.r_[4, 0, 0, -40, ks[:, 3], 4], bc_type="periodic")
    no = q <= ap + 1e-6
    C.ciclos.add("Left" if k == "L" else "Right")
    C["anda"] = np.full((C.T, 1), float(v))
    C["pe" + k] = np.c_[np.full(C.T, x0), np.where(no, -D / 2 + v * q / A.FPS, y(np.maximum(q, ap)))]
    C["alt" + k] = np.where(no, 0, np.maximum(alt(np.maximum(q, ap)), .004))[:, None]
    i = inc(q)
    C["inc" + k] = np.where(no & (q > 1) & (q < ap - 2), 0, i)[:, None]
    C["gir" + k] = np.full((C.T, 1), float(fora))


def correr(c):
    """A ação dela: leve, comprida, tronco à frente e cabeça quieta. Cada pé toca 5 quadros e há 3 no ar; a esquerda bombeia, a direita leva a faca baixa com a ponta para a frente. A saia assenta na coxa que sobe (`saia_assente`)."""
    T = 17
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    ar = [(7, .465, .140, -76), (9, .360, .255, -92), (11, .040, .215, -56), (13, -.285, .120, -10), (14.7, -.385, .052, 7)]
    _pe_que_corre(C, "R", 0, v, -.050, .600, ar, 3), _pe_que_corre(C, "L", .5, v, .050, .600, ar, 3)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               direita: contacto em 0, meio do apoio em .16, sai do chão em .31; esquerda meio ciclo depois
    C["quadril"] = np.c_[-.012 * k(1, .18), -.020 + .006 * k(2, .45), -.047 - .023 * k(2, .34)]
    C["quadril_r"] = np.c_[8 - 1.6 * k(2, .30), 4.0 * k(1, .17), 10 * k(1, .0)]
    C["sp0"] = np.c_[5.0 + 1.0 * k(2, .34), -2.0 * k(1, .19), -7.0 * k(1, .03)]
    C["sp1"] = np.c_[5.4 + 1.2 * k(2, .40), -2.0 * k(1, .22), -8.0 * k(1, .05)]
    C["sp2"] = np.c_[3.8 + 1.0 * k(2, .46), -.8 * k(1, .25), -6.5 * k(1, .07)]
    C["pesc"] = np.c_[-7.0 - 1.0 * k(2, .46), .6 * k(1, .28), 5.0 * k(1, .07)]
    C["cabeca"] = np.c_[-11.0 - 1.2 * k(2, .50), .6 * k(1, .32), 5.2 * k(1, .09)]
    C["ombL"], C["ombR"] = np.c_[z, 1 + 2.0 * k(2, .40), -5 * k(1, .04)], np.c_[z, -1 - 2.0 * k(2, .40), -5 * k(1, .04)]
    b = k(1, .03)                                                                # 1 = braço esquerdo à frente, direito atrás
    esq = braco_fk("Left", 14 + 40 * b, 15 - 5 * b, 14 + 16 * b, 92 + 12 * b, 8, 6, 0)
    d = -k(1, .05)                                                               # 1 = braço direito à frente
    dir_ = braco_fk("Right", 9 + 34 * d, 32, -8 - 2 * d, 60 + 7 * d, -4 + 4 * d, 9 + 24 * d, -38)
    C.braco = {"Left": esq, "Right": dir_}
    C.dedos = {"Left": [(1, "golpe")]}
    bate = lambda s: np.c_[z, z, 2.1 * s * k(1, .30) + .9 * k(2, .1)]  # noqa: E731                     as duas batem alternadas
    return fim_ciclo(c, C, 3.6, saia=dict(ar=.86, veste=2.2 * np.ones(T)), assente={}, rufla=dict(abre=1.75, E=bate(1), D=bate(-1), T=np.c_[1.6 * k(1, .4), z, z]))


def golpear(c):
    """attack: cai logo sobre o pé de trás, torcida, com a faca aberta para trás e a mão esquerda a medir a distância; segura do 5 ao 14 a carregar cada vez mais; o pé direito investe e a lâmina sobe de baixo, da direita para a esquerda. Acerta no 17 (0,53 s) e salta logo para trás."""
    T = 38
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (3, (-.030, .040, -.070)), (5, (-.045, .070, -.118)), (13.6, (-.052, .096, -.143)), (15.4, (-.020, -.050, -.100)), (17, (.0, -.185, -.085)), (19.5, (.012, -.205, -.092)), (22, (.008, -.170, -.080)), (25, (.0, -.060, .004)), (28, (-.006, .030, -.050)), (32, (-.006, .024, -.020)), (36, None), (T, None))
    C.chaves("quadril_r", (1, None), (3, (6, 0, -10)), (5, (9, 0, -20)), (13.6, (11, 0, -26)), (15.4, (9, 0, -6)), (17, (9, 0, 13)), (20, (6, 0, 20)), (22.5, (5, 0, 17)), (28, (6, 0, 2)), (35, None), (T, None))
    for n, a, w in (("sp0", 1.0, 1.0), ("sp1", 1.0, 1.05), ("sp2", .8, .9)):
        C.chaves(n, (1, None), (3, (5 * a, 0, -6 * w)), (5, (7 * a, 0, -11 * w)), (13.6, (8.2 * a, 0, -14 * w)), (15.6, (8 * a, 0, -3 * w)), (17, (7 * a, 0, 7.5 * w)), (20.4, (4 * a, 0, 11 * w)), (23, (3.5 * a, 0, 8 * w)), (29, (4.5 * a, 0, 0)), (36, None), (T, None))
    C.chaves("pesc", (1, None), (3, (-4, 0, 9)), (5, (-6, 0, 21)), (13.6, (-7, 0, 25.5)), (15.6, (-7, 0, 5)), (17, (-7, 0, -13)), (20.4, (-4, 0, -19)), (23, (-4, 0, -15)), (29, (-4, 0, -2)), (36, None), (T, None))
    C.chaves("cabeca", (1, None), (3, (-6, 0, 13)), (5, (-10, 0, 29)), (13.6, (-11, 0, 36.5)), (15.6, (-11, 0, 6)), (17, (-10, 0, -18)), (20.4, (-6, 0, -26)), (23, (-6, 0, -21)), (29, (-6, 0, -4)), (36, None), (T, None))
    C.chaves("ombR", (1, None), (5, (0, 2, -12)), (13.6, (0, 2, -14)), (17, (0, -4, 14)), (20.5, (0, -4, 12)), (30, None), (T, None))
    C.chaves("ombL", (1, None), (5, (0, 0, -8)), (13.6, (0, 0, -9)), (17, (0, 0, 8)), (21, (0, 0, 8)), (30, None), (T, None))
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peR", (1, None), (1.6, None), (4.6, (xr - .035, yr + .100)), (13.8, (xr - .035, yr + .100)), (17, (xr + .020, -.345)), (22, (xr + .020, -.345)), (27, None), (T, None))
    C.chaves("altR", (1, 0), (1.6, 0), (3.1, .030), (4.6, 0), (13.8, 0), (15.5, .055), (17, 0), (22, 0), (24.4, .075), (27, 0), (T, 0))
    C.chaves("girR", (1, None), (1.6, None), (4.6, 30), (13.8, 30), (17, 4), (22, 4), (27, None), (T, None))
    C.chaves("incR", (1, 0), (13.6, 0), (14.6, -16), (16.4, 12), (17.6, 0), (21.4, 0), (22.6, -16), (26, -8), (28, 0), (T, 0))
    C.chaves("peL", (1, None), (T, None))
    C.chaves("altL", (1, 0), (22.6, 0), (24.8, .050), (27.2, 0), (T, 0))
    C.chaves("incL", (1, 0), (3, 0), (5, 0), (13.8, 0), (17, -36), (21, -38), (24, -22), (27.4, -6), (29, 0), (T, 0))
    C.braco = {
        "Right": [(1, None), (5, (-8, 60, -30, 52, -60, 0, -20)), (13.8, (-19, 65, -33, 47, -64, 0, -24)), (15.4, (38, 42, -8, 34, -40, 0, -33)), (17, (94, 40, 0, 27, -18, 0, -38)), (18.2, (104, 20, 9, 28, 14, 0, -32)), (19.6, (108, 0, 18, 34, 50, 0, -26)), (21.2, (108, -10, 18, 42, 70, 0, -22)),
                  (23, (102, -8, 18, 50, 64, 0, -22)), (28, (30, 14, -2, 78, 0, 8, -36)), (35, None), (T, None)],
        "Left": [(1, None), (5, (92, 74, 0, 48, 20, -30, 0)), (13.8, (99, 83, 0, 37, 24, -34, 0)), (17, (-6, 54, 6, 58, 0, 0, 0)), (22, (-8, 52, 6, 62, 0, 0, 0)), (28, (30, 22, 22, 96, -30, 16, -4)), (35, None), (T, None)]}
    C.dedos = {"Left": [(1, "parada"), (4, "alerta"), (13.8, "alerta"), (17, "golpe"), (26, "golpe"), (32, "parada")]}
    return fim(c, C, sai=7)


def apanhar(c):
    """hit: o golpe apanha-a de frente e da esquerda. O peito e a cabeça vão para trás e para a direita, os dois pés saltam um palmo, a esquerda larga a correia; no 11 está de volta."""
    T = 11
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (2.5, (-.020, .085, -.030)), (4, (-.040, .130, -.070)), (5.4, (-.036, .115, -.075)), (8, (-.016, .050, -.038)), (10.6, None), (T, None))
    C.chaves("quadril_r", (1, None), (2.6, (-3, -3.5, -6)), (4, (-5, -6, -11)), (5.4, (-2, -5, -10)), (8, (3, -2, -4)), (10.6, None), (T, None))
    for n, w in (("sp0", .9), ("sp1", 1.0), ("sp2", 1.0)):
        C.chaves(n, (1, None), (2.6, (-4.5 * w, -3.5 * w, -4.5 * w)), (4, (-6.5 * w, -5.5 * w, -7 * w)), (5.4, (-2.5 * w, -5 * w, -6 * w)), (8, (4.5 * w, -2 * w, -2 * w)), (10.6, None), (T, None))
    C.chaves("pesc", (1, None), (2.4, (6, 3, 2)), (4, (-5, -4, 6)), (5.4, (-3, -3, 7)), (8, (-2, 0, 1)), (10.6, None), (T, None))
    C.chaves("cabeca", (1, None), (2.4, (9, 4, 0)), (4, (-7, -6, 8)), (5.6, (4, -4, 10)), (8, (-3, 0, 2)), (10.6, None), (T, None))
    C.chaves("ombL", (1, None), (3.6, (0, -8, 6)), (6, (0, -5, 3)), (10, None), (T, None))
    C.chaves("ombR", (1, None), (3.6, (0, 9, -8)), (6, (0, 5, -4)), (10, None), (T, None))
    for k, f, h in (("L", 0, .050), ("R", .25, .060)):
        x, y = PARADO["pe" + k]
        C.chaves("pe" + k, (1, None), (1.4 + f, None), (3.9 + f, (x * 1.06, y + .100)), (6.4 + f, (x * 1.06, y + .100)), (9.6 + f, None), (T, None))
        C.chaves("alt" + k, (1, 0), (1.4 + f, 0), (2.7 + f, h), (3.9 + f, 0), (6.4 + f, 0), (8.0 + f, .030), (9.6 + f, 0), (T, 0))
    C.braco = {
        "Right": [(1, None), (4, (8, 62, -10, 30, 0, 10, -30)), (5.4, (14, 56, -8, 36, 0, 16, -32)), (10, None), (T, None)],
        "Left": [(1, None), (4, (42, 62, 6, 52, -30, -18, 0)), (5.4, (44, 54, 10, 62, -34, -10, 0)), (10, None), (T, None)]}
    C.dedos = {"Left": [(1, "parada"), (3, "alerta"), (7, "alerta"), (10, "parada")]}
    return fim(c, C, entra=2, sai=3, sai_panos=4)


def avistar(c):
    """alert: viu-te. A cabeça e os ombros saltam até o 4; depois cai para a partida, pé direito lá atrás, peito quase deitado, a cara levantada para ti e a faca pronta. Segura do 12 ao 21, a encolher a mola."""
    T = 30
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.004, .046, .006)), (6, (-.004, .046, -.020)), (12, (.0, .015, -.212)), (13.4, (.0, .008, -.204)), (21, (.0, .030, -.226)), (28, None), (T, None))
    C.chaves("quadril_r", (1, None), (4, (-3, 0, 0)), (6, (0, 0, 0)), (12, (27, 0, -2)), (13.4, (25, 0, -2)), (21, (27, 0, -3)), (28.4, None), (T, None))
    for n, w in (("sp0", 1.0), ("sp1", 1.0), ("sp2", .85)):
        C.chaves(n, (1, None), (4, (-4 * w, 0, 1)), (6, (-1 * w, 0, 0)), (12.4, (9 * w, 0, -2.5 * w)), (14, (8 * w, 0, -2.5 * w)), (21, (9 * w, 0, -3 * w)), (28.4, None), (T, None))
    C.chaves("pesc", (1, None), (3.4, (-5, 0, 2)), (6, (-5, 0, 1)), (12.6, (-18, 0, 4)), (21, (-19, 0, 4)), (28, None), (T, None))
    C.chaves("cabeca", (1, None), (3.2, (-3, 0, 6)), (6, (-5, 0, 3)), (12.6, (-25, 0, 5)), (21, (-26, 0, 6)), (28, None), (T, None))
    C.chaves("ombL", (1, None), (4, (0, -12, 0)), (6.5, (0, -10, 0)), (13, (0, 0, 4)), (21, (0, 0, 4)), (27, None), (T, None))
    C.chaves("ombR", (1, None), (4, (0, 12, 0)), (6.5, (0, 10, 0)), (13, (0, 4, -8)), (21, (0, 4, -8)), (27, None), (T, None))
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peL", (1, None), (4.5, None), (8.6, (xl - .010, -.150)), (22, (xl - .010, -.150)), (26, None), (T, None))
    C.chaves("altL", (1, 0), (4.5, 0), (6.4, .030), (8.6, 0), (22, 0), (24, .025), (26, 0), (T, 0))
    C.chaves("peR", (1, None), (5.4, None), (11, (xr + .010, .425)), (22.6, (xr + .010, .425)), (28, None), (T, None))
    C.chaves("altR", (1, 0), (5.4, 0), (8, .060), (11, 0), (22.6, 0), (25.4, .055), (28, 0), (T, 0))
    C.chaves("incR", (1, 0), (5.4, 0), (8, -30), (11, -46), (13, -42), (21, -46), (24, -32), (28, 0), (T, 0))
    C.chaves("girR", (1, None), (5.4, None), (11, 8), (22.6, 8), (28, None), (T, None))
    C.chaves("joeL", (1, 0), (12, 6), (21, 6), (28, 0), (T, 0)), C.chaves("joeR", (1, 0), (12, 6), (21, 6), (28, 0), (T, 0))
    C.braco = {
        "Right": [(1, None), (4.4, dict(mao=(-.370, -.150, .900), lam=(-.10, -.95, .10), fio=(0, -.2, -1))), (12.6, dict(U=(-.40, .55, -.70), dobra=60, mao=(-.390, .060, .760), lam=(-.42, -.80, -.42), fio=(-.2, .1, -.9))), (21, dict(mao=(-.392, .090, .745), lam=(-.42, -.80, -.42), fio=(-.2, .1, -.9))), (28.4, None), (T, None)],
        "Left": [(1, None), (4.4, None), (12.4, dict(U=(.45, -.45, -.75), dobra=40, mao=(.170, -.440, .440), ded=(-.10, -.45, -.90), pal=(-.30, .85, -.40), vira=1.2)), (14, dict(mao=(.170, -.440, .455), ded=(-.10, -.45, -.90), pal=(-.30, .85, -.40), vira=1.2)), (21, dict(mao=(.170, -.430, .430), ded=(-.10, -.45, -.90), pal=(-.30, .85, -.40), vira=1.2)), (28, None), (T, None)]}
    C.dedos = {"Left": [(1, "parada"), (4.6, "parada"), (9, "alerta"), (23, "alerta"), (27, "parada")]}
    return fim(c, C, sai=4, sai_panos=6)


def _mistura(c, M, D, w):
    """Rotações locais do corpo de M para as de D, com peso `w[osso]` (T,). A bacia é de quem chama."""
    N = {P + "Hips": M[P + "Hips"]}
    loc = lambda X_, n: tr(X_[c.m.pai[n]][:, :3, :3]) @ X_[n][:, :3, :3]  # noqa: E731
    for n in c.m.ossos:
        if not n.startswith(P) or n == P + "Hips":
            continue
        k = next((k for k in w if k in n), None)
        L = loc(M, n)
        if k:
            L = A.slerp(L, loc(D, n), w[k])
        R = N[c.m.pai[n]][:, :3, :3] @ L
        o = A.apl(N[c.m.pai[n]], c.m.cab[n])[:, 0]
        N[n] = A.afim(R, o - vez(R, c.m.cab[n]))
    return N


REPOUSO = (-37, 22, 19, -18.5, -15, 6, 10.5, -8)                                 # mm a descer; graus: pescoço, cabeça, coxa e canela direitas, braço direito, braço esquerdo, canela esquerda


def repouso(c, q=REPOUSO):
    """A `deitada` do Modelador, assente: lá o joelho direito entrava 38 mm no chão e a cara ficava a 103. O corpo desce, a face encosta, o joelho sobe para cima do chão."""
    M = {k.split("|")[1]: np.array(v) for k, v in c.base.items() if k.startswith("P_deitada|")}

    def gira(o, e, g):
        G = A.em_volta(A.eixo_ang(A.nrm(np.array(e, float)), np.array(float(g))), M[o][:3, :3] @ c.m.cab[o] + M[o][:3, 3])
        for n in c.m.ossos:
            a = n
            while a and a != o:
                a = c.m.pai.get(a)
            if a:
                M[n] = G @ M[n]
    X_ = (1, 0, 0)
    gira(P + "Neck", X_, q[1]), gira(P + "Head", X_, q[2])
    gira(P + "RightUpLeg", (-.8, .6, 0), q[3]), gira(P + "RightLeg", (.7, .7, 0), q[4]), gira(P + "LeftLeg", (.7, .7, 0), q[7])
    gira(P + "RightArm", X_, -q[5]), gira(P + "LeftArm", X_, -q[6])
    gira("sec_saia_T", X_, -24)                                                  # o pano de trás cai sobre as pernas: levantado, via-se por baixo da saia
    for o in M:
        M[o][2, 3] += q[0] / 1000
    M["sec_arma"] = np.array(c.base["P_deitada|sec_arma"])                       # a faca já lá está, solta
    return M


def cair(c):
    """death: o golpe vira-a, dois passos para trás a perder os pés, a faca escapa no 12; o joelho direito cede, cai de joelhos com a mão esquerda no chão (22), aguenta um instante e tomba para a esquerda, de cara no chão (37), com o joelho direito sempre pousado. Quieta desde o 45."""
    T, dy = 56, -.21
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (3.4, (-.020, .070, -.030)), (6, (-.036, .120, -.050)), (11, (-.030, .190, -.070)), (16, (-.004, .200, -.130)), (T, (-.004, .200, -.130)))
    C.chaves("quadril_r", (1, None), (3.4, (-6, -6, -12)), (6, (-4, -7, -18)), (11, (6, 4, -10)), (16, (14, 2, -4)), (T, (14, 2, -4)))
    for n, w in (("sp0", 1.), ("sp1", 1.), ("sp2", .9)):
        C.chaves(n, (1, None), (3.4, (-8 * w, -5 * w, -6 * w)), (6, (0, -5 * w, -7 * w)), (11, (9 * w, 3 * w, -2 * w)), (16, (12 * w, 1 * w, 1 * w)), (T, (12 * w, 1 * w, 1 * w)))
    C.chaves("pesc", (1, None), (2.6, (6, 3, 0)), (4.6, (-6, -3, 4)), (8, (6, 0, 2)), (12, (10, 3, 0)), (16, (6, 0, 0)), (T, (6, 0, 0)))
    C.chaves("cabeca", (1, None), (2.6, (9, 4, 0)), (4.8, (-9, -5, 6)), (8, (9, 0, 3)), (12, (14, 5, 0)), (16, (8, 0, 0)), (T, (8, 0, 0)))
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peR", (1, None), (4, None), (9, (xr - .040, .290)), (T, (xr - .040, .290)))
    C.chaves("altR", (1, 0), (4, 0), (6.4, .060), (9, 0), (T, 0))
    C.chaves("incR", (1, 0), (6, 0), (9.4, -20), (13, -34), (17, -60), (T, -60))
    C.chaves("peL", (1, None), (9.4, None), (14, (xl + .015, .190)), (T, (xl + .015, .190)))
    C.chaves("altL", (1, 0), (9.4, 0), (11.6, .055), (14, 0), (T, 0))
    C.chaves("incL", (1, 0), (12, 0), (15, -16), (19, -60), (T, -60))
    chega(c, C)
    c.idle()
    I0 = c.C["idle-loop"]
    for k in C:                                                                  # sai da pose do parado, em todos os canais
        if k in I0:
            C[k] = C[k] + (I0[k][:1] - C[k][:1]) * (1 - suave(0, 3, np.arange(T)))[:, None]
    larga_no = 12
    C.braco = {"Right": [(1, None), (4, (10, 60, -10, 30, 0, 10, -28)), (8, (24, 48, -6, 44, 0, 8, -20)), (12, (52, 38, 0, 40, 0, -10, 0)), (17, (40, 26, 0, 46, 10, 10, 0)), (T, (40, 26, 0, 46, 10, 10, 0))],
               "Left": [(1, None), (4, (44, 60, 6, 52, -30, -18, 0)), (8, (50, 46, 10, 60, -30, -8, 0)), (12, (58, 36, 10, 50, 0, -20, 0)), (17, (66, 20, 10, 34, 20, -40, 0)), (T, (66, 20, 10, 34, 20, -40, 0))]}
    C.dedos = {"Left": [(1, "parada"), (4, "alerta"), (16, "alerta"), (21, "ajoelhada"), (30, "ajoelhada"), (38, "deitada")], "Right": [(1, "parada"), (larga_no - 1, "parada"), (larga_no + 2, "ajoelhada"), (32, "ajoelhada"), (38, "deitada")]}
    c.idle()
    c.margem = (2, 0)
    M, rel = c.montar(C, None)
    c.margem = (0, 0)
    pose = lambda t: {k.split("|")[1]: np.repeat(np.array(v)[None], T, 0) for k, v in c.base.items() if k.startswith(f"P_{t}|")}  # noqa: E731
    AJ, DE = pose("ajoelhada"), {k: np.repeat(v[None], T, 0) for k, v in repouso(c).items()}
    s_ = lambda a, b: suave(a, b, q)  # noqa: E731
    # de joelhos
    hp = P + "Hips"
    piv = c.m.cab[hp]
    pos0, posA, posD = (A.apl(X_[hp], piv)[:, 0] for X_ in (M, AJ, DE))
    posA, posD = posA + [0, dy, 0], posD + [0, dy, 0]
    wa = np.clip((q - 13.) / 9., 0, 1) ** 1.7                                    # cai a acelerar
    wa = A.gauss(np.minimum(wa, 1), .8)
    N = dict(M)
    eul = lambda x: A.rot(np.asarray(x, float))  # noqa: E731
    RA = A.slerp(M[hp][:, :3, :3], AJ[hp][:, :3, :3], wa)
    # peito no chão com as ancas ainda altas, e as ancas a tombar
    wb, wr = 0 * wa, A.gauss(np.clip((q - 22.5) / 14., 0, 1) ** 1.6, .9)
    RB = np.stack([eul((100 - 10 * w, -78 * w, 0)) for w in wr])
    RH = A.slerp(RA, RB, np.maximum(wb, wr))
    posB = posA + [0, -.020, -.010]
    p = pos0 + (posA - pos0) * np.c_[wa ** 1.0, wa, wa]
    p = p + (posB - posA) * wb[:, None]
    p = p * (1 - wr[:, None]) + posD * wr[:, None]
    N[hp] = A.afim(RH, p - vez(RH, piv))
    M1 = _mistura(c, N | {hp: N[hp]}, AJ, {k: wa for k in ("Leg", "Foot", "Toe", "Spine", "Neck", "Head")})
    for l in A.LADOS:                                                            # as coxas ficam a prumo sobre os joelhos enquanto o peito cai
        RJ = [AJ[P + l + k][:, :3, :3] for k in ("UpLeg", "Leg", "Foot", "ToeBase")]
        pai = hp
        for k, Rk in zip(("UpLeg", "Leg", "Foot", "ToeBase"), RJ):
            n = P + l + k
            R = A.slerp(M1[n][:, :3, :3], Rk, wa)
            o = A.apl(M1[pai], c.m.cab[n])[:, 0]
            M1[n], pai = A.afim(R, o - vez(R, c.m.cab[n])), n
    # deitada: a coluna, a cabeça e as pernas chegam cada uma na sua vez
    reto = {k: v.copy() for k, v in DE.items()}
    M2 = _mistura(c, M1, reto, {"Spine": np.maximum(wb * .35, wr), "Neck": s_(26, 36), "Head": s_(26, 37), "Leg": wr, "Foot": wr, "Toe": wr})
    # braços: do tropeção para o chão, pelas juntas
    ap_ = {l: (junta_de(c, AJ, l, 1), junta_de(c, DE, l, 1)) for l in A.LADOS}
    for l, (a1, a2), (b1, b2) in (("Left", (15, 24), (30, 38)), ("Right", (15, 25), (30, 38))):
        x, (xa, xd) = C.fica[l], ap_[l]
        for alvo, w in ((xa, s_(a1, a2)), (xd, s_(b1, b2))):
            alvo = np.r_[alvo[:4] * np.sign(alvo[:4] @ x[-1, :4] or 1), alvo[4:]]
            x = x * (1 - w[:, None]) + alvo * w[:, None]
            x = np.c_[A.nrm(x[:, :4]), x[:, 4:]]
        x[:, 6] = np.maximum(x[:, 6], -74 / 60)                                  # a mão espalmada não dobra o punho além do humano
        poe_braco(c, M2, l, x)
        dedos(c, M2, C, l)
        C.fica[l] = x
    # o chão: nada o atravessa, e depois do joelho alguma coisa nele assenta
    corpo_ = [n for n in M2 if n.startswith(P)]
    for n in c.m.ossos:
        if n not in corpo_:
            M2[n] = M2[c.m.pai[n]] if c.m.pai[n] in M2 else M2[hp]
    pec = ["cabeca", "cabelo", "saia_corpo", "calca_E", "calca_D", "sapato_E", "sapato_D", "canudo"]             # sem os braços: a mão no chão não levanta o corpo
    for v_ in range(5):
        z = c.mais_baixo(M2, pec) + .016 * s_(34, 44)                            # no fim o cabelo cede 16 mm: é o que assenta as mãos e a perna
        sobe = A.gauss(-z * np.where(z > 0, s_(13, 17), 1), .8) if v_ < 3 else A.envelope(np.maximum(-z, 0), 1, .7)      # e do joelho em diante também desce até tocar
        for n in corpo_:
            M2[n] = M2[n].copy()
            M2[n][:, 2, 3] += sobe
    print("   death: assentar pediu (mm)", np.round(z * 1000).astype(int).tolist())
    for l in A.LADOS:
        mao_no_chao(c, M2, C, l, C.fica[l])
    M = {n: M2[n] for n in corpo_}
    # a faca: na mão até o 12, voa para a direita dela, bate, resvala e fica
    F = M[P + "RightHand"] @ c.pega
    k0 = larga_no - 1
    ang0 = F[k0][:3, :3]
    X_ = DE["sec_arma"][0]
    Rf = X_[:3, :3]
    b0 = c.arma0 if hasattr(c, "arma0") else c.base["arma0"]
    o0, of = F[k0][:3, :3] @ c.m.cab["sec_arma"] + F[k0][:3, 3], np.array([-.640, -.560, float(Rf[2] @ c.m.cab["sec_arma"] + X_[2, 3])])
    v = o0 - (F[k0 - 1][:3, :3] @ c.m.cab["sec_arma"] + F[k0 - 1][:3, 3])
    toca = 22
    n_ = np.arange(T) - k0
    n1 = toca - larga_no
    vz = (of[2] - o0[2] + .5 * 9.8 * (n1 / 30) ** 2) / (n1 / 30)
    t_ = n_ / 30
    zz = o0[2] + vz * t_ - 4.9 * t_ ** 2
    u = np.clip((np.arange(T) - (toca - 1)) / 5, 0, 1)
    zz = np.where(np.arange(T) >= toca - 1, of[2] + .035 * 4 * u * (1 - u), zz)
    w = np.where(n_ <= n1, .82 * n_ / n1, .82 + .18 * (1 - (1 - np.clip((n_ - n1) / 7, 0, 1)) ** 2))
    xy = o0[:2] + (of - o0)[:2] * np.clip(w, 0, 1)[:, None]
    wg = np.where(n_ <= n1, .9 * n_ / n1, .9 + .1 * (1 - (1 - np.clip((n_ - n1) / 6, 0, 1)) ** 2))
    Rg = A.slerp(np.repeat(ang0[None], T, 0), np.repeat(Rf[None], T, 0), np.clip(wg, 0, 1))
    o = np.c_[xy, zz]
    G = A.afim(Rg, o - vez(Rg, c.m.cab["sec_arma"]))
    M["sec_arma"] = np.where((np.arange(T) > k0)[:, None, None], G, F)
    # saia: simulada, e acaba na que o Modelador deitou
    for n in c.f.saia["cima"]:
        M[n] = M[hp].copy()
    if not RASCUNHO:
        I = c.idle()[0]
        for n in c.f.saia["cima"]:
            M[n] = M[hp] @ np.linalg.inv(I[hp][:1]) @ I[n][:1]
        c.saia_solta(M, idle=I, sai=0, entra=4, **LA, mole=s_(18, 34))
    saia_por_fora(c, M, peso=s_(1, 4) * (1 - s_(17, 22)))
    wd = s_(26, 39)
    for n in c.f.saia["cima"]:
        L, D = np.linalg.inv(M[hp]) @ M[n], np.linalg.inv(DE[hp]) @ DE[n]
        wh = s_(25, 29)[:, None, None]                                           # com as ancas a tombar a saia vai com elas: solta, virava-se do avesso num quadro
        L = L * (1 - wh) + L[27:28] * wh
        L = L * (1 - wd[:, None, None]) + D * wd[:, None, None]
        M[n] = M[hp] @ L
    tapa_joelho(c, M, s_(31, 37))
    cordas(c, M, entra=2, sai=0)
    tomba_cordas(c, M)
    if RASCUNHO:
        for k, d in CORDAS.items():
            for o_ in d["o"]:
                M[o_] = M[P + d["pai"]].copy()
    return M, rel


def grupos():
    E = PZ.EIXOS
    p = lambda n, w=11.0, **k: A.Painel("sec_saia_" + n, E["sec_saia_" + n], PZ.TETO["sec_saia_" + n], w=w, lado=k.pop("lado", 6), **k)  # noqa: E731
    return [A.Grupo([p("FE", coxa="Left", copia=.5), p("FD", coxa="Right", copia=.5), p("F", lado=4), p("T", lado=4)], SAIA, PERNAS, .005, alav=.06)]


def resumo(nome, c, M, rel):
    print(f"[{nome}] {len(M[P + 'Hips'])} quadros; panos {c.rel_panos}")
    f = lambda v: f"{v.min():.0f}@{int(v.argmin()) + 1}..{v.max():.0f}@{int(v.argmax()) + 1}"  # noqa: E731
    cot = A.apl(M[P + "RightForeArm"], c.m.cab[P + "RightForeArm"])[:, 0]
    print("   cotovelo direito x", f(cot[:, 0] * 1000), " cabeça z", f(A.apl(M[P + "Head"], c.m.cab[P + "Head"])[:, 0, 2] * 1000))
    print("   mais baixo (mm)", (c.mais_baixo(M) * 1000).round().astype(int).tolist())
    A.bracos.imprimir(c.leve, M, nome)


TRONCO = ("saia_corpo", "saia_cintura", "capinha", "canudo")
FICHA = A.Ficha(
    slug="marinha-carreira", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, cena=Cena, resumo=resumo, raio=PZ.RAIO, minimo=PZ.MINIMO, pega=lambda s: np.stack([0 * s, 0 * s, np.asarray(s, float) / 1000], -1), prona=.5, parado=PARADO, vel=VEL, base_extra=base_extra,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": golpear, "hit": apanhar, "death": cair, "alert": avistar},
    obst={"Spine2": TRONCO}, obst_alto={"Spine2": ("saia_corpo",)}, r_alto=.045, r_ante=.040, r_mao=.036, op={}, grupos=grupos, brisa=lambda T: np.c_[onda(T, (1, .25, .1), (3, .15, .4)), onda(T, (1, .25, 0), (2, .15, .2)), np.zeros(T)],
    acerto_idle=lambda c, M: cordas(c, M, ciclo=True, vento=np.c_[onda(70, (1, .5, .1)), .35 + onda(70, (1, .5, 0), (2, .3, .2)), np.zeros(70)]),
    sem_mao=lambda n, T: {"Left": np.ones(T), "Right": (np.arange(1, T + 1) >= 12) * 1.0 if n == "death" else np.zeros(T)},
    quadro={n: (2.0, (0, -.05, .82)) for n in ("idle-loop", "walk-loop", "hit")} | {"run-loop": (2.2, (0, .0, .80)), "attack": (2.4, (0, -.25, .85)), "alert": (2.3, (0, -.10, .70)), "death": (2.6, (-.05, -.35, .45))},
    poses_rig=[("idle-loop", 14), ("idle-loop", 40), ("walk-loop", 1), ("run-loop", 1), ("run-loop", 4), ("run-loop", 7), ("attack", 8), ("attack", 14), ("attack", 17), ("attack", 21), ("hit", 4), ("alert", 13), ("death", 25), ("death", 56)],
    saia=dict(cima=PE.SAIA, baixo=[], pano=["saia", "saia_avesso"], toca=SAIA, pernas=PERNAS, coxa=.090, joelho=.072, quadril=.115, folga=.012),
    medir=dict(apoios={}, arma=["faca"], pano=["saia", "saia_avesso", "capinha", "capinha_beira", "capinha_avesso", "capinha_nos", "tranca", "tranca_fio", "forro"], mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "cabelo", "mao_E", "mao_D", "manga_E", "manga_D", "saia_corpo", "saia_cintura", "saia", "capinha", "canudo", "calca_E", "calca_D", "sapato_E", "sapato_D"],
               pares={"mao_roupa": (["mao_D", "mao_E"], ["saia", "saia_corpo"]), "manga_saia": (["manga_E", "manga_D"], ["saia", "saia_corpo", "saia_cintura"]), "ponta_saia": (["capinha_nos"], ["saia"]), "tranca_canudo": (["tranca"], ["canudo"])}, cobre={"perna_saia": (PERNAS, SAIA)}))


def saltos(trab, nomes):
    """Quanto anda cada junta do corpo, a ponta da faca e cada pano de um quadro para o outro (mm), na malha leve."""
    m = A.Modelo(trab, "leve")
    J = {"bacia": "Hips", "cabeça": "Head", "joelho E": "LeftLeg", "joelho D": "RightLeg", "pé E": "LeftFoot", "pé D": "RightFoot", "cotovelo E": "LeftForeArm", "cotovelo D": "RightForeArm", "mão E": "LeftHand", "mão D": "RightHand"}
    for n in nomes or A.ordem(FICHA):
        M = A.ler(trab, n)
        t = []
        for k, o in J.items():
            d = np.linalg.norm(np.diff(A.apl(M[P + o], m.cab[P + o])[:, 0], axis=0), axis=1) * 1000
            t.append(f"{k} {d.max():.0f}@{d.argmax() + 1}")
        for k in ("faca", "saia", "capinha_nos", "tranca"):
            d = np.linalg.norm(np.diff(m.pele_lote(M, m.verts(k)), axis=0), axis=2).max(1) * 1000
            t.append(f"{k} {d.max():.0f}@{d.argmax() + 1}")
        e = max(np.abs(M[o][0] - M[o][-1]).max() for o in M)
        print(f"[{n}] " + "  ".join(t) + f"  emenda {e * 1000:.3f}")


def regua_da_bainha(m, meia=70.):
    """O que é preciso para medir a frente da bainha: vértices da borda, a cintura por cima de cada um, a volta por azimute e as pernas."""
    v = m.verts("saia")
    X = m.V[v]
    az = np.degrees(np.arctan2(X[:, 0], -(X[:, 1] + .02)))
    b = v[(X[:, 2] < X[:, 2].min() + .055) & (np.abs(az) < meia)]
    t = v[X[:, 2] > X[:, 2].max() - .02]
    a = lambda w: np.degrees(np.arctan2(m.V[w][:, 0], -(m.V[w][:, 1] + .02)))  # noqa: E731
    ab, at = a(b), a(t)
    return dict(b=b, az=ab, t=t[np.abs(ab[:, None] - at[None]).argmin(1)], pernas=m.verts(*PERNAS))


def bainha_de(m, M, r):
    """Por quadro e por vértice da borda da frente: comprimento desde a cintura, avanço além da perna mais à frente (m) e altura."""
    B, C_, L = m.pele_lote(M, r["b"]), m.pele_lote(M, r["t"]), m.pele_lote(M, r["pernas"])
    return np.linalg.norm(B - C_, axis=2), L[:, :, 1].min(1)[:, None] - B[:, :, 1], B


def bico_de(r, comp, abre=28.):
    """Quanto cada ponto da borda passa da média dos vizinhos (graus de azimute)."""
    d = np.abs(r["az"][:, None] - r["az"][None])
    W = np.where((d < abre) & (d > 6), 1., 0)
    return comp - comp @ (W / W.sum(1, keepdims=True)).T


def bainha(trab, nomes):
    """Frente da bainha contra a da parada: comprimento (%), quanto passa à frente do joelho ou da canela (mm) e bico (mm), por quadro."""
    for v in ("cheia", "leve"):
        m = A.Modelo(trab, v)
        r = regua_da_bainha(m)
        c0, f0, _ = (x[:1] for x in bainha_de(m, A.ler(trab, "idle-loop"), r))
        print(f"parada ({v}): borda {f0.max() * 1000:.0f} mm à frente da perna")
        for n in nomes or ("run-loop", "walk-loop"):
            c1, f, _ = bainha_de(m, A.ler(trab, n), r)
            k = bico_de(r, c1) - bico_de(r, c0)
            i = lambda x: (x * 1000).round().astype(int).tolist()  # noqa: E731
            print(f"[{n}] ({v})\n   comprimento até (%)", ((c1 / c0).max(1) * 100).round().astype(int).tolist(), "\n   comprimento de (%)", ((c1 / c0).min(1) * 100).round().astype(int).tolist(), "\n   à frente da perna (mm)", i(f.max(1)), "\n   bico (mm)", i(k.max(1)))


def contorno(trab, nomes, escala=100):
    """Quanto muda o contorno contra o quadro 1, visto a 42 graus, na malha leve, e quanto anda a cabeça."""
    from PIL import Image, ImageDraw
    m = A.Modelo(trab, "leve")
    for n in nomes or ("hit",):
        M = A.ler(trab, n)
        T = len(M[P + "Hips"])
        V = [m.pele(M, q) for q in range(T)]
        print(f"[{n}]")
        for nome, az in (("frente", 0), ("lado direito", -90), ("lado esquerdo", 90), ("costas", 180), ("diagonal", 45)):
            a, e = np.radians(az), np.radians(42)
            r = np.array([np.cos(a), np.sin(a), 0])
            u = np.cross(np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]), r)
            k = []
            for v in V:
                xy = np.stack([v @ r * escala + 250, 300 - v @ u * escala], 1)
                im = Image.new("1", (500, 500))
                d = ImageDraw.Draw(im)
                for t in m.F:
                    d.polygon([tuple(xy[i]) for i in t], fill=1)
                k.append(np.array(im))
            y = [int(round((k[0] ^ z).sum() / k[0].sum() * 100)) for z in k]
            print(f"   {nome}: {max(y)}% no {int(np.argmax(y)) + 1}", y)
        h = A.apl(M[P + "Head"], m.cab[P + "Head"])[:, 0]
        print("   cabeça (mm)", np.round(np.linalg.norm(h - h[0], axis=1) * 1000).astype(int).tolist())


A.GIFS = [(n, v) for n in FICHA.acoes for v in ("34", "alto")]
A.VISTA["alto"] = (20, 42)                                                      # a câmera do jogo: 42 graus abaixo da horizontal

if __name__ == "__main__":
    if sys.argv[1:2] == ["saltos"]:
        saltos(sys.argv[2], sys.argv[3:])
    elif sys.argv[1:2] == ["contorno"]:
        contorno(sys.argv[2], sys.argv[3:])
    elif sys.argv[1:2] == ["bainha"]:
        bainha(sys.argv[2], sys.argv[3:])
    else:
        A.principal(FICHA, sys.argv[1:])
