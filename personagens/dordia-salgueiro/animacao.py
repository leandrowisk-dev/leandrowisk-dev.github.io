"""Animações da Dórdia (setor Animador): nove ações a 30 fps, iguais nas duas versões. Código comum em ../camponeses/comum/animacao.py e maos_livres.py.

    python3 personagens/dordia-salgueiro/animacao.py base TRAB                 # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão

Ela não segura arma: a mão da vela manda, e o prato é a última coisa a mexer. Os braços são conta direta (maos_livres.py). O véu segue as regras que o
Modelador mediu em pose.py (`veu`, `por_fora`), quadro a quadro, com um pêndulo por cima para o atraso; na morte cai por simulação, no chão."""
import copy
import os
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import modelo as X  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A, maos_livres as ML, pouso  # noqa: E402
from comum.animacao import FPS, LADOS, P, Canais, afim, apl, deg, em_volta, eixo_ang, envelope, gauss, nrm, onda, passada, suave, tr, vez  # noqa: E402

VEL = {"walk-loop": .80, "run-loop": 2.0}
Z = np.array([0, 0, 1.])
COT_E, COT_D, PALMA_D = (.50, .45, -1), (-.50, .45, -1), PZ.uni(-1, -.12, .24)        # cotovelos junto ao corpo: com a palma para cima o antebraço não torce demais
ANDA = dict(amassa=50., toca=120000.)                                          # de pé, a lã da saia tem corpo: não gruda na perna nem se vira do avesso
VEU = {"Left": "sec_veu_E", "Right": "sec_veu_D"}


# ==========================================================================
# Prato, chama, colar e véu
# ==========================================================================
def giro_z(R):
    """Rumo (rad) de uma rotação quase a prumo."""
    return np.arctan2(R[:, 1, 0] - R[:, 0, 1], R[:, 0, 0] + R[:, 1, 1])


def prato(c, M, C):
    """Pousado na palma e de pé no mundo; gira só com o rumo da mão. `prato_w` 1 = largado em `prato_p` (m), com o rumo `prato_g`."""
    D, pal = M[P + "LeftHand"], c.K.palma["Left"]
    p = apl(D, pal)[:, 0]
    f = D[:, :3, 0] * [1, 1, 0]
    f = nrm(f)
    w = np.clip(C["prato_w"], 0, 1)
    if w.any():
        g = A.rad(C["prato_g"][:, 0])
        f = nrm(f * (1 - w) + np.c_[np.sin(g), -np.cos(g), 0 * g] * w)
        p = p * (1 - w) + C["prato_p"] * w
    R = np.stack([np.cross(-f, np.broadcast_to(Z, f.shape)), -f, np.broadcast_to(Z, f.shape)], -1)
    R = eixo_ang((1, 0, 0), C["prato_i"][:, 0]) @ eixo_ang((0, 1, 0), C["prato_i"][:, 1]) @ R
    A0 = np.eye(4)
    A0[:3, :3], A0[:3, 3] = np.array([(0, -1, 0), (-1, 0, 0), (0, 0, -1)]).T, pal
    M["sec_prato"] = afim(R, p) @ np.linalg.inv(A0)
    # chama: em pé no mundo, com a ponta a fugir do movimento; escala pela altura
    pv = c.m.cab["sec_chama"]
    b = apl(M["sec_prato"], pv)[:, 0]
    ciclo = C.nome.endswith("-loop")
    v = np.gradient(np.r_[b[-3:-1], b, b[1:3]] if ciclo else b, axis=0)[2:-2] * FPS if ciclo else np.gradient(b, axis=0) * FPS
    v = gauss(v, 1.2, ciclo) + [0, -1, 0] * C["anda"]
    if not ciclo:                                                                # começa e acaba com a chama do parado
        v = v * (suave(0, 3, np.arange(C.T)) * suave(C.T - 1, C.T - 4, np.arange(C.T)))[:, None]
    q = np.arange(C.T) / max(C.T - 1, 1)
    n = max(round((C.T - 1) / 9), 1)
    fase = lambda k, s: np.sin(2 * np.pi * (k * q + s))  # noqa: E731
    ix = np.clip(-v[:, 1] * 22, -25, 25) + 2.2 * fase(n, .1) + 1.4 * fase(2 * n + 1, .6)      # graus: ponta para trás quando anda para a frente
    iy = np.clip(-v[:, 0] * 22, -25, 25) + 2.0 * fase(n + 1, .4) + 1.2 * fase(2 * n - 1, .2)
    alt = C["chama"][:, 0] * (1 + .075 * fase(n, .3) + .05 * fase(2 * n + 1, .05))
    lar = np.sqrt(np.clip(C["chama"][:, 0], 1e-6, 1.6)) * (1 - .04 * fase(n, .3))
    morta = C["chama"][:, 0] < .02
    alt, lar = np.where(morta, .001, alt), np.where(morta, .001, lar)
    S = np.zeros((C.T, 3, 3))
    S[:, 0, 0], S[:, 1, 1], S[:, 2, 2] = lar, lar, alt
    Rm = eixo_ang((0, 1, 0), iy) @ eixo_ang((1, 0, 0), -ix) @ R @ tr(A0[None, :3, :3])        # descanso -> mundo, já de pé
    Rl = A0[:3, :3] @ S @ A0[:3, :3].T                                                      # escala nos eixos do osso
    M["sec_chama"] = afim(Rm @ Rl, b - vez(Rm @ Rl, pv))


def prumo(R, quanto):
    """Rotação que leva a queda do osso (−Z do descanso) para o prumo, em parte `quanto`, sem lhe mudar o rumo."""
    d = -R[:, :3, 2]
    e = np.cross(d, -Z)
    n = np.linalg.norm(e, axis=1)
    return eixo_ang(np.where(n[:, None] > 1e-6, e, [1., 0, 0]), quanto * deg(np.arctan2(n, -d[:, 2])))


class Sombra:
    """O modelo com outro pai para alguns ossos: serve ao pêndulo e ao contato de um pano que não nasce no referencial do osso-pai."""

    def __init__(self, m, pais):
        self.__dict__.update(m.__dict__)
        self.pai = {**m.pai, **pais}
        self.cab = {**m.cab, **{o: m.cab[o] + [0, 0, .13] for o in VEU.values()}}      # as beiras balançam do ombro, não do meio do braço: o pano de cima não entra na manga
        self._m = m

    verts, tris, pele, pele_lote = A.Modelo.verts, A.Modelo.tris, A.Modelo.pele, A.Modelo.pele_lote


def paineis():
    p = lambda o, fora, **k: A.Painel(o, fora, prumo=0., **k)  # noqa: E731
    return dict(T1=p("sec_veu_T1", (0, 1), teto=32, w=8.5, z=.42, lado=5), T2=p("sec_veu_T2", (0, 1), teto=48, w=7.0, z=.36, lado=9), E=p("sec_veu_E", (.98, .20), teto=40, w=7.2, z=.36, lado=16), D=p("sec_veu_D", (-.98, .20), teto=40, w=7.2, z=.36, lado=16))


def base_veu(c, M, C):
    """Onde cada osso do véu está sem balanço: as regras de pose.veu, em lote. {osso: (T, 4, 4)} descanso -> mundo."""
    S, cab, B = M[P + "Spine2"], c.m.cab, {}
    ciclo = C.nome.endswith("-loop")
    yaw = giro_z(S[:, :3, :3])
    y2 = gauss(yaw, 1.6, ciclo)
    if not ciclo:                                                                # o pano chega dois quadros depois do peito
        y2 = np.interp(np.arange(C.T) - 2 * suave(0, 5, np.arange(C.T)) * suave(C.T - 1, C.T - 9, np.arange(C.T)), np.arange(C.T), y2)
        w = suave(0, 5, np.arange(C.T)) * suave(C.T - 1, C.T - 7, np.arange(C.T))
        y2 = yaw * (1 - w) + y2 * w
    if not hasattr(c, "asa_parada"):
        c.asa_parada = {}
        for l, s in LADOS.items():
            a0 = cab[P + l + "ForeArm"] * .45 + cab[P + l + "Hand"] * .55
            Q, F = c.parada[P + "Spine2"], c.parada[P + l + "ForeArm"]
            c.asa_parada[l] = float((apl(F, a0) - apl(Q, a0))[0, 0] @ (Q[0, :3, :3] @ np.array([s, 0, 0.])))
    for l, s in LADOS.items():
        o, k = VEU[l], l[0]
        a0 = cab[P + l + "ForeArm"] * .45 + cab[P + l + "Hand"] * .55
        a, fixo, p0 = apl(M[P + l + "ForeArm"], a0)[:, 0], apl(S, a0)[:, 0], apl(S, cab[o])[:, 0]
        fora = vez(S[:, :3, :3], np.array([s, 0, 0.]))
        anda = a - fixo
        x = c.asa_parada[l] - (anda * fora).sum(1)
        falta = np.where(x > -.02, (x + .02) ** 2 / .08, 0) * (x < .02) + x * (x >= .02)       # max(x, 0) sem quina
        R = eixo_ang((0, 0, 1), deg(y2) + s * C["veu_rumo" + k][:, 0]) @ eixo_ang((0, -1, 0), s * C["veu_abre" + k][:, 0])
        p = p0 + C["veu_segue" + k] * (anda + falta[:, None] * fora)
        B[o] = afim(R, p - vez(R, cab[o]))
    tomba = nrm(np.c_[np.sin(yaw), -np.cos(yaw), 0 * yaw])
    tomba = (S[:, :3, 2] * tomba).sum(1)                                         # > 0: inclinada para a frente
    f = suave(.0, .06, tomba)
    R = prumo(S, .55 * (1 - f)) @ S[:, :3, :3]
    p = apl(S, cab["sec_veu_T1"])[:, 0]
    B["sec_veu_T1"] = afim(R, p - vez(R, cab["sec_veu_T1"]))
    B["f"] = f
    return B


def por_cima(c, M, B, ciclo, folga=.004, voltas=3, teto=.110):
    """Afasta as beiras do véu (`sec_veu_E/D`) o que falta para a manga e o ombro ficarem por dentro do pano, nas duas versões: em cada quadro, o menor
    deslocamento que respeita todos os pontos do ombro ao mesmo tempo. Só desloca, não gira."""
    T = len(M[P + "Hips"])
    if not hasattr(c, "_sob"):
        c._sob = []
        for m in (c.m, c.leve):
            F = m.tris("veu")
            v = m.verts("veu")
            inv = np.full(len(m.V), -1)
            inv[v] = np.arange(len(v))
            for l, o in VEU.items():
                i = m.verts("manga_" + ("E" if l == "Left" else "D"), "vestido_corpo")
                w = m.W[:, m.ossos.index(o)]
                f = F[w[F].max(1) > .08]
                i = i[(m.V[i, 0] * LADOS[l] > .07) & (m.V[i, 0] * LADOS[l] < .37)]                  # ombro e braço; o antebraço sai do pano pela frente
                c._sob.append((m, l, o, v, inv[f], i, w[v]))
    anda = {o: np.zeros((T, 3)) for o in VEU.values()}
    for o in VEU.values():
        M[o] = B[o].copy()
    pior = 0
    for volta in range(voltas + 1):
        regra = {o: [[] for _ in range(T)] for o in VEU.values()}
        pior = 0
        for m, l, o, v, f, i, w in c._sob:
            V, X = m.pele_lote(M, v), m.pele_lote(M, i)
            for q in range(T):
                bv = BVHTree.FromPolygons(V[q].tolist(), f.tolist())
                for x in X[q]:
                    loc, n, k, d = bv.find_nearest(x.tolist(), .07)
                    if loc is None:
                        continue
                    d = x - np.array(loc)
                    n = np.array(n)
                    h = d @ n
                    if h < -.030 or h > .035 or np.linalg.norm(d - n * h) > .006:                 # longe, ou ao lado da beira (a mão que sai do pano)
                        continue
                    g = n * w[f[k]].mean()
                    regra[o][q].append((*g, h + folga + g @ anda[o][q]))                         # g . deslocamento total >= isto
                    pior = max(pior, h)
        if volta == voltas:
            break
        for o in regra:
            d = np.zeros((T, 3))
            for q in range(T):
                if not regra[o][q]:
                    continue
                r = np.array(regra[o][q])
                for _ in range(25):
                    a = r[:, :3] @ d[q] < r[:, 3]
                    novo = np.linalg.solve(r[a, :3].T @ r[a, :3] + 2e-2 * np.eye(3), r[a, :3].T @ r[a, 3]) if a.any() else np.zeros(3)
                    if np.abs(novo - d[q]).max() < 1e-5:
                        break
                    d[q] = .5 * d[q] + .5 * novo
            d = gauss(d, 1.3, ciclo)
            d *= np.minimum(1, teto / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6))
            anda[o] = d
            M[o] = afim(B[o][:, :3, :3], B[o][:, :3, 3] + d)
    for o in anda:
        B[o] = M[o].copy()
    c.rel_sob = (round(max(float(np.linalg.norm(a, axis=1).max()) for a in anda.values()) * 1000), round(pior * 1000, 1))
    return anda


