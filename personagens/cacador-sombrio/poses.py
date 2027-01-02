"""A pose do desenho aprovado, as poses de prova e o assentar da capa. Cada função recebe o esqueleto a zero e deixa-o na pose.

`pano(e)` procura os ângulos dos `sec_capa_*`: cada aba cai a direito pelo peso e só se afasta o que a perna, o rabo do gibão e o chão obrigam, dentro dos máximos da ficha.
Precisa de `e.roupa` (as partes do modelo); sem isso a capa fica como em descanso.
"""
import json
import math
import zlib

import numpy as np

import esqueleto as E
import homem as Hm
from esqueleto import A3, giro, unit

LADOS = (("Left", 1), ("Right", -1))
LIMITE = {"M": (-5, 30), "1": (-30, 60), "2": (-20, 60), "3": (-25, 75), "lado": (-3, 15)}          # graus: + para fora do corpo
FOLGA = .009


# --------------------------------------------------------------------------
# Capa
# --------------------------------------------------------------------------
class _Capa:
    """Pontos da capa com os pesos, para deformar depressa."""

    def __init__(s, e, ps):
        P, W = [], {n: [] for n in ("Spine2", "sec_capa_M", *[f"sec_capa_{l}{i}" for l in "ED" for i in "123"])}
        for p in ps:
            if p.nome not in ("capa_fora", "capa_dentro"):
                continue
            f = p.F[(p.V[p.F][:, :, 2] < 1.22).all(1)]
            for w3 in ((1, 0, 0), (1 / 3, 1 / 3, 1 / 3), (.5, .5, 0)):
                P.append(np.einsum("c,fcx->fx", np.array(w3), p.V[f]))
                for n in W:
                    w = p.W.get(n, np.zeros(len(p.V)))
                    W[n].append(w[f] @ np.array(w3))
        P = np.vstack(P)
        q = np.unique(np.round(P, 4), axis=0, return_index=True)[1]
        s.P = P[q]
        s.W = {n: np.concatenate(w)[q] for n, w in W.items()}
        s.ponta = s.P[:, 2] < .36

    def poe(s, mats):
        V = np.zeros_like(s.P)
        for n, w in s.W.items():
            M = mats[n]
            V += w[:, None] * (s.P @ M[:3, :3].T + M[:3, 3])
        return V


def _obstaculo(e, ps, mats):
    from mathutils.bvhtree import BVHTree
    import montar
    V, F, k = [], [], 0
    for p in ps:
        if p.nome.startswith(("gibao", "calca", "bota", "cinto_largo", "cinto_estreito")) and not p.nome.startswith("bota_fivela"):
            v = montar.deforma(p, mats)
            f = p.F
            if p.nome == "gibao":
                f = f[(np.abs(p.V[f][:, :, 0]) < .24).all(1) & (p.V[f][:, :, 2] < 1.4).all(1)]
            V.append(v)
            F.append(f + k)
            k += len(v)
    V, F = np.vstack(V), np.vstack(F)
    return BVHTree.FromPolygons(V.tolist(), F.tolist()), V[F]


def _aplica(e, x):
    m, e1, e2, e3, el, d1, d2, d3, dl = x
    e.mexe["sec_capa_M"] = giro((1, 0, 0), m)
    for L, k, (a, b, c, l) in (("E", 1, (e1, e2, e3, el)), ("D", -1, (d1, d2, d3, dl))):
        e.mexe[f"sec_capa_{L}1"] = giro((0, 1, 0), -k * l) @ giro((1, 0, 0), a)
        e.mexe[f"sec_capa_{L}2"] = giro((1, 0, 0), b)
        e.mexe[f"sec_capa_{L}3"] = giro((1, 0, 0), c)


