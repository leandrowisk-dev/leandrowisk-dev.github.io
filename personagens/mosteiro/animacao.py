"""Animações da gente do mosteiro: `idle-loop` e `talk`, 30 fps, iguais na cheia e na leve. Ver animacao.md.

    python3 animacao.py resolver TRAB [aldara|rui|telo ...]          # calcula os movimentos (TRAB/<quem>_<ação>.npz)
    python3 animacao.py aplicar [TRAB] [quem ...] [de=PASTA] [em=PASTA]  # cola as ações nos .glb, venham de onde vierem; repetir não acumula. Sem TRAB, calcula na hora
    python3 animacao.py fbx [quem ...] [em=PASTA]                    # os .fbx com as ações, a partir dos .glb já com elas
    python3 animacao.py medir TRAB [quem ...] [cheia|leve]           # folgas, pés, mãos e emendas, em todos os quadros
    python3 animacao.py imagens [quem ...] [em=PASTA]                # animacoes/*.gif e *_folha.png, dos .glb com ações (precisa de THREE_DIR)

TRAB é uma pasta de trabalho fora do repositório. O esqueleto, o IK dos braços e das pernas, os dedos e a regra da capa são os do lacaio
(`../lacaio-do-ermo/animacao.py` e `acoes_novas.py`, só lidos); a pose parada e o alto do gesto partem de `poses.py`. Só chaves feitas à mão.

Cada ação é uma tabela de chaves por canal. A ferramenta é um corpo rígido com caminho próprio; a mão que a segura fica colada a ela, com a
mesma pega em todos os quadros, e o braço vai atrás por IK, com o cotovelo escolhido para a ação inteira. A capa sai dos braços; as costas
da capa e o linho atrasam-se por uma mola.
"""
import json
import math
import os
import pathlib
import subprocess
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [p for p in (str(AQUI), str(AQUI.parent / "lacaio-do-ermo"), str(AQUI.parents[1] / "estudio")) if p not in sys.path]
import poses as PO  # noqa: E402

A, N, P_, LADOS = PO.A, PO.N, PO.P_, PO.LADOS
nrm, base, afim, apl, em_volta, eixo_ang, suave, gauss = A.nrm, A.base, A.afim, A.apl, A.em_volta, A.eixo_ang, A.suave, A.gauss
FPS = 30
NOMES = {"aldara": "aldara-tourem", "rui": "rui-fragoso", "telo": "telo-alvao"}
QUADROS = {"aldara": {"idle-loop": 121, "talk": 46}, "telo": {"idle-loop": 91, "talk": 45}, "rui": {"idle-loop": 106, "talk": 43}}
VERSOES = ("cheia", "leve")


# ==========================================================================
# 1. Peças do motor que o lacaio não tem
# ==========================================================================
def curva(T, chaves):
    """[(quadro, valor)] -> (T, k), Hermite sem estouro e parada nos extremos."""
    c = A.AB.Curva([(q, [float(x) for x in np.atleast_1d(v)]) for q, v in chaves])
    return np.array([c(q) for q in range(1, T + 1)])


def segue(x, hz, amorte, ciclo):
    """x (T, k) seguido por uma mola de 2ª ordem: atraso e um pouco de balanço. No ciclo, fecha; na ação, parte do repouso."""
    x = np.asarray(x, float).reshape(len(x), -1)
    w, passos = 2 * math.pi * hz, 16
    n = len(x) - 1
    seq = np.concatenate([x[:-1]] * 5 + [x[:1]]) if ciclo else x
    y, v, out = seq[0].copy(), np.zeros(x.shape[1]), [seq[0].copy()]
    for a, b in zip(seq[:-1], seq[1:]):
        for s in range(1, passos + 1):
            v = v + ((a + (b - a) * s / passos - y) * w * w - 2 * amorte * w * v) / FPS / passos
            y = y + v / FPS / passos
        out.append(y.copy())
    out = np.array(out[-n - 1:])
    return out - out[:1] + x[:1]                              # o quadro 1 é sempre o parado


def assenta(x, n=9):
    """Leva os primeiros 2 e os últimos `n` quadros de um balanço ao valor do quadro 1, com velocidade zero."""
    q = np.arange(len(x))
    w = (suave(0, 2, q) * suave(len(x) - 1, len(x) - 1 - n, q))[:, None]
    return x[:1] * (1 - w) + x * w


