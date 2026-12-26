"""Animações da Elvira (setor Animador): sete ações a 30 fps, iguais nas duas versões. Código comum em ../camponeses/comum/animacao.py.

    python3 personagens/elvira-moreiras/animacao.py base TRAB                  # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py bracos TRAB [ação ...]                                     # ombro, cotovelo e punho dentro do alcance humano
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py saltos TRAB [ação ...]                                     # quanto cada junta, a vassoura, a rodilha e a saia andam por quadro
    ... animacao.py contorno TRAB [ação ...]                                   # quanto muda o contorno a 42 graus, na leve
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final: de lado e a 42 graus (_alto)
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão

A vassoura é a "arma" da biblioteca comum: +Z da ponta do cabo para o molho, e as pegas (`pegaR`, `pegaL`) em mm a partir da ponta. Parada, as duas mãos têm o polegar para a ponta: `viraR` e `viraL` a 1.
"""
import math
import os
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parents[1] / "estudio"), str(AQUI.parent / "camponeses")]
import numpy as np  # noqa: E402

import modelo as X  # noqa: E402
import pecas as PE  # noqa: E402
import pose as PZ  # noqa: E402
import props as PR  # noqa: E402
from comum import animacao as A, articulado as AR, pouso  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, tr, vez  # noqa: E402

PROVADAS = ("parada", "passo", "corrida", "arma", "golpe", "remata", "dano", "alerta", "ajoelhada", "deitada")


def pega(s):
    """Ponto do eixo do cabo a s mm da ponta, no referencial da vassoura (m)."""
    s = np.atleast_1d(s).astype(float)
    return np.c_[np.zeros(len(s)), [PR.eixo(x) / 1000 for x in s], (s - 470) / 1000]


def base_extra(c):
    """A vassoura na T-pose, no referencial de quem a fez, onde a rodilha assenta e as poses provadas pelo Modelador."""
    d = {"arma0": np.array(c.arma0), "rodilha0": np.array(c.base_rodilha)}
    for k in PROVADAS:
        ps, _ = PZ.POSES[k](c)
        d |= {f"P_{k}|{o}": ps.delta(o) for o in ps.n}
    return d




def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return np.array([float(x) for n in A.Corpo.NOMES for x in d[n]] + [float(x) for x in polegar])


PUNHO = dedos(PZ.PUNHO, (-20, 40, 50))
SOLTA = dedos(PZ.SOLTA, (6, -8, 0))
CHAPA = dedos(PZ.CHAPA, (0, -4, 0))
ABERTA = dedos({"Index": (8, 16, 8), "Middle": (10, 18, 10), "Ring": (14, 22, 12), "Pinky": (18, 26, 14)}, (0, -10, 6))
MOLE = dedos({"Index": (10, 18, 10), "Middle": (13, 20, 11), "Ring": (15, 22, 12), "Pinky": (16, 24, 13)}, (2, -4, 6))
PALMA0, D0 = np.array(PZ.PARADA[0]) / 1000, A.nrm(np.array(PZ.PARADA[1], float))
S_D, S_E = 470., 190.
PARADO = dict(quadril=(0, .012, -.006), peL=(.120, -.030), peR=(-.120, -.010), girL=10, girR=14, pesc=(0, 0, -2), cabeca=(0, 0, -3), pegaR=S_D, pegaL=S_E, viraR=1, viraL=1, segue=0, rodR=(0, 0, 0), rodP=(0, 0, 0))
VEL = {"walk-loop": 1.11, "run-loop": 2.27}
SAIA = ["saia"]
PERNAS = ["meia_E", "meia_D", "sapato_E", "sapato_D"]
LIVRE = {}
RASCUNHO = "SEM_PANO" in os.environ
LA = dict(ar=.945, k=dict(atrito=15., amassa=30., toca=120000., chao=220000., piso=.010, escala_armado=.8))      # lã em pregas fundas, com o avental de linho por cima


# ==========================================================================
# Vassoura
# ==========================================================================
def curto(a, b):
    """Giro mais curto de a para b (3, 3)."""
    a, b = A.nrm(np.asarray(a, float)), A.nrm(np.asarray(b, float))
    v = np.cross(a, b)
    n = np.linalg.norm(v)
    return np.eye(3) if n < 1e-9 else A.eixo_ang((v / n)[None], np.array([math.degrees(math.atan2(n, a @ b))]))[0]


def no_mundo(palma, d, face=None, s=S_D):
    """(quaternion, origem) da vassoura com o ponto `s` mm em `palma` (m) e o molho para `d`. `face`: direção do lado chato do leque; sem ela, ou com um número (graus em volta do cabo),
    a vassoura vem da parada pelo giro mais curto."""
    d = A.nrm(np.asarray(d, float))
    if face is None or np.ndim(face) == 0:
        R0 = np.array(PR.matriz(*PZ.PARADA))[:3, :3]
        R = A.eixo_ang(d[None], np.array([float(face or 0)]))[0] @ curto(R0[:, 2], d) @ R0
    else:
        x = A.nrm(np.asarray(face, float) - d * (np.asarray(face, float) @ d))
        R = np.stack([x, np.cross(d, x), d], -1)
    return quat(R[None])[0], np.asarray(palma, float) - R @ pega(s)[0]


def vassoura(C, *ks, s=S_D):
    """(quadro, ponto do cabo a `s` mm da ponta (m), direção do molho, face). None = parada. O caminho é o desse ponto, não o da ponta."""
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    R0, qs, ps, ant = A.de_quat(pq), [], [], pq
    for k in ks:
        q = pq if k[1] is None else no_mundo(k[1], k[2], *k[3:4], s=s)[0]
        if len(k) > 3 and np.ndim(k[3]):                                         # o leque é igual dos dois lados: fica o que roda menos
            q = max(q, no_mundo(k[1], k[2], -np.array(k[3], float), s=s)[0], key=lambda x: abs(x @ ant))  # noqa: B023
        ant = q = -q if q @ ant < 0 else q
        qs.append((k[0], q)), ps.append((k[0], R0 @ pega(s)[0] + pp if k[1] is None else np.array(k[1], float)))
    C.chaves("arma_q", *qs), C.chaves("arma_p", *ps)
    C["arma_q"] = A.nrm(C["arma_q"])
    C["arma_p"] = C["arma_p"] - vez(A.de_quat(C["arma_q"]), np.broadcast_to(pega(s)[0], (C.T, 3)))


# ==========================================================================
# Braços: cada mão passa por fases (pega de um lado do cabo, do outro, ou solta), e entre fases quem se interpola são as juntas
# ==========================================================================
JUNTAS = ("dobra", "prona", "flete", "desvia")


class Cena(A.Cena):
    """`C.fases[lado]` = [dict(vira=0 ou 1, s=(T,) mm, op={...}) ou dict(solta=[(quadro, chave)], mao=[(quadro, dedos)])]; `C.passa[lado]` = [(de, até)], a passagem
    entre fases vizinhas. Numa passagem de pega para pega os dedos abrem e o antebraço roda por dentro do alcance dele: nada vai por um caminho da mão."""

    def __init__(self, ficha, trab):
        super().__init__(ficha, trab)
        self.prov = {t: {k.split("|")[1]: v[None] for k, v in self.base.items() if k.startswith(f"P_{t}|")} for t in PROVADAS}

    def junta(self, tag, l):
        """(8,) o braço de uma pose provada pelo Modelador."""
        return junta_de(self, self.prov[tag], l, 1)

    def _pega(self, l, C, f):
        D = Canais(C.T, {})
        D.update(C)
        D["vira" + l[0]], D["livre" + l[0]] = np.full((C.T, 1), float(f.get("vira", 1))), np.zeros((C.T, 1))
        if "s" in f:
            D["pega" + l[0]] = np.broadcast_to(np.asarray(f["s"], float).reshape(-1, 1), (C.T, 1))
        return D

    def bracos(self, C, ciclo=False, sai=0, **kw):
        kw = {k: v for k, v in kw.items() if k not in ("ref", "solta", "firme")}
        T, q, n, out = C.T, np.arange(1, C.T + 1), np.arange(C.T), {}
        volta = not ciclo and sai >= 0
        for volta_ in range(3):
            M, Ma, _ = self.corpo(C)
            falta = {l: np.zeros(T) for l in A.LADOS}
            for l in A.LADOS:
                k, fs = l[0], getattr(C, "fases", {}).get(l) or [dict(vira=1)]
                pas = getattr(C, "passa", {}).get(l, [])
                Xs = []
                for i, f in enumerate(fs):
                    solta = [j for j in (i - 1, i + 1) if 0 <= j < len(fs) and "solta" in fs[j]]    # a mão que larga só segue o cabo até o largar; a que agarra, só desde que lhe toca
                    a = 0 if i == 0 else int(math.floor(pas[i - 1][0])) - 1 if i - 1 not in solta else int(math.floor(pas[i - 1][1])) - 1
                    b = T if i == len(fs) - 1 else int(math.ceil(pas[i][1])) if i + 1 not in solta else int(math.ceil(pas[i][0]))
                    z = slice(a, b)
                    if "solta" in f:
                        Xs.append(self._solta(M, C, l, f))
                        continue
                    G = self.K.pega_de(l, M, Ma, self._pega(l, C, f), self.ref[l])
                    D = {j: (v[z] if isinstance(v, np.ndarray) else v) for j, v in self.K.dados_braco(l, M, G).items()}
                    Mz = {o: x[z] for o, x in M.items()}
                    ref = np.asarray(f.get("ref", self.ref[l]), float)
                    op = self.op(l, **{**kw, **f.get("op", {})})
                    op["largo"] = bool(f.get("largo", False))
                    I = getattr(self, "p_braco", {}).get(l)
                    p = self.K.resolver_braco(D, Mz, ref, op, I[0] if i == 0 and not ciclo else None, I[0] if i == len(fs) - 1 and volta else None, ciclo=ciclo, liso=f.get("liso", kw.get("liso", 2.)), semente=f.get("_p"))
                    if ciclo and f.get("firme"):
                        p = np.tile(np.median(p, 0), (len(p), 1))
                    f["_p"] = p
                    if i == len(fs) - 1 and volta and sai > 0:
                        w = suave(T - 1 - sai, T - 1, n[z])[:, None]
                        p = p * (1 - w) + w * I[(n[z] - (T - 1)) % (len(I) - 1)]
                    Mt = {o: x.copy() for o, x in Mz.items()}
                    r = self.K.por_braco(l, Mt, D, p)
                    x = np.stack([junta_de(self, Mt, l, t + 1) for t in range(b - a)])
                    v = np.stack([np.interp(p[:, 1], self.PSI, self.tab[l][:, j]) for j in range(15)], -1)
                    x[:, :4] *= np.cumprod(np.r_[1, np.where((x[1:, :4] * x[:-1, :4]).sum(1) < 0, -1, 1)])[:, None]
                    V_, s_ = (np.concatenate([np.repeat(y[:1], a, 0), y, np.repeat(y[-1:], T - b, 0)]) for y in (v, r["sobra"]))
                    lim = np.r_[np.full(4, .07), np.full(4, .22)]
                    freia = lambda m: 2.2 * (1 - np.exp(-np.arange(1, m + 1) / 2.2))[:, None]  # noqa: E731    fora da fase, o braço segue o embalo e para
                    X_ = np.concatenate([(x[0] + np.clip(x[0] - x[1], -lim, lim) * freia(a))[::-1], x, x[-1] + np.clip(x[-1] - x[-2], -lim, lim) * freia(T - b)])
                    X_[:, :4] = A.nrm(X_[:, :4])
                    on = np.ones(T)                                              # em que quadros a mão está mesmo no cabo
                    on = on * (1 if i == 0 else suave(*pas[i - 1], q) > .5) * (1 if i == len(fs) - 1 else suave(*pas[i], q) <= .5)
                    falta[l] = np.maximum(falta[l], np.maximum(7. - s_, 0) * on)
                    Xs.append((X_, V_, True))
                x, v, cabo = Xs[0]
                for i, (a, b) in enumerate(pas):
                    x2, v2, cabo2 = Xs[i + 1]
                    w = suave(a, b, q)
                    x = mistura(x, x2, w)
                    v = v * (1 - w[:, None]) + v2 * w[:, None]
                    if cabo and cabo2:                                           # de pega para pega: a mão abre a meio
                        h = np.sin(np.pi * np.clip((q - a) / (b - a), 0, 1))[:, None] ** .7
                        v = v * (1 - .9 * h) + ABERTA * .9 * h
                    cabo = cabo2
                if ciclo:
                    x[-1], v[-1] = x[0], v[0]
                out[l] = (x, v)
            e = max(f.max() for f in falta.values())
            if e < 1 or volta_ == 2 or not hasattr(self, "p_braco") and not ciclo:
                break
            self._estica(C, M, falta, ciclo, sai)
        if ciclo and not hasattr(self, "p_braco"):
            self.p_braco, self.x_idle = {l: C.fases[l][0]["_p"] for l in A.LADOS}, out
        if not ciclo:                                                            # as pontas são as do idle-loop, em todas as juntas
            for l, (x, v) in out.items():
                (xi, vi), m = self.x_idle[l], len(self.x_idle[l][0]) - 1
                w = (n == 0) * 1.
                x, v = mistura(x, xi[n % m], w), v * (1 - w[:, None]) + vi[n % m] * w[:, None]
                if sai >= 0:
                    w = (n == T - 1) * 1.
                    j = (n - (T - 1)) % m
                    x, v = mistura(x, xi[j], w), v * (1 - w[:, None]) + vi[j] * w[:, None]
                out[l] = (x, v)
        return out

    def _solta(self, M, C, l, f):
        v, ant = [], self.x_idle[l][0][0] if hasattr(self, "x_idle") else self.junta("parada", l)
        for q, al in f["solta"]:
            x = chave(self, M, l, q, al, ant)
            ant = np.r_[x[:4] * (-1 if v and v[-1][:4] @ x[:4] < 0 else 1), x[4:]]
            v.append(ant)
        if C.ciclos:
            from scipy.interpolate import CubicSpline
            v[-1] = v[0]
            x = CubicSpline([k[0] for k in f["solta"]], np.array(v), bc_type="periodic")(np.arange(1, C.T + 1))
        else:
            x = np.stack([C.curva(*[(k[0], u[j]) for k, u in zip(f["solta"], v)]) for j in range(8)], -1)
        ks = f.get("mao", [(1, SOLTA)])
        d = np.stack([C.curva(*[(k[0], k[1][j]) for k in ks]) for j in range(15)], -1)
        return np.c_[A.nrm(x[:, :4]), x[:, 4:]], d, False

    def _estica(self, C, M, falta, ciclo, sai, teto=16.):
        """Onde o braço ficou no limite, o ombro vai atrás da mão."""
        T, c = C.T, self.m.cab
        w = np.ones(T) if ciclo else suave(0, 4, np.arange(T)) * (1 - suave(T - 1 - max(sai, 1), T - 1, np.arange(T)) if sai >= 0 else 1)
        Ma = self.K.arma(M, C)
        for l, f in falta.items():
            f = A.envelope(f, 2, 1.2, ciclo) * w * 1.15
            if f.max() < 1:
                continue
            o = A.apl(M[P + l + "Shoulder"], c[P + l + "Shoulder"])[:, 0]
            S_, R2 = A.apl(M[P + l + "Shoulder"], c[P + l + "Arm"])[:, 0], M[P + "Spine2"][:, :3, :3]
            alvo = vez(Ma[:, :3, :3], pega(C["pega" + l[0]][:, 0])) + Ma[:, :3, 3]
            e = np.cross(vez(tr(R2), S_ - o), vez(tr(R2), A.nrm(alvo - S_)))
            v = C["est" + l[0]] + A.nrm(e) * np.degrees(f / 1000 / np.maximum(np.linalg.norm(e, axis=1), .05))[:, None]
            C["est" + l[0]] = v * np.minimum(1, teto / np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6))

    def alcancar(self, C, b, *a, **k):
        return b

    def montar(self, C, b):
        M, Ma, rel = self.corpo(C)
        for l in A.LADOS:
            x, v = b[l]
            r = AR._pose(self, M, l, M[P + "Spine2"], A.de_quat(x[:, :4]), [x[:, j] * 60 for j in range(4, 8)])
            for o in ("Arm", "ForeArm", "Hand"):
                M[P + l + o] = r[o]
            rel[l]["palma"] = np.linalg.norm(r["G"] - (vez(Ma[:, :3, :3], pega(C["pega" + l[0]][:, 0])) + Ma[:, :3, 3]), axis=1) * 1000
            self.K.dedos(l, M, v)
        if hasattr(self.f, "montado"):
            self.f.montado(self, M, C)
        return M, rel

    def idle(self):
        if not hasattr(self, "M_idle"):
            C = self.f.acoes["idle-loop"](self)
            for k in C:
                C[k][-1] = C[k][0]
            C.fases = {l: [dict(vira=1)] for l in A.LADOS}
            self.C["idle-loop"], self.b_idle = C, None
            b = self.bracos(C, ciclo=True, solto=np.array([12., 6, 14]))
            M, rel = self.montar(C, b)
            self.p_idle = self.panos(M, True, self.f.brisa(C.T))
            self.M_idle, self.r_idle = M, rel
        return self.M_idle, self.r_idle


