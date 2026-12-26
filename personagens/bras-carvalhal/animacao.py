"""Animações do Brás (setor Animador): sete ações a 30 fps, iguais nas duas versões. Código comum em ../camponeses/comum/animacao.py.

    python3 personagens/bras-carvalhal/animacao.py base TRAB                   # malha do modelo.py, sem exportar
    ... animacao.py resolver TRAB [ação ...]                                   # calcula as poses (TRAB/<ação>.npz)
    ... animacao.py bracos TRAB [ação ...]                                     # ombro, cotovelo e punho dentro do alcance humano
    ... animacao.py medir TRAB [ação ...]                                      # régua em todos os quadros, nas duas versões
    ... animacao.py saltos TRAB [ação ...]                                     # quanto cada junta, o pau, o cesto e a túnica andam por quadro
    ... animacao.py contorno TRAB [ação ...]                                   # quanto muda o contorno a 42 graus, na leve
    ... animacao.py exportar TRAB MAPAS DESTINO                                # .glb e .fbx, cheia e leve, com as ações
    ... animacao.py gifs DESTINO TMP [ação ...]                                # animacoes/*.gif, do .glb final: de lado e a 42 graus (_alto)
    ... animacao.py imagens DESTINO TMP                                        # rig_teste.png, do .glb final
    ... animacao.py prova TRAB ação 1,8,18 35/12,90/8 saida.png [versao]       # folha de revisão

O pau é a "arma" da biblioteca comum: a direita a 250 mm da ponta lisa e a esquerda a 640, sempre. O cesto (`sec_cesto`) é um peso preso às
costas por uma mola curta (`cesto`); o que a mola não faz (salto, chão) entra pelos canais `cesR` (graus) e `cesP` (m), nos eixos do peito.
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
from comum import animacao as A, articulado as AR, pouso  # noqa: E402
from comum.animacao import P, Canais, onda, passada, quat, suave, tr, vez  # noqa: E402

PROVADAS = ("parada", "correia", "corrida", "sentado", "deitado")


def pega(s):
    """Ponto do eixo do pau a s mm da ponta lisa, no referencial dele (m)."""
    s = np.atleast_1d(s).astype(float)
    return np.c_[np.zeros((len(s), 2)), (s - PZ.S_DIR) / 1000]


def base_extra(c):
    """O pau na T-pose, no referencial de quem o fez, e as poses provadas pelo Modelador."""
    d = {"arma0": np.array(c.pau0)}
    for k in PROVADAS:
        ps, _ = PZ.POSES[k](c)
        d |= {f"P_{k}|{o}": ps.delta(o) for o in ps.n}
    return d


def dedos(d, polegar=(0, 0, 0)):
    """Postura solta da mão: três dobras por dedo e o polegar."""
    return [float(x) for n in A.Corpo.NOMES for x in d[n]] + [float(x) for x in polegar]


PUNHO = dedos(PZ.PUNHO, (-20, 40, 50))
SOLTA = dedos(PZ.SOLTA, (6, -8, 0))
ABERTA = dedos({"Index": (2, 8, 4), "Middle": (4, 10, 6), "Ring": (8, 14, 8), "Pinky": (12, 18, 10)}, (0, -8, 4))
MOLE = dedos({"Index": (7, 13, 8), "Middle": (9, 14, 8), "Ring": (9, 15, 9), "Pinky": (8, 14, 9)}, (2, -4, 4))
PALMA0, D0 = np.array(PZ.PARADA[0]) / 1000, A.nrm(np.array(PZ.PARADA[1], float))
# parado, a cara vai virada para a direita dele e um pouco baixa: olha para quem manda, e tira o pau da frente dos olhos
PARADO = dict(quadril=(0, .030, -.012), sp0=(2.8, 0, 0), sp1=(2.8, 0, 0), sp2=(2.4, 0, 0), pesc=(-2.5, 0, -5.), cabeca=(-3.0, 0, -10.), peL=(.130, -.085), peR=(-.130, .075), girL=8, girR=16,
              pegaR=250, pegaL=640, segue=1, cesR=(0, 0, 0), cesP=(0, 0, 0))
VEL = {"walk-loop": 1.11, "run-loop": 2.16}
SAIA, PERNAS = ["tunica_saia", "avental"], ["calca_E", "calca_D", "sapato_E", "sapato_D"]
LIVRE = {}
RASCUNHO = "SEM_PANO" in os.environ


# ==========================================================================
# Pau e mãos
# ==========================================================================
def curto(a, b):
    """Giro mais curto de a para b (3, 3)."""
    a, b = A.nrm(np.asarray(a, float)), A.nrm(np.asarray(b, float))
    v = np.cross(a, b)
    n = np.linalg.norm(v)
    return np.eye(3) if n < 1e-9 else A.eixo_ang((v / n)[None], np.array([math.degrees(math.atan2(n, a @ b))]))[0]


def pau(C, *ks):
    """(quadro, palma direita (m), da ponta lisa para o encaixe). None = parado. Tudo no mundo: `segue` a 0."""
    pq, pp = C.padrao["arma_q"], C.padrao["arma_p"]
    R0 = A.de_quat(pq)
    qs, ps, ant = [], [], pq
    for k in ks:
        q = pq if k[1] is None else quat((curto(R0[:, 2], k[2]) @ R0)[None])[0]
        q = -q if q @ ant < 0 else q
        ant = q
        qs.append((k[0], q)), ps.append((k[0], pp if k[1] is None else np.array(k[1], float)))
    C.chaves("arma_q", *qs), C.chaves("arma_p", *ps)


def na_correia(c):
    """A esquerda na correia do peito, como o Modelador a provou: (palma, dedos, normal), com o peito parado."""
    H = c.base[f"P_correia|{P}LeftHand"]
    return H[:3, :3] @ c.K.palma["Left"] + H[:3, 3], H[:3, 0], -H[:3, 2]


def livre(C, k, *ks):
    """1 = mão fora do pau. Chaves (quadro, valor)."""
    C["livre" + k] = C.curva(*ks)[:, None]
    C["mao_peso" + k] = C["livre" + k].copy()


def solta(C, k, *ks):
    C["solta" + k] = C.curva(*ks)[:, None]


def chega(c, C, ate=.996):
    """O pé no chão manda: onde falta perna, a bacia desce."""
    for _ in range(5):
        r = c.corpo(C)[2]
        f = np.maximum(r["Left"]["perna"], r["Right"]["perna"]) - ate
        if f.max() < 1e-4:
            break
        C["quadril"][:, 2] -= A.envelope(np.maximum(f, 0) * 1.0, 1, 1.0, bool(C.ciclos))
    print("   perna: falta %.1f / %.1f; joelhos até %.0f / %.0f; bacia %.0f a %.0f" % (r["Left"]["falta_pe"].max(), r["Right"]["falta_pe"].max(), r["Left"]["joelho"].max(), r["Right"]["joelho"].max(), C["quadril"][:, 2].min() * 1000, C["quadril"][:, 2].max() * 1000))


# ==========================================================================
# Cesto: peso numa mola curta, às costas
# ==========================================================================
MOLA = dict(w=22., z=.34, gira=.55, sobe=.50, teto_x=(-.6, 5.), teto_y=4.0, teto_z=.030)


def cesto(c, M, C):
    """`sec_cesto`: chega atrasado ao que o peito faz. Tomba para os lados e para trás e salta nas correias; `cesR` e `cesP` somam-se. O cesto nunca entra nas costas."""
    T, piv, ciclo = C.T, c.m.cab["sec_cesto"], bool(C.ciclos) or C.T == 84 and not hasattr(C, "_acao")
    S = M[P + "Spine2"]
    cm = piv + [0, .14, -.18]                                                    # centro do cesto
    x = A.apl(S, cm)[:, 0]
    n = T - 1
    if ciclo:
        ac = (np.roll(x[:-1], -1, 0) - 2 * x[:-1] + np.roll(x[:-1], 1, 0)) * A.FPS ** 2
        ac = np.concatenate([ac, ac[:1]])
    else:
        ac = np.zeros((T, 3))
        ac[1:-1] = (x[2:] - 2 * x[1:-1] + x[:-2]) * A.FPS ** 2
        ac[0] = 0
    ac = np.clip(A.gauss(ac, .7, ciclo), -40, 40)
    a = vez(tr(S[:, :3, :3]), ac)                                                # visto do peito
    # x: a base do cesto vai para trás quando o peito trava para a frente; y: tomba de lado; z: salta
    f = np.c_[a[:, 1] / .18 * MOLA["gira"], -a[:, 0] / .18 * MOLA["gira"], -a[:, 2] * MOLA["sobe"]]
    w, z, h = MOLA["w"], MOLA["z"], 1 / A.FPS / 8
    p, v, out = np.zeros(3), np.zeros(3), np.zeros((T, 3))
    lim = np.array([[math.radians(MOLA["teto_x"][0]), math.radians(MOLA["teto_x"][1])], [-math.radians(MOLA["teto_y"]), math.radians(MOLA["teto_y"])], [-.008, MOLA["teto_z"]]])
    seq = [t for _ in range(5) for t in range(n)] if ciclo else range(n)
    for t in seq:
        for s in range(8):
            u = (s + 1) / 8
            v = v + (f[t] * (1 - u) + f[t + 1] * u - w * w * p - 2 * z * w * v) * h
            p = p + v * h
            fora = (p < lim[:, 0]) | (p > lim[:, 1])
            v[fora] *= -.25
            p = np.clip(p, lim[:, 0], lim[:, 1])
        out[t + 1] = p
    if ciclo:
        out[0] = out[-1]
    elif not getattr(C, "fica", False):                                          # volta ao que ele é no idle-loop
        q = np.arange(T)
        out = out * (1 - suave(T - 8, T - 1, q))[:, None]
    if hasattr(c, "ces_idle") and not ciclo:
        q, I = np.arange(T), c.ces_idle
        k = 1 - suave(0, 4, q) + (0 if getattr(C, "fica", False) else suave(T - 8, T - 1, q))
        out = out + k[:, None] * I[np.where(q < T / 2, q % (len(I) - 1), (q - (T - 1)) % (len(I) - 1))]
    elif ciclo and not hasattr(c, "ces_idle"):
        c.ces_idle = out
    C.ces = out
    R = A.rot(np.degrees(np.c_[out[:, 0], out[:, 1], 0 * out[:, 0]]) + C["cesR"])
    d = np.c_[0 * out[:, 0], .10 * np.maximum(out[:, 2], 0), out[:, 2]] + C["cesP"]
    M["sec_cesto"] = S @ A.afim(R, piv - vez(R, np.broadcast_to(piv, (T, 3))) + d)


CADEIA = ("Shoulder", "Arm", "ForeArm", "Hand")


def por_juntas(c, M, C):
    """`C.juntas` = {lado: [(quadro, pose provada ou None)]}: entre poses o braço vai de junta em junta, não por um caminho da mão. None = o que o cálculo da pega deu."""
    for l, ks in getattr(C, "juntas", {}).items():
        q, T = np.arange(1, C.T + 1, dtype=float), C.T
        H0, pais = M[P + l + "Hand"].copy(), [P + "Spine2"] + [P + l + k for k in CADEIA[:-1]]
        antes = {n: M[n].copy() for n in pais}
        for j, (k, pai) in enumerate(zip(CADEIA, pais)):
            n = P + l + k
            da = lambda tag: tr(antes[pai][:, :3, :3]) @ M[n][:, :3, :3] if tag is None else np.broadcast_to(c.base[f"P_{tag}|{pai}"][:3, :3].T @ c.base[f"P_{tag}|{n}"][:3, :3], (T, 3, 3))  # noqa: E731, B023
            L = da(ks[0][1]).copy()
            for (a, _), (b, t2) in zip(ks, ks[1:]):
                w = suave(a + .35 * j * min(1, (b - a) / 6), b, q)               # o ombro sai primeiro, a mão por último
                L = np.where((q > a)[:, None, None], A.slerp(L, da(t2), w), L)
            R = M[pai][:, :3, :3] @ L
            o = A.apl(M[pai], c.m.cab[n])[:, 0]
            M[n] = A.afim(R, o - vez(R, c.m.cab[n]))
        G = M[P + l + "Hand"] @ np.linalg.inv(H0)
        for n in c.m.ossos:
            if n.startswith(P + l + "Hand") and n != P + l + "Hand":
                M[n] = G @ M[n]


def montado(c, M, C):
    por_juntas(c, M, C)
    if hasattr(C, "solto"):
        AR.aplicar(c, M, C)
    cesto(c, M, C)
    if hasattr(C, "depois"):
        C.depois(c, M, C)


def folha_na_coxa(c, M, osso, coxa, w, solta=0.):
    """A folha `osso` pousa na coxa: vira-se para onde a coxa aponta, `solta` graus mais caída. `w` (T,): 0 a 1.
    Sem isto, com a bacia torcida e o pé preso, o cálculo que tapa a perna abre a folha para a frente quando a coxa foge para o lado."""
    H, p = M[P + "Hips"], c.m.cab[osso]
    d = vez(tr(H[:, :3, :3]) @ M[P + coxa + "UpLeg"][:, :3, :3], np.array([0, 0, -1.]))
    R = A.slerp(M[osso][:, :3, :3], H[:, :3, :3] @ np.stack([A.rot(np.array([[solta, 0, 0]], float))[0] @ curto((0, 0, -1), x) for x in d]), w)
    M[osso] = A.afim(R, A.apl(M[osso], p)[:, 0] - vez(R, np.broadcast_to(p, (len(R), 3))))


def fim(c, C, nome, perna=.007, coxa=(), **kw):
    """Remata uma ação que não é ciclo. `coxa`: folhas da saia que pousam na coxa, ver `folha_na_coxa`."""
    C._acao = True
    chega(c, C)
    LIVRE[nome] = {"Left": C["livreL"][:, 0].copy(), "Right": C["livreR"][:, 0].copy()}
    k = dict(entra=3, sai=4, sai_panos=6, entra_panos=3, humano=4, liso=9, lat=(-60, 90), solto=np.array([110., 14, 80]), dobra=48, largo="LR")
    k.update(kw)
    M, rel = c.acao(C, **k)
    for x in () if RASCUNHO else coxa:
        folha_na_coxa(c, M, *x)
    n = np.arange(C.T)
    avental_por_cima(c, M, peso=suave(0, 3, n) * (1 - suave(C.T - 1 - k["sai_panos"], C.T - 1, n)), perna=perna)
    return M, rel


def fim_ciclo(c, C, **kw):
    M, rel = c.ciclo(C, humano=4, **kw)
    avental_por_cima(c, M, ciclo=True)
    return M, rel


FRENTE = ("sec_saia_FE", "sec_saia_FD", "sec_saia_F")


def _camadas(c):
    """Pontos do avental e da túnica (com os pesos deles) nas duas versões, para `avental_por_cima`."""
    if not hasattr(c, "camadas"):
        c.camadas = []
        for m, na, nt in ((c.m, 2, 1), (c.leve, 5, 5)):
            ft = m.tris("tunica_saia")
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
    """(T,) quanto a túnica passa à frente do avental (mm), no pior ponto, na cheia e na leve."""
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
    """O avental e a túnica têm pesos um pouco diferentes: quando uma folha da saia abre mais do que a vizinha, a túnica fura-o. Aqui as três folhas da frente acertam-se
    entre si (poucos graus e milímetros, liso no tempo) até a túnica ficar por baixo do avental, sem a perna furar a túnica. Não mexe em pesos nem malha."""
    if RASCUNHO:
        return
    T, J, br = len(M[P + "Hips"]), 3, .25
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
        f = m.tris("calca_E", "calca_D")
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
        for (m, io, Va, Wa, Na, ft, Vt, Wt), calca in zip(_camadas(c), pernas):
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
                        h = calca[t].find_nearest(q, .040)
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
    print(f"   avental por cima: a túnica passava {antes[0]:.0f} / {antes[1]:.0f} mm, passa {d[0].max():.1f}@{d[0].argmax() + 1} / {d[1].max():.1f}@{d[1].argmax() + 1}; as folhas andam até {np.linalg.norm(x[..., :3], axis=-1).max() * 1000:.0f} mm e {np.degrees(np.linalg.norm(x[..., 3:], axis=-1).max() / br):.0f} graus")


# ==========================================================================
# Ações
# ==========================================================================
def idle(c):
    """Meio passo atrás, com o pau como carga. Respira pelos ombros, que é onde o peso está; do 34 ao 54 a esquerda larga o pau, puxa a correia do cesto e volta."""
    T = 84
    C = Canais(T, c.f.parado)
    z, ar = np.zeros(T), onda(T, (2, 1, -.22))
    C.soma("quadril", np.c_[onda(T, (1, .006, .05)), onda(T, (1, .003, .2)), -.0015 + .0012 * ar])
    C.soma("quadril_r", np.c_[-.2 * ar, onda(T, (1, -.6, .05)), onda(T, (1, .5, .1))])
    C.soma("sp0", np.c_[-.4 * ar, onda(T, (1, .4, .02)), z])
    C.soma("sp1", np.c_[-1.0 * onda(T, (2, 1, -.25)), onda(T, (1, .3, 0)), z])
    C.soma("sp2", np.c_[-.8 * onda(T, (2, 1, -.28)), z, onda(T, (1, -.4, .05))])
    C.soma("ombL", np.c_[z, -1.3 * onda(T, (2, 1, -.30)), z])
    C.soma("ombR", np.c_[z, 1.3 * onda(T, (2, 1, -.30)), z])
    olha = C.curva((1, 0), (10, 0), (15, 1), (26, 1), (33, 0), (57, 0), (62, 1), (72, 1), (80, 0), (T, 0))      # espreita quem manda, duas vezes
    C.soma("pesc", np.c_[.6 * onda(T, (2, 1, -.32)) - 1.0 * olha, z, -4.0 * olha])
    C.soma("cabeca", np.c_[.4 * onda(T, (2, 1, -.36)) - 2.0 * olha, z, -7.0 * olha])
    m = C.curva((1, 0), (33, 0), (39, 1), (49, 1), (55, 0), (T, 0))
    puxa = C.curva((1, 0), (39.5, 0), (42, 1), (45, .5), (47, .8), (50, 0), (T, 0))
    p, d, n = na_correia(c)
    C["maoL"] = np.tile(p, (T, 1)) + puxa[:, None] * [0, -.014, -.012] + (np.sin(np.pi * m) ** 2)[:, None] * [0, -.030, 0]
    C["dedL"], C["palL"] = np.tile(d, (T, 1)), np.tile(n, (T, 1))
    C["mao_deL"] = np.tile(np.array(PUNHO), (T, 1))
    C["livreL"] = m[:, None]
    C["mao_pesoL"] = C.curva((1, 0), (34, 0), (40, 1), (48, 1), (54, 0), (T, 0))[:, None]
    solta(C, "L", (1, 0), (32, 0), (35, 26), (38, 0), (50, 0), (52.5, 26), (56, 0), (T, 0))
    C.soma("arma_p", np.c_[z, z, -.034 * C.curva((1, 0), (34, 0), (41, 1), (47, 1), (55, 0), (T, 0))])
    C.soma("ombL", np.c_[z, -4 * puxa, 3 * puxa])
    C.soma("sp2", np.c_[z, z, 1.6 * puxa])
    C["cesP"] = np.c_[z, z, .010 * puxa - .004 * C.curva((1, 0), (47, 0), (51, 1), (56, 0), (T, 0))]
    LIVRE["idle-loop"] = {"Left": C["livreL"][:, 0].copy(), "Right": z}
    return C


def _bacia_do_ciclo(c, C, faixa=(-.060, .020), boa=5., media=-.016, liso=1.):
    """Num ciclo, a altura da bacia de cada quadro: a perna de apoio quase direita, sem nunca esticar de todo, e o sobe e desce liso."""
    from scipy.optimize import minimize
    T, z0 = C.T, C["quadril"].copy()
    g, J = np.arange(faixa[0], faixa[1] + 1e-6, .004), []
    for h in g:
        C["quadril"] = z0 + [0, 0, h]
        r = c.corpo(C)[2]
        j = 0.
        for l in ("Left", "Right"):
            j = j + (np.maximum(boa - r[l]["joelho"], 0) / 1.5) ** 2 + (r[l]["falta_pe"] / 1.0) ** 2 + (np.maximum(r[l]["perna"] - .996, 0) * 900) ** 2
        J.append(j + ((h - media) / .014) ** 2)
    J, t = np.array(J)[:, :-1], np.arange(T - 1)

    def f(x):
        x = np.clip(x, g[0], g[-1])
        i = np.clip(np.searchsorted(g, x) - 1, 0, len(g) - 2)
        u = (x - g[i]) / (g[i + 1] - g[i])
        y = np.roll(x, -1) - 2 * x + np.roll(x, 1)
        return (J[i, t] * (1 - u) + J[i + 1, t] * u).sum() + liso * ((y / .0018) ** 2).sum()
    x = minimize(f, A.gauss(np.r_[g[J.argmin(0)], g[J.argmin(0)][:1]], 2., True)[:-1], method="L-BFGS-B", options=dict(maxiter=300, maxfun=60000)).x
    x = np.clip(x, g[0], g[-1])
    C["quadril"] = z0 + np.c_[np.zeros((T, 2)), np.r_[x, x[:1]]]
    r = c.corpo(C)[2]
    print("   bacia (mm):", np.round(C["quadril"][:, 2] * 1000).astype(int).tolist(), "falta pé %.1f %.1f" % (r["Left"]["falta_pe"].max(), r["Right"]["falta_pe"].max()), "joelho até %.0f" % r["Left"]["joelho"].max())


def andar(c):
    """Passo curto de quem leva peso: tronco à frente, os pés não sobem muito; o cesto tomba para o lado do pé que apoia, sempre atrasado."""
    T = 29
    C, v = Canais(T, c.f.parado), VEL["walk-loop"]
    passada(C, "R", 0, v, .60, .010, -.100, .070, 10, -34, -42, fora=10, abre=.010)
    passada(C, "L", .5, v, .60, .010, .100, .070, 10, -34, -42, fora=8, abre=.010)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731               1 = um lado (direita no chão em .0-.6), 2 = cada passo
    C["quadril"] = np.c_[-.022 * k(1, .30), .004 * k(2, .1), z]
    C["quadril_r"] = np.c_[2 + .8 * k(2, .16), 2.6 * k(1, .27), 6.0 * k(1, .02)]
    C["sp0"] = np.c_[2.8 + .7 * k(2, .20), -1.6 * k(1, .28), -3.4 * k(1, .05)]
    C["sp1"] = np.c_[2.8 + .9 * k(2, .24), -1.5 * k(1, .30), -4.0 * k(1, .08)]
    C["sp2"] = np.c_[2.4 + .8 * k(2, .28), -.6 * k(1, .32), -3.0 * k(1, .11)]
    C["pesc"] = np.c_[-3.5 - 1.0 * k(2, .30), .5 * k(1, .34), -2 + 2.4 * k(1, .13)]
    C["cabeca"] = np.c_[-5.0 - 1.1 * k(2, .36), .5 * k(1, .38), -4 + 2.0 * k(1, .16)]
    C["ombL"] = np.c_[z, -1.6 * k(2, .32), 1.2 * k(1, .13)]
    C["ombR"] = np.c_[z, 1.6 * k(2, .32), 1.2 * k(1, .13)]
    C.soma("arma_p", np.c_[.006 * k(1, .3), -.020 + .008 * k(1, .10), -.012 - .008 * k(2, .26)])
    _bacia_do_ciclo(c, C)
    LIVRE["walk-loop"] = {"Left": z, "Right": z}
    return fim_ciclo(c, C, vento=np.tile([0, .8, 0.], (T, 1)))


def correr(c):
    """Corrida curta e pesada: o cesto bate-lhe nas costas e a esquerda segura a correia; o pau vai na direita, encaixe para cima, e balança pouco."""
    T = 21
    C, v = Canais(T, c.f.parado), VEL["run-loop"]
    passada(C, "R", 0, v, .40, .020, -.095, .150, 8, -40, -62, fora=8, abre=.012)
    passada(C, "L", .5, v, .40, .020, .095, .150, 8, -40, -62, fora=6, abre=.012)
    f = np.arange(T) / (T - 1)
    z = 0 * f
    k = lambda n, p: np.cos(2 * np.pi * (n * f - p))  # noqa: E731
    C["quadril"] = np.c_[-.016 * k(1, .22), -.010 + .008 * k(2, .1), z - .018 - .016 * k(2, .14)]
    C["quadril_r"] = np.c_[5 + 1.6 * k(2, .18), 3.0 * k(1, .20), 9 * k(1, .02)]
    C["sp0"] = np.c_[4 + 1.5 * k(2, .24), -1.6 * k(1, .20), -4.6 * k(1, .05)]
    C["sp1"] = np.c_[4 + 1.8 * k(2, .30), -1.5 * k(1, .23), -5.4 * k(1, .09)]
    C["sp2"] = np.c_[3 + 1.5 * k(2, .36), -.6 * k(1, .26), -4.2 * k(1, .13)]
    C["pesc"] = np.c_[-5 - 1.6 * k(2, .36), .6 * k(1, .3), 3.0 * k(1, .14)]
    C["cabeca"] = np.c_[-9 - 1.8 * k(2, .42), .6 * k(1, .34), 2.8 * k(1, .18)]
    C["ombL"] = np.c_[z, -3 - 2.2 * k(2, .32), 2.0 * k(1, .13)]
    C["ombR"] = np.c_[z, 1 + 2.2 * k(2, .32), 2.0 * k(1, .13)]
    Mp = c.base["P_corrida|sec_arma"] @ c.m.rest["sec_arma"]                     # como o Modelador o provou, no peito dele
    D = c.K.peito0 @ np.linalg.inv(c.base[f"P_corrida|{P}Spine2"])
    q0, p0 = D[:3, :3] @ Mp[:3, :3], D[:3, :3] @ Mp[:3, 3] + D[:3, 3]
    G = A.rot(np.c_[-3.5 * k(1, .14) + 2.0 * k(2, .30), z, z])
    C["arma_q"], C["arma_p"] = quat(G @ q0), p0 + np.c_[-.024 + .030 * k(1, .10), .026 * k(1, .10), -.014 * k(2, .28)]
    p, d, n = na_correia(c)
    C["maoL"] = p + np.c_[z, -.044 - .012 * k(1, .05), .004 * k(2, .36) + .006 * k(1, .05)]       # o punho fechado 3 a 6 cm à frente do peito, a ir e vir com a perna direita
    C["dedL"], C["palL"], C["mao_deL"] = np.tile(d, (T, 1)), np.tile(n, (T, 1)), np.tile(np.array(PUNHO), (T, 1))
    C["livreL"] = C["mao_pesoL"] = np.ones((T, 1))
    _bacia_do_ciclo(c, C, faixa=(-.05, .02), boa=10, media=-.012, liso=.4)
    LIVRE["run-loop"] = {"Left": np.ones(T), "Right": z}
    return fim_ciclo(c, C, vento=np.tile([0, 3.2, 0.], (T, 1)), lat={"Right": (0, 80), "Left": (0, 80)})


def bater(c):
    """attack: o pau sobe para o ombro esquerdo, a duas mãos, o corpo todo abre para esse lado, deita-se para trás e senta no pé esquerdo, que recuou: é o aviso. A bacia arranca dois quadros antes dos braços,
    o pé direito entra um passo comprido, o tronco destorce e cai, e o pau bate de cima, em diagonal, no ombro do outro. Ressalta; ele recua em dois passos."""
    T = 47
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (.012, .074, -.032)), (8, (.044, .132, -.072)), (17, (.056, .166, -.098)), (18.6, (.036, .070, -.066)), (20.3, (-.004, -.092, -.058)), (22, (-.040, -.232, -.092)), (23, (-.044, -.252, -.108)), (26, (-.043, -.248, -.104)), (31, (-.030, -.150, -.062)), (36, (-.012, .030, -.030)), (41, (.0, .040, -.018)), (44.5, None), (T, None))
    C.chaves("quadril_r", (1, None), (4, (-1, 0, 8)), (8, (-4, 0, 21)), (17, (-6, 0, 29)), (18.6, (-2, 0, 17)), (20.3, (4, 0, 0)), (22, (9, 0, -15)), (26, (9, 0, -16)), (34, (3, 0, -6)), (43, None), (T, None))
    for n, g, w in (("sp0", 1.0, .9), ("sp1", 1.0, 1.0), ("sp2", .9, 1.1)):
        C.chaves(n, (1, None), (4, (-.6 * g, 0, 3.4 * w)), (8, (-3.0 * g, 1.6 * g, 8.4 * w)), (17.2, (-4.2 * g, 2.6 * g, 11 * w)), (18.8, (-3.0 * g, 2 * g, 9 * w)), (20.6, (3 * g, 0, 0)), (22, (6.8 * g, 0, -6.4 * w)), (23, (7.6 * g, 0, -7.2 * w)), (26, (7.4 * g, 0, -7 * w)), (34, (4 * g, 0, -2 * w)), (43, None), (T, None))
    C.chaves("pesc", (1, None), (3.5, (-2, 0, -6)), (8, (5, 0, -20)), (17.7, (6, 0, -23)), (20.3, (-2, 0, -4)), (22, (-7, 0, 12)), (26, (-8, 0, 13)), (35, (-3, 0, 2)), (43, None), (T, None))
    C.chaves("cabeca", (1, None), (3.5, (-4, 0, -9)), (8, (7, 0, -27)), (17.7, (9, 0, -31)), (20.3, (-3, 0, -6)), (22, (-11, 0, 17)), (26, (-13, 0, 19)), (35, (-4, 0, 2)), (43, None), (T, None))
    C.chaves("ombL", (1, None), (7.5, (0, -12, 6)), (17.7, (0, -13, 7)), (20.3, (0, -8, -8)), (22, (0, 0, -15)), (26, (0, 0, -15)), (35, (0, -1, -3)), (43, None), (T, None))
    C.chaves("ombR", (1, None), (7.5, (0, 5, 15)), (17.7, (0, 6, 16)), (20.3, (0, 6, 4)), (22, (0, 2, -8)), (26, (0, 2, -8)), (35, None), (T, None))
    (xl, yl), (xr, yr) = PARADO["peL"], PARADO["peR"]
    C.chaves("peL", (1, None), (1.8, None), (5.8, (xl + .030, yl + .250)), (35.5, (xl + .030, yl + .250)), (41.5, None), (T, None))
    C.chaves("girL", (1, None), (1.8, None), (5.8, 40), (18.6, 40), (23, 24), (35.5, 24), (41.5, None), (T, None))
    C.chaves("altL", (1, 0), (1.8, 0), (3.8, .036), (5.8, 0), (35.5, 0), (38.5, .040), (41.5, 0), (T, 0))
    C.chaves("incL", (1, 0), (1.8, 0), (3.4, -10), (5.6, 4), (6.6, 0), (17.6, 0), (22, -26), (26, -28), (30, -18), (34, 0), (35.5, 0), (37, -14), (41, 6), (42.4, 0), (T, 0))
    C.chaves("peR", (1, None), (5.2, None), (8.9, (xr + .010, yr - .120)), (17, (xr + .010, yr - .120)), (21.8, (xr + .020, yr - .470)), (28.5, (xr + .020, yr - .470)), (35, None), (T, None))
    C.chaves("girR", (1, None), (5.2, None), (8.9, 12), (17, 12), (21.8, 8), (28.5, 8), (35, None), (T, None))
    C.chaves("altR", (1, 0), (5.2, 0), (7, .026), (8.9, 0), (17, 0), (19.6, .070), (21.8, 0), (28.5, 0), (32, .050), (35, 0), (T, 0))
    C.chaves("incR", (1, 0), (5.2, 0), (6.6, -8), (9.2, 0), (16.1, 0), (18.1, -14), (20.8, 14), (22.6, 0), (27.6, 0), (30, -14), (34, 6), (36, 0), (T, 0))
    pau(C, (1, None), (3.4, (-.120, -.330, .985), (.66, .02, .75)), (5.6, (.070, -.330, 1.120), (.54, .22, .81)), (8, (.150, -.262, 1.190), (.43, .36, .83)), (17, (.150, -.215, 1.215), (.50, .58, .645)),
        (18.6, (.100, -.300, 1.235), (.41, .30, .86)), (20, (-.030, -.420, 1.200), (.28, -.22, .93)), (21, (-.150, -.500, 1.070), (.26, -.60, .755)), (22, (-.250, -.530, .945), (.280, -.805, .525)), (23.2, (-.264, -.520, .905), (.280, -.850, .440)), (24.8, (-.262, -.510, .915), (.280, -.815, .510)), (26.4, (-.263, -.512, .910), (.280, -.830, .480)), (28, (-.262, -.510, .910), (.285, -.825, .490)),
        (31.6, (-.258, -.430, .915), (.36, -.70, .62)), (35, (-.245, -.235, .930), (.62, -.30, .725)), (39, (-.232, -.240, .905), (.69, -.10, .715)), (43.5, None), (T, None))
    C.chaves("segue", (1, 1), (4, 0), (40, 0), (45, 1), (T, 1))
    C.chaves("cesR", (1, (0, 0, 0)), (2.5, (0, 0, 0)), (6.2, (5.5, 0, 0)), (18, (7.5, 0, 0)), (22, (0, 0, 0)), (T, (0, 0, 0)))      # deitado para trás, o cesto pende e não entra na túnica
    q = np.arange(1, T + 1)
    larga = 1 - suave(18, 22, q)                                                 # na pose armada o avental fica pousado na coxa direita; do 18 em diante a coxa sobe e leva-o
    return fim(c, C, "attack", perna=.001 + .004 * suave(3, 7, q) * (1 - suave(18, 21, q)), liso=30, dobra=36,
               coxa=[("sec_saia_FD", "Right", suave(3, 6, q) * larga, 6.), ("sec_saia_FE", "Left", suave(3, 6, q) * (1 - suave(8, 13, q)), 4.)])


def apanhar(c):
    """hit: o peso do cesto puxa-o para trás; um pé recua para não cair, o pau sobe à frente do peito.
    Tem de se ver do alto (meta em animacao.md): o ponto mais longe é o quadro 5."""
    T = 16
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (3.4, (0, .100, -.034)), (5, (0, .128, -.050)), (7.5, (0, .104, -.040)), (13.6, None), (T, None))
    C.chaves("quadril_r", (1, None), (3.4, (-5.5, 0, -6)), (5.2, (-4, 0, -5.5)), (8.8, (0, 0, -1)), (14.4, None), (T, None))
    for n, w in (("sp0", .9), ("sp1", 1.0), ("sp2", 1.0)):
        C.chaves(n, (1, None), (3.8, (-4.2 * w, 0, -3.6 * w)), (5.2, (-3.8 * w, 0, -3 * w)), (9, (3.4 * w, 0, 0)), (14.4, None), (T, None))
    C.chaves("pesc", (1, None), (3.0, (9, 0, -2)), (5.4, (5, 0, 1)), (9, (-3, 0, 0)), (14.4, None), (T, None))
    C.chaves("cabeca", (1, None), (3.0, (14, 0, -4)), (5.4, (5, 0, 1)), (9, (-5, 0, 0)), (14.4, None), (T, None))
    C.chaves("ombL", (1, None), (3.6, (0, -7, -4)), (8, (0, -3, -2)), (14, None), (T, None))
    C.chaves("ombR", (1, None), (3.6, (0, 7, 4)), (8, (0, 3, 2)), (14, None), (T, None))
    x, y = PARADO["peR"]
    C.chaves("peR", (1, None), (1.8, None), (5.2, (x - .010, y + .150)), (9.2, (x - .010, y + .150)), (13.6, None), (T, None))
    C.chaves("altR", (1, 0), (1.8, 0), (3.5, .034), (5.2, 0), (9.2, 0), (11.4, .026), (13.6, 0), (T, 0))
    C.chaves("incR", (1, 0), (1.8, 0), (3.4, -8), (5.4, -10), (9, -6), (11, -8), (13.2, 4), (14.2, 0), (T, 0))
    pau(C, (1, None), (3.9, (-.222, -.228, 1.045), (.80, -.12, .59)), (5.4, (-.224, -.212, 1.040), (.79, -.09, .61)), (8.6, (-.232, -.228, .930), (.70, -.05, .71)), (13.6, None), (T, None))
    C.chaves("segue", (1, 1), (4, 0), (11, 0), (15, 1), (T, 1))
    C["cesR"] = np.c_[C.curva((1, 0), (1.3, 0), (3.8, 8.5), (7.4, 1.5), (9, 1.5), (12, 0), (T, 0)), np.zeros((T, 2))]
    return fim(c, C, "hit", entra=2, sai=3, entra_panos=2)


def avistar(c):
    """alert: a cabeça sobe e vira de uma vez para o inimigo, o corpo recua e o cesto salta; depois um pé vai atrás e ele ergue o pau atravessado por cima da cabeça, a chamar gente. Os olhos não largam o outro."""
    T = 34
    C = Canais(T, c.f.parado)
    C.chaves("quadril", (1, None), (4, (.004, .066, -.020)), (6, (.006, .070, -.030)), (12.5, (.004, .060, -.030)), (15, (.004, .060, -.036)), (17.5, (.004, .060, -.030)), (20, (.004, .060, -.035)), (23, (.004, .060, -.031)), (30, None), (T, None))
    C.chaves("quadril_r", (1, None), (4, (-4, 0, 0)), (7, (-2, 0, -3)), (13, (-1, 0, -5)), (23, (-1, 0, -5)), (31, None), (T, None))
    for n, w in (("sp0", .9), ("sp1", 1.0), ("sp2", 1.0)):
        C.chaves(n, (1, None), (4, (-1.6 * w, 0, 0)), (7, (0, 0, -1 * w)), (13, (-1.6 * w, 0, -1.5 * w)), (23, (-1.4 * w, 0, -1.5 * w)), (31, None), (T, None))
    C.chaves("pesc", (1, None), (3.8, (-1, 0, 0)), (6, (-3, 0, 1)), (13, (2, 0, 3)), (23, (2, 0, 3)), (31, None), (T, None))
    C.chaves("cabeca", (1, None), (3.8, (-9, 0, 0)), (6, (-7, 0, 2)), (13, (0, 0, 6)), (23, (0, 0, 6)), (31, None), (T, None))
    C.chaves("ombL", (1, None), (4, (0, -8, 0)), (12.5, (0, -18, 0)), (23, (0, -18, 0)), (30, None), (T, None))
    C.chaves("ombR", (1, None), (4, (0, 8, 0)), (12.5, (0, 18, 0)), (23, (0, 18, 0)), (30, None), (T, None))
    x, y = PARADO["peR"]
    C.chaves("peR", (1, None), (4, None), (8.6, (x - .040, y + .110)), (24, (x - .040, y + .110)), (30, None), (T, None))
    C.chaves("girR", (1, None), (4, None), (8.6, 26), (24, 26), (30, None), (T, None))
    C.chaves("altR", (1, 0), (4, 0), (6.4, .040), (8.6, 0), (24, 0), (27, .032), (30, 0), (T, 0))
    C.chaves("incR", (1, 0), (4, 0), (5.6, -10), (8.4, 4), (9.6, 0), (23.6, 0), (25.4, -9), (29.4, 5), (30.6, 0), (T, 0))
    a = (.985, .12, .10)
    pau(C, (1, None), (3.6, (-.225, -.245, .930), (.72, -.05, .69)), (6.2, (-.250, -.360, 1.100), (.86, -.10, .50)), (9, (-.250, -.400, 1.450), (.96, -.10, .24)), (11, (-.215, -.260, 1.700), (.99, -.07, .13)), (12.6, (-.215, -.170, 1.835), a), (15, (-.215, -.170, 1.780), a), (17.6, (-.215, -.170, 1.840), a), (20.2, (-.215, -.170, 1.785), a), (22.4, (-.215, -.170, 1.800), a),
        (25, (-.235, -.330, 1.520), (.96, -.10, .25)), (27.4, (-.255, -.350, 1.130), (.85, -.10, .52)), (30, (-.240, -.270, .930), (.72, -.06, .69)), (32, None), (T, None))
    C.chaves("segue", (1, 1), (4, 0), (29, 0), (32.5, 1), (T, 1))
    C["cesR"] = np.c_[C.curva((1, 0), (1.5, 0), (4, 5), (8, 1.5), (23, 1.5), (28, 0), (T, 0)), np.zeros((T, 2))]
    return fim(c, C, "alert", entra=2, sai=3, entra_panos=2, lat=(-60, 180), liso=24, dobra=38)


def pernas_de(c, quadril, quadril_r, **g):
    """Canais das pernas com a bacia em (`quadril`, `quadril_r`): L ou R = (dobra da coxa, para que lado (graus em Z da bacia; + = esquerda dele), joelho, pé)."""
    cab, H = c.m.cab, A.rot(np.array([quadril_r], float))[0]
    o = cab[P + "Hips"] + np.array(quadril, float)
    r = {}
    for k, (coxa, lado, joelho, pe) in g.items():
        l = {"L": "Left", "R": "Right"}[k]
        a, b, f = (cab[P + l + n] for n in ("UpLeg", "Leg", "Foot"))
        R = H @ A.rot(np.array([[-coxa, 0, lado]], float))[0]
        x = o + H @ (a - cab[P + "Hips"])
        K = x + R @ (b - a)
        R = R @ A.rot(np.array([[joelho, 0, 0]], float))[0]
        F = K + R @ (f - b)
        R = R @ A.rot(np.array([[pe, 0, 0]], float))[0]
        r |= {"tor" + k: tuple(F), "rpe" + k: tuple(np.degrees(np.array(A.Matrix(R.tolist()).to_euler("XYZ")))), "jd" + k: tuple(A.nrm(K - (x + F) / 2))}
    return r


CORPO_CHAO = ["cabeca", "cabelo", "tunica_corpo", "tunica_cintura", "correia_cinta", "calca_E", "calca_D", "correias"]
SENTA = dict(quadril=(0, .500, -.794), quadril_r=(-10., 0, 0), sp0=(-3, 0, 0), sp1=(-3, 0, 0), sp2=(-2, 0, 0), pesc=(10, 0, 0), cabeca=(18, 0, 0), ombL=(0, 0, 0), ombR=(0, 0, 0))
DEITA = dict(quadril=(-.250, .500, -.724), quadril_r=(0, -97., 0), sp0=(4, 0, 0), sp1=(4, 0, 0), sp2=(3, 0, 0), pesc=(4, -20, 0), cabeca=(4, -24, 0), ombL=(0, -3, -26), ombR=(0, 5, 24))


def cesto_no_chao(c, M, C):
    """Na queda o cesto é um volume rígido: a base pousa no chão quando ele se senta, o lado inteiro quando tomba, e nunca entra."""
    from scipy.optimize import minimize
    o, q = "sec_cesto", np.arange(1, C.T + 1)
    ms = [(m, m.verts("cesto", "opc_raios")) for m in (c.m, c.leve)]
    z = lambda N: np.min([m.pele_lote({**M, o: N}, v)[..., 2].min(1) for m, v in ms], 0)  # noqa: E731
    piv = A.apl(M[o], c.m.cab[o])[:, 0]

    def gira(g, t):                                                              # giro do mundo em volta do centro do cesto
        R, p = A.rot(np.array([[g[0], g[1], 0.]])), A.apl(M[o][t:t + 1], c.m.cab[o] + [0, .14, -.18])[:, 0]
        return A.afim(R, p - vez(R, p)) @ M[o][t:t + 1]
    m, v = ms[0]
    b = m.V[v][:, 2]
    fundo = b < b[np.isin(v, m.verts("cesto"))].min() + .06                      # o fundo do cesto; as pontas dos raios são o outro apoio

    def f(g):
        x = m.pele_lote({**{k: w[-1:] for k, w in M.items()}, o: gira(g, C.T - 1)}, v)[0, :, 2]
        y = np.sort(x[fundo])
        return (y[:len(y) // 4] - x.min()).mean() * 1000 + .02 * (g @ g)
    g = minimize(f, np.zeros(2), method="Powell").x
    w = suave(45, 53, q)
    N = np.concatenate([gira(g * w[t], t) for t in range(C.T)])
    h = z(N)
    pousa = suave(21, 26, q)                                                     # daí em diante fica encostado
    sobe = np.where(h < .001, .001 - h, 0)
    sobe = A.envelope(sobe, 1, .7) * (1 - pousa) + (.001 - h) * pousa
    N[:, 2, 3] += sobe
    M[o] = N
    print("   cesto: gira %.1f / %.1f graus; desce até %.0f, sobe até %.0f mm; pivô a %.0f mm das costas" % (*g, -sobe.min() * 1000, sobe.max() * 1000, np.linalg.norm(A.apl(N, c.m.cab[o])[:, 0] - A.apl(M[P + "Spine2"], c.m.cab[o])[:, 0], axis=1).max() * 1000))


def no_colo(c, M, desce, de=12, junta=0):
    """Com a coxa dobrada, a folha da saia de cada lado vai com a coxa dele (giro e posição) e a do meio com a média das duas, como o Modelador provou; `desce` (T,): graus que o pano ainda cai sobre a coxa;
    `junta` (T,): 0 a 1, quanto as folhas da frente andam como uma só."""
    H, T = M[P + "Hips"], len(desce)
    q = np.arange(1, T + 1)
    E, D = M[P + "LeftUpLeg"], M[P + "RightUpLeg"]
    m = (E + D) / 2
    u, _, v = np.linalg.svd(m[:, :3, :3])
    m[:, :3, :3] = u @ v
    dobra = lambda X_: np.degrees(np.arccos(np.clip(vez(tr(H[:, :3, :3]) @ X_[:, :3, :3], np.array([0, 0, -1.])) @ np.array([0, 0, -1.]), -1, 1)))  # noqa: E731
    a = np.minimum(dobra(E), dobra(D))
    for o, X_ in (("FE", E), ("FD", D), ("F", m)):
        o = "sec_saia_" + o
        w = np.where(q < de, 0, suave(28, 66, a))
        w = np.maximum.accumulate(A.gauss(w, .8)) * (q >= de - 1)
        j = np.broadcast_to(junta, (T,))
        p = A.apl(X_, c.m.cab[o])[:, 0] * (1 - j[:, None]) + A.apl(m, c.m.cab[o])[:, 0] * j[:, None]
        X_ = A.afim(A.slerp(X_[:, :3, :3], m[:, :3, :3], j), np.zeros((T, 3)))
        x = p * w[:, None] + A.apl(M[o], c.m.cab[o])[:, 0] * (1 - w[:, None])
        R = A.slerp(M[o][:, :3, :3], A.eixo_ang(H[:, :3, 0], desce) @ X_[:, :3, :3], w)
        M[o] = A.afim(R, x - vez(R, np.broadcast_to(c.m.cab[o], (T, 3))))
    print("   túnica no colo, mais baixo (mm), cheia e leve:", [round(1000 * float(np.min([mm.pele_lote({k: x_[t:t + 1] for k, x_ in M.items()}, mm.verts("tunica_saia", "avental"))[..., 2].min() for t in range(de, T)]))) for mm in (c.m, c.leve)])


PRENDE = (1e5, 1e5, 1e5, .6)
FOLHAS = ("sec_saia_FE", "sec_saia_FD", "sec_saia_F", "sec_saia_T")


def pano_deitado(c, M, t, voltas=60, peso=.10, prende=(30., 60., 60., .6)):
    """Onde a túnica e o avental ficam com o corpo parado no quadro de índice `t`: cada folha desce com o peso até encostar no corpo, no cesto ou no chão, sem esticar o pano.
    `prende`: quanto cada folha se agarra a onde já está (as da frente vão com as coxas; a de trás cai).
    Devolve {osso: matriz (4, 4) vista da bacia}."""
    from mathutils.bvhtree import BVHTree
    J, br, n = len(FOLHAS), .25, len(FOLHAS) * 6
    N = {o: x[t:t + 1].copy() for o, x in M.items()}
    piv = np.stack([A.apl(N[o], c.m.cab[o])[0, 0] for o in FOLHAS])
    base, x, dados = {o: N[o].copy() for o in FOLHAS}, np.zeros((J, 6)), []
    for m in (c.m, c.leve):
        io = [m.ossos.index(o) for o in FOLHAS]
        ft = m.tris("tunica_saia", "avental")
        v = np.unique(ft)
        av = np.isin(v, m.verts("avental"))
        ar = np.unique(np.sort(np.concatenate([ft[:, [0, 1]], ft[:, [1, 2]], ft[:, [2, 0]]]), 1), axis=0)
        mp = np.zeros(len(m.V), int)
        mp[v] = np.arange(len(v))
        dv, dw, _ = m.densa(m.tris("tunica_saia"), 2 if m is c.m else 4)
        k = np.unique(np.round(dv, 4), axis=0, return_index=True)[1]
        da, wa, _ = m.densa(m.tris("avental"), 2 if m is c.m else 4)
        ka = np.unique(np.round(da, 4), axis=0, return_index=True)[1]
        V, W = np.concatenate([m.V[v], dv[k], da[ka]]), np.concatenate([m.W[v], dw[k], wa[ka]])
        fo = np.concatenate([np.where(av, .012, .005), np.full(len(k), .005), np.full(len(ka), .012)])
        arv = []
        for p in ("calca_E", "calca_D", "tunica_cintura", "cesto", "correia_cinta"):
            f = m.tris(p)
            u = np.unique(f)
            q = np.zeros(len(m.V), int)
            q[u] = np.arange(len(u))
            arv.append((p, BVHTree.FromPolygons(m.pele_lote(N, u)[0].tolist(), q[f].tolist())))
        dados.append((m, V, W, W[:, io], fo, mp[ar], np.linalg.norm(m.V[ar[:, 0]] - m.V[ar[:, 1]], axis=1), len(v), arv))
    for volta in range(voltas):
        g = np.linalg.norm(x[:, 3:], axis=1)
        R = A.eixo_ang(np.where(g[:, None] > 1e-9, x[:, 3:] / np.maximum(g, 1e-9)[:, None], [1., 0, 0]), np.degrees(g / br))
        for j, o in enumerate(FOLHAS):
            N[o] = A.afim(R[j:j + 1], (piv[j] + x[j, :3] - R[j] @ piv[j])[None]) @ base[o]
        AtA, Atb = np.diag(np.repeat(prende, 6)), np.repeat(prende, 6) * x.ravel()
        entra, estica, z_ = 0, 0, []
        for m, V, W, w, fo, ar, l0, nv, arv in dados:
            Q = m.pele_lote(N, V=V, W=W)[0]
            D = np.zeros((len(V), 3, n))                                         # quanto cada ponto anda por unidade de cada incógnita
            for j, o in enumerate(FOLHAS):
                r = (V @ N[o][0][:3, :3].T + N[o][0][:3, 3] - piv[j] - x[j, :3]) / br
                D[:, :, j * 6:j * 6 + 3] = w[:, j, None, None] * np.eye(3)
                K = np.zeros((len(V), 3, 3))
                K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = r[:, 2], -r[:, 1], -r[:, 2], r[:, 0], r[:, 1], -r[:, 0]
                D[:, :, j * 6 + 3:j * 6 + 6] = w[:, j, None, None] * K
            z_.append(Q[:nv, 2].mean())
            L, e = [D[:nv, 2] * peso / .02 / math.sqrt(nv)], [np.full(nv, 1.) * peso / math.sqrt(nv)]          # o peso: uma força constante para baixo
            AtA_, Atb_ = np.zeros((n, n)), L[0].T @ e[0]
            d = Q[ar[:, 0]] - Q[ar[:, 1]]
            l = np.linalg.norm(d, axis=1)
            f = (l - l0) / np.where(l > l0, .006, .030) / math.sqrt(len(l0) / 40)
            G = np.einsum("ea,ean->en", d / np.maximum(l, 1e-6)[:, None], D[ar[:, 0]] - D[ar[:, 1]]) / np.where(l > l0, .006, .030)[:, None] / math.sqrt(len(l0) / 40)
            AtA_ += G.T @ G
            Atb_ += G.T @ f
            estica = max(estica, np.quantile(l / l0, .97))
            li, ei = [], []
            for i, q in enumerate(Q.tolist()):
                if q[2] < .003:
                    li.append(D[i, 2]), ei.append(q[2] - .003)
                if w[i].sum() < .3:
                    continue
                for p, a in arv:
                    h = a.find_nearest(q, .07)
                    if h[0] is None:
                        continue
                    nn = np.array(h[1])
                    s = (np.array(q) - np.array(h[0])) @ nn
                    if s < fo[i] and abs(s) > .6 * h[3] and (p not in ("tunica_cintura", "correia_cinta") or s > -.02):
                        li.append(nn @ D[i]), ei.append(s - fo[i])
            if li:
                k = 1 / .003 / math.sqrt(max(len(li), 30) / 30)
                li, ei = np.array(li) * k, np.array(ei) * k
                entra = min(entra, ei.min() / k)
                AtA_ += li.T @ li
                Atb_ += li.T @ ei
            AtA += AtA_ / 2
            Atb += Atb_ / 2
        dx = np.linalg.solve(AtA + np.eye(n) * 6, -Atb).reshape(J, 6)
        x = x + dx * min(1, .03 / max(np.abs(dx).max(), 1e-9))
    print(f"   pano deitado: altura média {z_[0] * 1000:.0f} mm; entra até {-entra * 1000:.0f} mm; estica até {estica * 100:.0f}%; folhas (graus)", np.degrees(np.linalg.norm(x[:, 3:], axis=1) / br).round().astype(int).tolist())
    iH = np.linalg.inv(M[P + "Hips"][t])
    return {o: iH @ N[o][0] for o in FOLHAS}


def cair(c):
    """death: o golpe abre-lhe as mãos e o peso puxa-o: dois passos para trás e cai sentado; o cesto bate no chão e segura-lhe as costas. Fica assim um instante, a olhar as mãos; depois o cesto tomba para a direita e leva-o."""
    T = 66
    C = Canais(T, c.f.parado)
    q = np.arange(1, T + 1)
    C.fica = True
    C.chaves("quadril", (1, None), (4, (0, .110, -.030)), (8, (0, .190, -.050)), (12, (0, .270, -.060)), (T, (0, .330, -.080)))
    C.chaves("quadril_r", (1, None), (4, (-7, 0, -4)), (8, (-6, -2, -2)), (12, (-7, 2, 1)), (T, (-9, 0, 0)))
    for n, w in (("sp0", .9), ("sp1", 1.0), ("sp2", 1.0)):
        C.chaves(n, (1, None), (4, (-3.4 * w, 0, -2 * w)), (8, (2.0 * w, -1.5 * w, -1 * w)), (12, (1.0 * w, 1.5 * w, 0)), (T, (3 * w, 0, 0)))
    C.chaves("pesc", (1, None), (3.4, (10, 0, -2)), (8, (2, 0, 0)), (T, (4, 0, 0)))
    C.chaves("cabeca", (1, None), (3.4, (15, 0, -4)), (8, (0, 0, 0)), (T, (4, 0, 0)))
    C.chaves("ombL", (1, None), (4, (0, -8, -6)), (12, (0, -8, 0)), (T, (0, -6, 0)))
    C.chaves("ombR", (1, None), (4, (0, 8, 6)), (12, (0, 8, 0)), (T, (0, 6, 0)))
    (xl, yl), (xr, yr), z0 = PARADO["peL"], PARADO["peR"], c.m.cab[P + "LeftFoot"][2]
    yl2, yr2 = yl + .240, yr + .230
    C.chaves("peR", (1, None), (3.2, None), (7.4, (xr - .030, yr2)), (T, (xr - .030, yr2)))
    C.chaves("altR", (1, 0), (3.2, 0), (5.4, .050), (7.4, 0), (T, 0))
    C.chaves("incR", (1, 0), (3.2, 0), (5, -14), (7.6, -8), (10, 0), (T, 0))
    C.chaves("peL", (1, None), (7.6, None), (11.6, (xl + .020, yl2)), (T, (xl + .020, yl2)))
    C.chaves("altL", (1, 0), (7.6, 0), (9.6, .045), (11.6, 0), (T, 0))
    C.chaves("incL", (1, 0), (7.6, 0), (9.2, 10), (11.8, 4), (13, 0), (T, 0))
    C["pernaL"], C["pernaR"] = C.curva((1, 0), (13, 0), (16, 1), (T, 1))[:, None], C.curva((1, 0), (13, 0), (16, 1), (T, 1))[:, None]
    C.chaves("torL", (1, (xl + .020, yl2, z0)), (T, (xl + .020, yl2, z0))), C.chaves("torR", (1, (xr - .030, yr2, z0)), (T, (xr - .030, yr2, z0)))
    C.chaves("rpeL", (1, (0, 0, 8)), (T, (0, 0, 8))), C.chaves("rpeR", (1, (0, 0, -16)), (T, (0, 0, -16)))
    C.chaves("jdL", (1, (.14, -.99, .05)), (T, (.14, -.99, .05))), C.chaves("jdR", (1, (-.27, -.96, .05)), (T, (-.27, -.96, .05)))
    S = SENTA | pernas_de(c, SENTA["quadril"], SENTA["quadril_r"], L=(96, 11, 40, 6), R=(90, -12, 26, 0))
    D = DEITA | pernas_de(c, DEITA["quadril"], DEITA["quadril_r"], L=(88, -30, 74, 22), R=(78, -7, 62, 16))
    pouso.deita(C, 13, 24.5, S, cabeca=2, forca=1.5)
    pouso.deita(C, 39, 51, D, cabeca=2, forca=1.7)
    cede = np.interp(q, (1, 49, 50, 51, 52, 53, 54, 55, T), (1, 49, 49.9, 50.6, 51.2, 51.8, 52.3, 53, T))
    for k in ("quadril", "quadril_r", "sp0", "sp1", "sp2"):
        C[k] = np.stack([np.interp(cede, q, x) for x in C[k].T], 1)
    # bate sentado, afunda e olha as mãos
    bate = np.interp(q, (1, 24, 26, 28.5, 31, T), (0, 0, 1, -.3, 0, 0))
    for n in ("sp0", "sp1", "sp2"):
        C[n][:, 0] += 3.5 * bate
    C["cabeca"][:, 0] += 6 * np.interp(q, (1, 24, 27, 30, 33, T), (0, 0, 1, -.6, 0, 0))
    # o último suspiro: os ombros sobem e largam, e a cabeça vai caindo sem ele a segurar; ao tombar, tudo volta ao caminho da queda
    ar, cai = C.curva((1, 0), (28, 0), (32.5, 1), (38.5, -.6), (45, 0), (T, 0)), C.curva((1, 0), (30, 0), (41, 1), (48, 0), (T, 0))
    C.soma("ombL", np.c_[0 * q, -7 * ar, 0 * q]), C.soma("ombR", np.c_[0 * q, 7 * ar, 0 * q])
    peito = np.c_[-1.2 * ar, 0 * q, 0 * q]
    C.soma("sp1", peito)
    C.soma("pesc", np.c_[7 * cai - 1.5 * ar, 0 * q, 0 * q]), C.soma("cabeca", np.c_[11 * cai - 2 * ar, 0 * q, -5 * cai])
    c.assentar(C, CORPO_CHAO, 20, colar=52)
    # o pau escapa-lhe das mãos, cai deitado à frente e bate no 16
    f0, d0 = (-.420, -.830, .026), (.94, -.34, 0)
    pau(C, (1, None), (3.4, (-.225, -.225, .965), (.74, -.08, .67)), (5.5, (-.250, -.380, .935), (.78, -.14, .61)), (9, (-.320, -.600, .700), (.86, -.24, .45)), (13, (-.390, -.750, .330), (.925, -.31, .22)), (16, f0, d0), (18, (-.426, -.842, .046), (.938, -.345, .030)), (20, (-.430, -.850, .026), d0), (T, (-.430, -.850, .026), d0))
    c.arma_no_chao(C, 16, "pau_de_carvalho")
    C.chaves("segue", (1, 1), (3, 0), (T, 0))
    livre(C, "L", (1, 0), (2, 0), (5, 1), (T, 1)), livre(C, "R", (1, 0), (2.4, 0), (5, 1), (T, 1))
    solta(C, "L", (1, 0), (2, 0), (3.4, 30), (T, 30)), solta(C, "R", (1, 0), (3, 0), (4.6, 36), (T, 36))
    C["maoL"], C["dedL"], C["palL"] = np.tile([.075, -.310, 1.200], (T, 1)), np.tile([-.46, -.89, .09], (T, 1)), np.tile([-.80, .46, .30], (T, 1))
    C["maoR"], C["dedR"], C["palR"] = np.tile([-.240, -.150, .960], (T, 1)), np.tile([-.08, -.86, -.50], (T, 1)), np.tile([.66, .33, -.68], (T, 1))
    C.chaves("mao_deL", (1, None), (4, ABERTA), (22, ABERTA), (28, SOLTA), (40, SOLTA), (50, MOLE), (T, MOLE))
    C.chaves("mao_deR", (1, None), (4, ABERTA), (40, ABERTA), (50, MOLE), (T, MOLE))
    y = SENTA["quadril"][1] - .10
    chao = dict(segue=True, pal=(0, 0, -1), vira=1.2)
    C.solto = {
        "Left": AR.Solto((3, 7), [(9, dict(U=(.50, -.62, -.60), dobra=48)), (15, dict(U=(.80, -.20, -.52), dobra=52)), (21, dict(U=(.62, .10, -.78), dobra=70)),
                                  (26, dict(U=(.45, .20, -.87), dobra=62, mao=(.170, y - .150, .330), ded=(-.25, -.95, -.10), pal=(-.2, .1, -.97), vira=.8, cot=.2)), (38, None),
                                  (44, dict(U=(.50, -.45, -.74), dobra=58)), (50, dict(U=(.30, -.80, -.50), dobra=50, mao=(-.52, .130, .040), ded=(-.55, -.83, 0), pal=(0, 0, -1), vira=1., cot=.10)), (54, dict(chao, mao=(-.52, .120, .024), ded=(-.55, -.83, 0), cot=.10)), (T, None)]),
        "Right": AR.Solto((3, 8), [(9, dict(U=(-.50, -.62, -.60), dobra=44)), (16, dict(U=(-.72, .25, -.62), dobra=52)), (20, dict(U=(-.64, .10, -.75), dobra=82)),
                                   (24, dict(U=(-.45, .15, -.87), dobra=66, mao=(-.175, y - .155, .415), ded=(.35, -.93, -.05), pal=(.35, .1, .93), vira=.8, cot=.2)), (38, None),
                                   (44, dict(segue=True, mao=(-.56, y - .02, .200), ded=(-.75, -.60, 0), pal=(0, 0, -1), vira=1., cot=.12)),
                                   (50, dict(U=(.10, -.95, .25), dobra=40, mao=(-.88, .02, .105), ded=(-.55, -.83, 0.12), pal=(0, 0, -1), vira=1., cot=.050)), (54, dict(chao, mao=(-.88, .02, .084), ded=(-.55, -.83, 0.12), cot=.046)), (T, None)])}
    LIVRE["death"] = {"Left": (C["livreL"][:, 0] > 0) * 1.0, "Right": (C["livreR"][:, 0] > 0) * 1.0}
    C["cesR"] = np.c_[C.curva((1, 0), (1.8, 0), (4, 6), (7, 0), (T, 0)), np.zeros((T, 2))]

    def quieto(c, M, C):                                                         # o cesto está no chão: o suspiro mexe o peito, não a ele
        com = C["sp1"]
        C["sp1"] = com - peito
        S0, C["sp1"] = c.K.tronco(C)[P + "Spine2"], com
        M["sec_cesto"] = S0 @ np.linalg.inv(M[P + "Spine2"]) @ M["sec_cesto"]
        cesto_no_chao(c, M, C)
    C.depois, C._acao = quieto, True
    n = np.arange(T)
    M, rel = c.acao(C, entra=2, entra_panos=2, sai=-1, chao=.030, chao_pano=20, quieto=58, lat=(-60, 95), dobra=56, largo="", solto=np.array([110., 14, 80]), humano=2)
    if not RASCUNHO:
        no_colo(c, M, 14 - 6 * suave(39, 51, q), junta=.85 * suave(39, 48, q))
        L, iH = pano_deitado(c, M, T - 1, peso=.4, prende=PRENDE), np.linalg.inv(M[P + "Hips"])
        for j, o in enumerate(FOLHAS):                                           # ao tombar, a saia cai do colo para o chão; a de trás primeiro
            A0, w = iH @ M[o], suave(43 if j == 3 else 45, 55, q)
            R = A.slerp(A0[:, :3, :3], np.broadcast_to(L[o][:3, :3], (T, 3, 3)), w)
            x = A.apl(A0, c.m.cab[o])[:, 0] * (1 - w[:, None]) + A.apl(L[o][None], c.m.cab[o])[0, 0] * w[:, None]
            M[o] = M[P + "Hips"] @ A.afim(R, x - vez(R, np.broadcast_to(c.m.cab[o], (T, 3))))
        avental_por_cima(c, M, peso=suave(2, 6, q) * (1 - suave(14, 19, q)))
    w = suave(52, 60, q)[:, None, None]
    for o in PE.SAIA:                                                            # corpo parado, pano parado
        M[o] = M[o] * (1 - w) + M[o][-1:] * w
    return M, rel


def grupos():
    E = PZ.EIXOS
    p = lambda n, w=9.5, **k: A.Painel("sec_saia_" + n, E["sec_saia_" + n], PZ.TETO["sec_saia_" + n], w=w, lado=k.pop("lado", 5), **k)  # noqa: E731
    return [A.Grupo([p("FE", coxa="Left", copia=.5), p("FD", coxa="Right", copia=.5), p("F", lado=4), p("T", lado=4)], ["tunica_saia"], ["calca_E", "calca_D"], .006, alav=.06)]


TRONCO = dict(Head=("cabeca", "cabelo"), Spine2=("tunica_corpo", "correias"), Spine1=("tunica_corpo", "tunica_cintura", "correias"), Hips=("tunica_cintura", "tunica_saia", "avental", "correia_cinta"))
FICHA = A.Ficha(
    slug="bras-carvalhal", arquivo=pathlib.Path(__file__).resolve(), X=X, PZ=PZ, raio=PZ.RAIO, minimo=PZ.MINIMO, pega=pega, prona=.5, parado=PARADO, vel=VEL, base_extra=base_extra, montado=montado, props=("sec_arma", "sec_cesto"),
    acoes={"idle-loop": idle, "walk-loop": andar, "run-loop": correr, "attack": bater, "hit": apanhar, "death": cair, "alert": avistar},
    obst=TRONCO, obst_alto={"Spine2": ("tunica_corpo",), "Spine1": ("tunica_corpo",)}, r_alto=.055, r_ante=.046, r_mao=.040,
    polegares={"Right": "abraca", "Left": "abraca"},
    op={"Right": dict(torce=60, dobra=40, lat=(4, 70), humano=4), "Left": dict(torce=60, dobra=46, lat=(4, 75), humano=4)},
    grupos=grupos, brisa=lambda T: np.c_[onda(T, (1, .25, .1), (3, .15, .4)), onda(T, (1, .25, 0), (2, .15, .2)), np.zeros(T)],
    sem_mao=lambda n, T: LIVRE[n], dedos_leve=.2,
    quadro={n: (2.2, (.03, .02, .92)) for n in ("idle-loop", "walk-loop", "run-loop", "hit")} | {"attack": (3.1, (.05, -.30, 1.05)), "alert": (2.6, (.12, -.05, 1.05)), "death": (2.9, (-.1, -.1, .75))},
    poses_rig=[("idle-loop", 1), ("idle-loop", 44), ("walk-loop", 5), ("run-loop", 4), ("attack", 15), ("attack", 22), ("hit", 5), ("alert", 14), ("death", 26), ("death", 66)],
    saia=dict(cima=PE.SAIA, baixo=[], pano=["tunica_saia", "avental"], toca=["tunica_saia"], pernas=PERNAS, coxa=.090, joelho=.062, quadril=.115, folga=.012),
    medir=dict(apoios={}, arma=["pau_de_carvalho"], pano=["tunica_saia", "saia_avesso", "avental", "avental_beirada", "avental_avesso", "correia_cinta", "forro", "cesto", "opc_raios"], mao={"Left": ["mao_E"], "Right": ["mao_D"]}, sola={"Left": ["sapato_E"], "Right": ["sapato_D"]},
               corpo_todo=["cabeca", "cabelo", "mao_E", "mao_D", "manga_E", "manga_D", "tunica_corpo", "tunica_cintura", "tunica_saia", "avental", "correias", "correia_cinta", "cesto", "opc_raios", "calca_E", "calca_D", "sapato_E", "sapato_D"],
               pares={"braco_tunica": (["mao_E", "mao_D"], ["tunica_corpo", "tunica_cintura", "tunica_saia"]), "cesto_costas": (["cesto"], ["tunica_corpo", "tunica_cintura", "tunica_saia"]), "carga_cabeca": (["opc_raios"], ["cabeca", "cabelo"])}, cobre={"perna_tunica": (["calca_E", "calca_D"], ["tunica_saia"])}))


def saltos(trab, nomes):
    """Quanto anda cada junta, o pau, o cesto e a túnica de um quadro para o outro (mm), na malha leve; e o que o cesto se afasta das costas."""
    m = A.Modelo(trab, "leve")
    J = {"bacia": "Hips", "cabeça": "Head", "joelho E": "LeftLeg", "joelho D": "RightLeg", "pé E": "LeftFoot", "pé D": "RightFoot", "cotovelo E": "LeftForeArm", "cotovelo D": "RightForeArm", "mão E": "LeftHand", "mão D": "RightHand"}
    for n in nomes or A.ordem(FICHA):
        M = A.ler(trab, n)
        t = []
        for k, o in J.items():
            d = np.linalg.norm(np.diff(A.apl(M[P + o], m.cab[P + o])[:, 0], axis=0), axis=1) * 1000
            t.append(f"{k} {d.max():.0f}@{d.argmax() + 1}")
        for k in ("pau_de_carvalho", "cesto", "tunica_saia", "avental"):
            d = np.linalg.norm(np.diff(m.pele_lote(M, m.verts(k)), axis=0), axis=2).max(1) * 1000
            t.append(f"{k} {d.max():.0f}@{d.argmax() + 1}")
        L = np.linalg.inv(M[P + "Spine2"]) @ M["sec_cesto"]
        g = np.degrees(np.arccos(np.clip((np.trace(L[:, :3, :3], axis1=1, axis2=2) - 1) / 2, -1, 1)))
        d = np.linalg.norm(A.apl(L, m.cab["sec_cesto"])[:, 0] - m.cab["sec_cesto"], axis=1) * 1000
        e = max(np.abs(M[o][0] - M[o][-1]).max() for o in M)
        print(f"[{n}] " + "  ".join(t) + f"  cesto nas costas: {g.max():.1f}°@{g.argmax() + 1}, {d.max():.0f} mm@{d.argmax() + 1}  volta {e * 1000:.3f}")


def contorno(trab, nomes, escala=100):
    """Quanto muda o contorno contra o quadro 1, visto a 42 graus, na malha leve, e quanto anda a cabeça."""
    from PIL import Image, ImageDraw
    m = A.Modelo(trab, "leve")
    for n in nomes or ("hit",):
        M = A.ler(trab, n)
        T = len(M[P + "Hips"])
        V = [m.pele(M, q) for q in range(T)]
        print(f"[{n}]")
        for nome, az in (("frente", 0), ("lado direito", -90), ("lado esquerdo", 90), ("costas", 180), ("diagonal", 45)):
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
A.VISTA["34"] = (90, 8)                                                         # aqui o GIF sem sufixo é visto de lado, do lado esquerdo dele
A.VISTA["alto"] = (20, 42)                                                      # a câmera do jogo: 42 graus abaixo da horizontal

if __name__ == "__main__":
    if sys.argv[1:2] == ["saltos"]:
        saltos(sys.argv[2], sys.argv[3:])
    elif sys.argv[1:2] == ["contorno"]:
        contorno(sys.argv[2], sys.argv[3:])
    else:
        A.principal(FICHA, sys.argv[1:])
