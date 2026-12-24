"""As três capas novas do Lacaio: rala, remendada e a do elite (com a asa). Usa as mesmas superfícies de `capa.py` e a mesma
costura de malha de `baixa.py`; aqui só muda o que cada feixe tem de diferente. mm, T-pose, painéis em repouso.

    pecas = capa_variantes.capa("rala" | "remendada" | "elite", "cheia" | "leve")     # [(nome, V, F, normais, UV, inf)]

`inf` = (camada, u, s, painel) por vértice: é o que `modelo.pesos_capa` lê. A gola trançada não está aqui: é a do modelo pronto.
"""
import math

import numpy as np

import atlas_variantes as AV
import baixa as B
import capa as K
import uv as U
from campo import liso

RG = np.random.default_rng
S_PONTA = {"cima": 338.0, "baixo": 459.0}                    # onde a tira tem o corte claro (o mesmo de materiais.py)
TILE = {"cima": (0.0, 345.0), "baixo": (200.0, 465.0)}
PONTA = .92                                                  # marca que `baixa._folha` põe nos vértices da ponta da língua


def _s(cam, v):
    """v da tira -> s (mm), como `baixa._folha` escreve."""
    a, b = TILE["cima" if cam == "cima" else "baixo"]
    return a + v * (b - a)


def _v(tira, s):
    a, b = TILE[tira]
    return (s - a) / (b - a)


def reler(m, tira, de_para):
    """Troca a tira lida e o comprimento: `de_para(s)` = s na capa -> s na tira. A ponta de toda língua cai no corte claro."""
    for i, z in enumerate(m.zona):
        if not z.startswith("tira_"):
            continue
        _, cam, k = z.split("_")
        m.zona[i] = f"tira_{tira}_{k}"
        m.uv[i] = [(u, _v(tira, S_PONTA[tira] if m.cor[j] == PONTA else de_para(_s(cam, v)))) for (u, v), j in zip(m.uv[i], m.F[i])]


def _tira_faces(m, fora):
    fica = [i for i in range(len(m.F)) if not fora(i)]
    m.F, m.uv, m.zona, m.feixe = ([q[i] for i in fica] for q in (m.F, m.uv, m.zona, m.feixe))


def _sem_boca(m, tambem=()):
    """Tira a parede de cima da folha, que fica dentro da gola ou debaixo de outra camada. Na folha de cima, que se vê pela gola,
    as bordas da frente e do avesso se encontram e a folha fecha em cunha, sem gastar triângulo. `tambem`: outras paredes que ninguém vê."""
    boca = set()
    for i, z in enumerate(m.zona):
        v = [q[1] for q in m.uv[i]]
        if z == "corte" and max(v) < .21 and min(v) > .09 and len({round(q, 3) for q in v}) <= 2 and set(np.round(v, 3)) <= {.1, .2}:
            boca.add(i)
    ks = {k for i in boca for k in m.F[i] if m.inf[k][0] != "baixo"}
    tras = sorted((m.inf[k][1], k) for k in ks if m.cor[k] == -1)
    if tras:
        us, V = [u for u, _ in tras], np.array([m.V[k] for _, k in tras])
        novo = {k: .65 * np.array(m.V[k]) + .35 * np.array([np.interp(m.inf[k][1], us, V[:, q]) for q in range(3)]) for k in ks if m.cor[k] != -1}
        for k, p in novo.items():
            m.V[k] = p
        fr = sorted((m.inf[k][1], k) for k in novo)
        for u, k in tras:
            m.V[k] = np.array([np.interp(u, [a for a, _ in fr], [m.V[j][q] for _, j in fr]) for q in range(3)])
    igual = lambda f: any(np.abs(np.subtract(m.V[f[a]], m.V[f[a - 1]])).max() < 1e-6 for a in range(3))  # noqa: E731
    _tira_faces(m, lambda i: i in boca or igual(m.F[i]) or ("lado" in tambem and m.zona[i] == "corte" and max(q[0] for q in m.uv[i]) <= .081))


