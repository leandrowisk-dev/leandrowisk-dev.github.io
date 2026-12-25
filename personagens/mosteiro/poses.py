"""Poses da gente do mosteiro: a parada e o alto do gesto de `talk`, com o motor do lacaio (`acoes_novas.py`).

    python3 poses.py            # refaz poses.json

    P = poses.Pessoa("aldara")
    M, rel = P.pose("parado")  # {osso: (1, 4, 4)} descanso -> pose no mundo do Blender (m), como em `animacao.py`

Os números de cada pose estão em `POSES`: canais do tronco e dos pés (os mesmos nomes de `animacao.PARADO`), o lugar da ferramenta e onde
cada palma pega. Os braços saem de IK, os dedos fecham até encostar no objeto e os painéis da capa copiam os braços.
"""
import json
import math
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [p for p in (str(AQUI), str(AQUI.parent / "lacaio-do-ermo"), str(AQUI.parents[1] / "estudio")) if p not in sys.path]
import acoes_novas as N  # noqa: E402
import pecas as PC  # noqa: E402

A, P_, LADOS = N.A, N.P, N.LADOS
nrm, eixo_ang, em_volta, afim, base = A.nrm, A.eixo_ang, A.em_volta, A.afim, A.base


def quadro(z, x=None, y=None):
    """3 x 3 com a coluna Z dada e X (ou Y) perto do pedido."""
    z = nrm(np.asarray(z, float))
    if x is not None:
        x = nrm(np.asarray(x, float) - z * (z @ np.asarray(x, float)))
        return np.stack([x, np.cross(z, x), z], 1)
    y = nrm(np.asarray(y, float) - z * (z @ np.asarray(y, float)))
    return np.stack([np.cross(y, z), y, z], 1)


# --- distância (mm) de um ponto, no referencial da ferramenta, à parte que a mão segura
def d_cabo(q):
    return np.hypot(q[..., 0], q[..., 1]) - 16.5


def d_montante(q):
    d = np.stack([np.abs(q[..., 0]) - 21, np.abs(q[..., 1]) - 14], -1)
    return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0)


def d_caixa(q):
    """O tabuleiro, no mundo do descanso."""
    c, h = np.array([0, -375.0, 967.5]), np.array([260.0, 166.0, 22.5])
    d = np.abs(q - c) - h
    return np.linalg.norm(np.maximum(d, 0), axis=-1) + np.minimum(d.max(-1), 0)


PADRAO = {k: v for k, v in A.PARADO.items()} | dict(sp0=(0, 0, 0), sp1=(0, 0, 0), sp2=(0, 0, 0), ombL=(0, 0, 0), ombR=(0, 0, 0), pesc=(0, 0, 0), cabeca=(0, 0, 0))


def _malho(cabeca, topo, sobe=0.0):
    a, b = np.array(cabeca, float), np.array(topo, float)
    z = nrm(b - a)
    return quadro(z, y=(0, 1, 0)), a + z * PC.MALHO["pega"] + [0, 0, sobe]


def _escada():
    a, b = np.array([-174, -387, 0.0]), np.array([-174, -280, 2050.0])
    z = nrm(b - a)
    return quadro(z, x=(-212, 147, 0)), a + z * PC.ESCADA["pega"] + [0, 0, 9.0]


def _caixa(frente=0.0, baixa=0.0, z=0.0):
    """Tabuleiro: descanso -> pose. Anda para a frente e baixa a borda da frente (graus)."""
    R = eixo_ang((1, 0, 0), np.array(float(baixa)))
    p = np.array([0, -215, 967.0])
    return R, p + [0, -frente, z] - R @ p


