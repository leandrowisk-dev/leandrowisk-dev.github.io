"""Animações do Lacaio do Ermo (setor Animador): 7 ações a 30 fps, iguais nas duas versões.

    python3 personagens/lacaio-do-ermo/animacao.py resolver TRAB [ação ...]     # calcula as poses (TRAB/<ação>.npz)
    python3 personagens/lacaio-do-ermo/animacao.py medir TRAB                   # folgas, patinação e emendas, em todos os quadros
    python3 personagens/lacaio-do-ermo/animacao.py exportar TRAB MAPAS DESTINO  # os 4 arquivos e o _mixamo.fbx
    python3 personagens/lacaio-do-ermo/animacao.py gifs PASTA TMP [ação ...]    # animacoes/*.gif, do .glb final
    python3 personagens/lacaio-do-ermo/animacao.py imagens PASTA TMP            # preview.png e rig_teste.png, do .glb final

MAPAS é a pasta com `mapas_cheia` e `mapas_leve` (saída de `materiais.py`). TRAB é uma pasta de trabalho fora do git com `lacaio_final.blend` e `lacaio_final_leve.blend` (saída de
`materiais.py`). Nada aqui muda malha, pesos ou textura.

Como funciona: tudo é calculado em numpy, para todos os quadros da ação de uma vez, com matrizes
"descanso -> pose" no mundo (M). Uma ação é uma tabela de poses-chave por canal (quadril, tronco, pés,
ferramenta, pegas), interpolada por Hermite sem estouro. A ferramenta é um corpo rígido; as pernas e os
braços vão até o alvo por IK; a capa sai do braço (painéis) e de molas (costas e linho).
"""
import importlib.util
import json
import math
import pathlib
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from scipy.optimize import minimize
from scipy.spatial import cKDTree

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio")]
import pose as PO  # noqa: E402
import props as PR  # noqa: E402

_sp = importlib.util.spec_from_file_location("estudio_animacao", AQUI.parents[1] / "estudio" / "animacao.py")
AB = importlib.util.module_from_spec(_sp)
_sp.loader.exec_module(AB)

P, FPS, NOME = "mixamorig:", 30, "lacaio-do-ermo"
ARQ = {"cheia": "lacaio_final.blend", "leve": "lacaio_final_leve.blend"}
LADOS = {"Left": 1, "Right": -1}
rad, deg = np.radians, np.degrees


# ==========================================================================
# Álgebra em lote (primeiro eixo = quadro)
# ==========================================================================
def nrm(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def ponto(a, b):
    return (a * b).sum(-1, keepdims=True)


def base(x, y):
    """Colunas ortonormais (x, y perto do pedido, z)."""
    x = nrm(x)
    y = nrm(y - x * ponto(y, x))
    return np.stack([x, y, np.cross(x, y)], -1)


def eixo_ang(e, g):
    """Rotação de g graus em volta do eixo e; vale para lotes."""
    e = nrm(np.asarray(e, float))
    g = rad(np.asarray(g, float))
    e = np.broadcast_to(e, g.shape + (3,))
    K = np.zeros(g.shape + (3, 3))
    K[..., 0, 1], K[..., 0, 2], K[..., 1, 2] = -e[..., 2], e[..., 1], -e[..., 0]
    K[..., 1, 0], K[..., 2, 0], K[..., 2, 1] = e[..., 2], -e[..., 1], e[..., 0]
    s, c = np.sin(g)[..., None, None], np.cos(g)[..., None, None]
    return np.eye(3) + s * K + (1 - c) * (K @ K)


def rot(r):
    """(T, 3) graus -> rotação X, depois Y, depois Z, em eixos do mundo do osso-pai."""
    r = np.asarray(r, float)
    return eixo_ang((0, 0, 1), r[..., 2]) @ eixo_ang((0, 1, 0), r[..., 1]) @ eixo_ang((1, 0, 0), r[..., 0])


def quat(R):
    """Matriz (T, 3, 3) -> quaternion (T, 4) wxyz, com sinal contínuo."""
    q = np.array([Matrix(m.tolist()).to_quaternion() for m in R])
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0:
            q[i] = -q[i]
    return q


def de_quat(q):
    q = nrm(q)
    w, x, y, z = np.moveaxis(q, -1, 0)
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x),
                     2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1).reshape(q.shape[:-1] + (3, 3))


def slerp(A, B, w):
    """Mistura de rotações em lote: w 0 -> A, 1 -> B."""
    qa, qb = quat(A), quat(B)
    s = np.sign((qa * qb).sum(-1, keepdims=True))
    s[s == 0] = 1
    qb = qb * s
    c = np.clip((qa * qb).sum(-1, keepdims=True), -1, 1)
    t = np.arccos(c)
    w = np.asarray(w, float).reshape(-1, 1)
    f = np.where(t < 1e-5, 1.0, np.sin(t))
    a = np.where(t < 1e-5, 1 - w, np.sin((1 - w) * t) / f)
    b = np.where(t < 1e-5, w, np.sin(w * t) / f)
    return de_quat(a * qa + b * qb)


def afim(R, t):
    M = np.zeros(R.shape[:-2] + (4, 4))
    M[..., :3, :3], M[..., :3, 3], M[..., 3, 3] = R, t, 1
    return M


def em_volta(R, p):
    """Rotação R em volta do ponto p."""
    return afim(R, p - (R @ np.asarray(p, float)[..., None])[..., 0])


def apl(M, p):
    """Pontos p (N,3) por M (T,4,4) -> (T,N,3)."""
    return np.einsum("tij,nj->tni", M[:, :3, :3], np.atleast_2d(p)) + M[:, None, :3, 3]


def suave(a, b, x):
    if a == b:
        return (np.asarray(x, float) >= b).astype(float)
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


def gauss(x, s, fixo=True):
    """Alisa no tempo; com `fixo`, as pontas ficam onde estão."""
    if s <= 0:
        return x
    n = min(int(3 * s) + 1, len(x) - 2)
    if n < 2:
        return x
    k = np.exp(-.5 * (np.arange(-n, n + 1) / s) ** 2)
    k /= k.sum()
    pad = np.concatenate([2 * x[:1] - x[n:0:-1], x, 2 * x[-1:] - x[-2:-n - 2:-1]]) if fixo else np.concatenate([x[-n - 1:-1], x, x[1:n + 1]])
    return np.apply_along_axis(lambda c: np.convolve(c, k, "valid"), 0, pad)


# ==========================================================================
# Modelo
# ==========================================================================
class Modelo:
    """Esqueleto e malha de uma versão, em numpy (metros)."""

    def __init__(self, trab, versao="cheia"):
        bpy.ops.wm.open_mainfile(filepath=str(pathlib.Path(trab) / ARQ[versao]))
        self.versao = versao
        self.arm = arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        self.ob = ob = next(o for o in bpy.data.objects if o.type == "MESH")
        self.ossos = [b.name for b in arm.data.bones]                      # pais antes dos filhos
        self.pai = {b.name: b.parent.name if b.parent else None for b in arm.data.bones}
        self.rest = {b.name: np.array(b.matrix_local) for b in arm.data.bones}
        self.cab = {n: m[:3, 3].copy() for n, m in self.rest.items()}
        me = ob.data
        V = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", V)
        self.V = V.reshape(-1, 3).astype(float)
        me.calc_loop_triangles()
        self.F = np.array([t.vertices for t in me.loop_triangles], np.int32)
        nomes = [g.name for g in ob.vertex_groups]
        self.W = np.zeros((len(self.V), len(self.ossos)))
        for v in me.vertices:
            for g in v.groups:
                self.W[v.index, self.ossos.index(nomes[g.group])] = g.weight
        self.W /= self.W.sum(1, keepdims=True)
        self.dono = self.W.argmax(1)
        self._ilhas(me)

    def _ilhas(self, me):
        n, pai = len(self.V), np.arange(len(self.V))

        def raiz(i):
            while pai[i] != i:
                pai[i] = pai[pai[i]]
                i = pai[i]
            return i
        for a, b, c in self.F:
            for x, y in ((a, b), (b, c)):
                x, y = raiz(x), raiz(y)
                if x != y:
                    pai[max(x, y)] = min(x, y)
        self.ilha = np.array([raiz(i) for i in range(n)])
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers[0].data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2) * 1024
        L = np.array([t.loops for t in me.loop_triangles])
        self.peca = {}                                                     # nome da peça -> triângulos
        for i in np.unique(self.ilha):
            f = np.nonzero(self.ilha[self.F[:, 0]] == i)[0]
            osso = self.ossos[self.dono[i]]
            if osso.startswith("sec_capa") or osso == "sec_linho":
                u = uv[L[f]].reshape(-1, 2).mean(0)
                nome = "linho" if u[0] > 466 else "capa"
                if osso == "sec_linho":
                    nome = "pontas"
            else:
                nome = osso.replace(P, "")
            self.peca.setdefault(nome, []).append(f)
        self.peca = {k: np.concatenate(v) for k, v in self.peca.items()}

    def pts(self, osso):
        """Vértices do descanso presos ao osso."""
        i = self.ossos.index(osso if osso.startswith("sec_") else P + osso)
        return self.V[self.W[:, i] > .5]

    def pele(self, M, t):
        """Vértices no quadro t."""
        Vh = np.c_[self.V, np.ones(len(self.V))]
        out = np.zeros_like(self.V)
        for i, n in enumerate(self.ossos):
            w = self.W[:, i]
            k = w > 0
            if k.any():
                out[k] += w[k, None] * (Vh[k] @ M[n][t].T)[:, :3]
        return out

    def basis(self, M):
        """M (descanso -> pose) -> matriz local de cada osso (a que vira chave)."""
        out = {}
        for n in self.ossos:
            W = M[n] @ self.rest[n]
            p = self.pai[n]
            if p:
                rel = np.linalg.inv(self.rest[p]) @ self.rest[n]
                out[n] = np.linalg.inv(M[p] @ self.rest[p] @ rel) @ W
            else:
                out[n] = np.linalg.inv(self.rest[n]) @ W
        return out


# ==========================================================================
# Canais: poses-chave -> valor por quadro
# ==========================================================================
class Canais(dict):
    """Um vetor (T, k) por canal. `chaves` interpola por Hermite (tangente zero nos extremos)."""

    def __init__(self, T, padrao):
        super().__init__({k: np.tile(np.atleast_1d(np.asarray(v, float)), (T, 1)) for k, v in padrao.items()})
        self.T = T

    def chaves(self, canal, ks, alisa=0.0):
        """ks = [(quadro 1..T, valor)]; None = valor do parado."""
        ref = self[canal][0].copy()
        c = AB.Curva([(q, [float(x) for x in np.atleast_1d(ref if v is None else v)]) for q, v in ks])
        x = np.array([c(q) for q in range(1, self.T + 1)])
        self[canal] = gauss(x, alisa)
        return self

    def soma(self, canal, x):
        x = np.asarray(x, float)
        self[canal] = self[canal] + (x if x.ndim == 2 else x[:, None])
        return self


# ==========================================================================
# Corpo
# ==========================================================================
def ferramenta(az, el, giro, p600):
    """Roçadoura -> mundo. az 0 = lâmina para a frente, + = para a esquerda dele; el = subida; p600 = eixo do
    cabo a 600 mm da ponta de baixo."""
    R0 = np.array([[0, -1, 0], [0, 0, -1], [1, 0, 0.]])                   # colunas: X para cima, Y para a direita dele, Z à frente
    R = eixo_ang((0, 0, 1), az) @ eixo_ang((-1, 0, 0), el) @ R0 @ eixo_ang((0, 0, 1), giro)
    o = np.array(PR.ponto(600, PR._flecha(600)))
    return afim(R, p600 - (R @ o))


def no_cabo(s):
    """Ponto do eixo do cabo a s mm da ponta de baixo, no referencial da ferramenta (T, 3)."""
    s = np.atleast_1d(s).astype(float)
    return np.array([PR.ponto(x, PR._flecha(x)) for x in s])


