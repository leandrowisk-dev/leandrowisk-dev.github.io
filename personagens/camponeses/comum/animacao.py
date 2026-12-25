"""Animação dos camponeses: o que serve aos dez. O que é de cada um (parado, ações, panos) fica em
personagens/<slug>/animacao.py, que só monta uma `Ficha` e chama `principal(ficha, argv)`.

Como uma ação é feita:
1. canais: poses-chave do quadril, tronco, pés, arma e mãos soltas (`Canais`), costuradas ao idle-loop nas pontas;
2. corpo: cinemática direta do tronco, pé que não escorrega (rola no calcanhar ou na junta dos dedos), IK de perna;
3. braços: a mão vai ao cabo (ou a uma mão solta no espaço) e um otimizador acha, para a ação inteira, o giro da
   mão, a obliquidade da pega e o giro do cotovelo mais lisos que respeitam punho, colete e vestido;
4. panos: cada painel `sec_*` é um pêndulo com peso e atraso; a perna que encosta é um piso para o ângulo;
5. `Regua` mede tudo em mm, em todos os quadros, nas duas versões.

Convenção: metros; frente -Y, esquerda da pessoa +X. As rotações dos canais são graus em eixos do mundo do osso-pai:
X + inclina para a frente, Y + inclina para a esquerda dela, Z + gira para a esquerda dela. `M[osso]` (T, 4, 4) leva o
descanso à pose."""
from __future__ import annotations

import json
import contextlib
import math
import os
import pathlib
import subprocess
import sys
from types import SimpleNamespace

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from scipy.optimize import minimize
from scipy.spatial import cKDTree

COMUM = pathlib.Path(__file__).resolve().parent
RAIZ = COMUM.parents[2]
sys.path[:0] = [p for p in (str(COMUM.parent), str(RAIZ / "estudio")) if p not in sys.path]
from . import bracos, casca  # noqa: E402
import importlib.util  # noqa: E402  (a de estudio/ tem o mesmo nome da do personagem: carrega pelo caminho)

_sp = importlib.util.spec_from_file_location("estudio_animacao", RAIZ / "estudio/animacao.py")
AB = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(AB)

P, FPS = "mixamorig:", 30
LADOS = {"Left": 1, "Right": -1}
LOOPS = ("idle-loop", "walk-loop", "run-loop", "work-loop", "walk_back-loop", "yield-loop", "call-loop")
ORDEM = ("idle-loop", "walk-loop", "run-loop", "attack", "hit", "death", "alert")


def ordem(ficha):
    """As ações do personagem: as sete e, se ele as declara, `order` (a ordem do chefe), `work-loop` (o gesto do ofício), `attack_2` (o outro golpe),
    `walk_back-loop` (recuar de frente), `yield` e `yield-loop` (a rendição), `call_group` (chama o grupo), `call-loop` e `call_end` (o chamado da Dórdia). Ação nova entra no fim: a ordem das antigas nos arquivos não muda."""
    return ORDEM + tuple(n for n in ("order", "work-loop", "attack_2", "walk_back-loop", "yield", "yield-loop", "call_group", "call-loop", "call_end") if n in ficha.acoes)


VERSOES = ("cheia", "leve")
rad, deg = np.radians, np.degrees


# ==========================================================================
# 1. Álgebra em lote (primeiro eixo = quadro)
# ==========================================================================
def nrm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def ponto(a, b):
    return (a * b).sum(-1, keepdims=True)


def tr(R):
    return np.swapaxes(R, -1, -2)


def vez(R, v):
    """R (..., 3, 3) por v (..., 3)."""
    return (R @ np.asarray(v, float)[..., None])[..., 0]


def base(x, y):
    """Colunas ortonormais: x, y (o mais perto do pedido), z."""
    x = nrm(np.asarray(x, float))
    y = np.asarray(y, float)
    y = nrm(y - x * ponto(y, x))
    x, y = np.broadcast_arrays(x, y)
    return np.stack([x, y, np.cross(x, y)], -1)


def eixo_ang(e, g):
    """Rotação de g graus em volta do eixo e; vale para lotes."""
    g = rad(np.asarray(g, float))
    e = np.broadcast_to(nrm(np.asarray(e, float)), g.shape + (3,))
    K = np.zeros(g.shape + (3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 2] = -e[..., 2], e[..., 1], -e[..., 0]
    K[..., 1, 0], K[..., 2, 0], K[..., 2, 1] = e[..., 2], -e[..., 1], e[..., 0]
    s, c = np.sin(g)[..., None, None], np.cos(g)[..., None, None]
    return np.eye(3) + s * K + (1 - c) * (K @ K)


def rot(r):
    """(T, 3) graus -> X, depois Y, depois Z, nos eixos do mundo do osso-pai."""
    r = np.asarray(r, float)
    return eixo_ang((0, 0, 1), r[..., 2]) @ eixo_ang((0, 1, 0), r[..., 1]) @ eixo_ang((1, 0, 0), r[..., 0])


def quat(R):
    """(T, 3, 3) -> (T, 4) wxyz, com sinal contínuo."""
    q = np.array([Matrix(m.tolist()).to_quaternion() for m in np.asarray(R).reshape(-1, 3, 3)])
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0:
            q[i] = -q[i]
    return q


def de_quat(q):
    w, x, y, z = np.moveaxis(nrm(np.asarray(q, float)), -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x),
                     2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1).reshape(w.shape + (3, 3))


def slerp(A, B, w):
    """Mistura de rotações em lote: w 0 -> A, 1 -> B."""
    qa, qb = quat(A), quat(B)
    s = np.sign((qa * qb).sum(-1, keepdims=True))
    s[s == 0] = 1
    qb = qb * s
    c = np.clip((qa * qb).sum(-1, keepdims=True), -1, 1)
    t = np.arccos(c)
    w = np.broadcast_to(np.asarray(w, float).reshape(-1, 1), (len(qa), 1))
    f = np.where(t < 1e-5, 1.0, np.sin(t))
    return de_quat(np.where(t < 1e-5, 1 - w, np.sin((1 - w) * t) / f) * qa + np.where(t < 1e-5, w, np.sin(w * t) / f) * qb)


def afim(R, t):
    R, t = np.asarray(R, float), np.asarray(t, float)
    f = np.broadcast_shapes(R.shape[:-2], t.shape[:-1])
    M = np.zeros(f + (4, 4))
    M[..., :3, :3], M[..., :3, 3], M[..., 3, 3] = R, t, 1
    return M


def em_volta(R, p):
    """Rotação R em volta do ponto p."""
    return afim(R, p - vez(R, p))


def apl(M, p):
    """Pontos p (N, 3) por M (T, 4, 4) -> (T, N, 3)."""
    return np.einsum("tij,nj->tni", M[:, :3, :3], np.atleast_2d(p)) + M[:, None, :3, 3]


def suave(a, b, x):
    """0 em a, 1 em b (a pode ser maior), com velocidade e aceleração zero nas pontas."""
    x = np.asarray(x, float)
    if a == b:
        return (x >= b).astype(float)
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


def gauss(x, s, ciclo=False):
    """Alisa no tempo. Fora de ciclo, as pontas ficam onde estão. `ciclo`: o último quadro repete o primeiro."""
    x = np.asarray(x, float)
    um = x.ndim == 1
    x = x[:, None] if um else x
    n = min(int(3 * s) + 1, len(x) - 2)
    if s <= 0 or n < 1:
        return x[:, 0] if um else x
    k = np.exp(-.5 * (np.arange(-n, n + 1) / s) ** 2)
    k /= k.sum()
    if ciclo:
        y = x[:-1]
        pad = np.concatenate([y[-n:], y, y[:n]])
    else:
        pad = np.concatenate([2 * x[:1] - x[n:0:-1], x, 2 * x[-1:] - x[-2:-n - 2:-1]])
    f = pad.reshape(len(pad), -1)
    r = np.stack([np.convolve(f[:, j], k, "valid") for j in range(f.shape[1])], 1).reshape((-1,) + x.shape[1:])
    if ciclo:
        r = np.concatenate([r, r[:1]])
    return r[:, 0] if um else r


def onda(T, *cs):
    """Soma de senos que fecham em T-1 quadros: (voltas, amplitude, fase em voltas)."""
    f = np.arange(T) / (T - 1)
    return sum(a * np.sin(2 * np.pi * (n * f + p)) for n, a, p in cs)


# ==========================================================================
# 2. Modelo: esqueleto, malha e peças de uma versão
# ==========================================================================
class Modelo:
    def __init__(self, trab, versao="cheia"):
        trab = pathlib.Path(trab)
        bpy.ops.wm.open_mainfile(filepath=str(trab / f"{versao}.blend"))
        self.versao = versao
        self.arm = arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        self.ob = ob = next(o for o in bpy.data.objects if o.type == "MESH")
        bs = sorted(arm.data.bones, key=lambda b: len(b.parent_recursive))
        self.ossos = [b.name for b in bs]                                    # pais antes dos filhos
        self.pai = {b.name: b.parent.name if b.parent else None for b in bs}
        self.rest = {b.name: np.array(b.matrix_local) for b in bs}
        self.cab = {n: m[:3, 3].copy() for n, m in self.rest.items()}
        self.cauda = {b.name: np.array(b.tail_local) for b in bs}
        me = ob.data
        V = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", V)
        self.V = V.reshape(-1, 3).astype(float)
        me.calc_loop_triangles()
        self.F = np.array([t.vertices for t in me.loop_triangles], np.int32)
        poli = np.array([t.polygon_index for t in me.loop_triangles])
        g_ = [self.ossos.index(g.name) for g in ob.vertex_groups]
        self.W = np.zeros((len(self.V), len(self.ossos)))
        for v in me.vertices:
            for g in v.groups:
                self.W[v.index, g_[g.group]] = g.weight
        self.W /= self.W.sum(1, keepdims=True)
        z = np.load(trab / f"{versao}_info.npz")
        self.peca = {str(n): np.nonzero((poli >= a) & (poli < b))[0] for n, (a, b) in zip(z["pecas"], z["fx"])}

    def verts(self, *pecas):
        return np.unique(self.F[np.concatenate([self.peca[p] for p in pecas if p in self.peca])])

    def tris(self, *pecas):
        return self.F[np.concatenate([self.peca[p] for p in pecas if p in self.peca])]

    def pele(self, M, t, idx=None):
        """Vértices (todos ou `idx`) no quadro t."""
        V, W = (self.V, self.W) if idx is None else (self.V[idx], self.W[idx])
        out = np.zeros_like(V)
        for i in np.nonzero(W.any(0))[0]:
            k = W[:, i] > 0
            m = M[self.ossos[i]][t]
            out[k] += W[k, i, None] * (V[k] @ m[:3, :3].T + m[:3, 3])
        return out

    def pele_lote(self, M, idx=None, V=None, W=None):
        """(T, n, 3): os vértices `idx`, ou pontos avulsos V com pesos W, em todos os quadros."""
        if V is None:
            V, W = self.V[idx], self.W[idx]
        out = 0.0
        for i in np.nonzero(W.any(0))[0]:
            m = M[self.ossos[i]]
            out = out + W[None, :, i, None] * (np.einsum("tij,nj->tni", m[:, :3, :3], V) + m[:, None, :3, 3])
        return out

    def densa(self, tris, n=3):
        """Pontos sobre os triângulos: (V, W, normal do triângulo no descanso)."""
        w = np.array([(a, b, n - a - b) for a in range(n + 1) for b in range(n + 1 - a)]) / n
        V = np.einsum("kq,fqi->fki", w, self.V[tris]).reshape(-1, 3)
        W = np.einsum("kq,fqi->fki", w, self.W[tris]).reshape(-1, len(self.ossos))
        a, b, c = np.moveaxis(self.V[tris], 1, 0)
        return V, W, np.repeat(nrm(np.cross(b - a, c - a)), len(w), 0)

    def basis(self, M):
        """M (descanso -> pose) -> matriz local de cada osso (a que vira chave)."""
        out = {}
        for n in self.ossos:
            W = M[n] @ self.rest[n]
            p = self.pai[n]
            out[n] = np.linalg.inv(self.rest[n]) @ W if p is None else np.linalg.inv(M[p] @ self.rest[n]) @ W
        return out


# ==========================================================================
# 3. Canais: poses-chave -> valor por quadro
# ==========================================================================
class Canais(dict):
    """Um vetor (T, k) por canal. `chaves` interpola por Hermite: segura nos extremos e nas poses repetidas."""

    def __init__(self, T, padrao):
        super().__init__({k: np.tile(np.atleast_1d(np.asarray(v, float)), (T, 1)) for k, v in padrao.items()})
        self.T, self.ciclos = T, set()                                                                      # ciclos: lados com `passada`
        self.padrao = {k: np.atleast_1d(np.asarray(v, float)) for k, v in padrao.items()}

    def chaves(self, canal, *ks, alisa=0.0, mais=False):
        """ks: (quadro 1..T, valor); None = valor do parado. `mais`: os valores se somam ao parado."""
        ref = self.padrao[canal]
        c = AB.Curva([(q, [float(x) for x in (ref if v is None else ref + v if mais else np.atleast_1d(v))]) for q, v in ks])
        self[canal] = gauss(np.array([c(q) for q in range(1, self.T + 1)]).reshape(self.T, -1), alisa)
        return self

    def curva(self, *ks):
        """Curva avulsa (T,) de valores escalares."""
        c = AB.Curva([(q, [float(v)]) for q, v in ks])
        return np.array([c(q)[0] for q in range(1, self.T + 1)])

    def soma(self, canal, x):
        x = np.asarray(x, float)
        self[canal] = self[canal] + (x if x.ndim == 2 else x[:, None])
        return self


def quadro_arma(eixo, fio):
    """Rotação da arma (colunas X, Y, Z do prop): +Z ao longo do cabo, fio em -Y."""
    z = nrm(np.asarray(eixo, float))
    y = -np.asarray(fio, float)
    y = nrm(y - z * ponto(y, z))
    return np.stack([np.cross(y, z), y, z], -1)


def costura(C, idle, entra, sai):
    """Funde os primeiros `entra` e os últimos `sai` quadros com o idle-loop, canal por canal: a ação começa e termina
    na pose dele e na velocidade dele."""
    T, n = C.T, idle.T - 1
    q = np.arange(T)
    w1 = 1 - suave(0, entra, q)[:, None] if entra else np.zeros((T, 1))
    w2 = suave(T - 1 - sai, T - 1, q)[:, None] if sai else np.zeros((T, 1))
    for k in idle:
        if k in C:
            C[k] = C[k] + w1 * (idle[k][q % n] - idle.padrao[k])
            C[k] = C[k] * (1 - w2) + w2 * idle[k][(q - (T - 1)) % n]
    return C


# ==========================================================================
# 4. Corpo: tronco, pés, pernas e braços
# ==========================================================================
def zero(mais=None):
    """Canais neutros (T-pose com os pés no lugar). O personagem troca os valores do parado."""
    d = dict(mao_pesoL=0, mao_pesoR=0, mao_deL=[0] * 15, mao_deR=[0] * 15,                                        # postura de dedos solta e o peso dela
             quadril=(0, 0, 0), quadril_r=(0, 0, 0), sp0=(0, 0, 0), sp1=(0, 0, 0), sp2=(0, 0, 0), ombL=(0, 0, 0), ombR=(0, 0, 0), pesc=(0, 0, 0), cabeca=(0, 0, 0),
             peL=(0, 0), peR=(0, 0), incL=0, incR=0, altL=0, altR=0, girL=0, girR=0, joeL=0, joeR=0,          # pé: apoio x, y; inclinação (+ ponta sobe); altura; giro para fora; joelho para fora
             soltaL=0, soltaR=0, polegarL=0, polegarR=0, livreL=0, livreR=0, viraL=0, viraR=0, segue=1, anda=0,                        # solta: dedos abrem (graus); livre: 1 = mão fora do cabo; vira: 1 = pega invertida, polegar para o pé do cabo; segue: arma e mãos acompanham o peito
             estL=(0, 0, 0), estR=(0, 0, 0),                                                                    # ombro que se estica atrás da mão (vetor de rotação, graus; `Cena.alcancar`)
             maoL=(0, 0, 0), maoR=(0, 0, 0), dedL=(0, -1, 0), dedR=(0, -1, 0), palL=(0, 0, -1), palR=(0, 0, -1),   # mão livre: palma no mundo, para onde vão os dedos, para onde olha a palma
             arma_p=(0, 0, 0), arma_q=(1, 0, 0, 0), pegaL=0, pegaR=0,                                          # arma: origem e quaternion no mundo; pegas (mm do pé do cabo)
             pernaL=0, pernaR=0, torL=(0, 0, 0), torR=(0, 0, 0), rpeL=(0, 0, 0), rpeR=(0, 0, 0), jdL=(0, -1, 0), jdR=(0, -1, 0))   # perna livre (morte): tornozelo, giro do pé e direção do joelho no mundo
    return d | (mais or {})


