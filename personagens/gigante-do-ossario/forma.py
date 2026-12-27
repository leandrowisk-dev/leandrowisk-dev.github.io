"""As formas pesadas da Besta do Ossário, na pose de descanso simétrica.

Parte de `conceitos/gigante.py` (proposta_2): mesmos ossos, mesmas escalas, mesma mortalha simulada. O que muda é a pose (médias dos
dois lados, cabeça a direito, punhos em z 0) e a crista, que segue a tabela do design. Metros; frente = -Y, esquerda dela = +X.
Nada daqui vai para o jogo: `limpa.py` constrói a malha leve por cima e `atlas.py` assa o relevo."""
from __future__ import annotations

import math
import pathlib
import sys
from types import SimpleNamespace as Ns

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True                               # a pasta conceitos fica como está
if str(AQUI / "conceitos") not in sys.path:
    sys.path.insert(0, str(AQUI / "conceitos"))

import coisas as T  # noqa: E402
import gigante as G  # noqa: E402
import ossada as S  # noqa: E402
from ossada import euler, giro, unit  # noqa: E402

A = lambda *p: np.array(p, float)  # noqa: E731
X = A(1, 0, 0)

# --- medidas do descanso (m) -------------------------------------------------
BACIA, R_BACIA, S_BACIA = A(0, 1.14, 1.10), euler(x=52), 2.9
JOELHO, TORNOZELO = A(.69, .63, .82), A(.70, 1.05, .22)
OMBRO, COTOVELO, PULSO = A(1.05, -.69, 2.00), A(1.48, -.27, 1.33), A(1.30, -.72, .74)
DEDOS_D, DEDOS_N = A(-.08, -.80, -.60), A(.05, -.60, .80)        # para onde aponta a palma e para onde olha o dorso
CRANIO, R_CRANIO, S_CRANIO = A(0, -1.40, 2.06), euler(x=30), 2.6
EIXO_QUEIXO, ABRE = A(0, 58, -34), 17
ESPINHA = [A(0, 1.28, 1.26), A(0, 1.00, 1.60), A(0, .62, 1.98), A(0, .18, 2.30), A(0, -.28, 2.42), A(0, -.68, 2.30), A(0, -.98, 2.06)]
OSSO_VERT = ["pelvis"] * 2 + ["lombo"] * 2 + ["peito"] * 5 + ["pescoco_1"] + ["pescoco_2"] * 2
# (vértebra, comprimento, graus para trás, graus para a esquerda dela, osso). Os lados são os da imagem escolhida: a tabela do design.md traz-nos trocados.
CRISTA = [(5, 1.10, 53, -30, "crista_1"), (6, 1.23, 32, 8, "crista_1"), (7, 1.363, 24, -10, "crista_2"), (8, 1.25, 17, 20, "crista_2"), (9, 1.08, 3, -24, "pescoco_1")]
COSTELAS = [(3, .66, .78, 30, .30), (4, .80, 1.00, 24, .20), (5, .89, 1.20, 17, .12), (6, .90, 1.28, 10, .08), (7, .82, 1.24, 2, .08), (8, .66, 1.06, -7, .12)]


def direcao(tras, lado):
    a, b = math.radians(tras), math.radians(lado)
    return A(math.sin(b), math.cos(b) * math.sin(a), math.cos(b) * math.cos(a))


def quadril(l=1):
    return G.solta(R_BACIA, BACIA, S_BACIA, S.J["quadril"] * A(l, 1, 1) - A(0, 0, 890))


def _ponta(L, s, k):
    """Uma ponta da crista: lâmina rombuda, mais funda que larga, ligeiramente curva para trás. z = ao longo dela, a partir do centro da vértebra."""
    import campo as C
    m = L * 1000 / s
    perfil = [(.13, 14, 11), (.24, 17, 11), (.36, 17.4, 9.6), (.55, 15, 8.2), (.78, 9.6, 5.8), (.93, 4.2, 3.0), (1, 1.6, 1.5)]
    pts = [(0, -.055 * m * math.sin(math.pi * min(t, 1)) + .0 * m, m * t, w, e) for t, w, e in perfil]
    f = lambda P: C.haste(P, pts, ref=(0, 1, 0), quina=2.5)  # noqa: E731
    V, F = S.molde(f"crista{k}_{L}_{s}", f, (-20, -30, m * .06), (20, 26, m + 6), 1.1)
    return S.Peca(V, F, (0, 0, 0), (0, 0, m))