class Ator(PO.Pessoa):
    """A `Pessoa` de poses.py, para todos os quadros de uma vez."""
    ALCANCE = .9955                                           # perna esticada até aqui; acima, a bacia desce em vez de o pé sair do chão

    def __init__(self, quem):
        super().__init__(quem)
        Q = PO.POSES[quem]
        self.Q, d = Q, Q["parado"]
        self.p0 = dict(PO.PADRAO) | d["canais"]
        _, M = self.corpo(d)                                  # acha a altura da bacia
        self.R0, self.t0 = (np.asarray(x, float) for x in d["arma"])
        self.pega = {}
        C = self.canais(1)
        M = self.tronco(C)
        for l in LADOS:                                       # a pega do parado, colada ao objeto dali em diante
            alvo, eixo, ded = Q["mao"][l]
            mundo = Q["objeto"] == "mundo"
            Ra = PO.quadro(self.R0 @ np.array(eixo, float), y=-(self.R0 @ np.array(ded, float) if mundo else np.array(ded, float)))
            r, _ = self.mao(l, M, self.R0 @ np.array(alvo, float) + self.t0, Ra[:, 2], -Ra[:, 1], l)
            p = self._ultimo
            W = afim(self.R0[None], self.t0[None] / 1000)[0]
            self.dedos(l, M, Q["dist"], np.linalg.inv(W))
            self.pega[l] = dict(alvo=np.array(alvo, float), R=self.R0.T @ self.crua(Ra, p), cot=float(p[2]), v=self._v)

    # ---- guarda o que `mao` e `dedos` acharam -------------------------------------------------
    def mao(self, l, M, alvo, polegar, dedos, chave, fr=None):
        velho = self.K.por_braco

        def ve(l_, M_, D, p):
            self._ultimo = np.array(p[0], float)
            return velho(l_, M_, D, p)
        self.K.por_braco = ve
        try:
            return super().mao(l, M, alvo, polegar, dedos, chave, fr)
        finally:
            del self.K.por_braco

    def dedos(self, l, M, dist, inv):
        velho = self.D.por

        def ve(l_, M_, v):
            self._v = np.array(v[0], float)
            return velho(l_, M_, v)
        self.D.por = ve
        try:
            return super().dedos(l, M, dist, inv)
        finally:
            del self.D.por

    @staticmethod
    def crua(Ra, p):
        """Referencial da mão com o giro e a obliquidade já dentro: Z = polegar, -Y = dedos."""
        f0, r = Ra @ (eixo_ang((0, 0, 1), np.array(p[0])) @ np.array([0, -1, 0.])), Ra[:, 2]
        n, a = np.cross(f0, r), math.radians(p[1])
        f, t = f0 * math.cos(a) + np.cross(n, f0) * math.sin(a), r * math.cos(a) + np.cross(n, r) * math.sin(a)
        return np.stack([np.cross(-f, t), -f, t], 1)

    # ---- corpo ----------------------------------------------------------------------------------
    def canais(self, T):
        return A.Canais(T, self.p0 | dict(quadril=(self.p0["quadril"][0], self.p0["quadril"][1], self.z)))

    def tronco(self, C):
        """Tronco e pernas. A bacia baixa o que for preciso para nenhum pé sair do chão."""
        L = {l: sum(np.linalg.norm(self.m.cab[P_ + l + a] - self.m.cab[P_ + l + b]) for a, b in (("UpLeg", "Leg"), ("Leg", "Foot"))) for l in LADOS}
        for _ in range(6):
            M = self.K.tronco(C)
            for l in LADOS:
                self.K.perna(l, M, C)
            passa = np.max([np.maximum(self.K.alcance[l] - self.ALCANCE, 0) * L[l] for l in LADOS], 0)
            if passa.max() < 1e-5:
                break
            C["quadril"][:, 2] -= passa * 1.02
        return M

    # ---- braços ------------------------------------------------------------------------------------
    def braco(self, l, M, alvo, R, ciclo, livre=None, vai=None):
        """alvo (T, 3) em m e R (T, 3, 3) da mão -> braço por IK. Só o giro do cotovelo é livre: o de menor esforço na ação inteira,
        com caminho liso, a partir do parado e de volta a ele. `vai` (T,) desloca a preferência (graus)."""
        T, c0 = len(alvo), self.pega[l]["cot"]
        D = dict(l=l, S=apl(M[P_ + l + "Shoulder"], self.m.cab[P_ + l + "Arm"])[:, 0], peito=M["sec_capa"][:, :3, :3], Mc=M["sec_capa"], alvo=alvo, Ra=R)
        g = np.arange(-110, 111, 2.0)
        nuc = dict(solto=np.array((1e6, 1e6, 1e6)), capa=self.K.nuvem_capa())
        pref = c0 + (np.zeros(T) if vai is None else vai)
        E = np.zeros((T, len(g)))
        for t in range(T):
            Dt = {k: (np.broadcast_to(v[t], (len(g),) + v.shape[1:]) if isinstance(v, np.ndarray) else v) for k, v in D.items()}
            x = np.zeros((len(g), 3))
            x[:, 2] = g
            E[t] = self.K.custo_braco(Dt, x, np.zeros(3), nuc)[0] + ((g - pref[t]) / 55) ** 2
        passa = ((g[:, None] - g[None]) / 7.0) ** 2
        preso = 1e4 * ((g - c0) / 20) ** 2
        E[0] += preso
        E[-1] += preso
        c, de = E[0].copy(), np.zeros((T, len(g)), int)
        for t in range(1, T):
            m = c[:, None] + passa
            de[t], c = m.argmin(0), m.min(0) + E[t]
        j, x = c.argmin(), np.zeros(T)
        for t in range(T - 1, -1, -1):
            x[t], j = g[j], de[t][j]
        x = gauss(np.pad(x, 6, mode="edge")[:, None], 2.6)[6:-6, 0]
        q = np.arange(T)
        w = suave(0, 6, q) * suave(T - 1, T - 7, q)
        x = c0 + (x - c0) * w
        p = np.zeros((T, 3))
        p[:, 2] = x
        r = self.K.por_braco(l, M, D, p)
        r["cotovelo"] = x
        return r

    def polegar_aberto(self, l, folga=4.0):
        """O polegar que deixa a mão sair de lado: o mais perto da pega que não toca no objeto, nem a caminho dele."""
        s_, C = LADOS[l], self.canais(1)
        M = self.tronco(C)
        W = afim(self.R0[None], self.t0[None] / 1000)
        h = self.pega[l]
        r = self.braco(l, M, (self.R0 @ h["alvo"] + self.t0)[None] / 1000, (self.R0 @ h["R"])[None], False)
        B, inv = M[P_ + l + "Hand"][0] @ self.m.rest[P_ + l + "Hand"], np.linalg.inv(W[0])
        _, rel, pts = self.D._cadeia(l, "Thumb")
        sorte, teto = np.random.default_rng(5), np.array([50, 45, 50, 40, 20, 25.])
        g = h["v"][12:]
        X, f = sorte.uniform(-1, 1, (6000, 6)) * teto, self.D._rot_polegar
        for volta in range(6):
            c = np.abs(X - g).sum(1) * .02
            for k, w in ((1.0, 40), (.6, 12)):                # aberto, e a meio caminho
                Y = g + (X - g) * k
                q = self.D._poe(B, rel, pts, [f(Y[:, 0], Y[:, 1], Y[:, 2]), f(Y[:, 3], 0 * Y[:, 3], Y[:, 4]), eixo_ang((1, 0, 0), np.maximum(Y[:, 5], 0))])
                for x in q:
                    # à frente do objeto, no sentido em que a mão recua, também tem de estar livre
                    for anda in (0, 14, 28, 45) if k == 1.0 else (0,):
                        z = x + self.recuo(l) * anda / 1000
                        c = c + w * np.maximum((folga if k == 1.0 else 0) - self.Q["dist"]((z @ inv[:3, :3].T + inv[:3, 3]) * 1000).min(-1), 0)
            o = np.argsort(c)[:60]
            X = np.concatenate([X[o], np.clip(X[sorte.choice(o, 2500)] + sorte.normal(0, 14 * .65 ** volta, (2500, 6)), -teto, teto)])
        return X[0], float(c[o[0]])

    def recuo(self, l):
        """Para onde a mão sai quando larga: o contrário de onde a palma olha."""
        R = self.R0 @ self.pega[l]["R"]
        return -np.cross(-R[:, 1], R[:, 2]) * LADOS[l]

    # ---- tudo ----------------------------------------------------------------------------------------
    def montar(self, C, arma, ciclo, solta=None, linho=None, capa_T=None, dedos=None):
        """arma = (R (T,3,3), t (T,3) mm). solta = {lado: (T, w 0..1, alvo mm, R)}. linho e capa_T = graus por quadro."""
        T = C.T
        M = self.tronco(C)
        R, t = arma
        W = afim(R, t / 1000)
        M["sec_arma"] = W if self.Q["objeto"] == "mundo" else W @ np.linalg.inv(self.m.rest["sec_arma"])[None]
        rel = {}
        for l in LADOS:
            h = self.pega[l]
            alvo, Rm = (R @ h["alvo"] + t) / 1000, R @ h["R"]
            vai = None
            if solta and l in solta:
                alvo, Rm, vai = solta[l](alvo, Rm)
            r = self.braco(l, M, alvo, Rm, ciclo, vai=vai)
            v = np.tile(h["v"], (T, 1))
            if dedos and l in dedos:
                v = dedos[l](v)
            self.D.por(l, M, v)
            n = "sec_capa_E" if l == "Left" else "sec_capa_D"
            s, abre = LADOS[l], C["painel"][:, 0 if l == "Left" else 1]
            recua = C["recua"][:, 0 if l == "Left" else 1] if "recua" in C else np.zeros(T)      # graus que o painel fica atrás do braço
            M[n] = M["sec_capa"] @ em_volta(eixo_ang((1, 0, 0), recua) @ eixo_ang((0, -1, 0), s * abre) @ N.Corpo.painel_do_braco(r["Up"], s), self.m.cab[n])
            rel[l] = {k: r[k] for k in ("torce", "dobra", "lat", "fr", "cot", "sobra", "falta", "cotovelo")} | {"joelho": self.K.joelho[l].copy(), "perna": self.K.alcance[l].copy()}
        a = np.zeros((T, 2)) if capa_T is None else capa_T
        M["sec_capa_T"] = M["sec_capa"] @ em_volta(eixo_ang((0, 1, 0), a[:, 1]) @ eixo_ang((1, 0, 0), a[:, 0]), self.m.cab["sec_capa_T"])
        g = self.prumo(M) if linho is None else linho
        g = segue(g, 1.5, .30, ciclo)[:, 0]
        if not ciclo:
            g = assenta(g[:, None])[:, 0]
        lado = segue(C["quadril"][:, :1] * -300, 1.4, .30, ciclo) - C["quadril"][:, :1] * -300      # o linho fica para trás quando o peso muda
        lado = lado if ciclo else assenta(lado)
        M["sec_linho"] = M["sec_capa"] @ em_volta(eixo_ang((0, 1, 0), np.clip(lado[:, 0], -6, 6)) @ eixo_ang((1, 0, 0), g), self.m.cab["sec_linho"])
        return M, rel

    @staticmethod
    def prumo(M):
        """A regra de poses.py: o linho desfaz quase toda a inclinação do peito."""
        inc = np.degrees(np.arctan2(-M["sec_capa"][:, 1, 2], M["sec_capa"][:, 2, 2]))
        return -np.clip(inc.clip(0) * .85, 0, 12)

    def costas(self, M_ou_C, ciclo, ganho=1.0, hz=1.6, amorte=.32, lim=((0, 9), (-4, 4))):
        """As costas da capa atrasam-se do peito: abrem quando ele se inclina depressa e varrem para o lado quando ele roda."""
        C = M_ou_C
        inc = sum(C[k][:, :1] for k in ("quadril_r", "sp0", "sp1", "sp2"))
        giro = sum(C[k][:, 2:] for k in ("quadril_r", "sp0", "sp1", "sp2"))
        x = segue(inc, hz, amorte, ciclo) - inc
        y = segue(giro, hz, amorte, ciclo) - giro
        a = np.c_[lim[0][1] * np.tanh(np.maximum(-x * ganho, 0) / lim[0][1]), lim[1][1] * np.tanh(-y * ganho * .8 / lim[1][1])]
        return a if ciclo else assenta(a)