class Corpo:
    def __init__(self, m: Modelo, palma, pega):
        """palma: {lado: centro do cabo na palma, no descanso (m)}; pega(s_mm (T,)) -> (T, 3) ponto do eixo do cabo no
        referencial da arma."""
        self.m, self.palma, self.pega = m, {k: np.asarray(v, float) for k, v in palma.items()}, pega
        c, V, W = m.cab, m.V, m.W
        self.sola = {}
        for l in LADOS:
            f, t = m.ossos.index(P + l + "Foot"), m.ossos.index(P + l + "ToeBase")
            k = (V[:, 2] < .022) & (W[:, f] + W[:, t] > .6)
            w = W[k][:, [f, t]]
            self.sola[l] = (V[k], w / w.sum(1, keepdims=True))
        self.calc = {l: np.array([c[P + l + "Foot"][0], self.sola[l][0][:, 1].max() - .010, 0]) for l in LADOS}
        self.peito0 = None
        self.nuv = {}

    # ---- tronco ---------------------------------------------------------------
    def tronco(self, C):
        c, T, M = self.m.cab, C.T, {}
        H = c[P + "Hips"]
        R = rot(C["quadril_r"])
        M[P + "Hips"] = afim(R, H + C["quadril"] - vez(R, H))

        def filho(n, pai, r):
            M[P + n] = M[P + pai] @ em_volta(rot(r), c[P + n])
        filho("Spine", "Hips", C["sp0"]), filho("Spine1", "Spine", C["sp1"]), filho("Spine2", "Spine1", C["sp2"])
        filho("LeftShoulder", "Spine2", C["ombL"]), filho("RightShoulder", "Spine2", C["ombR"])
        for l in LADOS:                                                                                    # estica por cima da pose-chave
            v = C["est" + l[0]]
            a = np.linalg.norm(v, axis=1)
            if a.max() > 1e-6:
                S = P + l + "Shoulder"
                M[S] = M[P + "Spine2"] @ em_volta(eixo_ang(np.where(a[:, None] > 1e-6, v, [1., 0, 0]), a) @ rot(C["omb" + l[0]]), c[S])
        filho("Neck", "Spine2", C["pesc"]), filho("Head", "Neck", C["cabeca"])
        assert T == len(M[P + "Hips"])
        return M

    # ---- pernas ---------------------------------------------------------------
    def pe(self, l, C):
        k, s, c = l[0], LADOS[l], self.m.cab
        x, inc, alt, gir = C["pe" + k], C["inc" + k][:, 0], C["alt" + k][:, 0], C["gir" + k][:, 0]
        t, b = c[P + l + "Foot"], c[P + l + "ToeBase"]
        ref = np.array([t[0], t[1], 0])
        up, dn = np.clip(inc, 0, None), np.clip(-inc, 0, None)
        A = em_volta(eixo_ang((-1, 0, 0), up), self.calc[l]) @ em_volta(eixo_ang((1, 0, 0), dn), b)        # rola no calcanhar ou na junta dos dedos
        Mf = em_volta(eixo_ang((0, 0, 1), s * gir), ref) @ A
        Mt = Mf @ em_volta(eixo_ang((-1, 0, 0), np.clip(dn, 0, 38)), b)                                    # os dedos ficam chatos no chão
        V, w = self.sola[l]
        zs = apl(Mf, V)[..., 2] * w[:, 0] + apl(Mt, V)[..., 2] * w[:, 1]
        d = np.c_[x - ref[:2], alt - zs.min(1)]
        X = apl(Mf, V) * w[None, :, :1] + apl(Mt, V) * w[None, :, 1:]
        d[:, :2] += self.sem_patinar(X + d[:, None], alt < 1e-4, C["anda"][:, 0] / FPS, l in C.ciclos)
        Mf[:, :3, 3] += d
        Mt[:, :3, 3] += d
        return Mf, Mt

    @staticmethod
    def sem_patinar(X, chao, passo, ciclo):
        """Correção no plano (T, 2) para o pé rolar sem deslizar: o ponto que toca fica parado contra o piso, que recua `passo`."""
        T = len(X)
        c = np.zeros((T, 2))
        n = T - 1 if ciclo else T
        ini = next((t for t in range(n) if not chao[t]), 0) if ciclo else 0                                 # no ciclo, começa a contar com o pé no ar
        ordem = [(ini + t) % n for t in range(n)] if ciclo else list(range(T))
        blocos, b = [], []
        for t in ordem:
            if chao[t]:
                b.append(t)
            elif b:
                blocos.append(b)
                b = []
        if b:
            blocos.append(b)
        pontas = []
        for b in blocos:
            e = np.zeros((len(b), 2))
            for j in range(1, len(b)):
                P0, P1 = X[b[j - 1]], X[b[j]]
                h = P0[:, 2] + P1[:, 2]
                k = np.exp(-(h - h.min()) / .0004)
                e[j] = e[j - 1] - ((P1 - P0)[:, :2] * k[:, None]).sum(0) / k.sum() + (0, passo[b[j]])
            e -= 0 if (not ciclo and b[0] == 0) else e[-1] if (not ciclo and b[-1] == T - 1) else (e[0] + e[-1]) / 2
            c[b] = e
            pontas.append((b, e))
        for j, (b, e) in enumerate(pontas):                                                                 # no ar, passa de uma correção à outra
            if j + 1 == len(pontas) and not ciclo:
                continue
            b2, e2 = pontas[(j + 1) % len(pontas)]
            m = (b2[0] - b[-1]) % n if ciclo else b2[0] - b[-1]
            for i in range(1, m):
                f = i / m
                f = f * f * (3 - 2 * f)
                c[(b[-1] + i) % n if ciclo else b[-1] + i] = e[-1] * (1 - f) + e2[0] * f
        if ciclo:
            c[-1] = c[0]
        return c

    def perna(self, l, M, C, rel):
        k, s, c = l[0], LADOS[l], self.m.cab
        a, b, f, tb = (P + l + n for n in ("UpLeg", "Leg", "Foot", "ToeBase"))
        Mf, Mt = self.pe(l, C)
        fr = np.array([0, -1, 0.])
        pp = nrm(.45 * vez(M[P + "Hips"][:, :3, :3], fr) + .55 * vez(Mf[:, :3, :3], fr))
        pp = vez(eixo_ang((0, 0, 1), s * C["joe" + k][:, 0]), pp)
        w = np.clip(C["perna" + k], 0, 1)
        if w.any():                                                                                        # perna livre: tornozelo e pé dados no mundo
            R = slerp(Mf[:, :3, :3], rot(C["rpe" + k]), w[:, 0])
            A = apl(Mf, c[f])[:, 0] * (1 - w) + C["tor" + k] * w
            rt = slerp(tr(Mf[:, :3, :3]) @ Mt[:, :3, :3], np.broadcast_to(np.eye(3), R.shape), w[:, 0])
            Mf = afim(R, A - vez(R, c[f]))
            Mt = Mf @ em_volta(rt, c[tb])
            pp = nrm(pp * (1 - w) + nrm(C["jd" + k]) * w)
        M[f], M[tb] = Mf, Mt
        H, A = apl(M[P + "Hips"], c[a])[:, 0], apl(Mf, c[f])[:, 0]
        r1, r2 = c[b] - c[a], c[f] - c[b]
        L1, L2 = np.linalg.norm(r1), np.linalg.norm(r2)
        d = A - H
        L = np.linalg.norm(d, axis=1)
        u = nrm(d)
        passa = np.maximum(L - (L1 + L2) * .998, 0)                                                        # longe demais: o pé vem junto e a régua acusa
        for n in (f, tb):
            M[n][:, :3, 3] -= u * passa[:, None]
        rel[l]["perna"], rel[l]["falta_pe"] = L / (L1 + L2), passa * 1000
        L = L - passa
        pp = nrm(pp - u * ponto(pp, u))
        q = (L1 ** 2 - L2 ** 2 + L ** 2) / (2 * L)
        h = np.sqrt(np.maximum(L1 ** 2 - q ** 2, 0))
        K = H + u * q[:, None] + pp * h[:, None]
        frente = {a: nrm(pp * q[:, None] - u * h[:, None]), b: nrm(pp * (L - q)[:, None] + u * h[:, None])}   # frente de cada osso no plano da perna: não vira do avesso com o joelho todo dobrado
        for n, orig, dr, rr in ((a, H, K - H, r1), (b, K, H + u * L[:, None] - K, r2)):
            pd = frente[n]
            if n == b and l in getattr(C, "trava", {}):                         # joelho no chão: a canela não rola com a coxa
                v, w_ = C.trava[l]
                pd = nrm(pp * (1 - w_[:, None]) + v * w_[:, None])
            R = base(dr, pd) @ tr(base(rr, fr))
            M[n] = afim(R, orig - vez(R, c[n]))
        rel[l]["joelho"] = 180 - deg(np.arccos(np.clip((L1 ** 2 + L2 ** 2 - L ** 2) / (2 * L1 * L2), -1, 1)))

    # ---- arma e pegas ----------------------------------------------------------
    def _segue(self, M, C, p):
        """Leva um ponto (T, 3), dado na pose parada, junto com o peito."""
        w = C["segue"]
        D = M[P + "Spine2"] @ np.linalg.inv(self.peito0)
        R = slerp(np.broadcast_to(np.eye(3), D[:, :3, :3].shape), D[:, :3, :3], w[:, 0])
        return R, p * (1 - w) + (vez(D[:, :3, :3], p) + D[:, :3, 3]) * w

    def arma(self, M, C):
        R, p = self._segue(M, C, C["arma_p"])
        return afim(R @ de_quat(C["arma_q"]), p)

    def pega_de(self, l, M, Ma, C, ref):
        """Referencial da pega (T, 4, 4): o do cabo, ou, com a mão livre, um cabo invisível que dá a mão pedida."""
        k, s = l[0], LADOS[l]
        no = afim(Ma[:, :3, :3], vez(Ma[:, :3, :3], self.pega(C["pega" + k][:, 0])) + Ma[:, :3, 3])
        if C["vira" + k].any():
            no = afim(no[:, :3, :3] @ eixo_ang((0, 1, 0), 180 * C["vira" + k][:, 0]), no[:, :3, 3])
        w = np.clip(C["livre" + k][:, 0], 0, 1)
        if not w.any():
            return no
        R, p = self._segue(M, C, C["mao" + k])
        f, n = vez(R, nrm(C["ded" + k])), vez(R, nrm(C["pal" + k]))
        n = nrm(n - f * ponto(n, f))
        Dh = np.stack([s * f, np.cross(-n, s * f), -n], -1)
        t = -Dh[..., 1]
        ps = rad(ref[1])
        r, f0 = f * math.sin(ps) + t * math.cos(ps), f * math.cos(ps) - t * math.sin(ps)
        Rv = quadro_arma(r, f0) @ eixo_ang((0, 0, 1), np.full(len(f), -ref[0]))
        return afim(slerp(no[:, :3, :3], Rv, w), no[:, :3, 3] * (1 - w[:, None]) + p * w[:, None])

    # ---- braços -----------------------------------------------------------------
    def braco(self, D, p):
        """p (..., 3) graus: giro da mão em volta do cabo, pega oblíqua e giro do cotovelo (0 = para fora, - = para baixo)."""
        l, s, c = D["l"], LADOS[D["l"]], self.m.cab
        a, b, h = (c[P + l + n] for n in ("Arm", "ForeArm", "Hand"))
        L1, L2 = np.linalg.norm(b - a), np.linalg.norm(h - b)
        of = self.palma[l] - h
        R0t = base(np.array([s, 0, 0.]), np.array([0, -1, 0.])).T
        r = D["G"][..., :3, 2]
        f0 = vez(D["G"][..., :3, :3] @ eixo_ang((0, 0, 1), p[..., 0]), np.array([0, -1, 0.]))
        ps = rad(p[..., 1:2])
        f, t = f0 * np.cos(ps) + r * np.sin(ps), r * np.cos(ps) - f0 * np.sin(ps)
        Dh = base(f, t) @ R0t
        d = D["G"][..., :3, 3] - vez(Dh, of) - D["S"]
        L = np.linalg.norm(d, axis=-1)
        teto = (L1 + L2) * .9985
        Lc = np.clip(L, .12, teto)
        u = nrm(d)
        q = (L1 ** 2 - L2 ** 2 + Lc ** 2) / (2 * Lc)
        hh = np.sqrt(np.maximum(L1 ** 2 - q ** 2, 0))
        polo = vez(D["peito"], np.array([s * .92, .30, .10]))
        e1 = nrm(polo - u * ponto(polo, u))
        e2 = np.cross(u, e1)
        fi = rad(p[..., 2:3]) * s
        E = D["S"] + u * q[..., None] + (e1 * np.cos(fi) + e2 * np.sin(fi)) * hh[..., None]
        W = D["S"] + u * Lc[..., None]
        U, Ga = nrm(E - D["S"]), nrm(W - E)
        Da = base(U, Ga - U * ponto(Ga, U)) @ R0t
        ang = deg(np.arccos(np.clip((U * Ga).sum(-1), -1, 1)))
        Df = eixo_ang(np.cross(U, Ga), ang) @ Da
        Q = tr(Df) @ Dh
        f2 = Q[..., :, 0] * s
        dobra = deg(np.arccos(np.clip(f2[..., 0] * s, -1, 1)))
        x0 = np.array([s, 0, 0.])
        co, p0 = f2[..., 0] * s, -Q[..., :, 1]
        v = np.cross(f2, x0)
        t2 = p0 * co[..., None] + np.cross(v, p0) + v * (ponto(v, p0)[..., 0] / np.maximum(1 + co, 1e-6))[..., None]
        torce = deg(np.arctan2(-t2[..., 2], -t2[..., 1])) * s
        Up = vez(tr(D["peito"]), U)
        return dict(Da=Da, Df=Df, Dh=Dh, E=E, W=W, U=U, Ga=Ga, falta=np.maximum(L - teto, 0), dobra=dobra, torce=torce, cot=ang,
                    lat=deg(np.arctan2(s * Up[..., 0], -Up[..., 2])), fr=deg(np.arctan2(-Up[..., 1], -Up[..., 2])), sobra=(teto - L) * 1000, dentro=s * Up[..., 0])

    PRONA = .5                                                               # parte da torção que o antebraço assume

    def por_braco(self, l, M, D, p):
        r = self.braco(D, p)
        c, s = self.m.cab, LADOS[l]
        Df = eixo_ang(r["Ga"], self.PRONA * r["torce"]) @ r["Df"]                 # mesmo sinal nos dois lados: o eixo Ga já espelha
        for n, R, o in (("Arm", r["Da"], D["S"]), ("ForeArm", Df, r["E"]), ("Hand", r["Dh"], r["W"])):
            M[P + l + n] = afim(R, o - vez(R, c[P + l + n]))
        r["erro"] = np.linalg.norm(apl(M[P + l + "Hand"], self.palma[l])[:, 0] - D["G"][:, :3, 3], axis=1) * 1000
        return r

    def dados_braco(self, l, M, G):
        return dict(l=l, S=apl(M[P + l + "Shoulder"], self.m.cab[P + l + "Arm"])[:, 0], peito=M[P + "Spine2"][:, :3, :3], G=G)

    def inverso(self, l, M, G):
        """Parâmetros (T, 3) que reproduzem um braço já posado."""
        c, s = self.m.cab, LADOS[l]
        D = self.dados_braco(l, M, G)
        Dh = M[P + l + "Hand"][:, :3, :3]
        f, t, r = s * Dh[..., 0], -Dh[..., 1], G[:, :3, 2]
        ps = np.arctan2(ponto(f, r), ponto(t, r))
        f0 = f * np.cos(ps) - t * np.sin(ps)
        loc = vez(tr(G[:, :3, :3]), f0)
        rho = deg(np.arctan2(loc[:, 0], -loc[:, 1]))
        E = apl(M[P + l + "ForeArm"], c[P + l + "ForeArm"])[:, 0]
        p = np.c_[rho, deg(ps[:, 0]), np.zeros(len(rho))]
        g = np.arange(-180, 180, .5)
        for i in range(len(p)):
            Di = {k: (np.broadcast_to(v[i], (len(g),) + v[i].shape) if isinstance(v, np.ndarray) else v) for k, v in D.items()}
            q = np.tile(p[i], (len(g), 1))
            q[:, 2] = g
            p[i, 2] = g[np.linalg.norm(self.braco(Di, q)["E"] - E[i], axis=1).argmin()]
        return p

    # ---- obstáculos: pontos com normal, presos ao osso que manda neles -------------
    def obstaculo(self, osso, pecas):
        ch = (osso, tuple(pecas))
        if ch not in self.nuv:
            t = self.m.tris(*pecas)
            i = self.m.ossos.index(P + osso)
            t = t[self.m.W[t][:, :, i].mean(1) > .34]
            V, _, n = self.m.densa(t, 3) if len(t) else (np.zeros((1, 3)) + 99, 0, np.zeros((1, 3)))
            self.nuv[ch] = (cKDTree(V), V, n)
        return self.nuv[ch]

    def perto(self, M, pontos, r, obst, esc=.006):
        """Punição de pontos (T, n, 3) a menos de r da superfície das peças de `obst` ({osso: peças})."""
        tot = 0.0
        for osso, pecas in obst.items():
            kd, V, n = self.obstaculo(osso, pecas)
            iM = np.linalg.inv(M[P + osso])
            q = np.einsum("tij,tnj->tni", iM[:, :3, :3], pontos) + iM[:, None, :3, 3]
            d, i = kd.query(q.reshape(-1, 3), distance_upper_bound=.13)
            fora = i >= len(V)
            i = np.minimum(i, len(V) - 1)
            sd = ((q.reshape(-1, 3) - V[i]) * n[i]).sum(1)
            d = np.where(fora, .13, np.where(sd < 0, -d, d)).reshape(q.shape[:2])
            tot = tot + (np.maximum(r - d, 0) / esc) ** 2
        return tot.sum(1)

    def custo_braco(self, D, p, ref, M, op):
        r = self.braco(D, p)
        m = lambda x: np.maximum(x, 0)  # noqa: E731
        c = (r["torce"] / 42) ** 2 + (r["dobra"] / 34) ** 2 + 4 * (m(abs(r["torce"]) - op["torce"]) / 5) ** 2 + 4 * (m(r["dobra"] - op["dobra"]) / 5) ** 2
        c = c + (m(op["lat"][0] - r["lat"]) / 6) ** 2 * (r["fr"] < 95) + (m(r["lat"] - op["lat"][1]) / 8) ** 2 * (r["fr"] < 95) + (m(-r["fr"] - 35) / 6) ** 2
        c = c + (m(-.05 - r["dentro"]) / .06) ** 2 + (r["falta"] / .002) ** 2 + (m(abs(p[..., 1]) - 24) / 2) ** 2 + 2 * (m(r["cot"] - 135) / 6) ** 2 + (((p - ref) / op["solto"]) ** 2).sum(-1)
        w = np.array([.10, .35, .6, .85, 1.0])[None, :, None]
        f = r["E"][:, None] * (1 - w) + r["W"][:, None] * w
        mao = D["G"][:, None, :3, 3] * np.array([1., .5])[None, :, None] + r["W"][:, None] * np.array([0, .5])[None, :, None]
        a = D["S"][:, None] + (r["E"] - D["S"])[:, None] * np.array([.80, .92])[None, :, None]
        if op.get("chao"):
            c = c + (m(op["chao"] - f[..., 2]) / .004).__pow__(2).sum(1)
        if op.get("humano"):                                                     # ombro e cotovelo dentro do alcance (comum/bracos.py)
            t_ = tr(D["peito"])
            c = c + op["humano"] * bracos.custo(vez(t_, r["U"]), vez(t_, r["Ga"]), LADOS[D["l"]], vez(t_, D["S"] - r["W"])[..., 2] > bracos.BAIXA)
        c = c + self.perto(M, a, op["r_alto"], op["obst_alto"], .0035)
        c = c + self.perto(M, f, op["r_ante"], op["obst"], .005) + self.perto(M, mao, op["r_mao"], op["obst"], .005)
        return c, r

    def resolver_braco(self, D, M, ref, op, ini=None, fim=None, ciclo=False, liso=2.0, semente=None):
        """Acha, para a ação inteira, os três números do braço: menor custo com caminho liso no tempo."""
        T = len(D["S"])
        ref = np.broadcast_to(np.asarray(ref, float), (T, 3))
        liso = op.get("liso", liso)
        if semente is None:
            # caminho mais barato por uma grade (programação dinâmica): evita o vale errado, com o braço do outro lado do peito
            g = np.array([(a, b, c) for a in (range(op["gira"][0], op["gira"][1] + 1, 14) if op.get("gira") else range(-168, 169, 14) if op.get("largo") else range(-84, 85, 14)) for b in (-20, -10, 0, 10, 20) for c in range(-105, 106, 15)], float)
            n = len(g)
            pulo = (((g[:, None] - g[None]) / (12, 8, 12)) ** 2).sum(2)
            tot, de, tz = None, [], None
            for t in range(T):
                Dt = {k: (np.broadcast_to(v[t], (n,) + v[t].shape) if isinstance(v, np.ndarray) else v) for k, v in D.items()}
                Mt = {k: np.broadcast_to(M[k][t], (n, 4, 4)) for k in {P + o for o in op["obst"]}}
                c, r_ = self.custo_braco(Dt, ref[t] + g, ref[t], Mt, op)
                tz, ta = r_["torce"], tz if t else None                           # o antebraço não dá a volta de um quadro para o outro
                if t == 0 and ini is not None:
                    c = c + 1e4 * ((((ref[0] + g - ini) / (12, 8, 12)) ** 2).sum(1))
                if t == T - 1 and fim is not None:
                    c = c + 1e4 * ((((ref[t] + g - fim) / (12, 8, 12)) ** 2).sum(1))
                if t:
                    # aceita-se um salto grande só se valer a pena
                    x = tot[None] + pulo + (((ref[t] - ref[t - 1]) / 12) ** 2).sum() + ((tz[:, None] - ta[None]) / 22) ** 2
                    i = x.argmin(1)
                    de.append(i)
                    c = c + x[np.arange(n), i]
                tot = c
            cam = [int(tot.argmin())]
            for i in de[::-1]:
                cam.append(int(i[cam[-1]]))
            p = ref + g[cam[::-1]]
        else:
            p = np.array(semente, float)
        livre = np.ones(T, bool)
        p = gauss(p, 2.0, ciclo)
        for v, i in ((ini, 0), (fim, -1)):
            if v is not None:
                p[i], livre[i] = v, False
        esc = np.array([10., 6., 10.])
        if ciclo:
            livre[-1] = False

        def f(x):
            q = p.copy()
            q[livre] = x.reshape(-1, 3) * esc
            if ciclo:
                q[-1] = q[0]
            c0, _ = self.custo_braco(D, q, ref, M, op)
            g_ = np.zeros((T, 3))
            for k in range(3):
                dq = q.copy()
                dq[:, k] += .05
                g_[:, k] = (self.custo_braco(D, dq, ref, M, op)[0] - c0) / .05
            y = q / esc
            gy = np.zeros((T, 3))
            if ciclo:
                y2 = np.roll(y[:-1], -1, 0) - 2 * y[:-1] + np.roll(y[:-1], 1, 0)
                w = 2 * liso * y2
                gy[:-1] = np.roll(w, 1, 0) - 2 * w + np.roll(w, -1, 0)
                c0 = c0[:-1]
            else:
                y2 = y[2:] - 2 * y[1:-1] + y[:-2]
                w = 2 * liso * y2
                gy[2:] += w
                gy[1:-1] -= 2 * w
                gy[:-2] += w
            return c0.sum() + liso * (y2 ** 2).sum(), (g_ * esc + gy)[livre].ravel()
        r = minimize(f, (p / esc)[livre].ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=140, maxfun=190))
        p[livre] = r.x.reshape(-1, 3) * esc
        if ciclo:
            p[-1] = p[0]
        return p

    # ---- dedos -------------------------------------------------------------------
    NOMES = ("Index", "Middle", "Ring", "Pinky")

    def dedos(self, l, M, v):
        """v (T, 15): três dobras por dedo (graus) e o polegar (x, z, dobra)."""
        s = LADOS[l]
        for i, d in enumerate(self.NOMES + ("Thumb",)):
            for k in (1, 2, 3):
                o = f"{P}{l}Hand{d}{k}"
                if d == "Thumb":
                    R = eixo_ang((0, 0, 1), v[:, 13]) @ eixo_ang((1, 0, 0), v[:, 12]) if k == 1 else eixo_ang((1, 0, 0), v[:, 14] * (1 if k == 2 else .6))
                else:
                    R = eixo_ang((0, 0, 1), -s * v[:, 3 * i + k - 1])
                r = self.m.rest[o]
                M[o] = M[self.m.pai[o]] @ (r @ afim(R, np.zeros((len(R), 3))) @ np.linalg.inv(r))


