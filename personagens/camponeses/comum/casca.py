"""Casca dupla (setor Animador): o avesso de um pano não pode furar a face de fora quando ele dobra.

A face de fora e o avesso (`*avesso*` e `forro`) ficam a poucos milímetros e têm malhas diferentes: a do avesso é mais aberta. Numa dobra
funda a face de fora acompanha a curva e o avesso corta caminho pela corda, saindo na frente em manchas recortadas.

    c = Casca(modelo)                    # pares achados no descanso: ponto do avesso -> ponto de fora na frente dele
    d = c.distancia(M)                   # (T, n) mm; negativo = o avesso passou para a frente
    c.a_vista(M)                         # o que se vê do avesso, em cm², de 12 lados
    recuar({versao: (modelo, [M, ...])}, arquivo)   # quanto cada vértice do avesso recua, no descanso, para nunca furar -> .json
    aplicar(ob, versao, arquivo)         # move os vértices (sem tocar em UV, pesos nem contagem)
"""
import json
import pathlib

import numpy as np
from mathutils.bvhtree import BVHTree

P = "mixamorig:"
ARQUIVO = "acerto_casca.json"                                                   # na pasta do personagem; `animacao.preparar` aplica


def _nrm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def _bari(p, a, b, c):
    v0, v1, v2 = b - a, c - a, p - a
    d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
    k = max(d00 * d11 - d01 * d01, 1e-18)
    y, z = (d11 * d20 - d01 * d21) / k, (d00 * d21 - d01 * d20) / k
    return np.array([1 - y - z, y, z])