def junta_de(c, M, l, q):
    """(8,): quaternion do úmero no peito e cotovelo, antebraço e punho (graus / 60) do braço no quadro q."""
    Ru, an = AR._da_pele(c, M, l, q)
    return np.r_[quat(Ru[None])[0], an / 60]


def mistura(x, y, w):
    """De um braço (T, 8) a outro, junta a junta. O ombro sai um nada antes da mão."""
    s = np.sign((x[:, :4] * y[:, :4]).sum(1))[:, None]
    s[s == 0] = 1
    R = quat(A.slerp(A.de_quat(x[:, :4]), A.de_quat(y[:, :4] * s), w))
    return np.c_[R, x[:, 4:] * (1 - w[:, None]) + y[:, 4:] * w[:, None]]


def braco_fk(l, frente, fora, roda, dobra, prona=0., flete=0., desvia=0.):
    """(T, 8) de ângulos no referencial do peito: `frente` e `fora` graus do úmero a partir do pendurado."""
    s = A.LADOS[l]
    a = np.broadcast_arrays(*[np.atleast_1d(np.asarray(v, float)) for v in (frente, fora, roda, dobra, prona, flete, desvia)])
    f, o = np.radians(a[0]), np.radians(a[1])
    U = np.stack([s * np.sin(o), -np.sin(f) * np.cos(o), -np.cos(f) * np.cos(o)], -1)
    return np.c_[quat(AR.umero(U, a[2], s)), np.stack(a[3:], -1) / 60]


def chave(c, M, l, q, al, ant):
    """Uma pose-chave da mão solta: nome de pose provada, (frente, fora, roda, dobra, prona, flete, desvia) no peito, ou alvo de `articulado`. None = a anterior."""
    if al is None:
        return ant
    if isinstance(al, str):
        return c.junta(al, l)
    if isinstance(al, np.ndarray):
        return al
    if isinstance(al, tuple):
        return braco_fk(l, *al)[0]
    al = dict(al)
    al.setdefault("vira", 2.2)
    if al.pop("segue", "U" not in al):
        al |= {k: v for k, v in AR._partida(l, A.de_quat(ant[:4]), ant[4:] * 60).items() if k not in al}
    al.setdefault("cot", .02), al.setdefault("pulso", .02)
    Ru, an = AR._resolve(c, M, l, q, al)
    return np.r_[quat(Ru[None])[0], an / 60]


# ==========================================================================
# Rodilha, passos, remate
# ==========================================================================
def montado(c, M, C):
    """A rodilha vai com a cabeça e chega um nada atrasada; `rodP` (m) e `rodR` (graus) somam-se: o salto do alert, a queda."""
    o, H = "sec_rodilha", M[P + "Head"]
    if hasattr(C, "depois"):
        C.depois(c, M, C)
    T = C.T
    i = np.maximum(np.arange(T) - 1, 0) if not C.ciclos else (np.arange(T) - 1) % (T - 1)
    L = tr(H[:, :3, :3]) @ A.slerp(H[:, :3, :3], H[i][:, :3, :3], np.full(T, .35))
    r = np.degrees(np.arccos(np.clip((np.trace(L, axis1=1, axis2=2) - 1) / 2, -1, 1)))
    L = A.slerp(np.broadcast_to(np.eye(3), L.shape), L, np.minimum(1, 2.0 / np.maximum(r, 1e-6)))       # nunca mais de 2 graus: assenta no lenço
    L = L @ A.rot(C["rodR"])
    b = c.m.cab[o]
    M[o] = H @ A.afim(L, b - vez(L, b) + C["rodP"])
    if hasattr(C, "rodilha"):                                                    # queda: sai da cabeça
        M[o] = C.rodilha(c, M)


def chega(c, C, ate=.996):
    """O pé no chão manda: onde falta perna, a bacia desce."""
    for _ in range(5):
        r = c.corpo(C)[2]
        f = np.maximum(r["Left"]["perna"], r["Right"]["perna"]) - ate
        if f.max() < 1e-4:
            break
        C["quadril"][:, 2] -= A.envelope(np.maximum(f, 0) * 1.0, 1, 1.0, bool(C.ciclos))
    print("   perna: falta %.1f / %.1f; joelhos até %.0f / %.0f; bacia %.0f a %.0f" % (r["Left"]["falta_pe"].max(), r["Right"]["falta_pe"].max(), r["Left"]["joelho"].max(), r["Right"]["joelho"].max(), C["quadril"][:, 2].min() * 1000, C["quadril"][:, 2].max() * 1000))


def soltas(C):
    """Em que quadros cada mão não está no cabo."""
    q, r = np.arange(1, C.T + 1), {}
    for l in A.LADOS:
        x, pas = np.zeros(C.T), getattr(C, "passa", {}).get(l, [])
        fs = getattr(C, "fases", {}).get(l, [{}])
        for i, f in enumerate(fs):
            a, b = 0 if i == 0 else pas[i - 1][0], C.T + 1 if i == len(fs) - 1 else pas[i][1]
            if "solta" in f:
                x[(q > a) & (q < b)] = 1
        for a, b in pas:
            x[(q > a) & (q < b)] = 1
        r[l] = x
    return r


def fim(c, C, nome, saia=None, pernas=True, acerta=True, **kw):
    """Remata uma ação que não é ciclo: corpo, braços, saia."""
    if pernas:
        chega(c, C)
    LIVRE[nome] = soltas(C)
    k = dict(entra=3, sai=4, sai_panos=6, entra_panos=2, humano=4, liso=10, solto=np.array([140., 34, 140]), dobra=50, lat=(-60, 95)) | kw
    M, rel = c.acao(C, saia=LA | (saia or {}), **k)
    if acerta:
        n = np.arange(C.T)
        w = suave(0, 3, n) * (1 - suave(C.T - 1 - k["sai_panos"], C.T - 1, n))
        sem_bico(c, M, peso=w)
        avental_por_cima(c, M, peso=w)
    return M, rel


def fim_ciclo(c, C, nome, vento, saia=None, **kw):
    LIVRE[nome] = soltas(C)
    M, rel = c.ciclo(C, vento=np.tile([0, vento, 0.], (C.T, 1)), saia=LA | (saia or {}), **(dict(humano=4, dobra=50, lat=(-40, 95), solto=np.array([110., 14, 80])) | kw))
    sem_bico(c, M, ciclo=True)
    avental_por_cima(c, M, ciclo=True)
    return M, rel


# ==========================================================================
# Saia e avental: depois da simulação
# ==========================================================================
FRENTE = ("sec_saia_FE", "sec_saia_FD", "sec_saia_F", "sec_saia_FF")


def _perfil(c):
    """Da malha cheia, no descanso: para cada folha da frente, a que distância do eixo dela a saia fica, e em que ângulo (graus, da vertical para a frente)."""
    if not hasattr(c, "perfil"):
        c.perfil, m = {}, c.m
        v = m.verts("saia")
        v = v[(m.V[v][:, 1] < -.05)]
        for o, x0 in (("FE", .1), ("FD", -.1), ("F", 0.)):
            p = m.cab["sec_saia_" + o]
            X_ = m.V[v][np.abs(m.V[v][:, 0] - x0) < .07] - p
            r, a = np.hypot(X_[:, 1], X_[:, 2]), np.degrees(np.arctan2(-X_[:, 1], -X_[:, 2]))
            k = (r > .10) & (a < 60)
            g = np.linspace(.12, .80, 18)
            c.perfil[o] = (g, np.interp(g, *_medias(r[k], a[k])))
    return c.perfil


def _medias(r, a, n=9):
    i = np.array_split(np.argsort(r), n)
    return np.array([r[k].mean() for k in i]), np.array([np.median(a[k]) for k in i])


def sem_bico(c, M, ciclo=False, peso=None, folga=.022, solta=3., resto=.22):
    """A frente da saia nunca abre sozinha: cada folha vai no máximo até onde a coxa e a canela a levam, mais `solta` graus; do que o embalo lhe dava a mais fica `resto`."""
    if RASCUNHO:
        return
    m, H, T = c.m, M[P + "Hips"], len(M[P + "Hips"])
    w_ = np.ones(T) if peso is None else peso
    Hi = np.linalg.inv(H)
    v = m.verts(*PERNAS)
    L = m.pele_lote(M, v)                                                        # (T, n, 3) pernas, e coxas por cápsula: pele escondida não está na malha
    for l in A.LADOS:
        a, b = A.apl(M[P + l + "UpLeg"], m.cab[P + l + "UpLeg"]), A.apl(M[P + l + "Leg"], m.cab[P + l + "Leg"])
        u = np.linspace(.35, 1, 6)[None, :, None]
        e = a * (1 - u) + b * u
        L = np.concatenate([L, e + vez(H[:, :3, :3], np.array([0, -1, 0.]))[:, None] * (.085 * (1 - u) + .060 * u)], 1)
    L = np.einsum("tab,tnb->tna", Hi[:, :3, :3], L) + Hi[:, None, :3, 3]
    tira, fica = {}, {}
    for o, x0 in (("FE", .1), ("FD", -.1), ("F", 0.)):
        s, p = "sec_saia_" + o, m.cab["sec_saia_" + o]
        X_ = L - p
        r, a = np.hypot(X_[..., 1], X_[..., 2]), np.degrees(np.arctan2(-X_[..., 1], -X_[..., 2]))
        ok = (r > .10) & (r < .80) & (np.abs(L[..., 0] - x0) < (.13 if o != "F" else .10)) & (np.abs(a) < 100)
        g, al = c.perfil[o] if hasattr(c, "perfil") else _perfil(c)[o]
        pede = np.where(ok, a + np.degrees(folga / np.maximum(r, .1)) - np.interp(r, g, al), -90).max(1)
        d = vez(tr(H[:, :3, :3]) @ M[s][:, :3, :3], np.array([0, 0, -1.]))
        tem = np.degrees(np.arctan2(-d[:, 1], -d[:, 2]))
        lim = np.maximum(pede, 0) + solta
        if o == "F":                                                             # a do meio não fica para trás das vizinhas: o pano é um só
            lim = np.maximum(lim, np.maximum(fica["FE"], fica["FD"]) - 5)
        tira[o] = np.maximum(tem - lim, 0) * (1 - resto) * w_
        tira[o] = A.gauss(tira[o], 1.0, ciclo)
        fica[o] = tem - tira[o]
        print(f"   sem bico {o}: a folha ia até {tem.max():.0f}@{tem.argmax() + 1} graus, a perna pede até {pede.max():.0f}@{pede.argmax() + 1}, desce até {tira[o].max():.0f}@{tira[o].argmax() + 1}")
    for o in ("FE", "FD", "F"):
        s = "sec_saia_" + o
        q = A.apl(M[s], m.cab[s])[:, 0]
        R = A.afim(A.eixo_ang(H[:, :3, 0], tira[o]), q - vez(A.eixo_ang(H[:, :3, 0], tira[o]), q))
        M[s] = R @ M[s]
        if o == "F":
            M["sec_saia_FF"] = R @ M["sec_saia_FF"]