def pano(e, vento=0., cola=False, arranca=None):
    """vento = graus a que a aba livre voa para trás; cola = a rolar, abas junto às nádegas e às pernas."""
    ps = getattr(e, "roupa", None)
    if ps is None:
        return
    chave = repr([np.round(e.R[n], 3).tolist() for n in ("Hips", "Spine2", "LeftUpLeg", "LeftLeg", "RightUpLeg", "RightLeg")] + [round(float(e.p["Hips"][2]), 3), vento, cola, zlib.crc32(np.round(np.vstack([p.V for p in ps if p.nome.startswith(("capa_", "gibao", "calca", "bota_E", "cinto_"))]), 4).tobytes())])
    arq = E.TRAB / "capa_poses.json"
    guardado = json.loads(arq.read_text()) if arq.exists() else {}
    import hashlib
    h = hashlib.sha1(chave.encode()).hexdigest()
    if h in guardado:
        return _aplica(e, guardado[h])
    import montar
    c = _Capa(e, ps)
    b, T = _obstaculo(e, ps, e.matrizes())
    lo = np.array([LIMITE["M"][0]] + [LIMITE[q][0] for q in ("1", "2", "3", "lado")] * 2, float)
    hi = np.array([LIMITE["M"][1]] + [LIMITE[q][1] for q in ("1", "2", "3", "lado")] * 2, float)
    if cola:
        lo[[4, 8]], hi[[4, 8]] = -3, 20
        lo[0], lo[[1, 5]] = -30, -70                                   # a dobra reparte-se pela cintura: com 5 graus no osso M fazia tenda
    # para onde a aba quer cair: a direito no mundo (+ vento), medido no plano das costas
    Y = e.R["Spine2"] @ A3(0, 1, 0)
    cai = A3(0, 0, -1)
    livre = math.degrees(math.atan2(cai @ Y, cai @ (e.R["Spine2"] @ A3(0, 0, -1)))) + vento
    livre = (livre + 180) % 360 - 180

    def custo(x):
        _aplica(e, x)
        P = c.poe(e.matrizes())
        d = montar.distancia_com_sinal(b, P, .60 if cola else .12, T)
        fura = np.maximum(FOLGA - d, 0) * 1000
        chao = np.maximum(.012 - P[:, 2], 0) * 1000
        k = (fura ** 2).sum() * .008 + (np.maximum(fura - 8, 0) ** 2).sum() * .12 + (chao ** 2).sum() * .1 * (not cola) + (np.maximum(fura - 7, 0) ** 2).sum() * 4 * cola
        m, e1, e2, e3, el, d1, d2, d3, dl = x
        for a1, a2, a3, l in ((e1, e2, e3, el), (d1, d2, d3, dl)):
            if cola:
                k += .02 * (a1 ** 2 + a2 ** 2 + a3 ** 2)
            else:
                k += 1.2 * abs(m + a1 - livre) + 1.0 * abs(m + a1 + a2 - livre) + .7 * abs(m + a1 + a2 + a3 - livre) + .01 * (a2 ** 2 + a3 ** 2)
            k += 1.5 * abs(l) + .01 * l * l
        k += .5 * abs(m) + .5 * (abs(e1 - d1) > 35) * (abs(e1 - d1) - 35)
        if cola:
            k += 2500 * np.maximum(d - .02, 0).mean() * 10
        if not cola:
            k += 400 * max(P[:, 1].max() - .65, 0) * 100
        return k
    melhor = None
    g = np.clip(livre, 0, 30)
    for ini in ([0] * 9, [g * .3, g * .5, 0, 0, 0, g * .5, 0, 0, 0], [20, 50, 0, 0, 0, 50, 0, 0, 0], [5, 10, 10, 20, 3, 10, 10, 20, 3], [30, 60, 0, -25, 0, 10, 0, 0, 0], [30, 10, 0, 0, 0, 60, 0, -25, 0]) if arranca is None else (arranca,):
        x = np.clip(np.array(ini, float), lo, hi)
        k = custo(x)
        for passo in (16, 8, 4, 2, 1):
            for _ in range(5):
                mudou = False
                for i in range(9):
                    for s in (passo, -passo):
                        for _ in range(4):
                            y = x.copy()
                            y[i] = np.clip(y[i] + s, lo[i], hi[i])
                            if y[i] == x[i]:
                                break
                            q = custo(y)
                            if q >= k - 1e-6:
                                break
                            x, k, mudou = y, q, True
                if not mudou:
                    break
            if melhor is not None and passo == 8 and k > 4 * melhor[0]:
                break
        if melhor is None or k < melhor[0]:
            melhor = k, x
    x = melhor[1]
    guardado[h] = [float(v) for v in x]
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_text(json.dumps(guardado))
    print("capa:", np.round(x, 0).astype(int).tolist(), f"custo {melhor[0]:.0f}", flush=True)
    _aplica(e, x)