# tronco e pés em graus e metros; `mao`: (ponto no referencial do objeto, eixo do polegar, direção dos dedos de partida)
POSES = {
    "aldara": {
        "parado": dict(canais=dict(sp0=(1, 0, 0), sp1=(1, 0, 0), pesc=(-4, 0, 0), cabeca=(-6, 0, 0), peL=(.080, -.012), peR=(-.080, -.012), girL=8, girR=-8), joelho=5, arma=_caixa(), linho=None),
        "gesto": dict(canais=dict(sp0=(3, 0, 0), sp1=(3, 0, 0), sp2=(2, 0, 0), pesc=(1, 0, 0), cabeca=(3, 0, 0), peL=(.080, -.012), peR=(-.080, -.012), girL=8, girR=-8), joelho=5, arma=_caixa(105, 6), linho=None),
        "mao": dict(Left=((268, -318, 966), (0, 0, 1), (-.2, -1, 0)), Right=((-273, -318, 966), (0, 0, 1), (.2, -1, 0))), "dist": d_caixa, "objeto": "mundo",
    },
    "rui": {
        "parado": dict(canais=dict(sp0=(5, 0, 0), sp1=(5, 0, 0), sp2=(4, 0, 0), pesc=(6, 0, -10), cabeca=(9, 0, -15), peL=(.24, -.0146), peR=(-.24, -.0146), girL=10, girR=-10), joelho=26, arma=_malho((-340, -368, 73), (-18, -294, 1003)), linho=-14),
        "gesto": dict(canais=dict(sp0=(3, 0, 0), sp1=(3, 0, 0), sp2=(2, 0, 0), pesc=(6, 0, -10), cabeca=(9, 0, -15), peL=(.24, -.0146), peR=(-.24, -.0146), girL=10, girR=-10), joelho=18, arma=_malho((-340, -396, 73), (-18, -326, 1003), 140), linho=-8),
        "mao": dict(Left=((0, 0, 121), (0, 0, 1), (0, -1, 0)), Right=((-3.5, 0, 0), (0, 0, 1), (0, -1, 0))), "dist": d_cabo, "objeto": "arma",
    },
    "telo": {
        "parado": dict(canais=dict(quadril_r=(0, 0, -8), sp0=(2, 0, -4), sp1=(2, 0, -4), sp2=(2, 0, -4), pesc=(0, 0, 14), cabeca=(-4, 0, 21), peL=(.12, -.0146), peR=(-.12, -.0146), girL=4, girR=-14), joelho=8, arma=_escada(), linho=None),
        "gesto": dict(canais=dict(quadril_r=(0, 0, -5), sp0=(2, 0, -1), sp1=(2, 0, -1), sp2=(2, 0, -1), pesc=(-3, 0, 14), cabeca=(-9, 0, 21), peL=(.12, -.0146), peR=(-.12, -.0146), girL=4, girR=-14), joelho=8, arma=_escada(), linho=None,
                      solta=dict(Left=((475, -405, 1215), (-.60, -.50, .62), (.62, -.76, 0)))),
        "mao": dict(Left=((-6, 0, 142), (0, 0, 1), (0, -1, 0)), Right=((4, 0, 0), (0, 0, 1), (0, -1, 0))), "dist": d_montante, "objeto": "arma",
    },
}
# giro da mão em volta do cabo, pega oblíqua e cotovelo: de onde a busca parte (graus)
SEMENTE = {}