def _dentes(fs, rg, curto, longo, piso):
    """Um grupo de feixes vizinhos vira um dente da estrela: comprido no meio, roído dos lados, com a fenda funda entre grupos."""
    n = sum(len(f.linguas[1]) for f in fs)
    L = [curto + (longo - curto) * (1 - abs(2 * (k + .5) / n - 1)) ** 1.25 + rg.uniform(-7, 7) for k in range(n)]
    fenda = [max(min(a, b) - rg.uniform(20, 42), piso) for a, b in zip(L, L[1:])]
    k = 0
    for f in fs:
        m = len(f.linguas[1])
        p = []
        for q, (_, _, i, j, ab) in enumerate(f.linguas[1]):
            lado = np.sign(k + q + .5 - n / 2)                # o corte cai para fora do dente
            a, b = L[k + q] + 7 * lado, L[k + q] - 7 * lado
            p.append((a, b, max(i, .40) if k + q == 0 else i, max(j, .40) if k + q == n - 1 else j, ab))
        f.linguas = (np.array(fenda[k:k + m - 1]), p)
        f.fe = fenda[k - 1] if k else piso + rg.uniform(0, 6)
        f.fd = fenda[k + m - 1] if k + m < n else piso + rg.uniform(0, 6)
        f.L = min(max(L[k:k + m]), 460.0 if f.cam == "baixo" else 350.0)
        k += m


def _curto(f, L, rg, piso):
    """Feixe partido: corte seco, quase reto."""
    n = len(f.linguas[1])
    f.L = L
    f.linguas = (np.maximum(L - rg.uniform(4, 9, n - 1), piso), [(L - rg.uniform(0, 4), L + rg.uniform(0, 4), .04, .04, 0.0) for _ in range(n)])
    f.fe = f.fd = max(L - 9.0, piso)
    f.curto = True


def _quina_da_arma(todos, teto):
    """Na frente-direita do painel de baixo a ferramenta passa rente, na mão ou recolhida: ali nenhuma ponta passa de `teto`."""
    for f in todos["baixo"]:
        g = math.degrees(math.remainder(float(K.th_de("baixo", (f.a + f.b) / 2, 430.0)), 2 * math.pi))
        if f.painel == "D" and -76 < g < -12 and not getattr(f, "curto", False):
            n = [min(a + b, 2 * teto) / 2 for a, b, *_ in f.linguas[1]]
            f.linguas = (np.minimum(f.linguas[0], teto - 16), [(c + (a - b) / 2 * .6, c - (a - b) / 2 * .6, *r) for c, (a, b, *r) in zip(n, f.linguas[1])])
            f.fe, f.fd, f.L = min(f.fe, teto - 14), min(f.fd, teto - 14), min(f.L, teto)


def _corridas(fs):
    """Vizinhos do mesmo tipo ficam numa folha só; feixe curto vira folha fechada, e a parede do vizinho aparece inteira."""
    out = []
    for f in fs:
        c = getattr(f, "curto", False)
        if out and out[-1][0] == c and not c:
            out[-1][1].append(f)
        else:
            out.append((c, [f]))
    return out


# ==========================================================================
# Rala
# ==========================================================================
VAOS = {"cheia": {"E": (2, 3, 6, 7), "D": (3, 4), "T": (1, 2, 5, 6)}, "leve": {"E": (2, 5), "D": (3,), "T": (1, 4)}}
S_CURTO, S_VAO = 235.0, 338.0