def giros(T, chaves):
    """[(quadro, R)] -> (T, 3, 3): a mão a rodar de pose em pose, sem parar nas do meio."""
    qs = A.quat(np.stack([R for _, R in chaves]))
    return A.de_quat(nrm(curva(T, [(q, list(v)) for (q, _), v in zip(chaves, qs)])))


def palma(dedos, polegar):
    """Referencial da mão esquerda: `dedos` = para onde apontam; `polegar` = graus: 0 palma para baixo, 90 polegar em cima, 180 palma para cima."""
    d = nrm(np.array(dedos, float))
    chao = nrm(np.cross(d, [0, 0, 1.0]))
    return PO.quadro(chao * math.cos(math.radians(polegar)) + np.cross(chao, d) * math.sin(math.radians(polegar)), y=-d)


def peso(C, x, bacia=2.0, ombros=1.4, desce=0.0):
    """O peso passa para a perna do lado de x (mm, + = esquerda): a bacia vai e sobe desse lado, os ombros fazem o contrário um pouco depois."""
    w = np.asarray(x, float) / max(np.abs(x).max(), 1e-6)
    atras = np.r_[np.repeat(w[:1], 4), w[:-4]]
    z = 0 * w
    C.soma("quadril", np.c_[x / 1000, z, -desce * np.abs(w) / 1000])
    C.soma("quadril_r", np.c_[z, -bacia * w, z])
    C.soma("sp1", np.c_[z, .5 * bacia * w + .5 * ombros * atras, z])
    C.soma("sp2", np.c_[z, .5 * bacia * w + .5 * ombros * atras, z])


def palha(C, ciclo, base=0.0, ganho=.22):
    """Os painéis ficam para trás quando o corpo anda de lado: um abre, o outro assenta (graus, somados à abertura do braço)."""
    x = C["quadril"][:, :1] * 1000 + C["sp2"][:, 1:2] * 4
    d = (segue(x, 1.3, .30, ciclo) - x)[:, 0] * ganho
    d = d if ciclo else assenta(d[:, None])[:, 0]
    C["painel"] = C["painel"] + np.c_[np.clip(base + d, -1.0, 5), np.clip(base - d, -1.0, 5)]


def de_para(T, a, b, chaves):
    """Valores entre a pose `a` (0) e a `b` (1), pelas chaves [(quadro, peso)]."""
    w = curva(T, chaves)
    return np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * w


# ==========================================================================
# 2. Aldara: a banca aberta. Direita, atenta; é a cabeça que trabalha
# ==========================================================================
def aldara_idle(s: Ator):
    T = 121
    C, f = s.canais(T), np.arange(T) / 120
    # 1. confere a mercadoria, do pão ao novelo, com o peso na perna direita; 2. passa para a esquerda, ergue o queixo e procura freguês no caminho
    x = 24 * curva(T, [(1, 0), (6, 0), (25, -1), (47, -1), (68, 1), (92, 1), (117, 0), (121, 0)])[:, 0]
    peso(C, x, 2.4, 2.6)
    baixa = curva(T, [(1, 0), (8, 0), (24, 1), (46, .94), (62, -.42), (90, -.36), (113, 0), (121, 0)])[:, 0]
    vira = curva(T, [(1, 0), (8, 0), (23, -10), (30, -9), (46, 7), (64, 19), (74, 20), (88, 17.5), (112, 0), (121, 0)])[:, 0]
    atraso = np.r_[vira[-6:-1], vira[:-5]]
    C.soma("pesc", np.c_[3.2 * baixa, 0 * f, .40 * vira])
    C.soma("cabeca", np.c_[5.6 * baixa, -.10 * vira + .06 * x, .42 * vira])
    C.soma("sp0", np.c_[1.0 * baixa, 0 * f, .06 * atraso])
    C.soma("sp1", np.c_[1.4 * baixa, 0 * f, .06 * atraso])
    C.soma("sp2", np.c_[1.5 * baixa, 0 * f, .08 * atraso])
    C["painel"] = np.c_[1.4 * (.5 - .5 * np.cos(4 * np.pi * f)), 1.4 * (.5 - .5 * np.cos(4 * np.pi * f))]
    palha(C, True)
    # o tabuleiro vai com o corpo; ela inclina-o para si quando confere, e larga-o um pouco quando olha para longe
    R = eixo_ang((1, 0, 0), -3.0 * np.clip(baixa, 0, 1) + 2.0 * np.clip(-baixa, 0, 1)) @ eixo_ang((0, 1, 0), .035 * x)
    p = np.array([0, -215, 967.0])
    t = p + np.c_[.55 * x, 6 * np.clip(baixa, 0, 1), 9 * baixa] - (R @ p)
    return s.montar(C, (R, t), True, capa_T=s.costas(C, True, 1.6))


OFERTA = dict(tabuleiro=55.0, baixa=5.0)


