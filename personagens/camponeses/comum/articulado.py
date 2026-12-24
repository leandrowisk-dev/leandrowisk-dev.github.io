"""Braço solto animado pelas juntas, não pela mão: para quedas, em que o corpo rola e uma mão presa ao mundo torceria o ombro.

Cada pose-chave é ombro, cotovelo e punho nas medidas de `bracos.py`, ou um alvo para a palma, que se resolve dentro dos limites
delas (None = a pose anterior). Entre as poses quem se interpola são as juntas: se as chaves são humanas, o caminho também é.

    C.solto = {"Right": Solto((1, 6), [(4, dict(U=(-.5, 0, -.8), dobra=60)), (36, dict(U=..., mao=(x, y, z), pal=(0, 0, 1)))])}
    ...
    def montado(c, M, C):  aplicar(c, M, C)                                      # antes do que está preso às mãos

`U`: para onde vai o úmero, no referencial do peito (+X esquerda dela, -Y frente, +Z cabeça). `mao`, `ded`, `pal`: palma, dedos e
normal da palma no mundo; com `peito=True`, presos ao tronco, em medidas da T-pose. `cot`: altura mínima do cotovelo;
`cot_em`: onde o cotovelo pousa no mundo (opcional), para o braço caído descansar no chão em vez de pairar;
`segue=True`: a procura parte da pose anterior (`U` e os ângulos dela), para duas chaves seguidas não caírem em soluções opostas.
"""
import numpy as np
from scipy.optimize import least_squares

from comum import animacao as A
from comum import bracos as B

P = A.P
PAPEIS = ("roda", "dobra", "prona", "flete", "desvia")
FOLGADO = dict(roda=0., dobra=40., prona=0., flete=5., desvia=0.)
TETO = {k: np.array(B.LIMITES[k], float) + (6, -6) for k in PAPEIS}


class Solto:
    def __init__(self, entra, poses, sai=None):
        self.entra, self.poses, self.sai = entra, poses, sai


def _rx(g):
    c, s, o, i = np.cos(g), np.sin(g), np.zeros_like(g), np.ones_like(g)
    return np.stack([np.stack([i, o, o], -1), np.stack([o, c, -s], -1), np.stack([o, s, c], -1)], -2)