def _camadas(c):
    """Pontos do avental e da saia (com os pesos deles) nas duas versões, para `avental_por_cima`."""
    if not hasattr(c, "camadas"):
        c.camadas = []
        for m, na, nt in ((c.m, 2, 1), (c.leve, 5, 5)):
            ft = m.tris("saia")
            ft = ft[m.V[ft][:, :, 1].mean(1) < .03]
            Va, Wa, Na = m.densa(m.tris("avental"), na)
            Vt, Wt, _ = m.densa(ft, nt)
            io = [m.ossos.index(o) for o in FRENTE]
            k = np.unique(np.round(Va, 4), axis=0, return_index=True)[1]
            k = k[Wa[k][:, io].sum(1) > .05]
            j = np.unique(np.round(Vt, 4), axis=0, return_index=True)[1]
            j = j[Wt[j][:, io].sum(1) > .10]
            c.camadas.append((m, io, Va[k], Wa[k], Na[k], ft, Vt[j], Wt[j]))
    return c.camadas


def fura_avental(c, M, olha=.030):
    """(T,) quanto a saia passa à frente do avental (mm), no pior ponto, na cheia e na leve."""
    out = []
    for m, io, Va, Wa, Na, ft, _, _ in _camadas(c):
        T = len(M[P + "Hips"])
        A_, S, r = m.pele_lote(M, V=Va, W=Wa), m.pele_lote(M, ft.reshape(-1)), np.zeros(T)
        for t in range(T):
            b, H = _arvore(S[t]), M[P + "Hips"][t][:3, :3]
            for q, n in zip(A_[t].tolist(), _normais(m, M, t, Wa, Na).tolist()):
                h = b.ray_cast(q, n, olha)
                if h[0] is not None:
                    r[t] = max(r[t], h[3])
        out.append(r * 1000)
    return out


def _arvore(S):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons(S.tolist(), np.arange(len(S)).reshape(-1, 3).tolist())


def _normais(m, M, t, W, N):
    R = np.stack([M[o][t][:3, :3] for o in m.ossos])
    return A.nrm(np.einsum("nj,jab,nb->na", W, R, N))


def avental_por_cima(c, M, ciclo=False, peso=None, folga=.003, perna=.007, voltas=16, custo=.06, liso=2.5):
    """O avental e a saia têm pesos um pouco diferentes: quando uma folha da saia abre mais do que a vizinha, a saia fura-o. Aqui as três folhas da frente acertam-se
    entre si (poucos graus e milímetros, liso no tempo) até a saia ficar por baixo do avental, sem a perna furar a saia. Não mexe em pesos nem malha."""
    if RASCUNHO:
        return
    T, J, br = len(M[P + "Hips"]), len(FRENTE), .25
    w_, pr = np.ones(T) if peso is None else np.asarray(peso, float), np.broadcast_to(perna, (T,))
    n, antes = J * 6, [r.max() for r in fura_avental(c, M)]
    base = {o: M[o].copy() for o in FRENTE}
    piv = np.stack([A.apl(base[o], c.m.cab[o])[:, 0] for o in FRENTE], 1)
    x = np.zeros((T, J, 6))                                                      # metros; giro já multiplicado por `br`

    def poe():
        for j, o in enumerate(FRENTE):
            g = np.linalg.norm(x[:, j, 3:], axis=1)
            R = A.eixo_ang(np.where(g[:, None] > 1e-9, x[:, j, 3:] / np.maximum(g, 1e-9)[:, None], [1., 0, 0]), np.degrees(g / br))
            M[o] = A.afim(R, piv[:, j] + x[:, j, :3] - vez(R, piv[:, j])) @ base[o]
    D = np.zeros((T - 1, T - 1)) if ciclo else np.zeros((T - 2, T))
    for t in range(len(D)):
        D[t, [(t - 1) % (T - 1), t, (t + 1) % (T - 1)] if ciclo else [t, t + 1, t + 2]] = 1, -2, 1
    if ciclo:
        D = np.c_[D, np.zeros(T - 1)]
    S = np.eye(T) * custo + liso * D.T @ D + np.diag(np.where(w_ > .01, .3 * (1 - w_), 1e6))
    if ciclo:
        S[0, 0] += 1e4; S[-1, -1] += 1e4; S[0, -1] -= 1e4; S[-1, 0] -= 1e4       # noqa: E702
    R_ = np.kron(S, np.eye(n))
    pernas = []
    for m, *_ in _camadas(c):
        f = m.tris(*PERNAS)
        Y = m.pele_lote(M, f.reshape(-1))
        pernas.append([_arvore(Y[t]) for t in range(T)])

    def linha(m, io, V, W, t, i, nn):                                            # (18,) quanto o ponto i anda em nn por unidade de cada incógnita
        r = np.zeros(n)
        for j, o in enumerate(FRENTE):
            w = W[i, io[j]]
            if w > .001:
                q = M[o][t][:3, :3] @ V[i] + M[o][t][:3, 3] - (piv[t, j] + x[t, j, :3])
                r[j * 6:j * 6 + 3], r[j * 6 + 3:j * 6 + 6] = w * nn, w * np.cross(q, nn) / br
        return r
    for v in range(voltas):
        AtA, Atb = R_.copy(), np.zeros(T * n)
        for (m, io, Va, Wa, Na, ft, Vt, Wt), meia in zip(_camadas(c), pernas):
            A_, F, Q = m.pele_lote(M, V=Va, W=Wa), m.pele_lote(M, ft.reshape(-1)), m.pele_lote(M, V=Vt, W=Wt)
            for t in np.nonzero(w_ > .01)[0]:
                b, L, e = _arvore(F[t]), [], []
                for i, (q, nn) in enumerate(zip(A_[t], _normais(m, M, t, Wa, Na))):
                    h = b.ray_cast((q - nn * folga).tolist(), nn.tolist(), .030 + folga)
                    if h[0] is None:
                        continue
                    tri = F[t][h[2] * 3:h[2] * 3 + 3]
                    k = np.linalg.lstsq(np.r_[tri.T, np.ones((1, 3))], np.r_[np.array(h[0]), 1], rcond=None)[0]
                    Vp, Wp = (k @ m.V[ft[h[2]]])[None], (k @ m.W[ft[h[2]]])[None]
                    r = linha(m, io, Va, Wa, t, i, nn) - linha(m, io, Vp, Wp, t, 0, nn)
                    L.append(r), e.append(h[3] + .0005 + r @ x[t].ravel())
                for V_, W_, X_, fo in ((Vt, Wt, Q[t], pr[t]), (Va, Wa, A_[t], pr[t] + .004)):
                    for i, q in enumerate(X_.tolist()):
                        h = meia[t].find_nearest(q, .040)
                        if h[0] is not None:
                            nn = np.array(h[1])
                            s = (np.array(q) - np.array(h[0])) @ nn
                            if s < fo and abs(s) > .7 * h[3]:
                                r = linha(m, io, V_, W_, t, i, nn)
                                L.append(r), e.append(fo - s + r @ x[t].ravel())
                if L:
                    L, e, k = np.array(L), np.array(e), slice(t * n, t * n + n)
                    f = 60. / max(len(L), 20)
                    AtA[k, k] += f * L.T @ L
                    Atb[k] += f * L.T @ e
        y = np.linalg.solve(AtA, Atb).reshape(T, J, 6)
        x = x + (y - x) * (.8 if v < 6 else .5)
        poe()
    d = fura_avental(c, M)
    print(f"   avental por cima: a saia passava {antes[0]:.0f} / {antes[1]:.0f} mm, passa {d[0].max():.1f}@{d[0].argmax() + 1} / {d[1].max():.1f}@{d[1].argmax() + 1}; as folhas andam até {np.linalg.norm(x[..., :3], axis=-1).max() * 1000:.0f} mm e {np.degrees(np.linalg.norm(x[..., 3:], axis=-1).max() / br):.0f} graus")


def resumo(nome, c, M, rel):
    print(f"[{nome}] {len(M[P + 'Hips'])} quadros; panos {getattr(c, 'rel_panos', {})}")
    for l in A.LADOS:
        r, b = rel[l], A.bracos.medir(c.m, M, l)
        f = lambda v: f"{v.min():.0f}@{int(v.argmin()) + 1}..{v.max():.0f}@{int(v.argmax()) + 1}"  # noqa: E731
        e = r["palma"] * (1 - LIVRE.get(nome, {l: np.zeros(len(r["palma"]))})[l])
        print(f"   {l:5s} palma ao cabo até {e.max():.1f}@{int(e.argmax()) + 1} mm; " + "  ".join(f"{k} {f(b[k])}" for k in ("aducao", "alto", "roda", "dobra", "prona", "flete", "desvia", "torce")) + f"; joelho {f(r['joelho'])}; falta pé {r['falta_pe'].max():.1f}")
    A.bracos.imprimir(c.leve, M, nome)


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """À porta: o molho no chão entre ela e a rua. Espreita a esquerda sem dobrar o pescoço, volta à direita, e bate uma vez com a vassoura no chão, a prumo: é aviso, não varre."""
    T = 80
    C = Canais(T, c.f.parado)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))
    p = C.curva((1, 0), (8, 0), (18, 1), (30, .9), (42, -.5), (62, -.4), (T, 0))             # peso: 1 = para a esquerda dela
    C.soma("quadril", np.c_[.014 * p, .004 * p, -.0015 - .003 * np.abs(p) + .0012 * ar])
    C.soma("quadril_r", np.c_[-.2 * ar, -1.2 * p, 1.6 * p])
    C.soma("sp0", np.c_[-.4 * ar, .7 * p, 1.0 * p])
    C.soma("sp1", np.c_[-1.0 * onda(T, (2, 1, -.25)), .8 * p, 1.4 * p])
    C.soma("sp2", np.c_[-.8 * onda(T, (2, 1, -.28)), .2 * p, 1.2 * p])
    C.soma("ombL", np.c_[z, -1.2 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, 1.2 * onda(T, (2, 1, -.30)), z])
    g = C.curva((1, 0), (9, 0), (14, 30), (27, 34), (33, -14), (47, -16), (55, 4), (66, 4), (76, 0), (T, 0))
    C.soma("pesc", np.c_[.4 * onda(T, (2, 1, -.32)), z, .40 * g])
    b = C.curva((1, 0), (45, 0), (50, 1), (52.6, -.12), (54, .10), (56, 0), (T, 0))          # ergue 4 cm e bate
    C.soma("cabeca", np.c_[.4 * onda(T, (2, 1, -.36)) + 2.5 * C.curva((1, 0), (50, 0), (53, 1), (58, .5), (66, 0), (T, 0)), z, .60 * g])
    C.soma("arma_p", np.c_[z, z, .042 * np.maximum(b, 0)])
    C.soma("ombR", np.c_[z, 1.5 * b, z]), C.soma("ombL", np.c_[z, -1.5 * b, z])
    C.soma("sp1", np.c_[-.8 * b, z, z])
    LIVRE["idle-loop"] = {l: z for l in A.LADOS}
    return C