class Corpo:
    def __init__(self, m: Modelo):
        self.m = m
        c = m.cab
        self.sola = {l: (m.pts(l + "Foot"), m.pts(l + "ToeBase")) for l in LADOS}
        self.calc = {l: np.array([self.sola[l][0][:, 0].mean(), self.sola[l][0][:, 1].max() - .012, 0]) for l in LADOS}
        self.bola = {l: c[P + l + "ToeBase"] * (1, 1, 0) for l in LADOS}
        self.cabo = m.pts("sec_arma")
        inv = np.linalg.inv(m.rest["sec_arma"])
        self.cabo_loc = self.cabo @ inv[:3, :3].T + inv[:3, 3]

    # ---- tronco --------------------------------------------------------------
    def tronco(self, C):
        c, T = self.m.cab, C.T
        M = {}
        H = c[P + "Hips"]
        M[P + "Hips"] = afim(rot(C["quadril_r"]), np.zeros((T, 3)))
        M[P + "Hips"][:, :3, 3] = H + C["quadril"] - (M[P + "Hips"][:, :3, :3] @ H)

        def filho(n, pai, R, desl=0.0):
            M[n] = M[pai] @ em_volta(R, c[n])
            M[n][:, :3, 3] += desl
        filho(P + "Spine", P + "Hips", rot(C["sp0"]))
        filho(P + "Spine1", P + "Spine", rot(C["sp1"]))
        filho(P + "Spine2", P + "Spine1", rot(C["sp2"]))
        for l in LADOS:
            filho(P + l + "Shoulder", P + "Spine2", rot(C["omb" + l[0]]))
        filho(P + "Neck", P + "Spine2", rot(C["pesc"]), C["cab_p"] * .5 if "cab_p" in C else 0.0)
        filho(P + "Head", P + "Neck", rot(C["cabeca"]), C["cab_p"] * .5 if "cab_p" in C else 0.0)
        filho("sec_capa", P + "Spine2", rot(C["capa"]), C["capa_p"])
        return M

    # ---- pernas --------------------------------------------------------------
    def pe(self, l, C):
        """Pé rígido: apoio (x, y), giro, inclinação (+ ponta sobe, - calcanhar sobe), altura da sola e dobra dos dedos."""
        k = l[0]
        x, inc, alt, gir = C["pe" + k], C["inc" + k][:, 0], C["alt" + k][:, 0], C["gir" + k][:, 0]
        dedo = np.clip(C["dedo" + k][:, 0] + np.clip(-inc, 0, 30), -10, 30)      # no chão os dedos ficam planos
        t = self.m.cab[P + l + "Foot"]
        ref = np.array([t[0], t[1], 0])
        Rz = eixo_ang((0, 0, 1), gir)
        up = np.clip(inc, 0, None)
        dn = np.clip(inc, None, 0)
        A = em_volta(eixo_ang((-1, 0, 0), up), self.calc[l]) @ em_volta(eixo_ang((-1, 0, 0), dn), self.bola[l])
        Mf = em_volta(Rz, ref) @ A
        Mt = Mf @ em_volta(eixo_ang((-1, 0, 0), dedo), self.m.cab[P + l + "ToeBase"])
        z = np.minimum(apl(Mf, self.sola[l][0])[..., 2].min(1), apl(Mt, self.sola[l][1])[..., 2].min(1))
        d = np.c_[x - ref[:2], alt - z]
        Mf[:, :3, 3] += d
        Mt[:, :3, 3] += d
        return Mf, Mt

    def perna(self, l, M, C):
        c, a, b, f = self.m.cab, P + l + "UpLeg", P + l + "Leg", P + l + "Foot"
        M[f], M[P + l + "ToeBase"] = self.pe(l, C)
        H = apl(M[P + "Hips"], c[a])[:, 0]
        A = apl(M[f], c[f])[:, 0]
        r1, r2 = c[b] - c[a], c[f] - c[b]
        L1, L2 = np.linalg.norm(r1), np.linalg.norm(r2)
        d = A - H
        L = np.linalg.norm(d, axis=1)
        self.alcance[l] = L / (L1 + L2)
        u = nrm(d)
        passa = np.maximum(L - (L1 + L2) * .996, 0)                               # longe demais: o pé vem junto, a canela não solta
        for k in (f, P + l + "ToeBase"):
            M[k][:, :3, 3] -= u * passa[:, None]
        L = L - passa
        fr = np.array([0, -1, 0.])
        giro = eixo_ang((0, 0, 1), C["joe" + l[0]][:, 0])
        pp = .5 * (M[P + "Hips"][:, :3, :3] @ fr) + .5 * (M[f][:, :3, :3] @ fr)
        pp = (giro @ nrm(pp)[..., None])[..., 0]
        pp = nrm(pp - u * ponto(pp, u))
        q = (L1 ** 2 - L2 ** 2 + L ** 2) / (2 * L)
        K = H + u * q[:, None] + pp * np.sqrt(np.maximum(L1 ** 2 - q ** 2, 0))[:, None]
        for n, orig, dr, rr in ((a, H, K - H, r1), (b, K, H + u * L[:, None] - K, r2)):
            R = base(dr, pp) @ base(rr, fr).T
            M[n] = afim(R, orig - (R @ c[n]))
        self.joelho[l] = 180 - deg(np.arccos(np.clip((L1 ** 2 + L2 ** 2 - L ** 2) / (2 * L1 * L2), -1, 1)))

    # ---- braços --------------------------------------------------------------
    def dados_braco(self, l, M, Ma, s):
        c = self.m.cab
        S = apl(M[P + l + "Shoulder"], c[P + l + "Arm"])[:, 0]
        alvo = (Ma @ np.c_[no_cabo(s), np.ones(len(Ma))][..., None])[:, :3, 0]
        return dict(l=l, S=S, peito=M["sec_capa"][:, :3, :3], Mc=M["sec_capa"], alvo=alvo, Ra=Ma[:, :3, :3])

    def braco(self, D, p):
        """p (..., 3) graus = giro da mão em volta do cabo, pega oblíqua, giro do cotovelo. Devolve rotações e ângulos."""
        l, s = D["l"], LADOS[D["l"]]
        c = self.m.cab
        a, b, h = (c[P + l + n] for n in ("Arm", "ForeArm", "Hand"))
        L1, L2 = np.linalg.norm(b - a), np.linalg.norm(h - b)
        of = np.array(PO.PALMA[l]) - h
        R0t = base(np.array([s, 0, 0.]), np.array([0, -1, 0.])).T
        r = D["Ra"][..., :, 2]
        f0 = (D["Ra"] @ (eixo_ang((0, 0, 1), p[..., 0]) @ np.array([0, -1, 0.]))[..., None])[..., 0]
        n = np.cross(f0, r)
        ps = rad(p[..., 1:2])
        f = f0 * np.cos(ps) + np.cross(n, f0) * np.sin(ps)
        t = r * np.cos(ps) + np.cross(n, r) * np.sin(ps)
        Dh = base(f, t) @ R0t
        Wr = D["alvo"] - Dh @ of
        d = Wr - D["S"]
        L = np.linalg.norm(d, axis=-1)
        falta = np.maximum(L - (L1 + L2) * .997, 0)
        Lc = np.clip(L, .12, (L1 + L2) * .997)
        u = nrm(d)
        q = (L1 ** 2 - L2 ** 2 + Lc ** 2) / (2 * Lc)
        hh = np.sqrt(np.maximum(L1 ** 2 - q ** 2, 0))
        polo = (D["peito"] @ np.array([s * .55, .80, .25]))
        e1 = nrm(polo - u * ponto(polo, u))
        e2 = np.cross(u, e1)
        fi = rad(p[..., 2:3]) * s
        E = D["S"] + u * q[..., None] + (e1 * np.cos(fi) + e2 * np.sin(fi)) * hh[..., None]
        W2 = D["S"] + u * Lc[..., None]
        U, G = nrm(E - D["S"]), nrm(W2 - E)
        Da = base(U, G - U * ponto(G, U)) @ R0t
        cosb = np.clip((U * G).sum(-1), -1, 1)
        ang = deg(np.arccos(cosb))
        Df = eixo_ang(np.cross(U, G), ang) @ Da
        Q = np.swapaxes(Df, -1, -2) @ Dh
        f2 = Q[..., :, 0] * s
        dobra = deg(np.arccos(np.clip(f2[..., 0] * s, -1, 1)))
        # torção que sobra depois de levar f2 de volta a (s,0,0)
        x0 = np.broadcast_to(np.array([s, 0, 0.]), f2.shape)
        ax = np.cross(f2, x0)
        Q2 = eixo_ang(np.where(np.linalg.norm(ax, axis=-1, keepdims=True) < 1e-9, np.array([0, 0, 1.]), ax), dobra) @ Q
        t2 = -Q2[..., :, 1]
        torce = deg(np.arctan2(-t2[..., 2], -t2[..., 1])) * s
        Up = (np.swapaxes(D["peito"], -1, -2) @ U[..., None])[..., 0]
        lat, fr = deg(np.arctan2(s * Up[..., 0], -Up[..., 2])), deg(np.arctan2(-Up[..., 1], -Up[..., 2]))
        return dict(Da=Da, Df=Df, Dh=Dh, E=E, W=W2, S=D["S"], falta=falta, dobra=dobra, torce=torce, lat=lat, fr=fr, cot=ang, Up=Up, sobra=(L1 + L2 - L) * 1000)

    def custo_braco(self, D, p, ref, nucleo):
        r = self.braco(D, p)
        s = LADOS[D["l"]]
        m = lambda x: np.maximum(x, 0)  # noqa: E731
        c = (r["torce"] / 26) ** 2 + (r["dobra"] / 34) ** 2 + 8 * (m(abs(r["torce"]) - 31) / 4) ** 2 + 4 * (m(r["dobra"] - 40) / 5) ** 2
        c += (m(14 - r["lat"]) / 8) ** 2 + 4 * (m(r["lat"] - 46) / 4) ** 2 + 4 * (m(r["fr"] - 55) / 4) ** 2 + (m(-r["fr"] - 18) / 5) ** 2
        c += .25 * (m(r["lat"] - 26) / 10) ** 2 + (r["falta"] / .004) ** 2 + 2 * (m(r["cot"] - 100) / 8) ** 2
        c += (m(abs(p[..., 1]) - 24) / 2) ** 2
        c += ((p - ref) / nucleo["solto"]).__pow__(2).sum(-1)
        if nucleo.get("capa") is not None:                                # antebraço contra o painel (parado no referencial dele)
            Rp = np.swapaxes(self.painel_do_braco(r["Up"], s), -1, -2) @ np.swapaxes(D["peito"], -1, -2)
            piv = self.m.cab["sec_capa_E" if s > 0 else "sec_capa_D"]
            for w in (.12, .3, .5, .7, .9, 1.1):
                q = (Rp @ (r["E"] + (r["W"] - r["E"]) * w - D["S"])[..., None])[..., 0] + piv
                dd = nucleo["capa"][D["l"]].query(q.reshape(-1, 3), distance_upper_bound=.06)[0].reshape(q.shape[:-1])
                c += 1.5 * (m(.034 - np.minimum(dd, .06)) / .010) ** 2
        return c, r

    @staticmethod
    def painel_do_braco(Up, s):
        """Regra do design: o painel copia o balanço do braço, sem torção; nunca para dentro."""
        d = np.stack([s * np.maximum(s * Up[..., 0], 0), np.minimum(Up[..., 1], np.maximum(-Up[..., 2], 0) * math.tan(rad(20))), Up[..., 2]], -1)
        d = nrm(d)
        z = np.broadcast_to(np.array([0, 0, -1.]), d.shape)
        ax = np.cross(z, d)
        ax = np.where(np.linalg.norm(ax, axis=-1, keepdims=True) < 1e-9, np.array([1., 0, 0]), ax)
        return eixo_ang(ax, deg(np.arccos(np.clip((z * d).sum(-1), -1, 1))))

    def nuvem_capa(self):
        """Pontos densos de cada painel no descanso, para manter o antebraço longe dele."""
        if hasattr(self, "_nuvem"):
            return self._nuvem
        V, F = self.m.V, self.m.F[self.m.peca["capa"]]
        w = np.array([(a, b, 3 - a - b) for a in range(4) for b in range(4 - a)]) / 3
        out = {}
        for l, n in (("Left", "sec_capa_E"), ("Right", "sec_capa_D")):
            i = self.m.ossos.index(n)
            f = F[self.m.W[F][:, :, i].mean(1) > .5]
            out[l] = cKDTree(np.einsum("kq,fqi->fki", w, V[f]).reshape(-1, 3))
        self._nuvem = out
        return out

    def obstaculo(self, *ossos):
        """Pontos densos dos ossos, no descanso (para manter braços e ferramenta longe deles)."""
        ch = "nuvem_" + "_".join(ossos)
        if not hasattr(self, ch):
            f = np.concatenate([self.m.peca[o] for o in ossos])
            w = np.array([(a, b, 3 - a - b) for a in range(4) for b in range(4 - a)]) / 3
            setattr(self, ch, cKDTree(np.einsum("kq,fqi->fki", w, self.m.V[self.m.F[f]]).reshape(-1, 3)))
        return getattr(self, ch)

    @staticmethod
    def longe(kd, Mi, q, r, esc=.008):
        """Punição de pontos q (..., n, 3) a menos de r da nuvem kd; Mi leva do mundo ao descanso do osso."""
        x = np.einsum("...ij,...nj->...ni", Mi[..., :3, :3], q) + Mi[..., None, :3, 3]
        d = kd.query(x.reshape(-1, 3), distance_upper_bound=.09)[0].reshape(x.shape[:-1])
        return ((np.maximum(r - np.minimum(d, .09), 0) / esc) ** 2).sum(-1)

    def resolver_tudo(self, M, C, ini, ref, livre, ciclo=False, liso=.06, solto=(40, 14, 40), folga_p=.05, folga_ang=5.0, parado=None):
        """Braços e posição da ferramenta juntos, na ação inteira: 9 números por quadro (3 por braço, p600, az e el).
        `livre` (T,) em 0..1 diz quanto cada quadro pode sair do valor inicial. Muda C (p600, az, el) e devolve os braços."""
        T = C.T
        nuc = dict(solto=np.array(solto, float), capa=self.nuvem_capa())
        iH, iS = np.linalg.inv(M[P + "Hips"]), np.linalg.inv(M[P + "Spine2"])
        iU = [(np.linalg.inv(M[P + l + o]), self.obstaculo(l + o)) for l in LADOS for o in ("UpLeg", "Leg")]
        kH, kS = self.obstaculo("Hips"), self.obstaculo("Spine2")
        iC = np.linalg.inv(M["sec_capa"])
        haste = np.array([PR.ponto(s, PR._flecha(s)) for s in range(0, 1200, 80)])
        lam = np.array([PR.ponto(s, u) for s, u in ((1300, 0), (1395, -45), (1395, 0), (1500, 0), (1600, 20))])
        p0 = C["p600"].copy()
        Ma0 = ferramenta(C["az"][:, 0], C["el"][:, 0], C["giro"][:, 0], p0)
        LD = list(LADOS)
        X0 = np.concatenate([ini["Left"], ini["Right"], p0 * 100, C["az"], C["el"]], 1)
        esc = np.array([10., 6., 10., 10., 6., 10., 2., 2., 2., 3., 3.])
        N = len(esc)
        giro = C["giro"][:, 0]
        perto = np.where((np.arange(T) < T / 2)[:, None], X0[:1, :6], X0[-1:, :6]) if parado is None else parado
        solt = np.maximum(livre, 1e-3)
        naterra = 1.0 - C["arma_livre"][:, 0] if "arma_livre" in C else 1.0

        def custo(X):
            dp = (X[:, 6:9] / 100 - p0)
            Ma = ferramenta(X[:, 9], X[:, 10], giro, X[:, 6:9] / 100)
            c = ((dp / (folga_p * solt[:, None])) ** 2).sum(1) + (((X[:, 9:] - X0[:, 9:]) / (folga_ang * solt[:, None])) ** 2).sum(1)
            c += (((X[:, :6] - perto) / (2 + 90 * livre[:, None] ** 2)) ** 2).sum(1)              # perto das pontas, fica no parado
            h, lm = apl(Ma, haste), apl(Ma, lam)
            ancora, c = c, 0.0
            c += self.longe(kH, iH, h, .034, .0032) + self.longe(kS, iS, h, .034, .004)
            for iu, ku in iU:
                c += self.longe(ku, iu, h, .032, .0032)
            c += (np.maximum(.012 - lm[..., 2], 0) / .004).__pow__(2).sum(1) * naterra
            for k, l in enumerate(LD):
                D = self.dados_braco(l, M, Ma, C["pega" + l[0]][:, 0])
                a, r = self.custo_braco(D, X[:, 3 * k:3 * k + 3], ref[l], nuc)
                usa = 1.0 - C["livre" + l[0]][:, 0] if "livre" + l[0] in C else 1.0
                c0 = c
                c = a + 1.5 * (np.maximum(2 - r["lat"], 0) / 4) ** 2 + (np.maximum(12 - r["sobra"], 0) / 4) ** 2
                w = np.array([.15, .4, .65, .9, 1.15, 1.38])[:, None]
                f = r["E"][:, None] * (1 - w) + r["W"][:, None] * w
                c += self.longe(kH, iH, f, .036, .005) + self.longe(kS, iS, f, .040, .0030)
                # a ferramenta contra o painel, que anda com o braço
                Rp = np.swapaxes(self.painel_do_braco(r["Up"], LADOS[l]), -1, -2)
                piv = self.m.cab["sec_capa_E" if l == "Left" else "sec_capa_D"]
                q = np.einsum("tij,tnj->tni", iC[:, :3, :3], np.concatenate([h, lm], 1)) + iC[:, None, :3, 3]
                q = np.einsum("tij,tnj->tni", Rp, q - piv) + piv
                d = nuc["capa"][l].query(q.reshape(-1, 3), distance_upper_bound=.09)[0].reshape(q.shape[:-1])
                rr = np.r_[np.full(len(haste), .032), .05, .032, .05, .05, .05]
                c += ((np.maximum(rr - np.minimum(d, .09), 0) / .008) ** 2).sum(1)
                c = c0 + c * (usa + .002)
            return ancora + c * livre                                          # nas pontas manda o parado, não as folgas

        preso = livre <= 0

        def f(x):
            X = x.reshape(T, N) * esc
            c0 = custo(X)
            g = np.zeros((T, N))
            for k in range(N):
                dq = X.copy()
                dq[:, k] += .05
                g[:, k] = (custo(dq) - c0) / .05
            y = X / esc
            gy = np.zeros((T, N))
            pp = (X - X0) / esc                                                 # a suavidade é da mudança, para não apagar as chaves
            alv = np.concatenate([y[:, :6], pp[:, 6:]], 1)
            if ciclo:
                y2 = np.roll(alv[:-1], -1, 0) - 2 * alv[:-1] + np.roll(alv[:-1], 1, 0)
                w = 2 * liso * 100 * y2
                gy[:-1] = np.roll(w, 1, 0) - 2 * w + np.roll(w, -1, 0)
            else:
                y2 = alv[2:] - 2 * alv[1:-1] + alv[:-2]
                w = 2 * liso * 100 * y2
                gy[2:] += w
                gy[1:-1] -= 2 * w
                gy[:-2] += w
            G = g * esc + gy
            G[preso] = 0
            if ciclo:
                G[-1] = 0
            return c0.sum() + liso * 100 * (y2 ** 2).sum(), G.ravel()
        X = X0.copy()
        r = minimize(f, (X / esc).ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=140, maxfun=170))
        X = r.x.reshape(T, N) * esc
        X[preso] = X0[preso]
        if ciclo:
            X[-1] = X[0]
        c = custo(X)
        print(f"  braços e ferramenta: custo {f((X0 / esc).ravel())[0]:.0f} -> {r.fun:.0f}; piores quadros {(np.argsort(-c)[:6] + 1).tolist()} = {np.sort(-c)[:3].round(1) * -1}; ferramenta andou até {np.linalg.norm(X[:, 6:9] / 100 - p0, axis=1).max() * 1000:.0f} mm")
        C["p600"], C["az"], C["el"] = X[:, 6:9] / 100, X[:, 9:10], X[:, 10:11]
        return {"Left": X[:, :3], "Right": X[:, 3:6]}

    def resolver_braco(self, D, ref, fixo_ini=None, fixo_fim=None, ciclo=False, liso=.02, solto=(40, 14, 40), semente=None, so_semente=False):
        """Acha, para a ação inteira, giro da mão, obliquidade e cotovelo: menor custo com caminho liso no tempo."""
        T = len(D["S"])
        nuc = dict(solto=np.array(solto, float), capa=self.nuvem_capa())
        ref = np.broadcast_to(np.asarray(ref, float), (T, 3))
        # semente: busca em grade, quadro a quadro, sem se afastar do anterior
        g = np.array([(a, b, c) for a in range(-60, 61, 12) for b in (-10, 0, 10) for c in range(-75, 76, 15)], float)
        p = np.zeros((T, 3))
        ant = fixo_ini if fixo_ini is not None else ref[0]
        if semente is not None:
            p = semente.copy()
        else:
            for t in range(T):
                if t == 0 and fixo_ini is not None:
                    p[0] = ant
                    continue
                Dt = {k: (v[t:t + 1][None] if isinstance(v, np.ndarray) else v) for k, v in D.items()}
                Dt = {k: (np.broadcast_to(v[0], (len(g) * 1,) + v.shape[2:]) if isinstance(v, np.ndarray) else v) for k, v in Dt.items()}
                x = ref[t] + g
                c, _ = self.custo_braco(Dt, x, ref[t], nuc | {"capa": None})
                c = c + (((x - ant) / (22, 14, 22)) ** 2).sum(1) * (1.0 if t else .3)
                ant = x[c.argmin()]
                p[t] = ant
        livre = np.ones(T, bool)
        if fixo_ini is not None:
            p[0], livre[0] = fixo_ini, False
        if fixo_fim is not None:
            p[-1], livre[-1] = fixo_fim, False
        esc = np.array([10., 6., 10.])
        p = gauss(p, 2.0, not ciclo)
        if fixo_ini is not None:
            p[0] = fixo_ini
        if fixo_fim is not None:
            p[-1] = fixo_fim
        if so_semente:
            return p

        def f(x):
            q = p.copy()
            q[livre] = x.reshape(-1, 3) * esc
            c0, _ = self.custo_braco(D, q, ref, nuc)
            g_ = np.zeros((T, 3))
            for k in range(3):
                dq = q.copy()
                dq[:, k] += .05
                g_[:, k] = (self.custo_braco(D, dq, ref, nuc)[0] - c0) / .05
            y = q / esc
            if ciclo:                                                      # último quadro = primeiro
                y2 = np.roll(y[:-1], -1, 0) - 2 * y[:-1] + np.roll(y[:-1], 1, 0)
                gy = np.zeros((T, 3))
                w = 2 * liso * 100 * y2
                gy[:-1] = np.roll(w, 1, 0) - 2 * w + np.roll(w, -1, 0)
            else:
                y2 = y[2:] - 2 * y[1:-1] + y[:-2]
                w = 2 * liso * 100 * y2
                gy = np.zeros((T, 3))
                gy[2:] += w
                gy[1:-1] -= 2 * w
                gy[:-2] += w
            return c0.sum() + liso * 100 * (y2 ** 2).sum(), (g_ * esc + gy)[livre].ravel()
        r = minimize(f, (p / esc)[livre].ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=160, maxfun=220))
        p[livre] = r.x.reshape(-1, 3) * esc
        if ciclo:
            p[-1] = p[0]
        return p

    def por_braco(self, l, M, D, p):
        r = self.braco(D, p)
        c = self.m.cab
        for n, R, o in (("Arm", r["Da"], r["S"]), ("ForeArm", r["Df"], r["E"]), ("Hand", r["Dh"], r["W"])):
            k = P + l + n
            M[k] = afim(R, o - (R @ c[k]))
        return r


    def braco_solto(self, l, M, D, r, w, pose):
        """Tira a mão do cabo: mistura (w = 1 solto) o braço resolvido com um braço pendurado. `pose` (T, 5) =
        lado, frente, cotovelo, para dentro (graus) e dobra do punho."""
        s, c = LADOS[l], self.m.cab
        a, b, h = (c[P + l + n] for n in ("Arm", "ForeArm", "Hand"))
        L1, L2 = np.linalg.norm(b - a), np.linalg.norm(h - b)
        R0t = base(np.array([s, 0, 0.]), np.array([0, -1, 0.])).T
        lat, fr, cot, den = (rad(pose[:, k]) for k in range(4))
        U = nrm(np.stack([s * np.tan(lat), -np.tan(fr), -np.ones(len(M[P + "Hips"]))], -1))
        v = np.stack([-s * np.sin(den), -np.cos(den), 0 * den], -1)                      # para onde o cotovelo dobra
        v = nrm(v - U * ponto(v, U))
        G = U * np.cos(cot)[:, None] + v * np.sin(cot)[:, None]
        A = D["peito"] @ base(U, v) @ R0t
        F = D["peito"] @ eixo_ang(np.cross(U, G), deg(cot)) @ base(U, v) @ R0t
        t = lambda R: np.swapaxes(R, -1, -2)  # noqa: E731
        Da = slerp(r["Da"], A, w)
        f = slerp(t(r["Da"]) @ r["Df"], t(A) @ F, w)
        m = slerp(t(r["Df"]) @ r["Dh"], eixo_ang((0, 0, 1), -s * pose[:, 4]), w)
        Df = Da @ f
        Dh = Df @ m
        E = D["S"] + (Da @ (b - a))
        W = E + (Df @ (h - b))
        for n, R, o in (("Arm", Da, D["S"]), ("ForeArm", Df, E), ("Hand", Dh, W)):
            k = P + l + n
            M[k] = afim(R, o - (R @ c[k]))
        U = nrm(E - D["S"])
        r["Up"] = (t(D["peito"]) @ U[..., None])[..., 0]
        return r


# ==========================================================================
# Parado: os valores de referência de todos os canais
# ==========================================================================
def _p600_parado():
    M = PR.matriz_na_pose(PO.PONTA, PO.LAMINA)
    z = np.array(M.col[2][:3])
    o = np.array(PO.PONTA) / 1000 + np.array([0, 0, .015 * math.sqrt(1 - z[2] ** 2)])
    q = np.array(PR.ponto(600, PR._flecha(600))) - np.array(PR.ponto(0, 0))
    return o + np.array(M.to_3x3()) @ q, math.degrees(math.asin(z[2]))


P600, SUBIDA = _p600_parado()
PARADO = dict(
    quadril=(0, 0, -.0353), quadril_r=(0, 0, 0), sp0=(5, 0, 0), sp1=(5, 0, -3), sp2=(4, 0, -3), ombL=(0, 5.8, -9.7), ombR=(0, 0, 0), pesc=(6, 0, 6), cabeca=(-8, 0, 0),
    capa=(0, 0, 0), capa_p=(0, 0, 0),
    peL=(.2093, -.0146), peR=(-.2093, -.0146), incL=0, incR=0, altL=0, altR=0, girL=0, girR=0, dedoL=0, dedoR=0, joeL=0, joeR=0,
    az=-85, el=SUBIDA - 2.2, giro=0, p600=P600 + (.01, -.006, -.0155), pegaL=1050, pegaR=1150, solta=(0, 0),          # solta: abertura dos dedos (graus) E, D
    ventoT=0, painel=(0, 0),                                                          # painel: abertura extra E, D (graus, >= 0)
)
REF_BRACO = {"Left": (0, 0, 0), "Right": (0, 0, 0)}