def aldara_talk(s: Ator):
    """Oferece a banca: a correia aguenta o tabuleiro, a mão esquerda larga-o e passa aberta por cima da mercadoria, do pão para fora;
    o tronco e a aba inclinam-se para o freguês. A direita não sai da borda."""
    T = 46
    C, g = s.canais(T), s.Q["gesto"]["canais"]
    for k, o in (("sp0", 0), ("sp1", 1), ("sp2", 2)):
        C[k] = de_para(T, s.p0[k], g[k], [(1, 0), (5 + o, -.25), (17 + o, 1.2), (23 + o, 1.55), (30 + o, 1.45), (41 + o, 0), (46, 0)])
        C.soma(k, np.c_[np.zeros((T, 2)), curva(T, [(1, 0), (13, -1.6), (26, 2.2), (31, 2.0), (43, 0), (46, 0)])[:, 0]])      # vai com a mão: ao pão e depois para fora
    aceno = [(1, 0), (6, -.20), (15, .45), (24, 1), (29, 1), (39, 0), (46, 0)]
    C["pesc"] = de_para(T, s.p0["pesc"], g["pesc"], aceno)
    C["cabeca"] = de_para(T, s.p0["cabeca"], g["cabeca"], aceno)
    C.soma("cabeca", np.c_[np.zeros(T), curva(T, [(1, 0), (14, -3), (26, 5), (31, 5), (43, 0), (46, 0)])[:, 0], curva(T, [(1, 0), (13, -7), (26, 3), (31, 3), (43, 0), (46, 0)])[:, 0]])
    peso(C, 16 * curva(T, [(1, 0), (13, -.5), (26, 1), (31, 1), (41, 0), (46, 0)])[:, 0], 1.4, .6)
    C.soma("quadril", np.c_[np.zeros(T), curva(T, [(1, 0), (5, .004), (22, -.010), (30, -.010), (42, 0), (46, 0)])[:, 0], np.zeros(T)])
    e = curva(T, [(1, 0), (5, -.10), (18, 1), (29, 1), (41, 0), (46, 0)])[:, 0]
    solto = curva(T, [(1, 0), (4, 0), (9, 1), (14, .75), (36, .8), (43, 0), (46, 0)])[:, 0]              # sem a mão esquerda, esse lado descai na correia
    R = eixo_ang((1, 0, 0), OFERTA["baixa"] * e) @ eixo_ang((0, 1, 0), 1.8 * solto)
    p = np.array([0, -215, 967.0])
    t = p + np.c_[np.zeros(T), -OFERTA["tabuleiro"] * e, -3 * solto] - (R @ p)
    palha(C, False)
    C["painel"] = C["painel"] + curva(T, [(1, 0), (16, 1.5), (30, 2), (43, 0), (46, 0)])
    C["recua"] = np.c_[curva(T, [(1, 0), (4, 0), (8, ABRE), (12.5, SEGURA), (18, SEGURA), (24, RECUA), (30, RECUA), (36, FECHA), (42, 0), (46, 0)])[:, 0], np.zeros(T)]     # a palha sobe menos do que o braço: a correia não lhe toca
    pol, q = s.pega["Left"]["v"][12:], np.arange(1, T + 1)                       # o polegar está por dentro da borda: a mão sai para cima, com ele como estava
    presa = suave(3.6, 1.6, q) * (q < 20) + suave(41, 43, q) * (q >= 20)

    def caminho(alvo_, Rm):
        rec = np.array([9, 4, 60.0])
        b0, b1 = alvo_[4] * 1000, alvo_[41] * 1000                               # a borda, onde ela está quando a mão sai e quando volta
        c = curva(T, [(1, b0), (2, b0), (5.6, b0 + rec)] + [(k, np.array(v, float)) for k, v in ARCO] + [(38.6, b1 + rec), (42.6, b1), (46, b1)])
        c = gauss(np.pad(c, ((8, 8), (0, 0)), mode="edge"), 1.0)[8:-8] / 1000
        G = giros(T, [(1, Rm[0]), (5, Rm[0])] + [(k, palma(*v)) for k, v in GIRO] + [(41, Rm[41]), (46, Rm[45])])
        return c * (1 - presa[:, None]) + alvo_ * presa[:, None], A.slerp(G, Rm, presa), COTOVELO * curva(T, [(1, 0), (10, 1), (30, 1), (42, 0), (46, 0)])[:, 0]

    def dedos(v):
        abre = curva(T, [(1, 0), (4.8, 0), (9, 1), (32, 1), (38.5, 0), (46, 0)])                # sobe de mão fechada, abre no ar; volta já fechada, por cima
        longe = np.ones((T, 1))
        u = np.tile(ABERTA, (T, 1))
        u[:, 12:] = pol * (1 - longe) + u[:, 12:] * longe
        u[:, [0, 3, 6, 9]] += curva(T, [(1, 0), (13, 10), (25, 0), (30, 2), (37, 10), (46, 0)])
        return v * (1 - abre) + u * abre
    M, rel = s.montar(C, (R, t), False, capa_T=s.costas(C, False, 1.3), solta={"Left": caminho}, dedos={"Left": dedos})
    juntar_dedos(s.m, M, "Left", curva(T, [(1, 0), (7, 0), (13, .9), (31, .9), (37, 0), (46, 0)])[:, 0])
    return M, rel


RECUA = 9.0                                                                       # graus que a palha fica atrás do braço
COTOVELO = -30.0
SEGURA = 15.0
FECHA = -7.0
ABRE = -8.0                                                                        # e quanto se afasta quando a mão passa por baixo dela
# a mão da Aldara: por onde passa a palma (mm) e como roda (dedos, polegar)
ARCO = [(12, (210, -440, 1100)), (18.5, (290, -485, 1130)), (25, (440, -410, 1125)), (30, (448, -402, 1112))]
GIRO = [(12, ((-.72, -.68, 0), 25)), (18.5, ((-.1, -1, .12), 70)), (25, ((.74, -.62, .25), 122)), (30, ((.78, -.58, .2), 128))]


# ==========================================================================
# 3. Telo: conta casas com fumo. Quieto, agarrado à escada; é o bico do capuz que o denuncia
# ==========================================================================
def telo_idle(s: Ator):
    T = 91
    C, f = s.canais(T), np.arange(T) / 90
    # conta duas casas do lado de dentro, com o queixo, e estica-se para fora da escada, agarrado a ela, para ver a última
    estica = curva(T, [(1, 0), (36, 0), (41, -.10), (55, 1), (69, 1), (88, 0), (91, 0)])[:, 0]
    vira = curva(T, [(1, 0), (4, 0), (14, -15), (22, -15), (29, -7), (37, -7), (54, 3), (69, 3), (87, 0), (91, 0)])[:, 0]
    queixo = curva(T, [(1, 0), (13, 0), (17, 1), (22, .1), (29, .1), (33, 1), (38, 0), (56, 0), (61, .7), (66, 0), (91, 0)])[:, 0]
    x = curva(T, [(1, 0), (16, -9), (34, -9), (55, 32), (69, 33), (89, 0), (91, 0)])[:, 0]
    peso(C, x, 2.4, 0.0)
    C.soma("pesc", np.c_[2.0 * queixo - 3 * estica, 0 * f, .35 * vira])
    C.soma("cabeca", np.c_[5.0 * queixo - 5 * estica, .15 * vira + 2 * estica, .65 * vira])
    for k, w in (("sp0", .30), ("sp1", .35), ("sp2", .35)):
        C.soma(k, w * np.c_[-3.0 * estica, 4.6 * estica, 6.5 * estica])
    C.soma("quadril_r", np.c_[0 * f, 0 * f, 2.0 * estica])
    C["painel"] = np.c_[1.0 * (.5 - .5 * np.cos(4 * np.pi * f)), 0 * f]
    palha(C, True, ganho=.16)
    C["recua"] = np.c_[0 * f, 5.0 * curva(T, [(1, 0), (14, 1), (69, 1), (88, 0), (91, 0)])[:, 0]]
    v = np.gradient(np.r_[vira[:-1], vira[:-1], vira])[T - 1:2 * T - 1]
    y = segue(np.r_[v[-7:-1], v[:-6]][:, None], 1.3, .38, True)[:, 0]              # o bico atrasa 6 quadros
    y = 4.0 * (y - y[0]) / np.abs(y - y[0]).max()
    a = s.costas(C, True, 1.4, lim=((0, 9), (-6, 6))) + np.c_[0 * f, y]
    R, t = (np.tile(k, (T,) + (1,) * k.ndim) for k in (s.R0, s.t0))
    return s.montar(C, (R, t), True, capa_T=a)