def _rala(versao):
    cheia, rg = versao == "cheia", RG(41)
    todos = K.feixes(versao)
    paineis = {q: [f for f in todos["baixo"] if f.painel == q] for q in "ETD"}
    for f in todos["cima"][1::2] + [f for q in "ETD" for f in paineis[q][1::2]]:
        f.tira = 2                                            # metade dos feixes na tira mais murcha
    n = len(todos["cima"])                                    # um em cada quatro, puxado para cima dos vãos: o vão aparece de cima
    alvo = []
    for q in "ETD":
        ks = VAOS[versao][q]
        for k in ks[::2] if versao == "cheia" else ks:
            alvo.append((paineis[q][k].a + paineis[q][k + (versao == "cheia")].b) / 2)
    for i in sorted({min(range(1, n - 1), key=lambda i, a=a: abs((todos["cima"][i].a + todos["cima"][i].b) / 2 - a)) for a in alvo}):
        _curto(todos["cima"][i], S_CURTO, rg, 226.0)
    for q in "ETD":
        for k in VAOS[versao][q]:
            _curto(paineis[q][k], S_VAO, rg, 331.0)
            paineis[q][k].vao = True
    for fs, curto, longo, piso in ((todos["cima"], 268.0, 358.0, 252.0), *((paineis[q], 374.0, 474.0, 364.0) for q in "ETD")):
        grupo = []
        for k, f in enumerate(fs + [None]):
            if f is None or getattr(f, "curto", False):
                if grupo:                                      # dois feixes por dente embaixo, três em cima
                    n = max(1, round(len(grupo) / (2.0 if fs is not todos["cima"] else 3.0)))
                    for g in np.array_split(np.arange(len(grupo)), n):
                        _dentes([grupo[i] for i in g], rg, curto, longo - rg.uniform(0, 22), piso)
                grupo = []
            else:
                grupo.append(f)
    _quina_da_arma(todos, 426.0)
    L = B.LINHAS[versao]
    out = []
    for cam, painel in (("cima", "cima"), ("baixo", "E"), ("baixo", "T"), ("baixo", "D")):
        for i, (curto, fs) in enumerate(_corridas([f for f in todos[cam] if f.painel == painel])):
            lin = L[cam]
            if curto:
                lin = ((9, 62, 110, 163, 224) if cheia else (9, 110, 224)) if cam == "cima" else (207, 316)
            m = B._folha(fs, cam, lin, tuple(s for s in L["dentro_" + cam] if s < lin[-1] or not curto), not cheia)
            if curto:
                a, L_ = lin[-1], fs[0].L
                reler(m, cam, lambda s: s)
                for j, (z, F) in enumerate(zip(m.zona, m.F)):    # do último anel para baixo a tira salta para a beirada: o corte é claro
                    if z.startswith("tira_") and min(m.inf[k][2] for k in F) >= a - .1:
                        m.uv[j] = [(u, _v(cam, S_PONTA[cam] - 1.6 * max(L_ - m.inf[k][2], 0))) if m.cor[k] != PONTA else (u, v) for (u, v), k in zip(m.uv[j], F)]
            else:
                reler(m, cam, lambda s, c=cam: min(s, S_PONTA[c]))
            if not cheia or curto:                          # embaixo, as paredes do feixe curto encostam nas dos vizinhos, mais compridos
                _sem_boca(m, ("lado",) if curto and cam == "baixo" else ())
            out.append((f"capa_{cam}_{painel}_{i}", m))
    out += [(f"capa_corda_{i}", B.corda(todos, *f)) for i, f in enumerate(K.FAIXAS)] if cheia else []
    out += _cordas_nos_vaos(todos, cheia)
    out.append(("capa_corda_solta", _ponta_solta(todos, cheia)))
    if cheia:
        t = B.talos(versao, todos)
        _tira_faces(t, lambda i: t.F[i][0] // 9 >= 14)
        out.append(("capa_talos", t))
    return out


def _cordas_nos_vaos(todos, cheia):
    """A terceira corda por cima de cada vão. Na cheia ela já corre em relevo e falta só a face de baixo; na leve é pintada, e aqui
    ganha um lance de três lados."""
    m = B._Malha()
    s = K.AMARRA[2]
    for painel in "ETD":
        fs = [f for f in todos["baixo"] if f.painel == painel]
        P, N = K.linha_amarra("baixo", painel, s, todos, 1, 0)
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        S = np.cross(N, T)
        us = [fs[0].a] + [(f.a + f.b) / 2 for f in fs] + [fs[-1].b]
        lances = {ab for k, f in enumerate(fs, 1) if getattr(f, "vao", False) for ab in (((k - 1, k), (k, k + 1)) if cheia else ((k - 1, k + 1),))}
        for a, b in sorted(lances):
            p = [[m.v(P[i] + S[i] * w + N[i] * h, "baixo", us[i], s, painel, 1.0) for w, h in ((-7.0, -3.0), (0, 4.4), (7.0, -3.0))] for i in (a, b)]
            x, y = p
            for q in ((2,) if cheia else (0, 1, 2)):
                w = (q + 1) % 3
                v = ((0, .5), (.5, 1), (1, 0))[q]
                fs_ = [([x[q], y[q], y[w]], [(2 * a, v[0]), (2 * b, v[0]), (2 * b, v[1])]), ([x[q], y[w], x[w]], [(2 * a, v[0]), (2 * b, v[1]), (2 * a, v[1])])]
                V = np.array(m.V)
                c = (V[x].mean(0) + V[y].mean(0)) / 2
                for ids, t in fs_:
                    n = np.cross(V[ids[1]] - V[ids[0]], V[ids[2]] - V[ids[0]])
                    if n @ (V[ids].mean(0) - c) < 0:
                        ids, t = ids[::-1], t[::-1]
                    m.f(ids, t, "corda")
    return [("capa_corda_vaos", m)]


def _ponta_solta(todos, cheia, comp=60.0):
    """A ponta da terceira corda que se soltou, pendurada nas costas."""
    m = B._Malha()
    fs = [f for f in todos["baixo"] if f.painel == "T"]
    f = fs[3]
    P0 = K.pos(f, .5, K.AMARRA[2], 3.0)
    n = K.normal_feixe(f, .5, K.AMARRA[2])
    t = np.cross(n, (0, 0, 1.0))
    t /= np.linalg.norm(t)
    ks = np.linspace(0, 1, 4 if cheia else 2)
    aneis = []
    for q in ks:
        c = P0 + n * (3.5 + 9 * math.sin(q * 2.2)) + t * (10 * q * q) - np.array([0, 0, comp * q])
        r = 5.2 * (1 - .15 * q)
        aneis.append([m.v(c + r * (math.cos(a) * n + math.sin(a) * t), "baixo", (f.a + f.b) / 2, K.AMARRA[2] + comp * q, "T", 1.0) for a in (0, 2.1, 4.2)])
    V = np.array(m.V)
    for i in range(len(ks) - 1):
        x, y = aneis[i], aneis[i + 1]
        c = (V[x].mean(0) + V[y].mean(0)) / 2
        for q in range(3):
            w = (q + 1) % 3
            for ids, t_ in (([x[q], y[q], y[w]], [(2 * i, q / 3), (2 * i + 2, q / 3), (2 * i + 2, (q + 1) / 3)]), ([x[q], y[w], x[w]], [(2 * i, q / 3), (2 * i + 2, (q + 1) / 3), (2 * i, (q + 1) / 3)])):
                nn = np.cross(V[ids[1]] - V[ids[0]], V[ids[2]] - V[ids[0]])
                if nn @ (V[ids].mean(0) - c) < 0:
                    ids, t_ = ids[::-1], t_[::-1]
                m.f(ids, t_, "corda")
    e = aneis[-1]
    nn = np.cross(V[e[1]] - V[e[0]], V[e[2]] - V[e[0]])
    m.f(e if nn[2] < 0 else e[::-1], [(.3, .92), (.7, .92), (.5, 1.0)], "corte")
    return m


# ==========================================================================
# Remendada
# ==========================================================================
# ângulo a partir da frente (+ = esquerda dele), s, tamanho nominal em mm e quanto cada canto foge do esquadro (graus, mm)
REMENDOS = {
    "ombro_direito": dict(th=(-105, -40), s=(120, 335), mm=(270, 215), cantos=((3, 8), (-2, -9), (-4, 7), (2, -6)), painel="cima", col=(8, 4), lin=((24, 60, 95, 128, 160, 191), (24, 60, 98, 145, 191))),
    "costas": dict(th=(140, 170), s=(230, 400), mm=(150, 170), cantos=((-2, 6), (2, -5), (3, -9), (-2, 6)), painel="cima", col=(3, 1), lin=((24, 58, 92, 122, 146), (24, 90, 124, 146))),
    "debruado": dict(th=None, s=(120, 400), mm=(45, 280), painel="cima", col=None, lin=((0, 50, 95, 145, 196, 234, 280), (0, 95, 196, 234, 280))),
}
FAIXA = 24.0                                                 # da beira para dentro: a parte com a costura


def _u(th, s):
    tv = K.theta_v("cima", s)
    return (np.mod(th, 2 * math.pi) - tv) / (2 * math.pi - 2 * tv)


def _crista(todos, cam, th, s, painel):
    """Superfície da camada com metade da onda dos feixes: por cima de tudo, sobe e desce ~4 a cada um."""
    fs = [f for f in todos[cam] if painel is None or f.painel == painel]
    tv = float(K.theta_v(cam, s))
    u = (th % (2 * math.pi) - tv) / (2 * math.pi - 2 * tv)
    f = min(fs, key=lambda f: max(f.a - u, u - f.b, 0))
    c = float(K.coroa(np.clip((u - f.a) / (f.b - f.a), 0, 1)))
    alt = float(K.bojo(cam, s)) + float(K.relevo_feixe(cam, s)) * (.55 + .45 * c)
    alt += 4.0 * sum(math.exp(-.5 * ((s - t) / 9) ** 2) for t in (K.AMARRA[:2] if cam == "cima" else K.AMARRA[2:]))
    return K.ponto(cam, th, s) + K.normal(cam, th, s) * alt, K.normal(cam, th, s)


def _apoio(todos, th, s, ponte):
    """Ponto e normal do que está debaixo do pano. `ponte`: o remendo passa da camada de cima para a de baixo e cai entre as duas."""
    P, N = _crista(todos, "cima", th, s, None)
    if ponte and s > 322:
        g = abs(math.degrees(math.remainder(th, 2 * math.pi)))
        q = "T" if g > K.CORTE else "E" if math.sin(th) > 0 else "D"
        P2, N2 = _crista(todos, "baixo", th, s, q)
        w = float(liso(322, 356, s))                         # só cai depois das pontas da camada de cima
        P, N = P * (1 - w) + P2 * w, N * (1 - w) + N2 * w
        N = N / np.linalg.norm(N)
    return P, N


def _remendo(nome, todos, cheia):
    r = REMENDOS[nome]
    nl = r["lin"][0 if cheia else 1]
    W, H = r["mm"]
    s0, s1 = r["s"]
    ponte = nome != "ombro_direito"
    if nome == "debruado":                                   # abraça a borda esquerda do V: dobra, costura e beira
        xs = [0.0, 24.0, 45.0]
        us = np.array(xs) / W
        em = lambda a, b: (float(K.theta_v("cima", s0 + (s1 - s0) * b)) + (a * W - 1.5) / float(np.interp(s0 + (s1 - s0) * b, [120, 200, 315, 400], [118, 152, 200, 226])), s0 + (s1 - s0) * b)  # noqa: E731
        vs = np.array(nl) / H
    else:
        us = np.r_[0, np.linspace(FAIXA, W - FAIXA, r["col"][0 if cheia else 1] + 1) / W, 1]
        vs = np.r_[0, np.array(nl) / H if isinstance(nl, tuple) else np.linspace(FAIXA, H - FAIXA, nl + 1) / H, 1]
        C = np.array(r["cantos"], float)                     # (θ0,s0) (θ1,s0) (θ1,s1) (θ0,s1)

        def em(a, b):
            d = (C[0] * (1 - a) + C[1] * a) * (1 - b) + (C[3] * (1 - a) + C[2] * a) * b
            return math.radians(r["th"][0] + (r["th"][1] - r["th"][0]) * a + d[0]), s0 + (s1 - s0) * b + d[1]
    m = B._Malha()
    rg = RG(len(nome))
    G = {}
    for i, a in enumerate(us):
        for j, b in enumerate(vs):
            th, s = em(a, b)
            P, N = _apoio(todos, th, s, ponte)
            borda = i in (0, len(us) - 1) or j in (0, len(vs) - 1)
            h = ((3.2 if cheia else .5) if borda else 5.0) + (0 if borda else rg.uniform(-.6, 1.4)) + (0 if cheia or borda else 3.0) + (3.5 if ponte and 290 < s < 345 else 0)
            G[i, j] = (P + N * h, N, _u(th, s), s)
    ids = {k: m.v(P, "cima", u, s, r["painel"], 1.0) for k, (P, N, u, s) in G.items()}
    U_, V_ = us * W, vs * H
    fim = (len(us) - 1, len(vs) - 1)

    def uv(zona, x, y, lado, cont=0):
        if zona == "miolo":
            return (((x - FAIXA) / 266) % 1.0001, y)
        comp, fundo = {"o": (y, x), "l": (y, W - x), "n": (x, y), "s": (x, H - y)}[lado]
        return ((comp + 11 * "olns".index(lado)) / 290, min(fundo / 54, 1))
    for i in range(fim[0]):
        for j in range(fim[1]):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if nome == "debruado":
                z = [("miolo", "v") if i == 0 else ("beira", "l")] * 2     # costura só de um lado: do outro o pano dobra para dentro
                tr = ((0, 1, 2), (0, 2, 3))
            else:
                be = [l for l, c in (("o", i == 0), ("l", i == fim[0] - 1), ("n", j == 0), ("s", j == fim[1] - 1)) if c]
                tr = ((0, 1, 2), (0, 2, 3))
                z = [("beira", be[0])] * 2 if be else [("miolo", "")] * 2
                if len(be) == 2:                            # canto em meia-esquadria
                    dentro = 2 * (i == 0) + (j == 0)
                    if dentro in (3, 0):                    # diagonal 0-2
                        z = [("beira", "n" if j == 0 else "l"), ("beira", "o" if i == 0 else "s")]
                    else:
                        tr = ((0, 1, 3), (1, 2, 3))
                        z = [("beira", "n" if j == 0 else "o"), ("beira", "l" if i else "s")]
            for t, (zona, lado) in zip(tr, z):
                ks = [q[k] for k in t]
                if lado == "v":
                    uvs = [(V_[k[1]] / 290, U_[k[0]] / 54) for k in ks]
                elif zona == "miolo":                        # espelha a cada fiada: a emenda não aparece
                    y = [(k[1] - 1) % 2 for k in ks]
                    uvs = [uv(zona, U_[k[0]], float(yy), "") for k, yy in zip(ks, y)]
                else:
                    uvs = [uv(zona, U_[k[0]], V_[k[1]], lado) for k in ks]
                m.f([ids[k] for k in ks], uvs, zona)
    # normais lisas
    V, F = np.array(m.V), np.array(m.F)
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    ref = np.array([G[k][1] for k in ids])
    if (n * ref[F[:, 0]]).sum() < 0:
        m.F, m.uv, n = [f[::-1] for f in m.F], [t[::-1] for t in m.uv], -n
    S = np.zeros_like(V)
    for q in range(3):
        np.add.at(S, F[:, q], n)
    S /= np.linalg.norm(S, axis=1, keepdims=True)
    m.nv = {k: S[k] for k in range(len(S))}
    # beira: parede que desce até o junco, e avesso só onde o pano passa da beirada
    volta = [(i, 0) for i in range(fim[0])] + [(fim[0], j) for j in range(fim[1])] + [(i, fim[1]) for i in range(fim[0], 0, -1)] + [(0, j) for j in range(fim[1], 0, -1)]
    livre = nome == "ombro_direito"
    baixo = {}
    fundos = dict(m.nv)

    def desce(k):
        if k not in baixo:
            P, N, u, s = G[k]
            solto = livre and k[1] == fim[1]
            d = 3.2 if solto else 15.0 if nome == "debruado" and k[0] == 0 else 9.0
            baixo[k] = m.v(P - N * d, "cima", u, s, r["painel"], 1.0)
            fundos[baixo[k]] = (S[ids[k]] + N * .0)
        return baixo[k]
    for k, g in zip(volta, volta[1:] + volta[:1]):
        if not cheia and not (livre and k[1] == g[1] == fim[1]) and not (nome == "debruado" and k[0] == g[0] == 0):
            continue
        a, b, c, d = ids[k], ids[g], desce(g), desce(k)
        for t in ((a, b, c), (a, c, d)):
            p = np.array([m.V[x] for x in t])
            nn = np.cross(p[1] - p[0], p[2] - p[0])
            meio = np.array(G[fim[0] // 2, fim[1] // 2][0])
            t = t if nn @ (p.mean(0) - meio) > 0 else t[::-1]
            m.f(t, [(.1 + .06 * q, .02 if x in (a, b) else .10) for q, x in enumerate(t)], "beira", "parede")
    if livre:
        for i in range(fim[0]):
            a, b = (i, fim[1]), (i + 1, fim[1])
            c, d = (i + 1, fim[1] - 1), (i, fim[1] - 1)
            for t in ((desce(a), desce(b), ids[c]), (desce(a), ids[c], ids[d])):
                p = np.array([m.V[x] for x in t])
                nn = np.cross(p[1] - p[0], p[2] - p[0])
                m.f(t if nn @ G[a][1] < 0 else t[::-1], [(.2, .5), (.6, .5), (.4, .9)], "beira", "parede")
    m.contorno = [em(a, b) for a, b in ((us[0], vs[0]), (us[-1], vs[0]), (us[-1], vs[-1]), (us[0], vs[-1]))] if nome != "debruado" else None
    return m


def _dentro(contorno, th, s, folga):
    """O ponto está debaixo do remendo, a `folga` mm ou mais da beira? (plano θ x s, com 1 grau ~ 4,2 mm)"""
    P = [(math.degrees(t) * 4.2, z) for t, z in contorno]
    x = math.degrees(math.remainder(th - contorno[0][0], 2 * math.pi)) * 4.2 + P[0][0]
    for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]):
        L = math.hypot(bx - ax, by - ay)
        if ((bx - ax) * (s - ay) - (by - ay) * (x - ax)) / L < folga:
            return False
    return True


def _remendada(versao):
    cheia = versao == "cheia"
    todos = K.feixes(versao)
    out = B.folhas(versao, todos)
    for _, m in out:
        reler(m, "cima" if m.inf[0][0] == "cima" else "baixo", lambda s: s)
        if not cheia:
            _sem_boca(m)
    out += [(f"capa_corda_{i}", B.corda(todos, *f)) for i, f in enumerate(K.FAIXAS)] if cheia else []
    if cheia:
        t = B.talos(versao, todos)
        _tira_faces(t, lambda i: t.F[i][0] // 9 >= 7)
        out.append(("capa_talos", t))
    R = {n: _remendo(n, todos, cheia) for n in REMENDOS}
    # o junco escondido sai: face da frente toda debaixo do pano (o avesso fica, e ninguém vê o fundo)
    for n, m in out:
        for rem in ("ombro_direito", "costas"):
            c = R[rem].contorno

            def fora(i, m=m, c=c, so=rem == "ombro_direito"):
                if m.zona[i] == "avesso" or m.zona[i] == "corte" and (so or m.inf[m.F[i][0]][0] == "baixo") or so and m.inf[m.F[i][0]][0] != "cima":
                    return False
                return all(_dentro(c, float(K.th_de(m.inf[k][0], m.inf[k][1], m.inf[k][2])), m.inf[k][2], 9.0 if cheia else 30.0) for k in m.F[i])
            _tira_faces(m, fora)
    return out + [("remendo_" + n, m) for n, m in R.items()]


# ==========================================================================
# Elite: baixo igual, meio só do lado de fora, asa nova
# ==========================================================================
ASA_N = {"cheia": (18, 2), "leve": (14, 1)}
ASA_LINHAS = {"cheia": (9, 70, 130, 200, 270, 325, 368), "leve": (9, 130, 318)}
CHANFRO = 19.0                                               # quanto a palha de baixo passa da de cima: a beira cortada olha para fora e para cima
MEIO_S0 = 178.0


def feixes_asa(versao):
    """Feixes de palha nova, cortados de uma vez: larguras quase iguais na beirada, pontas alinhadas (±12)."""
    n, nl = ASA_N[versao]
    rg = RG(52)
    uu = np.linspace(.0, 1, 2001)
    P = K.ponto("asa", K.th_de("asa", uu, np.full(2001, 330.0)), np.full(2001, 330.0))
    c = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    c = .72 * c / c[-1] + .28 * uu                           # quase por arco: na gola nenhum feixe some
    cortes = np.interp(K._partes(n, rg), c, uu)
    out, ant = [], -1
    for a, b in zip(cortes[:-1], cortes[1:]):
        k = int(rg.choice([q for q in range(3) if q != ant]))
        ant = k
        L = K.L_ASA + rg.uniform(-9, 9)
        p = []
        for _ in range(nl):
            z, ob = L + rg.uniform(-3, 3), rg.uniform(1, 4) * rg.choice([-1, 1])
            p.append((z - ob, z + ob, rg.uniform(.05, .10), rg.uniform(.05, .10), rg.uniform(0, 2)))
        out.append(K.Feixe("asa", a, b, k, bool(rg.integers(2)), L, (L - rg.uniform(14, 24, nl - 1), p), "cima"))
    for f, g in zip(out, out[1:] + [None]):
        f.fd = f.L - rg.uniform(26, 38)
        if g:
            g.fe = f.fd
    out[0].fe = out[0].L - 24
    return out


def _asa(versao):
    cheia = versao == "cheia"
    fs = feixes_asa(versao)
    todos = {"asa": fs}
    m = B._folha(fs, "asa", ASA_LINHAS[versao], (9, 130, 200, 325) if cheia else (9, 130), False)
    # beira: a palha de baixo passa da de cima
    ponta = {}
    for i, (z, t) in enumerate(zip(m.zona, m.uv)):
        if z == "corte" and min(v for _, v in t) > .91:
            for k in m.F[i]:
                ponta.setdefault(k, i)
    for k in ponta:
        if m.cor[k] == -1:
            _, u, s, _ = m.inf[k]
            f = min(fs, key=lambda f: max(f.a - u, u - f.b))
            v = (u - f.a) / (f.b - f.a)
            m.V[k] = K.pos(f, v, s + CHANFRO, -float(K.espessura(s, "asa")) - float(K.relevo_feixe("asa", s)) * float(K.coroa(v)) * .35)
            m.inf[k] = ("asa", u, s + CHANFRO, "cima")
    for i, (z, F) in enumerate(zip(m.zona, m.F)):
        if z == "corte" and min(v for _, v in m.uv[i]) > .91:
            t = []
            for k in F:
                u = m.inf[k][1]
                j = int(np.clip(np.searchsorted([f.b for f in fs], u), 0, len(fs) - 1))
                t.append((((u - fs[j].a) / (fs[j].b - fs[j].a) * .86 + .07 * (j % 3)), .04 if m.cor[k] != -1 else .72))
            m.uv[i], m.zona[i] = t, "asa"
    # as cordas da asa (130 e 270) caem em cima das duas pintadas na tira (110 e 215)
    reler(m, "cima", lambda s: float(np.interp(s, [0, 130, 270, 415], [0, 110, 215, 338])))
    _sem_boca(m)
    out = [("asa_folha", m)]
    if cheia:
        out += [(f"asa_corda_{i}", B.corda(todos, "asa", None, s)) for i, s in enumerate(K.AMARRA_ASA)]
    return out


def _elite(versao):
    cheia = versao == "cheia"
    todos = K.feixes(versao)
    _quina_da_arma(todos, 420.0)                              # o ferro dele é maior
    out = []
    for n, m in B.folhas(versao, todos):
        if n == "capa_cima":
            fs = todos["cima"]
            m = B._folha(fs, "cima", (MEIO_S0, 246) if cheia else (MEIO_S0,), (MEIO_S0, 246) if cheia else (MEIO_S0,), True)      # ponta em cunha: fica na sombra
            # lê a tira de baixo, que já tem pintada a sombra de quem está por cima
            reler(m, "baixo", lambda s: float(np.interp(s, [150, 262, 315], [205, 354, 459])))
            for k, (cam, u, s, q) in enumerate(m.inf):       # o alto dela, escondido, baixa um pouco e deixa a asa passar
                th = float(K.th_de(cam, u, s))
                m.V[k] = m.V[k] - K.normal(cam, th, s) * ((5.0 if m.cor[k] != -1 else 0.0) + 14.0 * max(math.cos(th), 0)) * float(liso(262, 200, s))
        else:
            reler(m, "baixo", lambda s: s)
        _sem_boca(m)
        out.append((n, m))
    out += [(f"capa_corda_{i}", B.corda(todos, *f)) for i, f in enumerate(K.FAIXAS) if f[0] == "baixo"] if cheia else []
    return out + _asa(versao)


# ==========================================================================
def _uv(m):
    lisas = [z in AV.TILES for z in m.zona]
    q = type("m", (), {})()
    q.zona, q.uv = [("avesso" if l else z) for l, z in zip(lisas, m.zona)], m.uv
    t = U.uv_capa(q)
    for i, l in enumerate(lisas):
        if l:
            t[i] = [AV.px(m.zona[i], a, v) for a, v in m.uv[i]]
    return t


def normais(m):
    N = B.normais_capa(m) if not any(z in ("beira", "miolo") for z in m.zona) else None
    if N is None:                                             # pano: liso; parede da beira, da face
        V, F = np.array(m.V, float), np.array(m.F)
        fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
        N = np.array([[n if fx == "parede" else m.nv[k] for k in f] for f, n, fx in zip(m.F, fn, m.feixe)])
    return N.astype(np.float32)


def capa(qual, versao):
    out = []
    for n, m in {"rala": _rala, "remendada": _remendada, "elite": _elite, "comum": _comum}[qual](versao):
        if m.F:
            out.append((n, np.array(m.V, float), np.array(m.F, int), normais(m), _uv(m), m.inf))
    return out


def _comum(versao):
    """A capa aprovada, pelo mesmo caminho: serve para conferir que ele não muda nada."""
    out = B.capa_baixa(versao)
    for _, m in out:
        reler(m, "cima" if any(q[0] == "cima" for q in m.inf) else "baixo", lambda s: s) if "corda" not in _ and "talos" not in _ else None
    return out