# ==========================================================================
# Dedos: tabela por obliquidade da pega, resolvida contra a seção real do cabo
# ==========================================================================
class Dedos:
    PSI = np.arange(-25, 26, 5)
    NOMES = ("Index", "Middle", "Ring", "Pinky")

    def __init__(self, K: Corpo):
        self.K, self.m = K, K.m
        self.tab = {}

    def _cadeia(self, l, d):
        os_ = [f"{P}{l}Hand{d}{i}" for i in (1, 2, 3)]
        rel, pts = [], []
        for o in os_:
            rel.append(np.linalg.inv(self.m.rest[self.m.pai[o]]) @ self.m.rest[o])
            q = self.m.pts(o.replace(P, ""))
            inv = np.linalg.inv(self.m.rest[o])
            pts.append(q @ inv[:3, :3].T + inv[:3, 3] if len(q) else np.zeros((0, 3)))
        return os_, rel, pts

    @staticmethod
    def _raio(q, s0):
        """Distância (m) até a superfície do cabo: oval de 34 x 30 e, no encaixe, tubo de 42."""
        s = q[..., 2] * 1000 + s0
        a = np.arctan2(q[..., 1], q[..., 0])
        r = .015 * .017 / np.sqrt((.017 * np.cos(a)) ** 2 + (.015 * np.sin(a)) ** 2)
        r = np.where(s > 1186, .0212, r)
        return np.hypot(q[..., 0], q[..., 1]) - r

    def _mao_na_ferramenta(self, l, rho, psi):
        """Descanso da mão -> ferramenta, com a palma no eixo do cabo (origem no centro da pega)."""
        s = LADOS[l]
        R0t = base(np.array([s, 0, 0.]), np.array([0, -1, 0.])).T
        r = np.array([0, 0, 1.])
        f0 = eixo_ang((0, 0, 1), np.array(rho)) @ np.array([0, -1, 0.])
        n = np.cross(f0, r)
        f = f0 * math.cos(rad(psi)) + np.cross(n, f0) * math.sin(rad(psi))
        t = r * math.cos(rad(psi)) + np.cross(n, r) * math.sin(rad(psi))
        R = base(f, t) @ R0t
        return afim(R, -(R @ np.array(PO.PALMA[l])))

    def _poe(self, B, rel, pts, Rs):
        M, out = B, []
        for r, R, p in zip(rel, Rs, pts):
            X = np.zeros(R.shape[:-2] + (4, 4))
            X[..., :3, :3], X[..., 3, 3] = R, 1
            M = M @ r @ X
            out.append(np.einsum("...ij,nj->...ni", M[..., :3, :3], p) + M[..., None, :3, 3])
        return out

    @staticmethod
    def _rot_polegar(x, y, z):
        return eixo_ang((0, 1, 0), y) @ eixo_ang((1, 0, 0), x) @ eixo_ang((0, 0, 1), z)

    def resolver(self, l, psi, s0, ant=None, rho=0.0):
        s = LADOS[l]
        B = self._mao_na_ferramenta(l, rho, psi) @ self.m.rest[P + l + "Hand"]
        v, rel_ = [], {}
        viz = [(self._mao_na_ferramenta(l, rho, psi) @ np.c_[self.m.pts(l + "Hand"), np.ones(len(self.m.pts(l + "Hand")))].T).T[:, :3]]
        G = np.stack(np.meshgrid(np.arange(8, 93, 4.), np.arange(16, 105, 4.), np.array([.5, .75, 1.0]), indexing="ij"), -1).reshape(-1, 3)
        G[:, 2] = np.minimum(G[:, 2] * G[:, 1], 40)
        for i, d in enumerate(self.NOMES):
            os_, rel, pts = self._cadeia(l, d)
            q = self._poe(B, rel, pts, [eixo_ang((0, 0, 1), -s * G[:, k]) for k in range(3)])
            D = [self._raio(x, s0).min(-1) for x in q]
            c = sum(np.abs(x) * w + np.maximum(-x - .0004, 0) * 25 for x, w in zip(D, (.8, 1.0, 1.1))) + .00002 * np.abs(G[:, 1] - G[:, 0])
            c += .00025 * np.maximum(G[:, 0] - 72, 0) / 4                                   # nós dos dedos não dobram demais
            if ant is not None:
                c += .00009 * np.abs(G - ant[3 * i:3 * i + 3]).sum(1)
            if v:                                                                             # dedos vizinhos dobram parecido
                c += .00003 * np.abs(G[:, :2] - np.array(v[-3:-1])).sum(1)
            j = c.argmin()
            v += list(G[j])
            rel_[d] = [round(float(x[j]) * 1000, 1) for x in D]
            viz += [x[j] for x in q]
            if i == 1:
                ponta = q[2][j][:, :2].mean(0)
        os_, rel, pts = self._cadeia(l, "Thumb")
        viz = np.concatenate(viz)
        viz = viz[np.linalg.norm(viz - (B @ rel[0])[:3, 3], axis=1) > .024]
        kd, sorte = cKDTree(viz), np.random.default_rng(7)
        teto = np.array([60, 45, 60, 44, 20, 20.])
        base_ = np.r_[-teto[:5], 0.0]                                                 # a ponta não estica para trás: na leve abriria a junta
        alvo = ponta / np.linalg.norm(ponta)
        X = np.clip(sorte.uniform(-1, 1, (24000, 6)) * teto, base_, teto)
        if ant is not None:
            X = np.clip(np.concatenate([ant[12:18] + sorte.normal(0, 8, (6000, 6)), ant[None, 12:18]]), base_, teto)
        for volta in range(14):
            q = self._poe(B, rel, pts, [self._rot_polegar(X[:, 0], X[:, 1], X[:, 2]), self._rot_polegar(X[:, 3], 0 * X[:, 3], X[:, 4]), eixo_ang((1, 0, 0), X[:, 5])])
            D = [self._raio(x, s0).min(-1) for x in q]
            t = nrm(q[2][..., :2].mean(-2))
            Dm = [self._raio(x, s0).mean(-1) for x in q]                             # deitado no cabo, não só encostado
            c = np.abs(D[1]) * .5 + np.abs(D[2]) + .8 * np.abs(Dm[1] - .009) + 1.6 * np.abs(Dm[2] - .0065) + sum(np.maximum(-w - .0004, 0) * 25 for w in D)
            c += .022 * (1 - t @ alvo) + .0003 * np.maximum(np.abs(q[2][..., 2].mean(-1)) * 1000 - 26, 0)
            for w in q[1:]:
                c += 4 * np.maximum(.0105 - kd.query(w.reshape(-1, 3), distance_upper_bound=.02)[0].reshape(w.shape[:-1]).clip(0, .02).min(-1), 0)
            c += np.abs(X).sum(1) * 6e-6
            if ant is not None:
                c += np.abs(X - ant[12:18]).sum(1) * 7e-5
            o = np.argsort(c)[:60]
            j = o[0]
            if volta < 13:
                X = np.clip(np.concatenate([X[o], X[sorte.choice(o, 3000)] + sorte.normal(0, 14 * .75 ** volta, (3000, 6))]), base_, teto)
        v += list(X[j])
        rel_["Thumb"] = [round(float(x[j]) * 1000, 1) for x in D]
        return np.array(v), rel_

    def tabela(self, l, psi0, s0):
        """Uma pega por obliquidade, partindo da do parado e sem pular de uma solução para outra."""
        i0 = int(np.abs(self.PSI).argmin())
        T = np.zeros((len(self.PSI), 18))
        T[i0], r = self.resolver(l, 0, s0)
        for i in list(range(i0 + 1, len(self.PSI))) + list(range(i0 - 1, -1, -1)):
            T[i], q = self.resolver(l, self.PSI[i], s0, T[i - 1] if i > i0 else T[i + 1])
            r = q if self.PSI[i] == 5 * round(psi0 / 5) else r
        self.tab[l] = T
        return r

    def valores(self, l, psi, solta=0.0):
        v = np.stack([np.interp(psi, self.PSI, self.tab[l][:, k]) for k in range(18)], -1)
        solta = np.broadcast_to(np.asarray(solta, float), psi.shape)[:, None]
        v[:, :12] = np.maximum(v[:, :12] - solta * np.tile([.6, 1.0, .8], 4), 4)
        v[:, 12:] *= 1 - np.clip(solta / 80, 0, .6)
        return v

    def por(self, l, M, v):
        """Dedos no corpo: v (T, 18) = três dobras por dedo e seis valores do polegar."""
        s = LADOS[l]
        for i, d in enumerate(self.NOMES + ("Thumb",)):
            for k in (1, 2, 3):
                o = f"{P}{l}Hand{d}{k}"
                if d == "Thumb":
                    R = (self._rot_polegar(v[:, 12], v[:, 13], v[:, 14]), self._rot_polegar(v[:, 15], 0 * v[:, 15], v[:, 16]), eixo_ang((1, 0, 0), v[:, 17]))[k - 1]
                else:
                    R = eixo_ang((0, 0, 1), -s * v[:, 3 * i + k - 1])
                r = self.m.rest[o]
                M[o] = M[self.m.pai[o]] @ (r @ afim(R, np.zeros((len(R), 3))) @ np.linalg.inv(r))


# ==========================================================================
# Molas: costas da capa e pontas do linho
# ==========================================================================
def mola(M, cab, dir0, k, c, prumo, lim, ciclo, vento=None, passos=8, g0=None):
    """Haste de comprimento |dir0| presa em `cab` do osso `sec_capa` (M). Devolve (T, 2): graus em X e em Y no
    referencial da capa. `prumo` mistura no alvo a vertical; `lim` = ((x mín, x máx), (y mín, y máx))."""
    T, L, d0 = len(M), np.linalg.norm(dir0), nrm(np.asarray(dir0, float))
    R, piv = M[:, :3, :3], apl(M, cab)[:, 0]
    q = quat(R)
    n = T - 1 if ciclo else T
    seq = list(range(n)) * 4 if ciclo else [0] * 40 + list(range(T))
    x = v = None
    ang, out, dt = np.zeros(2), np.zeros((T, 2)), 1 / FPS / passos
    ant = seq[0]
    for i, t in enumerate(seq):
        for sp in range(1, passos + 1):
            f = sp / passos
            Rt = de_quat((q[ant] * (1 - f) + q[t] * f * np.sign(q[ant] @ q[t] or 1))[None])[0]
            pt = piv[ant] * (1 - f) + piv[t] * f
            a = nrm(nrm(Rt @ d0) * (1 - prumo) + np.array([0, 0, -1.]) * prumo)
            if x is None:
                x, v = pt + a * L, np.zeros(3)
            ac = (pt + a * L - x) * k - v * c
            if vento is not None:
                ac = ac + vento[t]
            v = v + ac * dt
            y = pt + nrm(x + v * dt - pt) * L
            e = Rt.T @ nrm(y - pt)
            # ângulos em volta de X e de Y da capa
            ax = deg(math.atan2(e[2], e[1]) - math.atan2(d0[2], d0[1]))
            ax = (ax + 180) % 360 - 180
            ay = deg(math.asin(np.clip(-e[0], -1, 1))) + deg(math.asin(d0[0]))
            ang = np.array([np.clip(ax, *lim[0]), np.clip(ay, *lim[1])])
            e = eixo_ang((1, 0, 0), ang[0]) @ d0
            e = nrm(e * math.cos(rad(ang[1])) + np.array([-math.sin(rad(ang[1])), 0, 0]))
            y = pt + Rt @ e * L
            v = (y - x) / dt if np.linalg.norm(y - x - v * dt) < 1e-6 else .97 * (y - x) / dt
            x = y
        ant = t
        if i >= len(seq) - n:
            out[t] = ang
    if ciclo:
        out[-1] = out[0]
    return out


class Cena:
    """Junta tudo: canais -> M de todos os ossos."""

    def __init__(self, trab):
        self.trab = pathlib.Path(trab)
        self.m = Modelo(trab)
        self.K = Corpo(self.m)
        self.K.alcance, self.K.joelho = {}, {}
        self.D = Dedos(self.K)
        self._parado()

    def _parado(self):
        """Pegas do parado: melhor braço em grade fina, com os nós dos dedos à frente, e a tabela dos dedos."""
        C = Canais(3, PARADO)
        M, Ma = self.corpo(C)
        self.ref = {}
        for l, r0 in (("Left", (-30, -10, 25)), ("Right", (6, -22, -30))):
            D = self.K.dados_braco(l, M, Ma, C["pega" + l[0]][:, 0])
            p = self.K.resolver_braco(D, r0, liso=.001, solto=(30, 14, 60), semente=np.tile(np.array(r0, float), (3, 1)))
            self.ref[l] = p[1]
        import hashlib
        fonte = pathlib.Path(__file__).read_text(encoding="utf-8")
        h = hashlib.sha1((fonte.split("# Dedos: tabela")[1].split("# Molas:")[0] + str([self.ref[l].round(0).tolist() for l in LADOS])).encode()).hexdigest()[:12]
        arq = self.trab / f"dedos_{h}.npz"
        if arq.exists():
            self.D.tab = dict(np.load(arq))
        else:
            for l in LADOS:
                self.D.tabela(l, self.ref[l][1], PARADO["pega" + l[0]])
            np.savez(arq, **self.D.tab)

    def corpo(self, C):
        M = self.K.tronco(C)
        for l in LADOS:
            self.K.perna(l, M, C)
        Ma = ferramenta(C["az"][:, 0], C["el"][:, 0], C["giro"][:, 0], C["p600"])
        z = apl(Ma, self.K.cabo_loc)[..., 2].min(1)
        chao = 1.0 - C["arma_livre"][:, 0] if "arma_livre" in C else 1.0
        Ma[:, 2, 3] += np.maximum(-z, 0) * chao                                    # nunca entra no chão
        Ma[:, 2, 3] -= np.maximum(z, 0) * suave(.03, .0, z) * chao                 # perto do chão, encosta
        M["sec_arma"] = Ma @ np.linalg.inv(np.broadcast_to(self.m.rest["sec_arma"], Ma.shape))
        return M, Ma

    def montar(self, C, braco, molas=None, ciclo=False, vento=None):
        """braco = {lado: (T, 3)}. Devolve M e o relatório dos ângulos."""
        M, Ma = self.corpo(C)
        rel = {}
        for j, l in enumerate(LADOS):
            D = self.K.dados_braco(l, M, Ma, C["pega" + l[0]][:, 0])
            r = self.K.por_braco(l, M, D, braco[l])
            if "livre" + l[0] in C:
                self.K.braco_solto(l, M, D, r, C["livre" + l[0]][:, 0], C["pose" + l[0]])
            rel[l] = {k: r[k] for k in ("torce", "dobra", "lat", "fr", "cot", "sobra", "falta")} | {"joelho": self.K.joelho[l], "perna": self.K.alcance[l]}
            self.D.por(l, M, self.D.valores(l, braco[l][:, 1], C["solta"][:, j]))
            self.painel(l, M, r["Up"], C["painel"][:, j])
        if molas is None:
            mc = M["sec_capa"]
            molas = {"T": mola(mc, self.m.cab["sec_capa_T"], (0, .08, -.2), 85, 6.5, 0, ((-1, 34), (-7, 7)), ciclo, None if vento is None else vento[0]),
                     "L": mola(mc, self.m.cab["sec_linho"], (0, -.05, -.265), 48, 4.0, .85, ((-26, -2), (-12, 12)), ciclo, None if vento is None else vento[1])}
        self.pendurar(M, molas)
        return M, rel, molas

    def pendurar(self, M, molas):
        for n, k in (("sec_capa_T", "T"), ("sec_linho", "L")):
            a = molas[k]
            M[n] = M["sec_capa"] @ em_volta(eixo_ang((0, 1, 0), a[:, 1]) @ eixo_ang((1, 0, 0), a[:, 0]), self.m.cab[n])

    def desviar_linho(self, M, a, _=None, folga=.012, passo=3.0, ciclo=False):
        """As pontas do linho são moles: se a ferramenta, os braços, as costelas ou a capa vêm, elas saem do
        caminho. Escolhe em grade, com caminho liso no tempo, o menor desvio que respeita a folga."""
        T = len(a)
        mo = self.m
        f = mo.peca["pontas"]
        f = f[(mo.V[mo.F[f]][..., 2] < 1.322).all(1)]
        pts = np.vstack([mo.V[np.unique(mo.F[f])], mo.V[mo.F[f]].mean(1)])
        pts = pts[::2]
        gx, gy = np.arange(-66, 9.1, passo), np.arange(-40, 40.1, passo * 1.34)
        G = np.stack(np.meshgrid(gx, gy, indexing="ij"), -1).reshape(-1, 2)
        piv = mo.cab["sec_linho"]
        Q = np.einsum("gij,nj->gni", eixo_ang((0, 1, 0), G[:, 1]) @ eixo_ang((1, 0, 0), G[:, 0]), pts - piv) + piv
        iC = np.linalg.inv(M["sec_capa"])
        obst = [("sec_capa", self.K.nuvem_capa()["Left"], "sec_capa_E", .010), ("", self.K.nuvem_capa()["Right"], "sec_capa_D", .010), ("", self.K.obstaculo("Spine2"), P + "Spine2", .010), ("", self.K.obstaculo("Hips"), P + "Hips", folga)]
        for l in LADOS:
            obst += [("", self.K.obstaculo(l + "ForeArm"), P + l + "ForeArm", folga), ("", self.K.obstaculo(*[k for k in mo.peca if k.startswith(l + "Hand")]), P + l + "Hand", folga), ("", self.K.obstaculo(l + "UpLeg"), P + l + "UpLeg", folga)]
        obst.append(("", self.K.obstaculo("sec_arma"), "sec_arma", folga + .022))
        E = np.zeros((T, len(G)))
        for t in range(T):
            for _n, kd, osso, r in obst:
                R = np.linalg.inv(M[osso][t]) @ M["sec_capa"][t]
                q = Q @ R[:3, :3].T + R[:3, 3]
                d = kd.query(q.reshape(-1, 3), distance_upper_bound=.05)[0].reshape(len(G), -1).min(1)
                E[t] += 160 * np.maximum((r + .006 - np.minimum(d, .05)) / .008, 0) ** 2
        Ex = np.pad(E, ((2, 2), (0, 0)), mode="edge")                                 # sai do caminho dois quadros antes e volta dois depois
        E = np.max([Ex[i:len(Ex) - 4 + i] for i in range(5)], 0) + (((G[None] - a[:, None]) / (12, 9)) ** 2).sum(-1)
        passa = (((G[:, None] - G[None]) / (6, 6)) ** 2).sum(-1) * .3
        c, de = E[0].copy(), np.zeros((T, len(G)), int)
        for t in range(1, T):
            m = c[:, None] + passa
            de[t] = m.argmin(0)
            c = m.min(0) + E[t]
        j = c.argmin()
        out = np.zeros((T, 2))
        for t in range(T - 1, -1, -1):
            out[t] = G[j]
            j = de[t][j]
        longe = np.abs(out - a).max(1) > passo * .75                                 # onde nada atrapalha, fica a mola
        w = gauss(longe.astype(float)[:, None], 1.6)
        w = np.clip(w * 1.6, 0, 1)
        return gauss(a * (1 - w) + gauss(out, 1.0) * w, .7)

    def painel(self, l, M, Up, extra=0.0):
        s, n = LADOS[l], "sec_capa_E" if l == "Left" else "sec_capa_D"
        R = eixo_ang((0, -1, 0), s * np.broadcast_to(np.asarray(extra, float), (len(Up),))) @ Corpo.painel_do_braco(Up, s)
        M[n] = M["sec_capa"] @ em_volta(R, self.m.cab[n])

    def bracos(self, C, ciclo=False, fixo=True, ref=None, **kw):
        M, Ma = self.corpo(C)
        out = {}
        for l in LADOS:
            D = self.K.dados_braco(l, M, Ma, C["pega" + l[0]][:, 0])
            r = self.ref[l] if ref is None or l not in ref else ref[l]
            f = self.ref[l] if fixo and not ciclo else None
            out[l] = self.K.resolver_braco(D, r, f, f, ciclo, **kw)
        return out