def veu(c, M, C, vento, idle=None, sai=0, entra=4):
    """Regras do Modelador + pêndulo + folga à saia. Devolve {osso: (th, fi)}."""
    B, ps, T, out = base_veu(c, M, C), paineis(), C.T, {}
    ciclo = C.nome.endswith("-loop")
    extra = {k: C["veu_" + k][:, 0] for k in ("T1", "T2")}
    for o in ("sec_veu_T1", "sec_veu_T2"):
        M[o] = B["sec_veu_T1"] if o in B else M[P + "Spine2"]
    if "SEM_PANO" not in os.environ:
        por_cima(c, M, B, ciclo)
    q = np.arange(T)
    for nivel in (("T1", "E", "D"), ("T2",)):
        N = {**M}
        for k in nivel:
            o = ps[k].osso
            if k == "T2":
                R1, p = M["sec_veu_T1"], apl(M["sec_veu_T1"], c.m.cab[o])[:, 0]
                R = prumo(R1, 1 - .4 * B["f"]) @ R1[:, :3, :3]
                B[o] = afim(R, p - vez(R, c.m.cab[o]))
            N["b_" + o] = B[o]
        for o in ("sec_veu_T1", "sec_veu_E", "sec_veu_D", "sec_veu_T2"):
            if o not in N:
                N[o] = M[P + "Spine2"]
        pn = [ps[k] for k in nivel]
        req = np.zeros((T, len(pn)))
        sh = [Sombra(m, {p.osso: "b_" + p.osso for p in pn}) for m in (c.m, c.leve)]
        th0 = np.stack([np.maximum(extra.get(k, np.zeros(T)), 0) for k in nivel], 1)
        if "SEM_PANO" not in os.environ:
            g = A.Grupo(pn, ["veu"], ["vestido_saia", "matraca"], folga=.006, alav=.12)
            req = np.max([A.pisar(m, N, g, 0 * th0, 0 * th0)[0] for m in sh], 0)
        for j, k in enumerate(nivel):
            p = pn[j]
            piso = envelope(req[:, j], 2, 1.6, ciclo)
            ini = None
            if idle:
                a, b = idle[p.osso]
                ini = (a[0], b[0], (a[1] - a[0]) * FPS, (b[1] - b[0]) * FPS)
            th, fi = A.pendulo(sh[0], N, p, np.maximum(piso, -40 if req.max() == 0 else piso) if req.max() > 0 else piso - 40, ciclo, vento, ini=ini, extra=extra.get(k))
            if ciclo:
                th, fi = np.maximum(gauss(th, .6, True), piso if req.max() > 0 else -40), gauss(fi, .6, True)
            else:
                n = len(idle[p.osso][0]) - 1
                th, fi = gauss(th, .6), gauss(fi, .6)
                w1, w2 = 1 - suave(0, entra, q), suave(T - 1 - sai, T - 1, q) if sai else np.zeros(T)
                (a, b) = idle[p.osso]
                th, fi = th * (1 - w1) + a[q % n] * w1, fi * (1 - w1) + b[q % n] * w1
                th, fi = th * (1 - w2) + a[(q - (T - 1)) % n] * w2, fi * (1 - w2) + b[(q - (T - 1)) % n] * w2
            out[p.osso] = (th, fi)
            M[p.osso] = B[p.osso] @ em_volta(p.giro(th, fi), sh[0].cab[p.osso])
    return out


COLAR = dict(teto=48, w=8.5, z=.30, lado=9)


def colar(c, M, C, vento, idle=None, sai=0, entra=4):
    """Pende a prumo; com o tronco para trás encosta no peito e vai com ele (o peito é o piso do pêndulo)."""
    p, T, q = A.Painel("sec_colar", (0, -1), **COLAR), C.T, np.arange(C.T)
    ciclo = C.nome.endswith("-loop")
    ini = None
    if idle:
        a, b = idle["sec_colar"]
        ini = (a[0], b[0], (a[1] - a[0]) * FPS, (b[1] - b[0]) * FPS)
    th, fi = A.pendulo(c.m, M, p, np.zeros(T) + C["colar"][:, 0], ciclo, vento * .4 if vento is not None else None, ini=ini)
    if ciclo:
        th, fi = gauss(th, .6, True), gauss(fi, .6, True)
    else:
        n = len(idle["sec_colar"][0]) - 1
        th, fi = gauss(th, .6), gauss(fi, .6)
        w1, w2, (a, b) = 1 - suave(0, entra, q), suave(T - 1 - sai, T - 1, q) if sai else np.zeros(T), idle["sec_colar"]
        th, fi = th * (1 - w1) + a[q % n] * w1, fi * (1 - w1) + b[q % n] * w1
        th, fi = th * (1 - w2) + a[(q - (T - 1)) % n] * w2, fi * (1 - w2) + b[(q - (T - 1)) % n] * w2
    M["sec_colar"] = M[P + "Spine2"] @ em_volta(p.giro(th, fi), c.m.cab["sec_colar"])
    return {"sec_colar": (th, fi)}


# ==========================================================================
# A cena dela
# ==========================================================================
class Cena(ML.Cena):
    def __init__(self, ficha, trab):
        super().__init__(ficha, trab)
        for m in (self.m, self.leve):                                            # o véu que vai com a cabeça e as costas, para ela assentar por cima dele
            f, solto = np.asarray(m.peca["veu"]), m.W[:, [m.ossos.index(o) for o in m.ossos if o.startswith("sec_") or "Arm" in o]].sum(1)
            m.peca["veu_alto"] = f[solto[m.F[f]].max(1) < .05]

    def canais(self, nome, T):
        C = Canais(T, self.f.parado)
        C.nome = nome
        return C

    def fecha(self, C, saia=None, vento=None, idle=None, sai=10, sai_saia=None, entra=4):
        """Corpo, prato, saia, véu e colar."""
        ciclo = C.nome.endswith("-loop")
        M, rel = self.corpo(C)
        prato(self, M, C)
        I = None if ciclo else self.M_idle
        for o in PE.SAIA:
            M[o] = M[P + "Hips"].copy()
        if "SEM_PANO" not in os.environ:
            if ciclo:
                self.saia_solta(M, ciclo=True, **(saia or {}))
            else:
                self.saia_solta(M, idle=I, sai=max(sai if sai_saia is None else sai_saia, 0), entra=entra, **(saia or {}))
        pi = None if ciclo else self.p_idle
        r = veu(self, M, C, vento, pi, max(sai, 0), entra) | colar(self, M, C, vento, pi, max(sai, 0), entra)
        self.rel_panos = {o: (round(float(a.min()), 1), round(float(a.max()), 1), round(float(abs(b).max()), 1)) for o, (a, b) in r.items()} | {"manga por dentro do véu (anda, sobra mm)": getattr(self, "rel_sob", None)}
        return M, rel, r

    def idle(self):
        if not hasattr(self, "M_idle"):
            C = parada_viva(self)
            self.C["idle-loop"] = C
            self.M_idle, self.r_idle, self.p_idle = self.fecha(C, vento=self.f.brisa(C.T))
        return self.M_idle, self.r_idle

    def acao(self, C, entra=5, sai=10, **kw):
        self.idle()
        A.costura(C, self.C["idle-loop"], entra, max(sai, 0))
        M, rel, _ = self.fecha(C, sai=sai, **kw)
        return M, rel

    def ciclo(self, C, **kw):
        self.idle()
        for k in C:
            C[k][-1] = C[k][0]
        M, rel, _ = self.fecha(C, **kw)
        return M, rel


def mao(C, l, *ks):
    """Chaves da mão: (quadro, palma no mundo (m), para onde vão os dedos, para onde vai o polegar[, cotovelo]); None = parado."""
    k = l[0]
    P0, Q0, C0 = (C.padrao[n + k] for n in ("mao", "maoq", "cot"))
    ps, qs, cs, ant = [], [], [], Q0
    for x in ks:
        q, p = x[0], x[1]
        ps.append((q, P0 if p is None else p))
        if len(x) > 2 and x[2] is not None:
            v = ML.quadro(x[2], x[3])
        elif p is None:
            v = Q0
        else:
            v = None
        if v is not None:
            v = -v if v @ ant < 0 else v
            ant = v
            qs.append((q, v))
        if p is None or len(x) > 4:
            cs.append((q, C0 if p is None else x[4]))
    C.chaves("mao" + k, *ps)
    if qs:
        C.chaves("maoq" + k, *qs)
    if cs:
        C.chaves("cot" + k, *cs)


# ==========================================================================
# Ações
# ==========================================================================
def parada_viva(c):
    """Respira fundo, de cantora: o peito enche em dois tempos e as mãos sobem com ele; do 50 ao 80 a cabeça inclina-se para a direita dela, a escutar um nome."""
    T = 110
    C = c.canais("idle-loop", T)
    z, ar = np.zeros(T), onda(T, (2, 1, -.25))
    C.soma("quadril", np.c_[onda(T, (1, .008, .02)), onda(T, (1, .003, .2)), .001 * ar - .0006 * onda(T, (1, 1, .0))])
    C.soma("quadril_r", np.c_[z, onda(T, (1, .7, .03)), onda(T, (1, .5, .1))])
    C.soma("sp0", np.c_[-.3 * ar, onda(T, (1, -.4, .03)), z])
    C.soma("sp1", np.c_[-.9 * onda(T, (2, 1, -.27)), onda(T, (1, -.3, .0)), z])
    C.soma("sp2", np.c_[-1.1 * onda(T, (2, 1, -.29)), z, z])
    for k, s in (("L", 1), ("R", -1)):
        C.soma("omb" + k, np.c_[z, -s * 1.3 * onda(T, (2, 1, -.31)), z])
    esc = C.curva((1, 0), (48, 0), (58, 1), (74, 1), (88, 0), (110, 0))
    C.soma("pesc", np.c_[1.2 * onda(T, (2, 1, -.33)) - 1.5 * esc, -4.5 * esc, -4 * esc])
    C.soma("cabeca", np.c_[.8 * onda(T, (2, 1, -.37)) - 1.0 * esc, -8 * esc, -6 * esc])
    C.soma("maoL", np.c_[z, z, .0035 * onda(T, (2, 1, -.34))])
    C.soma("maoR", np.c_[.003 * onda(T, (1, 1, .3)), z, .006 * onda(T, (2, 1, -.36))])
    for k in C:
        C[k][-1] = C[k][0]
    return C


def andar(c):
    """Passo de 440, liso: a cabeça e o prato vão nivelados, quem mexe é a saia."""
    T = 34
    C, v = c.canais("walk-loop", T), VEL["walk-loop"]
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    passada(C, "R", 0, v, .60, -.010, -.088, .050, 12, -34, -34, fora=7, abre=.006)
    passada(C, "L", .5, v, .60, -.010, .088, .050, 12, -34, -34, fora=6, abre=.006)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = pé direito à frente em 0; 2 = cada passo
    C["quadril"] = np.c_[-.012 * k(1, .22), z, -.021 - .008 * k(2, .02)]
    C["quadril_r"] = np.c_[z + 1.5, 1.6 * k(1, .20), 5 * k(1, .0)]
    C["sp0"] = np.c_[z + .8, -.8 * k(1, .20), -2.4 * k(1, .02)]
    C["sp1"] = np.c_[z + .2, -.8 * k(1, .22), -3.0 * k(1, .04)]
    C["sp2"] = np.c_[z - .4, -.4 * k(1, .24), -2.8 * k(1, .06)]
    C["pesc"] = np.c_[1.0 + .3 * k(2, .1), z, 1.5 * k(1, .05)]
    C["cabeca"] = np.c_[2.2 + .4 * k(2, .14), .3 * k(1, .25), 1.5 * k(1, .06)]
    C["ombL"] = np.c_[z, 4 + .6 * k(2, .1), z]
    C["ombR"] = np.c_[z, -4 - .6 * k(2, .1), z]
    C.soma("maoL", np.c_[.4 * C["quadril"][:, 0], .006 * k(1, .05), -.014 - .0035 * k(2, .12)])          # o prato quase não sobe nem desce
    C.soma("maoR", np.c_[.4 * C["quadril"][:, 0], -.012 * k(1, .05), -.014 - .005 * k(2, .16)])
    C["veu_T1"], C["veu_T2"] = (z + 1.5)[:, None], (3 + 1.5 * k(2, .30))[:, None]
    return c.ciclo(C, vento=np.tile([0, 1.0, 0.], (T, 1)), saia=dict(ar=.965, k=ANDA))


