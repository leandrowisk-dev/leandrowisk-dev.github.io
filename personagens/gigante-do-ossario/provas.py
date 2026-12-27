"""Contas de prova: folgas entre partes em cada pose e o que fica abaixo do chão. Serve a malha pesada e a do jogo."""
from __future__ import annotations

import numpy as np

import postura as PO

_PARTES = {  # parte: ossos do esqueleto
    "chifres e cabeça": ("cabeca",), "queixo": ("queixo",), "crista": ("crista_1", "crista_2"), "pescoço": ("pescoco_1", "pescoco_2"), "costelas": ("costelas_E", "costelas_D", "lombo"),
    "omoplata E": ("escapula_E",), "omoplata D": ("escapula_D",), "úmero E": ("umero_E",), "úmero D": ("umero_D",), "antebraço E": ("radio_E", "cubito_E"), "antebraço D": ("radio_D", "cubito_D"),
    "punho E": ("mao_E", "dedos_mao_E"), "punho D": ("mao_D", "dedos_mao_D"), "coxa E": ("femur_E",), "coxa D": ("femur_D",), "canela E": ("tibia_E",), "canela D": ("tibia_D",), "corrente": ("sec_corrente_1", "sec_corrente_2")}
PARES = [("chifres e cabeça", p) for p in ("crista", "omoplata E", "omoplata D", "úmero E", "úmero D", "antebraço E", "antebraço D", "punho E", "punho D", "costelas")]
PARES += [("queixo", p) for p in ("punho E", "punho D", "antebraço E", "antebraço D", "costelas")]
PARES += [(a + " " + l, b) for l in "ED" for a in ("úmero", "antebraço", "punho") for b in ("costelas", "crista")] + [("omoplata E", "crista"), ("omoplata D", "crista"), ("punho E", "punho D"), ("antebraço E", "antebraço D")]
PARES += [(f"canela {l}", "costelas") for l in "ED"] + [(f"coxa {l}", "costelas") for l in "ED"] + [("corrente", "punho E"), ("corrente", "punho D"), ("corrente", "queixo")]


def folgas(malhas, pose, pares=PARES, n=2500, limite=.12):
    """malhas = [(V, F, osso)] no descanso (rígidas). Devolve {par: folga em mm; negativa = entra} abaixo de `limite` m."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    L = pose.leva()
    J = {}
    for k, ossos in _PARTES.items():
        q = [((np.c_[V, np.ones(len(V))] @ L[o].T)[:, :3], F) for V, F, o in malhas if o in ossos]
        if q:
            d = np.cumsum([0] + [len(v) for v, _ in q])
            J[k] = np.vstack([v for v, _ in q]), np.vstack([f + a for (_, f), a in zip(q, d)])
    arv, out = {}, {}

    def arvore(k):
        if k not in arv:
            arv[k] = BVHTree.FromPolygons(J[k][0].tolist(), J[k][1].tolist())
        return arv[k]
    for a, b in pares:
        if a not in J or b not in J:
            continue
        A_, B_ = J[a][0], J[b][0]
        if (A_.min(0) - limite > B_.max(0)).any() or (B_.min(0) - limite > A_.max(0)).any():
            continue
        m = np.inf
        toca = bool(arvore(a).overlap(arvore(b)))              # o sinal só conta se as malhas se cruzarem de facto
        for (P, k) in ((A_, b), (B_, a)):
            lo, hi = J[k][0].min(0) - limite, J[k][0].max(0) + limite
            P = P[((P > lo) & (P < hi)).all(1)]
            P = P[np.random.default_rng(1).permutation(len(P))[:n]]
            T = arvore(k)
            for p in P:
                c, nn, i, d = T.find_nearest(Vector(p), limite)
                if c is not None:
                    s = -1 if toca and (Vector(p) - c).dot(nn) < 0 and d < .10 else 1
                    m = min(m, s * d)
        if m < limite:
            out[f"{a} / {b}"] = round(m * 1000)
    return out


def chao(malhas, pose):
    """(ponto mais baixo em mm, osso) dos cinco mais baixos."""
    L = pose.leva()
    z = {}
    for V, F, o in malhas:
        z[o] = min(z.get(o, 9), float((V @ L[o][2, :3] + L[o][2, 3]).min()))
    return sorted(((round(v * 1000), k) for k, v in z.items()))[:5]


def caixa(malhas, pose):
    L = pose.leva()
    V = np.vstack([V @ L[o][:3, :3].T + L[o][:3, 3] for V, F, o in malhas])
    return V.min(0).round(2), V.max(0).round(2)


def todas(malhas, poses=None):
    for n in poses or PO.POSES:
        p = PO.POSES[n]()
        print(n, *caixa(malhas, p))
        print(n, "| folgas", folgas(malhas, p), "| chão", chao(malhas, p), "| ik", {k: v for k, v in p.erro.items() if v}, getattr(p, "torcao", ""))