def _curto(a, b):
    """Giro mais curto que leva a em b (T, 3)."""
    v, c = np.cross(a, b), (a * b).sum(-1)[..., None, None]
    K = np.zeros(v.shape[:-1] + (3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -v[..., 2], v[..., 1], v[..., 2], -v[..., 0], -v[..., 1], v[..., 0]
    return np.eye(3) + K + K @ K / np.maximum(1 + c, 1e-3)


def umero(U, roda, s):
    """Rotação do osso `Arm` no referencial do peito: X no eixo, -Y para onde o cotovelo dobra."""
    U = A.nrm(np.asarray(U, float))
    d, f = np.array([0, 0, -1.]), np.array([0, -1., 0])
    n = (_curto(np.broadcast_to(d, U.shape), U) @ f[:, None])[..., 0]
    r = np.radians(roda)[..., None]
    a = n * np.cos(r) + np.cross(U, n) * s * np.sin(r)
    x = U * s
    y = -A.nrm(a - U * (a * U).sum(-1, keepdims=True))
    return np.stack([x, y, np.cross(x, y)], -1)


def juntas(Ru, dobra, prona, flete, desvia, s):
    """Do úmero e dos quatro ângulos: (antebraço, mão), no mesmo referencial."""
    g = np.radians(dobra)
    z = Ru[..., :, 2]
    F = _roda(z, -s * g) @ Ru
    T, (f, d) = _rx(np.radians(prona)), (np.radians(flete), np.radians(desvia))
    L = np.stack([s * np.cos(d) * np.cos(f), np.sin(d), np.cos(d) * np.sin(f)], -1)
    x0 = np.broadcast_to(np.array([s, 0, 0.]), L.shape)
    return F @ _rx(np.radians(np.asarray(prona) * .5)), F @ T @ _curto(L, x0)


def _roda(e, g):
    g = np.asarray(g)[..., None, None]
    K = np.zeros(e.shape[:-1] + (3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 0], K[..., 1, 2], K[..., 2, 0], K[..., 2, 1] = -e[..., 2], e[..., 1], e[..., 2], -e[..., 0], -e[..., 1], e[..., 0]
    return np.eye(3) + np.sin(g) * K + (1 - np.cos(g)) * K @ K


def _pose(c, M, l, S2, Ru, an):
    """Matrizes de deformação de Arm, ForeArm e Hand no mundo, e onde ficam cotovelo e palma."""
    s, cab = A.LADOS[l], c.m.cab
    Rp = S2[..., :3, :3]
    O = A.apl(M[P + l + "Shoulder"], cab[P + l + "Arm"])[:, 0] if M[P + l + "Shoulder"].ndim == 3 else None
    Rf, Rh = juntas(Ru, *an, s)
    Ru, Rf, Rh = Rp @ Ru, Rp @ Rf, Rp @ Rh
    v = lambda R, a: (R @ np.asarray(a, float)[:, None])[..., 0]  # noqa: E731
    E = O + v(Ru, cab[P + l + "ForeArm"] - cab[P + l + "Arm"])
    W = E + v(Rf, cab[P + l + "Hand"] - cab[P + l + "ForeArm"])
    G = W + v(Rh, c.K.palma[l] - cab[P + l + "Hand"])
    return dict(Arm=A.afim(Ru, O - v(Ru, cab[P + l + "Arm"])), ForeArm=A.afim(Rf, E - v(Rf, cab[P + l + "ForeArm"])), Hand=A.afim(Rh, W - v(Rh, cab[P + l + "Hand"])), E=E, W=W, G=G, Rh=Rh)


def _resolve(c, M, l, q, al):
    """Uma pose-chave: devolve (rotação do úmero no peito, os quatro ângulos)."""
    s, i = A.LADOS[l], slice(int(round(q)) - 1, int(round(q)))
    Mi = {k: M[k][i] for k in (P + "Spine2", P + l + "Shoulder")}
    S2 = Mi[P + "Spine2"]
    x0 = np.r_[A.nrm(np.array(al["U"], float)), [al.get(k, FOLGADO[k]) / 60 for k in PAPEIS]]
    alvo = {k: np.array(al[k], float) for k in ("mao", "ded", "pal") if k in al}
    if al.get("peito"):
        alvo = {k: A.apl(S2, v)[0, 0] if k == "mao" else S2[0, :3, :3] @ v for k, v in alvo.items()}

    def monta(x):
        an = [np.array([v * 60]) for v in x[3:]]
        return _pose(c, Mi, l, S2, umero(x[None, :3], an[0], s), an[1:]), umero(x[None, :3], an[0], s)

    def f(x):
        r, _ = monta(x)
        e = [(x - x0) * al.get("manso", .25), [np.linalg.norm(x[:3]) - 1]]
        for k, v in zip(PAPEIS, x[3:]):
            e.append([np.maximum(v * 60 - TETO[k][1], 0) / 8, np.maximum(TETO[k][0] - v * 60, 0) / 8])
        U = x[:3] / np.linalg.norm(x[:3])
        e.append([np.maximum(np.degrees(np.arcsin(np.clip(-s * U[0], -1, 1))) - 40, 0) / 8, np.maximum(np.degrees(np.arcsin(np.clip(U[2], -1, 1))) - 72, 0) / 8])
        if "mao" in alvo:
            e.append((r["G"][0] - alvo["mao"]) / .012)
        if "cot_em" in al:
            e.append((r["E"][0] - np.array(al["cot_em"], float)) / .012)
        if "ded" in alvo:
            e.append((r["Rh"][0] @ [s, 0, 0] - A.nrm(alvo["ded"])) * al.get("vira", 1.5))
        if "pal" in alvo:
            e.append((r["Rh"][0] @ [0, 0, -1.] - A.nrm(alvo["pal"])) * al.get("vira", 1.5))
        e.append([np.maximum(.014 - (r["W"][0, 2] + .175 * s * r["Rh"][0, 2, 0]), 0) / .008])      # ponta dos dedos
        e.append([np.maximum(al.get("cot", .045) - r["E"][0, 2], 0) / .01, np.maximum(al.get("pulso", .030) - r["W"][0, 2], 0) / .01])
        return np.concatenate([np.ravel(v) for v in e])

    if not alvo:
        x = x0
    else:
        x = least_squares(f, x0, x_scale=.3, max_nfev=200).x
    r, Ru = monta(x)
    if alvo and "mao" in alvo:
        d = np.linalg.norm(r["G"][0] - alvo["mao"]) * 1000
        if d > 15:
            print("   braço solto %s %d: palma a %.0f mm do alvo; cotovelo z %.0f" % (l, q, d, r["E"][0, 2] * 1000))
    return Ru[0], x[4:] * 60


def _da_pele(c, M, l, q):
    """A pose que o braço tem no quadro q, nas mesmas medidas."""
    s = A.LADOS[l]
    r = B.medir(c.m, {k: v[q - 1:q] if v.ndim == 3 else v for k, v in M.items()}, l)
    pt = lambda n, o: A.apl(M[P + n][q - 1:q], c.m.cab[P + o])[0, 0]  # noqa: E731
    Rp = M[P + "Spine2"][q - 1, :3, :3]
    U = Rp.T @ A.nrm(pt(l + "ForeArm", l + "ForeArm") - pt(l + "Shoulder", l + "Arm"))
    ro = B.ombro(U[None], (Rp.T @ A.nrm(pt(l + "Hand", l + "Hand") - pt(l + "ForeArm", l + "ForeArm")))[None], s)[2]
    return umero(U[None], ro, s)[0], np.array([r[k][0] for k in PAPEIS[1:]])


def _partida(l, Ru, an):
    """Da rotação do úmero de volta a `U` e `roda`, com os outros ângulos: o ponto de partida da chave seguinte."""
    s = A.LADOS[l]
    U, a = Ru[:, 0] * s, -Ru[:, 1]
    n = _curto(np.array([[0, 0, -1.]]), U[None])[0] @ np.array([0, -1., 0])
    return dict(U=U, roda=float(np.degrees(np.arctan2(s * (a @ np.cross(U, n)), a @ n))), **{k: float(v) for k, v in zip(PAPEIS[1:], an)})


def aplicar(c, M, C):
    """Põe os braços de `C.solto` em M, dedos atrás da mão."""
    for l, so in getattr(C, "solto", {}).items():
        T, q0 = C.T, max(so.entra[0], 1)
        ks = [(q0, *_da_pele(c, M, l, q0))]
        for q, al in so.poses:                                                    # None = fica na pose anterior
            if al is not None and al.get("segue"):
                al = dict(al, **_partida(l, *ks[-1][1:]))
            ks.append((q, *(ks[-1][1:] if al is None else _resolve(c, M, l, q, al))))
        qs = [A.quat(k[1][None])[0] for k in ks]
        for i in range(1, len(qs)):
            qs[i] = -qs[i] if qs[i] @ qs[i - 1] < 0 else qs[i]
        X = np.stack([C.curva(*[(k[0], np.r_[u, k[2] / 60][j]) for k, u in zip(ks, qs)]) for j in range(8)], -1)
        r = _pose(c, M, l, M[P + "Spine2"], A.de_quat(A.nrm(X[:, :4])), [X[:, j] * 60 for j in range(4, 8)])
        w = A.suave(*so.entra, np.arange(1, T + 1))
        pai, H0 = M[P + l + "Shoulder"], M[P + l + "Hand"].copy()
        antes = novo_antes = pai
        for k in ("Arm", "ForeArm", "Hand"):                                      # mistura junta a junta, no referencial do osso-pai
            n = P + l + k
            La, Lb = A.tr(antes[:, :3, :3]) @ M[n][:, :3, :3], A.tr(novo_antes[:, :3, :3]) @ r[k][:, :3, :3]
            R = pai[:, :3, :3] @ A.slerp(La, Lb, w)
            o = A.apl(pai, c.m.cab[n])[:, 0]
            antes, novo_antes, pai = M[n], r[k], A.afim(R, o - A.vez(R, c.m.cab[n]))
            M[n] = pai
        D = M[P + l + "Hand"] @ np.linalg.inv(H0)
        for n in c.m.ossos:
            if n.startswith(P + l + "Hand") and n != P + l + "Hand":
                M[n] = D @ M[n]