# ==========================================================================
# 5. Panos e pendurados: pêndulo com peso, atraso e contato
# ==========================================================================
class Painel:
    """Um osso `sec_*` que pende. `fora` (x, y) = para onde ele abre; `teto` graus; `w`, `z` = frequência (rad/s) e
    amortecimento; `lado` = quanto balança de lado (graus). `volta`: o osso de baixo desfaz o giro do de cima e cai a prumo."""

    def __init__(self, osso, fora, teto=45, w=11.0, z=.38, lado=5.0, volta=False, prumo=1.0, piso=0.0, coxa=None, copia=.9):
        self.osso, self.fora, self.teto, self.w, self.z, self.lado, self.volta, self.prumo, self.piso = osso, np.array([*fora, 0.]), teto, w, z, lado, volta, prumo, piso
        self.coxa, self.copia = coxa, copia
        self.fora = self.fora / np.linalg.norm(self.fora)
        self.eixo = np.cross([0, 0, -1.], self.fora)
        self.lat = np.cross(self.fora, [0, 0, -1.])                             # para onde a ponta vai com giro de lado positivo

    def da_coxa(self, M):
        """Balanço da coxa do mesmo lado, em graus no eixo do painel: o pano de lado vai e volta com ela."""
        if not self.coxa:
            return np.zeros(len(M[P + "Hips"]))
        d = vez(tr(M[P + "Hips"][:, :3, :3]) @ M[P + self.coxa + "UpLeg"][:, :3, :3], np.array([0, 0, -1.]))
        return self.copia * deg(np.arctan2(d @ self.lat, np.maximum(-d[:, 2], .15)))

    def giro(self, th, fi):
        return eixo_ang(self.fora, fi) @ eixo_ang(self.eixo, th)


class Grupo:
    """Painéis do mesmo nível e as peças que eles precisam cobrir."""

    def __init__(self, paineis, fora, dentro, folga=.003, alav=.10, voltas=22, minimo_w=.10):
        self.paineis, self.fora, self.dentro, self.folga, self.alav, self.voltas, self.minimo_w = paineis, fora, dentro, folga, alav, voltas, minimo_w


def pisar(m: Modelo, M, g: Grupo, th0, fi, quadros=None, devolve=True):
    """Menor abertura (T, n) que deixa as peças de dentro cobertas, a partir de th0. De cada ponto do pano sai um raio de
    fora para dentro; se acha a perna antes do pano, o painel dono do ponto abre."""
    T, ps = len(M[P + "Hips"]), g.paineis
    f = m.tris(*g.fora)
    if len(f) > 520:
        idx = np.vstack([np.repeat(np.unique(f)[:, None], 3, 1), f])
    else:
        idx = np.vstack([np.repeat(np.unique(f)[:, None], 3, 1), f, f[:, [0, 0, 1]], f[:, [1, 1, 2]], f[:, [2, 2, 0]]])
    V, W = m.V[idx].mean(1), m.W[idx].mean(1)
    io = [m.ossos.index(p.osso) for p in ps]
    for i, p in zip(io, ps):                                                    # o painel de baixo, ainda não resolvido, vai com o de cima
        for j, n in enumerate(m.ossos):
            if m.pai.get(n) == p.osso:
                W[:, i] += W[:, j]
                W[:, j] = 0
    k = W[:, io].max(1) > g.minimo_w
    V, W, idx = V[k], W[k], idx[k]
    r0 = np.array([nrm(np.r_[v[:2] - (0, m.cab[P + "Hips"][1]), 0]) for v in V])
    centro = m.V[np.unique(f)][:, :2].mean(0)
    r0 = nrm(np.c_[V[:, :2] - centro, np.zeros(len(V))])
    al = np.stack([r0 @ p.fora for p in ps], 1)                                 # quanto o painel move o ponto para fora
    fixo = m.pele_lote({**M, **{p.osso: np.zeros((T, 4, 4)) for p in ps}}, V=V, W=W)
    den = np.unique(np.concatenate([m.verts(*g.dentro)]))
    vd = m.pele_lote(M, den)
    mapa = np.zeros(len(m.V), int)
    mapa[den] = np.arange(len(den))
    fd = mapa[m.tris(*g.dentro)].tolist()
    th, sobra = np.array(th0, float), np.zeros(T)
    hom = np.c_[V, np.ones(len(V))]
    for t in range(T) if quadros is None else quadros:
        arv = BVHTree.FromPolygons(vd[t].tolist(), fd)
        e = r0 @ (M[P + "Hips"][t][:3, :3]).T
        pais = [M[m.pai[p.osso]][t] for p in ps]

        def mede(g_, so=None):
            X, piv = fixo[t].copy(), []
            for j, p in enumerate(ps):
                Mo = pais[j] @ em_volta(p.giro(g_[j], fi[t, j]), m.cab[p.osso])
                X += W[:, io[j], None] * (hom @ Mo.T)[:, :3]
                piv.append(vez(Mo[:3, :3], m.cab[p.osso]) + Mo[:3, 3])
            falta, pior = np.zeros(len(ps)), 0.0
            O, De = (X + e * .22).tolist(), (-e).tolist()
            for i in range(len(X)):
                h = arv.ray_cast(O[i], De[i], .22 + g.folga)
                if h[0] is None:
                    continue
                fs = .22 - h[3] + g.folga
                br = np.linalg.norm(X[i] - np.array(piv), axis=1)
                ok = (W[i, io] > g.minimo_w) & (al[i] > .35) & (br > g.alav)
                if ok.any():
                    falta = np.where(ok, np.maximum(falta, fs / np.maximum(al[i], .6) / br * np.minimum(1, W[i, io] * 1.3)), falta)
                    pior = max(pior, fs)
            return falta, pior
        for v_ in range(g.voltas):
            falta, pior = mede(th[t])
            passo = np.minimum(np.minimum(deg(falta) * .75, 10), [p.teto for p in ps] - th[t])
            if passo.max() < .12:
                break
            th[t] += np.maximum(passo, 0)
        if devolve and v_:                                                      # o que sobrou volta: um painel não paga pelo vizinho
            pior = mede(th[t])[1]
            for passo in (8, 3):
                for j in np.argsort(-(th[t] - th0[t])):
                    while th[t, j] - th0[t, j] > passo:
                        g_ = th[t].copy()
                        g_[j] -= passo
                        p2 = mede(g_)[1]
                        if p2 > max(pior, 0) + .0006:
                            break
                        th[t], pior = g_, max(pior, p2)
        sobra[t] = pior
    return th, sobra * 1000


def envelope(x, raio=2, s=1.4, ciclo=False):
    """Curva lisa que nunca passa por baixo de x."""
    y = np.asarray(x, float)
    b = np.concatenate([y[:-1][-9:], y, y[1:][:9]]) if ciclo else np.pad(y, 9, mode="edge")
    n = len(b)
    mx = np.array([b[max(0, i - raio):i + raio + 1].max() for i in range(n)])
    r = gauss(mx, s)
    r = np.maximum(r, b)
    r = np.maximum(gauss(r, .7), b)[9:-9]
    if ciclo:
        r[0] = r[-1] = max(r[0], r[-1])
    return r


def pendulo(m, M, p: Painel, piso, ciclo, vento=None, passos=8, ini=None, extra=None):
    """(th, fi) por quadro. O alvo é o prumo (gravidade); a aceleração da ponta dá o atraso; `piso` é o contato.
    `vento` (T, 3) m/s². `ini` = (th, fi, velocidades) do idle-loop."""
    T = len(piso)
    Mp = M[m.pai[p.osso]]
    L = np.linalg.norm(m.cauda[p.osso] - m.cab[p.osso])
    ponta = apl(Mp, m.cauda[p.osso] * .7 + m.cab[p.osso] * .3)[:, 0]
    n = T - 1
    if ciclo:
        ac = (np.roll(ponta[:-1], -1, 0) - 2 * ponta[:-1] + np.roll(ponta[:-1], 1, 0)) * FPS ** 2
        ac = np.concatenate([ac, ac[:1]])
    else:
        ac = np.zeros((T, 3))
        ac[1:-1] = (ponta[2:] - 2 * ponta[1:-1] + ponta[:-2]) * FPS ** 2
    ac = np.clip(gauss(ac, .8, ciclo), -30, 30)
    if vento is not None:
        ac = ac - vento
    R = Mp[:, :3, :3]
    e, la = vez(R, p.fora), vez(R, p.lat)
    bx = vez(tr(R), np.broadcast_to([0, 0, -1.], (T, 3)))                          # o prumo, visto do osso-pai
    eq, eq_l = deg(np.arctan2(bx @ p.fora, -bx[:, 2])) * p.prumo, deg(np.arctan2(bx @ p.lat, -bx[:, 2])) * p.prumo
    if extra is not None:
        eq = eq + extra
    a_e, a_l = -deg((ac * e).sum(1)) / L * .55, -deg((ac * la).sum(1)) / L * .55
    seq = list(range(n)) * 4 if ciclo else [0] * 30 + list(range(T))
    th, fi, vt, vf = max(eq[0], piso[0]), 0.0, 0.0, 0.0
    if ini is not None:
        th, fi, vt, vf = ini
        seq = list(range(T))
    out, dt, ant = np.zeros((T, 2)), 1 / FPS / passos, seq[0]
    for i, t in enumerate(seq):
        if not (i == 0 and ini is not None):
            for sp in range(1, passos + 1):
                f = sp / passos
                mi = lambda x: x[ant] * (1 - f) + x[t] * f  # noqa: E731,B023
                vt += (-p.w ** 2 * (th - mi(eq)) - 2 * p.z * p.w * vt + mi(a_e)) * dt
                vf += (-(p.w * .9) ** 2 * (fi - mi(eq_l) * .4) - 2 * p.z * p.w * vf + mi(a_l)) * dt
                th, fi = th + vt * dt, fi + vf * dt
                b = mi(piso)
                if th < b:
                    th, vt = b, max(vt, (piso[t] - piso[ant]) * FPS)
                if th > p.teto:
                    th, vt = p.teto, min(vt, 0)
                if abs(fi) > p.lado:
                    fi, vf = math.copysign(p.lado, fi), 0.0
        ant = t
        if i >= len(seq) - (n if ciclo else T):
            out[t] = th, fi
    if ciclo:                                                                     # fecha: o resto da diferença se espalha no ciclo
        out[-1] = out[0]
    return out[:, 0], out[:, 1]


