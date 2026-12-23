"""Pose em numpy: cinemática direta do esqueleto Mixamo + sec_*, IK de braço (palma no cabo) e de perna,
dedos que fecham até encostar e barra de saia que segue as coxas. Serve às medidas, às imagens e ao
Animador (`aplicar` grava a pose no esqueleto do Blender)."""
from __future__ import annotations

import math

import numpy as np
from mathutils import Matrix

from .corpo import LADOS, P, deformar
from .malha import liso, unit


def rot(eixo, graus):
    a = math.radians(graus)
    x, y, z = unit(np.asarray(eixo, float))
    c, s = math.cos(a), math.sin(a)
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def base3(x, y):
    """Colunas ortonormais: x, y (o mais perto do pedido), z. Aceita lotes (..., 3)."""
    x = unit(np.asarray(x, float))
    y = np.asarray(y, float)
    y = unit(y - (y * x).sum(-1, keepdims=True) * x)
    x, y = np.broadcast_arrays(x, y)
    return np.stack([x, y, np.cross(x, y)], -1)


class Pose:
    def __init__(self, corpo):
        self.c = corpo
        b = corpo.arm.data.bones
        self.n = [o for o in corpo.ossos if o in b]
        self.rest = {o: np.array(b[o].matrix_local) for o in self.n}
        self.pai = {o: (b[o].parent.name if b[o].parent else None) for o in self.n}
        self.ordem = sorted(self.n, key=lambda o: len(b[o].parent_recursive))
        self.basis = {o: np.eye(4) for o in self.n}
        self.fk()

    @staticmethod
    def nome(o):
        return o if o.startswith("sec_") or o.startswith(P) else P + o

    def fk(self):
        M = {}
        for o in self.ordem:
            p = self.pai[o]
            L = self.rest[o] if p is None else np.linalg.inv(self.rest[p]) @ self.rest[o]
            M[o] = (L if p is None else M[p] @ L) @ self.basis[o]
        self.M = M
        return self

    def _antes(self, o):
        p = self.pai[o]
        return self.rest[o] if p is None else self.M[p] @ np.linalg.inv(self.rest[p]) @ self.rest[o]

    def matriz(self, o, M):
        o = self.nome(o)
        self.basis[o] = np.linalg.inv(self._antes(o)) @ M
        return self.fk()

    def cabeca(self, o):
        return self.M[self.nome(o)][:3, 3].copy()

    def delta(self, o):
        o = self.nome(o)
        return self.M[o] @ np.linalg.inv(self.rest[o])

    def deltas(self):
        return np.array([self.delta(o) if o in self.M else np.eye(4) for o in self.c.ossos])

    def girar(self, o, eixo, graus):
        """Gira em volta da própria cabeça, num eixo do MUNDO, somado à pose."""
        o = self.nome(o)
        M = self.M[o].copy()
        M[:3, :3] = rot(eixo, graus) @ M[:3, :3]
        return self.matriz(o, M)

    def local(self, o, x=0, y=0, z=0):
        """Rotação XYZ local em graus, como no design.json (Blender, ordem XYZ)."""
        o = self.nome(o)
        R = rot((0, 0, 1), z) @ rot((0, 1, 0), y) @ rot((1, 0, 0), x)
        self.basis[o] = np.eye(4)
        self.basis[o][:3, :3] = R
        return self.fk()

    def orientar(self, o, D):
        """Orientação do mundo D (descanso -> pose)."""
        o = self.nome(o)
        M = self.M[o].copy()
        M[:3, :3] = D @ self.rest[o][:3, :3]
        return self.matriz(o, M)

    def mover(self, o, d):
        o = self.nome(o)
        M = self.M[o].copy()
        M[:3, 3] += d
        return self.matriz(o, M)

    def malha(self, m):
        """Vértices da Malha nesta pose."""
        return deformar(m.V, m.W, self.deltas())

    def aplicar(self):
        for o in self.n:
            b = self.c.arm.pose.bones[o]
            b.rotation_mode = "QUATERNION"
            b.matrix_basis = Matrix(self.basis[o].tolist())
        return self

    def copia(self):
        q = object.__new__(Pose)
        q.__dict__.update(self.__dict__)
        q.basis = {k: v.copy() for k, v in self.basis.items()}
        return q.fk()