def _pe():
    """O pé de bicho do desenho (`ossada.pe_bruto`), repartido: tarso, cinco metatarsos e cinco dedos com unha. Devolve [(nome, V, F, eixo)] no descanso (mm)."""
    V, F = S.molde("tarso", lambda P: S.smax(S.O.pe(P), -80 - P[:, 1], 4), (126, -86, -4), (224, 58, 98), 1.0)
    out = [("tarso", V, F, None)]
    for k, (a, m, b, r) in enumerate(S._RAIOS):
        a, m, b = (np.array(q, float) for q in (a, m, b))
        meio = m + (b - m) * .46 + [0, 0, 3]
        for nome, ossos in ((f"metatarso{k + 1}", ((a, m, "f", r, r * 1.02),)), (f"dedo_pe{k + 1}", ((m, meio, "f", r * .98, r * .86), (meio, b, "g", r * .92, 0)))):
            Vs, Fs, n = [], [], 0
            for p, q, tipo, r0, r1 in ossos:
                e = 100 / np.linalg.norm(q - p)
                o = S._dedo_malha("g", 100, r0 * e) if tipo == "g" else S._dedo_malha("f", 100, r0 * e, r0 * .66 * e, r1 * e)
                w = (o.V / e) @ S.base(q - p, (0, -.2, 1)) + p
                Vs.append(w)
                Fs.append(o.F + n)
                n += len(w)
            out.append((nome, np.vstack(Vs), np.vstack(Fs), np.array([ossos[0][0]] + [o[1] for o in ossos])))
    return out