VALE = dict(mao=(545, -395, 1236), dedos=(.86, -.48, .30), polegar=62)                 # a palma (mm), para onde vão os dedos e quanto o polegar sobe da palma para baixo
ABERTA = np.array([-4, -8, -8, -3, -8, -8, -1, -8, -8, 1, -6, -8, 0, 0, 0, 0, 0, 0], float)            # a mão que mostra o vale: dedos juntos, quase direitos


def juntar_dedos(m, M, l, w):
    """Encosta os dedos uns aos outros, na direção do médio; w (T,) em 0..1. No descanso a mão do lacaio está aberta em leque."""
    d = {k: m.cab[f"{P_}{l}Hand{k}2"] - m.cab[f"{P_}{l}Hand{k}1"] for k in PO.A.Dedos.NOMES}
    meio = nrm(d["Middle"][:2])
    for k in d:
        a = nrm(d[k][:2])
        g = math.degrees(math.atan2(a[0] * meio[1] - a[1] * meio[0], a @ meio))   # no descanso a palma olha para baixo: o leque abre em volta de Z
        o = f"{P_}{l}Hand{k}1"
        X = M[P_ + l + "Hand"] @ em_volta(eixo_ang((0, 0, 1), g * w), m.cab[o]) @ np.linalg.inv(M[P_ + l + "Hand"])
        for i in (1, 2, 3):
            M[f"{P_}{l}Hand{k}{i}"] = X @ M[f"{P_}{l}Hand{k}{i}"]


ESCADA = 10.0                                                                     # graus que o canto direito da capa se afasta da escada


def telo_talk(s: Ator):
    """Levanta o queixo, desenrola o tronco e mostra o vale com a mão esquerda. A direita e a escada não se mexem."""
    T = 45
    C, g = s.canais(T), s.Q["gesto"]["canais"]
    for k, o in (("quadril_r", 0), ("sp0", 0), ("sp1", 1), ("sp2", 2)):
        C[k] = de_para(T, s.p0[k], g[k], [(1, 0), (3, -.08), (11 + o, 1), (27, 1), (39 + o, 0), (45, 0)])
    C["pesc"] = de_para(T, s.p0["pesc"], g["pesc"], [(1, 0), (6, 1), (27, 1), (37, 0), (45, 0)])
    C["cabeca"] = de_para(T, s.p0["cabeca"], g["cabeca"], [(1, 0), (6, 1), (14, 1.1), (20, .85), (27, 1), (38, 0), (45, 0)])
    C.soma("quadril", np.c_[curva(T, [(1, 0), (13, .022), (27, .024), (41, 0), (45, 0)])[:, 0], np.zeros((T, 2))])      # o peso vai para o lado do vale
    C["recua"] = np.c_[np.zeros(T), curva(T, [(1, 0), (7.5, ESCADA), (33, ESCADA), (43, 0), (45, 0)])[:, 0]]      # o canto direito da capa larga a escada
    alvo, ded = VALE["mao"], nrm(np.array(VALE["dedos"], float))
    Rg = palma(ded, VALE["polegar"])
    L = s.pega["Left"]
    a0, R0 = s.R0 @ L["alvo"] + s.t0, s.R0 @ L["R"]
    sai = a0 + 48 * s.recuo("Left")
    passa = np.array([160, -445, 1050.0])
    alto = np.asarray(alvo, float)

    def caminho(alvo_, Rm):
        p = curva(T, [(1, a0), (3.5, a0), (6, sai), (9, passa), (13.5, alto + [6, -4, 6]), (17, alto), (27, alto + [-4, -4, -10]), (34, passa + [10, 0, 6]), (37.5, sai), (41, a0), (45, a0)])
        p = gauss(np.pad(p, ((8, 8), (0, 0)), mode="edge"), .8)[8:-8]
        q = np.arange(T)
        k = (suave(2, 4, q) * suave(41, 39, q))[:, None]                         # presa ao montante até largar e depois de pegar
        p = a0 + (p - a0) * k
        w = curva(T, [(1, 0), (4, 0), (13, 1), (27, 1), (37, 0), (45, 0)])[:, 0]
        cai = curva(T, [(1, 0), (13, 0), (16, -5), (27, 4), (37, 0), (45, 0)])[:, 0]        # o pulso chega depois do braço e acaba a descair
        R = A.slerp(np.tile(R0, (T, 1, 1)), np.tile(Rg, (T, 1, 1)), w)
        R = eixo_ang(nrm(np.cross([0, 0, 1.0], -Rg[:, 1])), cai) @ R
        return p / 1000, R, -40 * w

    pol, resto = s.polegar_aberto("Left")
    print(f"   polegar aberto {pol.round().astype(int).tolist()}, sobra {resto:.2f}")

    def dedos(v):
        abre = curva(T, [(1, 0), (4, 1), (12, 1), (37.5, 1), (42, 0), (45, 0)])
        longe = curva(T, [(1, 0), (6, 0), (12, 1), (30, 1), (36, 0), (45, 0)])
        u = np.tile(ABERTA, (T, 1))
        u[:, 12:] = pol * (1 - longe) + u[:, 12:] * longe
        u[:, [0, 3, 6, 9]] += curva(T, [(1, 0), (5, 14), (13, 4), (16, 0), (27, 3), (35, 12), (45, 0)])      # soltos no caminho, estendidos no alto
        return v * (1 - abre) + u * abre
    R, t = (np.tile(x, (T,) + (1,) * x.ndim) for x in (s.R0, s.t0))
    M, rel = s.montar(C, (R, t), False, solta={"Left": caminho}, dedos={"Left": dedos}, capa_T=s.costas(C, False, .8))
    juntar_dedos(s.m, M, "Left", curva(T, [(1, 0), (6, 0), (13, 1), (27, 1), (35, 0), (45, 0)])[:, 0])
    return M, rel


# ==========================================================================
# 4. Rui: pesado, apoiado no malho. Olha a peça; levanta a cara quando chega alguém e volta logo ao ferro
# ==========================================================================
OLHA = dict(sp=-1.1, pesc=(-13, 0, 10), cabeca=(-21, 0, 19))                       # do chão para quem chega, em graus


def rui_idle(s: Ator):
    T = 106
    C, f = s.canais(T), np.arange(T) / 105
    # 1. examina a peça no chão; 2. endireita-se, passa o peso para a outra perna e olha para a frente; 3. volta ao ferro e assenta o peso no malho
    olha = curva(T, [(1, 0), (5, 0), (13, -.10), (29, 1), (66, .97), (83, -.06), (92, .02), (104, 0), (106, 0)])[:, 0]
    x = curva(T, [(1, 0), (4, 0), (14, -10), (33, 19), (63, 19), (86, -24), (92, -24), (101, 0), (106, 0)])[:, 0]
    peso(C, x, 2.2, 2.0, 3)
    assenta_ = curva(T, [(1, 0), (74, 0), (87, 1), (92, 1), (103, 0), (106, 0)])[:, 0]                 # descarrega o peso no cabo
    for k in ("sp0", "sp1", "sp2"):
        C.soma(k, np.c_[OLHA["sp"] * olha + .9 * assenta_, 0 * f, 0 * f])
    C.soma("quadril", np.c_[0 * f, -.012 * olha.clip(0), -.007 * assenta_])
    corre = curva(T, [(1, 0), (28, 0), (38, 5), (46, 5), (60, -8), (66, -8), (82, 0), (106, 0)])[:, 0]     # corre o pátio com a cara levantada
    C.soma("pesc", np.array(OLHA["pesc"]) * olha[:, None] + np.c_[1.5 * assenta_, 0 * f, .4 * corre])
    C.soma("cabeca", np.array(OLHA["cabeca"]) * olha[:, None] + np.c_[3 * assenta_, 3.0 * assenta_, .6 * corre])
    palha(C, True, ganho=.14)
    R, t = (np.tile(k, (T,) + (1,) * k.ndim) for k in (s.R0, s.t0))                # o malho não se mexe: a cabeça está assente no chão
    return s.montar(C, (R, t), True, linho=avental(s, C), capa_T=s.costas(C, True, 1.2))