class Pessoa:
    def __init__(self, quem, versao="cheia", capa=None):
        self.quem, self.m = quem, N.Modelo(None, versao)
        self.K = N.Corpo(self.m)
        self.K.alcance, self.K.joelho = {}, {}
        self.D = A.Dedos(self.K)
        if capa is not None:                                  # {lado: cKDTree} do que o painel leva: o avental do Rui
            self.K._nuvem = capa

    # ---- corpo -------------------------------------------------------------------------
    def corpo(self, d):
        cor = dict(PADRAO) | d["canais"]
        lo, hi = -.30, .002

        def faz(z):
            C = A.Canais(1, cor | dict(quadril=(cor["quadril"][0], cor["quadril"][1], z)))
            M = self.K.tronco(C)
            for l in LADOS:
                self.K.perna(l, M, C)
            return C, M
        for _ in range(26):                                   # altura da bacia pelo ângulo do joelho
            z = (lo + hi) / 2
            C, M = faz(z)
            j = max(self.K.joelho[l][0] for l in LADOS)
            lo, hi = (z, hi) if j > d["joelho"] else (lo, z)
        self.z = z
        return C, M

    def mao(self, l, M, alvo, polegar, dedos, chave, fr=None):
        """Leva a palma a `alvo` (mm, mundo). Procura giro da mão, obliquidade e cotovelo de menor esforço, longe da capa."""
        z = nrm(np.asarray(polegar, float))
        Ra = quadro(z, y=-np.asarray(dedos, float))[None]
        D = dict(l=l, S=A.apl(M[P_ + l + "Shoulder"], self.m.cab[P_ + l + "Arm"])[:, 0], peito=M["sec_capa"][:, :3, :3], Mc=M["sec_capa"], alvo=np.asarray(alvo, float)[None] / 1000, Ra=Ra)
        nuc = dict(solto=np.array((400, 60, 400.0)), capa=self.K.nuvem_capa())
        larg = fr or (100, 30, 90)
        g = np.array([(a, b, c) for a in range(-larg[0], larg[0] + 1, 20) for b in range(-larg[1], larg[1] + 1, 10) for c in range(-larg[2], larg[2] + 1, 15)], float)

        def custo(x):
            x = np.atleast_2d(x)
            Dt = {k: (np.broadcast_to(v[0], (len(x),) + v.shape[1:]) if isinstance(v, np.ndarray) else v) for k, v in D.items()}
            c, _ = self.K.custo_braco(Dt, x, np.zeros(3), nuc)
            return c + (x[:, 0] / 90) ** 2 * .3
        c = custo(g)
        melhor = None
        from scipy.optimize import minimize
        for i in np.argsort(c)[:4]:
            r = minimize(lambda x: float(custo(x)[0]), g[i], method="Nelder-Mead", options=dict(xatol=.05, fatol=1e-4, maxiter=400))
            if melhor is None or r.fun < melhor.fun:
                melhor = r
        r = self.K.por_braco(l, M, D, melhor.x[None])
        return r, dict(p=[round(float(q), 1) for q in melhor.x], custo=round(float(melhor.fun), 2), **{k: round(float(r[k][0]), 1) for k in ("torce", "dobra", "lat", "fr", "cot", "sobra")}, falta=round(float(r["falta"][0]) * 1000, 1))

    # ---- dedos -------------------------------------------------------------------------------
    def dedos(self, l, M, dist, inv):
        """Fecha cada dedo até encostar, sem entrar no objeto. `inv` = mundo -> referencial do objeto (m)."""
        s, B = LADOS[l], M[P_ + l + "Hand"][0] @ self.m.rest[P_ + l + "Hand"]
        mede = lambda q: dist((q @ inv[:3, :3].T + inv[:3, 3]) * 1000)  # noqa: E731
        G = np.stack(np.meshgrid(np.arange(-6, 93, 4.), np.arange(0, 105, 4.), np.array([.35, .7, 1.0]), indexing="ij"), -1).reshape(-1, 3)
        G[:, 2] = np.minimum(G[:, 2] * G[:, 1], 45)
        v, rel = [], {}
        for d in self.D.NOMES:
            _, r_, pts = self.D._cadeia(l, d)
            if not len(pts[0]):
                v += [0, 0, 0]
                continue
            q = self.D._poe(B, r_, pts, [eixo_ang((0, 0, 1), -s * G[:, k]) for k in range(3)])
            D = [mede(x).min(-1) for x in q]
            c = sum(np.minimum(np.abs(x), 60) * w + np.maximum(-x - .4, 0) * 25 for x, w in zip(D, (.6, 1.0, 1.1))) + .02 * np.abs(G[:, 1] - G[:, 0]) + .012 * G.sum(1)
            if len(v) >= 3 and any(v[-3:]):
                c = c + .04 * np.abs(G[:, :2] - np.array(v[-3:-1])).sum(1)
            j = c.argmin()
            v += list(G[j])
            rel[d] = [round(float(x[j]), 1) for x in D]
        n = np.array(v).reshape(4, 3)
        if not n[0].any() and n[1].any():                    # a leve tem dois dedos por bloco: o par copia o vizinho
            n[0], n[3] = n[1], n[2]
        v = list(n.ravel())
        _, r_, pts = self.D._cadeia(l, "Thumb")
        sorte, teto = np.random.default_rng(3), np.array([55, 40, 55, 40, 20, 20.])
        X = sorte.uniform(-1, 1, (12000, 6)) * teto
        X[0] = 0
        rp = self.D._rot_polegar
        viz = np.concatenate([self.D._poe(B, *self.D._cadeia(l, d)[1:], [eixo_ang((0, 0, 1), np.array([-s * n[i][k]])) for k in range(3)])[k][0] for i, d in enumerate(self.D.NOMES) if len(self.D._cadeia(l, d)[2][0]) for k in range(3)])
        from scipy.spatial import cKDTree
        kd = cKDTree(viz)
        for volta in range(8):
            q = self.D._poe(B, r_, pts, [rp(X[:, 0], X[:, 1], X[:, 2]), rp(X[:, 3], 0 * X[:, 3], X[:, 4]), eixo_ang((1, 0, 0), np.maximum(X[:, 5], 0))])
            D = [mede(x).min(-1) for x in q]
            c = .4 * np.abs(D[1]) + np.abs(D[2]) + sum(np.maximum(-w - .4, 0) * 25 for w in D) + np.abs(X).sum(1) * .012
            for w in q[1:]:
                c += 4000 * np.maximum(.0105 - kd.query(w.reshape(-1, 3), distance_upper_bound=.02)[0].reshape(w.shape[:-1]).clip(0, .02).min(-1), 0)
            o = np.argsort(c)[:50]
            if volta < 7:
                X = np.concatenate([X[o], np.clip(X[sorte.choice(o, 2500)] + sorte.normal(0, 12 * .7 ** volta, (2500, 6)), -teto, teto)])
        v += list(X[o[0]] * [1, 1, 1, 1, 1, 1])
        v[-1] = max(v[-1], 0)
        rel["Thumb"] = [round(float(x[o[0]]), 1) for x in D]
        self.D.por(l, M, np.array(v)[None])
        return rel

    # ---- tudo ------------------------------------------------------------------------------------
    def pose(self, nome):
        Q = POSES[self.quem]
        d = Q[nome]
        C, M = self.corpo(d)
        R, t = d["arma"]
        rest = self.m.rest["sec_arma"]
        if Q["objeto"] == "mundo":                            # modelado já no lugar: a pose é o deslocamento
            M["sec_arma"] = afim(R[None], t[None] / 1000)
            inv = np.linalg.inv(M["sec_arma"][0])
            leva = lambda p: R @ np.asarray(p, float) + t  # noqa: E731
        else:
            W = afim(R[None], t[None] / 1000)
            M["sec_arma"] = W @ np.linalg.inv(rest)[None]
            inv = np.linalg.inv(W[0])
            leva = lambda p: R @ np.asarray(p, float) + t  # noqa: E731
        rel = dict(joelho=[round(float(self.K.joelho[l][0]), 1) for l in LADOS], bacia_z=round(self.z * 1000, 1))
        for l in LADOS:
            solta = d.get("solta", {}).get(l)
            if solta:
                r, q = self.mao(l, M, *solta, l, fr=(60, 30, 90))
                self.D.por(l, M, np.array([4, 10, 6, 5, 8, 5, 6, 8, 5, 8, 9, 6, 0, 0, 0, 0, 0, 0], float)[None])
            else:
                alvo, eixo, ded = Q["mao"][l]
                r, q = self.mao(l, M, leva(alvo), R @ np.array(eixo, float), R @ np.array(ded, float) if Q["objeto"] == "mundo" else np.array(ded, float), l)
                q["dedos"] = self.dedos(l, M, Q["dist"], inv)
            rel[l] = q
            C_ = np.zeros(1)
            n = "sec_capa_E" if l == "Left" else "sec_capa_D"
            M[n] = M["sec_capa"] @ em_volta(N.Corpo.painel_do_braco(r["Up"], LADOS[l]) @ eixo_ang((0, 1, 0), C_), self.m.cab[n])
        M["sec_capa_T"] = M["sec_capa"].copy()
        inc = float(np.degrees(np.arctan2(-M["sec_capa"][0, 1, 2], M["sec_capa"][0, 2, 2])))
        g = d["linho"] if d["linho"] is not None else -min(max(inc, 0) * .85, 12)
        M["sec_linho"] = M["sec_capa"] @ em_volta(eixo_ang((1, 0, 0), np.array([float(g)])), self.m.cab["sec_linho"])
        return M, rel

    def local(self, M):
        """{osso: (translação, quaternion x y z w)} dos nós do .glb: é só pôr no `Node3D`, `Bone` ou `Transform`."""
        G = N.G2B
        out = {}
        W = {n: np.linalg.inv(G) @ M[n][0] @ self.m.rest[n] for n in self.m.ossos}
        for n in self.m.ossos:
            p = self.m.pai[n]
            L = np.linalg.inv(W[p]) @ W[n] if p else W[n]
            q = A.quat(L[None, :3, :3])[0]
            out[n] = ([round(float(x), 6) for x in L[:3, 3]], [round(float(x), 6) for x in (*q[1:], q[0])])
        return out


def principal():
    out, rels = {"_sobre": "Por pessoa e pose, cada nó do .glb: [translação (m), quaternion (x, y, z, w)], locais. Calculado por poses.py."}, {}
    for quem in POSES:
        p = Pessoa(quem)
        out[quem] = {}
        for nome in ("parado", "gesto"):
            M, rel = p.pose(nome)
            out[quem][nome] = p.local(M)
            print(quem, nome, json.dumps(rel, ensure_ascii=False))
    t = json.dumps(out, ensure_ascii=False, separators=(",", ":"))
    (AQUI / "poses.json").write_text(t.replace('},"', '},\n"').replace('{"parado"', '{\n"parado"') + "\n", encoding="utf-8")


if __name__ == "__main__":
    principal()
