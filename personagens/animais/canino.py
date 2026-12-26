"""Malha da família canina: anéis à volta do corpo, encostados à forma do bicho, com laços onde ele dobra.

O bicho dá a `Forma` e uma `Receita` (onde ficam os anéis); daqui saem vértices, faces, ilhas do atlas e pesos nos 30 ossos.
Tudo em mm, na pose de descanso. O que é do lado esquerdo faz-se uma vez e espelha-se."""
from __future__ import annotations

import json
import pathlib

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent


class Ossos:
    """O esqueleto da família, lido de esqueletos.json, com os dois lados."""

    def __init__(self, familia="canino", trocas=None):
        d = json.loads((AQUI / "esqueletos.json").read_text(encoding="utf-8"))["familias"][familia]
        self.dados, self.nomes, self.pai, self.cab, self.pta = d, [], {}, {}, {}
        for o in d["ossos"]:
            o = o | (trocas or {}).get(o["nome"], {})
            for s, l_ in (("_E", 1), ("_D", -1)) if o["nome"].endswith("_E") else (("", 1),):
                n, p = o["nome"].removesuffix("_E") + s, o["pai"]
                self.pai[n] = p.removesuffix("_E") + s if p and p.endswith("_E") else p
                self.cab[n], self.pta[n] = np.array(o["cabeca"], float) * [l_, 1, 1], np.array(o["ponta"], float) * [l_, 1, 1]
        ordem, falta = [], list(self.pai)                    # o pai vem sempre antes
        while falta:
            for n in list(falta):
                if self.pai[n] is None or self.pai[n] in ordem:
                    ordem.append(n)
                    falta.remove(n)
        self.nomes = ordem
        self.i = {n: k for k, n in enumerate(ordem)}


class Obra:
    """Junta vértices e faces; cada face sabe a ilha do atlas e a parte do corpo."""

    def __init__(self, ossos):
        self.V, self.F, self.ilha, self.parte, self.W, self.oss = [], [], [], [], [], ossos
        self.cortes, self.lado_de = set(), {}

    def vert(self, P, w):
        """w: {osso: peso} ou lista deles, um por ponto."""
        P = np.asarray(P, float).reshape(-1, 3)
        n = len(self.V)
        for i, p in enumerate(P):
            self.V.append(p)
            d = w[i] if isinstance(w, list) else w
            x = np.zeros(len(self.oss.nomes))
            for k, v in d.items():
                x[self.oss.i[k]] += v
            self.W.append(x)
        return list(range(n, n + len(P)))

    def face(self, vs, ilha, parte):
        vs = [v for i, v in enumerate(vs) if v != vs[i - 1]]
        if len(set(vs)) >= 3:
            self.F.append(tuple(vs))
            self.ilha.append(ilha)
            self.parte.append(parte)

    def faixa(self, a, b, ilha, parte, fecha=True):
        """Une dois anéis com o mesmo número de pontos."""
        n = len(a)
        for i in range(n if fecha else n - 1):
            j = (i + 1) % n
            self.face([a[i], a[j], b[j], b[i]], ilha, parte)

    def leque(self, a, c, ilha, parte, fecha=True):
        for i in range(len(a) if fecha else len(a) - 1):
            self.face([a[i], a[(i + 1) % len(a)], c], ilha, parte)

    def corte(self, *cadeias):
        """Costura do atlas ao longo de cadeias de vértices."""
        for c in cadeias:
            for a, b in zip(c[:-1], c[1:]):
                self.cortes.add((min(a, b), max(a, b)))


def anel(forma, c, frente, lado, ang, so=None):
    """Raios a partir do centro no plano (frente, lado): ângulo 0 = `frente`, 90 = `lado`."""
    a = np.radians(ang)
    D = np.cos(a)[:, None] * np.asarray(frente, float) + np.sin(a)[:, None] * np.asarray(lado, float)
    return forma.raio(np.tile(c, (len(D), 1)), D, so=so)


def pesos_corrente(oss, cadeia, juntas, s):
    """Peso ao longo de uma corrente: cadeia = ossos; juntas = [(posição, meia largura)] entre cada par; s = posição."""
    w = {cadeia[0]: 1.}
    for o, (p, m) in zip(cadeia[1:], juntas):
        t = np.clip((s - p + m) / (2 * m), 0, 1)
        t = t * t * (3 - 2 * t)
        w = {k: v * (1 - t) for k, v in w.items()}
        w[o] = t
    return {k: v for k, v in w.items() if v > 1e-3}