# ==========================================================================
# 6. Cena: canais -> todos os ossos
# ==========================================================================
class Cena:
    """ficha: ver `Ficha`."""

    def __init__(self, ficha, trab):
        self.f, self.trab = ficha, pathlib.Path(trab)
        self.leve = Modelo(trab, "leve")
        self.m = Modelo(trab, "cheia")
        if getattr(ficha, "guarda_antes", False):
            malha_de_antes(self.leve, trab)
            malha_de_antes(self.m, trab)
        z = np.load(self.trab / "base.npz", allow_pickle=True)
        self.K = Corpo(self.m, {l: z["palma_" + l] for l in LADOS}, ficha.pega)
        self.K.PRONA = ficha.prona
        self.tab = {l: z["dedos_" + l] for l in LADOS}
        self.PSI, self.base = z["psi"], {k: z[k] for k in z.files}
        self.parada = {k[2:]: z[k][None] for k in z.files if k.startswith("M_")}
        self.C = {}
        if "arma0" in self.base:                                                 # opcional (`base_extra`): a arma na T-pose com +Z ao longo do cabo, quando o osso dela nasceu com outros eixos
            self.m.rest["sec_arma"] = self.leve.rest["sec_arma"] = np.array(self.base["arma0"], float)
        Ma, d = (self.parada["sec_arma"] @ self.m.rest["sec_arma"])[0], ficha.parado      # arma e mãos do parado, como o Modelador as deixou
        d.setdefault("arma_p", Ma[:3, 3])
        d.setdefault("arma_q", quat(Ma[None, :3, :3])[0])
        for l, s in LADOS.items():
            H = self.parada[P + l + "Hand"][0]
            for k, v in (("mao", H[:3, :3] @ z["palma_" + l] + H[:3, 3]), ("ded", s * H[:3, 0]), ("pal", -H[:3, 2])):
                d.setdefault(k + l[0], v)
        ficha.parado = zero(d)
        self._parado()

    def _parado(self):
        """Ajusta o peito e as pegas do parado; os braços saem da pose do Modelador."""
        C = Canais(1, self.f.parado)
        M = self.K.tronco(C)
        self.K.peito0 = M[P + "Spine2"][0]
        self.ref, self.r_alto = {}, {}
        Ma = self.K.arma(M, C)
        for l in LADOS:
            G = self.K.pega_de(l, M, Ma, C, (0, 0))
            self.ref[l] = self.K.inverso(l, {**M, **{k: v for k, v in self.parada.items() if k.startswith(P + l) and "Shoulder" not in k}}, G)[0]
            if l in (getattr(self.f, "ref_bracos", None) or {}):                  # opcional: parado com pega diferente da do Modelador; (giro da mão, obliquidade, cotovelo) em graus
                self.ref[l] = np.array(self.f.ref_bracos[l], float)
            D, r, x = self.K.dados_braco(l, M, G), getattr(self.f, "r_alto", 0.0), None   # o braço nunca é empurrado mais longe do que já está no parado
            x = self.K.braco(D, self.ref[l][None])
            a = D["S"][:, None] + (x["E"] - D["S"])[:, None] * np.array([.80, .92])[None, :, None]
            while r > .02 and self.K.perto(M, a, r, self.f.obst_alto, .007)[0] > .05:
                r -= .002
            self.r_alto[l] = r
            t = self.tab[l]                                                   # polegar: um só para todas as obliquidades; dedos: sem os degraus da busca
            t[:, 12:] = t[int(np.abs(self.PSI - self.ref[l][1]).argmin()), 12:]
            t[:, :12] = gauss(t[:, :12], 1.0)
            if l in (getattr(self.f, "polegares", None) or {}):                   # opcional: polegar em volta do cabo quando a busca o deixa esticado: (x, z, dobra) ou {obliquidade: (x, z, dobra)}
                pol = self.f.polegares[l]
                if isinstance(pol, str):                                      # "fecha": procura, para cada obliquidade, o polegar que abraça o cabo ou os dedos; "abraca": o mesmo, com a ponta mais dobrada, para mão pequena
                    t[:, 12:] = self.polegar_fecha(l, t[:, :12], rente=pol == "abraca")
                    continue
                t[:, 12:] = pol if not isinstance(pol, dict) else np.stack([np.interp(self.PSI, sorted(pol), [pol[g][i] for g in sorted(pol)]) for i in range(3)], -1)

    def polegar_fecha(self, l, dedos, rente=False):
        """(n, 3): o polegar (x, z, dobra) que dá a volta no cabo pelo lado de lá dos dedos e pousa nele, ou em cima deles, sem furar; liso de uma obliquidade para a outra."""
        m, K, s, raio = self.m, self.K, LADOS[l], self.f.raio
        g = np.array([(a, b, d) for a in range(-70, 41, 10) for b in range(-60, 61, 10) for d in range(0, 76, 15)], float)
        if rente:
            g = np.array([(a, b, d) for a in range(-90, 1, 10) for b in range(-90, 91, 10) for d in range(15, 91, 15)], float)
        n = len(g)
        M = {k: np.tile(np.eye(4), (n, 1, 1)) for k in m.ossos}
        W = lambda ds, js: m.W[:, [m.ossos.index(f"{P}{l}Hand{d}{j}") for d in ds for j in js]].sum(1)  # noqa: E731
        ip, ib = np.nonzero(W(["Thumb"], [3]) > .6)[0], np.nonzero((W(["Thumb"], [2]) > .5))[0]
        io = np.nonzero(W(K.NOMES, [1, 2, 3]) > .6)[0]
        tris = np.array([t for t in m.tris(*[p for p in ("mao_E", "mao_D") if p in m.peca]) if np.isin(t, io).all()])
        custo = []
        for i, psi in enumerate(self.PSI):
            K.dedos(l, M, np.c_[np.tile(dedos[i], (n, 1)), g])
            e = np.array([s * math.sin(rad(psi)), -math.cos(rad(psi)), 0.])
            pt, pb = m.pele_lote(M, ip) - self.K.palma[l], m.pele_lote(M, ib) - self.K.palma[l]
            V = m.pele(M, 0)
            a, b, c = np.moveaxis(V[tris], 1, 0)
            N, X = nrm(np.cross(b - a, c - a)), (a + b + c) / 3 - self.K.palma[l]
            kd = cKDTree(X)

            def cabo(p):
                r = p - (p @ e)[..., None] * e
                return np.linalg.norm(r, axis=-1) - raio, r

            def dedo(p):
                d, j = kd.query(p.reshape(-1, 3))
                q = p.reshape(-1, 3)
                return (np.sign(((q - X[j]) * N[j]).sum(1)) * d).reshape(p.shape[:2])
            (dt, _), (db, _) = cabo(pt), cabo(pb)
            ft, fb = dedo(pt), dedo(pb)
            c0 = pt.mean(1)
            _, r = cabo(c0)
            r = nrm(r)
            volta = r[:, 2]                                                   # -1 = do outro lado do cabo; a palma do descanso olha para -Z
            fura = np.maximum(-.0015 - np.minimum(dt.min(1), db.min(1)), 0) + 1.5 * np.maximum(-.001 - np.minimum(ft.min(1), fb.min(1)), 0)
            pousa = np.minimum(np.abs(dt.min(1)), np.abs(ft.min(1)))
            u = nrm(pt.mean(1) - pb.mean(1))
            if rente:                                                         # a polpa inteira perto do cabo, e não só um ponto dela
                custo.append((np.maximum(fura - .001, 0) / .0012) ** 2 + (np.maximum(cabo(pt)[0].mean(1) - .009, 0) / .0035) ** 2 + 2 * (1 + volta) ** 2 + 3 * (u @ e) ** 2)
                continue
            custo.append((fura / .0012) ** 2 + (pousa / .003) ** 2 + 8 * (1 + volta) ** 2 + 11 * (u @ e) ** 2 + (((g - (0, 0, 45)) / (45, 45, 25)) ** 2).sum(1) * .8)
        custo, pulo = np.array(custo), (((g[:, None] - g[None]) / 14) ** 2).sum(2)
        tot, de = custo[0], []
        for i in range(1, len(custo)):
            x = tot[None] + pulo
            j = x.argmin(1)
            de.append(j)
            tot = custo[i] + x[np.arange(n), j]
        cam = [int(tot.argmin())]
        for j in de[::-1]:
            cam.append(int(j[cam[-1]]))
        cam = cam[::-1]
        self.custo_polegar = {**getattr(self, "custo_polegar", {}), l: [round(float(custo[i][j]), 1) for i, j in enumerate(cam)]}
        return gauss(g[cam], .7)

    def op(self, l, **kw):
        o = dict(torce=58, dobra=38, lat=(6, 62), solto=np.array([45., 14, 60]), r_alto=self.r_alto[l], r_ante=self.f.r_ante, r_mao=self.f.r_mao, obst=self.f.obst, obst_alto=self.f.obst_alto)
        o.update(self.f.op.get(l, {}))
        o.update({k: v for k, v in kw.items() if not (isinstance(v, dict) and set(v) <= set(LADOS))})
        o.update({k: v[l] for k, v in kw.items() if isinstance(v, dict) and set(v) <= set(LADOS) and l in v})   # opcional: um valor para cada lado
        o["largo"] = l[0] in str(o.get("largo", ""))                            # lados em que a mão pode dar a volta no cabo
        return o

    def corpo(self, C):
        rel = {l: {} for l in LADOS}
        M = self.K.tronco(C)
        for l in LADOS:
            self.K.perna(l, M, C, rel)
        Ma = self.K.arma(M, C)
        M["sec_arma"] = Ma @ np.linalg.inv(self.m.rest["sec_arma"])
        return M, Ma, rel

    def bracos(self, C, ciclo=False, sai=0, ref=None, liso=2.0, solta=None, firme=(), **kw):
        """{lado: (T, 3)}. Fora de ciclo, as pontas são as do idle-loop e os últimos `sai` quadros o seguem.
        `firme`: lados em que, num ciclo quase parado, o braço fica com um jeito só (a mão continua no lugar; o cotovelo não procura outro)."""
        M, Ma, _ = self.corpo(C)
        out, T = {}, C.T
        for l in LADOS:
            r = np.asarray((ref or {}).get(l, self.ref[l]), float)
            D = self.K.dados_braco(l, M, self.K.pega_de(l, M, Ma, C, self.ref[l]))
            if ciclo:
                p = self.K.resolver_braco(D, M, r, self.op(l, **kw), ciclo=True, liso=liso)
                if l in firme:
                    p = np.tile(np.median(p, 0), (T, 1))
            else:
                f = self.b_idle[l]
                fim = f + [self.op(l, **kw).get("gira", (0, 0, 0))[2], 0, 0]      # opcional `gira` = {lado: (de, até, fim)}: a mão dá a volta inteira no cabo sem saltar em ±180 graus
                p = self.K.resolver_braco(D, M, r, self.op(l, **kw), f[0], None if sai < 0 else fim[0], liso=liso)
                if sai > 0:
                    w = suave(T - 1 - sai, T - 1, np.arange(T))[:, None]
                    p = p * (1 - w) + w * fim[(np.arange(T) - (T - 1)) % (len(f) - 1)]
            out[l] = p
        return out

    def alcancar(self, C, b, sai=0, minimo=7.0, teto=20.0, voltas=3, ciclo=False, **kw):
        """Onde o braço ficou no limite, o ombro vai atrás da mão (até `teto` graus) e o quadril completa. Refaz os braços."""
        T, c = C.T, self.m.cab
        w = np.minimum(suave(0, 4, np.arange(T)), suave(T - 1, T - 1 - max(sai, 1), np.arange(T))) if sai >= 0 else suave(0, 4, np.arange(T))
        w = np.ones(T) if ciclo else w
        for volta in range(voltas):
            M, Ma, _ = self.corpo(C)
            mexeu = 0.0
            for l in LADOS:
                D = self.K.dados_braco(l, M, self.K.pega_de(l, M, Ma, C, self.ref[l]))
                r = self.K.braco(D, b[l])
                usa = 1 - np.clip(C["livre" + l[0]][:, 0], 0, 1) if kw.get("so_no_cabo", True) else 1.0
                falta = envelope(np.maximum(minimo - r["sobra"], 0) * usa, 2, 1.2, ciclo) * w * 1.15
                if falta.max() < 1:
                    continue
                mexeu = max(mexeu, falta.max())
                R2 = M[P + "Spine2"][:, :3, :3]
                o = apl(M[P + l + "Shoulder"], c[P + l + "Shoulder"])[:, 0]
                br, u = vez(tr(R2), D["S"] - o), vez(tr(R2), nrm(r["W"] - D["S"]))
                eixo = np.cross(br, u)
                g = deg(falta / 1000 / np.maximum(np.linalg.norm(eixo, axis=1), .05))
                v = C["est" + l[0]] + nrm(eixo) * g[:, None]
                a = np.linalg.norm(v, axis=1, keepdims=True)
                C["est" + l[0]] = v * np.minimum(1, teto / np.maximum(a, 1e-6))
                resto = envelope(np.maximum(a[:, 0] - teto, 0), 2, 1.2, ciclo) * rad(1) * .12 * w          # o que o ombro não dá, o quadril dá
                C["quadril"] = C["quadril"] + nrm(r["W"] - D["S"]) * [1, 1, .3] * resto[:, None]
            if mexeu < 1:
                break
            M, Ma, _ = self.corpo(C)
            for l in LADOS:
                D = self.K.dados_braco(l, M, self.K.pega_de(l, M, Ma, C, self.ref[l]))
                if ciclo:
                    b[l] = self.K.resolver_braco(D, M, self.ref[l], self.op(l, **{k: v for k, v in kw.items() if k != "so_no_cabo"}), ciclo=True, semente=b[l])
                    continue
                f = self.b_idle[l]
                fim = f + [self.op(l, **kw).get("gira", (0, 0, 0))[2], 0, 0]
                p = self.K.resolver_braco(D, M, self.ref[l], self.op(l, **{k: v for k, v in kw.items() if k != "so_no_cabo"}), f[0], None if sai < 0 else fim[0], semente=b[l])
                if sai > 0:
                    k = suave(T - 1 - sai, T - 1, np.arange(T))[:, None]
                    p = p * (1 - k) + k * fim[(np.arange(T) - (T - 1)) % (len(f) - 1)]
                b[l] = p
        return b

    def montar(self, C, b):
        """Corpo, braços e dedos. Devolve M e o relatório."""
        M, Ma, rel = self.corpo(C)
        for l in LADOS:
            D = self.K.dados_braco(l, M, self.K.pega_de(l, M, Ma, C, self.ref[l]))
            r = self.K.por_braco(l, M, D, b[l])
            rel[l] |= {k: r[k] for k in ("torce", "dobra", "lat", "fr", "cot", "sobra", "erro")}
            k = l[0]
            v = np.stack([np.interp(b[l][:, 1], self.PSI, self.tab[l][:, j]) for j in range(15)], -1)
            v[:, :12] = np.maximum(v[:, :12] - C["solta" + k] * np.tile([.7, 1.0, .8], 4), np.tile([4., 8, 5], 4))
            v[:, 12:] *= 1 - np.clip(C["solta" + k] / 90, 0, .7)
            if "mao_de" + k in C:                                              # mistura com posturas soltas da mão
                w = np.clip(C["mao_peso" + k], 0, 1)
                v = v * (1 - w) + C["mao_de" + k] * w
            self.K.dedos(l, M, v)
        if hasattr(self.f, "montado"):                                       # segunda ferramenta: ossos presos à outra mão
            self.f.montado(self, M, C)
        return M, rel

    def panos(self, M, ciclo, vento=None, idle=None, sai=0, entra=5, grupos=None, manual=None):
        """Escreve os `sec_*` que pendem. `idle` = (th, fi) do idle-loop por painel, para sair dele e voltar a ele.
        `manual`: {osso: (T,) graus somados ao prumo}. Devolve {osso: (th, fi)}."""
        T, out = len(M[P + "Hips"]), {}
        rest = [n for n in self.m.ossos if n.startswith("sec_") and n not in getattr(self.f, "props", ("sec_arma",))]
        for n in rest:
            M[n] = M[self.m.pai[n]].copy()
        rel = self.rel_panos = {}
        if "SEM_PANO" in os.environ:                                   # rascunho rápido
            return out
        for g in grupos or self.f.grupos():
            ps = g.paineis
            fc = np.stack([p.da_coxa(M) for p in ps], 1)
            fi = fc.copy()
            th0 = np.stack([-out[self.m.pai[p.osso]][0] if p.volta else np.full(T, p.piso) for p in ps], 1)
            req = np.max([pisar(m, M, g, th0, fi)[0] for m in (self.m, self.leve)], 0)
            for j, p in enumerate(ps):
                piso = envelope(req[:, j], ciclo=ciclo)
                ini = None
                if idle:
                    a, b_ = idle[p.osso]
                    ini = (a[0], b_[0], (a[1] - a[0]) * FPS, (b_[1] - b_[0]) * FPS)
                ex = np.zeros(T)
                if manual and p.osso in manual:
                    ex = ex + manual[p.osso]
                th, fj = pendulo(self.m, M, p, piso, ciclo, vento, ini=ini, extra=ex)
                if ciclo:
                    th, fj = np.maximum(gauss(th, .6, True), piso), gauss(fj, .6, True)
                if idle:
                    q, nn = np.arange(T), len(idle[p.osso][0]) - 1
                    w = suave(T - 1 - sai, T - 1, q) if sai else np.zeros(T)
                    a, b_ = (x[(q - (T - 1)) % nn] for x in idle[p.osso])
                    th = np.maximum(gauss(th, .6), piso * (1 - w)) * (1 - w) + a * w
                    fj = gauss(fj, .6) * (1 - w) + b_ * w
                    w = 1 - suave(0, entra, q)
                    a, b_ = (x[q % nn] for x in idle[p.osso])
                    th, fj = th * (1 - w) + a * w, fj * (1 - w) + b_ * w
                out[p.osso] = [th, fj]
                fi[:, j] = fc[:, j] + fj
            t2 = np.stack([out[p.osso][0] for p in ps], 1)
            for volta in range(2):                                              # o balanço de lado pode ter descoberto a perna
                t3 = np.max([pisar(m, M, g, t2, fi, devolve=False)[0] for m in (self.m, self.leve)], 0)
                d = t3 - t2
                if d.max() < .15:
                    break
                for j in range(len(ps)):
                    d[:, j] = envelope(d[:, j], 1, 1.0, ciclo)
                if idle:
                    d[0] = 0
                    d[-1] = d[-1] if sai < 0 else 0
                t2 = t2 + d
            for j, p in enumerate(ps):
                out[p.osso][0] = t2[:, j]
                M[p.osso] = M[self.m.pai[p.osso]] @ em_volta(p.giro(t2[:, j], fi[:, j]), self.m.cab[p.osso])
                rel[p.osso] = (round(float(t2[:, j].min()), 1), round(float(t2[:, j].max()), 1))
            for n in rest:                                                      # os filhos ainda não resolvidos vêm junto
                if n not in out:
                    M[n] = M[self.m.pai[n]].copy()
        self.rel_panos = rel
        return out

    # ---- chão --------------------------------------------------------------------------
    def mais_baixo(self, M, pecas=None, sem=()):
        """(T,) altura do ponto mais baixo (m) das peças, nas duas versões."""
        o = []
        for m in (self.m, self.leve):
            idx = m.verts(*[p for p in (pecas or m.peca) if p in m.peca and p not in sem])
            o.append(m.pele_lote(M, idx)[..., 2].min(1))
        return np.min(o, 0)

    def assentar(self, C, pecas, de, folga=.001, colar=None, voltas=3):
        """Sobe o quadril onde as `pecas` entrariam no chão, a partir do quadro `de`; de `colar` em diante também desce até tocar."""
        q = np.arange(1, C.T + 1)
        for v in range(voltas):
            M = self.corpo(C)[0]
            for n in self.m.ossos:                                              # braços e panos ainda não existem: vão com o osso-pai
                if n not in M:
                    M[n] = M[self.m.pai[n]]
            z = self.mais_baixo(M, pecas)
            for l in LADOS:                                                      # pé solto: sobe o tornozelo, não o corpo
                w = np.clip(C["perna" + l[0]][:, 0], 0, 1)
                zp = self.mais_baixo(M, self.f.medir["sola"][l])
                C["tor" + l[0]] = C["tor" + l[0]] + np.c_[np.zeros((C.T, 2)), envelope(np.maximum(folga - zp, 0) * (w > 0), 1, .8)]
            sobe = envelope(np.maximum(folga - z, 0) * (q >= de), 1, .8)
            if colar:
                sobe = np.where(q >= colar, gauss(folga - z, .5), sobe)
            C["quadril"] = C["quadril"] + np.c_[np.zeros((C.T, 2)), sobe]
        return C

    def fixar_joelhos(self, C, plantas, entra=4, sai=5, voltas=3):
        """Joelho que recebe peso não escorrega. `plantas`: {"L": (q0, q1, joelho, para onde aponta a canela, altura do tornozelo)}: do quadro
        q0 ao q1 joelho e tornozelo ficam parados e o quadril anda o mínimo para a coxa ter o comprimento dela. Antes e depois, passa em `entra`/`sai` quadros para as chaves."""
        q, c = np.arange(1, C.T + 1), self.m.cab
        fix = {}
        for k, (a, b, K, rumo, zt) in plantas.items():
            l = {"L": "Left", "R": "Right"}[k]
            K, L2 = np.asarray(K, float), np.linalg.norm(c[P + l + "Foot"] - c[P + l + "Leg"])
            A = K + np.array([*(nrm(np.asarray(rumo, float)) * math.sqrt(L2 ** 2 - (zt - K[2]) ** 2)), zt - K[2]])
            w = suave(a - entra, a, q) * (1 - suave(b, b + sai, q))
            A = np.broadcast_to(A, (C.T, 3))
            fix[k] = (l, K, A, w, np.linalg.norm(c[P + l + "Leg"] - c[P + l + "UpLeg"]))
        for v in range(voltas):
            M = self.corpo(C)[0]
            d = np.zeros((C.T, 3))
            Hs = {k: apl(M[P + "Hips"], c[P + x[0] + "UpLeg"])[:, 0] for k, x in fix.items()}
            for t in range(C.T):
                for it in range(20):
                    J, e = [np.eye(3) * .04], list(-.04 * d[t])                  # puxa de leve para a pose-chave: entra e sai sem degrau
                    for k, (l, K, A, w, L1) in fix.items():
                        if w[t] > 0:
                            u = Hs[k][t] + d[t] - K
                            n = np.linalg.norm(u)
                            J.append(w[t] ** 3 * (u / n)[None]), e.append(w[t] ** 3 * (L1 - n))     # ao cubo: o joelho que ainda vem não puxa a bacia
                    if len(J) == 1:
                        break
                    d[t] += np.linalg.lstsq(np.concatenate(J), np.array(e), rcond=None)[0]
            wm = np.max([x[3] for x in fix.values()], 0)
            C["quadril"] = C["quadril"] + d * wm[:, None]
            for k, (l, K, A, w, _) in fix.items():
                H = Hs[k] + d * wm[:, None]
                C["tor" + k] = C["tor" + k] * (1 - w[:, None]) + A * w[:, None]
                if v == voltas - 1:
                    C.trava = getattr(C, "trava", {}) | {l: (nrm(K - (H + A) / 2)[plantas[k][0] - 1], w)}
                C["jd" + k] = nrm(nrm(C["jd" + k]) * (1 - w[:, None]) + nrm(K - (H + A) / 2) * w[:, None])
        for v in range(4):                                                       # o pé que ainda entra no chão levanta a canela em volta do joelho
            M = self.corpo(C)[0]
            for n in self.m.ossos:
                if n not in M:
                    M[n] = M[self.m.pai[n]]
            for k, (l, K, A, w, _) in fix.items():
                L2 = np.linalg.norm(c[P + l + "Foot"] - c[P + l + "Leg"])
                sobe = envelope(np.maximum(.001 - self.mais_baixo(M, self.f.medir["sola"][l]), 0), 1, .8) * (w > 0)
                N = C["tor" + k] + np.c_[np.zeros((C.T, 2)), sobe]
                e = N - K
                h = np.sqrt(np.maximum(L2 ** 2 - e[:, 2] ** 2, 1e-4)) / np.maximum(np.linalg.norm(e[:, :2], axis=1), 1e-6)
                B = K + np.c_[e[:, :2] * h[:, None], e[:, 2]]                      # mesma canela, mais alta
                C["tor" + k] = N * (1 - w[:, None]) + B * w[:, None]
        return C

    def leva_joelho(self, C, k, q0, q1, bacia=False, curto=False):
        """Entre dois quadros já resolvidos, leva a perna pelo joelho: ele vai rente ao chão de um lugar ao outro e a canela gira com ele.
        `bacia`: o quadril dá a volta nesse joelho, com a coxa no comprimento dela. `curto`: a canela gira pelo lado mais curto, em vez de pelos ângulos como vêm."""
        l, c, q = {"L": "Left", "R": "Right"}[k], self.m.cab, np.arange(1, C.T + 1)
        M, _, _ = self.corpo(C)
        K, A = (apl(M[P + l + n], c[P + l + n])[:, 0] for n in ("Leg", "Foot"))
        H = apl(M[P + "Hips"], c[P + l + "UpLeg"])[:, 0]
        w = suave(q0, q1, q)
        d = A - K
        L2 = np.linalg.norm(d[q0 - 1])
        a, b = np.arctan2(d[q0 - 1, 1], d[q0 - 1, 0]), np.arctan2(d[q1 - 1, 1], d[q1 - 1, 0])
        b = a + (b - a + math.pi) % (2 * math.pi) - math.pi if curto else b
        a, z = a + (b - a) * w, d[q0 - 1, 2] * (1 - w) + d[q1 - 1, 2] * w
        r = np.sqrt(np.maximum(L2 ** 2 - z ** 2, 0))
        K2 = K[q0 - 1] * (1 - w[:, None]) + K[q1 - 1] * w[:, None]
        A2 = K2 + np.c_[r * np.cos(a), r * np.sin(a), z]
        m = ((q > q0) & (q < q1))[:, None]
        if bacia:
            e = H - K2
            n = np.linalg.norm(e, axis=1, keepdims=True)
            e = e * (np.linalg.norm(c[P + l + "Leg"] - c[P + l + "UpLeg"]) / n - 1) * m
            C["quadril"], H = C["quadril"] + e, H + e
        C["tor" + k] = np.where(m, A2, C["tor" + k])
        C["jd" + k] = np.where(m, nrm(K2 - (H + A2) / 2), C["jd" + k])
        C["perna" + k] = np.where(m, 1.0, C["perna" + k])
        return C

    def arma_no_chao(self, C, de, peca, folga=0.0):
        """De `de` em diante, a arma fica apoiada: o ponto mais baixo dela no z = 0."""
        q = np.arange(1, C.T + 1)
        V = [m.V[m.verts(peca)] for m in (self.m, self.leve)]
        Ma = afim(de_quat(C["arma_q"]), C["arma_p"]) @ np.linalg.inv(self.m.rest["sec_arma"])
        z = np.min([apl(Ma, v)[..., 2].min(1) for v in V], 0)
        w = suave(de - 3, de, q)
        C["arma_p"] = C["arma_p"] - np.c_[np.zeros((C.T, 2)), (z - folga) * w]

    def panos_no_chao(self, M, de, folga=.004, pula=()):
        """Depois de `panos`: o painel que entrou no chão gira o mínimo para ficar em cima dele."""
        T = len(M[P + "Hips"])
        for g in self.f.grupos():
            for p in [p for p in g.paineis if not p.osso.startswith(tuple(pula) or "-")]:
                filhos = [n for n in self.m.ossos if n == p.osso or self.m.pai.get(n) == p.osso]
                pai, th = M[self.m.pai[p.osso]], np.zeros(T)
                base_ = {n: M[n].copy() for n in filhos}
                ms = [(m, np.nonzero(m.W[:, [m.ossos.index(n) for n in filhos]].sum(1) > .3)[0]) for m in (self.m, self.leve)]
                ms = [x for x in ms if len(x[1])]
                g_ = np.array(sorted(range(-100, 101, 4), key=abs), float)
                R = eixo_ang(p.eixo, g_)
                for t in range(de - 1, T):
                    z = np.zeros(len(g_))
                    piv = apl(M[p.osso][t][None], self.m.cab[p.osso])[0, 0]
                    for m, i in ms:
                        io = [m.ossos.index(n) for n in filhos]
                        w = m.W[i][:, io].sum(1)
                        tudo = m.pele(M, t, i)
                        X = sum(m.W[i][:, k, None] * (np.c_[m.V[i], np.ones(len(i))] @ base_[n][t].T)[:, :3] for k, n in zip(io, filhos))
                        resto = tudo - X
                        G = pai[t][:3, :3] @ R @ pai[t][:3, :3].T
                        X2 = np.einsum("gij,nj->gni", G, X - w[:, None] * piv) + w[None, :, None] * piv
                        z = np.minimum(z, (resto[None] + X2)[..., 2].min(1) + folga)
                    ok = np.nonzero(z >= -.0005)[0]
                    th[t] = g_[ok[0] if len(ok) else z.argmax()]
                a = gauss(np.sign(th) * envelope(abs(th), 1, 1.0), .8)
                piv = apl(M[p.osso], self.m.cab[p.osso])[:, 0]
                G = pai[:, :3, :3] @ eixo_ang(p.eixo, a) @ tr(pai[:, :3, :3])
                D = afim(G, piv - vez(G, piv))
                for n in filhos:
                    M[n] = D @ base_[n]

    def saia_solta(self, M, mole=None, ciclo=False, idle=None, sai=0, entra=4, freia=None, **kw):
        """Saia comprida pela simulação de saia.py, sobre os mesmos ossos. `mole` (T,): de 0 (pano armado) a 1 (murcho, no chão).
        Com `idle` (as matrizes do idle-loop), sai da saia dele e, com `sai` > 0, volta a ela nos últimos quadros.
        `freia` (de 0): a partir desse quadro o pano vai chegando ao repouso dele, achado com 45 quadros a mais de corpo parado, e para no último quadro."""
        from .saia import Saia
        if not hasattr(self, "_saia"):
            self._saia = Saia([self.m, self.leve], self.f.saia)
        T, c, nos = len(M[P + "Hips"]), self.m.cab, self._saia.oss
        corpo = {o: x for o, x in M.items() if o not in nos}
        if freia is not None:                                                    # corpo parado no fim, para o pano dizer onde quer ficar
            mais = lambda x: np.concatenate([x, np.repeat(x[-1:], 45, 0)])  # noqa: E731
            corpo, mole = {o: mais(x) for o, x in corpo.items()}, mais(np.asarray(mole, float))
            kw = dict(kw, veste=mais(np.asarray(kw["veste"], float))) if kw.get("veste") is not None else kw
            kw = dict(kw, depois=(mais(np.asarray(kw["depois"][0], float)), kw["depois"][1])) if kw.get("depois") is not None else kw
        if callable(kw.get("alvos")):                                            # a ficha diz para onde o pano é puxado (só com `veste`)
            kw = dict(kw, alvos=kw["alvos"](self, corpo))
        N = self._saia.correr(corpo, mole, voltas=3 if ciclo else 1, ini={o: M[o][0] for o in nos}, **kw)
        if ciclo:                                                                # fecha a volta
            for o in nos:
                N[o][0] = N[o][-1]
        for o in nos:
            Q = self.m.rest[o][:3, :3]
            B = N[o][:, :3, :3] @ Q
            S = np.linalg.norm(B, axis=1)
            U = np.linalg.svd(B / S[:, None])
            R = de_quat(gauss(quat(U[0] @ U[2]), .7, ciclo))
            pd = N[self.m.pai[o]] if self.m.pai[o] in nos else corpo[self.m.pai[o]]
            S, d = np.exp(gauss(np.log(S), .7, ciclo)), gauss(apl(N[o], c[o])[:, 0] - apl(pd, c[o])[:, 0], .7, ciclo)
            if freia is not None:                                                # chega ao repouso com velocidade zero
                w = suave(freia, T - 1, np.arange(T))
                R, S, d = slerp(R[:T], np.broadcast_to(R[-1], (T, 3, 3)), w), np.exp(np.log(S[:T]) * (1 - w[:, None]) + np.log(S[-1]) * w[:, None]), d[:T] * (1 - w[:, None]) + d[-1] * w[:, None]
            N[o + "*"] = (R, S, d)
        for o in nos:                                                            # pai antes do filho: a costura vai com ele
            R, S, d = N.pop(o + "*")
            Q, pai = self.m.rest[o][:3, :3], M[self.m.pai[o]]
            if idle is not None:
                q = np.arange(T)
                w = suave(0, entra, q) * (1 - suave(T - 1 - sai, T - 1, q) if sai else 1)
                n = len(idle[o]) - 1
                j = np.where(q < T / 2, q % n, (q - (T - 1)) % n)
                rl = tr(idle[self.m.pai[o]][:, :3, :3]) @ idle[o][:, :3, :3]
                S0, d0 = np.linalg.norm(idle[o][:, :3, :3] @ Q, axis=1), apl(idle[o], c[o])[:, 0] - apl(idle[self.m.pai[o]], c[o])[:, 0]
                if max(np.abs(S0 - 1).max(), np.abs(d0).max()) < 1e-4:           # pano do parado só gira
                    R0, S0, d0 = pai[:, :3, :3] @ rl[j], np.ones((T, 3)), np.zeros((T, 3))
                else:                                                            # o do parado também estica e anda (saia que já balança solta nele)
                    R0 = pai[:, :3, :3] @ (rl @ Q / S0[:, None] @ Q.T)[j]
                    d0, S0 = vez(pai[:, :3, :3], vez(tr(idle[self.m.pai[o]][:, :3, :3]), d0)[j]), S0[j]
                R = slerp(R0 @ Q, R, w)
                S, d = S * w[:, None] + S0 * (1 - w[:, None]), d * w[:, None] + d0 * (1 - w[:, None])
            A = R * S[:, None] @ Q.T
            M[o] = afim(A, apl(pai, c[o])[:, 0] + d - vez(A, c[o]))

    def desencosta(self, M, pano, dentro, ossos, folga=.006, peso=None, voltas=6, custo=.2, liga=1.0, liso=6.0, alcance=.05, fundo=.035):
        """Último acerto do pano: onde uma peça de `dentro` ainda fura o `pano`, os `ossos` dele andam e giram o mínimo para ficar `folga` por fora, nas
        duas versões. A ação inteira é resolvida de uma vez, com caminho liso no tempo. `peso` (T,): 0 nos quadros que não mudam; `custo` de sair do lugar;
        `liga`: custo de um osso se afastar do osso-pai; `liso`: custo de tremer; `fundo`: mais fundo que isso (m), é o outro lado da perna e não conta.
        Devolve o maior deslocamento (mm) e o maior giro (graus)."""
        from scipy.sparse import coo_matrix, csc_matrix
        from scipy.sparse.linalg import spsolve
        T, J, br = len(M[P + "Hips"]), len(ossos), .20                           # br: braço típico, para pôr metros e radianos na mesma conta
        peso = np.ones(T) if peso is None else np.asarray(peso, float)
        fr = np.nonzero(peso > .01)[0]
        dados = []
        for m in (self.m, self.leve):
            V, W, _ = m.densa(m.tris(*[p for p in pano if p in m.peca]), 2 if m is self.m else 4)
            io = [m.ossos.index(o) for o in ossos]
            k = W[:, io].sum(1) > .15
            _, u = np.unique(np.round(V[k], 5), axis=0, return_index=True)
            V, W = V[k][u], W[k][u]
            pecas = []
            for p in dentro:
                if p in m.peca:
                    f = m.tris(p)
                    v = np.unique(f)
                    mapa = np.zeros(len(m.V), int)
                    mapa[v] = np.arange(len(v))
                    X = m.pele_lote(M, v)
                    pecas.append([BVHTree.FromPolygons(X[t].tolist(), mapa[f].tolist()) for t in fr])
            w = W[:, io]
            X0 = np.stack([w[:, j, None] * (np.einsum("tij,nj->tni", M[o][:, :3, :3], V) + M[o][:, None, :3, 3]) for j, o in enumerate(ossos)], 2)      # (T, n, J, 3)
            dados.append((w, X0, m.pele_lote({**M, **{o: np.zeros((T, 4, 4)) for o in ossos}}, V=V, W=W), pecas))
        Pv = np.stack([apl(M[o], self.m.cab[o])[:, 0] for o in ossos], 1)
        x, n = np.zeros((T, J, 6)), T * J * 6                                    # metros; o giro já multiplicado por `br`
        D2 = np.zeros((T - 2, T))
        for t in range(T - 2):
            D2[t, t:t + 3] = 1, -2, 1
        S = np.eye(T) * custo + liso * D2.T @ D2 + np.diag(np.where(peso > .01, 0, 1e6))
        R = np.kron(S, np.eye(6 * J))
        for a in range(J):
            for b in range(J):
                if self.m.pai[ossos[a]] == ossos[b]:
                    for t in range(T):
                        for c in range(6):
                            i, j = (t * J + a) * 6 + c, (t * J + b) * 6 + c
                            R[i, i] += liga
                            R[j, j] += liga
                            R[i, j] -= liga
                            R[j, i] -= liga
        R = csc_matrix(R)

        def giro(x):
            g = np.linalg.norm(x[..., 3:], axis=-1)
            return eixo_ang(np.where(g[..., None] > 1e-9, x[..., 3:], [1., 0, 0]), deg(g / br))
        li, co, va, alvo = [], [], [], []                                        # as condições das voltas anteriores continuam valendo
        for volta in range(voltas):
            Rx = giro(x)
            for w, X0, F, pecas in dados:
                for kt, t in enumerate(fr):
                    rel = np.einsum("jab,njb->nja", Rx[t], X0[t] - w[:, :, None] * Pv[t][None])
                    q = F[t] + (rel + w[:, :, None] * (Pv[t] + x[t, :, :3])[None]).sum(1)
                    for arvs in pecas:
                        for i, p in enumerate(q.tolist()):
                            h = arvs[kt].find_nearest(p, alcance)
                            if h[0] is None:
                                continue
                            nn = np.array(h[1])
                            s = float((q[i] - np.array(h[0])) @ nn)
                            if s > folga or s < -fundo or abs(s) < .6 * h[3]:        # beirada da peça: a normal não diz nada
                                continue
                            v = np.concatenate([np.stack([np.concatenate([w[i, j] * nn, np.cross(rel[i, j], nn) / br]) for j in range(J)])]).ravel()
                            c = t * J * 6 + np.arange(6 * J)
                            li.append(np.full(6 * J, len(alvo))), co.append(c), va.append(v), alvo.append(folga - s + v @ x[t].ravel())
            if not alvo:
                break
            A, b = coo_matrix((np.concatenate(va), (np.concatenate(li), np.concatenate(co))), (len(alvo), n)).tocsr(), np.array(alvo)
            y = x.ravel()
            for it in range(8):
                k = b - A @ y > 0
                y = spsolve(csc_matrix(A[k].T @ A[k] + R), A[k].T @ b[k])
            x = y.reshape(T, J, 6)
        x = x * peso[:, None, None]
        Rx = giro(x)
        for j, o in enumerate(ossos):
            M[o] = afim(Rx[:, j], Pv[:, j] + x[:, j, :3] - vez(Rx[:, j], Pv[:, j])) @ M[o]
        return round(float(np.linalg.norm(x[..., :3], axis=-1).max() * 1000), 1), round(float(deg(np.linalg.norm(x[..., 3:], axis=-1).max() / br)), 1)

    def escorre(self, M, osso, peca, corpo, de=1, ate=None, folga=.004, chao=.004, passo=14.0, peso=1.0, alcance=.12, junto=.05, lisa=1.0, prende=0.0, quieto=None):
        """O que pende de um ponto só (cordel, fita, chaves, pontas do lenço) cai com o peso, encosta no `corpo` e no chão e para quando o corpo para.
        Do quadro `de` ao `ate`, escolhe para a peça a sequência de direções que fica mais baixa, sem entrar em nada nas duas versões, girando até perto de
        `passo` graus por quadro. `junto`: metros a partir do osso em que o contato não conta; `prende`: apego à direção que o osso já tinha; `quieto`: daí em diante não se
        mexe mais em relação ao osso-pai.
        Não há mola: a peça nunca ganha energia. Devolve a maior altura da ponta sobre a horizontal (graus) e o pior contato que sobrou (mm)."""
        m0, T = self.m, len(M[osso])
        cab, ate = m0.cab[osso], T if ate is None else ate
        v0 = m0.verts(peca)
        v0 = v0[m0.W[v0, m0.ossos.index(osso)] > .5]
        d = np.linalg.norm(m0.V[v0] - cab, axis=1)
        e = nrm(m0.V[v0][d > np.quantile(d, .8)].mean(0) - cab)
        k = np.arange(480) + .5                                               # direções bem espalhadas na esfera
        f, z = np.pi * (1 + 5 ** .5) * k, 1 - 2 * k / 480
        G = np.c_[np.cos(f) * np.sqrt(1 - z * z), np.sin(f) * np.sqrt(1 - z * z), z]
        G = G[G[:, 2] < .75]
        fr = np.arange(de - 1, ate)
        piv = apl(M[osso], cab)[:, 0]
        d0 = nrm(vez(M[osso][:, :3, :3], np.broadcast_to(e, (T, 3))))
        base = M[osso][:, :3, :3].copy()

        def rot(R, a, b):                                                     # menor giro que leva a até b, por cima de R
            return de_quat(np.concatenate([1 + (a * b).sum(-1, keepdims=True), np.cross(a, b)], -1) + 1e-12) @ R
        dados = []
        for m in (self.m, self.leve):
            v = m.verts(peca)
            v = v[(m.W[v, m.ossos.index(osso)] > .5) & (np.linalg.norm(m.V[v] - cab, axis=1) > junto)]
            v = v[::max(1, len(v) // 28)]
            t = m.tris(*[p for p in corpo if p in m.peca])
            u = np.unique(t)
            mapa = np.zeros(len(m.V), int)
            mapa[u] = np.arange(len(u))
            dados.append((m.V[v] - cab, m.pele_lote({k: x[fr] for k, x in M.items()}, u), mapa[t].tolist()))

        def fundo(i, D):
            """(n,) quanto a peça entra (m) em cada direção D no quadro fr[i]."""
            t, ruim = fr[i], np.zeros(len(D))
            R = rot(np.broadcast_to(base[t], (len(D), 3, 3)), np.broadcast_to(d0[t], (len(D), 3)), D)
            for X, U, tri in dados:
                arv = BVHTree.FromPolygons(U[i].tolist(), tri)
                Q = np.einsum("nij,vj->nvi", R, X) + piv[t]
                ruim = np.maximum(ruim, (chao - Q[..., 2]).max(1))
                for n in range(len(D)):
                    for q in Q[n].tolist():
                        h = arv.find_nearest(q, alcance)
                        if h[0] is not None:
                            s = (q[0] - h[0][0]) * h[1][0] + (q[1] - h[0][1]) * h[1][1] + (q[2] - h[0][2]) * h[1][2]
                            if abs(s) > .35 * h[3] and folga - s > ruim[n]:
                                ruim[n] = folga - s
            return ruim
        F = np.array([fundo(i, G) for i in range(len(fr))])
        ang = deg(np.arccos(np.clip(G @ G.T, -1, 1)))
        pulo = lisa * (ang / passo) ** 2 + 4 * (np.maximum(ang - 2.2 * passo, 0) / passo) ** 2
        custo = 6 * peso * (1 + G[None, :, 2]) + np.minimum(F / .004, 6) ** 2 * 1.5 + prende * (deg(np.arccos(np.clip(d0[fr] @ G.T, -1, 1))) / 30) ** 2
        tot = custo[0] + 3 * (deg(np.arccos(np.clip(G @ d0[fr[0]], -1, 1))) / passo) ** 2
        volta = []
        for c in custo[1:]:
            x = tot[:, None] + pulo
            j = x.argmin(0)
            volta.append(j)
            tot = x[j, np.arange(len(G))] + c
        cam = [int(tot.argmin())]
        for j in volta[::-1]:
            cam.append(int(j[cam[-1]]))
        D = G[cam[::-1]].copy()
        entra = suave(0, 3, np.arange(len(fr)))[:, None]
        if ate < T:
            entra = entra * (1 - suave(len(fr) - 4, len(fr) - 1, np.arange(len(fr))))[:, None]
        D = nrm(d0[fr] * (1 - entra) + D * entra)
        rng = np.random.default_rng(1)
        for volta_ in range(4):                                               # alisa e afina fora da grade: desce o que puder e sai do que ainda toca
            S = nrm(gauss(D, 1.1))
            for i in range(len(fr)):
                if entra[i, 0] < .99:
                    D[i] = nrm(d0[fr[i]] * (1 - entra[i]) + S[i] * entra[i])
                    continue
                C_ = nrm(np.concatenate([S[i][None], S[i] + rng.normal(0, .07 / (1 + volta_), (22, 3))]))
                viz = nrm(D[max(i - 1, 0)] + S[min(i + 1, len(fr) - 1)])
                q = 6 * peso * (1 + C_[:, 2]) + np.minimum(fundo(i, C_) / .003, 9) ** 2 * 1.5 + 6 * lisa * (deg(np.arccos(np.clip(C_ @ viz, -1, 1))) / passo) ** 2
                D[i] = C_[q.argmin()]
        D = nrm(gauss(D, .6))
        if quieto:
            Rp, w = M[self.m.pai[osso]][fr][:, :3, :3], suave(quieto - 6, quieto, fr + 1)[:, None]
            i = int(np.argmax(fr >= quieto - 1))
            D = nrm(D * (1 - w) + w * vez(Rp, np.broadcast_to(Rp[i].T @ D[i], D.shape)))
        D[entra[:, 0] <= 0] = d0[fr][entra[:, 0] <= 0]
        R = rot(base[fr], d0[fr], D)
        M[osso][fr] = afim(R, piv[fr] - vez(R, np.broadcast_to(cab, (len(fr), 3))))
        sobra = max(float(fundo(i, D[i][None])[0]) - folga for i in range(len(fr)))
        return round(float(deg(np.arcsin(D[:, 2])).max()), 0), round(max(sobra, 0) * 1000, 1)

    # ---- receitas prontas -----------------------------------------------------------
    def idle(self):
        if not hasattr(self, "b_idle"):
            C = self.f.acoes["idle-loop"](self)
            for k in C:
                C[k][-1] = C[k][0]
            self.C["idle-loop"] = C
            self.b_idle = {l: np.tile(self.ref[l], (C.T, 1)) for l in LADOS}
            self.b_idle = self.bracos(C, ciclo=True, solto=np.array([12., 6, 14]))
            M, rel = self.montar(C, self.b_idle)
            self.p_idle = self.panos(M, True, self.f.brisa(C.T))
            if hasattr(self.f, "acerto_idle"):
                self.f.acerto_idle(self, M)
            self.M_idle, self.r_idle = M, rel
        return self.M_idle, self.r_idle

    def ciclo(self, C, vento=None, tetos=None, pisos=None, estica_livre=False, saia=None, **kw):
        for k in C:
            C[k][-1] = C[k][0]
        self.idle()
        b = self.alcancar(C, self.bracos(C, ciclo=True, **kw), ciclo=True, so_no_cabo=not estica_livre)
        M, rel = self.montar(C, b)
        self.panos(M, True, vento, grupos=self._com_tetos(tetos, pisos))
        if saia is not None and "SEM_PANO" not in os.environ:
            self.saia_solta(M, ciclo=True, **saia)
        return M, rel

    def _com_tetos(self, tetos, pisos=None):
        gs = self.f.grupos()
        for p in [p for g in gs for p in g.paineis]:
            p.teto, p.piso = (tetos or {}).get(p.osso, p.teto), (pisos or {}).get(p.osso, p.piso)
        return gs

    def no_pano(self, C, ponto, vento=None, grupos=None, saia=None):
        """(T, 3): por onde passa, num ciclo, o ponto do pano que no descanso está em `ponto`. Para a mão que segura o pano."""
        M, _, _ = self.corpo(C)
        for n in self.m.ossos:
            if n not in M:
                M[n] = M[self.m.pai[n]]
        self.panos(M, True, vento, grupos=grupos)
        if saia is not None:
            self.saia_solta(M, ciclo=True, **saia)
        i = np.argsort(np.linalg.norm(self.m.V - ponto, axis=1))[:6]
        return gauss(self.m.pele_lote(M, i).mean(1), .6, True)

    def do_mundo(self, C, l, pos=None, ded=None, pal=None):
        """Escreve a mão livre `l` em posição e direções do mundo, qualquer que seja o canal `segue`."""
        M, _, _ = self.corpo(C)
        D, w, k = M[P + "Spine2"] @ np.linalg.inv(self.K.peito0), C["segue"], l[0]
        assert np.allclose(w, w[0]) and w[0, 0] in (0., 1.), "segue tem de ser 0 ou 1"
        iD = np.linalg.inv(D) if w[0, 0] == 1 else np.broadcast_to(np.eye(4), D.shape)
        if pos is not None:
            C["mao" + k] = vez(iD[:, :3, :3], np.broadcast_to(np.asarray(pos, float), (C.T, 3))) + iD[:, :3, 3]
        for n, v in (("ded", ded), ("pal", pal)):
            if v is not None:
                C[n + k] = vez(iD[:, :3, :3], np.broadcast_to(np.asarray(v, float), (C.T, 3)))

    def acao(self, C, entra=6, sai=12, sai_panos=8, entra_panos=5, manual=None, chao_pano=12, tetos=None, pisos=None, quieto=0, saia=None, **kw):
        """Costura com o idle-loop, resolve braços e panos. `sai` < 0: a ação não volta (morte)."""
        self.idle()
        costura(C, self.C["idle-loop"], entra, max(sai, 0))
        b = self.alcancar(C, self.bracos(C, sai=sai, **kw), sai, **{k: v for k, v in kw.items() if k not in ("liso", "ref", "solta")})
        if quieto:                                                               # corpo já no chão: o braço para de procurar posição
            for l in LADOS:
                p = b[l].copy()
                p[quieto - 1:] = p[quieto - 1]
                b[l] = np.where(np.arange(C.T)[:, None] < quieto - 5, b[l], gauss(p, 1.0))
        M, rel = self.montar(C, b)
        if sai < 0:                                                              # mão solta que entraria no chão sobe até a pele tocar
            for volta in range(2):
                for n in self.m.ossos:
                    if n not in M:
                        M[n] = M[self.m.pai[n]]
                for l in LADOS:
                    z = self.mais_baixo(M, self.f.medir["mao"][l])
                    C["mao" + l[0]] = C["mao" + l[0]] + np.c_[np.zeros((C.T, 2)), envelope(np.maximum(.0005 - z, 0) * (C["livre" + l[0]][:, 0] > 0), 1, .8)]
                M, rel = self.montar(C, b)
        self.panos(M, False, None, self.p_idle, -1 if sai < 0 else sai_panos, entra_panos, manual=manual, grupos=self._com_tetos(tetos, pisos))
        if sai < 0 and "SEM_PANO" not in os.environ:
            self.panos_no_chao(M, chao_pano, pula=self.f.saia["cima"] + self.f.saia["baixo"] if saia else ())
        if saia and "SEM_PANO" not in os.environ:
            self.saia_solta(M, idle=self.M_idle, sai=max(sai, 0), **saia)
        return M, rel


def passada(C, k, fase, vel, apoio, y0, x0, alto, toca, sai, chuta, fora=0.0, abre=0.0, pico=.85, rola=.10):
    """Um pé do ciclo, no lugar: no apoio recua a `vel` (m/s) exata; no ar volta com a velocidade casada nas pontas.
    `apoio` = parte do ciclo no chão; `toca`/`sai`/`chuta` = inclinação do pé (graus); `abre` = arco para fora no ar (m)."""
    n, s = C.T - 1, 1 if k == "L" else -1
    f = (np.arange(C.T) / n + fase) % 1.0
    D, va = vel * apoio * n / FPS, vel * (1 - apoio) * n / FPS
    u = np.clip((f - apoio) / (1 - apoio), 0, 1)
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    ar = h00 * D / 2 + h10 * va - h01 * D / 2 + h11 * va
    y = y0 + np.where(f < apoio, -D / 2 + vel * f * n / FPS, ar)
    C.ciclos.add("Left" if k == "L" else "Right")
    C["anda"] = np.full((C.T, 1), float(vel))
    C["pe" + k] = np.c_[x0 + s * abre * np.sin(np.pi * u) ** 2 * (f >= apoio), y]
    C["alt" + k] = (alto * np.sin(np.pi * u ** pico) ** 1.6 * (f >= apoio))[:, None]
    C["gir" + k] = np.full((C.T, 1), float(fora))
    c = AB.Curva([(a, [float(b)]) for a, b in ((0, toca), (rola * apoio + .02, 0), (.55 * apoio, 0), (apoio, sai), (apoio + .28 * (1 - apoio), chuta), (apoio + .78 * (1 - apoio), toca * 1.15), (1, toca))])
    C["inc" + k] = np.array([c(x)[0] for x in f])[:, None]


class Ficha(SimpleNamespace):
    """O que cada personagem declara:
    slug, X (modelo.py), PZ (pose.py), raio (m) do cabo, minimo (dobra mínima dos dedos), pega(s_mm) -> ponto do cabo;
    parado (canais), acoes {nome: f(cena)} (idle devolve os canais; as outras, (M, relatório)), grupos() -> [Grupo], brisa(T);
    obst {osso: peças} que os braços evitam, r_ante e r_mao (m), op {lado: limites do braço}, prona;
    vel {ação: m/s}, pares da régua (`medir`), eventos.
    Opcionais: casca_teto (m), maior recuo do avesso; casca_fora, ossos cujo avesso nunca recua (ferramenta rígida); acerto_idle(cena, M), último acerto dos panos do idle-loop (não mexe no primeiro nem no último quadro, de onde saem as outras
    ações); acerto_malha(ob, versao), vértices que a cópia de trabalho muda antes da tabela do avesso.
    Quem tem ferramenta também na outra mão declara `props` (ossos `sec_*` que não são pano), `montado(cena, M, C)` (escreve esses ossos
    depois dos braços) e `base_extra(c)` (dados que só a pose do Modelador dá, guardados em base.npz).
    Quem não segura ferramenta nenhuma e quer outro cálculo do corpo declara `cena` (uma `Cena` própria) e `resumo(nome, cena, M, rel)`."""


# ==========================================================================
# 7. Base de trabalho: malha igual à do .glb, palmas, dedos e pose parada
# ==========================================================================
def pesos_de(ob, fx, pecas, fontes, perto=.03, longe=.06, onde=None, so_por_baixo=False):
    """Para usar em `acerto_malha`: roupa sobre roupa anda junto. Cada vértice de `pecas` recebe os pesos do ponto mais próximo das `fontes`, no descanso:
    inteiros até `perto` (m), nada além de `longe`. `onde(co)` -> 0 a 1 limita a região; `so_por_baixo`: só vale para quem está do lado de dentro da fonte.
    Não mexe em vértice, UV nem faces; no máximo 4 ossos por vértice. Devolve quantos vértices mudaram."""
    me = ob.data
    F = lambda p: [tuple(me.polygons[i].vertices) for i in range(*map(int, fx[p]))] if p in fx else []  # noqa: E731
    tris = [(f[0], f[i], f[i + 1]) for p in fontes for f in F(p) for i in range(1, len(f) - 1)]
    arv = BVHTree.FromPolygons([v.co for v in me.vertices], tris)
    W = np.zeros((len(me.vertices), len(ob.vertex_groups)))
    for v in me.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    N, n = W.copy(), 0
    for i in sorted({i for p in pecas for f in F(p) for i in f}):
        co = me.vertices[i].co
        q, nor, t, d = arv.find_nearest(co)
        k = 1 - float(suave(perto, longe, d))
        if so_por_baixo and (co - q).dot(nor) > .25 * d + .001:
            k = 0
        if onde is not None:
            k *= float(onde(co))
        if k < .01:
            continue
        a, b, c = (np.array(me.vertices[j].co) for j in tris[t])
        x = np.linalg.lstsq(np.c_[a, b, c], np.array(q), rcond=None)[0].clip(0, 1) if abs(np.linalg.det(np.c_[a, b, c])) > 1e-9 else np.ones(3) / 3
        w = W[i] * (1 - k) + k * (x / x.sum()) @ W[list(tris[t])]
        w[np.argsort(w)[:-4]] = 0
        w[w < .004] = 0
        N[i], n = w / w.sum(), n + 1
    for i in np.flatnonzero(np.abs(N - W).max(1) > 1e-6):
        for g in np.flatnonzero((N[i] > 0) | (W[i] > 0)):
            if N[i, g] > 0:
                ob.vertex_groups[int(g)].add([int(i)], float(N[i, g]), "REPLACE")
            else:
                ob.vertex_groups[int(g)].remove([int(i)])
    return n


def alisa_pesos(ob, fx, pecas, raio=.03, voltas=1, onde=None):
    """Para usar depois de `pesos_de`: cada vértice de `pecas` recebe a média dos pesos dos vizinhos das mesmas peças até uns 2 `raio` (gaussiana, no descanso).
    Tira o rasgo onde o ponto mais próximo pula do tronco para a manga. `onde(co)` -> 0 a 1 limita a região. Devolve quantos vértices passaram por ela."""
    me = ob.data
    idx = np.array(sorted({v for p in pecas if p in fx for i in range(*map(int, fx[p])) for v in me.polygons[i].vertices}))
    X = np.array([me.vertices[int(i)].co for i in idx])
    W = np.zeros((len(idx), len(ob.vertex_groups)))
    for k, i in enumerate(idx):
        for g in me.vertices[int(i)].groups:
            W[k, g.group] = g.weight
    D = ((X[:, None] - X[None]) ** 2).sum(-1)
    G = np.exp(-D / (2 * raio ** 2)) * (D < (2.5 * raio) ** 2)
    f = np.ones(len(idx)) if onde is None else np.array([float(onde(c)) for c in X])
    N = W.copy()
    for _ in range(voltas):
        N = N * (1 - f[:, None]) + f[:, None] * (G @ N) / G.sum(1, keepdims=True)
    for k, i in enumerate(idx):
        if f[k] < .01:
            continue
        w = N[k].copy()
        w[np.argsort(w)[:-4]] = 0
        w[w < .004] = 0
        w /= w.sum()
        for g in np.flatnonzero((w > 0) | (W[k] > 0)):
            if w[g] > 0:
                ob.vertex_groups[int(g)].add([int(i)], float(w[g]), "REPLACE")
            else:
                ob.vertex_groups[int(g)].remove([int(i)])
    return int((f >= .01).sum())


def guardar_antes(ob, arq):
    """Vértices e pesos da malha como estão agora, com os nomes dos ossos."""
    W = np.zeros((len(ob.data.vertices), len(ob.vertex_groups)))
    for v in ob.data.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    np.savez_compressed(arq, V=np.array([v.co for v in ob.data.vertices], float), W=W, ossos=np.array([g.name for g in ob.vertex_groups]))


def malha_de_antes(m, trab):
    """Com `guarda_antes=True` na ficha, as ações se resolvem contra a malha de antes do `acerto_depois`: acertar a roupa não muda os braços já aprovados, que desviam dela.
    A malha final continua guardada, para `com_a_malha_final`."""
    z = np.load(pathlib.Path(trab) / f"{m.versao}_antes.npz")
    W = np.zeros_like(m.W)
    for k, n in enumerate(z["ossos"]):
        W[:, m.ossos.index(str(n))] = z["W"][:, k]
    m.final = (m.V, m.W)
    m.V, m.W = z["V"], W / W.sum(1, keepdims=True)


@contextlib.contextmanager
def com_a_malha_final(c):
    """Para quem encosta mão em roupa (`pouso.braco`) numa ficha com `guarda_antes`: dentro do `with`, `c.m` e `c.leve` são a malha entregue."""
    antes = [(m, m.V, m.W) for m in (c.m, c.leve)]
    for m, _, _ in antes:
        m.V, m.W = getattr(m, "final", (m.V, m.W))
    try:
        yield
    finally:
        for m, V, W in antes:
            m.V, m.W = V, W


def preparar(ficha, trab, versao):
    """Refaz a malha do modelo.py sem exportar e guarda .blend, faces por peça e, na cheia, mãos e parada."""
    from . import pose as PO
    trab = pathlib.Path(trab)
    trab.mkdir(parents=True, exist_ok=True)
    X, PZ = ficha.X, ficha.PZ
    c = X.cena()
    c, ob, J, p, _, inf = X.gerar(versao, False, c)
    np.savez(trab / f"{versao}_info.npz", pecas=np.array(list(inf["fx"])), fx=np.array(list(inf["fx"].values())))
    if versao == "cheia":
        ps, _ = PZ.POSES["parada"](c)
        d = {"M_" + o: ps.delta(o) for o in ps.n}
        psi = np.arange(-25, 26, 5)
        for l, s in LADOS.items():
            d["palma_" + l] = c.palma[l]
            tab = []
            for g in psi:
                q = PO.Pose(c)
                e = np.array([s * math.sin(math.radians(g)), -math.cos(math.radians(g)), 0])
                r = PO.fechar(q, l, c.palma[l] - e * .1, c.palma[l] + e * .1, ficha.raio, minimo=ficha.minimo)
                tab.append([x for n in Corpo.NOMES for x in r[n][:3]] + r["Thumb"][:3])
            d["dedos_" + l] = np.array(tab, float)
        if hasattr(ficha, "base_extra"):
            d |= ficha.base_extra(c)
        np.savez(trab / "base.npz", psi=psi, **d)
    if hasattr(ficha, "acerto_malha"):
        ficha.acerto_malha(ob, versao, inf["fx"])
    n = casca.aplicar(ob, versao, ficha.arquivo.parent / casca.ARQUIVO)
    if n:
        print(f"[{ficha.slug}] casca {versao}: {n} vértices do avesso recuados")
    if getattr(ficha, "guarda_antes", False):                                    # opcional: a malha de antes do `acerto_depois`, para `malha_de_antes`
        guardar_antes(ob, trab / f"{versao}_antes.npz")
    if hasattr(ficha, "acerto_depois"):                                          # igual ao acerto_malha, mas depois da tabela do avesso
        ficha.acerto_depois(ob, versao, inf["fx"])
    for i in bpy.data.images:
        if not i.packed_file and i.has_data:
            i.pack()
    arm = c.arm
    arm.name, arm.data.name = ficha.slug, ficha.slug + "_esqueleto"
    for o in [o for o in bpy.data.objects if o not in (ob, arm)]:
        o.parent = None
        bpy.data.objects.remove(o, do_unlink=True)
    ob.name = ficha.slug
    for b in arm.pose.bones:
        b.matrix_basis.identity()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(trab / f"{versao}.blend"), compress=True)
    print(f"[{ficha.slug}] base {versao}: {len(J.V)} vértices")


def gravar(trab, nome, M, C=None):
    np.savez(pathlib.Path(trab) / f"{nome}.npz", **M)


def ler(trab, nome):
    z = np.load(pathlib.Path(trab) / f"{nome}.npz")
    return {k: z[k] for k in z.files}


def resumo(nome, cena, M, rel):
    print(f"[{nome}] {len(M[P + 'Hips'])} quadros; panos {cena.rel_panos}")
    if nome == "death":
        V, sh = cena.m.pele(M, len(M[P + "Hips"]) - 1), {l: apl(M[P + l + "Shoulder"], cena.m.cab[P + l + "Arm"])[-1, 0].round(2).tolist() for l in LADOS}
        print("   deitado: de", V.min(0).round(3).tolist(), "a", V.max(0).round(3).tolist(), "ombros", sh)
    for l in LADOS:
        r = rel[l]
        f = lambda k: f"{r[k].min():.0f}@{int(r[k].argmin()) + 1}..{r[k].max():.0f}@{int(r[k].argmax()) + 1}"  # noqa: E731,B023
        print(f"   {l:5s} erro {r['erro'].max():.1f} mm  torção {f('torce')}  dobra {f('dobra')}  lado {f('lat')}  frente {f('fr')}  cotovelo {f('cot')}  sobra {f('sobra')}"
              f"  joelho {f('joelho')}  perna {r['perna'].max():.3f}  falta pé {r['falta_pe'].max():.1f} mm")
        q = np.nonzero((abs(r["torce"]) > 82) | (r["dobra"] > 62) | (r["erro"] > 2))[0]
        if len(q):
            print("      punho: " + " ".join(f"{i + 1}:{r['torce'][i]:.0f}/{r['dobra'][i]:.0f}" + (f"/e{r['erro'][i]:.0f}" if r["erro"][i] > 2 else "") for i in q))
        q = np.nonzero(r["sobra"] < 4)[0]
        if len(q):
            print("      braço no limite: " + " ".join(f"{i + 1}:{r['sobra'][i]:.0f}" for i in q))


# ==========================================================================
# 8. Régua: tudo em mm, em todos os quadros
# ==========================================================================
RAIOS = [Vector(x).normalized() for x in ((.12, .29, .95), (-.31, .2, -.93), (.9, .11, .42), (-.85, -.37, .37), (.21, -.94, .27))]


def cruza(V, Fa, Fb):
    """Quantos pares de triângulos se cortam."""
    return len(BVHTree.FromPolygons(V.tolist(), Fa.tolist()).overlap(BVHTree.FromPolygons(V.tolist(), Fb.tolist())))


def entra(V, idx, Fb, perto=.05, n_ok=.5):
    """O quanto os pontos `idx` passam para dentro da superfície Fb (mm, 0 se nada), e a menor distância por fora."""
    arv = BVHTree.FromPolygons(V.tolist(), Fb.tolist())
    f, d = 0.0, 99.0
    onde = None
    for i in idx:
        p = Vector(V[i])
        h = arv.find_nearest(p, perto)
        if h[0] is None:
            continue
        x = (p - h[0]).dot(h[1])
        if x < 0 and abs(x) >= n_ok * h[3]:
            if -x > f:
                f, onde = -x, int(i)
        else:
            d = min(d, h[3])
    return f * 1000, d * 1000, onde


def cobre(m, M, t, dentro, fora, zmax=9.0):
    """Quanto a perna passa para fora do pano (mm): do pano, um raio pela normal dele; se o primeiro encontro é com a face
    de dentro da perna, o ponto está dentro dela e a distância à pele mais próxima é o atravessamento.
    `zmax`: altura no descanso acima da qual o pano está escondido por outra peça."""
    V = m.pele(M, t)
    pior = 0.0
    f = m.tris(*fora)
    f = f[m.V[f][:, :, 2].max(1) < zmax]
    n = np.cross(V[f[:, 1]] - V[f[:, 0]], V[f[:, 2]] - V[f[:, 0]])
    nv = np.zeros_like(V)
    for k in range(3):
        np.add.at(nv, f[:, k], n)
    u = np.unique(f)
    pts, nor = np.vstack([V[u], V[f].mean(1)]), nrm(np.vstack([nv[u], n]) + 1e-12)
    for peca in dentro:
        arv = BVHTree.FromPolygons(V.tolist(), m.tris(peca).tolist())
        for q, d in zip(pts, nor):
            h = arv.ray_cast(Vector(q), Vector(d), .15)
            if h[0] is not None and h[1].dot(Vector(d)) > 0:
                d = arv.find_nearest(Vector(q))[3]
                pior = max(pior, d if d < .056 or not peca.startswith("meia") else 0)                           # mais que o raio da perna: raio que entrou pela boca da meia
    return pior * 1000


def patinar(m, M, vel, pecas, de=0, ate=None):
    """Maior deslize do pé no chão por quadro e a soma do pior apoio (mm), contra um piso que recua a `vel`."""
    T, pior, soma = len(M[P + "Hips"]), 0.0, 0.0
    for l in LADOS:
        V = m.pele_lote(M, m.verts(*pecas[l]))
        chao, ac = V[..., 2] < .0015, 0.0
        for t in range(de, (ate or T) - 1):
            c = chao[t] & chao[t + 1]
            if not c.any():
                ac = 0.0
                continue
            d = V[t + 1][c][:, :2] - V[t][c][:, :2] - (0, vel / FPS)
            k = np.linalg.norm(d, axis=1).min() * 1000
            ac += k
            pior, soma = max(pior, k), max(soma, ac)
    return round(pior, 2), round(soma, 2)


def desliza(m, M, pecas, ossos, q0, q1, chao=.012):
    """Quanto (mm) o que está no chão se afasta de onde pousou entre os quadros q0 e q1: o melhor dos pontos que tocam o tempo todo."""
    v = m.verts(*[p for p in pecas if p in m.peca])
    v = v[m.W[v][:, [m.ossos.index(P + o) for o in ossos]].sum(1) > .5]
    V = m.pele_lote({k: x[q0 - 1:q1] for k, x in M.items()}, v)
    c = (V[..., 2] < V[..., 2].min(1, keepdims=True) + chao).mean(0)
    V = V[:, c >= min(.8, c.max())]
    return round(float(np.linalg.norm(V[..., :2] - V[:1, :, :2], axis=2).max(0).min() * 1000), 1)


def diferenca(m, A, a, B, b):
    d = g = 0.0
    for o in m.ossos:
        X, Y, c = A[o][a], B[o][b], m.cab[o]
        d = max(d, np.linalg.norm((X[:3, :3] - Y[:3, :3]) @ c + X[:3, 3] - Y[:3, 3]) * 1000)
        g = max(g, float(deg(np.arccos(np.clip((np.trace(X[:3, :3].T @ Y[:3, :3]) - 1) / 2, -1, 1)))))
    return round(d, 3), round(g, 3)


def emenda(m, M, idle, nome):
    """(mm, graus): pose no começo e no fim contra o idle-loop (ou a volta do próprio ciclo) e o passo do último quadro."""
    T = len(M[P + "Hips"])
    if nome in LOOPS:
        def passo(a, b):
            return max(np.linalg.norm((M[o][b] - M[o][a])[:3, :3] @ m.cab[o] + (M[o][b] - M[o][a])[:3, 3]) * 1000 for o in m.ossos)
        return dict(fim=diferenca(m, M, T - 1, M, 0), passo_na_emenda=round(passo(T - 2, T - 1), 2), passo_seguinte=round(passo(0, 1), 2))
    r = dict(comeco=diferenca(m, M, 0, idle, 0))
    if nome != "death":
        r |= dict(fim=diferenca(m, M, T - 1, idle, 0), penultimo=diferenca(m, M, T - 2, idle, len(idle[P + "Hips"]) - 2))
    return r


def medir_uma(ficha, trab, versao, nome):
    m, M, I = Modelo(trab, versao), ler(trab, nome), ler(trab, "idle-loop")
    T, md = len(M[P + "Hips"]), ficha.medir
    tem = lambda ps: [p for p in ps if p in m.peca]  # noqa: E731
    arma = m.tris(*md["arma"])
    va = np.unique(arma)
    r = {k: np.zeros(T) for k in ("chao_corpo", "chao_pano", "chao_arma", "arma_corta")}
    pano = m.verts(*tem(md["pano"]))
    corpo = np.setdiff1d(np.arange(len(m.V)), np.r_[va, pano])
    maos = {l: m.verts(*tem(md["mao"][l])) for l in LADOS}
    dono = m.W.argmax(1)
    maos = {l: v[[("Hand" in m.ossos[dono[i]]) for i in v]] for l, v in maos.items()}
    livre = np.load(pathlib.Path(trab) / f"{nome}_livre.npz")
    for k in md["pares"]:
        r[k] = np.zeros(T)
    for k in md["cobre"]:
        r[k] = np.zeros(T)
    r |= {"mao_L": np.zeros(T), "mao_R": np.zeros(T)}
    fora_mao = m.tris(*tem(md["corpo_todo"]))
    nm = np.array(["Hand" in m.ossos[i] for i in dono])
    fora_mao = fora_mao[~nm[fora_mao].any(1)]
    for t in range(T):
        V = m.pele(M, t)
        r["chao_corpo"][t], r["chao_pano"][t], r["chao_arma"][t] = -V[corpo, 2].min() * 1000, -V[pano, 2].min() * 1000, -V[va, 2].min() * 1000
        r["arma_corta"][t] = cruza(V, arma, fora_mao)
        ar = BVHTree.FromPolygons(V.tolist(), arma.tolist())
        for l in LADOS:
            r["mao_" + l[0]][t] = 0 if livre[l][t] > 0 else min(ar.find_nearest(p)[3] for p in V[maos[l]].tolist()) * 1000
        for k, (a, b) in md["pares"].items():
            r[k][t] = entra(V, m.verts(*tem(a)), m.tris(*tem(b)))[0]
        for k, (a, b, *z) in md["cobre"].items():
            r[k][t] = cobre(m, M, t, tem(a), tem(b), *z)
    out = dict(versao=versao, acao=nome, quadros=T, emenda=emenda(m, M, I, nome), pior={k: (round(float(v.max()), 1), int(v.argmax()) + 1, int((v > 3).sum())) for k, v in r.items()})
    if nome != "death":
        out["patina"] = patinar(m, M, ficha.vel.get(nome, 0.0), md["sola"])
    else:
        out["apoios"] = {n: (desliza(m, M, *x), x[2], x[3]) for n, x in md.get("apoios", {}).items()}
    out["bracos"] = bracos.conferir(m, M)                                       # articulação fora do alcance humano: (lado, medida, quadros, pior, quadro)
    k = casca.Casca(m)                                                          # o avesso não pode furar a face de fora
    d = k.distancia(M)
    out["casca"] = dict(menor_mm=round(float(d.min()), 1), quadro=int(d.min(1).argmin()) + 1, a_vista={p: [float(z) for z in x] for p, x in k.a_vista(M).items()})
    np.savez(pathlib.Path(trab) / f"regua_{nome}_{versao}.npz", **r)
    return out


def medir(ficha, trab, nomes=None):
    trab = pathlib.Path(trab)
    ps = [(v, n) for n in nomes or ordem(ficha) for v in VERSOES]
    _paralelo(ficha, [("_medir", trab, v, n) for v, n in ps])
    tudo = [json.loads((trab / f"medida_{n}_{v}.json").read_text()) for v, n in ps]
    for t in tudo:
        print(f"== {t['acao']} ({t['versao']}) {t['quadros']} q; patina {t.get('patina') or t.get('apoios')}; emenda {t['emenda']}")
        print("   " + "; ".join(f"{k} {v[0]}@{v[1]}" + (f" ({v[2]}q>3)" if v[2] else "") for k, v in t["pior"].items()))
        k = t["casca"]
        print(f"   casca: menor distância entre as faces {k['menor_mm']} mm @{k['quadro']}; avesso à vista: " + ("; ".join(f"{p} {x[0]} cm² @{x[1]:.0f} ({x[2]} mm)" for p, x in k["a_vista"].items()) or "nada"))
    return tudo


# ==========================================================================
# 9. Processos, exportação e imagens
# ==========================================================================
def _paralelo(ficha, cmds, n=2):
    fila, vivos, falhou = list(cmds), [], []
    while fila or vivos:
        while fila and len(vivos) < n:
            c = fila.pop(0)
            vivos.append((c, subprocess.Popen([sys.executable, str(ficha.arquivo), *map(str, c)])))
        vivos[0][1].wait()
        for x in [x for x in vivos if x[1].poll() is not None]:
            if x[1].returncode:
                falhou.append(x[0])
            vivos.remove(x)
    if falhou:
        raise SystemExit(f"falhou: {falhou}")


def acoes_no_esqueleto(ficha, m, trab):
    """As sete ações como chaves no esqueleto, uma faixa NLA por ação; descanso em T-pose."""
    arm, acoes = m.arm, []
    bpy.context.view_layer.objects.active = arm
    for o in bpy.data.objects:
        o.select_set(o == arm)
    bpy.ops.object.mode_set(mode="EDIT")
    for b in arm.data.edit_bones:
        b.use_connect = False                                                            # osso ligado ignora translação
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.rotation_mode = "XYZ"
        pb.matrix_basis = Matrix()
    for n in ordem(ficha):
        B = m.basis(ler(trab, n))
        lista = []
        for t in range(len(B[P + "Hips"])):
            d = {}
            for o in m.ossos:
                X = Matrix(B[o][t].tolist())
                if X.translation.length < 2e-5:
                    X.translation = (0, 0, 0)
                d[o] = X
            lista.append(d)
        acoes.append(AB.gravar_acao(arm, n, lista, n in LOOPS))
        _grava_escala(arm, acoes[-1], lista)
    s = bpy.context.scene
    s.render.fps, s.render.fps_base = FPS, 1.0
    s.frame_start, s.frame_end = 1, max(int(a.frame_range[1]) for a in acoes)
    AB.preparar_nla(arm, acoes)
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix()
    s.frame_set(1)
    bpy.context.view_layer.update()
    return acoes


def _grava_escala(arm, act, lista):
    """Completa `gravar_acao`, que não grava escala nem posição parada: todo `sec_*` leva giro, posição e escala em toda ação,
    mesmo sem mudar (primeira e última chave). Sem isso, ao trocar de ação o pano fica com a deformação da anterior."""
    from bpy_extras import anim_utils
    cb, n = anim_utils.action_ensure_channelbag_for_slot(act, act.slots[0]), len(lista)
    for o in lista[0]:
        S, L = np.array([d[o].to_scale() for d in lista]), np.array([d[o].translation for d in lista])
        for prop, v, neutro, folga in (("scale", S, 1, 1e-4), ("location", L, 0, 1e-6)):
            dp, parado = f'pose.bones["{o}"].{prop}', np.abs(v - neutro).max() < folga
            if cb.fcurves.find(dp, index=0) or (parado and not o.startswith("sec_")):
                continue
            q = np.array([1, n]) if parado else np.arange(1, n + 1)
            for i in range(3):
                fc = cb.fcurves.new(dp, index=i, group_name=o)
                fc.keyframe_points.add(len(q))
                fc.keyframe_points.foreach_set("co", np.c_[q, np.full(len(q), float(neutro)) if parado else v[:, i]].ravel())
                for k in fc.keyframe_points:
                    k.interpolation, k.handle_left_type, k.handle_right_type = "BEZIER", "AUTO_CLAMPED", "AUTO_CLAMPED"
                fc.update()


def _limpo(arq):
    dados = arq.read_bytes()
    sujo = [x.decode() for x in (b"/home/", b"/tmp/", b"/root/", b"/usr/") if x in dados]
    assert not sujo, f"{arq.name}: caminho de máquina {sujo}"
    print(f"  {arq.name}: {len(dados) / 1024:.0f} KB")


def _sem_escala(glb):
    """O exportador escreve um canal de escala por osso, sempre 1: tira os do corpo (o binário fica como está). Os dos `sec_*`
    ficam sempre, mesmo parados, e as ações saem todas com o mesmo conjunto de canais: assim nenhuma herda o pano da outra."""
    import struct
    d = glb.read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    g, resto = json.loads(d[20:20 + n]), d[20 + n:]
    for a in g["animations"]:
        fica, novos = [], []
        for c in a["channels"]:
            sm = a["samplers"][c["sampler"]]
            if c["target"]["path"] == "scale" and not g["nodes"][c["target"]["node"]]["name"].startswith("sec_"):
                ac = g["accessors"][sm["output"]]
                v = np.frombuffer(d, "<f4", ac["count"] * 3, 28 + n + g["bufferViews"][ac["bufferView"]].get("byteOffset", 0) + ac.get("byteOffset", 0))
                if np.abs(v - 1).max() < 1e-4:
                    continue
            c["sampler"] = len(novos)
            novos.append(sm)
            fica.append(c)
        a["channels"], a["samplers"] = fica, novos
    canais = {a["name"]: {(g["nodes"][c["target"]["node"]]["name"], c["target"]["path"]) for c in a["channels"]} for a in g["animations"]}
    todos = set().union(*canais.values()) | {(x["name"], p) for x in g["nodes"] if x.get("name", "").startswith("sec_") for p in ("rotation", "translation", "scale")}
    falta = {a: sorted(todos - c) for a, c in canais.items() if todos - c}
    assert not falta, f"{glb.name}: canais que faltam {falta}"
    j = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode()
    j += b" " * (-len(j) % 4)
    glb.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(j) + len(resto)) + struct.pack("<I4s", len(j), b"JSON") + j + resto)