def montar():
    """Devolve (peças, info). Cada peça: nome, V, F, loc, cav, dente, tom, osso, grupo, mat, par (nome da irmã do outro lado)."""
    rg = np.random.default_rng(13)
    out, info = [], Ns()

    def mais(nome, o, osso, grupo, mat="osso", tom=None, espelha=False):
        t = float(rg.uniform(0, 1)) if tom is None else tom
        p = Ns(nome=nome, V=np.asarray(o.V, float), F=np.asarray(o.F, int), loc=o.loc + rg.uniform(-40, 40, 3), cav=o.cav, dente=o.dente, tom=t, osso=osso, grupo=grupo, mat=mat, par=None, eixo=getattr(o, "eixo", None))
        out.append(p)
        if espelha:
            q = Ns(**vars(p))
            q.V, q.F, q.par = p.V * A(-1, 1, 1), p.F[:, ::-1], p.nome
            q.eixo = None if p.eixo is None else p.eixo * A(-1, 1, 1)
            q.nome, q.osso = (n[:-2] + "_D" if n.endswith("_E") else n for n in (p.nome, p.osso))
            out.append(q)
        return p

    def simples(nome, V, F, osso, grupo, mat):
        import campo as C
        V, F = np.asarray(V, float), np.asarray(F, int)
        c = V - V.mean(0)
        if np.einsum("ij,ij->i", c[F[:, 0]], np.cross(c[F[:, 1]], c[F[:, 2]])).sum() < 0:      # normais para fora
            F = F[:, ::-1]
        o = Ns(V=V, F=F, loc=V.copy(), cav=S.cavidade(V, F, C.normais(V, F), 1), dente=np.zeros(len(V)))
        return mais(nome, o, osso, grupo, mat, .5)

    # garupa e pernas
    mais("bacia", S.poe(S.bacia(), BACIA, R_BACIA, S_BACIA), "pelvis", "bacia")
    g = G.Corpo()
    G.perna(g, quadril(1), JOELHO, TORNOZELO, (2.45, 2.6), 1, 1.12, 3.35, 14, largo=1.6)
    for o, (n, b, gr) in zip(g.osso, (("femur_E", "femur_E", "femures"), ("tibia_E", "tibia_E", "tibias_fibulas_patelas"), ("fibula_E", "tibia_E", "tibias_fibulas_patelas"), ("patela_E", "tibia_E", "tibias_fibulas_patelas"))):
        o.eixo = None if n == "patela_E" else np.array([quadril(1), JOELHO] if n == "femur_E" else [JOELHO, TORNOZELO])
        mais(n, o, b, gr, espelha=True)
    for n, V, F, e in _pe():
        R, ori = euler(z=14), S.J["tornozelo"]
        o = S.poe(S.Peca(V, F, ori, ori), TORNOZELO, R, 3.35)
        o.eixo = None if e is None else (e - ori) * 3.35 / 1000 @ R.T + TORNOZELO
        mais(n + "_E", o, "dedos_pe_E" if n.startswith("dedo") else "pe_E", "pes", espelha=True)
    # espinha: as vértebras do desenho; nas cinco da crista a ponta é peça à parte
    g = G.Corpo()
    vs = G.coluna(g, ESPINHA, 12, [5.6, 6.2, 6.8, 6.8, 5.8], [30, 40, 65, 105, 140, 155, 145, 90, 45], [20, 20, 20, 15, 15, 20, 20, 10], [22, 20, 18, 18, 20, 20], gume=1.6, torce=24)
    esc = lambda i: float(np.interp((i + .5) / 12, np.linspace(0, 1, 5), [5.6, 6.2, 6.8, 6.8, 5.8]))  # noqa: E731
    com_ponta = {c[0]: c for c in CRISTA}
    for i, (o, (p, R)) in enumerate(zip(g.osso, vs)):
        if i in com_ponta:
            o = S.poe(S.vertebra(12, 20, 20, 1.6), p, R, esc(i))
        mais(f"vertebra_{i + 1:02d}", o, OSSO_VERT[i], "vertebras")
    info.crista = []
    for k, (i, L, tr, la, b) in enumerate(CRISTA):
        d = direcao(tr, la)
        x = unit(X - d * (X @ d))
        o = S.poe(_ponta(L, 6.8, k), vs[i][0], np.stack([x, np.cross(d, x), d], 1), 6.8)
        o.eixo = vs[i][0] + d * L * np.linspace(.06, 1, 9)[:, None]
        mais(f"crista_{k + 1}", o, b, "crista")
        info.crista.append((vs[i][0], vs[i][0] + d * L))
    info.vertebras = [p for p, _ in vs]
    # costelas
    for n, (iv, W, D, inc, fim) in enumerate(COSTELAS):
        p = vs[iv][0]
        a = math.radians(inc)
        f = A(0, -math.sin(a), -math.cos(a))
        pts = [p + X * .10, p + X * W * .55 - f * .06, p + X * W * .93 + f * .16 * D, p + X * W + f * .45 * D, p + X * W * .86 + f * .75 * D, p + X * W * .50 + f * .96 * D, p + X * fim + f * 1.02 * D]
        o = S.varre(pts, A(.066, .094, .108, .108, .100, .080, .05), A(.050, .048, .046, .046, .048, .048, .034), np.cross(X, f), 40, sem=n * 2 + 31, sulco=.18, rug=.05)
        o.eixo = np.array(pts)
        mais(f"costela_{n + 1}_E", o, "costelas_E" if n else "lombo", "costelas", espelha=True)
    # omoplata e braço
    d = unit(A(-.66, .46, .62))
    fora = unit(A(.86, .20, .46) - d * (A(.86, .20, .46) @ d))
    z_ = np.cross(-d, fora)
    z_ = z_ if z_[1] < 0 else -z_
    Rs = np.stack([-d, fora, z_], 1)
    if np.linalg.det(Rs) < 0:
        Rs[:, 2] *= -1
    mais("omoplata_E", S.poe(S.escapula(True), OMBRO, Rs, A(6.2, 9, 6.2)), "escapula_E", "omoplatas", espelha=True)
    w, m, _ = G.mao_no_chao(PULSO, DEDOS_D, DEDOS_N, .60, (82, 92, 60), .9, (38, 48, 45), 1, garra=.7, fundo=.0)
    info.pulso = w
    g = G.Corpo()
    G.braco(g, OMBRO, COTOVELO, w, 4.0, 3.9, 1, 1.12, largo=1.72, mao=(DEDOS_D, DEDOS_N))
    for o, (n, b, gr) in zip(g.osso, (("umero_E", "umero_E", "umeros"), ("cubito_E", "cubito_E", "radios_e_cubitos"), ("radio_E", "radio_E", "radios_e_cubitos"))):
        o.eixo = np.array([OMBRO, COTOVELO] if n == "umero_E" else [COTOVELO, w])
        mais(n, o, b, gr, espelha=True)
    conta = {}
    for o in m:
        if o.nome == "osso":
            conta["carpo"] = conta.get("carpo", 0) + 1
            mais(f"carpo{conta['carpo']}_E", o, "mao_E", "punhos", espelha=True)
        else:
            conta[o.nome] = conta.get(o.nome, 0) + 1
            i = conta[o.nome]
            B = np.linalg.lstsq(np.c_[o.loc, np.ones(len(o.loc))], o.V, rcond=None)[0]                 # eixo do dedo, tirado do encaixe
            z = np.array([0, o.loc[:, 2].max()])
            o.eixo = B[3] + z[:, None] * B[2]
            mais(f"{o.nome}{i}_E", o, "mao_E" if i == 1 or o.nome == "Thumb" else "dedos_mao_E", "punhos", espelha=True)
    # crânio, queixo e chifres (a raiz do chifre engorda 1 cm, para tapar de vez o toco de osso)
    a, b = S.cranio_boi()
    for q in (a, b):
        q.V = q.V * A(1.22, .94, 1.08)
    V = (b.V - EIXO_QUEIXO) @ giro(X, ABRE).T + EIXO_QUEIXO
    no = lambda p: G.solta(R_CRANIO, CRANIO, S_CRANIO, p)  # noqa: E731
    mais("cranio", S.poe(a, CRANIO, R_CRANIO, S_CRANIO, (0, 0, 0)), "cabeca", "cranio", tom=.0)
    mais("queixo", S.poe(S.Peca(V, b.F, dente=b.dente), CRANIO, R_CRANIO, S_CRANIO, (0, 0, 0)), "queixo", "queixo_e_dentes", tom=.0)
    info.queixo = no(EIXO_QUEIXO)
    q = [(112, 100, 42), (215, 128, 24), (335, 112, 28), (440, 50, 96), (488, -40, 210), (452, -120, 340)]
    pts = np.array([no(k) for k in q])
    o = S.varre(pts, A(.139, .128, .108, .084, .052, .006), A(.130, .118, .098, .078, .048, .006), R_CRANIO[:, 2], 48, sem=10, rug=.05, quina=2.1, aneis=.03)
    o.eixo = pts
    mais("chifre_E", o, "cabeca", "chifres", "chifre", .2, espelha=True)
    info.chifre = pts
    info.olho = no((88, -38, 24))
    info.olhar = R_CRANIO @ unit(A(.60, -.55, .58))
    # argola e corrente
    nz = no((0, -322, -92))
    t = np.linspace(0, 2 * math.pi, 40, endpoint=False)
    aro = nz + .15 * (np.cos(t)[:, None] * R_CRANIO[:, 0] + (np.sin(t)[:, None] - .75) * unit(R_CRANIO[:, 2] * .9 + R_CRANIO[:, 1] * .1))
    k = nz - R_CRANIO[:, 2] * .15 * 1.75
    simples("argola", *T.anel(aro, .020, 14), "sec_argola", "argola_e_corrente", "ferro")
    V, F = T.corrente([k, k + A(.03, .02, -.25), k + A(.02, .0, -.55)], .18, .020)
    info.argola, info.aro, info.corrente = nz, aro, []
    n = 280
    for i in range(len(V) // n):
        q = F[(F[:, 0] // n) == i] - i * n
        simples(f"elo_{i + 1}", V[i * n:(i + 1) * n], q, f"sec_corrente_{1 + i // 2}", "argola_e_corrente", "ferro")
        info.corrente.append(V[i * n:(i + 1) * n].mean(0))
    # corda
    p0, p1 = vs[9][0], vs[10][0]
    info.voltas = (p0 + A(0, .06, .02), p1 + A(0, .02, .02))
    simples("voltas", *T.voltas(*info.voltas, .30, .036, 4, 2, (1.0, 1.0)), "pescoco_1", "corda", "corda")
    o = p1 + A(.10, -.02, -.30)
    info.pontas = [[o, o + A(.05, -.02, -.35), o + A(.0, .03, -.72)], [o + A(-.14, 0, 0), o + A(-.18, .02, -.25), o + A(-.15, .05, -.46)]]
    for i, p in enumerate(info.pontas):
        simples(f"ponta_{i + 1}", *T.corda(p, .032), f"sec_corda_{i + 1}", "corda", "corda")
    # terra e raízes
    rt = np.random.default_rng(8)
    B = [(rt.normal(0, .13), p[1] + rt.normal(0, .05), p[2] - .10 + rt.normal(0, .04), rt.uniform(.10, .17)) for p, _ in vs[2:9] for _ in range(3)]
    simples("terra_1", *T.torrao(B[:6], 5), "lombo", "terra_e_raizes", "terra")
    simples("terra_2", *T.torrao(B[6:], 5), "peito", "terra_e_raizes", "terra")
    info.raizes = []
    for i in range(14):
        a = A(*B[i % len(B)][:3])
        b = a + A(rt.uniform(-.6, .6), rt.uniform(-.2, .2), -rt.uniform(.2, .6))
        r = rt.uniform(.010, .020)
        info.raizes.append((a, b, r, 50 + i))
        simples(f"raiz_{i + 1:02d}", *T.raiz(a, b, r, 50 + i), "lombo" if i % len(B) < 6 else "peito", "terra_e_raizes", "raiz")
    # mortalha simulada sobre a garupa
    m, n = 74, 70
    u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m))
    P0 = np.stack([u * 1.15, .30 + v * 1.55, 2.62 - v * .95 - .10 * np.abs(u)], -1)
    caps = [(vs[i][0], vs[i + 1][0], .20) for i in range(0, 8)] + [(vs[i][0], vs[i][0] + vs[i][1][:, 1] * .36, .10) for i in range(0, 5)]
    caps += [(BACIA + A(-.36, .12, .14), BACIA + A(.36, .12, .14), .22), (quadril(1), JOELHO, .17), (quadril(-1), JOELHO * A(-1, 1, 1), .17)]
    caps.append((*info.crista[0], .12))
    for iv, W, D, inc, fim in COSTELAS[:3]:
        p = vs[iv][0]
        f = A(0, -math.sin(math.radians(inc)), -math.cos(math.radians(inc)))
        for l in (1, -1):
            q = [p, p + X * l * W * .55, p + X * l * W * .95 + f * .2 * D, p + X * l * W + f * .5 * D]
            caps += [(q[i], q[i + 1], .10) for i in range(3)]
    info.pano = T.cair(P0, np.zeros((m, n)), T.colisor(caps), 60, dobra=.4)
    info.tela = np.stack([(u + 1) * 1.15, v * 1.55], -1)
    info.vivo = np.minimum((1 - np.abs(u)) * 1.15 - T.barra(v, 4, .34, 7, 4), np.minimum(v, 1 - v) * 1.55 - T.barra((u + 1) / 2, 6, .40, 8, 5))
    info.quadril = quadril(1)
    return out, info