def mistura(a, b, t):
    out = {k: v * (1 - t) for k, v in a.items()}
    for k, v in b.items():
        out[k] = out.get(k, 0) + v * t
    return out


def tubo_do_corpo(ob, forma, R, oss):
    """Do rabo ao nariz: anéis R.aneis = [(y, z, inclinação em graus, [ângulos de 0 a 180], peso ao longo)]. Devolve os índices [anel][j]."""
    N = 2 * (len(R.aneis[0][3]) - 1)
    m = N // 2
    A = []
    tronco = R.so_corpo
    for k, (y, z, inc, th, w) in enumerate(R.aneis):
        a = np.radians(inc)                                  # inclinação: o alto do anel recua (+Y) quando positiva
        P = anel(forma, (0, y, z), (0, np.sin(a), np.cos(a)), (1, 0, 0), np.asarray(th, float), tronco)
        if k < R.livre:
            P = forma.encostar(P, 5)
        P[[0, m], 0] = 0
        P = np.vstack([P, P[1:m][::-1] * [-1, 1, 1]])
        A.append(ob.vert(P, [R.peso_corpo(p, w) for p in P]))
    furo = {}
    for k in range(len(A) - 1):
        if k >= R.boca:
            break
        for j in range(N):
            jj = min(j, N - 1 - j)                           # quadro j liga j e j+1; o do lado direito é N-1-j
            dentro = [n for n, (k0, k1, j0, j1) in R.furos.items() if k0 <= k < k1 and j0 <= jj < j1]
            if dentro:
                continue
            ob.face([A[k][j], A[k][(j + 1) % N], A[k + 1][(j + 1) % N], A[k + 1][j]], R.ilha(k), R.nome_parte(k))
    for n, (k0, k1, j0, j1) in R.furos.items():
        # contorno do furo: começa a meio da frente (anel k1), sobe, vai para trás por cima, desce e volta por dentro
        f = [(k1, j) for j in range(j1, j0, -1)] + [(k, j0) for k in range(k1, k0, -1)] + [(k0, j) for j in range(j0, j1)] + [(k, j1) for k in range(k0, k1)]
        furo[n] = f
    return A, furo


def perna(ob, forma, A, furo, L, oss, lado, nome, meios):
    """Uma perna: do contorno do furo aos dedos. L.aneis = [(centro, frente(y,z), {peso}, so)]; `meios` = [(quanto, peso(p, base))]."""
    N = len(A[0])
    idx = [A[k][j if lado > 0 else (N - j) % N] for k, j in furo]
    n = len(idx)
    B = np.array([ob.V[i] for i in idx]) * [lado, 1, 1]
    livres = []
    ang = np.arange(n) * 360. / n
    for c, fr, w, so, an in L:
        fr = np.array([0, *fr], float) / np.hypot(*fr)
        livres.append((anel(forma, c, fr, (1, 0, 0), ang if an is None else np.asarray(an, float), so), w))
    P0 = livres[0][0]
    # roda o contorno até casar com o primeiro anel livre
    cb, c0 = B - B.mean(0), P0 - P0.mean(0)
    ref = np.stack([-cb[:, 1], cb[:, 2] * .9 + cb[:, 0] * .8], 1)      # frente; cima ou fora = lado de fora
    alvo = np.stack([-c0[:, 1], c0[:, 0]], 1)
    ref /= np.linalg.norm(ref, axis=1, keepdims=True)
    alvo /= np.linalg.norm(alvo, axis=1, keepdims=True)
    r = max(range(n), key=lambda q: (np.roll(ref, -q, 0) * alvo).sum())
    idx, B = idx[r:] + idx[:r], np.roll(B, -r, 0)
    M = []
    for t, w in meios:                                       # raios a partir do meio do membro; quem sairia pelo outro lado do corpo encosta à pele mais próxima
        P = B * (1 - t) + P0 * t
        c = np.array([B[:, 0].max() * .55 + B[:, 0].min() * .45, *B.mean(0)[1:]]) * (1 - t) + P0.mean(0) * t
        D = P - c
        D /= np.linalg.norm(D, axis=1)[:, None]
        d0 = P0 - P0.mean(0)
        d0 /= np.linalg.norm(d0, axis=1)[:, None]
        D = D * (1 - min(1, 1.3 * t)) + d0 * min(1, 1.3 * t)
        q = forma.raio(np.tile(c, (n, 1)), D / np.linalg.norm(D, axis=1)[:, None], ate=170)
        e = forma.encostar(P, 6)
        ruim = (D[:, 0] < -.62) | (q[:, 0] < 14) | (forma.campo(q, L[0][3]) > 5)
        M.append([np.where(ruim[:, None], e, q), w, t])
    X = [B] + [q[0] for q in M] + [P0]
    for _ in range(4 + 3 * (n > 10)):                                                # alisa os anéis do meio sobre a pele
        for i in range(1, len(X) - 1):
            v = (X[i - 1] + X[i + 1]) / 2 * .55 + (np.roll(X[i], 1, 0) + np.roll(X[i], -1, 0)) / 2 * .45
            X[i] = X[i] * .75 + v * .25
            X[i] = forma.encostar(X[i], 2)
    ant = idx
    aneis = [idx]
    todos = [(X[i + 1], (lambda p, q=q: q[1](p, q[2]))) for i, q in enumerate(M)] + [(P, (lambda p, w=w: w)) for P, w in livres]
    for i, (P, w) in enumerate(todos):
        v = ob.vert(P * [lado, 1, 1], [troca_lado(w(p), lado) for p in P])
        ob.faixa(ant, v, nome, nome)
        aneis.append(v)
        ant = v
    c = P.mean(0) + (P.mean(0) - todos[-2][0].mean(0)) * .10
    v = ob.vert(c * [lado, 1, 1], troca_lado(todos[-1][1](c), lado))
    ob.leque(ant, v[0], nome, nome)
    return aneis + [[v[0]]]