def avental(s, C, segue_=1.0):
    """O avental cai a prumo: desfaz o que o peito se inclina ou endireita."""
    inc = sum(C[k][:, 0] - s.p0[k][0] for k in ("sp0", "sp1", "sp2"))
    return s.Q["parado"]["linho"] - segue_ * inc


# a mão esquerda do Rui: "espera, deixa acabar o som"
ESPERA = dict(mao=(432, -420, 1200), dedos=(.60, -.32, .73), polegar=75, sobe=95.0)


def rui_talk(s: Ator):
    """Larga o cabo com a esquerda e ergue o malho com a direita; o ferro cai uma vez e a mão aberta pede que se espere até o som acabar."""
    T, q = 43, np.arange(1, 44)
    g = s.Q["gesto"]
    z0 = s.z
    s.corpo(g)                                                                   # a altura da bacia com os joelhos a 18 graus
    z1, s.z = s.z, z0
    C = s.canais(T)
    ergue = [(1, 0), (4, -.16), (13, 1), (15.5, 1), (21, -.28), (25, -.05), (31, 0), (43, 0)]        # encolhe, ergue com as pernas, cai com o ferro
    C["quadril"][:, 2] = de_para(T, [z0], [z1], ergue)[:, 0]
    for k, o in (("sp0", 0), ("sp1", .6), ("sp2", 1.2)):
        C[k] = de_para(T, s.p0[k], g["canais"][k], [(1, 0), (4 + o, -.15), (13 + o, 1), (16 + o, 1), (21 + o, .15), (25 + o, .45), (31, .45), (41, 0), (43, 0)])
    peso(C, curva(T, [(1, 0), (13, -16), (20, -18), (30, -14), (38, 0), (43, 0)])[:, 0], 1.6, .8)        # o ferro está todo na direita: o peso também
    # a cara sobe com o malho, leva o baque e fica em quem está à frente, um pouco de lado, a ouvir
    olha = curva(T, [(1, 0), (4, -.05), (14, .80), (18, .85), (21, .66), (25, .85), (31, .82), (41, 0), (43, 0)])[:, 0]
    C.soma("pesc", np.array(OLHA["pesc"]) * olha[:, None])
    C.soma("cabeca", np.array(OLHA["cabeca"]) * olha[:, None] + np.c_[np.zeros(T), curva(T, [(1, 0), (19, 0), (26, 7), (31, 7), (41, 0), (43, 0)])[:, 0], np.zeros(T)])
    # o ferro: sobe a prumo, cai em queda livre em 5 quadros, bate no 20 e salta uma vez
    w = curva(T, [(1, 0), (3, 0), (13, 1), (15, .985), (43, .985)])[:, 0]
    w = np.where(q > 15, .985 * np.clip(1 - ((q - 15) / 5.0) ** 2, 0, None), w)
    R1, t1 = (np.asarray(x, float) for x in g["arma"])
    R = A.slerp(np.tile(s.R0, (T, 1, 1)), np.tile(R1, (T, 1, 1)), w)
    t = s.t0 + (np.r_[t1[:2], s.t0[2] + ESPERA["sobe"]] - s.t0) * w[:, None]
    t[:, 2] += np.where((q > 20) & (q < 23), 12 * (1 - ((q - 21.5) / 1.5) ** 2), 0)
    L, alto = s.pega["Left"], np.array(ESPERA["mao"], float)
    Rg = palma(ESPERA["dedos"], ESPERA["polegar"])
    presa = suave(4.5, 2.5, q) * (q < 20) + suave(38.5, 40.5, q) * (q >= 20)
    pol, resto = s.polegar_aberto("Left")
    print(f"   polegar aberto {pol.round().astype(int).tolist()}, sobra {resto:.2f}")

    def caminho(alvo_, Rm):
        a0 = s.R0 @ L["alvo"] + s.t0
        sai = a0 + 55 * s.recuo("Left")
        meio = np.array(PASSA, float)
        p = curva(T, [(1, a0), (2.5, a0), (6, sai + [0, 0, 20]), (9.5, meio), (15, alto + [4, -4, 8]), (18, alto), (20.5, alto + [0, -6, -16]), (24, alto + [0, -6, 4]), (29, alto), (34.5, meio), (38, sai), (40.5, a0), (43, a0)])
        p = gauss(np.pad(p, ((8, 8), (0, 0)), mode="edge"), .8)[8:-8] / 1000
        G = giros(T, [(1, Rm[0]), (4, Rm[0]), (15, Rg), (29, Rg), (38.5, Rm[42]), (43, Rm[42])])
        return p * (1 - presa[:, None]) + alvo_ * presa[:, None], A.slerp(G, Rm, presa), -115 * curva(T, [(1, 0), (3, 0), (15, 1), (28, 1), (40, 0), (43, 0)])[:, 0]

    def dedos(v):
        abre = curva(T, [(1, 0), (5, 1), (12, 1), (37, 1), (41, 0), (43, 0)])
        longe = curva(T, [(1, 0), (5, 0), (12, 1), (31, 1), (36, 0), (43, 0)])
        u = np.tile(ABERTA, (T, 1))
        u[:, 12:] = pol * (1 - longe) + u[:, 12:] * longe
        u[:, [0, 3, 6, 9]] += curva(T, [(1, 0), (5, 10), (13, 4), (16, 0), (30, 3), (36, 10), (43, 0)])
        return v * (1 - abre) + u * abre
    palha(C, False, ganho=.14)
    bate = curva(T, [(1, 0), (16, 0), (17.5, -5.5), (19.5, -5.5), (24, 0), (43, 0)])[:, 0]                  # os joelhos dobram com a pancada e empurram o avental
    M, rel = s.montar(C, (R, t), False, linho=avental(s, C) + bate, capa_T=s.costas(C, False, 1.0), solta={"Left": caminho}, dedos={"Left": dedos})
    juntar_dedos(s.m, M, "Left", curva(T, [(1, 0), (6, 0), (14, .7), (31, .7), (36, 0), (43, 0)])[:, 0])
    return M, rel


PASSA = (270, -470, 1110)


ACOES = {"aldara": {"idle-loop": aldara_idle, "talk": aldara_talk}, "telo": {"idle-loop": telo_idle, "talk": telo_talk}, "rui": {"idle-loop": rui_idle, "talk": rui_talk}}


# ==========================================================================
# 5. Resolver e aplicar
# ==========================================================================
def ler(trab, quem, nome):
    return dict(np.load(pathlib.Path(trab) / f"{quem}_{nome}.npz"))