def exportar(ficha, trab, mapas, destino, versao):
    """.glb e .fbx com as sete ações e o material de comum/materiais.py. `mapas`: pasta com cheia/ e leve/. Malha, UV e
    pesos saem como o modelo.py os fez. O _mixamo.fbx não é tocado: continua só com os 52 ossos, sem ações."""
    import humano as H
    from . import materiais as MT
    destino, mapas = pathlib.Path(destino).resolve(), pathlib.Path(mapas).resolve() / versao
    destino.mkdir(parents=True, exist_ok=True)
    nome = ficha.slug + ("" if versao == "cheia" else "_leve")
    m = Modelo(trab, versao)
    from .gola import TABELA, acertar_gola
    if (ficha.slug, versao) in TABELA:                                                   # fecha as frestas da primeira dupla; as outras já nascem com a gola funda
        print(f"  gola: {acertar_gola(m.ob, ficha.slug, versao)} vértices")
    acoes_no_esqueleto(ficha, m, trab)
    for i in list(bpy.data.images):
        bpy.data.images.remove(i)
    MT.ligar(m.ob, mapas, fbx=True)
    H.exportar_fbx(mapas / f"{nome}.fbx", animacoes=True)                                # ao lado das imagens: o caminho gravado some
    (mapas / f"{nome}.fbx").replace(destino / f"{nome}.fbx")
    MT.ligar(m.ob, mapas)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.export_scene.gltf(filepath=str(destino / f"{nome}.glb"), export_format="GLB", export_apply=False, export_skins=True, export_cameras=False, export_lights=False, export_yup=True, export_influence_nb=4,
                              export_image_format="AUTO", export_attributes=False, export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_step=1, export_anim_slide_to_zero=True,
                              export_optimize_animation_size=True, export_reset_pose_bones=True, export_def_bones=False)
    _sem_escala(destino / f"{nome}.glb")
    if versao == "leve" and getattr(ficha, "dedos_leve", 0):                             # opcional: graus de erro aceites ao tirar chaves de dedo
        from .enxuto import rarear_dedos
        rarear_dedos(destino / f"{nome}.glb", ficha.dedos_leve)
    for x in (".glb", ".fbx"):
        _limpo(destino / (nome + x))
    print("  ações:", AB.acoes_do_glb(destino / f"{nome}.glb"))