def troca_lado(w, lado):
    return w if lado > 0 else {(k[:-2] + "_D" if k.endswith("_E") else k): v for k, v in w.items()}


def rabo(ob, forma, A0, R, oss):
    """O primeiro anel do corpo dá a raiz da cauda (metade de cima) e fecha-se em baixo dela."""
    N, jt = len(A0), R.cauda_j
    n = 2 * jt + 2
    m = (np.array(ob.V[A0[jt]]) + ob.V[A0[-jt]]) / 2
    c = ob.vert([[0, m[1] - 12, m[2] - 20]], {"pelvis": 1})[0]              # recuado: a anca não pode furar a raiz da cauda
    ini = [A0[j % N] for j in range(0, jt + 1)] + [c] + [A0[-j] for j in range(jt, 0, -1)]
    ant = ini
    out = [ini]
    ang = np.arange(n) * 360. / n
    for (y, z), inc, w in R.cauda:
        a = np.radians(inc)
        P = anel(forma, (0, y, z), (0, np.cos(a), np.sin(a)), (1, 0, 0), ang, ["cauda"])
        v = ob.vert(P, w)
        ob.faixa(ant, v, "cauda", "cauda")
        out.append(v)
        ant = v
    v = ob.vert([R.cauda_ponta], w)
    ob.leque(ant, v[0], "cauda", "cauda")
    h = N // 2
    ob.face([c, A0[jt], A0[jt + 1]], R.ilha(0), "tronco")
    ob.face([c, A0[jt + 1], A0[-jt - 1]], R.ilha(0), "tronco")
    ob.face([c, A0[-jt - 1], A0[-jt]], R.ilha(0), "tronco")
    for j in range(jt + 1, h):
        ob.face([A0[j], A0[j + 1], A0[-j - 1], A0[-j]], R.ilha(0), "tronco")
    return out + [v]


def focinho(ob, A, R):
    """Do canto da boca ao nariz: em cima o focinho, em baixo o queixo, com céu da boca e chão dela."""
    N, k0, jl = len(A[0]), R.boca, R.labio_j
    cima = [j % N for j in range(-jl, jl + 1)]
    baixo = [j % N for j in range(jl, N - jl + 1)]
    sup = [[A[k][j] for j in cima] for k in range(k0, len(A))]
    inf = [[A[k0][j] for j in baixo]]
    for k in range(k0 + 1, len(A)):                          # o beiço de baixo é cópia do de cima, um pouco para dentro
        l_ = []
        for j in baixo:
            p = np.array(ob.V[A[k][j]])
            if j in (jl, N - jl):
                p = p + [-np.sign(p[0]) * R.beico, 0, -.8]
                l_ += ob.vert(p, R.peso_queixo(k))
            else:
                ob.W[A[k][j]] = ob.W[ob.vert(p, R.peso_queixo(k))[0]]
                ob.V.pop(), ob.W.pop()
                l_.append(A[k][j])
        inf.append(l_)
    ce = [ob.vert(np.array([0, *R.garganta]), {"cabeca": 1})[0]]
    ch = [ce[0]]
    for i, k in enumerate(range(k0 + 1, len(A))):
        m = (np.array(ob.V[sup[i + 1][0]]) + ob.V[sup[i + 1][-1]]) / 2
        q = .12 if k == len(A) - 1 else 1.                   # à frente os beiços encostam
        m = m + [0, -R.bico * (q < 1), 0]
        ce += ob.vert(m + [0, 0, R.ceu * q], {"cabeca": 1})
        ch += ob.vert(m - [0, 0, R.chao * q], R.peso_queixo(k))
    for i in range(len(sup) - 1):
        ob.faixa(sup[i], sup[i + 1], "cabeca", "cabeca", False)
        ob.faixa(inf[i], inf[i + 1], "cabeca", "queixo", False)
        for l_, c, par in ((sup, ce, "ceu"), (inf, ch, "chao")):
            ob.face([l_[i][0], l_[i + 1][0], c[i + 1], c[i]], par, "boca")
            ob.face([l_[i][-1], l_[i + 1][-1], c[i + 1], c[i]], par, "boca")
    for l_, c, p, par, w in ((sup[-1], ce[-1], R.nariz, "cabeca", {"cabeca": 1}), (inf[-1], ch[-1], R.mento, "queixo", R.peso_queixo(len(A) - 1))):
        v = ob.vert([p], w)[0]
        ob.leque(l_, v, "cabeca", par, False)
        ob.face([l_[0], c, v], "cabeca", par)
        ob.face([l_[-1], c, v], "cabeca", par)
    return sup, inf, ce, ch