# ==========================================================================
# Palma, braço e dedos
# ==========================================================================
def palma(corpo, lado, raio, ao_longo=.80, y=None):
    """Eixo do cabo encostado na palma, em T-pose (m). A palma olha para -Z e o polegar para -Y."""
    from mathutils import Vector
    s = LADOS[lado]
    h, m = corpo.junta[lado + "Hand"], (corpo.junta[lado + "HandMiddle1"] + corpo.junta[lado + "HandRing1"]) / 2
    x = h[0] + (m[0] - h[0]) * ao_longo
    yc = (corpo.junta[lado + "HandIndex1"][1] + corpo.junta[lado + "HandPinky1"][1]) / 2 if y is None else y
    b = corpo.parte("braco_E" if s > 0 else "braco_D")
    z = [b.ray_cast(Vector((x + dx, yc + dy, h[2] - .15)), Vector((0, 0, 1)), .3)[0] for dx in (-.012, 0, .012) for dy in (-.02, 0, .02)]
    zp = np.median([q.z for q in z if q is not None])
    return np.array([x, yc, zp - raio])


def braco(ps, lado, alvo, eixo, of_palma, polegar=1, obliqua=20, lat=(8, 40), frente=(-18, 48), peso_torce=1.0, cotovelo_fora=None, dedos=None, passo=8, prona=.5, punho=42, torce_max=45):
    """IK: leva a palma a `alvo` com o cabo ao longo de `eixo`. Varre o giro em volta do cabo, a pega oblíqua e o
    giro do cotovelo; escolhe o que menos torce o punho. `dedos`: direção do mundo para onde os dedos devem
    apontar (preferência). `prona`: parte da torção que o antebraço assume (rádio sobre ulna), para o punho não
    torcer sozinho. `punho`, `torce_max`: a partir de quantos graus a dobra e a torção custam caro. Devolve relatório."""
    c, s = ps.c, LADOS[lado]
    ob, fb, hb = (ps.rest[P + lado + n] for n in ("Arm", "ForeArm", "Hand"))
    L1, L2 = np.linalg.norm(fb[:3, 3] - ob[:3, 3]), np.linalg.norm(hb[:3, 3] - fb[:3, 3])
    S = ps.cabeca(lado + "Arm")
    peito = ps.delta("Spine2")[:3, :3]
    of = np.asarray(of_palma) - hb[:3, 3]
    R0 = base3((s, 0, 0), (0, -1, 0))
    r = unit(np.asarray(eixo, float)) * polegar
    aux = unit(np.cross(r, [0, 0, 1.] if abs(r[2]) < .9 else [1., 0, 0]))
    rho = np.arange(0, 360, passo)
    psi = np.arange(-obliqua, obliqua + 1, 5)
    f0 = np.array([rot(r, a) @ aux for a in rho])
    f, t = [], []
    for g in psi:
        for q in f0:
            R = rot(np.cross(q, r), g)
            f.append(R @ q)
            t.append(R @ r)
    f, t = np.array(f), np.array(t)
    pg = np.repeat(psi, len(rho))
    Dh = base3(f, t) @ R0.T
    W = np.asarray(alvo) - Dh @ of
    d = W - S
    L = np.linalg.norm(d, axis=1)
    ok = (L < L1 + L2 - .003) & (L > .12)
    if not ok.any():
        raise RuntimeError(f"{lado}: alvo fora de alcance por {(L.min() - L1 - L2) * 1000:.0f} mm")
    f, t, Dh, W, d, L, pg = (x[ok] for x in (f, t, Dh, W, d, L, pg))
    u = d / L[:, None]
    a = (L1 * L1 - L2 * L2 + L * L) / (2 * L)
    h = np.sqrt(np.maximum(L1 * L1 - a * a, 0))
    e1 = unit(np.cross(u, np.where(abs(u[:, 2:3]) < .9, [[0, 0, 1.]], [[1., 0, 0]])))
    e2 = np.cross(u, e1)
    ph = np.radians(np.arange(0, 360, passo))
    E = S + (u * a[:, None])[:, None] + (e1[:, None] * np.cos(ph)[None, :, None] + e2[:, None] * np.sin(ph)[None, :, None]) * h[:, None, None]
    U, G = (E - S) / L1, (W[:, None] - E) / L2
    fl = G - U * (G * U).sum(-1, keepdims=True)
    Da = base3(U, fl) @ R0.T
    ang = np.arccos(np.clip((U * G).sum(-1), -1, 1))
    Df = base3(G, unit(fl * np.cos(ang)[..., None] - U * np.sin(ang)[..., None])) @ R0.T
    q = np.swapaxes(Df, -1, -2) @ Dh[:, None]                 # mão no referencial do antebraço
    f2 = q @ np.array([s, 0, 0.])
    dobra = np.degrees(np.arccos(np.clip(f2[..., 0] * s, -1, 1)))
    # torção: desfaz a dobra e mede o polegar
    x0 = np.array([s, 0, 0.])
    v = np.cross(f2, x0)
    co = (f2 * x0).sum(-1)
    p0 = q @ np.array([0, -1., 0])
    k = 1 / np.maximum(1 + co, 1e-6)
    t2 = p0 * co[..., None] + np.cross(v, p0) + v * ((v * p0).sum(-1) * k)[..., None]
    torce = np.degrees(np.arctan2(-t2[..., 2], -t2[..., 1])) * s
    Up = U @ peito
    la, fr = np.degrees(np.arctan2(s * Up[..., 0], -Up[..., 2])), np.degrees(np.arctan2(-Up[..., 1], -Up[..., 2]))
    fora = lambda x, lo, hi, w: (np.maximum(0, lo - x) / w) ** 2 + (np.maximum(0, x - hi) / w) ** 2  # noqa: E731
    custo = peso_torce * (torce / 28) ** 2 + (dobra / 26) ** 2 + 6 * (np.maximum(0, abs(torce) - torce_max) / 6) ** 2 + 4 * (np.maximum(0, dobra - punho) / 6) ** 2
    custo = custo + fora(la, *lat, 5) + fora(fr, *frente, 5)
    if dedos is not None:
        custo = custo + 2.5 * (1 - f @ unit(np.asarray(dedos, float)))[:, None]
    i, j = np.unravel_index(custo.argmin(), custo.shape)
    ps.orientar(lado + "Arm", Da[i, j])
    ps.orientar(lado + "ForeArm", Df[i, j])
    if prona:                                                # gira o antebraço no próprio eixo, para o lado que alivia o punho
        def resta(g):
            q_ = (rot(G[i, j], g) @ Df[i, j]).T @ Dh[i]
            f_, p_ = q_ @ x0, q_ @ np.array([0, -1., 0])
            v_ = np.cross(f_, x0)
            c_ = float(f_ @ x0)
            t_ = p_ * c_ + np.cross(v_, p_) + v_ * (v_ @ p_) / max(1 + c_, 1e-6)
            return math.degrees(math.atan2(-t_[2], -t_[1])) * s
        T0 = float(torce[i, j])
        g = min((k * T0 * prona for k in (1, -1)), key=lambda g: abs(resta(g)))
        ps.orientar(lado + "ForeArm", rot(G[i, j], g) @ Df[i, j])
        torce[i, j] = resta(g)
    ps.orientar(lado + "Hand", Dh[i])
    e = (ps.delta(lado + "Hand") @ np.r_[of_palma, 1])[:3]
    return dict(prona=round(float(T0 * prona), 1) if prona else 0, torcao=round(float(torce[i, j]), 1), dobra=round(float(dobra[i, j]), 1), cotovelo=round(math.degrees(ang[i, j]), 1), lado=round(float(la[i, j]), 1),
                frente=round(float(fr[i, j]), 1), sobra_mm=round((L1 + L2 - L[i]) * 1000, 1), obliqua=int(pg[i]), erro_mm=round(float(np.linalg.norm(e - alvo)) * 1000, 2), custo=round(float(custo[i, j]), 2))