class Casca:
    def __init__(self, m, n=5, alcance=.045, parecido=.35):
        self.m = m
        dentro = [p for p in m.peca if ("avesso" in p or p == "forro") and len(m.peca[p])]
        fora = [p for p in m.peca if p not in dentro and len(m.peca[p])]
        self.dentro = dentro
        self.v = np.zeros((0, 3), int)
        if not dentro:
            self.n = 0
            return
        F, dono = m.tris(*fora), np.concatenate([[p] * len(m.peca[p]) for p in fora])
        arv = BVHTree.FromPolygons(m.V.tolist(), F.tolist())
        nf = _nrm(np.cross(m.V[F[:, 1]] - m.V[F[:, 0]], m.V[F[:, 2]] - m.V[F[:, 0]]))
        w = np.array([(a, b, n - a - b) for a in range(n + 1) for b in range(n + 1 - a)]) / n
        tri, bar, par, pb, peca, ar, dp = [], [], [], [], [], [], []
        for p in dentro:
            for t in m.tris(p):
                X = m.V[t]
                k = np.cross(X[1] - X[0], X[2] - X[0])
                a = np.linalg.norm(k) / 2
                if a < 1e-10:
                    continue
                k = k / (2 * a)
                for b in w:
                    q = b @ X
                    h = arv.ray_cast((q + k * .0004).tolist(), (-k).tolist(), alcance)
                    if h[0] is None or nf[h[2]] @ k > -.5:                    # fora da face de fora no descanso, ou outra peça no caminho
                        continue
                    wb = _bari(np.array(h[0]), *m.V[F[h[2]]])
                    if abs(b @ m.W[t] - wb @ m.W[F[h[2]]]).sum() / 2 > parecido:            # é outra peça, ou a outra aba: não anda junto
                        continue
                    tri.append(t), bar.append(b), par.append(F[h[2]]), pb.append(wb), peca.append(dono[h[2]]), ar.append(a / len(w)), dp.append(p)
        self.v, self.b, self.p, self.pb = (np.array(x) for x in (tri, bar, par, pb))
        self.peca, self.dp, self.area, self.n = np.array(peca), np.array(dp), np.array(ar), len(tri)
        self.usa = np.unique(np.concatenate([self.v.ravel(), self.p.ravel()])) if self.n else np.zeros(0, int)
        self.ix = np.full(len(m.V), -1)
        self.ix[self.usa] = np.arange(len(self.usa))

    def _pos(self, M):
        X = self.m.pele_lote(M, self.usa)
        t = X[:, self.ix[self.p]]                                               # (T, n, 3, 3)
        q = np.einsum("nk,tnkc->tnc", self.b, X[:, self.ix[self.v]])
        r = np.einsum("nk,tnkc->tnc", self.pb, t)
        return q, r, _nrm(np.cross(t[:, :, 1] - t[:, :, 0], t[:, :, 2] - t[:, :, 0]))

    def distancia(self, M):
        """(T, n) mm da face de fora ao avesso, pela normal da face de fora já deformada."""
        if not self.n:
            return np.full((len(M[P + "Hips"]), 1), 9.0)
        q, r, k = self._pos(M)
        return ((r - q) * k).sum(-1) * 1000

    def _ve(self, M, quadros=None, passo=.007, fundo=.025):
        """Para cada quadro e vista: (quadro, direção, [(face do avesso, ponto, mm até a face de fora)])."""
        m = self.m
        nomes = list(m.peca)
        dono = np.zeros(len(m.F), int)
        for i, k in enumerate(nomes):
            dono[m.peca[k]] = i
        pares = {(nomes.index(x), nomes.index(y)) for x, y in {(str(x), str(y)) for x, y in zip(self.dp, self.peca)}}
        dentro = {x for x, _ in pares}
        for t in range(0, len(M[P + "Hips"]), 2) if quadros is None else quadros:
            V = m.pele(M, t)
            arv, c = BVHTree.FromPolygons(V.tolist(), m.F.tolist()), V[self.usa]
            for z, e in [(k * 45, 10) for k in range(8)] + [(k * 90, 52) for k in range(4)]:
                z, e = np.radians(z), np.radians(e)
                d = np.array([np.sin(z) * np.cos(e), -np.cos(z) * np.cos(e), np.sin(e)])
                u = _nrm(np.cross([0, 0, 1.], d))
                w = np.cross(d, u)
                s = c @ np.c_[u, w]
                lo, hi, achou = s.min(0), s.max(0), []
                for x in np.arange(lo[0], hi[0], passo):
                    for y in np.arange(lo[1], hi[1], passo):
                        h = arv.ray_cast((u * x + w * y + d * 4).tolist(), (-d).tolist(), 8)
                        if h[0] is None or int(dono[h[2]]) not in dentro or np.dot(np.array(h[1]), d) > 0:    # de frente para quem olha: é o avesso mesmo
                            continue
                        g = arv.ray_cast((np.array(h[0]) - d * 1e-5).tolist(), (-d).tolist(), fundo)
                        if g[0] is not None and (int(dono[h[2]]), int(dono[g[2]])) in pares and np.dot(np.array(g[1]), d) > .1:
                            achou.append((h[2], np.array(h[0]), g[3] * 1000, nomes[dono[h[2]]]))
                if achou:
                    yield t, d, V, achou

    def a_vista(self, M, quadros=None, passo=.007):
        """{peça de dentro: (cm² na pior vista, quadro, mm que ela passou à frente)}: o que se vê do avesso onde deveria estar a face de fora.
        Olha de 8 lados na altura do olho e de 4 a 52°. O avesso visto por trás, por baixo da barra ou no fundo da abertura não conta."""
        o = {}
        if not self.n:
            return o
        for t, _, _, achou in self._ve(M, quadros, passo):
            for k in {x[3] for x in achou}:
                mm = [x[2] for x in achou if x[3] == k]
                if len(mm) * passo ** 2 * 1e4 > o.get(k, (0,))[0]:
                    o[k] = (round(len(mm) * passo ** 2 * 1e4, 1), t + 1, round(float(np.median(mm)), 1))
        return o