def acertar_sentido(F, V, vizinhas=None):
    """Vira as faces para concordarem com as vizinhas; cada pedaço ligado fica com o volume positivo (normais para fora)."""
    from collections import defaultdict
    dono = defaultdict(list)
    for i, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]):
            dono[(min(a, b), max(a, b))].append((i, a < b))
    F, visto = list(F), [None] * len(F)
    for i0 in range(len(F)):
        if visto[i0] is not None:
            continue
        visto[i0], fila, grupo = False, [i0], [i0]
        while fila:
            i = fila.pop()
            f = F[i]
            for a, b in zip(f, f[1:] + f[:1]):
                d = dono[(min(a, b), max(a, b))]
                for j, s in d:
                    if j != i and visto[j] is None and len(d) == 2:
                        visto[j] = (s == (a < b)) != visto[i]          # mesma aresta no mesmo sentido: uma das duas está ao contrário
                        fila.append(j)
                        grupo.append(j)
        v = 0.
        o = V[F[i0][0]]
        for i in grupo:
            p = V[list(F[i])] - o
            v += (-1 if visto[i] else 1) * sum(np.dot(p[0], np.cross(p[k], p[k + 1])) for k in range(1, len(p) - 1))
        for i in grupo:
            if visto[i] != (v < 0):
                F[i] = F[i][::-1]
    return F


def limitar(W, maximo=4, minimo=.03):
    W = np.where(W < minimo, 0, W)
    np.put_along_axis(W, np.argsort(-W, 1)[:, maximo:], 0, 1)
    W = W / W.sum(1, keepdims=True)
    return W


def alisar_pesos(W, F, quanto, voltas=2):
    """Média com os vizinhos, só onde `quanto` (0 a 1) manda."""
    E = np.unique(np.sort(np.array([(f[i - 1], f[i]) for f in F for i in range(len(f))]), 1), axis=0)
    quanto = np.where(np.isin(np.arange(len(W)), E), quanto, 0)
    for _ in range(voltas):
        S, c = np.zeros_like(W), np.zeros(len(W))
        np.add.at(S, E[:, 0], W[E[:, 1]])
        np.add.at(S, E[:, 1], W[E[:, 0]])
        np.add.at(c, E.ravel(), 1)
        W = W * (1 - quanto[:, None]) + S / np.maximum(c, 1)[:, None] * quanto[:, None]
    return W


def triangular(V, F):
    """Triângulos pela diagonal mais curta do quadrado (o mesmo corte vai para o .glb, o .fbx e a pintura)."""
    T, de = [], []
    for i, f in enumerate(F):
        if len(f) == 3:
            T.append(f)
            de.append(i)
        else:
            a, b, c, d = f
            u, v = np.linalg.norm(V[a] - V[c]), np.linalg.norm(V[b] - V[d])
            if abs(u - v) < .02 * max(u, v):                         # empate: decide a posição, igual dos dois lados do corpo
                k = min((a, b, c, d), key=lambda i: tuple(np.round(np.abs(V[i]), 1)))
                u = v + (1 if k in (b, d) else -1)
            if u <= v:
                T += [(a, b, c), (a, c, d)]
            else:
                T += [(a, b, d), (b, c, d)]
            de += [i, i]
    return np.array(T), np.array(de)