# ==========================================================================
# Ações
# ==========================================================================
def costura(C, idle, entra, sai):
    """Funde os primeiros `entra` e os últimos `sai` quadros com o idle-loop, canal por canal: a ação começa e
    termina na pose E na velocidade dele."""
    T, n = C.T, idle.T - 1
    q = np.arange(T)
    w1 = 1 - suave(0, entra, q)[:, None] if entra else np.zeros((T, 1))
    w2 = suave(T - 1 - sai, T - 1, q)[:, None] if sai else np.zeros((T, 1))
    for k in idle:
        if k not in C:
            continue
        C[k] = C[k] + w1 * (idle[k][q % n] - np.asarray(PARADO[k], float))                              # ele já parte do parado
        C[k] = C[k] * (1 - w2) + w2 * idle[k][(q - (T - 1)) % n]
    return C


def alcance(cena, C, lim=.522, alisa=1.6, pontas=14):
    """Se a pega ficou longe do ombro, traz a ferramenta para perto (e não estica o braço)."""
    c = cena.m.cab
    total, q = np.zeros((C.T, 3)), np.arange(C.T)
    solto = np.minimum(suave(0, pontas, q), suave(C.T - 1, C.T - 1 - pontas, q))[:, None] if pontas else 1.0
    for _ in range(14):
        M, Ma = cena.corpo(C)
        d = np.zeros((C.T, 3))
        for l in LADOS:
            S = apl(M[P + l + "Shoulder"], c[P + l + "Arm"])[:, 0]
            a = (Ma @ np.c_[no_cabo(C["pega" + l[0]][:, 0]), np.ones(C.T)][..., None])[:, :3, 0]
            v = S - a
            L = np.linalg.norm(v, axis=1)
            d += .6 * nrm(v) * np.maximum(L - lim, 0)[:, None]
        if np.abs(d).max() < 5e-4:
            break
        d = gauss(d, alisa) * 1.15 * solto
        C["p600"] = C["p600"] + d
        total += d
    return np.abs(total).max(0) * 1000


VEL = {"walk-loop": .78, "run-loop": 2.4}                                       # m/s que não deixam o pé patinar


def onda(T, *cs):
    """Soma de senos que fecham em T-1 quadros: (voltas, amplitude, fase em voltas)."""
    f = np.arange(T) / (T - 1)
    return sum(a * np.sin(2 * np.pi * (n * f + p)) for n, a, p in cs)


class Acoes:
    def __init__(self, trab):
        self.c = Cena(trab)
        self.trab = self.c.trab
        self.C = {}

    def _idle(self):
        if "idle-loop" not in self.C:
            T = 121
            C = Canais(T, PARADO)
            z = np.zeros(T)
            # não respira: o peso muda de pé bem devagar, a cabeça corre a estrada com o olhar
            C.soma("quadril", np.c_[onda(T, (1, .006, 0)), onda(T, (1, .002, .2)), -.0008 * (1 - np.cos(4 * np.pi * np.arange(T) / (T - 1)))])
            C.soma("quadril_r", np.c_[z, onda(T, (1, .35, 0)), z])
            C.soma("sp1", np.c_[z, onda(T, (1, -.25, -.04)), z])
            C.soma("sp2", np.c_[z, onda(T, (1, -.25, -.08)), onda(T, (1, .5, -.1))])
            C.soma("pesc", np.c_[z, z, onda(T, (1, 1.6, -.02), (2, .5, .1))])
            C.soma("cabeca", np.c_[onda(T, (1, .7, .3)), z, onda(T, (1, 2.4, -.05), (2, .8, .06))])
            C["painel"] = np.c_[1.2 + onda(T, (1, .8, .1), (2, .4, .3)), 1.2 + onda(T, (1, .8, -.15), (2, .4, 0))] * 1.0
            self.C["idle-loop"] = C
        return self.C["idle-loop"]

    @staticmethod
    def _brisa(T, f=1.0):
        """Aceleração de uma brisa fraca (m/s²) nas costas e no linho; fecha no ciclo."""
        return (np.c_[onda(T, (1, .35, .1), (3, .25, .4)), .55 + onda(T, (1, .9, 0), (2, .55, .2), (3, .3, .6)), np.zeros(T)] * f,
                np.c_[onda(T, (1, .55, .3), (2, .45, .1)), -.2 + onda(T, (1, .45, .15), (2, .4, .4)), np.zeros(T)] * f)

    def idle_loop(self):
        C = self._idle()
        b = self.c.bracos(C, ciclo=True)
        M, rel, mo = self.c.montar(C, b, None, True, self._brisa(C.T))
        self._molas_idle, self._bracos_idle = mo, b
        return M, rel

    def _molas_fundidas(self, C, b, entra, sai, **kw):
        """Molas da ação, com começo e fim iguais aos do idle-loop."""
        if not hasattr(self, "_molas_idle"):
            self.idle_loop()
        T = C.T
        M, rel, mo = self.c.montar(C, b, **kw)
        n = 120
        q = np.arange(T)
        w = np.maximum(1 - suave(0, entra, q), suave(T - 1 - sai, T - 1, q))[:, None]
        mo["L"] = self.c.desviar_linho(M, mo["L"], C["pegaL"])
        for k in mo:
            i = np.where(q < T / 2, q % n, (q - (T - 1)) % n)
            mo[k] = mo[k] * (1 - w) + self._molas_idle[k][i] * w
        self.c.pendurar(M, mo)
        return M, rel, mo

    def _bracos_fixos(self, C, sai=0, **kw):
        """Braços da ação: saem do quadro 1 do idle-loop e voltam a ele."""
        if not hasattr(self, "_bracos_idle"):
            self.idle_loop()
        M, Ma = self.c.corpo(C)
        out = {}
        for l in LADOS:
            D = self.c.K.dados_braco(l, M, Ma, C["pega" + l[0]][:, 0])
            f = self._bracos_idle[l][0]
            p = self.c.K.resolver_braco(D, self.c.ref[l], f, f, **kw)
            if sai:
                w = suave(C.T - 1 - sai, C.T - 1, np.arange(C.T))[:, None]
                p = p * (1 - w) + w * self._bracos_idle[l][(np.arange(C.T) - (C.T - 1)) % 120]
            out[l] = p
        return out

    def _tudo(self, C, sai=0, entra=8, **kw):
        """Semente quadro a quadro e depois braços + ferramenta juntos; as pontas ficam no parado."""
        b = self._bracos_fixos(C, so_semente=True)
        M, Ma = self.c.corpo(C)
        C["p600"][:, 2] += Ma[:, 2, 3] - ferramenta(C["az"][:, 0], C["el"][:, 0], C["giro"][:, 0], C["p600"])[:, 2, 3]     # altura já apoiada no chão
        q = np.arange(C.T)
        livre = np.minimum(suave(0, entra, q), suave(C.T - 1, C.T - 1 - max(sai, 4), q))
        if "arma_livre" in C:
            livre = livre * (q >= 43)                                                  # ainda debaixo da terra: ninguém vê
        b = self.c.K.resolver_tudo(M, C, b, self.c.ref, livre, **kw)
        for l in LADOS:                                                                # debaixo da terra ou com a mão solta não há pega: vale a primeira que se vê
            if "arma_livre" in C:
                k = 46 if "livre" + l[0] not in C else int(np.argmax(C["livre" + l[0]][:, 0] < .30))
                b[l][:k] = b[l][k]
                b[l] = np.where((np.abs(q - k) < 9)[:, None], gauss(b[l], 1.5), b[l])
        if sai:
            w = suave(C.T - 1 - sai, C.T - 1, q)[:, None]
            for l in LADOS:
                b[l] = b[l] * (1 - w) + w * self._bracos_idle[l][(q - (C.T - 1)) % 120]
        return b

    def attack(self):
        T = 60
        C = Canais(T, PARADO)
        p0 = np.array(PARADO["p600"])
        # a bacia puxa: cada parte repete o arco da anterior um pouco depois
        C.chaves("quadril_r", [(1, None), (4, (1, 0, -5)), (13, (5, 2, -30)), (15, (6, 2, -32)), (19, (12, -2, 14)), (21, (13, -3, 17)), (26, (12, -2, 11)), (34, (12, -1, 8)), (45, (3, 0, 3)), (54, None), (60, None)])
        C.chaves("quadril", [(1, None), (6, (.010, .012, -.040)), (14, (.020, .025, -.060)), (19, (-.060, -.100, -.094)), (22, (-.060, -.080, -.092)), (27, (-.050, -.045, -.080)), (34, (-.03, .045, -.066)), (39, (-.01, .045, -.058)), (47, (.0, .004, -.040)), (54, None), (60, None)])
        C.chaves("sp0", [(1, None), (14, (5, 0, -5)), (16, (6, 0, -5)), (20, (7, 0, 4)), (23, (6, 0, 6)), (29, (5, 0, 6)), (45, (6, 0, 1)), (56, None), (60, None)])
        C.chaves("sp1", [(1, None), (14, (5, 0, -7)), (16, (6, 0, -7)), (20, (7, 0, 5)), (23, (6, 0, 7)), (30, (5, 0, 7)), (46, (6, 0, -2)), (56, None), (60, None)])
        C.chaves("sp2", [(1, None), (14, (4, 0, -14)), (16, (5, 0, -15)), (20, (7, 0, 8)), (23, (6, 0, 12)), (31, (5, 0, 11)), (47, (5, 0, -2)), (56, None), (60, None)])
        # a cabeça fica no alvo, que está à frente
        C.chaves("pesc", [(1, None), (14, (3, 0, 24)), (17, (2, 0, 24)), (21, (-4, 0, -10)), (25, (-3, 0, -18)), (30, (-2, 0, -16)), (48, (5, 0, 4)), (58, None), (60, None)])
        C.chaves("cabeca", [(1, None), (14, (-8, 0, 24)), (17, (-9, 0, 24)), (21, (-14, 0, -12)), (25, (-14, 0, -20)), (30, (-12, 0, -18)), (48, (-8, 0, 0)), (58, None), (60, None)])
        C.chaves("ombR", [(1, None), (14, (0, 0, -8)), (19, (0, 0, 10)), (24, (0, 0, 16)), (30, (0, 0, 12)), (50, None), (60, None)])
        C.chaves("ombL", [(1, None), (14, (0, 4, -14)), (20, (0, 4, -4)), (24, (0, 4, 4)), (30, (0, 5, 0)), (50, None), (60, None)])
        # um passo reto à frente com o pé direito, e a volta
        x, y = PARADO["peR"]
        C.chaves("peR", [(1, None), (10, None), (18, (x + .01, y - .31)), (31, (x + .01, y - .31)), (42, None), (60, None)])
        C.chaves("altR", [(1, 0), (9, 0), (13, .055), (15, .050), (18, 0), (31, 0), (36, .045), (42, 0), (60, 0)])
        C.chaves("incR", [(1, 0), (8, 0), (11, -22), (16, 10), (18, 8), (20, 0), (30, 0), (33, -16), (39, 4), (42, 0), (60, 0)])
        C.chaves("girR", [(1, 0), (10, 0), (18, 4), (30, 4), (42, 0), (60, 0)])
        C.chaves("incL", [(1, 0), (15, 0), (21, -20), (28, -20), (36, 0), (60, 0)])
        C.chaves("girL", [(1, 0), (60, 0)])
        # ferramenta
        C.chaves("az", [(1, None), (5, -90), (14, -112), (16, -114), (18, -82), (20, -4), (22, 40), (25, 47), (28, 46), (40, -30), (48, -80), (54, None), (60, None)])
        C.chaves("el", [(1, None), (5, 34), (14, -8), (17, -14), (20, -20), (23, -14), (28, -9), (36, 0), (46, 38), (52, None), (60, None)])
        C.chaves("p600", [(1, None), (6, (.12, -.24, .56)), (14, (-.38, -.12, .74)), (17, (-.34, -.24, .72)), (20, (.12, -.65, .74)), (23, (.33, -.62, .81)), (28, (.38, -.60, .83)), (34, (.23, -.66, .785)), (37, (.12, -.62, .765)), (40, (.03, -.51, .75)), (47, p0 + (-.01, -.02, .03)), (53, None), (60, None)])
        C.chaves("pegaL", [(1, None), (3, None), (14, 220), (18, 170), (22, 110), (31, 100), (36, 115), (46, 1040), (50, None), (60, None)])
        C.chaves("pegaR", [(1, None), (4, None), (14, 640), (18, 560), (22, 510), (31, 440), (35, 460), (44, 1140), (48, None), (60, None)])
        C["solta"] = np.c_[Canais(T, dict(a=0)).chaves("a", [(1, 0), (6, 14), (12, 4), (14, 0), (31, 0), (38, 14), (46, 3), (50, 0), (60, 0)])["a"], Canais(T, dict(a=0)).chaves("a", [(1, 0), (6, 12), (12, 3), (14, 0), (31, 0), (38, 12), (44, 3), (48, 0), (60, 0)])["a"]]
        costura(C, self._idle(), 8, 14)
        alcance(self.c, C)
        b = self._tudo(C, 12, folga_p=.15, folga_ang=9)
        M, rel, _ = self._molas_fundidas(C, b, 6, 12)
        return M, rel


    @staticmethod
    def _passada(C, k, fase, vel, apoio, y0, x0, alto, toca, sai, chuta, dedos=0):
        """Um pé do ciclo, no lugar: durante o apoio recua a `vel` (m/s) exata; no ar volta com a velocidade casada
        nas duas pontas. `apoio` = parte do ciclo no chão; `toca`/`sai`/`chuta` = inclinação do pé (graus)."""
        n = C.T - 1
        f = (np.arange(C.T) / n + fase) % 1.0
        D = vel * apoio * n / FPS                                                       # caminho do apoio
        va = vel * (1 - apoio) * n / FPS                                                # tangente no ar (m por fase aérea)
        u = np.clip((f - apoio) / (1 - apoio), 0, 1)
        h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
        ar = h00 * D / 2 + h10 * va - h01 * D / 2 + h11 * va
        y = y0 + np.where(f < apoio, -D / 2 + D * f / apoio, ar)
        C["pe" + k] = np.c_[np.full(C.T, x0), y]
        C["alt" + k] = (alto * np.sin(np.pi * u ** .85) ** 1.6 * (f >= apoio))[:, None]
        q = lambda *ks: AB.Curva([(a, [float(b)]) for a, b in ks])                    # noqa: E731
        c = q((0, toca), (.10 * apoio + .02, 0), (.58 * apoio, 0), (apoio, sai), (apoio + .30 * (1 - apoio), chuta), (apoio + .80 * (1 - apoio), toca * 1.1), (1, toca))
        C["inc" + k] = np.array([c(x) for x in f]).reshape(-1, 1)

    def _ciclo(self, C, brisa, **kw):
        """Braços, molas e linho de um ciclo fechado."""
        T, n = C.T, C.T - 1
        for k in C:
            C[k][-1] = C[k][0]
        self._idle()
        alcance(self.c, C, pontas=0)
        C["p600"][-1] = C["p600"][0]
        b = self.c.bracos(C, ciclo=True)
        M, _ = self.c.corpo(C)
        b = self.c.K.resolver_tudo(M, C, b, self.c.ref, np.ones(T), ciclo=True, **kw)
        M, rel, mo = self.c.montar(C, b, None, True, brisa)
        i = np.r_[np.arange(n), np.arange(n), np.arange(n), 0]                          # o desvio do linho também fecha
        L = self.c.desviar_linho({k: v[i] for k, v in M.items()}, mo["L"][i])
        mo["L"] = L[n:2 * n + 1].copy()
        mo["L"][-1] = mo["L"][0]
        self.c.pendurar(M, mo)
        return M, rel

    def walk_loop(self):
        T = 33
        C, n = Canais(T, PARADO), T - 1
        self._passada(C, "R", 0, VEL["walk-loop"], .62, -.02, -.155, .088, 14, -30, -34)
        self._passada(C, "L", .5, VEL["walk-loop"], .62, -.02, .155, .088, 14, -30, -34)
        f = np.arange(T) / n
        c, s2 = lambda k, p: np.cos(2 * np.pi * (k * f - p)), np.zeros(T)
        # o peso cai logo depois do toque e sobe no meio do apoio
        C["quadril"] = np.c_[-.016 * c(1, .30), -.010 + .006 * c(2, .1), -.058 - .013 * c(2, .11)]
        C["quadril_r"] = np.c_[2 + 1.2 * c(2, .15), 1.6 * c(1, .28), 6 * c(1, .02)]
        C["sp0"] = np.c_[6 + 1.0 * c(2, .2), -.8 * c(1, .28), -3 * c(1, .05)]
        C["sp1"] = np.c_[5 + 1.0 * c(2, .24), -.8 * c(1, .30), -4 * c(1, .08) - 1]
        C["sp2"] = np.c_[4 + 1.0 * c(2, .28), s2, -4 * c(1, .11) - 1]
        C["pesc"] = np.c_[5 - 1.2 * c(2, .30), s2, 2.5 * c(1, .12) + 2]
        C["cabeca"] = np.c_[-10 - 1.4 * c(2, .36), .8 * c(1, .4), 2.5 * c(1, .16)]
        C["ombL"] = np.c_[s2, 4 + 1.0 * c(2, .3), -4 + 2 * c(1, .1)]
        C["ombR"] = np.c_[s2, s2, 2 + 2 * c(1, .1)]
        C["az"] = (-82 + 4 * c(1, .62))[:, None]
        C["el"] = (24 + 2.0 * c(2, .38) + 1.5 * c(1, .1))[:, None]
        C["p600"] = np.c_[-.01 + .012 * c(1, .62), -.335 + .006 * c(2, .4), .800 - .011 * c(2, .20)]
        C["pegaL"], C["pegaR"] = np.full((T, 1), 400.0), np.full((T, 1), 950.0)
        return self._ciclo(C, tuple(a + np.array([0, 1.2, 0]) * k for a, k in zip(self._brisa(T, .8), (1, -.4))), folga_p=.05, folga_ang=5)

    def run_loop(self):
        T = 21
        C, n = Canais(T, PARADO), T - 1
        self._passada(C, "R", 0, VEL["run-loop"], .36, .03, -.125, .20, 6, -34, -62)
        self._passada(C, "L", .5, VEL["run-loop"], .36, .03, .125, .20, 6, -34, -62)
        f = np.arange(T) / n
        c, s2 = lambda k, p: np.cos(2 * np.pi * (k * f - p)), np.zeros(T)
        C["quadril"] = np.c_[-.010 * c(1, .18), .008 * c(2, .1), -.080 - .026 * c(2, .17)]
        C["quadril_r"] = np.c_[6 + 2 * c(2, .2), 2.0 * c(1, .18), 9 * c(1, .02)]
        C["sp0"] = np.c_[8 + 1.2 * c(2, .24), -1 * c(1, .2), -4 * c(1, .05)]
        C["sp1"] = np.c_[7 + 1.2 * c(2, .28), -1 * c(1, .22), -5 * c(1, .08)]
        C["sp2"] = np.c_[5 + 1.2 * c(2, .33), s2, -5 * c(1, .11)]
        C["pesc"] = np.c_[-9 - 1.5 * c(2, .35), s2, 3 * c(1, .12)]
        C["cabeca"] = np.c_[-11.5 - 1.5 * c(2, .42), 1.0 * c(1, .3), 2.5 * c(1, .16)]
        C["ombL"] = np.c_[s2, 4 + 1.5 * c(2, .35), 2 + 3 * c(1, .1)]
        C["ombR"] = np.c_[s2, s2, 4 + 3 * c(1, .1)]
        C["az"] = (-84 + 6 * c(1, .62))[:, None]
        C["el"] = (3 + 2.5 * c(2, .45) + 2 * c(1, .1))[:, None]
        C["p600"] = np.c_[-.02 + .02 * c(1, .62), -.43 + .01 * c(2, .4), .735 - .022 * c(2, .27)]
        C["pegaL"], C["pegaR"] = np.full((T, 1), 400.0), np.full((T, 1), 950.0)
        C["painel"] = np.c_[4 + 2 * c(2, .4), 4 + 2 * c(2, .4)]
        v = (np.c_[1.2 * c(1, .3), 10.5 + 2.0 * c(2, .3), 4 + 0 * f], np.c_[1.0 * c(1, .4), 1.5 + 1.2 * c(2, .3), 0 * f])
        return self._ciclo(C, v, folga_p=.05, folga_ang=5)

    def hit(self):
        """A capa leva o golpe: ele some debaixo dela, recua meio passo e volta."""
        T = 28
        C = Canais(T, dict(PARADO, cab_p=(0, 0, 0)))
        x, y = PARADO["peR"]
        C.chaves("quadril", [(1, None), (3, (0, .035, -.066)), (6, (0, .062, -.092)), (9, (0, .058, -.088)), (15, (0, .022, -.052)), (21, None), (28, None)])
        C.chaves("quadril_r", [(1, None), (3, (-3, 0, -3)), (6, (4, 0, -5)), (10, (4, 0, -4)), (17, (1, 0, 0)), (23, None), (28, None)])
        C.chaves("sp0", [(1, None), (3, (6, 0, -2)), (6, (10, 0, -3)), (10, (9, 0, -2)), (19, None), (28, None)])
        C.chaves("sp1", [(1, None), (4, (8, 0, -5)), (7, (12, 0, -6)), (11, (11, 0, -5)), (19, None), (28, None)])
        C.chaves("sp2", [(1, None), (4, (6, 0, -5)), (7, (9, 0, -6)), (11, (8, 0, -5)), (19, None), (28, None)])
        C.chaves("cab_p", [(1, (0, 0, 0)), (2, (0, 0, -.006)), (5, (0, -.004, -.026)), (10, (0, -.004, -.025)), (18, (0, 0, 0)), (28, (0, 0, 0))])
        C.chaves("pesc", [(1, None), (3, (3, 0, 5)), (6, (8, 0, 6)), (11, (8, 0, 6)), (21, None), (28, None)])
        C.chaves("cabeca", [(1, None), (3, (-14, 0, 0)), (6, (-7, 0, 2)), (11, (-8, 0, 2)), (17, (-11, 0, 0)), (23, None), (28, None)])
        C.chaves("ombL", [(1, None), (4, (0, 1, -9)), (10, (0, 2, -9)), (19, None), (28, None)])
        C.chaves("ombR", [(1, None), (4, (0, 4, 2)), (10, (0, 4, 2)), (19, None), (28, None)])
        C.chaves("peR", [(1, None), (2, None), (6, (x - .005, y + .15)), (13, (x - .005, y + .15)), (18, None), (28, None)])
        C.chaves("altR", [(1, 0), (2, 0), (4, .035), (7, 0), (12, 0), (15, .035), (19, 0), (28, 0)])
        C.chaves("incR", [(1, 0), (2, 0), (4, -12), (7, -16), (11, -14), (15, 6), (19, 0), (28, 0)])
        C.chaves("incL", [(1, 0), (3, 8), (6, 0), (28, 0)])
        p0 = np.array(PARADO["p600"])
        C.chaves("p600", [(1, None), (5, p0 + (-.012, .012, -.028)), (10, p0 + (-.012, .012, -.028)), (19, None), (28, None)])
        C.chaves("el", [(1, None), (6, PARADO["el"] - 6), (10, PARADO["el"] - 6), (19, None), (28, None)])
        costura(C, self._idle(), 4, 11)
        print("  alcance:", alcance(self.c, C, .528, pontas=10).round(1))
        b = self._tudo(C, 10, entra=5, folga_p=.05, folga_ang=5)
        M, rel, _ = self._molas_fundidas(C, b, 3, 10)
        return M, rel

    def spawn(self):
        """Nasce no tempo do `summon` do dono: campainha 13, escuta até 28, chamado 39, puxões 48 e 62, fim 90."""
        T = 90
        C = Canais(T, dict(PARADO, cab_p=(0, 0, 0)))
        q0 = PARADO["quadril"][2]
        topo = self.c.m.V[np.unique(self.c.m.F[self.c.m.peca["Head"]])][:, 2].max() + q0 - .012     # alto do crânio no parado
        r = lambda alto: q0 - topo + alto                                              # noqa: E731  quadril para o alto do crânio ficar em `alto`
        C.chaves("quadril", [(1, (0, .13, r(.030))), (12, (0, .13, r(.030))), (16, (0, .13, r(.041))), (28, (0, .13, r(.037))), (35, (0, .13, r(.036))), (39, (0, .13, r(.022))),
                             (44, (0, .14, r(.42))), (47, (0, .15, r(.585))), (49, (0, .15, r(.575))), (53, (0, .16, r(.76))), (56, (0, .165, r(.95))), (59, (0, .11, r(1.22))),
                             (62, (0, .035, q0 - .040)), (65, (0, .005, q0 + .004)), (70, (0, 0, q0 - .008)), (78, None), (90, None)])
        C.chaves("cab_p", [(1, (0, 0, 0)), (39, (0, 0, 0)), (45, (0, .006, -.10)), (48, (0, .006, -.09)), (55, (0, 0, 0)), (90, (0, 0, 0))])
        C.chaves("quadril_r", [(1, (0, 0, 0)), (44, (2, 0, 0)), (50, (6, 0, 6)), (56, (14, 3, 7)), (60, (12, -2, -4)), (65, (1, 0, -3)), (69, (0, 0, -5)), (73, (0, 0, 5)), (77, (0, 0, -2)), (82, None), (90, None)])
        C.chaves("sp0", [(1, (3, 0, 0)), (46, (4, 0, 0)), (55, (7, 0, 2)), (61, (7, 0, -2)), (67, (3, 0, 0)), (76, None), (90, None)])
        C.chaves("sp1", [(1, (3, 0, 0)), (46, (4, 0, 0)), (55, (6, 0, 2)), (62, (7, 0, -2)), (68, (3, 0, 0)), (77, None), (90, None)])
        C.chaves("sp2", [(1, (2, 0, 0)), (46, (4, 0, 0)), (55, (5, 0, 5)), (62, (6, 0, -4)), (66, (3, 0, 0)), (70, (2, 0, -16)), (74, (3, 0, 13)), (78, (4, 0, -9)), (83, (4, 0, -1)), (88, None), (90, None)])
        C.chaves("pesc", [(1, (4, 0, 0)), (14, (4, 0, 0)), (18, (2, 5, 8)), (28, (2, 5, 12)), (38, (4, 0, 2)), (47, (4, 0, 0)), (56, (-2, 0, -4)), (63, (4, 0, 2)), (70, (5, 0, 8)), (75, (5, 0, 0)), (81, (6, 0, 9)), (88, None), (90, None)])
        C.chaves("cabeca", [(1, (-4, 0, 0)), (14, (-4, 0, 0)), (18, (-7, 4, 4)), (28, (-6, 4, 6)), (38, (-2, 0, 0)), (47, (4, 0, 0)), (56, (-10, 0, -4)), (64, (-6, 0, 2)), (90, None)])
        # pés: saem da terra um de cada vez e plantam
        x = PARADO["peL"]
        fora = lambda a: a                                                             # noqa: E731
        C.chaves("altL", [(1, -1.75), (39, -1.75), (47, -1.10), (53, -.68), (56, -.17), (58, .05), (60, 0), (90, 0)])
        C.chaves("altR", [(1, -1.75), (39, -1.75), (47, -1.10), (53, -.82), (57, -.46), (60, -.03), (61.5, .05), (63, 0), (90, 0)])
        C.chaves("peL", [(1, None), (53, None), (56, (x[0] - .02, x[1] + .03)), (60, None), (90, None)])
        C.chaves("peR", [(1, None), (56, None), (60, (-x[0] + .02, x[1] + .06)), (63, None), (90, None)])
        C.chaves("incL", [(1, -20), (53, -25), (58, 12), (60, 0), (90, 0)])
        C.chaves("incR", [(1, -20), (56, -30), (61.5, 10), (63, 0), (90, 0)])
        # ferramenta: sobe pela terra, passa do ponto e crava; o pé do cabo não sai mais do lugar
        C.chaves("az", [(1, -78), (47, -78), (61, -78), (72, None), (90, None)])
        C.chaves("el", [(1, 70), (45, 70), (51, 68), (58, 66), (62, 62), (72, SUBIDA - 1.5), (78, None), (90, None)])
        d = lambda az, el: ferramenta(np.atleast_1d(az), np.atleast_1d(el), np.zeros(1), np.zeros((1, 3)))[0, :3, 2]  # noqa: E731
        pe = np.array(PARADO["p600"]) - .6 * d(PARADO["az"], PARADO["el"])
        pe[2] = 0
        # crava perto do corpo; já de pé, ergue um palmo e assenta no lugar do parado
        pes = Canais(T, dict(a=(0, 0, 0))).chaves("a", [(1, (-.25, -.05, 0)), (57, (-.25, -.06, 0)), (62, (-.25, -.09, 0)), (66.5, (-.11, -.09, .06)), (71, (0, -.05, 0)), (74, (0, -.05, 0)), (82, (0, 0, 0)), (90, (0, 0, 0))])["a"]
        C["p600"] = np.array([pe + .6 * d(a, e) for a, e in zip(C["az"][:, 0], C["el"][:, 0])]) + (0, 0, .012) + pes
        w = suave(74, 84, np.arange(1, T + 1))[:, None]
        C["p600"] = C["p600"] * (1 - w) + np.array(PARADO["p600"]) * w
        fundo = Canais(T, dict(a=0)).chaves("a", [(1, -1), (40, -1), (44, -.80), (47, -.36), (49.5, .07), (50.5, .065), (52, 0), (90, 0)])["a"][:, 0]
        _, Ma = self.c.corpo(C)
        ponta = apl(Ma, self.c.K.cabo_loc)[..., 2].max(1)                              # a ferramenta começa inteira abaixo do chão
        C["p600"][:, 2] = Ma[:, 2, 3] - (ferramenta(C["az"][:, 0], C["el"][:, 0], C["giro"][:, 0], C["p600"])[:, 2, 3] - C["p600"][:, 2]) + fundo * (ponta[0] + .05)
        C["arma_livre"] = 1 - suave(48.5, 52, np.arange(1, T + 1))[:, None]
        # as mãos sobem pelo cabo, uma de cada vez: ele se puxa por ela
        C.chaves("pegaL", [(1, 1050), (41, 1050), (49, 400), (55, 420), (59, 720), (62, 760), (66, 940), (72, None), (90, None)])
        C.chaves("pegaR", [(1, 1180), (50, 1000), (60, 1000), (66, 1080), (72, None), (90, None)])
        ab = lambda *k: Canais(T, dict(a=0)).chaves("a", list(k))["a"]                   # noqa: E731
        # a mão direita fica solta: empurra a terra e só depois sobe para o cabo
        C["livreR"] = ab((1, 1), (57, 1), (63, 0), (90, 0))
        C["poseR"] = Canais(T, dict(a=(24, 12, 30, 20, 0))).chaves("a", [(1, (12, 5, 20, 20, 0)), (47, (12, 5, 20, 20, 0)), (52, (34, 14, 42, 0, -30)), (56, (30, -6, 26, 0, -30)), (61, (22, 24, 66, 20, 0)), (90, (22, 24, 66, 20, 0))])["a"]
        C["solta"] = np.c_[ab((1, 0), (55, 0), (57, 16), (59, 0), (62, 0), (64, 14), (66, 0), (90, 0)), ab((1, 34), (56, 34), (60, 26), (63, 0), (90, 0))]
        costura(C, self._idle(), 0, 8)
        # a capa segue o giro dos ombros com 4 quadros de atraso
        g = C["sp2"][:, 2] + C["sp1"][:, 2]
        at = np.interp(np.arange(T) - 4, np.arange(T), gauss(g[:, None], .8)[:, 0])
        j = suave(63, 68, np.arange(1, T + 1)) * (1 - suave(82, 89, np.arange(1, T + 1)))
        C["capa"] = C["capa"] + np.c_[np.zeros(T), np.zeros(T), np.clip(at - g, -8, 8) * j]
        abre = np.abs(np.gradient(at)) * 1.6
        C["painel"] = C["painel"] + (np.clip(gauss(abre[:, None], 1.0), 0, 14) * j[:, None]) + np.array([12.0, 14.0]) * ab((1, 0), (46, 0), (50, 1), (60, 1.15), (65, 0), (90, 0))      # folga para os antebraços ao sair da terra
        b = self._tudo(C, 10, entra=0, folga_p=.05, folga_ang=5)
        M, rel, mo = self._molas_fundidas(C, b, 0, 10)
        # o cotovelo esquerdo sobe para puxar o cabo: o painel vai à frente dele
        lev = eixo_ang((-1, 0, 0), 38 * ab((1, 0), (46, 0), (49, 1), (59, 1), (64, 0), (90, 0))[:, 0])
        M["sec_capa_E"] = M["sec_capa"] @ em_volta(lev, self.c.m.cab["sec_capa_E"]) @ np.linalg.inv(M["sec_capa"]) @ M["sec_capa_E"]
        # fechada como touça até o puxão 48; então abre e vira ombros
        f = 1 - ab((1, 0), (46, 0), (51, 1), (90, 1))[:, 0]
        f = np.clip(f, 0, 1)
        m = self.c.m
        for n, s in (("sec_capa_E", 1), ("sec_capa_D", -1), ("sec_capa_T", 0)):
            R = (np.linalg.inv(M["sec_capa"]) @ M[n])[:, :3, :3]
            F = eixo_ang((0, -1, 0), np.array([-16.0 * s]))[0] if s else eixo_ang((1, 0, 0), np.array([-16.0]))[0]
            M[n] = M["sec_capa"] @ em_volta(slerp(R, np.broadcast_to(F, R.shape), f), m.cab[n])
        return M, rel

    def death(self):
        return morte(self)


