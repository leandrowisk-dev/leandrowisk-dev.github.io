"""Monta o Cavaleiro: leva cada peça ao osso, junta por material, põe geada, luvas e malha por baixo."""
import numpy as np

import armadura as A
import campo as C
import corpo as Q
from campo import gauss, liso, ruido, v3  # noqa: F401
from cavalo import unit
from forja import Placa

ESP = np.array([-1.0, 1, 1])


class Figura:
    def __init__(s, pose):
        s.pose = pose
        s.grupos = {}                                                  # material -> lista de (V m, N, F, quina, dentro, loc, tom)
        s.hd = {n: pose.h0(n) * 1000 for n in pose.nomes}
        s.soltos = []                                                  # (nome, V, F, material, atributos)
        s.ossos = []
        s.luzes = []
        s.colide = []                                                  # onde o pano assenta: tudo menos braços e arma
        s.rg = np.random.default_rng(3)

    # ---------------------------------------------------------------- pôr
    def poe(s, p, mat, osso, espelha=False, tom=None):
        """Placa em descanso (mm) -> mundo, presa ao osso. espelha: a peça é do lado esquerdo e vai para o direito."""
        if espelha:
            p, osso = p.espelho(), osso.replace("Left", "Right")
        R, t, h = s.pose.quadro(osso)
        V = (p.V / 1000 - h) @ R.T + t
        s._junta(V, p.N @ R.T, p, mat, tom)
        if not any(q in osso for q in ("Arm", "Elbow", "Hand")):
            s.colide.append(V)

    def solta(s, p, mat, R=np.eye(3), t=(0, 0, 0), tom=None):
        """Placa em mm -> mundo por R e t (m)."""
        s._junta(p.V / 1000 @ np.asarray(R).T + np.asarray(t, float), p.N @ np.asarray(R).T, p, mat, tom)

    def _junta(s, V, N, p, mat, tom):
        t = s.rg.uniform(0, 1) if tom is None else tom
        s.grupos.setdefault(mat, []).append((V, N, p.F, p.quina, p.dentro, p.V / 1000 + s.rg.uniform(-9, 9, 3), np.full(len(V), t)))

    def pontos(s, passo=7):
        """Nuvem do que já está vestido (m), para o pano assentar."""
        return np.vstack([V[::passo] for V in s.colide] + [o.V[::passo] for o in s.ossos] + [x[1] for x in s.soltos if x[0] == "saia"])

    # ---------------------------------------------------------------- base comum
    def base(s, coxa=True):
        for e in (False, True):
            for p, m, o in A.pernas() + A.bracos(s.hd):
                s.poe(p, m, o, e)
        s.luvas()
        s.forro()

    def luvas(s):
        for l in ("Left", "Right"):
            V, F, _ = s.pose.seleciona([l + "Hand"], .5)
            N = C.normais(V, F)
            s.soltos.append(("luva", V + N * .0022, F, "couro", dict(loc=V + N * .0022, quina=np.zeros(len(V)), dentro=np.zeros(len(V)), tom=np.full(len(V), .4), geada=np.zeros(len(V))), 2))

    def forro(s):
        """Malha de ferro por baixo de tudo: a pele empurrada, com as medidas de descanso para desenhar as argolas."""
        ps = s.pose
        fora = [ps.i[n] for n in ps.nomes if "Hand" in n or "Toe" in n or "Foot" in n or n == "Head"]
        w = ps.W[:, fora].sum(1)
        canela = np.isin(np.arange(len(ps.V0)), np.flatnonzero((ps.V0[:, 2] > .05) & (ps.V0[:, 2] < .43)))        # a greva tapa
        F = ps.F[(w[ps.F] < .6).all(1) & ~canela[ps.F].any(1)]
        us, inv = np.unique(F, return_inverse=True)
        F = inv.reshape(-1, 3)
        V, V0 = ps.pele()[us], ps.V0[us]
        N = C.normais(V, F)
        ang = lambda a, b, c: np.arctan2(a, b) * c  # noqa: E731
        braco, perna = np.abs(V0[:, 0]) > .22, V0[:, 2] < .98
        tela = np.where(braco[:, None], np.stack([ang(V0[:, 2] - 1.541, -(V0[:, 1] + .019), .055), V0[:, 0]], 1),
                        np.where((perna & ~braco)[:, None], np.stack([ang(np.abs(V0[:, 0]) - .14, -(V0[:, 1] + .02), .075), V0[:, 2]], 1), np.stack([V0[:, 0], V0[:, 2]], 1)))
        s.soltos.append(("malha", V + N * .005, F, "malha", dict(tela=np.c_[tela, np.zeros(len(V))]), 2))

    # ---------------------------------------------------------------- cena
    def monta(s, Z, frio=None):
        """Cria os objetos. frio(V, N) -> 0 a 1: onde a geada assenta."""
        for mat, l in s.grupos.items():
            n = np.r_[0, np.cumsum([len(g[0]) for g in l])]
            V, N = np.vstack([g[0] for g in l]), np.vstack([g[1] for g in l])
            F = np.vstack([g[2] + k for g, k in zip(l, n)])
            cat = lambda i: np.concatenate([g[i] for g in l])  # noqa: E731
            at = dict(quina=cat(3), dentro=cat(4), loc=np.vstack([g[5] for g in l]), tom=cat(6), geada=frio(V, N) if frio else np.zeros(len(V)))
            o = Z.malha("fig_" + mat, V, F, mat, at)
            o.data.normals_split_custom_set_from_vertices(unit(N).tolist())
        if s.ossos:
            o = Z.ossos("fig_osso", s.ossos, "osso", 1)
            V = np.vstack([q.V for q in s.ossos])
            F = np.vstack([q.F + k for q, k in zip(s.ossos, np.r_[0, np.cumsum([len(q.V) for q in s.ossos])])])
            Z.atributo(o, "geada", frio(V, C.normais(V, F)) if frio else np.zeros(len(V)))
        for x in s.soltos:
            nome, V, F, mat, at = x[:5]
            o = Z.malha("fig_" + nome, V, F, mat, at)
            if len(x) > 5 and x[5]:
                m = o.modifiers.new("s", "SUBSURF")
                m.levels = m.render_levels = x[5]
        for p, w, r in s.luzes:
            Z.luz("POINT", p, None, w, r, Z.lin(Z.BRASA), "luz_brasa")