def correr(c):
    """Passo de 640, dez graus à frente; a direita faz concha diante da chama e o véu abre-se para trás."""
    T = 20
    C, v = c.canais("run-loop", T), VEL["run-loop"]
    f, z = np.arange(T) / (T - 1), np.zeros(T)
    passada(C, "R", 0, v, .40, .010, -.075, .115, 4, -46, -62, fora=4, abre=.008)
    passada(C, "L", .5, v, .40, .010, .075, .115, 4, -46, -62, fora=4, abre=.008)
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.008 * k(1, .20), z - .010, -.050 - .017 * k(2, .34)]
    C["quadril_r"] = np.c_[z + 5, 1.8 * k(1, .20), 7 * k(1, .0)]
    C["sp0"] = np.c_[z + 2.5, -.9 * k(1, .20), -3.4 * k(1, .02)]
    C["sp1"] = np.c_[z + 2.0, -.9 * k(1, .22), -4.2 * k(1, .04)]
    C["sp2"] = np.c_[1.5 + .6 * k(2, .1), z, -3.4 * k(1, .06)]
    C["pesc"] = np.c_[-3 + .5 * k(2, .1), z, 2 * k(1, .05)]
    C["cabeca"] = np.c_[-3 + .8 * k(2, .14), z, 2 * k(1, .06)]
    C["ombL"], C["ombR"] = np.c_[z, z + 2, z - 3], np.c_[z, z - 2, z + 4]
    so = lambda l, *x: mao(C, l, (1, *x), (T, *x))  # noqa: E731
    so("Left", (.105, -.335, .985), PZ.FRENTE_E, PZ.FORA_E, (.5, .45, -1))
    so("Right", (-.020, -.352, 1.055), PZ.uni(.42, -.88, .15), PZ.uni(-.10, .05, 1), (-1, .5, -.9))
    b = .55 * (C["quadril"][:, 2] + .050)
    C.soma("maoL", np.c_[z, .006 * k(2, .2), b]), C.soma("maoR", np.c_[z, .006 * k(2, .2), b])
    C["dedR"] = np.tile(CONCHA, (T, 1))
    C["prato_i"] = np.c_[2 + 2.0 * k(2, .3), 1.5 * k(1, .2)]
    C["veu_T1"], C["veu_T2"] = (z + 7)[:, None], (13 + 4 * k(2, .45))[:, None]
    C["veu_rumoL"], C["veu_rumoR"] = (z + 6)[:, None], (z + 6)[:, None]
    return c.ciclo(C, vento=np.tile([0, 4.2, 0.], (T, 1)), saia=dict(ar=.955, k={**ANDA, "amassa": 110.}))


CONCHA = ML.dedos({"Index": (12, 18, 10), "Middle": (14, 20, 12), "Ring": (16, 22, 13), "Pinky": (20, 24, 14)}, (4, 6))
ABERTA, VAZIA, PLANA, FECHADA = ML.dedos(PZ.ABERTA, (8, 10)), ML.dedos(PZ.VAZIA, (4, 6)), ML.dedos(PZ.PLANA, (0, 14)), ML.dedos(PZ.FECHADA, (0, -10))


def bater(c):
    """Guarda a vela do lado esquerdo e afasta com a palma. Arma-se no 4,4 e fica armada até o 13,6 (0,31 s, o tempo de ver o golpe); o pé sai no 12,5, a mão no 14; acerta no peito do outro no 16 (0,50 s)."""
    T = 37
    C = c.canais("attack", T)
    C.chaves("quadril", (1, None), (4.4, (.013, .042, -.032)), (13, (.015, .050, -.040)), (16, (.006, -.150, -.050)), (19, (.004, -.160, -.052)), (24, (0, -.120, -.040)), (31, (0, -.02, -.014)), (T, None))
    C.chaves("quadril_r", (1, None), (4.4, (0, 0, -9)), (13, (0, 0, -10)), (15.6, (2, 0, 13)), (19, (2, 0, 13)), (25, (1, 0, 7)), (T, None))
    for n, a, d in (("sp0", .30, 0), ("sp1", .36, .3), ("sp2", .34, .6)):                       # a volta sobe do quadril para o peito
        C.chaves(n, (1, None), (4.4, (-3 * a, 0, -14 * a)), (12.6 + d, (-4 * a, 0, -15 * a)), (15.7 + d / 2, (12 * a, 0, 25 * a)), (19, (13 * a, 0, 26 * a)), (25, (5 * a, 0, 13 * a)), (33, (0, 0, 1 * a)), (T, None))
    C.chaves("pesc", (1, None), (4.4, (1, 0, 10)), (12.8, (2, 0, 11)), (16, (-4, 0, -15)), (19, (-2, 0, -13)), (24, (3, 0, 0)), (31, (3, 0, 3)), (T, None))
    C.chaves("cabeca", (1, None), (4.4, (4, 0, 12)), (12.8, (4.4, 0, 13)), (16, (-4, 0, -20)), (18, (0, 0, -14)), (24, (9, 0, 8)), (29, (8, 0, 8)), (T, None))     # depois de bater, os olhos voltam à vela
    C.chaves("ombL", (1, None), (4.4, (0, 1, -6)), (13, (0, 1, -7)), (16, (0, 3, 5)), (22, (0, 3, 4)), (T, None))
    C.chaves("ombR", (1, None), (4.4, (0, 6, -10)), (13.4, (0, 6, -11)), (16.3, (0, 1, 15)), (19, (0, 1, 15)), (26, (0, -2, 6)), (T, None))
    guarda = (PZ.uni(.18, -1, .04), PZ.uni(1, .18, .05), (.5, .7, -1))
    mao(C, "Left", (1, None), (5.2, (.200, -.266, 1.000), *guarda), (13, (.203, -.262, .998), *guarda), (16, (.232, -.305, .996), *guarda), (22, (.226, -.305, .998), *guarda), (T, None))
    PALMA = (PZ.uni(.02, -.24, 1), PZ.uni(1, .18, .05), (-1, .4, -1))
    mao(C, "Right", (1, None), (4.4, (-.212, -.232, 1.215), *PALMA), (13.6, (-.216, -.222, 1.221), *PALMA),
        (16, (-.050, -.760, 1.300), PZ.uni(.02, -.36, 1), PZ.uni(1, .10, .05), (-1, .3, -1)), (17, (-.042, -.790, 1.298), PZ.uni(.02, -.36, 1), PZ.uni(1, .10, .05), (-1, .3, -1)), (19, (-.042, -.790, 1.296), PZ.uni(.02, -.36, 1), PZ.uni(1, .10, .05), (-1, .3, -1)),
        (25, (-.130, -.520, 1.180), PZ.uni(.05, -.70, .70), PZ.uni(.50, .40, .60), (-.8, .4, -1)), (30, (-.165, -.365, 1.040), PZ.uni(.08, -.98, .25), PZ.uni(-.75, -.02, .60), (-.4, .5, -1)), (T, None))
    C.chaves("dedR", (1, None), (4.4, PLANA), (19, PLANA), (28, VAZIA), (T, None))
    C.chaves("abreR", (1, 0), (4.4, 3), (13, 4), (16, 7), (19, 7), (27, 0), (T, 0))
    # passo de 280 com o direito; o esquerdo empurra e o calcanhar levanta
    C.chaves("peR", (1, None), (12.5, None), (15.6, (-.092, -.286)), (22, (-.092, -.286)), (30, None), (T, None))
    C.chaves("altR", (1, 0), (12.5, 0), (14, .042), (15.6, 0), (22, 0), (26, .035), (30, 0), (T, 0))
    C.chaves("incR", (1, 0), (12.5, 0), (14, -6), (15.6, 9), (16.8, 0), (21.5, 0), (24, -16), (28, 4), (30, 0), (T, 0))
    C.chaves("incL", (1, 0), (12.5, 0), (15.6, -18), (20, -20), (28, 0), (T, 0))
    C.chaves("girR", (1, None), (12.5, None), (15.6, 4), (22, 4), (30, None), (T, None))
    # a beira direita do véu recua e o braço sai pela frente do pano
    C.chaves("veu_segueR", (1, None), (5.2, .80), (13, .78), (16.5, .60), (20, .60), (32, None), (T, None))
    C.chaves("veu_segueL", (1, None), (5.2, .80), (16.5, .65), (20, .65), (32, None), (T, None))
    C.chaves("veu_rumoR", (1, 0), (5.2, 12), (13, 14), (16.5, 25), (20, 25), (32, 0), (T, 0))
    C.chaves("prato_i", (1, None), (4, (-3, 2)), (8, (1, 0)), (13, (0, 0)), (16, (4, -3)), (19, (1, 1)), (24, (-1, 0)), (31, (0, 0)), (T, None))
    return c.acao(C, sai=8, saia=dict(ar=.93, k=ANDA))


def apanhar(c):
    """Fecha-se em volta da vela: meia volta de 25 graus, ombros à frente e queixo no peito; a chama quase apaga."""
    T = 16
    C = c.canais("hit", T)
    C.chaves("quadril", (1, None), (4, (.004, .040, -.048)), (6, (.004, .042, -.050)), (10, (.002, .022, -.028)), (T, None))
    C.chaves("quadril_r", (1, None), (4, (3, 0, -9)), (6, (3, 0, -9)), (10, (2, 0, -4)), (T, None))
    for n, a in (("sp0", .34), ("sp1", .34), ("sp2", .32)):
        C.chaves(n, (1, None), (4, (18 * a, 0, -16 * a)), (6, (17 * a, 0, -17 * a)), (10, (8 * a, 0, -8 * a)), (T, None))
    C.chaves("pesc", (1, None), (3, (-4, 0, 0)), (5, (8, 0, 4)), (7, (7, 0, 5)), (11, (1, 0, 3)), (T, None))
    C.chaves("cabeca", (1, None), (3, (-6, 0, 2)), (5, (12, 0, 6)), (7, (11, 0, 7)), (11, (2, 0, 5)), (T, None))
    C.chaves("ombL", (1, None), (4, (0, -5, -9)), (7, (0, -4, -8)), (T, None))
    C.chaves("ombR", (1, None), (4, (0, 5, 9)), (7, (0, 4, 8)), (T, None))
    mao(C, "Left", (1, None), (4, (.045, -.315, .975), PZ.uni(-.45, -1, .04), PZ.uni(1, -.45, .05), (.5, .5, -1)), (7, (.045, -.318, .978), PZ.uni(-.45, -1, .04), PZ.uni(1, -.45, .05), (.5, .5, -1)), (T, None))
    mao(C, "Right", (1, None), (2.6, (-.150, -.320, 1.02), PZ.uni(.30, -.95, .18), PZ.uni(-.75, -.05, .65), (-.8, .5, -1)), (4.5, (-.080, -.330, 1.060), PZ.uni(.42, -.88, .20), PZ.uni(-.10, .05, 1), (-.8, .5, -1)), (7, (-.080, -.332, 1.060), PZ.uni(.42, -.88, .20), PZ.uni(-.10, .05, 1), (-.8, .5, -1)),
        (11.5, (-.140, -.312, 1.005), PZ.uni(.25, -.95, .10), PZ.uni(-.80, -.05, .60), (-1, .5, -.8)), (T, None))
    C.chaves("dedR", (1, None), (4, CONCHA), (8, CONCHA), (T, None))
    C.chaves("chama", (1, 1), (3, .30), (5, .34), (9, .9), (11, 1.12), (T, 1))
    C.chaves("prato_i", (1, None), (3, (6, -4)), (5, (-3, 2)), (8, (1, 0)), (T, None))
    C.chaves("veu_segueL", (1, None), (4, .55), (7, .55), (T, None))
    C.chaves("veu_segueR", (1, None), (4, .55), (7, .55), (T, None))
    return c.acao(C, entra=2, sai=6, saia=dict(ar=.95))