# ==========================================================================
# Morte: as juntas soltam de baixo para cima
# ==========================================================================
G9 = 9.81


def cai(V, R0, c0, v0, t0, Rf, cf, T, g=G9, e=.24, tomba=9.0, eixo=(.6, .8, 0), voltas=2, base_z=0.0, desliza=.6, antes=None):
    """Queda de um corpo rígido desenhada: cai com a gravidade, bate, dá um ou dois quiques baixos, balança em
    volta do ponto de apoio e para na pose (Rf, cf). V = vértices em relação ao centro. Devolve R e c por quadro
    (0..T-1, em quadros a partir de t0 = 0)."""
    q = np.arange(T) - t0
    s = np.maximum(q, 0) / FPS
    e_ = nrm(np.array(eixo, float))
    zmin = lambda R: -(V @ R.T)[:, 2].min()  # noqa: E731
    Rc = eixo_ang(e_, tomba) @ Rf                                     # encosta torto, e o balanço corrige
    h1 = base_z + zmin(Rc)
    disc = v0[2] ** 2 + 2 * g * max(c0[2] - h1, .001)
    tq = (v0[2] + math.sqrt(disc)) / g                                    # instante do baque
    vi = math.sqrt(disc)
    hops, t, v = [], tq, vi
    for _ in range(voltas):
        v *= e
        hops.append((t, v))
        t += 2 * v / g
        e *= .8
    fim = t
    R, c = np.zeros((T, 3, 3)), np.zeros((T, 3))
    alvo_xy = np.array(cf[:2], float)
    for i in range(T):
        x = s[i]
        if x <= tq:
            f = x / tq
            f = f * (.55 + .45 * f)                                             # o giro pega velocidade na queda
            R[i] = slerp(R0[None], Rc[None], [f])[0]
            z = c0[2] + v0[2] * x - .5 * g * x * x
            c[i, 2] = max(z, base_z + zmin(R[i]))
        else:
            u = x - tq
            am = tomba * math.exp(-u * 5.2) * math.cos(u * 15.5)                    # balança e assenta
            am *= 1 - float(suave(.55, .95, u))
            R[i] = eixo_ang(e_, am) @ Rf
            z = 0.0
            for th, vh in hops:
                k = x - th
                if 0 <= k <= 2 * vh / g:
                    z = vh * k - .5 * g * k * k
            c[i, 2] = base_z + zmin(R[i]) + z
        f = min(x / tq, 1.0)
        k = 1 - desliza * .35 * (1 - (1 - math.exp(-max(x - tq, 0) * 6)))
        c[i, :2] = c0[:2] + (alvo_xy - c0[:2]) * f * (k if x > tq else 1 - desliza * .35)
    return R, c, tq * FPS + t0, fim * FPS + t0


class Bala:
    """Corpos rígidos no Bullet do Blender: cada osso é um casco convexo; os guiados seguem as matrizes dadas."""

    def __init__(self, cena: Cena, T):
        import bpy as B
        self.c, self.T, self.corpos, self.B = cena, T, {}, B
        B.ops.wm.read_factory_settings(use_empty=True)
        s = B.context.scene
        s.render.fps = FPS
        s.frame_start, s.frame_end = 1, T
        B.ops.rigidbody.world_add()
        w = s.rigidbody_world
        w.substeps_per_frame, w.solver_iterations = 24, 40
        w.point_cache.frame_start, w.point_cache.frame_end = 1, T
        self.s = s

    def _obj(self, nome, V, F=()):
        me = self.B.data.meshes.new(nome)
        me.from_pydata([tuple(v) for v in V], [], [tuple(int(x) for x in f) for f in F])
        o = self.B.data.objects.new(nome, me)
        self.s.collection.objects.link(o)
        self.B.context.view_layer.objects.active = o
        for x in self.B.context.selected_objects:
            x.select_set(False)
        o.select_set(True)
        self.B.ops.rigidbody.object_add(type="ACTIVE")
        return o

    def fixo(self, nome, V, F, grupos, atrito=.8, quique=.1):
        o = self._obj(nome, V, F)
        r = o.rigid_body
        r.type, r.collision_shape, r.friction, r.restitution = "PASSIVE", "MESH", atrito, quique
        r.use_margin, r.collision_margin = True, .001
        r.collision_collections = [i in grupos for i in range(20)]
        return o

    def corpo(self, ch, ossos, massa, M, solta, grupos=(0,), atrito=.7, quique=.18, lin=.06, ang=.25):
        """M (T,4,4) = trajeto guiado até o quadro `solta`; daí em diante, física."""
        m = self.c.m
        ids = np.unique(np.concatenate([m.F[m.peca[o]].ravel() for o in ossos]))
        V = m.V[ids]
        cm = (V.min(0) + V.max(0)) / 2 * .5 + V.mean(0) * .5
        from scipy.spatial import ConvexHull
        h = ConvexHull(V)
        o = self._obj(ch, V[h.vertices] - cm)
        r = o.rigid_body
        r.collision_shape, r.mass, r.friction, r.restitution = "CONVEX_HULL", massa, atrito, quique
        r.linear_damping, r.angular_damping = lin, ang
        r.use_margin, r.collision_margin = True, .001
        r.collision_collections = [i in grupos for i in range(20)]
        r.use_deactivation = True
        r.deactivate_linear_velocity, r.deactivate_angular_velocity = .05, .10
        o.rotation_mode = "QUATERNION"
        k = min(solta, self.T)
        X = M[:k] @ afim(np.eye(3)[None], cm[None])
        qs = quat(X[:, :3, :3])
        for i in range(k):
            o.location, o.rotation_quaternion = X[i, :3, 3], qs[i]
            o.keyframe_insert("location", frame=i + 1)
            o.keyframe_insert("rotation_quaternion", frame=i + 1)
        if solta < self.T:
            r.kinematic = True
            r.keyframe_insert("kinematic", frame=max(solta - 1, 1))
            r.kinematic = False
            r.keyframe_insert("kinematic", frame=solta)
        else:
            r.kinematic = True
        self.corpos[ch] = (o, cm, ossos)
        return o

    def guiado(self, ch, ossos, M, grupos=(0,), atrito=.7):
        """Corpo que só empurra: malha inteira, com trajeto dado do começo ao fim."""
        m = self.c.m
        F = np.concatenate([m.F[m.peca[o]] for o in ossos])
        ids, inv = np.unique(F, return_inverse=True)
        cm = m.V[ids].mean(0)
        o = self.fixo(ch, m.V[ids] - cm, inv.reshape(-1, 3), grupos, atrito)
        o.rigid_body.kinematic = True
        o.rotation_mode = "QUATERNION"
        X = M @ afim(np.eye(3)[None], cm[None])
        qs = quat(X[:, :3, :3])
        for i in range(self.T):
            o.location, o.rotation_quaternion = X[i, :3, 3], qs[i]
            o.keyframe_insert("location", frame=i + 1)
            o.keyframe_insert("rotation_quaternion", frame=i + 1)
        self.corpos[ch] = (o, cm, ossos)

    def junta(self, a, b, p, quebra, tipo="POINT"):
        """Junta de ponto entre dois corpos até o quadro `quebra`; p no mundo, no quadro 1."""
        e = self.B.data.objects.new(f"j_{a}_{b}", None)
        self.s.collection.objects.link(e)
        e.location = p
        self.B.context.view_layer.objects.active = e
        self.B.ops.rigidbody.constraint_add(type=tipo)
        k = e.rigid_body_constraint
        k.object1, k.object2, k.disable_collisions = self.corpos[a][0], self.corpos[b][0], True
        k.enabled = True
        k.keyframe_insert("enabled", frame=max(quebra - 1, 1))
        k.enabled = False
        k.keyframe_insert("enabled", frame=quebra)

    def rodar(self):
        out = {k: np.zeros((self.T, 4, 4)) for k in self.corpos}
        for f in range(1, self.T + 1):
            self.s.frame_set(f)
            for k, (o, cm, _) in self.corpos.items():
                out[k][f - 1] = np.array(o.matrix_world) @ afim(np.eye(3)[None], -cm[None])[0]
        return out