def resolver(trab, quens):
    trab = pathlib.Path(trab)
    trab.mkdir(parents=True, exist_ok=True)
    for q in quens:
        s = Ator(q)
        for nome, f in ACOES[q].items():
            M, rel = f(s)
            M = {k: v.copy() for k, v in M.items()}
            for k, v in M.items():
                assert len(v) == QUADROS[q][nome], (q, nome, k, len(v))
            np.savez(trab / f"{q}_{nome}.npz", **M)
            print(f"[{q} {nome}] {QUADROS[q][nome]} quadros")
            for l in LADOS:
                r = rel[l]
                faixa = lambda k: f"{r[k].min():.0f}..{r[k].max():.0f}@{int(np.abs(r[k]).argmax()) + 1}"  # noqa: E731
                print(f"   {l:5s} " + "  ".join(f"{d} {faixa(k)}" for d, k in (("torção", "torce"), ("punho", "dobra"), ("lado", "lat"), ("frente", "fr"), ("cotovelo", "cot"), ("giro", "cotovelo"), ("sobra", "sobra"), ("joelho", "joelho"))) + f"  falta {r['falta'].max() * 1000:.1f}  perna {r['perna'].max():.4f}")


def _sem_acoes(j, blob):
    """Tira as ações e o que só elas usavam: aplicar duas vezes dá o mesmo arquivo."""
    j = json.loads(json.dumps(j))
    j.pop("animations", None)
    usa = [p["attributes"] for m in j["meshes"] for p in m["primitives"]]
    ref = [(d, k) for d in usa for k in d] + [(p, "indices") for m in j["meshes"] for p in m["primitives"] if "indices" in p] + [(s, "inverseBindMatrices") for s in j["skins"]]
    fica = sorted({d[k] for d, k in ref})
    novo = {i: n for n, i in enumerate(fica)}
    for d, k in ref:
        d[k] = novo[d[k]]
    j["accessors"] = [j["accessors"][i] for i in fica]
    ref = [(a, "bufferView") for a in j["accessors"]] + [(i, "bufferView") for i in j.get("images", ()) if "bufferView" in i]
    fica = sorted({d[k] for d, k in ref})
    novo, out, vistas = {i: n for n, i in enumerate(fica)}, bytearray(), []
    for i in fica:
        v = dict(j["bufferViews"][i])
        out += b"\0" * (-len(out) % 4)
        o = v.get("byteOffset", 0)
        v["byteOffset"] = len(out)
        out += blob[o:o + v["byteLength"]]
        vistas.append(v)
    for d, k in ref:
        d[k] = novo[d[k]]
    j["bufferViews"] = vistas
    return j, bytes(out)


def arquivo(pasta, quem, versao, ext=".glb"):
    n = NOMES[quem] + ("" if versao == "cheia" else "_leve") + ext
    p = pathlib.Path(pasta)
    return p / NOMES[quem] / n


def aplicar(trab, quens, de=AQUI, em=AQUI):
    if trab is None:                                          # sem TRAB, calcula na hora (uns segundos por pessoa)
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            resolver(d, quens)
            return aplicar(d, quens, de, em)
    m = N.Modelo()
    for q in quens:
        for v in VERSOES:
            j, blob = _sem_acoes(*N.ler_glb(arquivo(de, q, v)))
            pele = j["skins"][0]
            ibm = N.vetor(j, blob, pele["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
            erro = max(np.abs(N.G2B @ np.linalg.inv(ibm[k]) - m.rest[j["nodes"][i]["name"]])[:3, 3].max() for k, i in enumerate(pele["joints"]))
            assert len(pele["joints"]) == len(m.ossos) and erro < 1e-5, f"{q} {v}: não é o esqueleto do lacaio (desvio {erro * 1000:.2f} mm)"
            b = N.Balde(j, blob)
            for nome in QUADROS[q]:
                b.acao(nome, N.canais_da_acao(m, ler(trab, q, nome)))
            sai = arquivo(em, q, v)
            N.gravar_glb(sai, j, b.blob)
            print(f"  {sai.name}: {sai.stat().st_size / 1024:.0f} KB, ações {[a['name'] for a in j['animations']]}")


def fbx(quens, em=AQUI):
    """O .fbx de cada .glb com ações. Reutiliza o material do Modelador (`montagem._ligar_fbx`)."""
    import io
    import tempfile
    import bpy
    from PIL import Image
    import humano as H
    import materiais as MT
    import montagem as MO
    for q in quens:
        for v in VERSOES:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.context.scene.render.fps = FPS
            arq = arquivo(em, q, v)
            bpy.ops.import_scene.gltf(filepath=str(arq))
            arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
            for b in arm.pose.bones:
                b.custom_shape = None
            for o in list(bpy.data.objects):
                if o.type == "MESH" and not any(m.type == "ARMATURE" for m in o.modifiers):
                    bpy.data.objects.remove(o, do_unlink=True)
            ad = arm.animation_data
            for t in list(ad.nla_tracks):
                ad.nla_tracks.remove(t)
            ad.action = None
            for a in bpy.data.actions:
                a.use_fake_user = True
            for b in arm.pose.bones:
                b.matrix_basis.identity()
            mat = next(o for o in bpy.data.objects if o.type == "MESH").data.materials[0]
            uma = mat.use_backface_culling
            j, blob = N.ler_glb(arq)
            with tempfile.TemporaryDirectory() as d:
                d = pathlib.Path(d)
                im = {k: x for k, (_, x) in MO.VR.imagens(j, blob).items()}
                for n, k in (("cor.jpg", "cor"), ("normal.jpg", "normal"), ("emissao.png", "emissao")):
                    (d / f"mosteiro_{n}").write_bytes(im[k])
                _, rug, met = np.moveaxis(np.asarray(Image.open(io.BytesIO(im["orm"])).convert("RGB")), -1, 0)
                Image.fromarray(rug).save(d / "mosteiro_fbx_rugosidade.jpg", quality=88)
                Image.fromarray(np.stack([met, met, met, 255 - rug], -1)).save(d / "mosteiro_fbx_metal.png", optimize=True)
                for i in list(bpy.data.images):
                    bpy.data.images.remove(i)
                MO._ligar_fbx(mat, d, MT.FORCA_LUZ)
                mat.use_backface_culling = uma
                sai = arquivo(em, q, v, ".fbx")
                H.exportar_fbx(d / sai.name, animacoes=True)
                sai.write_bytes((d / sai.name).read_bytes())
            N.A._limpo(sai)


# ==========================================================================
# 6. Medidas, em todos os quadros
# ==========================================================================
def _dif(Ma, a, Mb, b, m):
    """Maior diferença (mm, graus) entre dois quadros, osso a osso."""
    d = max(np.linalg.norm(apl(Ma[n][a:a + 1], m.cab[n]) - apl(Mb[n][b:b + 1], m.cab[n])) for n in m.ossos) * 1000
    g = max(np.degrees(np.arccos(np.clip((np.trace(Ma[n][a, :3, :3].T @ Mb[n][b, :3, :3]) - 1) / 2, -1, 1))) for n in m.ossos)
    return d, g


def _amostras(X, passo=9.0):
    """Pontos fixos sobre cada triângulo (no máximo a `passo` mm): (índice do triângulo, pesos). Valem para todos os quadros."""
    lado = np.linalg.norm(X - np.roll(X, 1, 1), axis=-1).max(1)
    n = np.clip(np.ceil(lado / passo).astype(int), 1, 64)
    it, w = [], []
    for k in np.unique(n):
        f = np.nonzero(n == k)[0]
        i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1))
        q = np.stack([i[i + j <= k], j[i + j <= k]], 1) / k
        it.append(np.repeat(f, len(q)))
        w.append(np.tile(np.c_[1 - q.sum(1), q], (len(f), 1)))
    return np.concatenate(it), np.concatenate(w)