def tira(e):
    """A ponta do cinto cai a direito e sai da frente da coxa."""
    a = e.R["Hips"].T @ (e.p["RightLeg"] - e.p["RightUpLeg"])
    e.mexe["sec_tira"] = giro((1, 0, 0), -float(np.clip(.85 * math.degrees(math.atan2(-a[1], -a[2])) - 2, 0, 50)))


# --------------------------------------------------------------------------
# Poses
# --------------------------------------------------------------------------
def descanso(e):
    pass


def desenho(e):
    """`pose_1` do conceito: peso na direita, pé esquerdo à frente, mão esquerda na anca, a direita solta."""
    q = Hm.pose_1()
    e.R = {n: R.copy() for n, R in q.R.items()}
    e.p["Hips"] = q.p["Hips"].copy()
    e.filhos_p("Hips")
    e.sobe_ao_chao()
    pano(e)
    tira(e)


def parada(e):
    for l, k in LADOS:
        e.braco(l, e.p[l + "Arm"] + A3(k * .20, -.03, -.47), (k * .6, .8, 0))
        e.dedos(l, (18, 26, 16), (4, 14, 10, 14))


def cabeca(e, baixa=0, vira=0, tomba=0):
    """Graus somados: pescoço 40%, cabeça 60%."""
    T = e.R["Spine2"].copy()
    for n, f in (("Neck", .4), ("Head", .6)):
        e.gira(n, T @ giro((0, 0, 1), vira * f) @ giro((1, 0, 0), baixa * f) @ giro((0, 1, 0), tomba * f) @ T.T)


def _pernas(e, angulos, abre=.05, ponta=6):
    """angulos = {lado: (coxa para a frente, dobra do joelho, giro do pé)} em graus, medidos na bacia."""
    H = e.R["Hips"]
    for l, (g, j, t) in angulos.items():
        k = 1 if l == "Left" else -1
        a, b = np.linalg.norm(e.h0(l + "Leg") - e.h0(l + "UpLeg")), np.linalg.norm(e.h0(l + "Foot") - e.h0(l + "Leg"))
        d = lambda x: unit(A3(k * abre, -math.sin(math.radians(x)), -math.cos(math.radians(x))))  # noqa: E731
        p = e.p[l + "UpLeg"] + H @ (d(g) * a + d(g - j) * b)
        f = math.radians(g + 90 - j / 2)
        e.perna(l, p, H @ A3(k * abre, -math.sin(f), -math.cos(f)), 0, 0)
        e.poe(l + "Foot", H @ giro((0, 0, 1), k * ponta) @ giro((1, 0, 0), t))


def _bracos_corrida(e, frente):
    T = e.R["Spine2"]
    for l, k in LADOS:
        s = 1 if l == frente else -1
        e.braco(l, e.p[l + "Arm"] + T @ (A3(k * .05, -.34, -.20) if s > 0 else A3(k * .16, .22, -.30)), T @ A3(k * .5, .6, -.4))
        e.dedos(l, (50, 60, 30), (20, 20, 20, 20))


def corrida(e, tras="Left", coxa=35, joelho=110, frente=60):
    """Calcanhar no mais alto: o pior quadro para a capa."""
    f = "Right" if tras == "Left" else "Left"
    e.tronco(quadril=(0, 0, -.02), bacia=(8, 0, 0))
    e.dorso(coluna=(10, 0, 6 if tras == "Left" else -6), cabeca=(-14, 0, 0))
    _pernas(e, {tras: (-coxa, joelho, joelho + coxa - 25), f: (frente, 75, 20)})
    _bracos_corrida(e, tras)
    pano(e, vento=24)
    tira(e)


def agachado(e):
    """Pé direito à frente, inteiro no chão; o esquerdo atrás, no metatarso."""
    e.tronco(quadril=(0, .05, -.50), bacia=(22, 0, 0))
    e.dorso(coluna=(20, 0, 0), cabeca=(-26, 0, 0))
    e.perna("Right", A3(-.20, -.18, .0905), (-.25, -1, .1), 10, 0)
    e.perna("Left", A3(.16, .17, .165), (.22, -1, -.1), 6, 38)
    for l, k in LADOS:
        e.braco(l, e.p[l + "Arm"] + A3(k * .10, -.34, -.24), (k * .8, .3, -.4))
        e.dedos(l, (30, 40, 20), (10, 16, 16, 16))
    pano(e)
    tira(e)