def _poe(m, B, t):
    for o in m.ossos:
        m.arm.pose.bones[o].rotation_mode = "QUATERNION"
        m.arm.pose.bones[o].matrix_basis = Matrix(B[o][t].tolist())
    bpy.context.view_layer.update()


def prova(ficha, trab, nome, quadros, vistas, saida, versao="cheia", px=(300, 330), am=10, larg=2.1, alvo=(0, -.15, .85), colunas=None):
    """Folha de contato para revisar: uma linha por vista (azimute, elevação). Sai do .npz, sem exportar."""
    from PIL import Image, ImageDraw
    from . import vista as VI
    m, M = Modelo(trab, versao), ler(trab, nome)
    B = m.basis(M)
    VI.uma_face(m.ob)
    VI.estudio(chao="#3A3E48", ganho=.62)
    _quadriculado()
    tmp = pathlib.Path(saida).with_suffix(".tmp.png")
    I = []
    for az, el in vistas:
        for q in quadros:
            _poe(m, B, q - 1)
            VI.foto(tmp, az, el, alvo, larg, px, am)
            x = Image.open(tmp).convert("RGB")
            ImageDraw.Draw(x).text((5, 3), f"{q}  az{az} el{el}", fill="#FFFFFF")
            I.append(x)
    n = colunas or len(quadros)
    T = Image.new("RGB", (px[0] * n, px[1] * math.ceil(len(I) / n)))
    for i, x in enumerate(I):
        T.paste(x, (px[0] * (i % n), px[1] * (i // n)))
    T.save(saida)
    tmp.unlink(missing_ok=True)


def _quadriculado():
    """Piso em quadros de 25 cm, para ver se o pé escorrega."""
    bpy.data.objects["_chao"].scale = (3, 3, 1)
    nt = bpy.data.materials["_chao"].node_tree
    ch, g, mp = (nt.nodes.new(x) for x in ("ShaderNodeTexChecker", "ShaderNodeNewGeometry", "ShaderNodeVectorMath"))
    a = nt.nodes["Principled BSDF"].inputs["Base Color"].default_value[:3]
    ch.inputs["Color1"].default_value, ch.inputs["Color2"].default_value, ch.inputs["Scale"].default_value = (*a, 1), (*[x * .68 for x in a], 1), 4
    mp.operation, mp.name, mp.inputs[1].default_value = "ADD", "desl", (.003, .003, .007)
    nt.links.new(g.outputs["Position"], mp.inputs[0])
    nt.links.new(mp.outputs[0], ch.inputs["Vector"])
    nt.links.new(ch.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])


VISTA = {"34": (35, 12), "alto": (20, 52)}


def _abrir_glb(ficha, pasta, versao="cheia"):
    """O .glb entregue, como a engine o recebe: uma face só, esqueleto sem ação escolhida, luz do estúdio e piso quadriculado."""
    from . import vista as VI
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps, s.render.fps_base = FPS, 1.0                                           # o importador converte segundos em quadros
    bpy.ops.import_scene.gltf(filepath=str(pathlib.Path(pasta) / (ficha.slug + ("" if versao == "cheia" else "_leve") + ".glb")))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in bpy.data.objects:
        if o.type == "MESH" and not any(x.type == "ARMATURE" for x in o.modifiers):
            o.hide_render = True
        elif o.type == "MESH":
            VI.uma_face(o)
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = None
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    VI.estudio(chao="#3A3E48", ganho=.62)
    _quadriculado()
    return arm


def _acao(arm, nome):
    ad = arm.animation_data
    ad.action = next(a for a in bpy.data.actions if a.name == nome or a.name.startswith(nome + "_"))
    if ad.action_slot is None and ad.action.slots:
        ad.action_slot = ad.action.slots[0]
    return ad.action


def _enquadra(ficha, nome):
    return ficha.quadro.get(nome, (2.05, (0, -.15, .84)))


def gif(ficha, pasta, tmp, nome, vista, px=340, am=12, passo=None):
    """Um .gif por ação, do .glb final, com piso; nos ciclos o piso anda na velocidade da ação."""
    from PIL import Image
    from . import vista as VI
    pasta = pathlib.Path(pasta).resolve()
    arm = _abrir_glb(ficha, pasta)
    act = _acao(arm, nome)
    f0, f1 = (int(round(x)) for x in act.frame_range)
    passo = passo or (4 if nome == "idle-loop" else 5 if nome == "yield-loop" else 3 if nome == "alert" else 2)
    qs = list(range(f0, f1 + (0 if nome in LOOPS else 1), passo))
    larg, alvo = _enquadra(ficha, nome)
    if vista == "alto":
        larg, alvo = ficha.quadro.get(nome + "_alto", (larg, (alvo[0], alvo[1] - .05, alvo[2] - .15)))      # quadro só da vista de cima, se a ação precisar
    tmp = pathlib.Path(tmp) / f"_{ficha.slug}_{nome}_{vista}.png"
    quad, s = [], bpy.context.scene
    for q in qs:
        s.frame_set(q)
        bpy.data.materials["_chao"].node_tree.nodes["desl"].inputs[1].default_value = (.003, .003 - ficha.vel.get(nome, 0) * (q - f0) / FPS, .007)
        VI.foto(tmp, *VISTA[vista], alvo, larg, (px, px), am, True)
        quad.append(Image.open(tmp).convert("RGB"))
    tmp.unlink()
    dur = [int(1000 * passo / FPS / 10) * 10 for _ in quad]                              # GIF só aceita centésimos
    if nome not in LOOPS:
        dur[-1] = 900
    a = np.concatenate([np.asarray(x).reshape(-1, 3) for x in quad[::max(len(quad) // 12, 1)]])   # paleta por k-médias, com as cores raras protegidas
    cor, n_ = np.unique(a // 3, axis=0, return_counts=True)
    cor, n_ = cor * 3.0 + 1, n_ ** .4
    k = cor[np.random.default_rng(3).choice(len(cor), 128, replace=False, p=n_ / n_.sum())]
    for _ in range(14):
        i = cKDTree(k).query(cor)[1]
        p = np.bincount(i, n_, 128)
        k = np.where(p[:, None] > 0, np.stack([np.bincount(i, n_ * cor[:, c], 128) for c in range(3)], 1) / np.maximum(p, 1e-9)[:, None], k)
    pal = Image.new("P", (1, 1))
    pal.putpalette(k.round().astype(np.uint8).tobytes())
    for i in range(1, len(quad)):                                                        # ruído do render não vira mudança
        x, y = np.asarray(quad[i]).astype(int), np.asarray(quad[i - 1]).astype(int)
        quad[i] = Image.fromarray(np.where((np.abs(x - y).max(2) < 10)[..., None], y, x).astype(np.uint8))
    im = [x.quantize(palette=pal, dither=Image.NONE) for x in quad]
    d = pasta / "animacoes"
    d.mkdir(exist_ok=True)
    arq = d / (nome + ("_alto" if vista == "alto" else "") + ".gif")
    im[0].save(arq, save_all=True, append_images=im[1:], duration=dur, loop=0, optimize=True)
    print(f"  {arq.name}: {len(im)} quadros, {arq.stat().st_size / 1024:.0f} KB")


GIFS = [(n, "34") for n in (*ORDEM, "order", "work-loop", "attack_2", "walk_back-loop", "yield", "yield-loop", "call_group", "call-loop", "call_end")] + [(n, "alto") for n in ("attack", "death", "alert", "order", "attack_2", "walk_back-loop", "yield", "yield-loop", "call_group", "call-loop", "call_end")]


def imagens(ficha, pasta, tmp, am=36):
    """rig_teste.png: oito poses das ações, na cheia e na leve, do .glb final."""
    from PIL import Image, ImageDraw
    from . import vista as VI
    pasta, tmp, fx = pathlib.Path(pasta).resolve(), pathlib.Path(tmp) / f"_{ficha.slug}_rig.png", []
    for v in VERSOES:
        arm = _abrir_glb(ficha, pasta, v)
        for n, q in ficha.poses_rig:
            act = _acao(arm, n)
            bpy.context.scene.frame_set(int(act.frame_range[0]) + q - 1)
            larg, alvo = _enquadra(ficha, n)
            VI.foto(tmp, 32, 14, alvo, larg, (400, 400), am, True)
            x = Image.open(tmp).convert("RGB")
            ImageDraw.Draw(x).text((8, 6), f"{v}: {n}, quadro {q}", fill="#FFFFFF")
            fx.append(x)
    T = Image.new("RGB", (400 * 4, 400 * math.ceil(len(fx) / 4)))
    for i, x in enumerate(fx):
        T.paste(x, (400 * (i % 4), 400 * (i // 4)))
    T.save(pasta / "rig_teste.png", optimize=True)
    tmp.unlink(missing_ok=True)
    print("  rig_teste.png")


def folha_cmd(ficha, a):
    """prova TRAB ação q1,q2,... az/el,az/el saida [versao] [larg] [px]"""
    trab, nome, qs, vs, saida = a[:5]
    v = a[5] if len(a) > 5 else "cheia"
    larg = float(a[6]) if len(a) > 6 else ficha.quadro.get(nome, (2.1, (0, -.15, .85)))[0]
    px = int(a[7]) if len(a) > 7 else 300
    alvo = tuple(float(x) for x in a[8].split(",")) if len(a) > 8 else ficha.quadro.get(nome, (2.1, (0, -.15, .85)))[1]
    prova(ficha, trab, nome, [int(q) for q in qs.split(",")], [tuple(float(y) for y in x.split("/")) for x in vs.split(",")], saida, v, (px, int(px * 1.1)), 10, larg, alvo)


def principal(ficha, a):
    if not a:
        raise SystemExit(sys.modules["__main__"].__doc__)
    cmd, a = a[0], a[1:]
    if cmd == "base":
        if len(a) == 1:
            return _paralelo(ficha, [("base", a[0], v) for v in VERSOES])
        return preparar(ficha, *a)
    if cmd == "casca":
        arq = ficha.arquivo.parent / casca.ARQUIVO
        if arq.exists():
            raise SystemExit(f"{arq} já existe, e a base já veio recuada por ela. Apague, refaça `base` e `resolver`, e rode `casca` de novo.")
        r = casca.recuar({v: (Modelo(a[0], v), [ler(a[0], n) for n in ordem(ficha)]) for v in VERSOES}, arq, teto=getattr(ficha, "casca_teto", .032), fora=getattr(ficha, "casca_fora", ()))
        print(f"[{ficha.slug}] {arq.name}: {r}\nAgora refaça `base` (é ela que aplica a tabela) e `resolver`.")
        return
    if cmd == "resolver":
        c = getattr(ficha, "cena", Cena)(ficha, a[0])
        for n in a[1:] or ordem(ficha):
            r = c.idle() if n == "idle-loop" else ficha.acoes[n](c)
            if n == "idle-loop":
                c.rel_panos = c.rel_panos if hasattr(c, "rel_panos") else {}
            gravar(a[0], n, r[0])
            livre = ficha.sem_mao(n, len(r[0][P + "Hips"]))
            np.savez(pathlib.Path(a[0]) / f"{n}_livre.npz", **livre)
            getattr(ficha, "resumo", resumo)(n, c, *r)
        return
    if cmd == "medir":
        return medir(ficha, a[0], a[1:])
    if cmd == "bracos":
        m = Modelo(a[0], "leve")
        for n in a[1:] or ordem(ficha):
            bracos.imprimir(m, ler(a[0], n), n)
        return
    if cmd == "_medir":
        r = medir_uma(ficha, *a)
        return pathlib.Path(a[0], f"medida_{a[2]}_{a[1]}.json").write_text(json.dumps(r, default=float, ensure_ascii=False))
    if cmd == "exportar":
        if len(a) == 4:
            return exportar(ficha, *a)
        return _paralelo(ficha, [("exportar", *a[:3], v) for v in VERSOES])
    if cmd == "gifs":
        return _paralelo(ficha, [("_gif", *a[:2], n, v) for n, v in GIFS if n in ordem(ficha) and (not a[2:] or n in a[2:])])
    if cmd == "_gif":
        return gif(ficha, *a)
    if cmd == "imagens":
        return imagens(ficha, *a)
    if cmd == "prova":
        return folha_cmd(ficha, a)
    raise SystemExit(f"comando desconhecido: {cmd}")