def alertar(c):
    """Viu-te: a cabeça vira de uma vez e os ombros sobem; a vela vai acima da testa para te ver a cara e a direita fecha-se nas tabuinhas. Pose forte do 12 ao 22."""
    T = 35
    C = c.canais("alert", T)
    C.chaves("quadril", (1, None), (4, (0, .018, .006)), (7, (0, .016, -.010)), (12, (.012, -.018, -.004)), (22, (.012, -.022, -.005)), (T, None))
    C.chaves("quadril_r", (1, None), (4, (-2, 0, 0)), (12, (1, 0, -4)), (22, (1, 0, -4)), (T, None))
    C.chaves("sp0", (1, None), (4, (-3, 0, 0)), (12, (1, 0, -2)), (22, (2, 0, -2)), (T, None))
    C.chaves("sp1", (1, None), (4, (-4, 0, 0)), (12, (1, -2, -2)), (22, (2, -2, -2)), (T, None))
    C.chaves("sp2", (1, None), (4, (-4, 0, 0)), (12, (1, -2, -2)), (22, (2, -2, -2)), (T, None))
    C.chaves("pesc", (1, None), (3, (-6, 0, 3)), (5, (-6, 0, 5)), (12, (3, 3, 5)), (22, (4, 3, 5)), (T, None))
    C.chaves("cabeca", (1, None), (3, (-8, 0, 3)), (5, (-8, 0, 4)), (12, (3, 5, 5)), (22, (4, 5, 5)), (T, None))
    C.chaves("ombL", (1, None), (4, (0, -8, 0)), (12, (0, -15, 10)), (22, (0, -14, 10)), (30, (0, 0, 0)), (T, None))
    C.chaves("ombR", (1, None), (4, (0, 8, 0)), (12, (0, -2, 6)), (22, (0, -2, 6)), (T, None))
    mao(C, "Left", (1, None), (4, (.150, -.335, 1.050)), (8, (.270, -.385, 1.330), PZ.uni(.65, -1, .15), PZ.uni(1, .65, .05), (.2, -.5, -1)), (12, (.385, -.292, 1.540), PZ.uni(1.3, -1, .25), PZ.uni(1, 1.3, .05), (0, -.8, -1)), (22, (.385, -.298, 1.534), PZ.uni(1.3, -1, .25), PZ.uni(1, 1.3, .05), (0, -.8, -1)),
        (28, (.235, -.370, 1.215), PZ.uni(.30, -1, .06), PZ.uni(1, .30, .05), (.45, .1, -1)), (T, None))
    mao(C, "Right", (1, None), (4, (-.085, -.350, 1.110), PZ.uni(.35, -.90, .20), PZ.uni(-.60, -.05, .80), (-1, .4, -.7)), (9, (-.060, -.262, 1.100), PZ.uni(.90, -.35, .25), PZ.uni(-.25, .05, 1), (-1, .2, -.5)), (12, (-.058, -.232, 1.090), PZ.uni(1, -.10, .30), PZ.uni(-.25, .10, 1), (-1, .1, -.5)), (22, (-.058, -.230, 1.088), PZ.uni(1, -.10, .30), PZ.uni(-.25, .10, 1), (-1, .1, -.5)),
        (27, (-.110, -.290, 1.050), PZ.uni(.55, -.80, .12), PZ.uni(-.60, -.10, .75), (-1, .4, -.6)), (T, None))
    C.chaves("dedR", (1, None), (5, CONCHA), (9, CONCHA), (12, FECHADA), (22, FECHADA), (27, VAZIA), (T, None))
    C.chaves("veu_segueL", (1, None), (5, .8), (12, .60), (22, .60), (32, None), (T, None))
    C.chaves("veu_rumoL", (1, 0), (12, 20), (22, 20), (32, 0), (T, 0))
    C.chaves("chama", (1, 1), (6, .7), (10, .85), (14, 1.15), (22, 1.1), (T, 1))
    C.chaves("prato_i", (1, None), (5, (-4, 1)), (12, (2, 0)), (16, (0, 0)), (26, (3, 0)), (T, None))
    M, rel = c.acao(C, entra=2, sai=9, saia=dict(ar=.96))
    # com o braço erguido o linho dobrava sobre si junto ao pescoço e o forro saía num risco escuro: a beira esquerda deita 21 graus para trás e desliza
    q = np.arange(1, T + 1)
    w = suave(4, 10, q) * suave(32, 23, q)
    acompanha(c, M, "Left", eixo_ang((-.755, -.084, .651), 21.1 * w), w[:, None] * [-.013, -.025, -.003])
    return M, rel


ABRE_E, ABRE_D = (.545, -.170, 1.240), (-.545, -.170, 1.240)


def asas(C, q=None):
    """Chaves do corpo na pose de chamar, como valores do canal (sem o que mexe)."""
    return dict(sp2=(-4, 0, 0), sp1=(-2, 0, 0), pesc=(-2, 0, 0), cabeca=(-4, 0, 0), ombL=(0, -4, 0), ombR=(0, 4, 0), cotL=(.1, .0, -1), cotR=(-.1, .0, -1), maoL=ABRE_E, maoR=ABRE_D,
                maoqL=ML.quadro(PZ.uni(1, -.45, .10), PZ.uni(.45, 1, .0)), maoqR=ML.quadro(PZ.uni(-1, -.45, .10), PZ.uni(-.45, 1, .0)), veu_abreL=8, veu_abreR=8, abreR=5)


def chamado(c):
    """Os canais do `call-loop`."""
    T = 46
    C = c.canais("call-loop", T)
    z, ar = np.zeros(T), onda(T, (1, 1, -.20))
    for k, v in asas(C).items():
        C[k] = np.tile(np.atleast_1d(np.asarray(v, float)), (T, 1))
    nome = C.curva((1, 0), (11, 0), (15, 1), (19, .85), (24, 0), (33, 0), (37, 1), (40, .85), (45, 0), (T, 0))      # dois nomes por volta
    C.soma("quadril", np.c_[z, -.006 * nome, .002 * ar])
    C.soma("sp1", np.c_[-1.4 * ar + 1.2 * nome, z, z]), C.soma("sp2", np.c_[-1.8 * ar + 1.4 * nome, z, z])
    C.soma("pesc", np.c_[3.0 * nome - .5 * ar, z, z]), C.soma("cabeca", np.c_[3.5 * nome - 1.0 * ar, z, z])
    C.soma("ombL", np.c_[z, -2.0 * ar, z]), C.soma("ombR", np.c_[z, 2.0 * ar, z])
    s = onda(T, (1, .020, -.25))
    C.soma("maoL", np.c_[-.18 * s, z, s]), C.soma("maoR", np.c_[.18 * s, z, s])
    C["chama"] = (1.12 + .16 * nome)[:, None]
    for k in C:
        C[k][-1] = C[k][0]
    return C


def chamar(c):
    """Braços abertos, palmas para cima, o véu em duas asas: as mãos sobem e descem com o fôlego e a cabeça avança duas vezes, um nome de cada vez."""
    C = chamado(c)
    M, rel = c.ciclo(C, vento=c.f.brisa(C.T))
    c.C["call-loop"] = C
    c.p_call = {o: None for o in ()}
    return M, rel