def rola(e, g):
    """Cambalhota para a frente, recolhido: g = graus já rodados."""
    e.tronco(quadril=(0, 0, 0), bacia=(g, 0, 0))
    for n in ("Spine", "Spine1", "Spine2"):
        e.gira(n, giro((1, 0, 0), 18))
    e.gira("Neck", giro((1, 0, 0), 12))
    e.gira("Head", giro((1, 0, 0), 14))
    _pernas(e, {"Left": (112, 118, -30), "Right": (104, 112, -30)}, .16)
    T = e.R["Spine2"]
    for l, k in LADOS:
        e.braco(l, e.p[l + "Arm"] + T @ A3(k * .02, -.34, -.24), T @ A3(k * .9, .1, -.3))
        e.dedos(l, (40, 50, 25), (20, 20, 20, 20))
    baixo = min(p[2] for n, p in e.p.items())
    e.p["Hips"] = e.p["Hips"] - [0, 0, baixo - .12]
    e.filhos_p("Hips")
    ps = getattr(e, "roupa", None)
    if ps is not None:
        e.sobe_ao_chao(tudo=True)
    pano(e, cola=True)
    if ps is not None:                                                # deitado de costas assenta em cima da capa
        import montar
        M = e.matrizes()
        z = min(montar.deforma(p, M)[:, 2].min() for p in ps if p.nome.startswith("capa_"))
        if z < .010:
            e.p["Hips"] = e.p["Hips"] + [0, 0, .010 - z]
            e.filhos_p("Hips")
    tira(e)


def braco(e, graus, lado="Left"):
    """Um braço levantado de lado: 0 caído, 90 em T, 140 acima do ombro."""
    o, k = ("Right", 1) if lado == "Left" else ("Left", -1)
    a = math.radians(graus)
    e.ombro(lado, max(0, graus - 60) * .07, 0)
    d = A3(k * (math.sin(a) + (.10 if graus < 10 else 0)), -.02, -math.cos(a))
    e.braco(lado, e.p[lado + "Arm"] + unit(d) * .535, (k * .3, .8, -.2))
    e.braco(o, e.p[o + "Arm"] + A3(-k * .18, -.03, -.47), (-k * .6, .8, 0))


def arco(e):
    """A puxar o arco: esquerda esticada para o lado, a direita junto ao queixo."""
    e.dorso(coluna=(0, 0, -50), cabeca=(0, 0, 62))
    e.ombro("Right", -8, 4)
    e.braco("Left", e.p["LeftArm"] + unit(A3(.55, -.84, .03)) * .53, (.3, .3, -1))
    q = e.leva("Head", A3(-.085, -.205, 1.650))
    e.braco("Right", q + A3(-.06, .10, -.02), (-.8, .5, .25))
    e.dedos("Right", (40, 60, 20), (20, 20, 20, 20))
    e.dedos("Left", PUNHO, (50, 54, 16, 27), 3)


PUNHO = {"Index": (70, 74, 22), "Middle": (76, 82, 22), "Ring": (68, 84, 32), "Pinky": (62, 68, 36)}


def punhos(e):
    for l, _ in LADOS:
        e.dedos(l, PUNHO, (50, 50, 16, 26), 3)


POSES = {"descanso": descanso, "desenho": desenho, "parada": parada, "corrida_e": corrida, "corrida_d": lambda e: corrida(e, "Right"), "agachado": agachado, "arco": arco, "punhos": punhos,
         "impulso": lambda e: corrida(e, "Left", 35, 35)}
for _g in (60, 150, 240):
    POSES[f"rola_{_g}"] = lambda e, g=_g: rola(e, g)
for _g in (0, 90, 140):
    POSES[f"braco_{_g}"] = lambda e, g=_g: braco(e, g)
    POSES[f"braco_d_{_g}"] = lambda e, g=_g: braco(e, g, "Right")
for _n, _k in (("vira_e", dict(vira=50)), ("vira_d", dict(vira=-50)), ("baixa", dict(baixa=20)), ("levanta", dict(baixa=-25)), ("tomba_e", dict(tomba=15)), ("tomba_d", dict(tomba=-15))):
    POSES[_n] = lambda e, k=_k: (parada(e), cabeca(e, **k))