def _par(RE, X, Y, sx, sy):
    """`regua.par`, mas só com os triângulos perto do ponto mais apertado: a mesma folga, muito mais depressa."""
    from scipy.spatial import cKDTree
    lo, hi = np.maximum(X.min((0, 1)), Y.min((0, 1))) - 45, np.minimum(X.max((0, 1)), Y.max((0, 1))) + 45
    pts = []
    for V, (i, w) in ((X, sx), (Y, sy)):
        k = ((V.min(1) <= hi) & (V.max(1) >= lo)).all(1)
        if not k.any():
            return 45.0, 0, 0.0, np.zeros(3)
        k = k[i]
        pts.append((i[k], np.einsum("pk,pkj->pj", w[k], V[i[k]])))
    d = cKDTree(pts[1][1]).query(pts[0][1], distance_upper_bound=60)[0]
    if not np.isfinite(d).any():
        return 45.0, 0, 0.0, np.zeros(3)
    lim = d.min() + 11
    e = cKDTree(pts[0][1]).query(pts[1][1], distance_upper_bound=60)[0]
    return RE.par(X[np.unique(pts[0][0][d <= lim])], Y[np.unique(pts[1][0][e <= lim])])


def medir(trab, quens, versoes=VERSOES, pares=True, acoes=("idle-loop", "talk"), passo=1):
    import montagem as MO
    import regua as RE
    m = N.Modelo()
    out = {}
    for q in quens:
        I = ler(trab, q, "idle-loop")
        for nome in QUADROS[q]:
            M = ler(trab, q, nome)
            T = len(M["sec_arma"])
            e = [_dif(M, 0, I, 0, m), _dif(M, T - 1, I, 0, m)]
            vel = [max(np.linalg.norm(apl(M[n][k:k + 1], m.cab[n]) - apl(M[n][k - 1:k], m.cab[n])) * 1000 for n in m.ossos) for k in (1, T - 1)]
            sola = {l: np.vstack([m.pts(l + "Foot"), m.pts(l + "ToeBase")]) for l in LADOS}
            pes = max(np.linalg.norm(apl(M[P_ + l + "Foot"], sola[l]) - apl(M[P_ + l + "Foot"][:1], sola[l]), axis=-1).max() for l in LADOS) * 1000
            pega = {}
            for l in LADOS:                                   # a palma em relação ao objeto: presa = não muda
                X = np.linalg.inv(M["sec_arma"]) @ M[P_ + l + "Hand"]
                d = np.linalg.norm(apl(X, np.array(A.PO.PALMA[l]))[:, 0] - apl(X[:1], np.array(A.PO.PALMA[l]))[:, 0], axis=-1) * 1000
                pega[l] = f"{d.max():.2f}" if d.max() < 5 else f"larga nos quadros {np.nonzero(d > .5)[0][0] + 1}-{np.nonzero(d > .5)[0][-1] + 1}"
            jerk = {l: np.abs(np.diff(apl(M[P_ + l + "ForeArm"], m.cab[P_ + l + "ForeArm"])[:, 0], 2, axis=0)).max() * 1000 for l in LADOS}
            print(f"== {q} {nome}: {T} quadros; começo e fim contra o parado {e[0][0]:.3f} mm {e[0][1]:.3f}° / {e[1][0]:.3f} mm {e[1][1]:.3f}°; primeiro passo {vel[0]:.2f} mm, último {vel[1]:.2f} mm; pés andam {pes:.3f} mm; palma no objeto {pega}; tranco do cotovelo {jerk['Left']:.1f} / {jerk['Right']:.1f} mm")
    if not pares:
        return
    for q in quens:
        for v in versoes:
            b = MO.Base(v)
            c, fat, _ = MO.montar(q, b)
            g = RE.grupos(b, c, fat)
            parados = {("bico", "capuz"), ("remendo", "escada")}                     # nascem um do outro
            lista = [p for p in RE.PARES[q] if p[:2] not in parados and not (p[0] in ("pao", "rolo", "novelo"))] + ([("mao E", "capa", 8), ("mao E", "linho", 8), ("mao E", "pontas", 4), ("pontas", "capa", 0), ("bico", "linho", 0)] if q == "telo" else []) + [("umero E", "capa", 8), ("umero D", "capa", 8)] + ([(m_ + " E", o, 6) for m_ in ("mao", "antebraco") for o in ("pao", "rolo", "novelo")]
                                                                                  + [("antebraco E", "tabuleiro", 6), ("antebraco D", "tabuleiro", 6), ("mao E", "capa", 8), ("mao E", "linho", 8), ("mao E", "correia", 6)] if q == "aldara" else [])
            dono = np.array(b.ossos)[np.take_along_axis(c["J"], c["W"].argmax(-1)[..., None], -1)[..., 0]][:, 0]
            for l, k in RE.BRACO.items():
                g[f"umero {k}"] = np.nonzero(dono == P_ + l + "Arm")[0]
            am = {n: _amostras(c["co"][i] * 1000) for n, i in g.items() if len(i)}
            for nome in acoes:
                M = ler(trab, q, nome)
                T = len(M["sec_arma"])
                res = {}
                chao = []
                for t in range(0, T, passo):
                    X = RE.posar(b, c, {k: x[t:t + 1] for k, x in M.items()})
                    chao.append((X[..., 2].min(), t + 1))
                    for x, y, pede in lista:
                        if len(g.get(x, ())) and len(g.get(y, ())):
                            res.setdefault((x, y, pede), []).append((t + 1,) + _par(RE, X[g[x]], X[g[y]], am[x], am[y]))
                print(f"-- {q} {v} {nome}: ponto mais baixo {min(chao)[0]:+.2f} a {max(chao)[0]:+.2f} mm")
                for (x, y, pede), r in res.items():
                    k = min(r, key=lambda u: (u[1] - 1e3 * u[3]) if u[2] == 0 else -1e4 - u[3])
                    n = sum(u[2] > 0 for u in r)
                    print(f"   {x} x {y} (>= {pede}): menor {min(u[1] for u in r):.1f} no {min(r, key=lambda u: u[1])[0]}" + (f"; cruza em {n} de {len(r)} quadros, entra até {max(u[3] for u in r):.1f} no {max(r, key=lambda u: u[3])[0]} em {max(r, key=lambda u: u[3])[4].round().astype(int).tolist()}" if n else ""), flush=True)


# ==========================================================================
# 7. Prévias
# ==========================================================================
def imagens(quens, em=AQUI):
    for q in quens:
        subprocess.run(["node", str(AQUI / "animacoes" / "previa.js"), "tudo", str(arquivo(em, q, "leve")), str(arquivo(em, q, "cheia")), str(AQUI / "animacoes"), NOMES[q]], check=True, env=os.environ)


def principal(a):
    if not a:
        raise SystemExit(__doc__)
    op = dict(x.split("=", 1) for x in a[1:] if "=" in x)
    a = [a[0]] + [x for x in a[1:] if "=" not in x]
    quens = [q for q in NOMES if q in a or NOMES[q] in a] or list(ACOES)
    de, em = op.get("de", AQUI), op.get("em", AQUI)
    if a[0] == "resolver":
        resolver(a[1], quens)
    elif a[0] == "aplicar":
        aplicar(next((x for x in a[1:] if x not in NOMES and x not in NOMES.values()), None), quens, de, em)
    elif a[0] == "fbx":
        fbx(quens, em)
    elif a[0] == "medir":
        medir(a[1], quens, [v for v in VERSOES if v in a] or VERSOES, "rapido" not in a, [x for x in ("idle-loop", "talk") if x in a] or ("idle-loop", "talk"), int(op.get("passo", 1)))
    elif a[0] == "imagens":
        imagens(quens, em)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    principal(sys.argv[1:])