def chamou(c):
    """Diz o nome certo (o morto descansa no 10), as mãos descem juntas e a cabeça baixa; as asas fecham; levanta os olhos."""
    T = 30
    c.idle()
    L = chamado(c)
    C = c.canais("call_end", T)
    x = {k: v[0] for k, v in L.items()}
    vl = {k: (v[1] - v[-2]) / 2 for k, v in L.items()}
    C.chaves("quadril", (1, x["quadril"]), (8, x["quadril"] + [0, -.014, -.004]), (16, (0, .002, -.012)), (22, (0, .002, -.012)), (T, None))
    C.chaves("sp1", (1, x["sp1"]), (4, x["sp1"] - [1.5, 0, 0]), (9, (2, 0, 0)), (16, (2, 0, 0)), (22, (2, 0, 0)), (T, None))
    C.chaves("sp2", (1, x["sp2"]), (4, x["sp2"] - [2, 0, 0]), (9, (1, 0, 0)), (16, (2, 0, 0)), (22, (2, 0, 0)), (T, None))
    C.chaves("pesc", (1, x["pesc"]), (4, x["pesc"] - [1.5, 0, 0]), (9, (5, 0, 0)), (16, (9, 0, 0)), (22, (9.5, 0, 0)), (T, None))
    C.chaves("cabeca", (1, x["cabeca"]), (4, x["cabeca"] - [2, 0, 0]), (9, (3, 0, 0)), (17, (15, 0, 0)), (22, (15.5, 0, 0)), (T, None))
    C.chaves("ombL", (1, x["ombL"]), (8, x["ombL"]), (17, (0, 5, 0)), (22, (0, 5, 0)), (T, None))
    C.chaves("ombR", (1, x["ombR"]), (8, x["ombR"]), (17, (0, -5, 0)), (22, (0, -5, 0)), (T, None))
    E1, D1 = PZ.uni(1, -.45, .10), PZ.uni(-1, -.45, .10)
    mao(C, "Left", (1, x["maoL"], E1, PZ.uni(.45, 1, .0), x["cotL"]), (8, x["maoL"] + [-.004, -.012, .012], E1, PZ.uni(.45, 1, .0), x["cotL"]), (12, (.420, -.330, 1.150), PZ.uni(.55, -.85, .08), PZ.uni(.85, .55, 0), (.45, .4, -1)), (17, (.112, -.312, .985), PZ.FRENTE_E, PZ.FORA_E, COT_E), (22, (.110, -.312, .982), PZ.FRENTE_E, PZ.FORA_E, COT_E), (T, None))
    mao(C, "Right", (1, x["maoR"], D1, PZ.uni(-.45, 1, .0), x["cotR"]), (8, x["maoR"] + [.004, -.012, .012], D1, PZ.uni(-.45, 1, .0), x["cotR"]), (12, (-.420, -.330, 1.140), PZ.uni(-.55, -.85, .08), PZ.uni(-.85, .55, 0), (-.45, .4, -1)), (17, (-.126, -.305, .968), PZ.FRENTE_D, PZ.FORA_D, COT_D), (22, (-.124, -.305, .965), PZ.FRENTE_D, PZ.FORA_D, COT_D), (T, None))
    for k in "LR":
        C.chaves("veu_abre" + k, (1, 8), (9, 8), (20, 0), (T, 0))
    C.chaves("abreR", (1, 5), (9, 5), (17, 0), (T, 0))
    C.chaves("chama", (1, x["chama"]), (8, 1.3), (13, .8), (20, 1), (T, 1))
    C.chaves("prato_i", (1, None), (12, (3, 2)), (18, (-2, 0)), (24, (0, 0)), (T, None))
    # sai na velocidade do laço e chega na do parado
    q = np.arange(T)
    for k in C:
        if k in vl and np.abs(vl[k]).max() > 0:
            C[k] = C[k] + vl[k] * (q * (1 - suave(0, 5, q)))[:, None]
    A.costura(C, c.C["idle-loop"], 0, 8)
    if not hasattr(c, "c_call"):
        c.c_call = c.fecha(L, vento=c.f.brisa(L.T))
    guarda, c.M_idle = c.M_idle, {k: np.concatenate([c.c_call[0][k][:1], c.c_call[0][k][1:T // 2], c.M_idle[k][-(T - T // 2):]]) for k in c.M_idle}
    pg, c.p_idle = c.p_idle, {o: tuple(np.concatenate([c.c_call[2][o][j][:T // 2], c.p_idle[o][j][-(T - T // 2):]]) for j in (0, 1)) for o in c.p_idle}
    try:
        M, rel, _ = c.fecha(C, sai=8, saia=dict(ar=.96))
    finally:
        c.M_idle, c.p_idle = guarda, pg
    # os panos acabam exatamente nos do parado
    w, j, V = suave(T - 9, T - 1, q)[:, None, None], (q - (T - 1)) % (len(guarda[P + "Hips"]) - 1), {}
    for o in (*PE.SAIA, "sec_veu_T1", "sec_veu_E", "sec_veu_D", "sec_veu_T2", "sec_colar"):
        pai = c.m.pai[o]
        V[o] = np.linalg.inv(M[pai]) @ M[o] * (1 - w) + (np.linalg.inv(guarda[pai]) @ guarda[o])[j] * w
    for o, x in V.items():
        M[o] = M[c.m.pai[o]] @ x
    return M, rel


CORPO = ["vestido_corpo", "vestido_cintura", "gola", "cabeca", "cabelo", "veu_alto"]
MOLE = ML.dedos({"Index": (16, 26, 14), "Middle": (20, 30, 16), "Ring": (24, 34, 18), "Pinky": (28, 36, 18)}, (6, 4))
VEU_SOLTO = dict(cima=["sec_veu_T1", "sec_veu_E", "sec_veu_D"], baixo=["sec_veu_T2"], pano=["veu", "veu_beira"], pernas=["vestido_corpo", "vestido_cintura", "vestido_saia"],
                 coxa=.080, joelho=.058, quadril=.110, folga=.010, ancora=P + "Spine2")


def acompanha(c, M, l, R, d):
    """Gira (R) e desloca (d) uma beira do véu em volta do alto do ombro, em metros do mundo."""
    o = VEU[l]
    pino, V = apl(M[P + "Spine2"], c.m.cab[o] + [0, 0, .13])[:, 0], M[o]
    M[o] = afim(R @ V[:, :3, :3], vez(R, V[:, :3, 3] - pino) + pino + d)


def sossega(c, M, oss, w):
    """Leva estes ossos, vistos do pai, à pose do último quadro; `w` (T,): 1 onde já lá estão. A simulação ainda ajeitava a saia com o corpo parado."""
    for o in oss:
        pai, Q = M[c.m.pai[o]], c.m.rest[o][:3, :3]
        B = np.linalg.inv(pai) @ M[o]
        e = np.linalg.norm(B[:, :3, :3] @ Q, axis=1)
        R, d = B[:, :3, :3] @ Q / e[:, None], apl(B, c.m.cab[o])[:, 0]
        R = A.slerp(R, np.broadcast_to(R[-1], R.shape), w)
        e, d = (x * (1 - w[:, None]) + x[-1] * w[:, None] for x in (e, d))
        N = R * e[:, None] @ Q.T
        M[o] = pai @ afim(N, d - vez(N, np.broadcast_to(c.m.cab[o], d.shape)))


def cobre_pernas(c, M, peso, parado, folga=.007, voltas=10):
    """Último acerto da saia com ela no chão: em cada quadro, o menor giro, passo e escala dos três ossos da frente que deixa as pernas `folga` metros por baixo do pano,
    nas duas versões, sem subir a barra, sem entrar no chão e sem esticar. A simulação usa cápsulas e os joelhos da malha furavam. `peso` (T,): 0 nos quadros que não mudam; `parado` (T,): 1 onde fica
    com o acerto do último quadro, para o corpo caído não tremer."""
    from comum.saia import expm
    oss = ["sec_saia_F", "sec_saia_FE", "sec_saia_FD"]
    T, J = len(peso), len(oss)
    Q = [c.m.rest[o][:3, :3] for o in oss]
    dados = []
    for m in (c.m, c.leve):
        v = m.verts("vestido_saia")
        inv = np.full(len(m.V), -1)
        inv[v] = np.arange(len(v))
        F, W, V0 = inv[m.tris("vestido_saia")], m.W[v], m.V[v]
        ij = [m.ossos.index(o) for o in oss]
        e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
        l0 = np.linalg.norm(V0[e[:, 0]] - V0[e[:, 1]], axis=1)
        k = (l0 > .012) & (W[e][:, :, ij].sum(2).max(1) > .1)
        fp = m.tris("meia_E", "meia_D")
        b = np.array([(i, j, 5 - i - j) for i in range(6) for j in range(6 - i)]) / 5.          # a perna amostrada também a meio das faces
        dados.append((m, v, F, W, V0, ij, e[k], l0[k], V0[:, 2] < .17, fp, b))
    X0, x, guia, quadros = np.zeros((T, J, 9)), np.zeros((J, 9)), None, np.nonzero(peso > .01)[0]
    for t in [*quadros, None, *quadros]:                                         # a segunda volta parte do caminho já alisado e quase não sai dele
        if t is None:
            guia = gauss(X0.reshape(T, -1), 1.3).reshape(T, J, 9)
            continue
        A0 = [M[o][t] for o in oss]
        piv = [A[:3, :3] @ c.m.cab[o] + A[:3, 3] for A, o in zip(A0, oss)]
        B0 = [A[:3, :3] @ q_ for A, q_ in zip(A0, Q)]

        def monta(j, y):
            A = expm(y[:3]) @ (B0[j] * np.exp(y[6:9])) @ Q[j].T
            return A, piv[j] + y[3:6] - A @ c.m.cab[oss[j]]
        base = []
        for m, v, F, W, V0, ij, e, l0, barra, fp, b in dados:
            tudo = m.pele_lote({o: a[t:t + 1] for o, a in M.items()}, v)[0]
            fixo = tudo - sum(W[:, i, None] * (V0 @ A[:3, :3].T + A[:3, 3]) for i, A in zip(ij, A0))
            pf = np.unique(fp)
            L = np.zeros((len(m.V), 3))
            L[pf] = m.pele_lote({o: a[t:t + 1] for o, a in M.items()}, pf)[0]
            base.append((tudo, fixo, np.einsum("ka,fax->fkx", b, L[fp]).reshape(-1, 3)))
        x = x * .8 if guia is None else guia[t].copy()
        for volta in range(voltas if guia is None else 5):
            H, g = np.zeros((9 * J, 9 * J)), np.zeros(9 * J)
            for (m, v, F, W, V0, ij, e, l0, barra, fp, b), (tudo, fixo, pe) in zip(dados, base):
                n = len(v)
                V, D = fixo.copy(), np.zeros((n, 3, 9 * J))
                for j in range(J):
                    A, d = monta(j, x[j])
                    w = W[:, ij[j], None]
                    V += w * (V0 @ A.T + d)
                    for a in range(9):
                        y = x[j].copy()
                        y[a] += 1e-4
                        A2, d2 = monta(j, y)
                        D[:, :, 9 * j + a] = w * (V0 @ (A2 - A).T + d2 - d) / 1e-4
                R, L = [], []

                def junta(lin, r, k):
                    f = np.sqrt(np.broadcast_to(k, r.shape))
                    L.append(lin * f[:, None])
                    R.append(r * f)
                for a in range(3):
                    junta(D[:, a], V[:, a] - tudo[:, a], .12 / n)
                bv, wf = BVHTree.FromPolygons(V.tolist(), F.tolist()), W[:, ij].sum(1)
                lin, r = [], []
                for p in pe:
                    loc, no_, f, _ = bv.find_nearest(p.tolist(), .12)
                    if loc is None or wf[F[f]].mean() < .3:
                        continue
                    no_ = np.array(no_)
                    h = (p - np.array(loc)) @ no_ + folga
                    if h > 0:
                        bb = np.clip(np.linalg.lstsq(np.r_[V[F[f]].T, np.ones((1, 3))], np.r_[np.array(loc), 1], rcond=None)[0], 0, 1)
                        lin.append(-np.einsum("k,kxp,x->p", bb, D[F[f]], no_))
                        r.append(h)
                if r:
                    junta(np.array(lin), np.array(r), 60. * peso[t] / len(pe))
                h = V[:, 2] - np.maximum(tudo[:, 2], .004)
                i = np.nonzero(barra & (h > 0))[0]
                junta(D[i, 2], h[i], 6. * peso[t] / n)
                piso = np.minimum(tudo[:, 2], .002)
                i = np.nonzero(V[:, 2] < piso)[0]
                junta(D[i, 2], V[i, 2] - piso[i], 40. / n)
                d = V[e[:, 0]] - V[e[:, 1]]
                l, l1 = np.linalg.norm(d, axis=1) + 1e-9, np.linalg.norm(tudo[e[:, 0]] - tudo[e[:, 1]], axis=1)
                junta(np.einsum("nk,nkp->np", d / l[:, None], D[e[:, 0]] - D[e[:, 1]]), l - l1, .3 / len(e))
                L_, R_ = np.concatenate(L), np.concatenate(R)
                H += L_.T @ L_
                g += L_.T @ R_
            reg = np.tile([2e-4] * 3 + [2e-3] * 3 + [2e-4] * 3, J) * (1 if guia is None else 12)
            alvo = 0 * x if guia is None else guia[t]
            x = x + np.clip(np.linalg.solve(H + np.diag(reg), -(g + reg * (x - alvo).ravel())).reshape(J, 9), -.2, .2) * .8
            x[:, 6:9] = np.clip(x[:, 6:9], -.3, .3)
        X0[t] = x
    w = parado[:, None, None]
    X0 = gauss((X0 * (1 - w) + X0[-1] * w).reshape(T, -1), .6).reshape(T, J, 9)
    for j, o in enumerate(oss):
        for t in np.nonzero(np.abs(X0).max((1, 2)) > 1e-6)[0]:
            A0 = M[o][t]
            pv = A0[:3, :3] @ c.m.cab[o] + A0[:3, 3]
            A = expm(X0[t, j, :3]) @ (A0[:3, :3] @ Q[j] * np.exp(X0[t, j, 6:9])) @ Q[j].T
            M[o][t] = np.block([[A, (pv + X0[t, j, 3:6] - A @ c.m.cab[o])[:, None]], [np.zeros((1, 3)), np.ones((1, 1))]])
    return X0


def assenta_veu(c, M, peso, cai, rente, voltas=9):
    """Último acerto do véu com ela sentada: em cada quadro, o menor giro, passo e encolhimento dos quatro ossos que deixa a beira no chão, as asas abaixo do ombro, o pano fora do
    corpo e sem esticar. `peso` (T,): 0 nos quadros que não mudam; `cai` (T,): de 0, a barra à altura
    a que vem, a 1, no chão; `rente` (T,): quanto a parte de baixo do forro fica atrás da face."""
    from comum.saia import expm
    oss = VEU_SOLTO["cima"] + VEU_SOLTO["baixo"]
    T, J = len(peso), len(oss)
    cor = {**M, "sec_colar": M[P + "Spine2"]}
    Q = [c.m.rest[o][:3, :3] for o in oss]
    X0 = np.zeros((T, J, 9))
    dados = []
    for m in (c.m, c.leve):
        v = m.verts("veu", "veu_beira", "veu_avesso")
        F, W, V0 = m.tris("veu", "veu_beira", "veu_avesso"), m.W[v], m.V[v]
        inv = np.full(len(m.V), -1)
        inv[v] = np.arange(len(v))
        F = inv[F]
        ij = [m.ossos.index(o) for o in oss]
        e = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0)
        l0 = np.linalg.norm(V0[e[:, 0]] - V0[e[:, 1]], axis=1)
        k = (l0 > .012) & (W[e][:, :, ij].sum(2).max(1) > .1)
        e, l0 = e[k], l0[k]
        frente = (np.abs(V0[:, 0]) < .55) & (V0[:, 1] < -.05)
        barra = np.nonzero(((V0[:, 2] < .575 + .12 * np.clip((np.abs(V0[:, 0]) - .30) / .2, 0, 1)) & ~frente) | (frente & (V0[:, 2] < .70)))[0]
        solto = W[:, ij].sum(1)
        asa = [(np.nonzero(W[:, ij[oss.index(VEU[l])]] > .5)[0], P + l + "Arm") for l in LADOS]
        fora = np.isin(v, m.verts("veu"))
        ff = m.tris("veu")                                                       # cada ponto do forro e a face de fora que o cobre
        bv = BVHTree.FromPolygons(m.V.tolist(), ff.tolist())
        forro = []
        for i in np.nonzero(np.isin(v, m.verts("veu_avesso")) & (solto > .1))[0]:
            loc, no_, f, d = bv.find_nearest(V0[i].tolist(), .03)
            if loc is not None and (V0[i] - np.array(loc)) @ np.array(no_) < 0:
                tr_ = m.V[ff[f]]
                b = np.linalg.lstsq(np.r_[tr_.T, np.ones((1, 3))], np.r_[np.array(loc), 1], rcond=None)[0]
                forro.append((i, *inv[ff[f]], *b))
        forro = np.array(forro)
        dados.append((m, v, W, V0, ij, e, l0, (barra, forro), solto, asa, np.nonzero(fora & (solto > .15))[0], m.verts("vestido_corpo", "vestido_cintura", "manga_E", "manga_D"), m.tris("vestido_corpo", "vestido_cintura", "manga_E", "manga_D")))
    quadros = np.nonzero(np.maximum(peso, rente) > .01)[0]
    x, guia = np.zeros((J, 9)), None
    for t in [*quadros, None, *quadros]:                                         # a segunda volta parte do caminho já alisado e quase não sai dele
        if t is None:
            guia = gauss(X0.reshape(T, -1), 1.3).reshape(T, J, 9)
            continue
        A0 = [M[o][t] for o in oss]
        piv = [A[:3, :3] @ c.m.cab[o] + A[:3, 3] for A, o in zip(A0, oss)]
        B0 = [np.array([A[:3, :3] @ q_]) for A, q_ in zip(A0, Q)]

        def monta(j, y):
            A = expm(y[:3]) @ (B0[j][0] * np.exp(y[6:9])) @ Q[j].T
            return A, piv[j] + y[3:6] - A @ c.m.cab[oss[j]]
        base, bvs = [], []
        for m, v, W, V0, ij, *_, pele, tri in dados:
            Mt = {o: a[t:t + 1] for o, a in M.items()}
            tudo = m.pele_lote(Mt, v)[0]
            fixo = tudo - sum(W[:, i, None] * (V0 @ A[:3, :3].T + A[:3, 3]) for i, A in zip(ij, A0))
            C = m.pele(cor, t)
            base.append((tudo, fixo))
            bvs.append((BVHTree.FromPolygons(C.tolist(), tri.tolist()),))
        x = x * .6 if guia is None else guia[t].copy()
        for volta in range(voltas if guia is None else 4):
            H, g = np.zeros((9 * J, 9 * J)), np.zeros(9 * J)
            for (m, v, W, V0, ij, e, l0, barra, solto, asa, toca, pele, tri), (tudo, fixo), (bv,) in zip(dados, base, bvs):
                barra, forro = barra
                n = len(v)
                V, D = fixo.copy(), np.zeros((n, 3, 9 * J))
                for j in range(J):
                    A, d = monta(j, x[j])
                    w = W[:, ij[j], None]
                    V += w * (V0 @ A.T + d)
                    for a in range(9):
                        if a > 5 and oss[j] == "sec_veu_T1":
                            continue
                        y = x[j].copy()
                        y[a] += 1e-4
                        A2, d2 = monta(j, y)
                        D[:, :, 9 * j + a] = w * (V0 @ (A2 - A).T + d2 - d) / 1e-4
                R, L = [], []

                def linha(i, dir_, r, k):
                    dir_ = np.broadcast_to(np.asarray(dir_, float), (len(i), 3))
                    L.append(np.einsum("nk,nkp->np", dir_, D[i]) * np.sqrt(k)[:, None])
                    R.append(r * np.sqrt(k))
                um = lambda i, k: np.full(len(i), k / n * 1.)  # noqa: E731
                for a in range(3):                                               # perto de onde a simulação o deixou
                    linha(np.arange(n), np.eye(3)[a], V[:, a] - tudo[:, a], um(V, .06))
                i = barra
                h = V[i, 2] - np.maximum(tudo[i, 2] - .014, 0) * (1 - cai[t])
                linha(i, Z, h - .014, np.where(h > .040, 40., np.where(h > .014, 6., 0)) / len(i) * peso[t])
                i = np.nonzero(V[:, 2] < .004)[0]
                linha(i, Z, V[i, 2] - .004, um(i, 120. if guia is None else 500.))
                for i, b in asa:
                    z = (M[b][t] @ np.r_[c.m.cab[b], 1])[2] + .035
                    i = i[V[i, 2] > z]
                    linha(i, Z, V[i, 2] - z, um(i, 60. * peso[t]))
                i, nn, r = [], [], []
                for a in toca:
                    loc, no_, _, _ = bv.find_nearest(V[a].tolist(), .06)
                    if loc is not None:
                        h = (V[a] - np.array(loc)) @ np.array(no_) - .008
                        if h < 0:
                            i.append(a), nn.append(no_[:]), r.append(h)
                if i:
                    linha(np.array(i), np.array(nn), np.array(r), um(i, 80. * peso[t]))
                ia, it, ib = forro[:, 0].astype(int), forro[:, 1:4].astype(int), forro[:, 4:]
                nn = nrm(np.cross(V[it[:, 1]] - V[it[:, 0]], V[it[:, 2]] - V[it[:, 0]]))
                h = ((V[ia] - (V[it] * ib[:, :, None]).sum(1)) * nn).sum(1) + .003
                k = np.nonzero(h > 0)[0]
                f = np.sqrt(1500. / n * np.where(V0[ia[k], 2] > .95, peso[t], rente[t]))
                L.append(np.einsum("nk,nkp->np", nn[k], D[ia[k]] - (D[it[k]] * ib[k][:, :, None, None]).sum(1)) * f[:, None])
                R.append(h[k] * f)
                d = V[e[:, 0]] - V[e[:, 1]]
                l = np.linalg.norm(d, axis=1) + 1e-9
                q_ = l / l0 - 1
                f = np.where(q_ > .12, q_ - .12, np.where(q_ < -.55, q_ + .55, 0))
                i = np.nonzero(f)[0]
                u = d[i] / l[i, None]
                L.append(np.einsum("nk,nkp->np", u, D[e[i, 0]] - D[e[i, 1]]) * np.sqrt(3. / len(e)))
                R.append(f[i] * l0[i] * np.sqrt(3. / len(e)))
                L_, R_ = np.concatenate(L), np.concatenate(R)
                H += L_.T @ L_
                g += L_.T @ R_
            reg = np.tile([2e-4] * 3 + [2e-3] * 3 + [2e-4] * 3, J)
            alvo = 0 * x if guia is None else guia[t]
            reg = reg if guia is None else reg * 12
            passo = np.linalg.solve(H + np.diag(reg + 1e-7), -(g + reg * (x - alvo).ravel())).reshape(J, 9)
            x = x + np.clip(passo, -.25, .25) * .8
            x[:, 6:9] = np.clip(x[:, 6:9], -.9, .5)
        X0[t] = x
    X0 = gauss(X0.reshape(T, -1), .6).reshape(T, J, 9)
    for j, o in enumerate(oss):
        for t in range(T):
            if np.abs(X0[t]).max() > 1e-6:
                A0 = M[o][t]
                pv = A0[:3, :3] @ c.m.cab[o] + A0[:3, 3]
                A = expm(X0[t, j, :3]) @ (A0[:3, :3] @ Q[j] * np.exp(X0[t, j, 6:9])) @ Q[j].T
                M[o][t, :3, :3], M[o][t, :3, 3] = A, pv + X0[t, j, 3:6] - A @ c.m.cab[o]
    return X0


def _mais(x, corpo):
    """O alvo do pano com os quadros parados que a simulação junta no fim."""
    return np.concatenate([x, np.repeat(x[-1:], len(corpo[P + "Hips"]) - len(x), 0)])


def _partes(X):
    """(4, 4) -> passo, quatérnio e escala, como as chaves saem no arquivo."""
    e = np.linalg.norm(X[:3, :3], axis=0)
    return X[:3, 3], A.quat((X[:3, :3] / e)[None])[0], e


def _meio(a, b):
    """A pose a meio de duas chaves, interpolada como nas engines."""
    k = a[1] + b[1] * (1 if a[1] @ b[1] >= 0 else -1)
    X = np.eye(4)
    X[:3, :3], X[:3, 3] = A.de_quat((k / np.linalg.norm(k))[None])[0] * (a[2] + b[2]) / 2, (a[0] + b[0]) / 2
    return X


def beiras_a_60(c, M, quadros, bracos, folga=.006, voltas=14):
    """As beiras do véu viram do prumo para o chão num quadro só. Mexe o mínimo em `sec_veu_E` e `sec_veu_D` nestes `quadros` (de 0, seguidos) para os braços ficarem por dentro
    do pano (até ao quadro `bracos`; depois saem pela frente) e para ele não entrar no chão nem nas chaves nem a meio delas, que é onde um jogo a 60 quadros as mostra."""
    from comum.saia import expm
    oss, S, J = [VEU[l] for l in LADOS], P + "Spine2", 2
    N, rest = len(quadros), c.m.rest
    ts = [quadros[0] - 1, *quadros, quadros[-1] + 1]
    L = {}
    for o in M:                                                                  # poses locais, para achar o meio dos outros ossos
        if o in rest and o in c.m.pai:
            pa = c.m.pai[o]
            L[o] = [(np.linalg.inv(M[pa][t] @ rest[pa]) if pa in M else np.eye(4)) @ M[o][t] @ rest[o] for t in ts]

    def corpo_meio(k):
        N_ = {}

        def pose(o):
            if o not in N_:
                N_[o] = (pose(c.m.pai[o]) if c.m.pai[o] in L else np.eye(4)) @ _meio(_partes(L[o][k]), _partes(L[o][k + 1]))
            return N_[o]
        return {o: (pose(o) @ np.linalg.inv(rest[o]))[None] for o in L}
    Mm = [corpo_meio(k) for k in range(N + 1)]
    Q = [rest[o][:3, :3] for o in oss]
    X = np.zeros((N + 2, J, 9))                                                  # a primeira e a última ficam a zero

    def mundo(k, j, y):
        A0 = M[oss[j]][ts[k]]
        pv = A0[:3, :3] @ c.m.cab[oss[j]] + A0[:3, 3]
        R = expm(y[:3]) @ (A0[:3, :3] @ Q[j] * np.exp(y[6:9])) @ Q[j].T
        return afim(R[None], (pv + y[3:6] - R @ c.m.cab[oss[j]])[None])[0]

    def entre(k, j, W0, W1):
        o = oss[j]
        l = [_partes(np.linalg.inv(M[S][ts[k + i]] @ rest[S]) @ w @ rest[o]) for i, w in enumerate((W0, W1))]
        return Mm[k][S][0] @ rest[S] @ _meio(*l) @ np.linalg.inv(rest[o])
    dados = []
    for m in (c.m, c.leve):
        ij = [m.ossos.index(o) for o in oss]
        v = m.verts("veu", "veu_beira", "veu_avesso")
        inv = np.full(len(m.V), -1)
        inv[v] = np.arange(len(v))
        F, Ft, W, V0 = inv[m.tris("veu", "veu_beira")], inv[m.tris("veu", "veu_beira", "veu_avesso")], m.W[v], m.V[v]
        e = np.unique(np.sort(np.concatenate([Ft[:, [0, 1]], Ft[:, [1, 2]], Ft[:, [2, 0]]]), 1), axis=0)
        e = e[W[e][:, :, ij].sum(2).max(1) > .1]
        fp = m.tris("manga_E", "manga_D")
        b = np.array([(i, j, 3 - i - j) for i in range(4) for j in range(4 - i)]) / 3.
        ed, n_ = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0, return_counts=True)
        solta = np.zeros(len(v), bool)
        solta[ed[n_ == 1]] = True

        def pele(Mt):
            tudo = m.pele_lote(Mt, v)[0]
            return tudo, tudo - sum(W[:, i, None] * (V0 @ Mt[o][0, :3, :3].T + Mt[o][0, :3, 3]) for i, o in zip(ij, oss))
        q_, m_ = [], []
        for k in range(N + 2):
            Mt = {o: a[ts[k]:ts[k] + 1] for o, a in M.items()}
            Lp = np.zeros((len(m.V), 3))
            pf = np.unique(fp)
            Lp[pf] = m.pele_lote(Mt, pf)[0]
            q_.append((*pele(Mt), np.einsum("ka,fax->fkx", b, Lp[fp]).reshape(-1, 3)))
        for k in range(N + 1):
            m_.append(pele(Mm[k]))
        dados.append((F, W[:, ij], V0, e, solta, q_, m_))
    dof = 9 * J
    for volta in range(voltas):
        H, g = np.zeros((N * dof, N * dof)), np.zeros(N * dof)
        Wq = [[mundo(k, j, X[k, j]) for j in range(J)] for k in range(N + 2)]
        Wd = [[[mundo(k, j, X[k, j] + 1e-4 * np.eye(9)[a]) for a in range(9)] for j in range(J)] for k in range(1, N + 1)]

        def soma(idx, lin, r, k):
            f = np.sqrt(np.broadcast_to(k, r.shape))
            lin, r = lin * f[:, None], r * f
            H[np.ix_(idx, idx)] += lin.T @ lin
            g[idx] += lin.T @ r
        for F, W, V0, e, solta, q_, m_ in dados:
            n = len(V0)
            poe = lambda w, B: w[:, None] * (V0 @ B[:3, :3].T + B[:3, 3])  # noqa: E731
            for k in range(1, N + 1):
                tudo, fixo, pe = q_[k]
                pj = [poe(W[:, j], Wq[k][j]) for j in range(J)]
                V = fixo + sum(pj)
                D = np.stack([(poe(W[:, j], Wd[k - 1][j][a]) - pj[j]) / 1e-4 for j in range(J) for a in range(9)], -1)
                idx = np.arange((k - 1) * dof, k * dof)
                for a in range(3):
                    soma(idx, D[:, a], V[:, a] - tudo[:, a], .03 / n)
                piso = np.minimum(tudo[:, 2], .001)
                i = np.nonzero(V[:, 2] < piso)[0]
                soma(idx, D[i, 2], V[i, 2] - piso[i], 60. / n)
                i = np.nonzero(solta & (V[:, 2] > np.maximum(tudo[:, 2], .055)) & (tudo[:, 2] < .10))[0]
                soma(idx, D[i, 2], V[i, 2] - np.maximum(tudo[i, 2], .055), 25. / n)
                bv, lin, r = BVHTree.FromPolygons(V.tolist(), F.tolist()), [], []
                for p in pe:
                    loc, no_, f, dist = bv.find_nearest(p.tolist(), .09)
                    if loc is None or W[F[f]].sum(1).mean() < .15 or solta[F[f]].any():
                        continue
                    no_ = np.array(no_)
                    h = (p - np.array(loc)) @ no_
                    if h + folga > 0 and (h < 0 or h > .8 * dist):
                        bb = np.clip(np.linalg.lstsq(np.r_[V[F[f]].T, np.ones((1, 3))], np.r_[np.array(loc), 1], rcond=None)[0], 0, 1)
                        lin.append(-np.einsum("k,kxp,x->p", bb, D[F[f]], no_))
                        r.append(h + folga)
                if r and ts[k] <= bracos:
                    soma(idx, np.array(lin), np.array(r), 60. / len(pe))
                d = V[e[:, 0]] - V[e[:, 1]]
                l, l1 = np.linalg.norm(d, axis=1) + 1e-9, np.linalg.norm(tudo[e[:, 0]] - tudo[e[:, 1]], axis=1)
                soma(idx, np.einsum("nk,nkp->np", d / l[:, None], D[e[:, 0]] - D[e[:, 1]]), l - l1, .3 / len(e))
            for k in range(N + 1):
                tudo, fixo = m_[k]
                ms = [entre(k, j, Wq[k][j], Wq[k + 1][j]) for j in range(J)]
                V = fixo + sum(poe(W[:, j], ms[j]) for j in range(J))
                i = np.nonzero(V[:, 2] < .001)[0]
                if not len(i):
                    continue
                idx, lin = [], []
                for lado, kk in ((0, k), (1, k + 1)):
                    if 1 <= kk <= N:
                        for j in range(J):
                            for a in range(9):
                                par = (Wd[kk - 1][j][a], Wq[k + 1][j]) if lado == 0 else (Wq[k][j], Wd[kk - 1][j][a])
                                z = entre(k, j, *par)[2] - ms[j][2]
                                lin.append(W[i, j] * (V0[i] @ z[:3] + z[3]) / 1e-4)
                                idx.append((kk - 1) * dof + 9 * j + a)
                soma(np.array(idx), np.array(lin).T, V[i, 2] - .001, 60. / n)
        reg = np.tile([3e-4] * 3 + [3e-3] * 3 + [3e-4] * 3, N * J)
        x = X[1:-1].ravel()
        K = np.diag(reg)
        for a in range((N - 1) * dof):                                            # vizinhos parecidos: sem saltos
            f = 2 * reg[a]
            K[a, a] += f
            K[a + dof, a + dof] += f
            K[a, a + dof] -= f
            K[a + dof, a] -= f
        X[1:-1] += np.clip(np.linalg.solve(H + K, -(g + K @ x)), -.15, .15).reshape(N, J, 9) * .7
        X[:, :, 6:9] = np.clip(X[:, :, 6:9], -.8, .8)
    for j, o in enumerate(oss):
        novo = [mundo(k, j, X[k, j]) for k in range(1, N + 1)]
        M[o][list(quadros)] = novo
    return X


def morrer(c):
    """O golpe fecha-a sobre a vela; recua um passo, as pernas cedem e ela senta-se no chão sem a largar. Pousa o prato ao lado, deita-se para trás, os braços abrem-se. A chama apaga-se depois dela."""
    T = 74
    c.idle()
    C = c.canais("death", T)
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (4, (.004, .040, -.055)), (8, (.004, .080, -.070)), (12, (.006, .150, -.115)), (17, (.010, .270, -.320)), (22, (.012, .375, -.625)), (25, (.012, .412, -.728)), (27, (.012, .414, -.720)), (29, (.012, .414, -.728)), (36, (.018, .414, -.727)), (43, (.006, .420, -.738)), (T, (.006, .420, -.742)))
    C.chaves("quadril_r", (1, None), (4, (6, 0, -8)), (9, (12, 0, -5)), (14, (22, 0, 0)), (19, (16, 0, 2)), (25, (-9, 0, 2)), (30, (-8, 2, 4)), (35.5, (15, 9, 8)), (38, (2, 8, 8)), (42.5, (-72, 2, 2)), (44, (-86, 1, 1)), (47, (-90, 0, 0)), (T, (-90, 0, 0)))
    for n, a, d in (("sp0", .32, 0), ("sp1", .35, .8), ("sp2", .33, 1.6)):
        C.chaves(n, (1, None), (4 + d / 3, (22 * a, 0, -14 * a)), (9, (20 * a, 0, -8 * a)), (17, (26 * a, 0, 0)), (24, (34 * a, 0, 2 * a)), (26.5, (42 * a, 0, 2 * a)), (30, (30 * a, 4 * a, 6 * a)), (35.5, (52 * a, 24 * a, 12 * a)), (39, (34 * a, 14 * a, 10 * a)), (43 + d, (34 * a, 0, 0)), (46.4 + d, (0, 0, 0)), (T, (0, 0, 0)))
    C.chaves("pesc", (1, None), (3, (-4, 0, 0)), (5, (9, 0, 3)), (17, (8, 0, 2)), (24, (2, 0, 2)), (27, (12, 0, 4)), (32, (8, 4, 12)), (38, (8, 4, 14)), (43, (16, 0, 8)), (49, (6, 0, 4)), (T, (0, 0, 8)))
    C.chaves("cabeca", (1, None), (3, (-6, 0, 2)), (5, (13, 0, 5)), (17, (11, 0, 4)), (24, (4, 0, 4)), (27, (15, 0, 6)), (32, (12, 4, 20)), (38, (10, 4, 22)), (43, (14, 0, 12)), (50, (4, 0, 6)), (62, (0, 0, 16)), (T, (0, 0, 16)))
    C.chaves("ombL", (1, None), (4, (0, -5, -9)), (27, (0, 0, -8)), (35, (0, 6, -6)), (45, (0, -4, 0)), (T, (0, -2, 4)))
    C.chaves("ombR", (1, None), (4, (0, 5, 9)), (27, (0, -4, 8)), (32, (0, -14, 8)), (40, (0, -14, 8)), (46, (0, 4, 0)), (T, (0, 2, -4)))
    # pernas: o direito recua; as duas cedem; sentada, a esquerda fica estendida e o joelho direito alto, até ela se deitar
    (xl, yl), (xr, yr), z0 = C.padrao["peL"], C.padrao["peR"], c.m.cab[P + "LeftFoot"][2]
    C["pernaL"], C["pernaR"] = C.curva((1, 0), (10, 0), (12, 1), (T, 1))[:, None], C.curva((1, 0), (9.5, 0), (12, 1), (T, 1))[:, None]
    C.chaves("peR", (1, None), (3, None), (8.5, (-.104, .110)), (T, (-.104, .110)))
    C.chaves("altR", (1, 0), (3, 0), (5.6, .050), (8.5, 0), (T, 0))
    C.chaves("incR", (1, 0), (3, 0), (5.6, -14), (8.8, -18), (11, -6), (T, -6))
    C.chaves("torL", (1, (xl, yl, z0)), (11, (xl, yl, z0)), (17, (.108, -.180, .078)), (23, (.118, -.326, .066)), (27, (.122, -.332, .062)), (35.5, (.122, -.314, .062)), (41, (.122, -.334, .062)), (50, (.128, -.376, .058)), (T, (.128, -.376, .058)))
    C.chaves("torR", (1, (xr, .110, z0)), (12, (xr, .110, z0)), (17, (-.106, -.080, .082)), (24, (-.112, -.318, .070)), (27, (-.116, -.334, .066)), (41, (-.116, -.334, .066)), (50, (-.140, -.370, .058)), (54, (-.146, -.372, .058)), (T, (-.146, -.372, .058)))
    C.chaves("rpeL", (1, (0, 0, 9)), (12, (0, 0, 9)), (18, (-18, 0, 9)), (26, (-52, 0, 10)), (42, (-52, 0, 12)), (54, (-48, 0, 24)), (T, (-48, 0, 24)))
    C.chaves("rpeR", (1, (6, 0, -12)), (12, (6, 0, -12)), (18, (-12, 0, -11)), (26, (-46, 0, -12)), (41, (-46, 0, -12)), (47, (-46, 0, -16)), (54, (-46, 0, -26)), (T, (-46, 0, -28)))
    C.chaves("jdL", (1, (.25, -1, 0)), (15, (.25, -1, 0)), (24, (.18, -.6, .8)), (42, (.16, 0, 1)), (T, (.30, 0, 1)))
    C.chaves("jdR", (1, (-.25, -1, 0)), (14, (-.25, -1, 0)), (24, (-.16, -.5, .85)), (41, (-.10, 0, 1)), (54, (-.32, 0, 1)), (T, (-.34, 0, 1)))
    # mãos: as duas na vela até ao chão; a esquerda pousa-a no 36; abrem-se com o corpo a cair, as costas da mão no chão
    guarda = (PZ.uni(.02, -1, .04), PZ.uni(1, .02, .05), (.2, .9, -.2))
    concha = (PZ.uni(.42, -.88, .20), PZ.uni(-.10, .05, 1), (-.8, .5, -1))
    dq = C["quadril"] - C.padrao["quadril"]                                                           # as chaves contam da bacia; `no` recebe um ponto do mundo
    no = lambda k, x, y, z: tuple(np.array([x, y, z]) - dq[int(round(k)) - 1])  # noqa: E731
    hy = .414 - .02
    pousa = (.415, hy - .400)
    LARGA, CHAO_E, CHAO_D = (-.1, .7, -.45), (.3, -.8, -.6), (-.3, -.8, -.6)
    mao(C, "Left", (1, None), (4, (.055, -.350, .965), *guarda), (12, (.075, -.385, .955), *guarda), (18, (.085, -.395, .985), *guarda), (25, (.085, -.350, 1.030), *guarda), (27, (.085, -.350, 1.018), *guarda), (29.5, (.090, -.345, 1.024), *guarda), (33, no(33, .385, hy - .425, .235), PZ.uni(.42, -.90, 0), PZ.uni(.90, .42, .05), (0, .85, -.45)),
        (35.6, no(36, *pousa, .036), PZ.uni(.50, -.86, 0), PZ.uni(.86, .50, 0), LARGA), (37, no(37, pousa[0] + .004, pousa[1] + .004, .034), PZ.uni(.52, -.85, 0), PZ.uni(.85, .52, .05), LARGA), (40.5, no(40, .440, hy - .080, .110), PZ.uni(.68, -.74, -.05), PZ.uni(.42, .40, .85), LARGA),
        (44, no(44, .540, hy + .100, .125), PZ.uni(.80, -.60, 0), PZ.uni(.42, .56, .72), LARGA), (49, no(49, .604, hy + .215, .080), PZ.uni(.88, -.48, .05), PZ.uni(.48, .88, 0), CHAO_E), (53, no(53, .608, hy + .200, .025), PZ.uni(.90, -.42, -.02), PZ.uni(.42, .90, 0), CHAO_E), (T, no(T, .608, hy + .200, .024), PZ.uni(.90, -.42, -.02), PZ.uni(.42, .90, 0), CHAO_E))
    mao(C, "Right", (1, None), (2.6, (-.150, -.320, 1.02), PZ.uni(.30, -.95, .18), PZ.uni(-.75, -.05, .65), (-.8, .5, -1)), (4.5, (-.070, -.365, 1.045), *concha), (12, (-.055, -.400, 1.035), *concha), (18, (-.045, -.410, 1.060), *concha), (25, (-.045, -.365, 1.100), *concha), (27, (-.045, -.365, 1.088), *concha), (30, (-.045, -.360, 1.092), *concha),
        (35, no(35, -.190, hy - .330, .236), PZ.uni(.20, -.85, -.35), PZ.uni(-.45, .05, .85), (-1, .5, -.4)), (38, no(38, -.215, hy - .160, .245), PZ.uni(0, -.86, -.46), PZ.uni(-.38, .05, .88), (-.9, .6, -.5)), (41, no(41, -.275, hy, .235), PZ.uni(-.25, -.82, -.50), PZ.uni(-.27, -.05, .95), (-.9, .5, -.5)), (44, no(44, -.425, hy + .140, .180), PZ.uni(-.75, -.62, .05), PZ.uni(-.45, .55, .65), (-.4, .1, -1)),
        (48, no(48, -.586, hy + .235, .095), PZ.uni(-.90, -.42, .05), PZ.uni(-.42, .90, .10), CHAO_D), (51.5, no(52, -.598, hy + .215, .025), PZ.uni(-.91, -.40, -.02), PZ.uni(-.40, .91, 0), CHAO_D), (T, no(T, -.598, hy + .215, .024), PZ.uni(-.91, -.40, -.02), PZ.uni(-.40, .91, 0), CHAO_D))
    for k in "LR":
        C["mao" + k] = C["mao" + k] + dq
    C.chaves("dedL", (1, None), (36, None), (41, MOLE), (T, MOLE))
    C.chaves("dedR", (1, None), (4, CONCHA), (28, CONCHA), (38, VAZIA), (52, MOLE), (T, MOLE))
    C["prato_w"] = C.curva((1, 0), (35, 0), (37, 1), (T, 1))[:, None]
    C["prato_p"] = np.tile([*pousa, -.011], (T, 1))                                         # a origem do prato é a palma; o fundo fica 12 mm acima dela
    C["prato_g"] = np.full((T, 1), 57.)
    C.chaves("prato_i", (1, None), (3, (6, -4)), (5, (-3, 2)), (25, (4, 0)), (28, (-2, 1)), (33, (0, 3)), (35.6, (0, 4)), (37, (0, 0)), (T, None))
    C.chaves("chama", (1, 1), (3, .35), (6, .5), (12, .95), (26, .6), (30, 1), (36, 1), (44, .8), (48, 1.0), (54, .75), (56, .25), (57, .4), (58, 0), (T, 0))
    A.costura(C, c.C["idle-loop"], 4, 0)
    pouso.cabeca(c, C, toca=51, corpo=CORPO, de=38, colar=45)
    M, rel = c.corpo(C)
    prato(c, M, C)
    I = c.M_idle
    for o in PE.SAIA:
        M[o] = M[P + "Hips"].copy()
    # saia: vai com as pernas, da anca ao tornozelo, e deitada abate-se sobre elas; o simulador cuida do peso, do chão e do contato
    cab = c.m.cab
    H = apl(M[P + "Hips"], (cab[P + "LeftUpLeg"] + cab[P + "RightUpLeg"]) / 2)[:, 0]
    pes = (apl(M[P + "LeftFoot"], cab[P + "LeftFoot"])[:, 0] + apl(M[P + "RightFoot"], cab[P + "RightFoot"])[:, 0]) / 2
    ang = -deg(np.arctan2(H[:, 1] - pes[:, 1], H[:, 2] - pes[:, 2]))                                # 0 de pé, -87 sentada
    baixa = suave(15, 24, q) * 20 - suave(43, 50, q) * 3
    alvos = {}
    for o, g in {"sec_saia_FE": 1., "sec_saia_FD": 1., "sec_saia_F": 1.15, "sec_saia_T": -.25}.items():
        fecha = -24 * suave(12, 17, q) * suave(26, 21, q) * (o == "sec_saia_T")                      # enquanto se senta, a barra de trás sobe com as pernas e tapa o que a da frente mostra
        abre = {"sec_saia_FE": 1, "sec_saia_FD": -1}.get(o, 0) * (9 * suave(20, 28, q) + 7 * suave(41, 49, q))                    # sentada, a frente é mais larga e cobre a de trás
        p, v = apl(M[P + "Hips"], cab[o])[:, 0], eixo_ang((0, 0, 1), abre) @ eixo_ang((1, 0, 0), ang + baixa * g + fecha)
        if o == "sec_saia_T":
            v = v * np.stack([1 - .12 * suave(20, 28, q) - .18 * suave(41, 49, q), np.ones(T), np.ones(T)], 1)[:, None, :]
        alvos[o] = afim(v, p - vez(v, np.broadcast_to(cab[o], p.shape)))
    c.saia_solta(M, idle=I, sai=0, entra=3, freia=56, mole=.5 * suave(10, 24, q) + .5 * suave(40, 52, q), ar=.85, passos=3, veste=6 * suave(9, 18, q) + 14 * suave(42, 52, q), alvos=lambda _, corpo: {o: _mais(x, corpo) for o, x in alvos.items()},
                 depois=(suave(41, 48, q), dict(chao=900000., escala=1., escala_armado=1., lim_e=(-.6, .45), lim_d=.18, desl=5., amassa=3., murcho=1., prega=20.)), k=dict(toca=40000., chao=120000., escala=4., escala_armado=4., lim_e=(-.15, .45), lim_d=.10, desl=40., prega=60.))
    sossega(c, M, PE.SAIA, suave(47, 61, q))
    cobre_pernas(c, M, suave(17, 23, q), suave(50, 60, q))
    # véu: as regras das outras ações enquanto está de pé. Ao sentar-se enfuna um instante e cai: as costas dele vão do ombro à bacia, com a ponta debaixo dela, e as beiras pendem dos
    # ombros até ao chão; o que sobra encolhe-se na altura (escala), porque um osso só não dobra. Deitada, estende-se por baixo, com a dobra por cima dos antebraços
    B, senta, deita = base_veu(c, M, C), suave(13, 23, q), suave(39, 47, q)
    M["sec_veu_T1"] = M["sec_veu_T2"] = B["sec_veu_T1"]
    por_cima(c, M, B, False)
    S, u3 = M[P + "Spine2"], np.ones(T)
    p1, b0 = apl(S, cab["sec_veu_T1"])[:, 0], cab["sec_veu_T2"] - cab["sec_veu_T1"]
    vai, tem = nrm(apl(M[P + "Hips"], np.array([0, .165, .84]))[:, 0] - p1), nrm(vez(S[:, :3, :3], b0))
    e = np.cross(tem, vai)
    ne = np.linalg.norm(e, axis=1)
    Rs = eixo_ang(np.where(ne[:, None] > 1e-5, e, [1., 0, 0]), deg(np.arctan2(ne, (tem * vai).sum(1)))) @ S[:, :3, :3]          # sentada: da nuca à bacia, por muito que ela se debruce
    R1 = A.slerp(A.slerp(B["sec_veu_T1"][:, :3, :3], Rs, senta), S[:, :3, :3] @ eixo_ang((1, 0, 0), -14 * u3), deita)
    alvos = {"sec_veu_T1": afim(R1, p1 - vez(R1, np.broadcast_to(cab["sec_veu_T1"], p1.shape)))}
    p, R = apl(alvos["sec_veu_T1"], cab["sec_veu_T2"])[:, 0], prumo(S, 1 - .4 * B["f"]) @ S[:, :3, :3]
    R = A.slerp(A.slerp(R, eixo_ang((1, 0, 0), ang * .97), senta), S[:, :3, :3] @ eixo_ang((1, 0, 0), -18 * u3), deita)
    alvos["sec_veu_T2"] = afim(R, p - vez(R, np.broadcast_to(cab["sec_veu_T2"], p.shape)))
    enfuna = suave(15, 19.5, q) * suave(24.5, 20.5, q)
    for l, s in LADOS.items():
        o, meio, alto = VEU[l], np.array([s * .50, 0, 1.13]), np.array([s * .39, .02, 1.27])
        a = apl(M[P + l + "ForeArm"], cab[P + l + "ForeArm"] * .45 + cab[P + l + "Hand"] * .55)[:, 0]
        w = apl(S, meio)[:, 0]
        # deitada: onde o pano vai ficar
        R2 = eixo_ang((0, 0, 1), s * 20 * u3) @ S[:, :3, :3]
        E = np.stack([u3, 1 - .7 * deita, u3], 1)[:, None, :]                       # o pano armado por cima do braço achata-se
        p2 = np.c_[a[:, 0], w[:, 1], .030 * u3]
        p2 = p2 + vez(R2 * E, np.broadcast_to(alto - meio, a.shape))                                 # o mesmo ponto, contado do alto do ombro
        # sentada: o pano dobra no cotovelo e daí cai ao chão; a beira arrasta-se pouco quando ela se debruça
        ct, ob = apl(M[P + l + "ForeArm"], cab[P + l + "ForeArm"])[:, 0], apl(M[P + l + "Arm"], cab[P + l + "Arm"])[:, 0]
        junto = .75 * np.ones((T, 1))
        om = gauss(ct * junto + ob * (1 - junto), .8) + [s * .05, .03, .04]
        poe = .4 * om[27] + .6 * om + [s * .05, .135, 0]
        pe = np.where(q[:, None] < 28, om + [s * .05, .135, 0], poe)
        fim_ = (p2 + vez(R2 * E, np.broadcast_to([0, 0, -.67], p2.shape)))[49]
        vai_ = suave(37, 46, q)[:, None]                                         # enquanto cai para trás, a beira já escorrega para o lado, onde vai ficar
        pe = gauss(pe * (1 - vai_) + fim_ * vai_, 1.5) + enfuna[:, None] * [s * .30, .10, 0]
        pe[:, 2] = .012 + .14 * enfuna
        d = pe - om
        L = np.linalg.norm(d, axis=1)
        k = np.array([0, 0, -1.])
        e = np.cross(k, d / L[:, None])
        Rq = eixo_ang(e + [1e-9, 0, 0], deg(np.arctan2(np.linalg.norm(e, axis=1), -d[:, 2] / L)))
        Rq = Rq * np.stack([.80 * u3, u3, np.minimum(L / .67, 1.05)], 1)[:, None, :]
        p, R = apl(B[o], alto)[:, 0], B[o][:, :3, :3]
        p, R = p * (1 - senta[:, None]) + om * senta[:, None], R * (1 - senta[:, None, None]) + Rq * senta[:, None, None]
        # deitada
        p, R = p * (1 - deita[:, None]) + p2 * deita[:, None], R * (1 - deita[:, None, None]) + R2 * E * deita[:, None, None]
        alvos[o] = afim(R, p - vez(R, np.broadcast_to(alto, p.shape)))
    if not hasattr(c, "_veu"):
        from comum.saia import Saia
        c._veu = Saia([c.m, c.leve], VEU_SOLTO)
    for o in VEU_SOLTO["cima"] + VEU_SOLTO["baixo"]:
        M[o] = S.copy()
    guarda_, c._saia = c._saia, c._veu
    try:
        c.saia_solta(M, idle=I, sai=0, entra=3, freia=58, lado=0, mole=.4 + .6 * suave(38, 50, q), ar=.85, passos=3, veste=3 + 27 * suave(12, 20, q) - 24 * suave(43, 50, q), alvos=lambda _, corpo: {o: _mais(x, corpo) for o, x in alvos.items()},
                     k=dict(toca=40000., chao=300000., lim_d=.60, desl=2., prega=40., amassa=6., murcho=3., atrito=10., escala=4., escala_armado=4., lim_e=(-.05, .05)),
                     depois=(suave(13, 18, q), dict(toca=0., escala=.02, escala_armado=.02, lim_e=(-1.6, .25), prega=10., amassa=1., murcho=1.)))
    finally:
        c._saia = guarda_
    assenta_veu(c, M, suave(16, 19, q) * suave(48, 43, q), suave(20, 26, q), suave(39, 42, q) * suave(51, 47, q))
    # o braço esquerdo estendido ao chão torce o pano do ombro e mostrava o forro: a beira esquerda acompanha-o
    w = suave(30, 33, q) * suave(42, 38, q)
    acompanha(c, M, "Left", eixo_ang((-0.311, 0.164, 0.936), 26.5 * w), w[:, None] * [-0.088, -0.031, 0.019])
    baixo_ = np.min([m.pele_lote({**M, "sec_colar": S}, m.verts("veu", "veu_beira", "veu_avesso"))[:, :, 2].min(1) for m in (c.m, c.leve)], 0)
    sobe = envelope(np.maximum(-.006 - baixo_, 0) * (q < 60), 0, .45) * suave(1, 5, q)                 # ao bater com as costas, a barra não entra no chão
    for o in alvos:
        M[o][:, 2, 3] += sobe
    beiras_a_60(c, M, range(39, 44), 41)
    M["sec_colar"] = S.copy()
    # colar: debruçada, as tabuinhas pousam no regaço em vez de o atravessar
    m, p = c.m, A.Painel("sec_colar", (0, -1), **COLAR)
    ic, F, sobe = m.verts("colar"), m.tris("vestido_saia"), np.zeros(T)
    X = np.c_[m.V[ic], np.ones(len(ic))]
    for t in range(13, 44):
        bv = BVHTree.FromPolygons(m.pele(M, t).tolist(), F.tolist())
        for a in range(0, 125, 4):
            V = X @ (M[P + "Spine2"][t] @ em_volta(p.giro(np.array([a]), np.zeros(1)), cab["sec_colar"])[0]).T
            topo = [bv.ray_cast((x, y, 2.), (0, 0, -1.))[0] for x, y in V[:, :2]]
            if all(h is None or z > h[2] - .012 for h, z in zip(topo, V[:, 2])):
                break
        sobe[t] = a if a < 120 else sobe[t - 1]
    r = colar(c, M, C, None, c.p_idle, 0, 4)
    baixo = tr(S[:, :3, :3]) @ np.array([0, 0, -1.])                                                  # o prumo, visto do peito
    th, fi = r["sec_colar"]
    w = suave(13, 19, q) * suave(51, 45, q)
    th = th * (1 - w) + np.clip(gauss(np.maximum(envelope(sobe, 1, .9), np.clip(deg(np.arctan2(-baixo[:, 1], -baixo[:, 2])), 0, 120)), .8), 0, 125) * w
    fi = fi * (1 - .6 * w)
    r["sec_colar"], M["sec_colar"] = (th, fi), S @ em_volta(p.giro(th, fi), cab["sec_colar"])
    c.rel_panos = {o: (round(float(a.min()), 1), round(float(a.max()), 1), round(float(abs(b).max()), 1)) for o, (a, b) in r.items()}
    return M, rel


# ==========================================================================
FICHA = A.Ficha(
    arquivo=AQUI / "animacao.py", slug="dordia-salgueiro", X=X, PZ=PZ, raio=.012, minimo=(4, 8, 5), cena=Cena, resumo=ML.resumo,
    canais=("prato_w", "prato_p", "prato_g", "prato_i", "chama", "colar", "veu_T1", "veu_T2") + tuple(f"veu_{n}{k}" for n in ("segue", "rumo", "abre") for k in "LR"),
    parado=dict(quadril=(0, .004, -.0065), peL=(.100, -.020), peR=(-.100, .004), girL=9, girR=12, sp1=(-1, 0, 0), sp2=(-1, 0, 0), pesc=(2, 0, 0), cabeca=(4, 0, 0), ombL=(0, 4, 0), ombR=(0, -4, 0),
                maoL=PZ.PALMA_E, maoR=PZ.PALMA_D, maoqL=ML.quadro(PZ.FRENTE_E, PZ.FORA_E), maoqR=ML.quadro(PZ.FRENTE_D, PALMA_D), cotL=COT_E, cotR=COT_D, dedL=ABERTA, dedR=VAZIA,
                prato_w=0, prato_p=(0, 0, 0), prato_g=0, prato_i=(0, 0), chama=1, colar=0, veu_T1=0, veu_T2=0, veu_segueL=PZ.SEGUE, veu_segueR=PZ.SEGUE, veu_rumoL=0, veu_rumoR=0, veu_abreL=0, veu_abreR=0),
    acoes={"idle-loop": lambda c: c.idle(), "walk-loop": andar, "run-loop": correr, "attack": bater, "hit": apanhar, "death": morrer, "alert": alertar, "call-loop": chamar, "call_end": chamou},
    vel=VEL, brisa=lambda T: np.c_[onda(T, (1, .18, 0), (2, .10, .3)), onda(T, (2, .16, .2)), np.zeros(T)],
    sem_mao=lambda n, T: {l: np.ones(T) for l in LADOS},
    quadro={"death": (2.4, (0, .35, .5))},
    saia=dict(cima=PE.SAIA, baixo=[], pano=["vestido_saia"], pernas=["meia_E", "meia_D", "sapato_E", "sapato_D"], coxa=.080, joelho=.058, quadril=.110, folga=.010),
    medir=dict(arma=["prato_e_vela"], pano=["vestido_saia", "saia_avesso", "veu", "veu_beira", "veu_avesso", "colar", "chama", "forro", "matraca", "veu_alto"], mao={"Left": ["mao_E"], "Right": ["mao_D"]},
               sola={"Left": ["sapato_E"], "Right": ["sapato_D"]}, corpo_todo=["cabeca", "mao_D", "manga_E", "manga_D", "vestido_corpo", "vestido_cintura", "vestido_saia", "veu", "veu_beira", "cinto", "colar", "sapato_E", "sapato_D"],
               pares={"mao_no_vestido": (["mao_E", "mao_D"], ["vestido_corpo", "vestido_cintura", "vestido_saia"]), "manga_na_saia": (["manga_E", "manga_D"], ["vestido_saia"])},
               cobre={"pernas_na_saia": (["meia_E", "meia_D"], ["vestido_saia"])}),
    poses_rig=[("idle-loop", 1), ("walk-loop", 6), ("run-loop", 5), ("attack", 12), ("attack", 16), ("alert", 14), ("call-loop", 15), ("death", 74)],
)

if __name__ == "__main__":
    A.principal(FICHA, sys.argv[1:])