def _bacia_do_ciclo(c, C, faixa=(-.040, .012), boa=4., media=-.012, rigor=1.5):
    """Num ciclo, a altura da bacia de cada quadro: a perna de apoio quase direita, sem nunca esticar de todo, e o sobe e desce liso."""
    from scipy.optimize import minimize
    T, z0 = C.T, C["quadril"].copy()
    g, J = np.arange(faixa[0], faixa[1] + 1e-6, .003), []
    for h in g:
        C["quadril"] = z0 + [0, 0, h]
        r = c.corpo(C)[2]
        j = 0.
        for l in ("Left", "Right"):
            j = j + (np.maximum(boa - r[l]["joelho"], 0) / 1.5) ** 2 + (r[l]["falta_pe"] / 1.0) ** 2 + (np.maximum(r[l]["perna"] - .996, 0) * 900) ** 2
        J.append(j + ((h - media) / .012) ** 2)
    J, t = np.array(J)[:, :-1], np.arange(T - 1)

    def f(x):
        x = np.clip(x, g[0], g[-1])
        i = np.clip(np.searchsorted(g, x) - 1, 0, len(g) - 2)
        u = (x - g[i]) / (g[i + 1] - g[i])
        y = np.roll(x, -1) - 2 * x + np.roll(x, 1)
        return (J[i, t] * (1 - u) + J[i + 1, t] * u).sum() + rigor * ((y / .0012) ** 2).sum()
    x = minimize(f, A.gauss(np.r_[g[J.argmin(0)], g[J.argmin(0)][:1]], 2., True)[:-1], method="L-BFGS-B", options=dict(maxiter=300, maxfun=60000)).x
    x = np.clip(x, g[0], g[-1])
    C["quadril"] = z0 + np.c_[np.zeros((T, 2)), np.r_[x, x[:1]]]
    r = c.corpo(C)[2]
    print("   bacia (mm):", np.round(C["quadril"][:, 2] * 1000).astype(int).tolist(), "falta pé %.1f %.1f" % (r["Left"]["falta_pe"].max(), r["Right"]["falta_pe"].max()), "joelho até %.0f" % r["Left"]["joelho"].max())


def andar(c):
    """Depressa e a direito, com o pescoço de quem leva o cântaro: a cabeça quase não sobe nem desce. A vassoura vai na direita como uma vara, o molho no alto atrás do ombro."""
    T = 25
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    passada(C, "R", 0, v, .60, -.004, -.116, .056, 12, -26, -34, fora=9, abre=.010)
    passada(C, "L", .5, v, .60, -.004, .112, .056, 12, -26, -34, fora=9, abre=.010)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado (direita no chão em .0-.6), 2 = cada passo
    C["quadril"] = np.c_[-.022 * k(1, .30), .003 * k(2, .1), z]
    C["quadril_r"] = np.c_[.5 + .5 * k(2, .16), .2 * k(1, .27) + .8, 6.0 * k(1, .02)]
    C["joeL"], C["joeR"] = np.full((T, 1), 12.), np.full((T, 1), 18.)            # pés e joelhos abertos: é larga, e a coxa não leva o avental para dentro da saia
    C["sp0"] = np.c_[2.5 + .6 * k(2, .20), -.4 * k(1, .28), -3.4 * k(1, .05)]
    C["sp1"] = np.c_[.8 + .7 * k(2, .24), -.7 * k(1, .30), -4.2 * k(1, .08)]
    C["sp2"] = np.c_[.6 + .7 * k(2, .28), -.5 * k(1, .32), -3.4 * k(1, .11)]
    C["pesc"] = np.c_[-1.8 - .6 * k(2, .30), .4 * k(1, .34), 2.6 * k(1, .13)]
    C["cabeca"] = np.c_[-2.4 - .6 * k(2, .36), .4 * k(1, .38), 2.2 * k(1, .16)]
    C["ombL"], C["ombR"] = np.c_[z, -1.0 * k(2, .32), 2.0 * k(1, .13)], np.c_[z, 1.0 * k(2, .32), 2.0 * k(1, .13)]
    C["pegaR"] = np.full((T, 1), 700.)
    pal = np.c_[-.355 + .004 * k(1, .3), -.190 + .036 * k(1, .10), 1.000 - .006 * k(2, .28)]
    d = np.c_[z - .08, .38 - .05 * k(1, .12), z + .92]
    vassoura(C, *[(t + 1, pal[t], d[t]) for t in range(T)], s=700.)
    b = [(1, 0.), (1 + (T - 1) * .5, 1.), (T, 0.)]
    balanco = lambda u: (-22 + 44 * u, 22, 4, 24 + 16 * u, 14, 4, 0)  # noqa: E731  a esquerda vai à frente com o pé direito
    C.fases = {"Right": [dict(vira=0, ref=REF_ALTO, largo=True, firme=False)], "Left": [dict(solta=[(q, balanco(1 - u)) for q, u in b], mao=[(1, SOLTA)])]}
    _bacia_do_ciclo(c, C, media=-.014, rigor=3.)
    return fim_ciclo(c, C, "walk-loop", .7)


def correr(c):
    """Foge: passo curto e depressa, o tronco à frente, a esquerda a bombear de punho fechado, a vassoura para trás do ombro."""
    T = 19
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    passada(C, "R", 0, v, .40, .010, -.112, .115, 6, -36, -58, fora=8, abre=.012)
    passada(C, "L", .5, v, .40, .010, .106, .115, 6, -36, -58, fora=8, abre=.012)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.018 * k(1, .20), -.012 + .008 * k(2, .1), z - .010 - .016 * k(2, .14)]
    C["quadril_r"] = np.c_[2 + 1.2 * k(2, .18), -.2 * k(1, .20) + .8, 9 * k(1, .02)]
    C["joeL"], C["joeR"] = np.full((T, 1), 18.), np.full((T, 1), 24.)
    C["sp0"] = np.c_[5.6 + 1.4 * k(2, .24), -.2 * k(1, .20), -4.6 * k(1, .05)]
    C["sp1"] = np.c_[3.4 + 1.6 * k(2, .30), -.8 * k(1, .23), -5.4 * k(1, .09)]
    C["sp2"] = np.c_[2 + 1.4 * k(2, .36), -.6 * k(1, .26), -4.4 * k(1, .13)]
    C["pesc"] = np.c_[-3 - 1.4 * k(2, .36), .6 * k(1, .3), 3.0 * k(1, .14)]
    C["cabeca"] = np.c_[-6 - 1.4 * k(2, .42), .6 * k(1, .34), 2.8 * k(1, .18)]
    C["ombL"], C["ombR"] = np.c_[z, -2 - 2 * k(2, .32), 3.0 * k(1, .13)], np.c_[z, 1 + 2 * k(2, .32), 2.0 * k(1, .13)]
    C["pegaR"] = np.full((T, 1), 700.)
    pal = np.c_[-.350 + .004 * k(1, .3), -.215 + .050 * k(1, .10), 1.020 - .016 * k(2, .28)]
    d = np.c_[z - .10, .52 - .06 * k(1, .12), .84 + .05 * k(2, .34)]
    vassoura(C, *[(t + 1, pal[t], d[t]) for t in range(T)], s=700.)
    m = 1 + (T - 1) * .5
    tras, frente = (-44, 27, 6, 76, 20, 4, 0), (32, 17, 26, 90, 14, 6, 0)
    C.fases = {"Right": [dict(vira=0, ref=REF_ALTO, largo=True)], "Left": [dict(solta=[(1, frente), (m, tras), (T, frente)], mao=[(1, PUNHO)])]}
    _bacia_do_ciclo(c, C, faixa=(-.050, .016), boa=9, media=-.012, rigor=.6)
    return fim_ciclo(c, C, "run-loop", 2.6)


REF_ALTO = (0., 0., 0.)


def bater(c):
    """attack: arranca a vassoura do chão com a direita, a esquerda agarra a ponta do cabo, recua o pé direito e leva o molho para trás do ombro, a duas mãos: é o aviso, e carrega. A bacia arranca primeiro, o pé direito entra um
    passo, o tronco destorce e a giesta atravessa a cara do outro. A esquerda solta-se com o embalo; ela puxa logo a vassoura para a frente do corpo e recua em dois passos."""
    T = 46
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (-.022, .060, -.030)), (7.5, (-.050, .112, -.062)), (15, (-.060, .134, -.084)), (17, (-.042, .040, -.070)), (18.6, (-.006, -.115, -.070)), (20, (.012, -.215, -.092)), (21.4, (.018, -.236, -.104)), (24.4, (.018, -.230, -.100)), (28.4, (.010, -.150, -.060)), (34, (0, .030, -.026)), (38, (0, .036, -.014)), (43, None), (T, None))
    C.chaves("quadril_r", (1, None), (4, (0, 0, -9)), (7.5, (-3, 0, -20)), (15.2, (-4, 0, -27)), (17, (-1, 0, -16)), (18.6, (4, 0, 0)), (20, (7, 0, 11)), (21.6, (7, 0, 17)), (24.4, (7, 0, 18)), (28.4, (4, 0, 10)), (31, (3, 0, 5)), (41, None), (T, None))
    for n, g, w in (("sp0", 1.0, .9), ("sp1", 1.0, 1.0), ("sp2", .9, 1.1)):
        C.chaves(n, (1, None), (4, (0, 0, -4 * w)), (7.6, (-2.6 * g, 0, -9 * w)), (15.6, (-3.6 * g, 0, -11.4 * w)), (17.4, (-2 * g, 0, -8 * w)), (18.8, (2 * g, 0, 0)), (20.2, (4.6 * g, 0, 8 * w)), (21.8, (5 * g, 0, 13.4 * w)), (24.4, (4.6 * g, 0, 14 * w)), (28.4, (3 * g, 0, 7.5 * w)), (31, (2 * g, 0, 4 * w)), (41, None), (T, None))
    C.chaves("pesc", (1, None), (3.4, (0, 0, 4)), (7.5, (3, 0, 17)), (16.4, (4, 0, 21)), (18.4, (0, 0, 10)), (20, (-5, 0, -9)), (21.8, (-5, 0, -20)), (24.4, (-5, 0, -21)), (31, (-2, 0, -5)), (41, None), (T, None))
    C.chaves("cabeca", (1, None), (3.4, (0, 0, 7)), (7.5, (4, 0, 24)), (16.4, (5, 0, 30)), (18.4, (0, 0, 14)), (20, (-8, 0, -13)), (21.8, (-8, 0, -26)), (24.4, (-7, 0, -27)), (31, (-2, 0, -7)), (41, None), (T, None))
    C.chaves("ombR", (1, None), (7.5, (0, 9, -8)), (16.4, (0, 10, -10)), (20, (0, 0, 12)), (24, (0, 0, 12)), (33, None), (T, None))
    C.chaves("ombL", (1, None), (7.5, (0, 0, -10)), (16.4, (0, 0, -12)), (20, (0, 0, -4)), (24, (0, 0, 6)), (33, None), (T, None))
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peR", (1, None), (1.6, None), (5.6, (xr - .035, yr + .185)), (16, (xr - .035, yr + .185)), (19.8, (xr + .010, yr - .290)), (26, (xr + .010, yr - .290)), (31.5, (xr, yr + .020)), (T, (xr, yr + .020)))
    C["peR"] = C["peR"] + np.c_[np.zeros(T), -.020 * suave(38, 42, np.arange(1, T + 1))]
    C.chaves("girR", (1, None), (1.6, None), (5.6, 42), (16, 42), (19.8, 8), (26, 8), (31.5, None), (T, None))
    C.chaves("altR", (1, 0), (1.6, 0), (3.6, .040), (5.6, 0), (16, 0), (18, .060), (19.8, 0), (26, 0), (28.8, .045), (31.5, 0), (38, 0), (40, .022), (42, 0), (T, 0))
    C.chaves("incR", (1, 0), (1.6, 0), (3.2, -10), (5.6, 5), (6.8, 0), (14.6, 0), (16.6, -16), (19, 12), (20.6, 0), (24.8, 0), (27.4, -14), (31, 6), (32.6, 0), (T, 0))
    C.chaves("peL", (1, None), (32, None), (35.5, (xl, yl + .035)), (T, None))
    C.chaves("girL", (1, None), (4, None), (7.5, 2), (16, 2), (20, 20), (32, 20), (35.5, None), (T, None))
    C.chaves("altL", (1, 0), (32, 0), (33.8, .040), (35.5, 0), (T, 0))
    C.chaves("incL", (1, 0), (5, 0), (8, -6), (15.6, -8), (17.4, -10), (20.4, -30), (24.6, -31), (29, -14), (31.4, 0), (33, -10), (35.2, 5), (36.6, 0), (T, 0))
    vassoura(C, (1, None), (3, (-.170, -.370, .990), (-.70, -.34, -.62)), (4.6, (-.310, -.300, 1.170), (-.93, -.02, -.05)), (6, (-.395, -.130, 1.280), (-.76, .42, .38)), (7.5, (-.415, -.020, 1.310), (-.64, .56, .50)), (15.6, (-.420, .015, 1.325), (-.52, .68, .50)),
             (17.3, (-.390, -.215, 1.330), (-.80, .28, .50)), (18.7, (-0.083, -0.620, 1.287), (-0.702, -0.618, 0.355)), (20, (0.244, -0.655, 1.240), (-0.267, -0.937, 0.223)), (21.4, (0.393, -0.640, 1.161), (0.123, -0.991, 0.050)), (23.4, (0.433, -0.585, 1.124), (0.264, -0.963, -0.057)), (25, (0.428, -0.575, 1.121), (0.254, -0.965, -0.071)), (26.8, (0.313, -0.610, 1.084), (-0.068, -0.993, -0.094)),
             (28.4, (0.160, -0.620, 1.067), (-0.349, -0.897, -0.273)), (31, (.040, -.500, 1.000), (-.50, -.72, -.48)), (35, (-.020, -.380, .945), (-.44, -.42, -.79)), (41, None), (T, None), s=560.)
    q = np.arange(1, T + 1)
    C["pegaR"] = (S_D + 90 * suave(2, 6, q) * (1 - suave(33, 40, q)))[:, None]
    C["pegaL"] = (S_E - 70 * suave(2, 6, q) * (1 - suave(33, 40, q)))[:, None]
    C.fases = {"Right": [dict(vira=1, largo=True)],
               "Left": [dict(vira=1), dict(vira=0, largo=True), dict(solta=[(1, (30, 46, 0, 40, 0, 0, 0)), (20, (30, 46, 0, 34, 0, 0, 0)), (23, (34, 44, 0, 26, 0, 0, 0)), (28, (34, 42, 0, 32, 0, 0, 0)), (31.5, (30, 43, 6, 60, 10, 0, 0)), (T, (22, 48, 10, 66, 20, 0, 0))], mao=[(1, SOLTA)]), dict(vira=1)]}
    C.passa = {"Left": [(1.4, 6.6), (17.0, 21.6), (30.5, 36)]}
    return fim(c, C, "attack", liso=14)