def fechar(ps, lado, a, b, raio, folga=.0, dedos=("Index", "Middle", "Ring", "Pinky"), limites=(85, 100, 65), polegar=True, entra=.0012, minimo=(0, 0, 0)):
    """Fecha cada dedo, da base à ponta, até a falange encostar no cabo (cilindro a-b, raio m). `minimo`: dobra
    mínima das três falanges, igual para todos ou por dedo."""
    por_dedo = minimo if isinstance(minimo, dict) else None
    c, s = ps.c, LADOS[lado]
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = unit(b - a)
    V, W = c.alta.V, c.alta.W

    def dist(o, pts):
        D = ps.delta(o)
        q = pts @ D[:3, :3].T + D[:3, 3] - a
        return float(np.linalg.norm(q - np.outer(q @ u, u), axis=1).min()) - raio
    rel = {}
    for d in dedos:                                           # procura as três dobras que encostam mais, sem entrar
        minimo = por_dedo[d] if por_dedo else minimo
        g1, g2, g3 = np.arange(minimo[0], limites[0] + 1, 12), np.arange(minimo[1], limites[1] + 1, 12), np.arange(minimo[2], limites[2] + 1, 16)
        os_ = [f"{P}{lado}Hand{d}{i}" for i in (1, 2, 3)]
        pts = [V[W[:, c.ossos.index(o)] > .55] for o in os_]
        for o in os_:
            ps.basis[o] = np.eye(4)
        ps.fk()
        L = [np.linalg.inv(ps.rest[os_[i - 1]]) @ ps.rest[os_[i]] for i in (1, 2)]
        inv = [np.linalg.inv(ps.rest[o]) for o in os_]
        A0 = ps._antes(os_[0])

        def custo(a_, b_, c_):
            M, tot = A0, 0.
            for k, (g, pt) in enumerate(zip((a_, b_, c_), pts)):
                R = np.eye(4)
                R[:3, :3] = rot((0, 0, 1), -s * g)
                M = (M if k == 0 else M @ L[k - 1]) @ R
                D = M @ inv[k]
                q = pt @ D[:3, :3].T + D[:3, 3] - a
                e = float(np.linalg.norm(q - np.outer(q @ u, u), axis=1).min()) - raio
                tot += (900 * -(e + entra) if e < -entra else (6, 10, 14)[k] * e)
            return tot + .0011 * abs(b_ - a_ * 1.05) * .1 + .0004 * abs(c_ - b_ * .6)
        best = min(((custo(x, y, z), x, y, z) for x in g1 for y in g2 for z in g3))
        for passo in (6, 3):
            _, x, y, z = best
            best = min([best] + [(custo(*k), *k) for k in ((x + i, y + j, z + l_) for i in (-passo, 0, passo) for j in (-passo, 0, passo) for l_ in (-passo, 0, passo)) if all(a_ >= b_ for a_, b_ in zip(k, minimo))])
        for o, g in zip(os_, best[1:]):
            ps.basis[o][:3, :3] = rot((0, 0, 1), -s * g)
        ps.fk()
        rel[d] = [int(x) for x in best[1:]]
        vao = []                                              # vão (mm) de cada falange ao cabo: negativo = entra
        for o, pt in zip(os_, pts):
            D = ps.delta(o)
            q = pt @ D[:3, :3].T + D[:3, 3] - a
            vao.append(round((float(np.linalg.norm(q - np.outer(q @ u, u), axis=1).min()) - raio) * 1000, 1))
        rel[d].append(vao)
    if polegar:
        o1, o2, o3 = (f"{P}{lado}HandThumb{i}" for i in (1, 2, 3))
        pt = [V[W[:, c.ossos.index(o)] > .55] for o in (o1, o2, o3)]
        best = None
        for x in range(-50, 51, 10):
            for z in range(-50, 51, 10):
                for k in range(-60, 61, 20):
                    for o, g in ((o1, (x, 0, z)), (o2, (k, 0, 0)), (o3, (k * .6, 0, 0))):
                        ps.basis[o][:3, :3] = rot((0, 0, 1), g[2]) @ rot((1, 0, 0), g[0])
                    M = ps._antes(o1) @ ps.basis[o1]
                    Ms = [M]
                    for o, p in ((o2, o1), (o3, o2)):
                        M = M @ np.linalg.inv(ps.rest[p]) @ ps.rest[o] @ ps.basis[o]
                        Ms.append(M)
                    dd = []
                    for o, M, q in zip((o1, o2, o3), Ms, pt):
                        D = M @ np.linalg.inv(ps.rest[o])
                        e = q @ D[:3, :3].T + D[:3, 3] - a
                        dd.append(float(np.linalg.norm(e - np.outer(e @ u, u), axis=1).min()) - raio)
                    cst = sum(300 * max(0, -.0005 - y) for y in dd) + abs(dd[2]) * 22 + abs(dd[1]) * 9 + (abs(x) + abs(z) + abs(k)) / 700
                    if best is None or cst < best[0]:
                        best = (cst, x, z, k, [round(y * 1000, 1) for y in dd])
        _, x, z, k, dd = best
        for o, g in ((o1, (x, 0, z)), (o2, (k, 0, 0)), (o3, (k * .6, 0, 0))):
            ps.basis[o][:3, :3] = rot((0, 0, 1), g[2]) @ rot((1, 0, 0), g[0])
        ps.fk()
        rel["Thumb"] = [x, z, k, dd]
    return rel


