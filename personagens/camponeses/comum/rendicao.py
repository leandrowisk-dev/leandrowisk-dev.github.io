"""A rendição (`yield` e `yield-loop`): o que serve a todos. O gesto é de cada um, na `animacao.py` da pasta dele.

O laço se resolve primeiro e fica em `c.rendida`. O `yield` sai do idle-loop, larga a ferramenta e, nos últimos quadros, chega à pose do
quadro 1 do laço, em todos os ossos e já na velocidade dele. A ferramenta fica parada no chão, fora do referencial do peito (`segue` 0)."""
import numpy as np

from . import animacao as A
from .animacao import P


def deitada(c, peca, eixo, face, ponto, em=0.):
    """Pose de uma ferramenta comprida pousada no chão: +Z dela no rumo `eixo` (x, y), `face` = para onde olha o +X dela, `ponto` (x, y) = onde fica o ponto de z local `em` (m).
    A inclinação é a que faz as duas metades tocarem o chão. Devolve (quaternion, origem)."""
    e = A.nrm(np.array([*eixo, 0.]))
    Vs = [m.V[m.verts(peca)] for m in (c.m, c.leve)]
    L = [A.apl(np.linalg.inv(m.rest["sec_arma"])[None], v)[0] for m, v in zip((c.m, c.leve), Vs)]

    def R_(g):
        z = e * np.cos(g) + np.array([0, 0, np.sin(g)])
        x = np.array(face, float)
        x = A.nrm(x - z * (x @ z))
        return np.stack([x, np.cross(z, x), z], -1)
    meio = np.mean([v[:, 2].mean() for v in L])

    def dif(g):
        R = R_(g)
        return np.mean([(v[v[:, 2] < meio] @ R.T)[:, 2].min() - (v[v[:, 2] >= meio] @ R.T)[:, 2].min() for v in L])
    a, b = -.3, .3
    for _ in range(40):
        g = (a + b) / 2
        a, b = (a, g) if dif(g) < 0 else (g, b)                                  # ponta mais alta = a metade de cá mais funda
    R = R_(g) if abs(dif(g)) < 1e-3 else R_(0.)
    p = np.array([*ponto, 0.]) - R @ np.array([0, 0, em])
    p[2] = -min((v @ R.T)[:, 2].min() for v in L)
    return A.quat(R[None])[0], p


def maos_no_peito(c, C):
    """As mãos livres foram dadas na pose parada: passa-as ao mundo, levadas pelo peito, e solta a ferramenta dele (`segue` 0)."""
    D = c.corpo(C)[0][P + "Spine2"] @ np.linalg.inv(c.K.peito0)
    for k in "LR":
        C["mao" + k] = A.vez(D[:, :3, :3], C["mao" + k]) + D[:, :3, 3]
        for n in ("ded", "pal"):
            C[n + k] = A.vez(D[:, :3, :3], C[n + k])
    C["segue"] = np.zeros((C.T, 1))


def guarda(c, C, M):
    c.rendida = C, M
    return M


def laco(c):
    if not hasattr(c, "rendida"):
        c.f.acoes["yield-loop"](c)
    return c.rendida


def chega(c, C, sai=14):
    """Antes de resolver: os canais do `yield` acabam nos do laço."""
    A.costura(C, laco(c)[0], 0, sai)


def funde(c, M, sai=14, pano=18, fixos=("sec_arma",)):
    """Depois de resolver: braços e panos acabam nos do laço, osso por osso, no referencial do pai. `fixos`: ossos da ferramenta pousada."""
    L, T = laco(c)[1], len(M[P + "Hips"])
    n, q = len(L[P + "Hips"]) - 1, np.arange(T)
    V = {o: x.copy() for o, x in M.items()}
    j, pior = (q - (T - 1)) % n, (0, "")
    for o in c.m.ossos:                                                          # do pai para o filho
        if o == P + "Hips" or o in fixos:
            M[o][-1] = L[o][0]
            continue
        k, r = c.m.pai[o], c.m.cab[o]
        a, b = np.linalg.inv(V[k]) @ V[o], (np.linalg.inv(L[k]) @ L[o])[j]
        w = A.suave(T - 1 - (pano if o.startswith("sec_") else sai), T - 1, q)[:, None, None]
        d = np.linalg.norm(a[-1] - b[-1])
        pior = max(pior, (round(float(d), 3), o))
        x = a * (1 - w) + b * w
        if not o.startswith("sec_"):                                                          # osso do corpo: só giro
            R = A.slerp(a[:, :3, :3], b[:, :3, :3], w[:, 0, 0])
            t = A.apl(x, r)[:, 0]
            x = A.afim(R, t - A.vez(R, np.broadcast_to(r, (T, 3))))
        M[o] = M[k] @ x
        M[o][-1] = L[o][0]
    print("   rendição: maior diferença antes de fundir", pior)
    return M