def _tubo(r, h, n=28, p=(0, 0), dentro=False):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    c = np.c_[p[0] + r * np.cos(a), p[1] + r * np.sin(a)]
    V = np.r_[np.c_[c, np.full(n, -.02)], np.c_[c, np.full(n, h)]]
    F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return V, [f[::-1] for f in F] if dentro else F


CENTRO = np.array([0.0, -.05])                                                  # onde ficam o crânio e o furo da gola


CEL = .014                                                                          # célula do mapa de alturas (m)


class CapaSolta:
    """A capa como 13 números: gola (3), giro (3), painéis E e D (lado, frente), costas (1), linho (2)."""

    def __init__(self, m: Modelo):
        self.m = m
        w = np.array([(a, b, 3 - a - b) for a in range(4) for b in range(4 - a)]) / 3
        f = np.concatenate([m.peca["capa"], m.peca["pontas"]])
        F = m.F[f]
        self.V = np.einsum("kq,fqi->fki", w, m.V[F]).reshape(-1, 3)
        self.W = np.einsum("kq,fqi->fki", w, m.W[F]).reshape(-1, m.W.shape[1])
        self.linho = np.repeat(np.arange(len(F)) >= len(m.peca["capa"]), len(w))
        self.V, self.W, self.linho = self.V[::3], self.W[::3], self.linho[::3]
        self.os = [n for n in ("sec_capa", "sec_capa_E", "sec_capa_D", "sec_capa_T", "sec_linho")]
        self.iw = [self.W[:, m.ossos.index(n)][:, None] for n in self.os]
        self.Vh = np.c_[self.V, np.ones(len(self.V))]

    def matrizes(self, q):
        """q (T, 13) -> matrizes descanso -> mundo dos cinco ossos."""
        q = np.atleast_2d(q)
        c = self.m.cab
        R = rot(q[:, 3:6])
        G = afim(R, q[:, :3] - (R @ c["sec_capa"]))
        pn = lambda a, s: eixo_ang((-1, 0, 0), a[:, 1]) @ eixo_ang((0, -1, 0), s * a[:, 0])  # noqa: E731
        return {"sec_capa": G, "sec_capa_E": G @ em_volta(pn(q[:, 6:8], 1), c["sec_capa_E"]), "sec_capa_D": G @ em_volta(pn(q[:, 8:10], -1), c["sec_capa_D"]),
                "sec_capa_T": G @ em_volta(eixo_ang((1, 0, 0), q[:, 10]), c["sec_capa_T"]),
                "sec_linho": G @ em_volta(eixo_ang((0, 1, 0), q[:, 12]) @ eixo_ang((1, 0, 0), q[:, 11]), c["sec_linho"])}

    def pontos(self, q):
        Ms = self.matrizes(q)
        return sum(w * (self.Vh @ Ms[n][0].T)[:, :3] for n, w in zip(self.os, self.iw))

    def viola(self, q, topo, com_linho=True, folga=.007):
        """Quanto (m) a capa está abaixo dos ossos (mapa `topo`) ou do chão, por ponto amostrado."""
        p = self.pontos(q)
        i = np.clip(((p[:, :2] + 1) / CEL).astype(int), 0, topo.shape[0] - 1)
        h = topo[i[:, 0], i[:, 1]] + folga
        v = np.maximum(h - p[:, 2], 0)
        if not com_linho:
            v = np.where(self.linho, 0, v)
        return v


def mapa_topo(m, M, t, ossos):
    """Altura máxima dos ossos em cada célula do chão (alargada de uma célula)."""
    n = int(2 / CEL) + 1
    T = np.full((n, n), 0.0)
    w = np.array([(a, b, 4 - a - b) for a in range(5) for b in range(5 - a)]) / 4
    for o in ossos:
        F = m.F[m.peca[o]]
        k = P + o
        V = m.V @ M[k][t][:3, :3].T + M[k][t][:3, 3]
        p = np.einsum("kq,fqi->fki", w, V[F]).reshape(-1, 3)
        i = np.clip(((p[:, :2] + 1) / CEL).astype(int), 0, n - 1)
        np.maximum.at(T, (i[:, 0], i[:, 1]), p[:, 2])
    from scipy.ndimage import maximum_filter
    return maximum_filter(T, footprint=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]]))


def capa_cai(A, M, q0):
    """Do quadro q0 em diante a capa se solta das costelas, cai freada pelo ar, abre e pousa sobre os ossos.
    Um passo por subquadro: prevê com gravidade, freio e molas, e corrige pelo menor desvio que tira a capa de
    dentro dos ossos e do chão."""
    m, T = A.c.m, len(M["sec_arma"])
    K = CapaSolta(m)
    ossos = [o for o in m.peca if o not in ("capa", "linho", "pontas", "sec_arma", "Head", "Neck") and "sec_" not in o]
    corpo = [o for o in ossos if "Arm" not in o and "Hand" not in o]                       # no começo os braços ainda saem de baixo da capa
    i0 = q0 - 1

    def estado(t):
        G = M["sec_capa"][t]
        e = deg(np.array(Matrix(G[:3, :3].tolist()).to_euler("XYZ")))
        return np.r_[(G @ np.r_[m.cab["sec_capa"], 1])[:3], e, np.zeros(7)]
    q = np.zeros((T, 13))
    for t in range(i0 + 1):
        q[t] = estado(t)
    # painéis, costas e linho enquanto a capa está vestida: o ar da queda levanta um pouco
    cai_v = np.gradient(q[:i0 + 1, 2]) * FPS
    ar = gauss(np.clip(-cai_v / 4.2, 0, 1)[:, None], 1.2)[:, 0]
    ar = np.interp(np.arange(i0 + 1) - 2, np.arange(i0 + 1), ar)
    pose0 = {l: Corpo.painel_do_braco(np.array([[0, 0, -1.]]), LADOS[l]) for l in LADOS}
    lat0 = np.array([2.0, 5.0, 2.0, 5.0, 0.0, -3.0, 0.0])
    aberto = np.array([24.0, 2.0, 24.0, 2.0, 22.0, -30.0, 0.0])
    q[:i0 + 1, 6:] = lat0 + ar[:, None] * (aberto - lat0)
    # começo igual ao parado: usa as matrizes de lá e mistura em 6 quadros
    Mi = {n: M[n].copy() for n in K.os}
    hc = m.V[np.unique(m.F[m.peca["Head"]])]
    hc = (hc.min(0) + hc.max(0)) / 2
    cab_xy = apl(M[P + "Head"], hc)[:, 0, :2]
    x, v = q[i0].copy(), (q[i0] - q[i0 - 1]) * FPS
    v[:3] *= .55
    esc = np.array([.01, .01, .006, 4, 4, 4, 5, 6, 5, 6, 4, 5, 5.])             # quanto cada número cede ao contato
    sub, dt = 2, 1 / FPS / 2
    fim = np.array([CENTRO[0], CENTRO[1] - .0, 0, 3, 0, 4, 24, 5, 24, 5, 22, -58, 3.])
    for t in range(i0 + 1, T):
        topo = mapa_topo(m, M, t, ossos if t > i0 + 9 else corpo)
        for _ in range(sub):
            a = np.zeros(13)
            pousou = float(suave(.62, .36, x[2]))
            a[2] = -G9 * .85 - v[2] * (7.0 - 2 * pousou)
            a[:2] = (cab_xy[t] - x[:2]) * 220 - v[:2] * 26                                   # o furo da gola vai para cima do crânio
            a[3:6] = (fim[3:6] - x[3:6]) * 45 - v[3:6] * 9
            alvo = fim[6:].copy()
            voo = np.clip(-v[2] / 1.0, 0, 1) * (1 - pousou)
            alvo[[0, 2]] += 12 * voo
            alvo[4] += 14 * voo
            a[6:] = (alvo - x[6:]) * 95 - v[6:] * 11
            v = v + a * dt
            pr = x + v * dt
            y = pr.copy()
            for _i in range(7):                                                        # mínimos quadrados amortecidos
                r0 = K.viola(y, topo, t > i0 + 8)
                on = r0 > 0
                if r0.max() < 5e-4:
                    break
                J = np.zeros((on.sum(), 13))
                for k in range(13):
                    d = np.zeros(13)
                    d[k] = esc[k] * .1
                    J[:, k] = (K.viola(y + d, topo, t > i0 + 8)[on] - r0[on]) / .1
                w = 1 / .0006
                H = np.eye(13) * .15 + (J.T @ J) * w / max(on.sum(), 1) * 30
                g = ((y - pr) / esc) * .15 + J.T @ r0[on] * w / max(on.sum(), 1) * 30
                y = y - np.clip(np.linalg.solve(H, g), -1.2, 1.2) * esc
            v = np.where(np.abs(y - pr) > 1e-9, (y - x) / dt * .55, v)
            y[2] = min(y[2], x[2] + .0004)                                                 # pano solto só desce
            y[[6, 8, 10]] = np.minimum(y[[6, 8, 10]], (34, 34, 36))                          # painel não vira prancha
            x = y
        q[t] = x
    # assenta: tira o tremido e para de vez no fim
    i1 = i0 + 8
    q[i1:] = gauss(q[i1:], 1.3)
    par = q[54]                                                                       # mais abaixo a gola cortaria o crânio
    w = suave(42, 72, np.arange(T))[:, None]
    q = q * (1 - w) + par * w
    # o alisado não pode voltar para dentro dos ossos: ergue a gola o que faltar, com caminho liso
    falta = np.array([0.0 if t <= i0 else np.sort(K.viola(q[t], mapa_topo(m, M, t, ossos if t > i0 + 9 else corpo), t > i0 + 8, .004))[-12] for t in range(T)])
    print(f"  capa: falta depois de alisar até {falta.max() * 1000:.1f} mm; gola no fim a z {q[-1, 2] * 1000:.0f} mm, painéis {q[-1, 6]:.0f}/{q[-1, 8]:.0f}, costas {q[-1, 10]:.0f}, linho {q[-1, 11]:.0f}")
    q[:, 2] += gauss(np.maximum(falta, gauss(falta[:, None], 2)[:, 0])[:, None], 1.5)[:, 0]
    # o linho chega ao piso antes da capa: a ponta dobra para fora em vez de entrar no chão
    lin = np.concatenate([m.V[np.unique(m.F[m.peca[k]])] for k in ("linho", "pontas")])
    X = K.matrizes(q)
    abre = np.zeros(T)
    for t in range(6, T):
        for d in range(0, 60, 2):
            qq = q[t:t + 1].copy()
            qq[:, 11] -= d
            G = K.matrizes(qq)["sec_linho"][0]
            L = lin @ G[:3, :3].T + G[:3, 3]
            eixo = M["sec_arma"][t] @ m.rest["sec_arma"]                               # e pousa por cima do cabo caído
            o, u = eixo[:3, 3], eixo[:3, 2]
            h = np.linalg.norm(u[:2])
            lado = ((L - o)[:, 0] * u[1] - (L - o)[:, 1] * u[0]) / max(h, 1e-6)
            perto = np.abs(lado) < .022
            cz = o[2] + ((L - o)[:, :2] @ u[:2]) / max(h * h, 1e-6) * u[2]
            if L[:, 2].min() > .004 and (h < .9 or not perto.any() or (L[perto, 2] - cz[perto]).min() > .020):
                break
        abre[t] = d
    abre = np.max([np.roll(abre, i) * (1 - abs(i) * .12) for i in range(-4, 5)], axis=0)
    q[:, 11] -= gauss(abre[:, None], 1.2)[:, 0]
    X = K.matrizes(q)
    ent = 1 - suave(0, 8, np.arange(T))
    for n in K.os:
        if n == "sec_capa":
            M[n] = X[n]
            continue
        rel_i = np.linalg.inv(Mi["sec_capa"][0]) @ Mi[n][0]
        rel = np.linalg.inv(X["sec_capa"]) @ X[n]
        Rm = slerp(rel[:, :3, :3], np.broadcast_to(rel_i[:3, :3], (T, 3, 3)), ent)
        M[n] = X["sec_capa"] @ em_volta(Rm, m.cab[n])
    A._capa_q = q
    return q