# ==========================================================================
# Pernas
# ==========================================================================
def perna(ps, lado, tornozelo, para_fora=0., joelho=(0, -1, 0), pe_x=0., ponta=0.):
    """IK da perna: tornozelo no ponto dado; o joelho dobra para `joelho`; o pé fica chato no chão, girado
    `para_fora` graus. pe_x: inclina o pé (graus, + = ponta para baixo)."""
    s = LADOS[lado]
    H, K, A = (ps.rest[P + lado + n][:3, 3] for n in ("UpLeg", "Leg", "Foot"))
    L1, L2 = np.linalg.norm(K - H), np.linalg.norm(A - K)
    q = ps.cabeca(lado + "UpLeg")
    d = np.asarray(tornozelo, float) - q
    L = min(np.linalg.norm(d), (L1 + L2) * .9995)
    u = unit(d)
    a = (L1 * L1 - L2 * L2 + L * L) / (2 * L)
    h = math.sqrt(max(L1 * L1 - a * a, 0))
    j = np.asarray(joelho, float)
    e = unit(j - u * (j @ u))
    kn = q + u * a + e * h
    # referencial do osso no descanso: eixo + frente
    for o, r0, r1, p0, p1 in ((lado + "UpLeg", H, K, q, kn), (lado + "Leg", K, A, kn, q + u * L)):
        ax0, ax1 = unit(r1 - r0), unit(p1 - p0)
        fr0 = np.array([0, -1., 0])
        fr1 = e - ax1 * (e @ ax1) if np.linalg.norm(np.cross(e, ax1)) > 1e-3 else e
        ps.orientar(o, base3(ax1, fr1) @ base3(ax0, fr0).T)
    ps.orientar(lado + "Foot", rot((0, 0, 1), s * para_fora) @ rot((1, 0, 0), pe_x))
    if ponta:
        ps.girar(lado + "ToeBase", ps.delta(lado + "Foot")[:3, :3] @ np.array([1, 0, 0]), -ponta)
    U, G = unit(kn - q), unit(q + u * L - kn)
    return dict(joelho=round(math.degrees(math.acos(np.clip(U @ G, -1, 1))), 1), falta_mm=round((np.linalg.norm(d) - L) * 1000, 1))