def apanhar(c):
    """hit: a pancada atira-lhe a cabeça e o peito para trás e para a esquerda; o pé direito recua para a aguentar, as mãos não largam a vassoura e ela sobe à frente do corpo."""
    T = 15
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4.2, (.022, .112, -.046)), (5, (.026, .126, -.054)), (7.4, (.016, .098, -.042)), (12.8, None), (T, None))
    C.chaves("quadril_r", (1, None), (4, (-7, 3, 7)), (5, (-6, 4, 8)), (8, (-1, 1, 4)), (13.6, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (4, (-6 * w, 3 * w, 4 * w)), (5, (-5.4 * w, 3.4 * w, 5 * w)), (8, (2.4 * w, 1 * w, 2 * w)), (13.6, None), (T, None))
    C.chaves("pesc", (1, None), (2.8, (8, 3, 8)), (4.8, (5, 3, 12)), (8, (-1, 1, 4)), (13.6, None), (T, None))
    C.chaves("cabeca", (1, None), (2.8, (10, 4, 12)), (4.8, (5, 4, 18)), (8, (-3, 1, 3)), (13.6, None), (T, None))
    C.chaves("ombL", (1, None), (4.2, (0, -11, -4)), (8, (0, -4, -2)), (13, None), (T, None))
    C.chaves("ombR", (1, None), (4.4, (0, 10, 4)), (8, (0, 4, 2)), (13, None), (T, None))
    x, y = PARADO["peR"]
    C.chaves("peR", (1, None), (1.5, None), (4.6, (x - .020, y + .165)), (8.6, (x - .020, y + .165)), (12.6, None), (T, None))
    C.chaves("altR", (1, 0), (1.5, 0), (3, .036), (4.6, 0), (8.6, 0), (10.6, .028), (12.6, 0), (T, 0))
    C.chaves("incR", (1, 0), (1.5, 0), (3, -10), (5, -6), (8.4, -4), (10, -10), (12.2, 4), (13.4, 0), (T, 0))
    vassoura(C, (1, None), (4.2, (-.022, -.262, 1.034), (-.54, -.60, -.52)), (5.4, (-.012, -.264, 1.052), (-.53, -.70, -.43)), (8, (-.030, -.300, .985), (-.54, -.48, -.68)), (12.6, None), (T, None))
    return fim(c, C, "hit", entra=2, sai=3, sai_panos=4, entra_panos=1)


def avistar(c):
    """alert: a cabeça vira para ti de uma vez e a rodilha salta; a direita troca de pega enquanto a esquerda segura a ponta, ergue a vassoura a prumo com o molho no alto e a esquerda vai aberta ao canto da boca: grita pela rua acima, e sacode a vassoura duas vezes."""
    T = 37
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (3.6, (.004, .050, -.030)), (6, (.002, .046, -.034)), (12.6, (.010, -.012, .004)), (15, (.010, -.010, -.006)), (17.6, (.010, -.012, .004)), (20.2, (.010, -.010, -.006)), (23, (.010, -.012, 0)), (34, None), (T, None))
    C.chaves("quadril_r", (1, None), (3.6, (-4, 0, 3)), (7, (-1, 0, 4)), (13, (-3, -2, -3)), (23, (-3, -2, -3)), (34, None), (T, None))
    for n, w in (("sp0", .8), ("sp1", 1.0), ("sp2", 1.1)):
        C.chaves(n, (1, None), (3.6, (-3.4 * w, 0, 1.5 * w)), (7, (-1 * w, 0, 1.5 * w)), (13, (-3.4 * w, 1.4 * w, -1 * w)), (23, (-3.2 * w, 1.4 * w, -1 * w)), (34, None), (T, None))
    C.chaves("pesc", (1, None), (3.6, (2, 0, 2)), (7, (0, 0, 1)), (13, (-1, 0, 4)), (23, (-1, 0, 4)), (34, None), (T, None))
    C.chaves("cabeca", (1, None), (3.6, (-2, 0, 5)), (7, (-3, 0, 3)), (13, (-6, 0, 6)), (23, (-6, 0, 6)), (34, None), (T, None))
    C.chaves("ombR", (1, None), (3.6, (0, 9, 0)), (7, (0, 6, 0)), (13, (0, 20, 0)), (23, (0, 20, 0)), (33, None), (T, None))
    C.chaves("ombL", (1, None), (3.6, (0, -9, 0)), (7, (0, -5, 0)), (13, (0, -4, 0)), (23, (0, -4, 0)), (33, None), (T, None))
    C["rodP"] = np.c_[np.zeros((T, 2)), .015 * C.curva((1, 0), (2, 0), (3.6, 1), (5.4, 0), (6.4, .25), (7.4, 0), (T, 0))]
    a = (.02, .17, .985)
    vassoura(C, (1, None), (3.6, (-.130, -.395, .890), (-.54, -.50, -.68)), (8.2, (-.360, -.345, 1.030), (-.92, -.13, -.37)), (10.8, (-.400, -.360, 1.200), (-.86, 0, .50)), (13.4, (-.375, -.255, 1.430), a), (15.6, (-.380, -.262, 1.375), (.16, .18, .97)), (18, (-.375, -.255, 1.432), (-.12, .16, .98)), (20.4, (-.380, -.262, 1.380), (.15, .18, .97)), (23, (-.375, -.255, 1.420), a),
             (26, (-.400, -.360, 1.190), (-.86, 0, .50)), (29.6, (-.360, -.345, 1.030), (-.92, -.13, -.37)), (33, (-.135, -.395, .885), (-.54, -.48, -.69)), (35.6, None), (T, None), s=620.)
    q = np.arange(1, T + 1)
    C["pegaR"] = (S_D + 150 * suave(2.4, 8.4, q) * (1 - suave(29, 35, q)))[:, None]
    C.fases = {"Right": [dict(vira=1), dict(vira=0, s=620., ref=REF_ALTO, largo=True), dict(vira=1)], "Left": [dict(vira=1), dict(solta=[(1, "alerta"), (T, "alerta")], mao=[(1, CHAPA)]), dict(vira=1)]}
    C.passa = {"Right": [(3, 8.8), (29, 35)], "Left": [(6, 13), (25.2, 33)]}
    return fim(c, C, "alert", entra=2, sai=3, sai_panos=4)


def da_pose(c, tag, dx=0., dy=0.):
    """{canal: valor} do corpo (tronco, cabeça, ombros, pernas) numa pose provada pelo Modelador, deslocada (dx, dy) m."""
    M, cab, r = {o: x[0] for o, x in c.prov[tag].items()}, c.m.cab, {}
    d = np.array([dx, dy, 0.])
    eul = lambda R: tuple(np.degrees(np.array(A.Matrix(R.tolist()).to_euler("XYZ"))))  # noqa: E731
    em = lambda o: M[P + o][:3, :3] @ cab[P + o] + M[P + o][:3, 3]  # noqa: E731
    r["quadril"], r["quadril_r"] = tuple(em("Hips") - cab[P + "Hips"] + d), eul(M[P + "Hips"][:3, :3])
    for k, o, pai in (("sp0", "Spine", "Hips"), ("sp1", "Spine1", "Spine"), ("sp2", "Spine2", "Spine1"), ("pesc", "Neck", "Spine2"), ("cabeca", "Head", "Neck"), ("ombL", "LeftShoulder", "Spine2"), ("ombR", "RightShoulder", "Spine2")):
        r[k] = eul(M[P + pai][:3, :3].T @ M[P + o][:3, :3])
    for l in A.LADOS:
        H, K, F = em(l + "UpLeg"), em(l + "Leg"), em(l + "Foot")
        r |= {"tor" + l[0]: tuple(F + d), "rpe" + l[0]: eul(M[P + l + "Foot"][:3, :3]), "jd" + l[0]: tuple(A.nrm(K - (H + F) / 2))}
    return r


def anel(c, sai, bate, rola, tomba, p0, p1, fica):
    """A rodilha na queda: salta da cabeça no quadro `sai`, bate de quina no `bate` em `p0`, rola até `p1` (m, no chão) e, do `rola` ao `tomba`, tomba de chapa em `fica`."""
    o, m = "sec_rodilha", c.m
    v = m.V[m.verts("rodilha")]
    meio = (v.min(0) + v.max(0)) / 2
    raio = np.linalg.norm((v - meio)[:, :2], axis=1).max()
    X_ = v - meio

    def f(c, M):
        T = len(M[P + "Head"])
        H, q = M[P + "Head"], np.arange(1, T + 1.)
        N, s = H.copy(), int(sai) - 1
        c0 = H[s][:3, :3] @ meio + H[s][:3, 3]
        v0 = np.clip((c0 - (H[s - 1][:3, :3] @ meio + H[s - 1][:3, 3])), -.05, .05)
        R0 = H[s][:3, :3]
        a0 = R0[:, 2]
        rumo = np.r_[A.nrm(np.array(p1) - np.array(p0)), 0.]
        lado = np.array([-rumo[1], rumo[0], 0.])                                 # eixo do anel quando rola: atravessado ao caminho
        lado = lado if lado @ a0 > 0 else -lado
        inc = 0.
        for t in range(s + 1, T):
            k = q[t]
            u = np.clip((k - sai) / (bate - sai), 0, 1)
            a = A.nrm(a0 * (1 - u) + (lado + [0, 0, .12]) * u) if k < rola else None
            if k <= bate:
                n = k - sai
                xy = c0[:2] * (1 - u) + np.array(p0) * u
                z = None
            else:
                w = np.clip((k - bate) / (rola + 2 - bate), 0, 1)
                w = 1 - (1 - w) ** 1.7                                           # trava aos poucos
                xy = np.array(p0) * (1 - w) + np.array(p1) * w
            if k >= rola:                                                        # tomba: cada vez mais depressa, e assenta
                w = np.clip((k - rola) / (tomba - rola), 0, 1)
                g = 83 * (1 - w ** 2.2) + 7 * math.exp(-max(k - tomba, 0) / 1.5) * abs(math.sin((k - tomba) * 1.6)) * (k > tomba)
                a = lado * math.sin(math.radians(g)) + np.array([0, 0, math.cos(math.radians(g))])
                e = suave(rola, tomba, np.array([k]))[0]
                xy = np.array(p1) * (1 - e) + np.array(fica) * e
            anda = np.linalg.norm(xy - np.array(p0)) if k > bate else 0.
            inc = math.degrees(anda / raio) * (1 if np.cross(lado, [0, 0, 1.]) @ rumo > 0 else -1)
            R = curto(a0, a) @ R0 @ A.rot(np.array([[0, 0, inc]], float))[0]
            z = -(X_ @ R[2]).min()                                               # o ponto mais baixo no chão
            if k < bate:
                n = k - sai
                h0 = c0[2] - (-(X_ @ R0[2]).min())
                tt = bate - sai
                sobe = v0[2] + .030                                               # salta
                gq = 2 * (h0 + sobe * tt) / tt ** 2                              # a gravidade que o faz bater na hora
                z += max(h0 + sobe * n - gq * n * n / 2, 0)
            elif k < bate + 5:
                x = (k - bate) / 5
                z += .035 * 4 * x * (1 - x)
            N[t, :3, :3], N[t, :3, 3] = R, np.r_[xy, z] - R @ meio
        return N
    return f


def de_chapa(c, xy, rumo):
    """A vassoura pousada: (ponto do cabo a 470 mm da ponta, direção do molho), com o leque de chapa e a ponta do cabo a tocarem os dois no chão."""
    from scipy.optimize import brentq
    d = A.nrm(np.array([*rumo, 0.]))
    V = np.concatenate([A.apl(np.linalg.inv(c.m.rest["sec_arma"])[None], m.V[m.verts("vassoura")])[0] for m in (c.m, c.leve)])
    meio = V[:, 2].mean()

    def fundo(g):
        r = math.radians(g)
        qt, p = no_mundo((*xy, 0.), d * math.cos(r) + (0, 0, math.sin(r)), (0, 0, 1.), s=470.)
        z = (V @ A.de_quat(qt[None])[0].T + p)[:, 2]
        return z[V[:, 2] < V[:, 2].min() + .3].min(), z[V[:, 2] > meio].min()
    g = brentq(lambda g: np.subtract(*fundo(g)), -20, 20)
    return (*xy, -min(fundo(g))), tuple(d * math.cos(math.radians(g)) + (0, 0, math.sin(math.radians(g))))