def morte(A, T=86):
    """death: devolve M. Bacia, costelas, crânio e capa têm queda desenhada (`cai`); pernas, braços, vértebras,
    pés e ferramenta são física de verdade, soltos junta por junta."""
    cena, m = A.c, A.c.m
    idle = A._idle()
    if not hasattr(A, "_molas_idle"):
        A.idle_loop()
    C = Canais(T, PARADO)
    quedaz = lambda q, t0, z0, zf: max(z0 - .5 * G9 * (max(q - t0, 0) / FPS) ** 2, zf)  # noqa: E731
    t0, zf = 7.0, -.875
    z = np.array([quedaz(q, t0, -.052, zf) for q in range(1, T + 1)])
    tb = t0 + FPS * math.sqrt(2 * (-.052 - zf) / G9)                                 # o tronco bate na bacia caída
    u = np.maximum(np.arange(1, T + 1) - tb, 0) / FPS
    z += .018 * np.sin(np.minimum(u * 11, np.pi)) * (u > 0)
    ini = Canais(T, dict(a=0)).chaves("a", [(1, 0), (7, 1), (T, 1)])["a"][:, 0]
    z = np.where(np.arange(1, T + 1) <= 7, -.0353 + (-.052 + .0353) * ini, z)
    C["quadril"] = np.c_[.0 * z, .012 * ini, z]
    C.chaves("quadril_r", [(1, None), (8, (3, 0, 0)), (18, (2, 2, 4)), (T, (2, 2, 4))])
    C.chaves("sp1", [(1, None), (8, (7, 0, -2)), (17, (3, 1, -2)), (22, (10, 2, -3)), (28, (9, 2, -3)), (T, (9, 2, -3))])
    C.chaves("sp2", [(1, None), (8, (6, 0, -2)), (17, (2, 1, 0)), (22, (10, 3, 0)), (28, (9, 3, 0)), (T, (9, 3, 0))])
    C.chaves("pesc", [(1, None), (8, (10, 1, 5)), (17, (0, 2, 3)), (22, (14, 4, 2)), (28, (10, 4, 2)), (T, (10, 4, 2))])
    C.chaves("cabeca", [(1, None), (8, (2, 2, 0)), (17, (-8, 2, 0)), (22, (10, 4, 0)), (28, (6, 4, 0)), (T, (6, 4, 0))])
    C.chaves("solta", [(1, (0, 0)), (3, (0, 0)), (9, (42, 42)), (T, (46, 46))])
    costura(C, idle, 7, 0)
    b = {l: np.tile(A._bracos_idle[l][0], (T, 1)) for l in LADOS}
    M, rel, mo = cena.montar(C, b, {"T": np.tile(A._molas_idle["T"][:1], (T, 1)), "L": np.tile(A._molas_idle["L"][:1], (T, 1))})
    R = {}
    ombro_rel = {l: np.linalg.inv(M[P + "Spine2"]) @ M[P + l + "Shoulder"] for l in LADOS}
    # --- quedas desenhadas ------------------------------------------------------------
    g_ = lambda *r: rot(np.array([r], float))[0]  # noqa: E731

    def peca(osso, ossos, q0, Rf, xy, **kw):
        ids = np.unique(np.concatenate([m.F[m.peca[o]].ravel() for o in ossos]))
        V = m.V[ids]
        cm = V.mean(0)
        X = M[P + osso] @ afim(np.eye(3)[None], cm[None])
        i = q0 - 1
        v0 = (X[i, :3, 3] - X[i - 1, :3, 3]) * FPS
        Rr, cr, tb, te = cai(V - cm, X[i, :3, :3], X[i, :3, 3], v0, i, Rf, xy, T, **kw)
        Y = afim(Rr, cr) @ afim(np.eye(3)[None], -cm[None])
        M[P + osso] = np.concatenate([M[P + osso][:i], Y[i:]])
        print(f"  {osso}: solta {q0}, bate {tb + 1:.1f}, para {te + 1:.1f}")
        return tb
    peca("Hips", ["Hips"], 11, g_(80, 6, 24), (.12, -.17), tomba=10, e=.20)
    peca("Spine2", ["Spine2"], 24, g_(-88, 8, 10), (-.015, .165), g=6.0, tomba=8, e=.20, eixo=(.3, 1, 0))
    peca("Neck", ["Neck"], 25, g_(75, 30, 40), (-.13, -.02), tomba=16)
    peca("Head", ["Head"], 26, g_(-4, 3, 6), tuple(CENTRO), tomba=9, e=.16, base_z=.03, eixo=(1, .5, 0))
    peca("Spine", ["Spine"], 19, g_(80, 20, 70), (.15, .04), tomba=14, e=.2)
    peca("Spine1", ["Spine1"], 22, g_(70, -30, -50), (-.16, .05), tomba=14, e=.2)
    # a ferramenta fica de pé um instante e tomba para a frente e para a direita dele, girando no pé do cabo
    pe = cena.K.cabo_loc[cena.K.cabo_loc[:, 2].argmin()]
    pe = (M["sec_arma"] @ m.rest["sec_arma"] @ np.r_[pe, 1])[0, :3]
    q = np.maximum(np.arange(1, T + 1) - 4, 0)
    Mt = em_volta(eixo_ang((.35, -.84, .35), .62 * q * (q + 1) / 2), pe)
    Mt[:, 1, 3] -= .0011 * q * (q + 1) / 2
    M["sec_arma"] = Mt @ M["sec_arma"]
    # --- física: pernas, pés, braços, vértebras soltas, ferramenta -----------------------
    # O tombo é caótico: roda algumas variantes (só muda o amortecimento do giro dos braços) e fica com a que deixa
    # os braços debaixo da capa e o monte baixo.
    def fisica(var):
        B = Bala(cena, T)
        B.fixo("chao", [(-3, -3, 0), (3, -3, 0), (3, 3, 0), (-3, 3, 0)], [(0, 1, 2, 3)], (0, 2, 3), .85, .15)
        B.fixo("parede", *_tubo(.40, .5, p=CENTRO, dentro=True), (1, 2), .2, .05)
        B.fixo("miolo", *_tubo(.085, .5, 16, p=CENTRO), (1,), .1, .05)
        solta_perna, joelho_q, solta_braco, ombro_q, punho_q = 7, 14, 6, 25, 22
        for l in LADOS:
            B.corpo(l + "Foot", [l + "Foot", l + "ToeBase"], .7, M[P + l + "Foot"], 9, (0, 1, 7), ang=.5)
            B.corpo(l + "Leg", [l + "Leg"], 1.8, M[P + l + "Leg"], solta_perna, (0, 1, 7), ang=.25 + .06 * abs(var))
            B.corpo(l + "UpLeg", [l + "UpLeg"], 2.4, M[P + l + "UpLeg"], solta_perna + 1, (0, 1, 7), ang=.25 + .06 * abs(var))
            B.corpo(l + "Arm", [l + "Arm"], 1.0, M[P + l + "Arm"], solta_braco, (2,), ang=.4 + .05 * var, atrito=.45)
            B.corpo(l + "ForeArm", [l + "ForeArm"], .8, M[P + l + "ForeArm"], solta_braco, (2,), ang=.4 + .05 * var, atrito=.45)
            dedos = [k for k in m.peca if k.startswith(l + "Hand")]
            B.corpo(l + "Hand", dedos, .5, M[P + l + "Hand"], solta_braco, (2,), ang=.5)
        B.corpo("Spine2", ["Spine2"], 5, M[P + "Spine2"], T + 1, (4,))
        B.guiado("Hips", ["Hips"], M[P + "Hips"], (6,))
        B.corpo("arma", ["sec_arma"], 2.6, M["sec_arma"], 9, (3,), atrito=.9, ang=.3)
        c = m.cab
        for l in LADOS:
            pt = lambda o, n: apl(M[P + l + o], c[P + l + n])[0, 0]  # noqa: E731
            B.junta("Hips", l + "UpLeg", pt("UpLeg", "UpLeg"), 17 + (l == "Left"))
            B.junta(l + "Leg", l + "Foot", pt("Leg", "Foot"), T + 5)
            B.junta(l + "UpLeg", l + "Leg", pt("UpLeg", "Leg"), joelho_q + (l == "Left") * 2)
            B.junta("Spine2", l + "Arm", pt("Shoulder", "Arm"), ombro_q + (l == "Left") * 2)
            B.junta(l + "Arm", l + "ForeArm", pt("Arm", "ForeArm"), ombro_q + 2)
            B.junta(l + "ForeArm", l + "Hand", pt("ForeArm", "Hand"), punho_q + 5)
        return B.rodar()

    def nota(S):
        gola = apl(M["sec_capa"], m.cab["sec_capa"])[:, 0]
        n, omb = 0.0, apl(M[P + "Spine2"], m.cab[P + "LeftArm"])[:, 0, 2]
        for l in LADOS:
            for ch in ("Arm", "ForeArm", "Hand", "UpLeg", "Leg"):
                V = m.pts(l + ch)
                for t in range(9 if ch[-3:] != "Leg" else 19, T):
                    p = V @ S[l + ch][t][:3, :3].T + S[l + ch][t][:3, 3]
                    teto = gola[t, 2] - .06 - .9 * np.linalg.norm(p[:, :2] - gola[t, :2], axis=1) if t < 23 else max(omb[t] + .03, .21)
                    n = max(n, (p[:, 2] - teto).max())
                    if t > 40:
                        n = max(n, np.linalg.norm(p[:, :2] - CENTRO, axis=1).max() - .45)
        return n
    guiados = ("Spine2", "Hips")
    melhor = (9, None, None)
    for var in range(-4, 9):
        S = fisica(var)
        n = nota(S)
        print(f"    variante {var}: {n * 1000:.0f}")
        if n < melhor[0]:
            melhor = (n, var, S)
        if n < .01:
            break
    S = melhor[2]
    print(f"  tombo: variante {melhor[1]}, sobra {melhor[0] * 1000:.0f} mm")
    w = suave(T - 30, T - 12, np.arange(T))
    for k in S:                                                                       # o que ainda rola devagar para de vez
        alvo = S[k][T - 20]
        S[k] = afim(slerp(S[k][:, :3, :3], np.broadcast_to(alvo[:3, :3], (T, 3, 3)), w), S[k][:, :3, 3] * (1 - w[:, None]) + alvo[:3, 3] * w[:, None])
    for k in S:
        if k not in guiados:
            M["sec_arma" if k == "arma" else P + k] = S[k]
    for l in LADOS:
        M[P + l + "ToeBase"] = M[P + l + "Foot"] @ np.linalg.inv(np.array(cena.K.pe(l, C)[0])) @ np.array(cena.K.pe(l, C)[1])
        cena.D.por(l, M, cena.D.valores(l, b[l][:, 1], C["solta"][:, 0]))
    for l in LADOS:
        M[P + l + "Shoulder"] = M[P + "Spine2"] @ ombro_rel[l]
    leve = Modelo(A.trab, "leve")                                                     # nada dentro do chão, nas duas malhas
    for l in LADOS:
        for ch in ("Foot", "Hand", "UpLeg", "Leg", "Arm", "ForeArm"):
            nomes = [k for k in m.peca if k == l + ch or (ch == "Hand" and k.startswith(l + ch)) or (ch == "Foot" and k == l + "ToeBase")]
            z = np.array([min((x.pts(k) @ M[P + k][t][2, :3] + M[P + k][t][2, 3]).min() for k in nomes for x in (m, leve) if len(x.pts(k))) for t in range(T)])
            sobe = np.maximum(-z, 0)
            sobe = np.maximum(sobe, gauss(sobe[:, None], 1.2)[:, 0])
            for k in {P + n for n in nomes} | {P + l + ch}:
                M[k][:, 2, 3] += sobe
    # vértebras e costelas também
    for k in ("Hips", "Spine", "Spine1", "Spine2"):
        z = np.array([min((x.pts(k) @ M[P + k][t][2, :3] + M[P + k][t][2, 3]).min() for x in (m, leve)) for t in range(T)])
        sobe = np.maximum(-z, 0)
        M[P + k][:, 2, 3] += np.maximum(sobe, gauss(sobe[:, None], 1.2)[:, 0])
    capa_cai(A, M, 23)
    np.savez(A.trab / "death_ossos.npz", **M)
    return M, rel


ACOES = {"idle-loop": "idle_loop", "attack": "attack", "death": "death", "spawn": "spawn", "walk-loop": "walk_loop", "run-loop": "run_loop", "hit": "hit"}



def resolver(trab, nomes=None):
    A = Acoes(trab)
    for n in nomes or ACOES:
        M, rel = getattr(A, ACOES[n])()
        np.savez(A.trab / f"{n}.npz", **M)
        print(f"[{n}] {len(M['sec_arma'])} quadros")
        for l in LADOS if n != "death" else ():
            r = rel[l]
            print(f"   {l:5s} torção {r['torce'].min():.0f}..{r['torce'].max():.0f}  dobra {r['dobra'].max():.0f}  lado {r['lat'].min():.0f}..{r['lat'].max():.0f}  frente {r['fr'].min():.0f}..{r['fr'].max():.0f}"
                  f"  cotovelo {r['cot'].min():.0f}..{r['cot'].max():.0f}  sobra {r['sobra'].min():.0f} mm  joelho {r['joelho'].min():.0f}..{r['joelho'].max():.0f}  perna {r['perna'].max():.3f}")


# ==========================================================================
# Medidas (mm), em todos os quadros
# ==========================================================================
from mathutils.bvhtree import BVHTree  # noqa: E402

RAIOS = [Vector(x).normalized() for x in ((.12, .29, .95), (-.31, .2, -.93), (.9, .11, .42), (-.85, -.37, .37), (.21, -.94, .27))]
JUNTAS = [("Head", "Neck"), ("Spine2", "Spine1"), ("Spine1", "Spine"), ("Spine", "Hips")] + [
    (l + a, (l if b != "Hips" else "") + b) for l in LADOS for a, b in (("UpLeg", "Hips"), ("Leg", "UpLeg"), ("Foot", "Leg"), ("ToeBase", "Foot"), ("ForeArm", "Arm"), ("Hand", "ForeArm"))]
JUNTAS_DEDOS = [(f"{l}Hand{d}{i}", f"{l}Hand" + (f"{d}{i - 1}" if i > 1 else "")) for l in LADOS for d in ("Thumb", "Index", "Middle", "Ring", "Pinky") for i in (1, 2, 3)]


class Regua:
    def __init__(self, m: Modelo):
        self.m, self.cache, self.arv = m, {}, {}
        z = m.V[:, 2]
        f = m.peca["pontas"]
        self.sel = {k: v for k, v in m.peca.items()}
        self.sel["pontas_livres"] = f[(z[m.F[f]] < 1.322).all(1)]                     # abaixo do nó
        self.sel["femures"] = np.concatenate([m.peca["LeftUpLeg"], m.peca["RightUpLeg"]])
        self.sel["canelas"] = np.concatenate([m.peca["LeftLeg"], m.peca["RightLeg"]])
        self.sel["umeros"] = np.concatenate([m.peca["LeftArm"], m.peca["RightArm"]])
        self.sel["antebracos"] = np.concatenate([m.peca["LeftForeArm"], m.peca["RightForeArm"]])
        self.sel["maos"] = np.concatenate([v for k, v in m.peca.items() if "Hand" in k])
        self.sel["arma"] = m.peca["sec_arma"]
        self.comp = {}

    def _pts(self, V, nome):
        F = self.m.F[self.sel[nome]]
        return np.vstack([V[np.unique(F)], V[F].mean(1)])

    def _bvh(self, V, nome):
        return BVHTree.FromPolygons(V.tolist(), self.m.F[self.sel[nome]].tolist())

    def folga(self, V, a, b, arvs, perto=.09):
        """Menor distância de a até b; negativa se a entra em b."""
        if b not in arvs:
            arvs[b] = self._bvh(V, b)
        t = arvs[b]
        pts = self._pts(V, a)
        m = 9.0
        for p in pts.tolist():
            h = t.find_nearest(p, perto)
            if h[0] is None:
                continue
            d = h[3]
            if d < min(m, .012) or d < .012:
                n = 0
                for q in RAIOS:
                    c, o = 0, Vector(p)
                    for _ in range(60):
                        k = t.ray_cast(o, q)
                        if k[0] is None:
                            break
                        c += 1
                        o = k[0] + q * 1e-5
                    n += c % 2
                if n >= 3:
                    d = -d
            m = min(m, d)
        return m * 1000

    def _ilhas(self, nome):
        """Ilhas de uma peça (cada dedo do pé conta em separado); a coluna fica só com o corpo da vértebra."""
        if nome not in self.comp:
            f = self.sel[nome]
            g = self.m.ilha[self.m.F[f][:, 0]]
            L = [self.m.F[f[g == i]] for i in np.unique(g)]
            if nome in ("Spine", "Spine1", "Spine2"):                                 # o maior bloco da coluna
                L = [x for x in L if np.ptp(self.m.V[np.unique(x)][:, 0]) < .08]
                L = [max(L, key=len)]
            if nome.endswith(("Leg", "ForeArm")) and "Up" not in nome:                 # sem a patela (solta, à parte) e sem a linha
                L = [max(L, key=len)]
            self.comp[nome] = [(np.unique(x), x) for x in L]
        return self.comp[nome]

    def vao(self, M, t, a, b):
        """Vão entre dois ossos vizinhos: 0 se tocam ou cruzam. Só depende da posição de um contra o outro."""
        R = np.linalg.inv(M[P + b][t]) @ M[P + a][t]
        ch = (a, b, *R[:3].round(4).ravel())
        if ch in self.cache:
            return self.cache[ch]
        V = self.m.V
        if b not in self.arv:
            i, f = zip(*self._ilhas(b)) if len(self._ilhas(b)) else ((), ())
            self.arv[b] = BVHTree.FromPolygons(V.tolist(), np.concatenate(f).tolist()) if f else None
            self.arv["v", b] = np.concatenate(i) if i else None
        tb, pior = self.arv[b], 0.0
        if tb is None:
            return 0.0
        for i, f in self._ilhas(a):
            Vt = V @ R[:3, :3].T + R[:3, 3]
            ta = BVHTree.FromPolygons(Vt.tolist(), f.tolist())
            if ta.overlap(tb):
                continue
            m = min(tb.find_nearest(p)[3] for p in Vt[i].tolist())
            m = min(m, min(ta.find_nearest(p)[3] for p in V[self.arv["v", b]].tolist()))
            pior = max(pior, m * 1000)
        self.cache[ch] = pior
        return pior

    PARES = [("umeros", "capa"), ("antebracos", "capa"), ("maos", "capa"), ("Spine2", "capa"), ("pontas_livres", "capa"), ("pontas_livres", "Spine2"), ("pontas_livres", "Hips"), ("pontas_livres", "arma"),
             ("Head", "linho"), ("Head", "capa"), ("arma", "capa"), ("arma", "femures"), ("arma", "canelas"), ("arma", "Hips"), ("arma", "Spine2"), ("arma", "antebracos"), ("antebracos", "Hips"), ("antebracos", "femures"), ("antebracos", "Spine2"),
             ("maos", "Hips"), ("maos", "femures"), ("pontas_livres", "antebracos"), ("pontas_livres", "maos"), ("Hips", "capa")]

    def medir(self, M, pares=None, juntas=True, quadros=None):
        T = len(M[P + "Hips"])
        r = {f"{a} x {b}": np.full(T, np.nan) for a, b in (pares or self.PARES)}
        r |= {"chao_ossos": np.full(T, np.nan), "chao_arma": np.full(T, np.nan), "chao_capa": np.full(T, np.nan)}
        vj, vd = {}, {}
        for t in (range(T) if quadros is None else [q - 1 for q in quadros]):
            V = self.m.pele(M, t)
            arvs = {}
            for a, b in (pares or self.PARES):
                r[f"{a} x {b}"][t] = self.folga(V, a, b, arvs)
            ca, ar = np.unique(self.m.F[self.sel["capa"]]), np.unique(self.m.F[self.sel["arma"]])
            os_ = np.setdiff1d(np.arange(len(V)), np.r_[ca, ar])
            r["chao_ossos"][t], r["chao_arma"][t], r["chao_capa"][t] = (V[k][:, 2].min() * 1000 for k in (os_, ar, ca))
            if juntas:
                for a, b in JUNTAS:
                    vj.setdefault(f"{a}/{b}", np.zeros(T))[t] = self.vao(M, t, a, b)
                for a, b in JUNTAS_DEDOS:
                    if a in self.m.peca:
                        vd.setdefault(f"{a}/{b}", np.zeros(T))[t] = self.vao(M, t, a, b)
        return r, vj, vd


def resumo(r, vj, vd, n=6):
    for k, v in r.items():
        i = int(np.nanargmin(v))
        print(f"  {k:28s} mín {v[i]:8.1f} no {i + 1:3d}" + (f"   (<8 em {int((v < 8).sum())} quadros)" if (v < 8).any() and "chao" not in k else ""))
    for nome, d in (("juntas", vj), ("dedos", vd)):
        if d:
            o = sorted(d.items(), key=lambda x: -x[1].max())[:n]
            print(f"  vão {nome}: " + ", ".join(f"{k} {v.max():.2f}@{int(v.argmax()) + 1}" for k, v in o))


# ==========================================================================
# Patinação, emendas, mão no cabo e tabela
# ==========================================================================
LOOPS = ("idle-loop", "walk-loop", "run-loop")
PLANTA = ("idle-loop", "walk-loop", "run-loop", "attack", "hit", "spawn")


def ler(trab, nome):
    z = np.load(pathlib.Path(trab) / f"{nome}.npz")
    return {k: z[k] for k in z.files}


def patinar(m, M, vel, de=0):
    """Maior deslize do pé no chão (mm por quadro e soma do pior apoio), contra um piso que recua a `vel`."""
    T, pior, soma = len(M["sec_arma"]), 0.0, 0.0
    for l in LADOS:
        ids = [(o, np.unique(m.F[m.peca[l + o]])) for o in ("Foot", "ToeBase")]
        V = np.concatenate([np.einsum("tij,nj->tni", M[P + l + o][:, :3, :3], m.V[i]) + M[P + l + o][:, None, :3, 3] for o, i in ids], 1)
        chao, ac = V[..., 2] < .0012, 0.0
        for t in range(de, T - 1):
            c = chao[t] & chao[t + 1]
            if not c.any():
                ac = 0.0
                continue
            d = V[t + 1][c][:, :2] - V[t][c][:, :2] - (0, vel / FPS)
            k = np.linalg.norm(d, axis=1).min() * 1000                                    # o ponto em volta do qual o pé rola
            ac += k
            pior, soma = max(pior, k), max(soma, ac)
    return pior, soma


def emenda(m, M, I, nome):
    """Diferença (mm, graus) entre o fim da ação e o quadro 1 do idle-loop (ou o seu próprio, nos ciclos), na pose e no passo do último quadro."""
    R = I if nome not in LOOPS else M
    n = len(R["sec_arma"]) - 1

    def dif(a, b):
        d = g = 0.0
        for o in m.ossos:
            c = m.cab[o]
            A, B = M[o][a], R[o][b]
            d = max(d, np.linalg.norm((A[:3, :3] - B[:3, :3]) @ c + A[:3, 3] - B[:3, 3]) * 1000)
            g = max(g, float(deg(np.arccos(np.clip((np.trace(A[:3, :3].T @ B[:3, :3]) - 1) / 2, -1, 1)))))
        return d, g
    T = len(M["sec_arma"])
    if nome in LOOPS:                                                                     # passo pela emenda contra os passos vizinhos
        passo = lambda a, b: max(np.linalg.norm((M[o][b] - M[o][a])[:3, :3] @ m.cab[o] + (M[o][b] - M[o][a])[:3, 3]) * 1000 for o in m.ossos)  # noqa: E731
        return dict(fim=dif(T - 1, 0), passo=(round(passo(T - 2, T - 1), 2), round(passo(0, 1), 2)))
    r = dict(comeco=dif(0, 0))
    if nome != "death":
        r |= dict(fim=dif(T - 1, 0), passo=dif(T - 2, n - 1))
    return r