# ==========================================================================
# Barra que segue as coxas (sec_*): menor giro que deixa a perna por dentro
# ==========================================================================
def seguir_coxas(ps, defs):
    """defs: {osso: [(perna, fator, "frente"|"tras"|"lado")]}: copia parte do giro da coxa no eixo do painel."""
    for o, regras in defs.items():
        g = 0.
        eixo = None
        for coxa, fator, dir_ in regras:
            D = ps.delta("Hips")[:3, :3].T @ ps.delta(coxa + "UpLeg")[:3, :3]
            v = D @ np.array([0, 0, -1.])                     # para onde a coxa desce, no referencial do quadril
            if dir_ == "frente":
                a, eixo = max(0, math.degrees(math.atan2(-v[1], -v[2]))), (-1, 0, 0)
            elif dir_ == "tras":
                a, eixo = max(0, math.degrees(math.atan2(v[1], -v[2]))), (1, 0, 0)
            else:
                s = LADOS[coxa]
                a, eixo = max(0, math.degrees(math.atan2(s * v[0], -v[2]))), (0, -s, 0)
            g = max(g, a * fator)
        ps.girar(o, ps.delta("Hips")[:3, :3] @ np.array(eixo, float), g)
    return ps


def soltar_saia(ps, saias, pernas, eixos, folga=.006, voltas=16, teto=34, alav=.13, soma_=None, centro=(0, -.045)):
    """Garante a folga: de cada ponto da saia mede, na direção para fora, quanto a perna passa dele; os painéis
    donos do ponto giram até cobrir. eixos: {sec_*: direção para fora (x, y)}. Pontos a menos de `alav` do pivô não
    contam (giro nenhum os tira dali: é o peso da coxa que resolve). Devolve graus e o que ainda atravessa (mm)."""
    from mathutils import Vector
    from .malha import Malha, juntar
    soma = {o: 0. for o in eixos}
    b = juntar([Malha(ps.malha(m), m.F, sup="?") for m in pernas]).bvh()
    Rq = ps.delta("Hips")[:3, :3]
    io = {o: ps.c.ossos.index(o) for o in eixos}
    dados = []                                               # vértices e o meio de cada face: a perna também fura entre eles
    for sa in saias:
        f3 = np.where(sa.F[:, 3:] >= 0, sa.F[:, 3:], sa.F[:, 2:3])
        q4 = np.c_[sa.F[:, :3], f3]
        meio = [q4] if len(sa.F) > 260 else [q4, *(q4[:, [i, i, (i + 1) % 4, (i + 1) % 4]] for i in range(4)), *(q4[:, [i, i, i, (i + 2) % 4]] for i in range(4))]
        idx = np.vstack([np.repeat(np.arange(len(sa.V))[:, None], 4, 1), *meio])            # malha larga (leve): também arestas e quartos
        W = sa.W[idx].mean(1)
        us = np.where(W[:, list(io.values())].sum(1) > .15)[0]
        r0 = np.c_[sa.V[idx[us]].mean(1)[:, :2] - centro, np.zeros(len(us))]
        dados.append((sa, idx[us], W[us], unit(r0)))
    lim = lambda o: teto[o] if isinstance(teto, dict) else teto  # noqa: E731

    def mede():
        falta, pior = {o: 0. for o in eixos}, 0.
        for sa, idx, W, r0 in dados:
            V, R_ = ps.malha(sa)[idx].mean(1), r0 @ Rq.T
            for w_, q, e, e0 in zip(W, V, R_, r0):
                h = b.ray_cast(Vector(q + e * .22), Vector(-e), .22 + folga)
                if h[0] is None:
                    continue
                f = .22 - h[3] + folga
                for o, ex in eixos.items():
                    w, al = w_[io[o]], float(e0[:2] @ np.array(ex))
                    br = np.linalg.norm(q - ps.cabeca(o))
                    if w > .10 and al > .35 and br > alav:
                        falta[o] = max(falta[o], f / max(al, .6) / br * min(1, w * 1.3))
                        pior = max(pior, f)            # só o que algum painel alcança, com a folga pedida: a volta também a respeita
        return falta, pior

    def gira(o, g):
        ps.girar(o, Rq @ np.cross([0, 0, -1.], np.array([*eixos[o], 0.])), g)
        soma[o] += g
    for v in range(voltas):
        falta, pior = mede()
        g_ = {o: min(math.degrees(f) * .7, 9, lim(o) - soma[o]) for o, f in falta.items()}
        if max(g_.values()) < .15:
            break
        for o, g in g_.items():
            if g > .05:
                gira(o, g)
    falta, pior = mede()
    for passo in (8, 4, 2):                                  # folga sobrando: devolve o que não faz falta
        for o in sorted(eixos, key=lambda o: -soma[o]):
            while soma[o] > passo:
                gira(o, -passo)
                p2 = mede()[1]
                if p2 > max(pior, 0) + .0008:
                    gira(o, passo)
                    break
                pior = min(pior, p2) if p2 < pior else pior
    pior = mede()[1] - folga
    if soma_ is not None:
        soma_.update(soma)
    return {"graus": {k: round(x, 1) for k, x in soma.items()}, "atravessa_mm": round(max(pior, 0) * 1000, 1)}


_ = liso