def recuar(dados, arquivo, folga=1.2, teto=.032, teto_forro=.014, fora=()):
    """Menor recuo de cada vértice do avesso que o deixa atrás da face de fora em todos os quadros. dados: {versao: (Modelo, [M de cada ação])}.
    `fora`: ossos cujo avesso nunca recua: ferramenta rígida não dobra, e escondida pela escala mede quase zero e iria ao teto."""
    from scipy.optimize import linprog
    from scipy.sparse import coo_matrix, hstack, identity
    sai, rel = {}, {}
    for versao, (m, Ms) in dados.items():
        c = Casca(m)
        so = np.setdiff1d(np.unique(c.v), m.verts(*[p for p in m.peca if p not in c.dentro]))        # só vértices que são do avesso e de mais ninguém
        so = so[~np.isin(m.W[so].argmax(1), [m.ossos.index(o) for o in fora if o in m.ossos])]
        N = np.zeros_like(m.V)
        for p in c.dentro:
            f = m.tris(p)
            k = np.cross(m.V[f[:, 1]] - m.V[f[:, 0]], m.V[f[:, 2]] - m.V[f[:, 0]])
            for j in range(3):
                np.add.at(N, f[:, j], k)
        N = _nrm(N)
        col = np.full(len(m.V), -1)
        col[so] = np.arange(len(so))
        li, co, va, nec, r0 = [], [], [], [], 0
        for M in Ms:
            q, r, k = c._pos(M)
            g = ((r - q) * k).sum(-1)
            X = m.pele_lote(M, c.usa)[:, c.ix[c.v]]
            ki = _nrm(np.cross(X[:, :, 1] - X[:, :, 0], X[:, :, 2] - X[:, :, 0]))
            g = np.where((k * ki).sum(-1) < -.3, g, 9.)                         # onde o pano amassou e a face virou, a normal não diz para que lado recuar
            R = {o: M[o][:, :3, :3] for o in m.ossos}
            alvo = folga / 1000
            T, I = np.nonzero(g < alvo)
            if not len(T):
                continue
            # quanto um metro de recuo em cada vértice aumenta a distância naquele quadro
            for j in range(3):
                vi = c.v[I, j]
                a = np.zeros(len(T))
                for i, o in enumerate(m.ossos):
                    w = m.W[vi, i]
                    s = w > 0
                    if s.any():
                        a[s] += w[s] * (np.einsum("nij,nj->ni", R[o][T[s]], N[vi[s]]) * -k[T[s], I[s]]).sum(1)
                ok = col[vi] >= 0
                li.append(r0 + np.nonzero(ok)[0]), co.append(col[vi][ok]), va.append((a * c.b[I, j])[ok])
            nec.append((alvo - g)[T, I])
            r0 += len(T)
        if not r0:
            sai[versao], rel[versao] = [], "nada a fazer"
            continue
        G = coo_matrix((np.concatenate(va), (np.concatenate(li), np.concatenate(co))), (r0, len(so))).tocsr()
        nec = np.concatenate(nec)
        ff = np.isin(so, m.verts("forro")) if "forro" in m.peca else np.zeros(len(so), bool)
        lim = [(0, teto_forro if f else teto) for f in ff]
        x = linprog(np.r_[np.ones(len(so)), np.full(r0, 30.)], A_ub=-hstack([G, identity(r0)]).tocsr(), b_ub=-nec, bounds=lim + [(0, None)] * r0, method="highs").x
        d = x[:len(so)]
        D = np.zeros_like(m.V)
        D[so] = N[so] * d[:, None]
        # o verso do próprio avesso (no forro) vai junto com ele
        av = [p for p in c.dentro if p != "forro"]
        if av and "forro" in m.peca:
            f = m.tris(*av)
            arv = BVHTree.FromPolygons(m.V.tolist(), f.tolist())
            for v in m.verts("forro"):
                h = arv.find_nearest(m.V[v].tolist(), .0016)
                if h[0] is not None:
                    z = _bari(np.array(h[0]), *m.V[f[h[2]]]) @ D[f[h[2]]]
                    D[v] = z if np.linalg.norm(z) > np.linalg.norm(D[v]) else D[v]
        mexe = np.nonzero(np.linalg.norm(D, axis=1) > 5e-5)[0]
        sai[versao] = [[int(round(float(z) * 1e5)) for z in np.r_[m.V[v], m.V[v] + D[v]]] for v in mexe]
        rel[versao] = dict(vertices=len(mexe), maior_mm=round(float(np.linalg.norm(D, axis=1).max() * 1000), 1), sobra_mm=round(float(x[len(so):].max() * 1000), 1), pontos=r0)
    pathlib.Path(arquivo).write_text(json.dumps(sai, separators=(",", ":")).replace("],[", "],\n["), encoding="utf-8")
    return rel


def aplicar(ob, versao, arquivo, tol=1.2e-5):
    """Move os vértices da tabela. `ob` em repouso; coordenadas da malha em metros. Devolve quantos mudou."""
    a = pathlib.Path(arquivo)
    if not a.exists():
        return 0
    lin = np.array(json.loads(a.read_text(encoding="utf-8")).get(versao, []), float).reshape(-1, 6) * 1e-5
    if not len(lin):
        return 0
    me = ob.data
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    from scipy.spatial import cKDTree
    kd, n = cKDTree(co.astype(float)), 0
    for r in lin:
        aqui = kd.query_ball_point(r[:3], tol * 2)
        if not aqui and not kd.query_ball_point(r[3:], tol * 2):
            raise ValueError(f"casca, {versao}: não achei o vértice {r[:3]}; a malha mudou, refaça a tabela")
        for i in aqui:
            co[i] = r[3:]
            n += 1
    me.vertices.foreach_set("co", co.ravel())
    me.update()
    return n