def medir_uma(trab, versao, nome):
    m = Modelo(trab, versao)
    M, I = ler(trab, nome), ler(trab, "idle-loop")
    R = Regua(m)
    T = len(M["sec_arma"])
    de = 61 if nome == "spawn" else 1                                                     # antes disso ele ainda sai da terra
    qs = range(1, T + 1) if nome not in ("spawn", "death") else (range(47, T + 1) if nome == "spawn" else range(1, 20))
    if nome == "death":                                                                   # monte de ossos: só o que conta
        r, vj, vd = R.medir(M, [("Head", "capa"), ("umeros", "capa"), ("Hips", "capa"), ("femures", "capa"), ("arma", "capa")], False, range(1, T + 1))
    else:
        r, vj, vd = R.medir(M, None, True, qs)
    for l in LADOS:
        m.peca["_" + l] = np.concatenate([v for k, v in m.peca.items() if k.startswith(l + "Hand")])
        R.sel["_" + l] = m.peca["_" + l]
    mao = {}
    if nome != "death":
        for l in LADOS:
            d = []
            for t in (range(T) if nome != "spawn" else range(47 if l == "Left" else 63, T)):
                V = m.pele(M, t)
                a = BVHTree.FromPolygons(V.tolist(), m.F[R.sel["arma"]].tolist())
                d.append(min(a.find_nearest(p)[3] for p in V[np.unique(m.F[R.sel["_" + l]])].tolist()) * 1000)
            mao[l] = (round(max(d), 2))
    out = dict(versao=versao, acao=nome, quadros=T, mao=mao, emenda=emenda(m, M, I, nome))
    if nome in PLANTA:
        out["patina"] = [round(x, 2) for x in patinar(m, M, VEL.get(nome, 0.0), de)]
    out["min"] = {k: (round(float(np.nanmin(v)), 1), int(np.nanargmin(v)) + 1, int((v < 0).sum())) for k, v in r.items()}
    out["vao"] = max(((round(float(v.max()), 2), int(v.argmax()) + 1, k) for d in (vj, vd) for k, v in d.items()), default=None)
    if nome == "spawn":
        out["vao"] = max(((round(float(v[60:].max()), 2), int(v[60:].argmax()) + 61, k) for d in (vj, vd) for k, v in d.items()))
    return out


def _em_paralelo(cmds, n=4):
    import subprocess
    fila, vivos, falhou = list(cmds), [], []
    while fila or vivos:
        while fila and len(vivos) < n:
            c = fila.pop(0)
            vivos.append((c, subprocess.Popen([sys.executable, str(pathlib.Path(__file__).resolve()), *map(str, c)])))
        for c, p in vivos[:1]:
            p.wait()
        for x in [x for x in vivos if x[1].poll() is not None]:
            if x[1].returncode:
                falhou.append(x[0])
            vivos.remove(x)
    if falhou:
        raise SystemExit(f"falhou: {falhou}")


def medir(trab):
    trab = pathlib.Path(trab)
    pares = [(v, n) for n in ACOES for v in ARQ]
    _em_paralelo([("_medir", trab, v, n) for v, n in pares])
    tudo = [json.loads((trab / f"medida_{n}_{v}.json").read_text()) for v, n in pares]
    (trab / "medidas.json").write_text(json.dumps(tudo, ensure_ascii=False, indent=1))
    cols = ["umeros x capa", "antebracos x capa", "maos x capa", "Spine2 x capa", "pontas_livres x capa", "Head x capa", "Head x linho", "pontas_livres x arma", "arma x capa", "arma x femures", "arma x canelas", "arma x Hips",
            "antebracos x Hips", "antebracos x Spine2", "Hips x capa", "chao_ossos", "chao_arma", "chao_capa"]
    for t in tudo:
        print(f"== {t['acao']} ({t['versao']}) {t['quadros']} q; patina {t.get('patina')}; mão-cabo {t['mao']}; vão {t['vao']}\n   emenda {json.dumps({k: [round(float(y), 3) for y in x] for k, x in t['emenda'].items()})}")
        print("   " + "; ".join(f"{c} {t['min'][c][0]}@{t['min'][c][1]}" + (f" ({t['min'][c][2]} q dentro)" if t['min'][c][2] and 'chao' not in c else "") for c in cols if c in t["min"] and t["min"][c][0] < 900))


# ==========================================================================
# Exportar
# ==========================================================================
def _gravar(m, trab):
    """Todas as ações como chaves no esqueleto (sem escala; translação só onde existe)."""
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
    for n in ACOES:
        B = m.basis(ler(trab, n))
        T = len(B["sec_arma"])
        lista = []
        for t in range(T):
            d = {}
            for o in m.ossos:
                X = Matrix(B[o][t].tolist())
                if X.translation.length < 2e-5:
                    X.translation = (0, 0, 0)
                d[o] = X
            lista.append(d)
        acoes.append(AB.gravar_acao(arm, n, lista, n in LOOPS))
    bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = FPS, 1.0
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, max(int(a.frame_range[1]) for a in acoes)
    AB.preparar_nla(arm, acoes)
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix()
    bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    return acoes


def _limpo(arq):
    dados = arq.read_bytes()
    sujo = [x.decode() for x in (b"/home/", b"/tmp/", b"/root/", b"/usr/") if x in dados]
    assert not sujo, f"{arq.name}: caminho de máquina {sujo}"
    print(f"  {arq.name}: {len(dados) / 1024:.0f} KB, sem caminho de máquina")


def _sem_escala(glb):
    """O exportador escreve um canal de escala por osso, sempre 1: tira os canais (o binário fica como está)."""
    import struct
    d = glb.read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    g, resto = json.loads(d[20:20 + n]), d[20 + n:]
    ini = 20 + n + 8
    for a in g["animations"]:
        fica, novos = [], []
        for c in a["channels"]:
            sm = a["samplers"][c["sampler"]]
            if c["target"]["path"] == "scale":
                ac = g["accessors"][sm["output"]]
                bv = g["bufferViews"][ac["bufferView"]]
                v = np.frombuffer(d, "<f4", ac["count"] * 3, ini + bv.get("byteOffset", 0) + ac.get("byteOffset", 0))
                assert np.abs(v - 1).max() < 1e-4, "ação com escala"
                continue
            c["sampler"] = len(novos)
            novos.append(sm)
            fica.append(c)
        a["channels"], a["samplers"] = fica, novos
    j = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode()
    j += b" " * (-len(j) % 4)
    glb.write_bytes(struct.pack("<4sII", b"glTF", 2, 20 + len(j) + len(resto)) + struct.pack("<I4s", len(j), b"JSON") + j + resto)


def exportar(trab, mapas, destino, versao):
    """GLB e FBX com as 7 ações; `mapas` = pasta com mapas_cheia e mapas_leve (saída de materiais.py)."""
    import humano as H
    import materiais as MT
    destino, mapas = pathlib.Path(destino).resolve(), pathlib.Path(mapas).resolve() / f"mapas_{versao}"
    nome = NOME + ("" if versao == "cheia" else "_leve")
    m = Modelo(trab, versao)
    _gravar(m, trab)
    mat = m.ob.data.materials[0]
    for i in list(bpy.data.images):                                                      # as do .blend vêm empacotadas com outro caminho
        bpy.data.images.remove(i)
    MT.ligar(mat, mapas, fbx=True)
    H.exportar_fbx(mapas / f"{nome}.fbx", animacoes=True)                                # ao lado das imagens: o caminho gravado some
    (mapas / f"{nome}.fbx").replace(destino / f"{nome}.fbx")
    MT.ligar(mat, mapas)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.export_scene.gltf(filepath=str(destino / f"{nome}.glb"), export_format="GLB", export_apply=False, export_skins=True, export_cameras=False, export_lights=False, export_yup=True, export_influence_nb=4,
                              export_image_format="AUTO", export_vertex_color="NONE", export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_step=1, export_anim_slide_to_zero=True,
                              export_optimize_animation_size=True, export_reset_pose_bones=True, export_def_bones=False)
    _sem_escala(destino / f"{nome}.glb")
    for x in (".glb", ".fbx"):
        _limpo(destino / (nome + x))
    print("  ações:", AB.acoes_do_glb(destino / f"{nome}.glb"))


def mixamo(trab, mapas, destino):
    """<nome>_mixamo.fbx: só os 52 ossos padrão. A capa vai rígida com Spine2 e a roçadoura com a mão direita."""
    import humano as H
    import materiais as MT
    destino, mapas = pathlib.Path(destino).resolve(), pathlib.Path(mapas).resolve() / "mapas_cheia"
    m = Modelo(trab, "cheia")
    ob, arm = m.ob, m.arm
    g = {x.index: x.name for x in ob.vertex_groups}
    pai = lambda n: P + ("RightHand" if n == "sec_arma" else "Spine2")                    # noqa: E731
    for v in ob.data.vertices:
        for e in [(g[x.group], x.weight) for x in v.groups if g[x.group].startswith("sec_") and x.weight > 0]:
            ob.vertex_groups[pai(e[0])].add([v.index], e[1], "ADD")
    for n in [n for n in g.values() if n.startswith("sec_")]:
        ob.vertex_groups.remove(ob.vertex_groups[n])
    bpy.context.view_layer.objects.active = arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    for b in [b for b in arm.data.edit_bones if b.name.startswith("sec_")]:
        arm.data.edit_bones.remove(b)
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix()
    H._limitar_influencias(arm)
    for i in list(bpy.data.images):
        bpy.data.images.remove(i)
    MT.ligar(ob.data.materials[0], mapas, fbx=True)
    arq = f"{NOME}_mixamo.fbx"
    H.exportar_fbx(mapas / arq)
    (mapas / arq).replace(destino / arq)
    print(f"  {arq}: {len(arm.data.bones)} ossos")
    _limpo(destino / arq)


# ==========================================================================
# Imagens, sempre a partir do .glb final (o que o jogo recebe)
# ==========================================================================
VISTA = {"34": (35, 12), "alto": (20, 52)}


def _abrir_glb(pasta, versao="cheia"):
    import conferir as CF
    import vitrine as VT
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.fps, s.render.fps_base = FPS, 1.0                                           # o importador converte segundos em quadros
    bpy.ops.import_scene.gltf(filepath=str(pathlib.Path(pasta) / (NOME + ("" if versao == "cheia" else "_leve") + ".glb")))
    VT.uma_face()
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in bpy.data.objects:
        if o.type == "MESH" and not any(x.type == "ARMATURE" for x in o.modifiers):
            o.hide_render = True
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = None
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    CF.estudio(fundo="#4A4E5A", forca=.8, chao="#3A3E48")
    nt = bpy.data.materials["_chao"].node_tree                                           # quadriculado de 25 cm, para ver se o pé escorrega
    ch, g, mp, sc = (nt.nodes.new(x) for x in ("ShaderNodeTexChecker", "ShaderNodeNewGeometry", "ShaderNodeVectorMath", "ShaderNodeVectorMath"))
    a = CF._lin("#3A3E48")
    ch.inputs["Color1"].default_value, ch.inputs["Color2"].default_value, ch.inputs["Scale"].default_value = (*a, 1), (*[x * .70 for x in a], 1), 4
    mp.operation, mp.name, mp.inputs[1].default_value = "ADD", "desl", (.003, .003, .007)
    sc.operation, sc.inputs["Scale"].default_value = "SCALE", 1.0
    nt.links.new(g.outputs["Position"], mp.inputs[0])
    nt.links.new(mp.outputs[0], sc.inputs[0])
    nt.links.new(sc.outputs[0], ch.inputs["Vector"])
    nt.links.new(ch.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    _reflexo()
    return arm


def _reflexo():
    """O metal espelhava um ambiente liso e quase branco e estourava. Aqui o reflexo vê chão escuro, horizonte médio e
    céu claro, e só a contraluz faz brilho direto; a luz sobre osso, junco e linho não muda."""
    for o in bpy.data.objects:
        if o.type == "LIGHT" and o.name != "_luz.001":
            o.visible_glossy = False
    nt = bpy.context.scene.world.node_tree
    bg = nt.nodes["Background"]
    antes = bg.inputs[0].links[0].from_socket
    tc, sep, mp, rp, lp, mx = (nt.nodes.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeValToRGB", "ShaderNodeLightPath", "ShaderNodeMix"))
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mp.inputs["Value"])
    mp.inputs["From Min"].default_value = -1
    nt.links.new(mp.outputs[0], rp.inputs[0])
    e = rp.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = .45, (.03, .03, .04, 1), .95, (.75, .80, .90, 1)
    x = e.new(.62)
    x.color = (.16, .17, .20, 1)
    mx.data_type = "RGBA"
    c = [i for i in mx.inputs if i.type == "RGBA"]
    nt.links.new(lp.outputs["Is Glossy Ray"], mx.inputs["Factor"])
    nt.links.new(antes, c[0])
    nt.links.new(rp.outputs[0], c[1])
    nt.links.new(next(o for o in mx.outputs if o.type == "RGBA"), bg.inputs[0])


def _acao(arm, nome):
    ad = arm.animation_data
    ad.action = next(a for a in bpy.data.actions if a.name == nome or a.name.startswith(nome + "_"))
    if ad.action_slot is None and ad.action.slots:
        ad.action_slot = ad.action.slots[0]
    return ad.action


def _brilho(f):
    """O jogo é que apaga o risco; aqui a emissão imita isso."""
    bpy.data.materials["lacaio"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = f


RISCO = {"spawn": [(1, 0), (13, 0), (18, 1), (90, 1)], "death": [(1, 1), (44, 1), (72, 0), (86, 0)]}
FORCA = [None]


def gif(pasta, nome, vista, px=340, am=14, passo=None):
    """Um .gif por ação, do .glb final, com piso; nos ciclos o piso anda na velocidade da ação."""
    import conferir as CF
    from PIL import Image
    pasta = pathlib.Path(pasta).resolve()
    arm = _abrir_glb(pasta)
    act = _acao(arm, nome)
    f0, f1 = (int(round(x)) for x in act.frame_range)
    passo = passo or (3 if nome == "idle-loop" else 2)
    qs = list(range(f0, f1 + (0 if nome in LOOPS else 1), passo))
    larg, alvo = {"attack": (2.75, (-.05, -.42, .72)), "spawn": (2.15, (.0, -.1, .86)), "death": (2.1, (-.1, -.15, .72))}.get(nome, (2.1, (-.12, -.12, .80)))
    if vista == "alto":
        larg, alvo = larg * (1.0 if nome == "attack" else 1.05), (alvo[0], alvo[1] - .05, alvo[2] - .15)
    base_f = bpy.data.materials["lacaio"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value
    tmp = pathlib.Path(TMP[0]) / f"_{nome}_{vista}.png"
    quad, s = [], bpy.context.scene
    c = AB.Curva([(q, [float(v)]) for q, v in RISCO[nome]]) if nome in RISCO else None
    for q in qs:
        s.frame_set(q)
        k = q - f0
        bpy.data.materials["_chao"].node_tree.nodes["desl"].inputs[1].default_value = (.003, .003 - VEL.get(nome, 0) * k / FPS, .007)
        if c:
            _brilho(base_f * c(k + 1)[0])
        CF.foto(tmp, *VISTA[vista], alvo, larg, (px, px), am)
        quad.append(Image.open(tmp).convert("RGB"))
    tmp.unlink()
    dur = [int(1000 * passo / FPS / 10) * 10 for _ in quad]                              # GIF só aceita centésimos
    if nome not in LOOPS:
        dur[-1] = 900
    # paleta por k-médias, com o peso de cada cor amortecido: o piso não toma tudo e o osso não vira verde
    a = np.concatenate([np.asarray(x).reshape(-1, 3) for x in quad[::max(len(quad) // 12, 1)]])
    cor, n_ = np.unique(a // 3, axis=0, return_counts=True)
    cor, n_ = cor * 3.0 + 1, n_ ** .4
    s_ = np.random.default_rng(3)
    k = cor[s_.choice(len(cor), 160, replace=False, p=n_ / n_.sum())]
    for _ in range(14):
        i = cKDTree(k).query(cor)[1]
        p = np.bincount(i, n_, 160)
        k = np.where(p[:, None] > 0, np.stack([np.bincount(i, n_ * cor[:, c], 160) for c in range(3)], 1) / np.maximum(p, 1e-9)[:, None], k)
    pal = Image.new("P", (1, 1))
    pal.putpalette(k.round().astype(np.uint8).tobytes())
    for i in range(1, len(quad)):                                                        # ruído do render não vira mudança: o arquivo cai pela metade
        x, y = np.asarray(quad[i]).astype(int), np.asarray(quad[i - 1]).astype(int)
        quad[i] = Image.fromarray(np.where((np.abs(x - y).max(2) < 10)[..., None], y, x).astype(np.uint8))
    im = [x.quantize(palette=pal, dither=Image.NONE) for x in quad]
    d = pasta / "animacoes"
    d.mkdir(exist_ok=True)
    arq = d / (nome + ("_alto" if vista == "alto" else "") + ".gif")
    im[0].save(arq, save_all=True, append_images=im[1:], duration=dur, loop=0, optimize=True)
    print(f"  {arq.name}: {len(im)} quadros, {arq.stat().st_size / 1024:.0f} KB")


TMP = ["."]
GIFS = [(n, "34") for n in ("idle-loop", "walk-loop", "run-loop", "attack", "hit", "death", "spawn")] + [(n, "alto") for n in ("attack", "death", "spawn")]


def imagens(pasta, am=110):
    """preview.png e rig_teste.png, do .glb final. Rode de novo depois de trocar os atlas."""
    import conferir as CF
    from PIL import Image, ImageDraw
    pasta = pathlib.Path(pasta).resolve()
    tmp = pathlib.Path(TMP[0]) / "_imagem.png"

    arm = _abrir_glb(pasta)
    for o in [o for o in bpy.data.objects if o.name.startswith(("_luz", "_chao"))]:       # mesma luz do preview de Materiais
        bpy.data.objects.remove(o, do_unlink=True)
    CF.estudio()
    act = _acao(arm, "idle-loop")
    bpy.context.scene.frame_set(int(act.frame_range[0]))
    CF.foto(pasta / "preview.png", 28, 12, (.05, -.05, .80), 1.85, (900, 900), am)
    poses = [("idle-loop", 1), ("walk-loop", 5), ("run-loop", 3), ("attack", 14), ("attack", 20), ("hit", 7), ("spawn", 50), ("death", 86)]
    fx = []
    for v in ("cheia", "leve"):
        arm = _abrir_glb(pasta, v)
        for n, q in poses:
            act = _acao(arm, n)
            bpy.context.scene.frame_set(int(act.frame_range[0]) + q - 1)
            larg, alvo = {"attack": (2.7, (0, -.4, .75)), "walk-loop": (2.25, (-.25, -.15, .78)), "run-loop": (2.25, (-.25, -.15, .78)), "death": (2.25, (-.25, -.15, .78))}.get(n, (1.95, (-.08, -.15, .78)))
            CF.foto(tmp, 32, 14, alvo, larg, (400, 400), 40)
            x = Image.open(tmp).convert("RGB")
            ImageDraw.Draw(x).text((8, 6), f"{v}: {n}, quadro {q}", fill="#FFFFFF")
            fx.append(x)
    T = Image.new("RGB", (400 * 4, 400 * 4))
    for i, x in enumerate(fx):
        T.paste(x, (400 * (i % 4), 400 * (i // 4)))
    T.save(pasta / "rig_teste.png", optimize=True)
    tmp.unlink(missing_ok=True)
    print("  preview.png e rig_teste.png")


def principal(a):
    if not a:
        raise SystemExit(__doc__)
    cmd, a = a[0], a[1:]
    if cmd == "resolver":
        nomes = a[1:] or list(ACOES)
        if len(nomes) == 1 or not pathlib.Path(a[0], "idle-loop.npz").exists():
            return resolver(a[0], nomes)
        return _em_paralelo([("resolver", a[0], n) for n in nomes])
    if cmd == "medir":
        return medir(a[0])
    if cmd == "_medir":
        r = medir_uma(*a)
        return pathlib.Path(a[0], f"medida_{a[2]}_{a[1]}.json").write_text(json.dumps(r, default=float, ensure_ascii=False))
    if cmd == "exportar":
        if len(a) == 4:
            return exportar(*a)
        _em_paralelo([("exportar", *a[:3], v) for v in ARQ], 2)
        return _em_paralelo([("mixamo", *a[:3])])
    if cmd == "mixamo":
        return mixamo(*a)
    if cmd == "gif":
        TMP[0] = a[3]
        return gif(*a[:3])
    if cmd == "gifs":
        return _em_paralelo([("gif", a[0], n, v, a[1]) for n, v in GIFS if len(a) < 3 or n in a[2:]], 2)
    if cmd == "imagens":
        TMP[0] = a[1]
        return imagens(a[0])
    raise SystemExit(__doc__)


if __name__ == "__main__":
    principal(sys.argv[1:])