CORPO_CHAO = ["cabeca", "cabelo", "lenco", "saia_corpo", "saia_cintura"]


def cair(c):
    """death: a pancada dobra-a e roda-a para a esquerda; larga a vassoura, os joelhos cedem, vai de anca e de ombro ao chão. A rodilha salta-lhe da cabeça, rola e tomba. A mão esquerda, fechada, bate duas vezes no chão, como quem bate a uma porta. E para."""
    T = 66
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    C.chaves("quadril", (1, None), (4, (.010, .060, -.036)), (8, (.016, .036, -.080)), (12, (.016, -.030, -.200)), (16, (.020, -.096, -.372)), (20, (.030, -.110, -.420)), (T, (.060, -.110, -.430)))
    C.chaves("quadril_r", (1, None), (4, (-6, 0, 10)), (8, (6, 2, 18)), (12, (10, 3, 20)), (16, (8, 6, 22)), (20, (6, 12, 24)), (T, (6, 14, 24)))
    for n, a in (("sp0", .9), ("sp1", 1.1), ("sp2", 1.0)):
        C.chaves(n, (1, None), (4, (-4 * a, 2 * a, 4 * a)), (8, (7 * a, 1 * a, 5 * a)), (14, (8 * a, -1 * a, 4 * a)), (17, (11 * a, -2 * a, 3 * a)), (21, (6 * a, -3 * a, 2 * a)), (T, (5 * a, -3 * a, 2 * a)))
    C.chaves("pesc", (1, None), (3.4, (10, 2, 4)), (8, (4, 0, 6)), (16, (8, 0, 2)), (20, (12, 2, 0)), (T, (10, 4, 0)))
    C.chaves("cabeca", (1, None), (3.4, (12, 3, 6)), (8, (2, 0, 8)), (16, (8, 0, 2)), (20, (12, 2, 0)), (T, (10, 4, 0)))
    C.chaves("ombL", (1, None), (4, (0, -8, -6)), (12, (0, 0, 0)), (T, (0, 0, 0)))
    C.chaves("ombR", (1, None), (4, (0, 10, 6)), (12, (0, 4, 0)), (T, (0, 0, 0)))
    (xl, yl), (xr, yr), z0 = PARADO["peL"], PARADO["peR"], c.m.cab[P + "LeftFoot"][2]
    C["pernaL"], C["pernaR"] = C.curva((1, 0), (9, 0), (14, 1), (T, 1))[:, None], C.curva((1, 0), (12, 0), (17, 1), (T, 1))[:, None]
    C.chaves("incL", (1, 0), (5, 0), (11, -30), (T, -30)), C.chaves("incR", (1, 0), (8, 0), (14, -30), (T, -30))
    C.chaves("torL", (1, (xl, yl, z0)), (9, (xl, yl + .02, .10)), (14, (.150, .150, .195)), (17, (.150, .185, .120)), (20, (.150, .195, .078)), (T, (.150, .195, .074)))
    C.chaves("torR", (1, (xr, yr, z0)), (12, (xr, yr + .02, .10)), (17, (-.140, .155, .195)), (20, (-.140, .185, .120)), (23, (-.140, .195, .078)), (T, (-.140, .195, .074)))
    C.chaves("rpeL", (1, (0, 0, 10)), (9, (24, 0, 10)), (14, (74, 0, 6)), (17, (130, 0, 2)), (T, (140, 0, 0)))
    C.chaves("rpeR", (1, (0, 0, -14)), (12, (24, 0, -14)), (17, (74, 0, -6)), (20, (130, 0, -2)), (T, (140, 0, 0)))
    C.chaves("jdL", (1, (.25, -.95, 0)), (T, (.12, -.98, 0))), C.chaves("jdR", (1, (-.25, -.95, 0)), (T, (-.12, -.98, 0)))
    F_ = da_pose(c, "deitada", *CAIU)
    F_["torR"] = tuple(np.array(F_["torR"]) - (0, 0, .13))                      # a perna de cima pousa na de baixo
    F_["jdR"] = tuple(A.nrm(np.array(F_["jdR"]) - (0, 0, .90)))
    pouso.deita(C, 19, 33, F_, cabeca=4, forca=1.5)
    cede = np.interp(q, (1, 32, 33, 34, 35, 36, 37, 38, T), (1, 32, 32.8, 33.4, 33.9, 34.3, 34.7, 35, 36 + T - 39))
    for k in ("quadril", "quadril_r", "sp0", "sp1", "sp2"):
        C[k] = np.stack([np.interp(cede, q, x) for x in C[k].T], 1)
    joelhos = {"L": (17, 21, (.150, -.200, .066), (0, 1), .074), "R": (20, 21, (-.140, -.200, .066), (0, 1), .074)}
    c.fixar_joelhos(C, joelhos, entra=4, sai=6)
    ar = C.curva((1, 0), (36, 0), (40.5, 1), (46, -.4), (52, 0), (T, 0))         # um último fôlego
    C.soma("sp1", np.c_[-1.6 * ar, 0 * q, 0 * q]), C.soma("sp2", np.c_[-1.2 * ar, 0 * q, 0 * q])
    c.assentar(C, CORPO_CHAO, 23, colar=37)
    c.leva_joelho(C, "L", 21, 29, bacia=True, curto=True), c.leva_joelho(C, "R", 22, 30, curto=True)      # ao tombar, os joelhos escorregam pelo chão: não saltam nem o furam
    C["quadril"][:, 2] += .008 * suave(29, 37, q)                                # o pano por baixo dela tem espessura
    # a vassoura escapa-lhe para a direita e bate no 19
    v0, cima = (-.200, -.360, 1.000), (0, 0, 1.)
    ch, dq = de_chapa(c, (-.886, -1.220), (-.62, -.78))
    ergue_ponta = lambda g: tuple(np.array(dq) - (0, 0, math.sin(math.radians(g))))   # noqa: E731  a ponta do cabo a g graus do chão
    vassoura(C, (1, None), (3.4, (-.090, -.280, .985), (-.50, -.36, -.79)), (6, v0, (-.70, -.44, -.58)), (8, (-.330, -.520, .980), (-.72, -.50, -.50)),
             (10, (-.460, -.640, .880), (-.74, -.55, -.42)), (15, (-.710, -.950, .440), (-.66, -.72, -.22), (-.5, .3, .8)), (19, (-.870, -1.200, ch[2]), ergue_ponta(0), cima),
             (20.5, (-.880, -1.212, ch[2]), ergue_ponta(2.2), cima), (22, ch, dq, cima), (T, ch, dq, cima), s=470.)
    c.arma_no_chao(C, 15, "vassoura")
    x = c.junta("deitada", "Left")
    x[:4] = quat((A.rot(np.array([[27., 0, 0]]))[0] @ A.de_quat(x[None, :4])[0])[None])[0]      # estendido para lá da cabeça e um pouco para a frente: ombro que não vai ao limite

    def ergue(g):                                                                # o braço no chão, erguido g graus
        R = A.rot(np.array([[0, -g - 2.6, 0]], float))[0] @ A.de_quat(x[None, :4])[0]
        return np.r_[quat(R[None])[0], x[4:]]
    C.fases = {"Left": [dict(vira=1), dict(solta=[(1, (20, 26, 10, 70, 0, 0, 0)), (8, (34, 30, 14, 64, 0, -6, 0)), (15, (24, 34, 10, 52, 0, -10, 0)), (22, (10, 58, 0, 30, -20, -20, 0)), (28, (10, 121, 0, 14, -40, -14, 0)), (33.5, ergue(0)), (37, None), (41, ergue(15)), (43.8, ergue(0)), (45.2, ergue(2)), (48.5, ergue(10)), (51.8, ergue(0)), (T, None)], mao=[(1, ABERTA), (30, ABERTA), (38, PUNHO), (T, PUNHO)])],
               "Right": [dict(vira=1), dict(solta=[(1, (24, 40, 10, 30, 0, 0, 0)), (9, (30, 48, 10, 34, 0, -8, 0)), (16, (14, 38, 6, 40, 0, -6, 0)), (23, (24, 34, 10, 46, 0, 0, 0)), (30, (52, 18, 20, 44, -10, 0, 0)), (37, "deitada"), (T, None)], mao=[(1, ABERTA), (20, SOLTA), (T, SOLTA)])]}
    C.passa = {"Left": [(1.8, 6)], "Right": [(5, 9)]}
    C.rodilha = anel(c, 21, 31, 43, 50, (CAIU[0] + .23, -.76), (CAIU[0] + .14, -.98), (CAIU[0] + .13, -1.04))
    n = np.arange(T)
    M, rel = fim(c, C, "death", pernas=False, acerta=False, entra=3, sai=-1, saia=_pano_da_queda(n))
    saia_da_queda(c, M)
    return M, rel


FOLHAS = PE.SAIA[:3] + ["sec_saia_T", "sec_saia_FF", "sec_saia_TT"]


GUARDA = np.array([1.2, 1.2, 1., 3., .8, 2.2])                                  # quanto cada folha guarda o giro da pose de partida: a de trás tapa os calcanhares


def pousa_saia(c, M, q0=10, q1=38, entra=3., avesso=100., por_cima_=6., alvo=None):
    """Do quadro `q0` em diante a saia pousa: em cada quadro as seis folhas rodam e encurtam (o pano que dobra) até a barra ficar no chão, por fora das pernas e sem esticar,
    com o peso a puxar. Parte do que lá está em `M`. Do `q1` ao fim o corpo está parado e o pano também.
    `avesso` e `por_cima_`: quanto pesa o pano não se virar do avesso e o avental ficar por cima. `alvo`: em vez de calcular, leva as folhas à última pose de outra `M`."""
    from mathutils.bvhtree import BVHTree
    from scipy.ndimage import gaussian_filter1d
    from scipy.optimize import least_squares
    from scipy.spatial.transform import Rotation as Gi
    H, T, nF = P + "Hips", len(M[P + "Hips"]), len(FOLHAS)
    Q = [c.m.rest[o][:3, :3] for o in FOLHAS]
    pai = [FOLHAS.index(c.m.pai[o]) if c.m.pai[o] in FOLHAS else -1 for o in FOLHAS]
    ordem = sorted(range(nF), key=lambda j: pai[j])
    cab = np.stack([c.m.cab[o] for o in FOLHAS])
    dados = []
    for m, k in ((c.leve, 1), (c.m, 3)):                                         # a leve inteira e a barra da cheia
        f = m.tris("saia")
        v, x = np.unique(f), np.unique(m.tris("avental"))
        ar = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0)
        if k > 1:                                                                # da cheia bastam a barra e um ponto em cada seis
            z = m.V[v, 2]
            v, x = np.r_[v[z < z.min() + .03][::2], v[::6]], x[::8]
        v = np.concatenate([v, x])
        w = m.W[v]
        fica = w[:, [m.ossos.index(o) for o in FOLHAS]].sum(1) > .05
        mp = np.full(len(m.V), -1)
        mp[v] = np.arange(len(v))
        dados.append((m, v, mp[ar][::k], fica))
    por_cima = []                                                                # pares do avental com a saia: cada ponto de um contra o triângulo do outro que lhe fica em frente na T-pose
    for m, k in ((c.leve, 1), (c.m, 4)):
        for a_, b_, s in (("avental", "saia", 1), ("saia", "avental", -1)):
            fb = m.tris(b_)
            arv, vs, tri, bar = BVHTree.FromPolygons(m.V.tolist(), fb.tolist()), [], [], []
            for i in m.verts(a_)[::k]:
                h = arv.find_nearest(m.V[i].tolist(), .022)
                if h[0] is not None:
                    tr_ = fb[h[2]]
                    w = np.linalg.lstsq(np.r_[m.V[tr_].T, [[.5] * 3]], np.r_[np.array(h[0]), .5], rcond=None)[0]
                    if w.min() > .002:                                           # em frente, não na borda
                        vs.append(i), tri.append(tr_), bar.append(w)
            n_ = np.cross(m.V[np.array(tri)[:, 1]] - m.V[np.array(tri)[:, 0]], m.V[np.array(tri)[:, 2]] - m.V[np.array(tri)[:, 0]])
            fora = np.sign((n_ * (m.V[np.array(tri)].mean(1) - [0, 0, 0]) * [1, 1, 0]).sum(1))      # a normal virada para fora do corpo
            por_cima.append((m, np.array(vs), np.array(tri), np.array(bar), fora * s))
    direito = []                                                                 # o pano não se vira do avesso: a face olha para onde os pesos dela levam o lado de fora
    for m, k in ((c.leve, 1), (c.m, 4)):
        f = m.tris("saia")[::k]
        n_ = np.cross(m.V[f[:, 1]] - m.V[f[:, 0]], m.V[f[:, 2]] - m.V[f[:, 0]])
        a_ = np.linalg.norm(n_, axis=1)
        f, n_, a_ = f[a_ > 1e-5], n_[a_ > 1e-5], a_[a_ > 1e-5]
        direito.append((m, f, n_ / a_[:, None], np.sqrt(a_ / a_.sum())))
    m0, v0, ar0, _ = dados[0]
    L0 = np.linalg.norm(m0.V[v0[ar0[:, 0]]] - m0.V[v0[ar0[:, 1]]], axis=1)
    L = {o: np.linalg.inv(M[H]) @ M[o] for o in FOLHAS}
    herda = lambda R, s: R * np.exp(s)[..., None, :] @ np.swapaxes(R, -1, -2)    # noqa: E731  a barra herda a escala da folha de cima, como nos ficheiros

    def partes(L):
        """O giro e a escala (log) de cada folha, em cada quadro."""
        X0 = np.zeros((T, nF, 6))
        for j in ordem:
            B = L[FOLHAS[j]][:, :3, :3] @ Q[j]
            if pai[j] >= 0:
                B = np.linalg.inv(herda(Gi.from_rotvec(X0[:, pai[j], :3]).as_matrix(), X0[:, pai[j], 3:])) @ B
            s = np.linalg.norm(B, axis=1)
            U = np.linalg.svd(B / s[:, None])
            X0[:, j, :3], X0[:, j, 3:] = Gi.from_matrix(U[0] @ U[2]).as_rotvec(), np.log(s)
        return X0
    X0 = partes(L)
    raio = {"UpLeg": (.075, .062), "Leg": (.062, .045), "Foot": (.045, .035)}
    fim_ = {"UpLeg": "Leg", "Leg": "Foot", "Foot": "ToeBase"}

    def folhas(t, x, base):
        """As matrizes (vistas da bacia) das folhas com os giros `base` rodados de x[:, :3] e a escala exp(x[:, 3:])."""
        R = Gi.from_rotvec(x[:, :3]).as_matrix() @ base
        G = R * np.exp(x[:, 3:])[:, None]
        N = [None] * nF
        for j in ordem:
            g = (herda(R[pai[j]], x[pai[j], 3:]) if pai[j] >= 0 else np.eye(3)) @ G[j] @ Q[j].T
            p = N[pai[j]][:3, :3] @ cab[j] + N[pai[j]][:3, 3] if pai[j] >= 0 else L[FOLHAS[j]][t][:3, :3] @ cab[j] + L[FOLHAS[j]][t][:3, 3]
            N[j] = np.block([[g, (p - g @ cab[j])[:, None]], [0, 0, 0, 1]])
        return np.stack(N)
    X, B_ = np.zeros((T, nF, 6)), np.zeros((T, nF, 3, 3))
    ant = None
    if alvo is not None:
        X[:] = partes({o: np.linalg.inv(alvo[H]) @ alvo[o] for o in FOLHAS})[-1]
        B_[:] = Gi.from_rotvec(X[0, :, :3]).as_matrix()
    for t in range(q0 - 1, q1 if alvo is None else 0):
        h = M[H][t]
        base = Gi.from_rotvec(X0[t, :, :3]).as_matrix()
        peles = []
        for m, v, ar, fica in dados:                                             # o que cada ponto leva dos ossos que não são folhas, e a parte de cada folha
            jf = [m.ossos.index(o) for o in FOLHAS]
            Vh, w = np.c_[m.V[v], np.ones(len(v))], m.W[v]
            fixo = sum(w[:, [i]] * (Vh @ M[o][t][:3].T) for i, o in enumerate(m.ossos) if i not in jf and w[:, i].any())
            peles.append((Vh, w[:, jf], fixo, fica))
        cima = []
        for m, vs, tri, bar, s in por_cima:
            jf, idx = [m.ossos.index(o) for o in FOLHAS], np.r_[vs, tri.ravel()]
            Vh, w = np.c_[m.V[idx], np.ones(len(idx))], m.W[idx]
            cima.append((Vh, w[:, jf], sum(w[:, [i]] * (Vh @ M[o][t][:3].T) for i, o in enumerate(m.ossos) if i not in jf and w[:, i].any()), len(vs), bar, s))
        faces = []
        for m, f, n_, a_ in direito:
            jf, w3 = [m.ossos.index(o) for o in FOLHAS], m.W[f]
            fora = [i for i in range(len(m.ossos)) if i not in jf and w3[:, :, i].any()]
            V3 = np.concatenate([m.V[f], np.ones((*f.shape, 1))], 2)
            faces.append((V3, w3[:, :, jf], sum(w3[:, :, [i]] * (V3 @ M[m.ossos[i]][t][:3].T) for i in fora), n_, w3.mean(1)[:, jf],
                          sum(w3.mean(1)[:, [i]] * (n_ @ M[m.ossos[i]][t][:3, :3].T) for i in fora), a_))
        caps = []
        for l in A.LADOS:
            for o, (ra, rb) in raio.items():
                caps.append((A.apl(M[P + l + o][t:t + 1], c.m.cab[P + l + o])[0, 0], A.apl(M[P + l + fim_[o]][t:t + 1], c.m.cab[P + l + fim_[o]])[0, 0], ra, rb))

        def pele(x):
            N = h @ folhas(t, x, base)
            return [np.einsum("nj,jab,nb->na", w, N[:, :3], Vh) + fixo for Vh, w, fixo, _ in peles]

        def erro(x):
            x = x.reshape(nF, 6)
            r = [(x[:, :3] * GUARDA[:, None]).ravel(), (x[:, 3:] * (1.6, .8, 1.6)).ravel(), np.maximum(x[:, 3:] - .05, 0).ravel() * 6, np.maximum(-x[:, 3:] - (.35, .75, .35), 0).ravel() * 8]
            Y = pele(x)
            for y, (_, _, _, fica) in zip(Y, peles):
                y = y[fica]
                n = math.sqrt(len(y))
                r += [np.maximum(.006 - y[:, 2], 0) / .004 / n * 3, y[:, 2] / .10 / n * .3]
                for a, b_, ra, rb in caps:
                    u = np.clip((y - a) @ (b_ - a) / ((b_ - a) @ (b_ - a)), 0, 1)
                    d = np.linalg.norm(y - a - u[:, None] * (b_ - a), axis=1)
                    r.append(np.maximum(ra + (rb - ra) * u + .010 - d, 0) / .006 / n * 2)
            N = h @ folhas(t, x, base)
            for Vh, w, fixo, n, bar, s in cima:
                y = np.einsum("nj,jab,nb->na", w, N[:, :3], Vh) + fixo
                p, q3 = y[:n], y[n:].reshape(n, 3, 3)
                u = np.cross(q3[:, 1] - q3[:, 0], q3[:, 2] - q3[:, 0])
                d = ((p - (q3 * bar[:, :, None]).sum(1)) * u).sum(1) / np.maximum(np.linalg.norm(u, axis=1), 1e-9) * s
                r.append(np.clip(.003 - d, 0, .04) / .004 / math.sqrt(n) * por_cima_)
            for V3, w3, f3, n_, wm, fm, a_ in faces:
                y = np.einsum("nkj,jab,nkb->nka", w3, N[:, :3], V3) + f3
                u = np.cross(y[:, 1] - y[:, 0], y[:, 2] - y[:, 0])
                d = np.einsum("nj,jab,nb->na", wm, N[:, :3, :3], n_) + fm
                r.append(np.maximum(.35 - (u * d).sum(1) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(d, axis=1), 1e-9), 0) * a_ * avesso)
            y = Y[0]
            l_ = np.linalg.norm(y[ar0[:, 0]] - y[ar0[:, 1]], axis=1) / L0
            n = math.sqrt(len(L0))
            r += [np.maximum(l_ - 1.06, 0) / .05 / n * 2, np.maximum(.45 - l_, 0) / .1 / n]
            if ant is not None:
                x1 = np.concatenate([Gi.from_matrix(Gi.from_rotvec(x[:, :3]).as_matrix() @ base @ np.swapaxes(ant[0], 1, 2)).as_rotvec(), x[:, 3:] - ant[1]], 1)
                r.append(x1.ravel() * 1.2)
            return np.concatenate(r)
        x0 = np.c_[X[t] * 0]
        if ant is not None:
            x0 = np.concatenate([Gi.from_matrix(ant[0] @ np.swapaxes(base, 1, 2)).as_rotvec() * .5, ant[1]], 1)
        s = least_squares(erro, x0.ravel(), max_nfev=14, xtol=1e-3, ftol=2e-3)
        x = s.x.reshape(nF, 6)
        ant = (Gi.from_rotvec(x[:, :3]).as_matrix() @ base, x[:, 3:])
        B_[t], X[t] = ant[0], x
    B_[q1:], X[q1:] = B_[q1 - 1], X[q1 - 1]
    a = q0 - 1                                                                   # curva no tempo: sem tremer
    q_ = Gi.from_matrix(B_[a:].reshape(-1, 3, 3)).as_quat().reshape(T - a, nF, 4)
    for t in range(1, len(q_)):
        q_[t] *= np.where((q_[t] * q_[t - 1]).sum(-1, keepdims=True) < 0, -1, 1)
    q_ = gaussian_filter1d(q_, .55, axis=0, mode="nearest")
    B_[a:] = Gi.from_quat(q_.reshape(-1, 4)).as_matrix().reshape(-1, nF, 3, 3)
    X[a:, :, 3:] = gaussian_filter1d(X[a:, :, 3:], .55, axis=0, mode="nearest")
    w = suave(q0, q0 + entra, np.arange(1, T + 1.))
    for t in range(a, T):
        R0 = Gi.from_rotvec(X0[t, :, :3]).as_matrix()
        R = A.slerp(R0, B_[t], np.full(nF, w[t]))
        x = np.zeros((nF, 6))
        x[:, 3:] = X0[t, :, 3:] * (1 - w[t]) + X[t, :, 3:] * w[t]
        N = M[H][t] @ folhas(t, x, R)
        for j, o in enumerate(FOLHAS):
            M[o][t] = N[j]


def saia_da_queda(c, M, joelhos=(7, 17), tomba=(21, 34)):
    """Até ela dobrar os joelhos a saia é a da simulação; depois passa pelas duas poses de pano que o Modelador assentou, de joelhos e deitada (vistas da bacia), folha a folha:
    as de cima chegam primeiro, a barra vem atrás e ainda cede um nada quando bate."""
    if RASCUNHO:
        return
    H, q = M[P + "Hips"], np.arange(1, len(M[P + "Hips"]) + 1.)

    def meio(M):                                                                 # a média das duas coxas
        E, D = M[P + "LeftUpLeg"], M[P + "RightUpLeg"]
        u, _, v = np.linalg.svd((E + D)[..., :3, :3])
        x = (E + D) / 2
        return A.afim(u @ v, x[..., :3, 3])

    def perto(l, k=.6):                                                          # entre a bacia e a coxa: a folha não espeta quando a coxa abre
        def f(M):
            a, b = M[P + "Hips"], M[P + l + "UpLeg"]
            R, j = A.slerp(a[:, :3, :3], b[:, :3, :3], np.full(len(a), k)), c.m.cab[P + l + "UpLeg"]
            return A.afim(R, A.apl(a, j)[:, 0] - vez(R, np.broadcast_to(j, (len(a), 3))))
        return f
    com = {"FE": perto("Left"), "FD": perto("Right"), "F": meio, "FF": meio, "T": lambda M: M[P + "Hips"], "TT": lambda M: M[P + "Hips"]}
    deita_ = {o: x[-1:].copy() for o, x in M.items()}
    for o in FOLHAS:
        deita_[o] = H[-1:] @ np.linalg.inv(c.prov["deitada"][P + "Hips"]) @ c.prov["deitada"][o]
    vira_ = lambda o, g: H[-1, :3, :3] @ A.rot(np.array([g], float))[0] @ H[-1, :3, :3].T  # noqa: E731
    for o, g in (("sec_saia_FE", (-10, 0, 0)), ("sec_saia_FD", (0, -3, 0))):     # a barra de baixo recolhe-se à curva da saia; a de cima desce mais sobre as meias
        R, p = vira_(o, g), A.apl(deita_[o], c.m.cab[o])[0, 0]
        deita_[o] = A.afim(R[None], (p - R @ p)[None]) @ deita_[o]
    for o in (*c.f.saia["cima"], *c.f.saia["baixo"]):
        n_ = o.split("_")[-1]
        d = {"FE": 1.5, "FD": 0, "F": .5, "T": 1., "FF": 2.5, "TT": 3.}[n_]
        iH = np.linalg.inv(H)
        L, g = iH @ M[o], com[n_]                                                # a da frente vai com a coxa, a de trás com a bacia
        for N_, (a, b) in ((c.prov["ajoelhada"], joelhos), (deita_, tomba)):
            X_ = iH @ g(M) @ np.linalg.inv(g(N_)) @ N_[o]
            w = suave(a + d, b + d, q)
            k_ = c.m.cab[o]
            p, x = A.apl(L, k_)[:, 0], A.apl(X_, k_)[:, 0]
            Q = c.m.rest[o][:3, :3]                                              # a escala da simulação vai a 1 com o mesmo peso
            B = L[:, :3, :3] @ Q
            S = np.linalg.norm(B, axis=1)
            U = np.linalg.svd(B / S[:, None])
            R = A.slerp(U[0] @ U[2], X_[:, :3, :3] @ Q, w)
            G = R * np.exp(np.log(S) * (1 - w[:, None]))[:, None] @ Q.T
            L = A.afim(G, p * (1 - w[:, None]) + x * w[:, None] - vez(G, np.broadcast_to(k_, (len(q), 3))))
        M[o] = H @ L
    pousa_saia(c, M)
    F = {o: x.copy() for o, x in M.items()}                                      # deitada: solta o pano e volta a apertá-lo, até as dobras viradas se desfazerem
    for avesso, cima in ((0, 2), (100, 6), (100, 6), (100, 6), (100, 6)):
        pousa_saia(c, F, 36, 39, .01, avesso, cima)
    pousa_saia(c, M, 25, entra=14, alvo=F)


CAIU = (.12, -.04)                                                              # onde a bacia fica (m)


def _pano_da_queda(n):
    return dict(mole=suave(18, 32, n), lado=36, freia=46, veste=14 * suave(11, 18, n) * (1 - .93 * suave(19, 27, n)),
                k=dict(LA["k"], toca=100000., chao=200000., lim_d=.10, lim_e=(-1.2, .25), desl=150., escala_armado=.5, estica=7000., prega=600.),
                depois=(suave(19, 29, n), dict(lim_d=.20, lim_e=(-1., .6), desl=40., estica=2500., prega=120.)))


# ==========================================================================
# O avental por cima da saia: acerto da malha, só no ficheiro que sai
# ==========================================================================
MARGEM, RECUO = .060, .018


def _beira(m, topo=9., so_lado=False):
    """função que dá a distância (m) de um ponto à beira do avental na T-pose, sem a parte cosida à cinta; `so_lado`: só as duas ourelas"""
    from collections import Counter
    solda = {}
    t = np.array([solda.setdefault(tuple(np.round(p, 4)), len(solda)) for p in m.V[m.tris("avental").ravel()]]).reshape(-1, 3)
    pt = np.array(list(solda))
    n = Counter(tuple(sorted((f[a], f[b]))) for f in t for a, b in ((0, 1), (1, 2), (2, 0)))
    s = [(pt[i], pt[j]) for (i, j), k in n.items() if k == 1 and min(pt[i][2], pt[j][2]) < topo]
    if so_lado:
        s = [(i, j) for i, j in s if abs(i[2] - j[2]) > abs(i[0] - j[0])]
    a, b = np.array(s).transpose(1, 0, 2)

    def dist(q):
        u = np.clip(((q - a) * (b - a)).sum(1) / ((b - a) ** 2).sum(1), 0, 1)
        return float(np.linalg.norm(a + u[:, None] * (b - a) - q, axis=1).min())
    return dist


def cobertura(m, fundo=.045, topo=.90):
    """{vértice da saia: distância (m) entre o ponto do avental que lhe fica em frente e a beira de lado ou de baixo}; −1 onde não há avental. Na T-pose."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    dist, fa = _beira(m, topo), m.tris("avental")
    arv, r = BVHTree.FromPolygons(m.V.tolist(), fa.tolist()), {}
    for v in m.verts("saia"):
        p = Vector(m.V[v])
        fora = Vector((p.x, p.y + .02, 0)).normalized()
        h = arv.ray_cast(p - fora * .01, fora, fundo + .01)
        h = h if h[0] is not None else arv.find_nearest(p, fundo)
        if h[0] is None:
            r[int(v)] = -1.
            continue
        r[int(v)] = dist(np.array(h[0]))
    return r


def acerta_avental(m):
    """O avental deixa de ser furado pela saia. Três passos: o avental leva os pesos do ponto da saia que tem por baixo, menos na ourela; a saia tapada recua até `RECUO` para dentro, a crescer a partir da ourela;
    e saem os triângulos da saia tapados a mais de `MARGEM` das beiras. O avental não muda de forma, e UV, material e ossos ficam iguais."""
    import bmesh
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    ob, d, fs, ourela = m.ob, cobertura(m), m.tris("saia"), _beira(m, so_lado=True)
    arv, novos = BVHTree.FromPolygons(m.V.tolist(), fs.tolist()), {}
    for v in m.verts("avental", "avental_beirada"):
        p = Vector(m.V[v])
        fora = Vector((p.x, p.y + .02, 0)).normalized()
        h = arv.ray_cast(p + fora * .004, -fora, .045)
        h = h if h[0] is not None else arv.find_nearest(p, .045)
        if h[0] is None:
            continue
        t = fs[h[2]]
        w = np.linalg.lstsq(np.r_[m.V[t].T, [[1.] * 3]], np.r_[np.array(h[0]), 1.], rcond=None)[0].clip(0)
        x = (m.W[t] * (w / w.sum())[:, None]).sum(0)
        k = float(np.clip(ourela(m.V[v]) / .060, 0, 1))                                      # na ourela ficam os pesos que tinha, para ela não entrar pela prega
        x = k * x + (1 - k) * m.W[v]
        x[np.argsort(-x)[4:]] = 0
        novos[int(v)] = x / x.sum()
    for v, x in novos.items():
        for g in list(ob.data.vertices[v].groups):
            ob.vertex_groups[g.group].remove([v])
        for i in np.nonzero(x)[0]:
            ob.vertex_groups[m.ossos[i]].add([v], float(x[i]), "REPLACE")
    rec = 0
    for v, x in d.items():
        if x < 0:
            continue
        k = float(np.clip((.82 - m.V[v, 2]) / .08, 0, 1))                                     # junto à cinta recua logo na ourela; daí para baixo só a 60 mm dela, senão via-se por trás
        s = float(np.clip((x + .012 - k * .072) / (.025 + k * .015), 0, 1)) * RECUO
        if s:
            rec += 1
            p = ob.data.vertices[v].co
            p -= Vector((p.x, p.y + .02, 0)).normalized() * s
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    n = sum(len(f.verts) - 2 for f in bm.faces)
    sai = [f for f in bm.faces if all(d.get(v.index, -1) >= MARGEM for v in f.verts)]
    bmesh.ops.delete(bm, geom=sai, context="FACES")
    r = sum(len(f.verts) - 2 for f in bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    print(f"  avental ({m.versao}): {len(novos)} vértices com os pesos da saia, {rec} da saia recuados, {n - r} triângulos tapados fora: {n} -> {r}")


def exportar(ficha, trab, mapas, destino, versao):
    """O exportar comum, com o avental acertado antes de entrarem as ações."""
    antes = A.acoes_no_esqueleto

    def com_avental(f, m, t):
        acerta_avental(m)
        antes(f, m, t)
    A.acoes_no_esqueleto = com_avental
    try:
        A_exportar(ficha, trab, mapas, destino, versao)
    finally:
        A.acoes_no_esqueleto = antes


A_exportar, A.exportar = A.exportar, exportar


# ==========================================================================
# Ficha
# ==========================================================================
def grupos():
    E = PZ.EIXOS
    p = lambda n, w=9.0, **k: A.Painel("sec_saia_" + n, E["sec_saia_" + n], PZ.TETO["sec_saia_" + n], w=w, lado=k.pop("lado", 5), **k)  # noqa: E731
    return [A.Grupo([p("FE", coxa="Left", copia=.5), p("FD", coxa="Right", copia=.5), p("F", lado=4), p("T", lado=4)], SAIA, PERNAS, .006, alav=.06),
            A.Grupo([p("FF", 8.0, volta=True), p("TT", 8.0, volta=True)], SAIA, PERNAS, .006, alav=.06)]


TRONCO = ("saia_corpo", "saia_cintura", "avental", "fita")
FICHA = A.Ficha(
    slug="elvira-moreiras", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PZ.RAIO, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL, base_extra=base_extra, montado=montado, props=("sec_arma", "sec_rodilha"), cena=Cena, resumo=resumo,
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": bater, "hit": apanhar, "death": cair, "alert": avistar},
    obst={"Head": ("cabeca", "lenco", "rodilha"), "Spine2": TRONCO, "Spine1": TRONCO, "Hips": ("saia_cintura", "saia", "avental", "fita")}, obst_alto={"Spine2": ("saia_corpo",), "Spine1": ("saia_corpo",)}, r_alto=.055, r_ante=.044, r_mao=.036,
    polegares={"Right": "abraca", "Left": "abraca"},
    op={"Right": dict(torce=58, dobra=40, lat=(4, 70), humano=4), "Left": dict(torce=58, dobra=44, lat=(4, 75), humano=4)},
    grupos=grupos, brisa=lambda T: np.c_[onda(T, (1, .25, .1), (3, .15, .4)), onda(T, (1, .25, 0), (2, .15, .2)), np.zeros(T)],
    sem_mao=lambda n, T: LIVRE[n], dedos_leve=.2,
    quadro={n: (2.3, (-.08, -.10, .95)) for n in ("idle-loop", "walk-loop", "run-loop", "hit")} | {"attack": (3.2, (-.05, -.35, .95)), "alert": (2.8, (-.08, -.10, 1.15)), "death": (3.0, (0, 0, .70))},
    poses_rig=[("idle-loop", 1), ("idle-loop", 20), ("walk-loop", 7), ("run-loop", 5), ("attack", 14), ("attack", 20), ("hit", 4), ("alert", 14), ("death", 20), ("death", 66)],
    saia=dict(cima=PE.SAIA[:3] + ["sec_saia_T"], baixo=["sec_saia_FF", "sec_saia_TT"], pano=["saia", "saia_avesso", "avental", "avental_beirada"], toca=SAIA, pernas=PERNAS, coxa=.095, joelho=.066, quadril=.125, folga=.012),
    medir=dict(apoios={}, arma=["vassoura"], pano=["saia", "saia_avesso", "avental", "avental_beirada", "fita", "lenco_ponta", "forro"], mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "cabelo", "gola", "mao_E", "mao_D", "manga_E", "manga_D", "rolo_E", "rolo_D", "saia_corpo", "saia_cintura", "saia", "avental", "fita", "lenco", "lenco_barra", "lenco_no", "lenco_ponta", "rodilha", "meia_E", "meia_D", "sapato_E", "sapato_D"],
               pares={"braco_roupa": (["mao_E", "mao_D", "rolo_E", "rolo_D"], ["saia_corpo", "saia_cintura", "saia", "avental"]), "rodilha_cabeca": (["rodilha"], ["cabeca", "lenco"])}, cobre={"perna_saia": (PERNAS, SAIA), "saia_avental": (["saia"], ["avental"])}))


def saltos(trab, nomes):
    """Quanto anda cada junta, a vassoura, a rodilha e a saia de um quadro para o outro (mm), na malha leve."""
    m = A.Modelo(trab, "leve")
    J = {"bacia": "Hips", "cabeça": "Head", "joelho E": "LeftLeg", "joelho D": "RightLeg", "pé E": "LeftFoot", "pé D": "RightFoot", "cotovelo E": "LeftForeArm", "cotovelo D": "RightForeArm", "mão E": "LeftHand", "mão D": "RightHand"}
    for n in nomes or A.ordem(FICHA):
        M = A.ler(trab, n)
        t = []
        for k, o in J.items():
            d = np.linalg.norm(np.diff(A.apl(M[P + o], m.cab[P + o])[:, 0], axis=0), axis=1) * 1000
            t.append(f"{k} {d.max():.0f}@{d.argmax() + 1}")
        for k in ("vassoura", "rodilha", "saia", "avental"):
            d = np.linalg.norm(np.diff(m.pele_lote(M, m.verts(k)), axis=0), axis=2).max(1) * 1000
            t.append(f"{k} {d.max():.0f}@{d.argmax() + 1}")
        e = max(np.abs(M[o][0] - M[o][-1]).max() for o in M)
        print(f"[{n}] " + "  ".join(t) + f"  volta {e * 1000:.3f}")


def contorno(trab, nomes, escala=100):
    """Quanto muda o contorno contra o quadro 1, visto a 42 graus, na malha leve, e quanto anda a cabeça."""
    from PIL import Image, ImageDraw
    m = A.Modelo(trab, "leve")
    for n in nomes or ("hit",):
        M = A.ler(trab, n)
        V = [m.pele(M, q) for q in range(len(M[P + "Hips"]))]
        print(f"[{n}]")
        for nome, az in (("frente", 0), ("lado direito", -90), ("lado esquerdo", 90), ("costas", 180), ("diagonal", 45), ("outra diagonal", -45)):
            a, e = np.radians(az), np.radians(42)
            r = np.array([np.cos(a), np.sin(a), 0])
            u = np.cross(np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]), r)
            k = []
            for v in V:
                xy = np.stack([v @ r * escala + 250, 300 - v @ u * escala], 1)
                im = Image.new("1", (500, 500))
                d = ImageDraw.Draw(im)
                for t in m.F:
                    d.polygon([tuple(xy[i]) for i in t], fill=1)
                k.append(np.array(im))
            y = [int(round((k[0] ^ z).sum() / k[0].sum() * 100)) for z in k]
            print(f"   {nome}: {max(y)}% no {int(np.argmax(y)) + 1}", y)
        h = A.apl(M[P + "Head"], m.cab[P + "Head"])[:, 0]
        print("   cabeça (mm)", np.round(np.linalg.norm(h - h[0], axis=1) * 1000).astype(int).tolist())


A.GIFS = [(n, v) for n in FICHA.acoes for v in ("34", "alto")]
A.VISTA["34"] = (90, 8)                                                         # aqui o GIF sem sufixo é visto de lado, do lado esquerdo dela
A.VISTA["alto"] = (20, 42)                                                      # a câmera do jogo: 42 graus abaixo da horizontal

if __name__ == "__main__":
    if sys.argv[1:2] == ["saltos"]:
        saltos(sys.argv[2], sys.argv[3:])
    elif sys.argv[1:2] == ["contorno"]:
        contorno(sys.argv[2], sys.argv[3:])
    else:
        A.principal(FICHA, sys.argv[1:])
