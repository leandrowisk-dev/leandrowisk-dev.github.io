"""Elvira Moreiras: que superfície vai em cada peça e onde o uso gastou. Os pintores comuns estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose; +x = esquerda dela.

    python3 personagens/elvira-moreiras/materiais.py mascara cheia|leve                          o que se pode tingir: *_mascara.png aqui na pasta
    ... materiais.py variar cheia|leve SAIA LENCO RISCAS CABELO SAIDA.jpg                        o mapa de cor já tingido (nomes em TONS)

RASCUNHO, EM PAUSA (2026-12-25): escrito inteiro, mas nunca correu; nenhuma imagem saiu daqui. Ver materiais.md, "Próximo passo".
"""
import pathlib
import sys

import numpy as np

if __name__ == "__main__":
    _r = pathlib.Path(__file__).resolve().parents[1]
    sys.path[:0] = [str(_r / "camponeses"), str(_r.parent / "estudio"), str(_r / "elvira-moreiras")]

import texturas as T
from comum import materiais as MT, pintura as PT
from comum.malha import lin, liso

SLUG = "elvira-moreiras"
ARMAS = ("vassoura", "rodilha")                               # a rodilha cai da cabeça na `death`: não deixa sombra assada no lenço
QUALI = {"leve": dict(cor=86, normal=79, orm=72)}             # com folga para sete ações até 1,2 MB
CENTRO_X, SOBE, LARGURA = -.06, .0, 1.50
PREVIEW = 24
TPOSE = ((0, -.05, .84), 1.95)
CLOSES = [("rosto, lenço e rodilha", 14, 4, (0, -.09, 1.47), .42, ""), ("lenço por trás: nó, dobras e ponta", 196, 16, (0, .02, 1.40), .46, ""), ("rodilha: linho torcido e buraco", 20, 42, (0, -.05, 1.56), .36, ""), ("corpete, laço e gola", 8, 8, (0, -.16, 1.14), .60, ""),
          ("barras de tear e bainha", 16, 8, (.04, -.30, .36), .50, ""), ("avental: fita, vincos e mancha da mão", -14, 14, (-.06, -.26, .78), .50, ""), ("giesta: molho e atilhos", -14, 14, (-.36, -.42, .24), .62, ""), ("costas: saia, laço da fita e barra", 190, 10, (0, .10, .62), 1.10, "")]
CLOSES_LEVE = CLOSES
CY, ZC, Z_EM, Z_BARRA = -54., 960., 1004., 110.
BURACO = np.float32([[.80, .36, -.48], [-.60, .48, -.64], [0, .80, .60]])      # fora dos eixos: alinhado, o ruído faz quadrados

# de costas ela e a Guiomar eram dois castanhos iguais: a saia vai para a avelã, mais clara e mais amarela, e o corpete para o fundo da mesma tinta
SAIA = dict(base="#866A47", vale="#45331F", crista="#A78A62", avesso="#54402A", gasto="#B79E79", po="#A8967A", lama="#6E5B43")
CORPO = dict(base="#694F37", vale="#33251A", crista="#8B6E4F", gasto="#9E8463")
# tijolo de tinta cheia: o do design (#A8705A) tem o matiz da pele dela. Fica a crista nesse tom e a base desce para o fundo da dobra
LENCO = dict(base="#93503C", vale="#4A251B", crista="#B5745C", avesso="#5E3428", ourela="#CDB994")
LINHO = dict(base="#CFC3A4", crista="#DFD6BD", vale="#7F7357", sujo="#A8977A")
AVENTAL = dict(base="#BDB08F", crista="#D0C5A8", vale="#78694D", umido="#978761", palha="#C4A469", castanho="#75543A", terra="#8E7B5E")
GIESTA = dict(base="#8C6F42", claro="#B4965F", escuro="#58431F", vale="#2F2413", ponta="#CDB37F", vime="#B99E6C", cordel="#D2C5A2")
COURO = dict(base="#573C2B", quina="#836048", vinco="#2B1D14")

# o que o jogo pode tingir: a cor a que cada peça chega (design.md, secção 6). O fator é alvo / base, por canal, em cor LINEAR
ALVOS = {"saia": (SAIA["base"], {"castanho": SAIA["base"], "ferrugem": "#8C5540", "cinza": "#6F6B66"}),
         "lenco": (LENCO["base"], {"ferrugem": LENCO["base"], "cru": "#C4B797", "palha": "#C2A772"}),
         "riscas": (None, {"palha_e_castanho": (1, 1, 1), "ferrugem": (1.05, .62, .55), "cinza": (.60, .87, 2.03)}),
         "cabelo": (None, {"a_embranquecer": (1, 1, 1), "castanho_escuro": (.35, .27, .22), "grisalho": (1.66, 2.05, 2.57)})}
TONS = {k: {n: tuple(np.round(lin(c) / lin(b), 2).tolist()) if b else c for n, c in v.items()} for k, (b, v) in ALVOS.items()}
CANAL = {"saia": 0, "saia__avesso": 0, "lenco": 1, "lenco__avesso": 1, "cabelo": 3}      # 2 = riscas, que vêm da pintura

I = {}


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"], pasta=MT._pasta_base(SLUG, versao))
    I["o"] = dict(np.load(I["pasta"] / "parado.npz"))


def poses_de_oclusao(PZ, c):
    """Nenhuma pose a mais: a T-pose já abre a axila. De caminho guarda o que a pintura precisa do modelo: a folha do avental (posição no pano e
    altura da prega de cada ponto), as doze pregas da saia, o nó do lenço e as poses de prova, para as fotos."""
    import pecas as PE
    from comum import acabamento as AC
    versao = sys.argv[3]
    f = c.folha_avental
    u, t = np.meshgrid(np.linspace(-1, 1, 241), np.linspace(0, 1, 261))
    P, h = f(u, t)
    a, z = np.linspace(-np.pi, np.pi, 721), np.linspace(PE.Z_BARRA - .02, PE.ZC, 120)
    A, Z = np.meshgrid(a, z, indexing="ij")
    d = MT._pasta_base(SLUG, versao)
    np.savez(d / "parado.npz", av_P=P.reshape(-1, 3), av_u=u.ravel(), av_s=(u * f.meia(t)).ravel(), av_t=t.ravel(), av_h=h.ravel(), no=c.lenco_no,
             prega=AC.tabela_da_prega(c.saia, PE.Z_BARRA - .01, PE.ZS)(A.ravel(), Z.ravel()).reshape(A.shape).astype(np.float32))
    if versao == "cheia":
        np.savez(d / "poses.npz", **{f"{q}|{o}": b for q, g in PZ.POSES.items() for o, b in g(c)[0].basis.items()})
    return []


# ==========================================================================
# Ajudas
# ==========================================================================
def _pal(k, *n):
    return [lin(k[x]) for x in n]


def _linha(F, d, w, leve=3.):
    return np.exp(-(d / (w if not F.leve else max(w, leve))) ** 2)


def _corte(F, larg=5.):
    """1 em cima de qualquer corte da malha, 0 a `larg` mm: ali o fio, que segue a UV, não casa com o do outro lado."""
    from scipy.spatial import cKDTree
    S = F.borda.get(F.peca)
    if S is None or not len(S):
        return np.zeros(len(F), np.float32)
    S = np.asarray(S, float) * 1000
    n = np.maximum(np.linalg.norm(S[:, 1] - S[:, 0], axis=1).astype(int), 1) + 1
    Q = np.concatenate([a + (b - a) * np.linspace(0, 1, k)[:, None] for (a, b), k in zip(S, n)])
    return liso(larg if not F.leve else 2.2 * larg, .5, cKDTree(Q).query(F.P, workers=2)[0]).astype(np.float32)


def _sem_fio(q, liso_, w):
    for a in ("cor", "rug", "h"):
        t = w[:, None] if a == "cor" else w
        q[a] = q[a] * (1 - t) + liso_[a] * t
    return q


def _acerta_ao(F, w):
    """Na emenda do corpete com o franzido (w = 1) as duas malhas recebem a mesma oclusão: a média das duas ali."""
    if "ao_emenda" not in I:
        z, a = np.load(I["pasta"] / "pontos.npz"), np.load(I["pasta"] / "ao.npz")
        k = np.isin(z["peca"], [I["pecas"].index(n) for n in ("saia_corpo", "saia_cintura")])
        P = z["P"][k]
        s = np.abs(P[:, 2] - Z_EM) < 7
        n, m = I["n"], a["perto"].shape[0]
        iy, ix = (z[q][k][s].astype(int) * m // n for q in ("iy", "ix"))
        i = np.clip(((np.arctan2(P[s, 0], -(P[s, 1] - CY)) + np.pi) / (2 * np.pi) * 48).astype(int), 0, 47)
        I["ao_emenda"] = {q: np.array([np.median(a[q][iy[i == j], ix[i == j]]) if (i == j).sum() > 6 else np.nan for j in range(48)], np.float32) for q in ("perto", "longe")}
    th = (np.arctan2(F.x, -(F.y - CY)) + np.pi) / (2 * np.pi) * 48 - .5
    for q in ("perto", "longe"):
        t = I["ao_emenda"][q]
        ok = np.isfinite(t)
        if ok.any():
            F.__dict__[q] = (F.__dict__[q] * (1 - w) + np.interp(th, np.arange(48)[ok], t[ok], period=48) * w).astype(np.float32)


def _tapa(q, k):
    """O que fica por cima do pano (pó, cordão, ourela crua) não muda de cor com ele: ver `mascara`."""
    q["tapa"] = np.maximum(q.get("tapa", 0), np.clip(k, 0, 1))


def _sombra(F, chave):
    a = I["p"][chave]
    return PT.dobra(F, lin(a["base"]), lin(a["vale"]), lin(a["crista"]))


# ==========================================================================
# Lã: saia e corpete
# ==========================================================================
def la(F, cores, f, uso=0., avesso=False, corte=None):
    """Sarja de lã sem tingir, fio irregular; o alto da prega desbota, o fundo guarda a cor."""
    b, v, c = _pal(cores, "base", "vale", "crista")
    if avesso:
        b = lin(SAIA["avesso"])
        v, c = b * .5, b * 1.2
    le = F.leve
    X = F.P.astype(np.float32) @ BURACO
    corte = _corte(F) if corte is None else corte
    q = PT.pano(F, b, v, c, 2.3, "sarja", .94, .125, .34, .040, "caban", 260, f, dob=.92, k_foto=1.25)
    q = _sem_fio(q, PT.pano(F, b, v, c, 2.3, "sarja", .94, 0., 0., .040, None, 260, f, dob=.92, k_foto=0.), corte)
    n1, n2, n3 = PT.ruido(X, 150, 3001, 2), PT.ruido(X, 46, 3002, 3, texel=F.passo), PT.ruido(X, 12, 3003, 3, texel=F.passo)
    q["cor"] = q["cor"] * (1 + np.clip(.6 * n1 + .5 * n2, -1, 1)[:, None] * np.float32([.030, .004, -.050]))      # meadas de ovelhas diferentes
    fio = 0.
    if not le:
        fio = (1 - corte) * PT.ruido(np.c_[F.u, F.v], 2.7, 3004, 1, (1, 12))
        q["cor"], q["h"] = q["cor"] * (1 + .060 * fio)[:, None], q["h"] + .12 * fio
        q = PT.encarocada(F, q, c * 1.05, np.clip(.06 + .8 * np.asarray(uso), 0, 1), 7.5, 3005)
    else:
        q["cor"] = q["cor"] * (1 + .07 * PT.ruido(X, 11, 3006, 1))[:, None]
    uso = np.clip(uso * (1 + .35 * n3), 0, 1)
    q["cor"] = PT.mix(q["cor"], lin(cores["gasto"]), np.clip(.55 * uso * (1. if le else np.clip(.72 + .55 * fio, 0, 1.3)), 0, .8))
    q["rug"] = np.clip(q["rug"] - .04 * uso, .84, .98)
    return q


def saia(F, nm):
    from scipy.ndimage import map_coordinates
    x, y, z = F.P.T
    le = F.leve
    X = F.P.astype(np.float32) @ BURACO
    t, a = I["o"]["prega"], np.arctan2(x, -(y - CY))
    h = map_coordinates(t, [(a + np.pi) / (2 * np.pi) * (t.shape[0] - 1), np.clip((z - 90) / (ZC - 90), 0, 1) * (t.shape[1] - 1)], order=1, mode="nearest").astype(np.float32)
    s = a * 290
    r1, r2, r3 = PT.ruido(X, 120, 3011, 2), PT.ruido(X, 44, 3012, 3, texel=F.passo), PT.ruido(X, 13, 3013, 3, texel=F.passo)
    es = PT.ruido(np.c_[s, z], 10 if not le else 24, 3014, 3, (1, 10), F.passo)
    f = np.clip(1.20 * h + .10 * r2 + .10 * es, -1.1, 1.1).astype(np.float32)
    tras = liso(CY - 10, CY + 60, y)
    zona = .40 + .55 * tras * np.exp(-((z - 790) / 95) ** 2) + .55 * liso(330, 170, z)      # onde se senta, e em baixo, onde as pregas batem
    uso = liso(.25, .95, h + .32 * r3 + .20 * es) * liso(-.75, .55, r1 + .7 * r2) * zona
    q = la(F, SAIA, f, uso)
    ct = _linha(F, (np.remainder(a + .35, np.pi) - np.pi / 2) * 300, 1.6) * (np.abs(a) > .9)      # panos cosidos a prumo
    q["cor"], q["h"] = q["cor"] * (1 - .34 * ct)[:, None], q["h"] - .9 * ct
    fr = np.sin(a * 36 + 1.8 * np.sin(5 * a)) * liso(890, 940, z)                         # franzido preso na fita
    q["cor"], q["h"] = q["cor"] * (1 + .10 * fr - .34 * liso(928, 950, z))[:, None], q["h"] + 1.4 * fr
    d = z - (Z_BARRA + 4 * np.sin(2 * a + 1) + 3 * np.sin(5 * a))
    su = _linha(F, d - 17, 1.7)
    q["cor"], q["h"] = q["cor"] * (1 - .32 * su)[:, None], q["h"] + 1.0 * liso(18, 15, d) - .9 * su
    if not le:
        pt, _ = PT.pontos_de_linha(d, s, 14.5, 10., 5.5, .95)
        PT.pinta(q, "#C2AF8C", .55 * pt)
    # rua: pó claro até ~80, em línguas; terra húmida na aresta; salpicos soltos
    on = PT.ruido(np.c_[s, 0 * s], 95, 3021, 3)
    al = 62 + 26 * on + 10 * r2 + 6 * r3 + 9 * h
    po = liso(al + 14, al - 40, d) * np.clip(.62 + .30 * r2 + .24 * r3, 0, 1)
    PT.pinta(q, SAIA["po"], .66 * po)
    te = liso(24 + 12 * on + 6 * r3, 4, d) * np.clip(.70 + .4 * r3, 0, 1)
    PT.pinta(q, SAIA["lama"], .72 * te)
    if not le:
        d1, _, v2 = T.voronoi3(F.P.astype(np.float64), 21., 3022)
        sp = liso(.16, .08, d1 / (.35 + v2)) * (v2 > .55) * liso(200, 50, d)
        PT.pinta(q, SAIA["lama"], .55 * sp)
        te = np.maximum(te, .7 * sp)
    q["rug"] = q["rug"] + (.98 - q["rug"]) * np.clip(po + te, 0, 1)
    _tapa(q, .66 * po + .72 * te)
    return q


def _laco(P):
    """Abertura do corpete e cordão em xis, no sítio do modelo (`pecas._laco`): (fenda, cordão, ilhós)."""
    import pecas as PE
    return [np.asarray(v, np.float32) for v in PE._laco(P.astype(float) / 1000)]


def corpete(F, nm):
    """Corpete, franzido da cintura e viés da cava: o mesmo desenho nas três malhas, lido só da posição."""
    x, y, z = F.P.T
    le = F.leve
    X = F.P.astype(np.float32) @ BURACO
    if nm != "cava_E" and nm != "cava_D":
        _acerta_ao(F, np.exp(-((z - Z_EM) / 9) ** 2))
    r2, r3 = PT.ruido(X, 40, 3031, 3, texel=F.passo), PT.ruido(X, 12, 3032, 3, texel=F.passo)
    fe, co, il = _laco(F.P)
    pt = np.clip(np.maximum(np.maximum(fe, co), il), 0, 1)
    f = np.clip(.95 * _sombra(F, "saia") * (1 - liso(.1, .5, pt)) + .20 * r2, -1.1, 1.)
    if nm[:4] == "cava":
        f = .25 + .3 * r2
    alto = liso(1255, 1310, z)                                # ombros: sol e o peso dos braços
    uso = .50 * liso(.1, .8, f + .4 * r3) * liso(-.6, .6, r2) + .40 * alto * liso(-.6, .5, r2) + .5 * (nm[:4] == "cava") * liso(-.3, .5, r3)
    q = la(F, CORPO, f, uso, corte=_corte(F, 4.) if nm[:4] != "cava" else np.ones(len(F), np.float32))
    if nm[:4] == "cava":
        return q
    cs = _linha(F, np.abs(x) - 92 - .10 * (1200 - z), 1.4) * (z < 1270) * (z > Z_EM)      # costuras a prumo, como no modelo
    q["cor"], q["h"] = q["cor"] * (1 - .40 * cs)[:, None], q["h"] - .6 * cs
    if not le:
        p2, _ = PT.pontos_de_linha(np.abs(np.abs(x) - 92 - .10 * (1200 - z)), z, 5., 9., 5., .9)
        PT.pinta(q, "#A78F6C", .55 * p2 * (z < 1270) * (z > Z_EM))
    fr = y < CY
    PT.pinta(q, "#20160F", .88 * np.clip(fe * 1.2, 0, 1) * fr)
    PT.pinta(q, "#2A1D13", .70 * il * fr)
    k = liso(.25, .7, co) * fr if not le else np.clip(co * 1.25, 0, 1) * fr
    fio = 0 if le else .22 * np.sin((x + z) * 2.2)            # cordão torcido
    q["cor"] = PT.mix(q["cor"], lin("#BFAE88") * (1 + fio)[:, None] if not le else lin("#BFAE88"), .92 * k)
    q["h"] = q["h"] + .9 * k
    _tapa(q, k)
    PT.pinta(q, CORPO["vale"], .50 * liso(ZC + 20, ZC + 11, z))      # some na sombra da fita
    # o cabo encosta-se ao peito, do lado esquerdo: pano lustroso e claro
    q["rug"] = q["rug"] - .06 * np.exp(-((x - 70) / 45) ** 2 - ((z - 1170) / 90) ** 2) * fr
    return q


# ==========================================================================
# Linho: avental de tear, fita, camisa, gola, meias
# ==========================================================================
def _folha(F):
    """Cada ponto no pano estendido: largura u (-1 a 1) e s (mm), queda t (0 a 1, da fita à barra), altura da prega (-1 a 1)."""
    from scipy.spatial import cKDTree
    o = I["o"]
    d, i = cKDTree(o["av_P"] * 1000).query(F.P, k=4, workers=2)
    w = 1 / np.maximum(d, .01) ** 2
    w /= w.sum(1, keepdims=True)
    return [(o[k][i] * w).sum(1).astype(np.float32) for k in ("av_u", "av_s", "av_t", "av_h")]


def avental(F, nm, avesso=False):
    """Pano de tear dela. As barras são trama mais grossa, batida: canelada ao través, com um risco de picadas a meio; a beira de cada risca
    anda fio a fio. Tudo o que se lê de longe é claro, castanho e claro."""
    import avental_tear as AT
    le = F.leve
    u, s, t, h = _folha(F)
    s, g, cai = s * 1000, np.clip(h / AT.FUNDO * 1.7, -1.1, 1.1), t * AT.L_ * 1000
    sobe = AT.L_ * 1000 - cai                                 # mm acima da barra
    X = np.c_[s, cai, 0 * s].astype(np.float32) @ BURACO
    r1, r2, r3 = PT.ruido(X, 120, 3101, 2), PT.ruido(X, 40, 3102, 3, texel=F.passo), PT.ruido(X, 12, 3103, 3, texel=F.passo)
    f = np.clip(g + .10 * r2, -1.1, 1.1)
    b, v, c = _pal(AVENTAL, "base", "vale", "crista")
    if avesso:
        b, v, c = b * .55, v * .5, b * .7
    # riscas: cor do fio por ponto
    dente = 0. if le else 1.1 * (PT._h(np.floor(s / 2.6), 3, 5) - .5) + .5 * (PT._h(np.floor(s / 7.8), 4, 6) - .5)
    w = .45 if not le else 2.6
    cp, cc = lin(AVENTAL["palha"]), lin(AVENTAL["castanho"])
    B = np.broadcast_to(b, (len(F), 3)).copy()
    risca, palha = np.zeros(len(F), np.float32), np.zeros(len(F), np.float32)
    meio = np.zeros(len(F), np.float32)
    for a0, b0, sup in AT.faixas():
        a1, b1 = a0 * AT.L_ * 1000, b0 * AT.L_ * 1000
        k = liso(-w, w, np.minimum(cai + dente - a1, b1 - cai - dente))
        B = PT.mix(B, (cp if "palha" in sup else cc) * (.55 if avesso else 1), k)
        risca = np.maximum(risca, k)
        if "palha" in sup:
            palha = np.maximum(palha, k)
            m = (a1 + b1) / 2
            meio = np.maximum(meio, liso(2.6, 1.6, np.abs(cai - m)) * ((np.remainder(s, 12.) < 6.5) if not le else .0))
            if b1 - a1 > 35:                                  # a palha larga leva mais duas fiadas, desencontradas
                for e in (-9., 9.):
                    meio = np.maximum(meio, .8 * liso(1.7, .9, np.abs(cai - m - e)) * ((np.remainder(s + 6, 12.) < 6.5) if not le else .0))
    V, C = PT.mix(np.broadcast_to(v, (len(F), 3)), B * .42, risca), PT.mix(np.broadcast_to(c, (len(F), 3)), np.clip(B * 1.25, 0, 1), risca)
    q = PT.pano(F, B, V, C, 1.9, "tafeta", .87, .062, .16, .035, "hessian_230", 260, f, dob=.90, k_foto=.75)
    if not le:
        n = PT.ruido(np.c_[s, cai], 3.0, 3104, 1, (1, 10)).clip(.55, 1.4) + PT.ruido(np.c_[s, cai], 3.0, 3105, 1, (10, 1)).clip(.55, 1.4) - 1.1
        q["cor"], q["h"] = q["cor"] * (1 - .12 * n)[:, None], q["h"] + .16 * n      # nós do fio
        ca = np.sin(cai * 2 * np.pi / 3.4)                    # canelado da trama batida
        tr = PT.ruido(np.c_[s, cai], 2.6, 3106, 1, (14, 1))
        q["cor"] = q["cor"] * (1 + risca * (.13 * ca + .09 * tr))[:, None]
        q["h"] = q["h"] + risca * (.30 * ca + .35)
        q["cor"] = PT.mix(q["cor"], cc * (.95 * (.55 if avesso else 1)), .78 * meio * palha)
    if avesso:
        q["lista"] = risca
        return q
    # vinco de dobrado em quatro
    vi = np.maximum.reduce([_linha(F, (t - k) * AT.L_ * 1000, 1.7) for k in (.24, .50, .75)] + [_linha(F, s, 1.7) * liso(.08, .16, t)]) * liso(-.9, .2, r1 + .6 * r2)
    q["cor"], q["h"] = q["cor"] * (1 - .16 * vi)[:, None], q["h"] - .5 * vi
    fr = np.sin(u * 60 + 1.5 * np.sin(9 * u)) * liso(.09, .0, t)      # franzido na fita
    q["cor"], q["h"] = q["cor"] * (1 + .09 * fr - .30 * liso(.032, .010, t))[:, None], q["h"] + 1.3 * fr
    # a mão molhada, à direita: escura no meio, com a orla da água que secou
    m = ((u + .66) / .19) ** 2 + ((cai - 175) / 62) ** 2 + .35 * r2 + .18 * r3
    um = liso(1.15, .55, m)
    PT.pinta(q, AVENTAL["umido"], .55 * um)
    q["cor"] = q["cor"] * (1 - .13 * np.exp(-((m - 1.12) / (.13 if not le else .25)) ** 2))[:, None]
    q["rug"] = q["rug"] - .15 * um
    # colo e joelhos, onde o pano roça: mais claro; barras desbotadas na crista
    uso = liso(.15, .95, g + .35 * r3) * liso(-.6, .6, r2)
    q["cor"] = PT.mix(q["cor"], np.clip(B * 1.18 + .015, 0, 1), .40 * uso + .22 * risca * liso(-.1, .7, r2 + .4 * r3))
    # barra gasta: bainha virada, terra, fio puído
    al = 46 + 24 * PT.ruido(np.c_[s, 0 * s], 80, 3107, 3) + 10 * r2 + 6 * r3
    te = liso(al + 14, al - 30, sobe) * np.clip(.66 + .35 * r3 + .2 * r2, 0, 1)
    PT.pinta(q, AVENTAL["terra"], .58 * te)
    k = 1. if not le else 2.2
    su = PT.g_(sobe, 15.5, 1.5 * k)
    q["cor"], q["h"] = q["cor"] * (1 - .30 * su / (1 if not le else 1.5))[:, None], q["h"] + .9 * liso(16, 13, sobe) - .8 * su
    if not le:
        pt, _ = PT.pontos_de_linha(sobe, s, 12.5, 8., 4.6, .8)
        PT.pinta(q, AVENTAL["vale"], .55 * pt)
    pu = liso(6. * k, .5, sobe + 3.5 * r3) * liso(-.6, .4, r2)      # aresta comida
    PT.pinta(q, "#E2DAC2", .55 * pu)
    PT.pinta(q, AVENTAL["vale"], .55 * liso(9 * k, 0, sobe) * liso(.35, .8, PT.ruido(np.c_[s, sobe], 6 * k, 3108, 2, (1, 4), F.passo)))
    q["rug"] = np.clip(q["rug"] + (.96 - q["rug"]) * te, .68, .97)
    q["lista"] = risca * (1 - .58 * te)
    if nm == "avental_beirada":
        q["cor"] = q["cor"] * .90
    return q


def linho(F, nm):
    """Camisa, gola, fita e meias: linho de casa, amassado. A camisa um tom abaixo da rodilha, para o anel continuar a ser o mais claro."""
    p = I["p"]["avental" if nm == "fita" else "linho"]
    x, y, z = F.P.T
    ax, le = np.abs(x), F.leve
    X = F.P.astype(np.float32) @ BURACO
    b, v, c = _pal(AVENTAL if nm == "fita" else LINHO, "base", "vale", "crista")
    k = .93 if nm != "fita" else 1.04
    f = np.clip(PT.dobra(F, lin(p["base"]), lin(p["vale"]), lin(p["crista"])), -1.1, 1)
    n, am = PT.ruido(X, 30, 3111, 3, texel=F.passo), PT.ruido(X, 15, 3112, 2, texel=F.passo)
    q = PT.linho(F, b * k, v * .86, c * k, np.clip(f * .95 + .12 * n, -1.1, 1), .90, 1.7, .75)
    q["cor"], q["h"] = q["cor"] * (1 + .040 * am)[:, None], q["h"] + .5 * am
    if nm[:5] == "manga":
        J = I["junta"]["LeftForeArm"]
        co = np.exp(-((ax - J[0]) / 40) ** 2) * liso(J[1] - 5, J[1] + 25, y)
        PT.pinta(q, LINHO["sujo"], .42 * co * liso(-.8, .4, n) + .30 * liso(1215, 1190, z) * liso(260, 215, ax))      # cotovelo; suor da axila
        fr = np.sin(np.arctan2(y - J[1], z - J[2]) * 26) * liso(238, 208, ax)      # franzido na cava
        q["cor"], q["h"] = q["cor"] * (1 + .10 * fr - .20 * liso(222, 204, ax))[:, None], q["h"] + 1.2 * fr
    elif nm[:4] == "rolo":
        PT.pinta(q, LINHO["sujo"], .32 * liso(.1, .8, f) * liso(-.4, .5, n) + .26 * liso(455, 485, ax))      # molhado e seco cem vezes
        q["cor"] = q["cor"] * (1 - .22 * np.clip(-F.curva * 3, 0, 1))[:, None]
    elif nm == "gola":
        PT.pinta(q, LINHO["sujo"], np.clip(.34 + .30 * n, 0, .65))
    elif nm[:4] == "meia":
        q["cor"] = q["cor"] * .50
    return q


# ==========================================================================
# Lenço: lã fina cor de tijolo
# ==========================================================================
def lenco(F, nm):
    """O que o tira da pele e do cabelo: tinta mais funda, trama à vista, dobras de sombra viva que saem do nó e uma ourela crua a toda a volta."""
    import pecas as PE
    x, y, z = F.P.T
    le = F.leve
    X = F.P.astype(np.float32) @ BURACO
    b, v, c = _pal(LENCO, "base", "vale", "crista")
    r2, r3 = PT.ruido(X, 34, 3201, 3, texel=F.passo), PT.ruido(X, 10, 3202, 3, texel=F.passo)
    no = I["o"]["no"] * 1000
    D = F.P - no
    r = np.linalg.norm(D, axis=1)
    f = _sombra(F, "lenco")
    k = 1. if not le else 2.
    if nm == "lenco_ponta":                                   # a tira aberta: do nó à ponta, e de beira a beira
        cai = -F.v
        i = np.clip((cai / 6).astype(int), 0, 40)
        lo, hi = (np.array([fn(x[i == j]) if (i == j).any() else np.nan for j in range(41)]) for fn in (np.min, np.max))
        ok = np.isfinite(lo)
        lo, hi = (np.interp(cai / 6 - .5, np.arange(41)[ok], w[ok]) for w in (lo, hi))
        s = x - (lo + hi) / 2
        fi = 1 - .5 * liso(120, 170, cai)                     # três pregas que nascem no nó e abrem
        p = np.cos(s / (hi - lo + 1) * 2 * np.pi * 2.0 + .5) * fi
        f = np.clip(.9 * p - .5 * liso(26, 4, cai) + .15 * r2, -1.1, 1)
        d = np.minimum(np.minimum(x - lo, hi - x), F.v - F.v.min())
        d = np.where(cai > 22, d, 99.)
        along = cai
    else:
        a = np.degrees(np.arctan2(D[:, 2], np.abs(x) + 1e-3))
        p = np.zeros(len(F), np.float32)
        for a0, w, m in ((-12, 6., .8), (10, 7., 1.), (32, 7.5, 1.), (56, 8.5, .9), (78, 8., .7)):      # as rugas do modelo, mais fundas
            q_ = (a - a0 - .026 * (r - 50) * 10) / w
            p += m * (np.exp(-q_ * q_) - 1.05 * np.exp(-((q_ - 1.6) / .9) ** 2))
        p = p * liso(8, 28, r) * liso(175, 95, r)
        f = np.clip(.75 * f + .85 * p + .16 * r2, -1.1, 1.)
        d = (z - PE.borda_lenco(F.P / 1000) * 1000) if nm != "lenco_no" else np.full(len(F), 99.)
        along = np.where(np.abs(x) > 55, y - .8 * z, x)
        if nm == "lenco_no":
            f = np.clip(f + .8 * np.sin((x * .7 + z) * .42), -1.1, 1)
    corte = _corte(F, 4.) if nm != "lenco_no" else np.ones(len(F), np.float32)
    q = PT.pano(F, b, v, c, 1.9, "tafeta", .90, .120, .30, .045, "caban", 200, f, dob=.98, k_foto=1.1)
    q = _sem_fio(q, PT.pano(F, b, v, c, 1.9, "tafeta", .90, 0., 0., .045, None, 200, f, dob=.98, k_foto=0.), corte)
    n1 = PT.ruido(X, 90, 3203, 2)
    q["cor"] = q["cor"] * (1 + np.clip(.6 * n1 + .5 * r2, -1, 1)[:, None] * np.float32([.05, -.02, -.08]))      # tinta de casa, desigual
    if not le:
        fio = (1 - corte) * (PT.ruido(np.c_[F.u, F.v], 2.2, 3204, 1, (1, 10)) + PT.ruido(np.c_[F.u, F.v], 2.2, 3205, 1, (10, 1)))
        q["cor"] = q["cor"] * (1 + .075 * fio)[:, None]
        q["cor"] = PT.mix(q["cor"], c * 1.15, .30 * liso(.9, 1.6, fio))      # pelo cru que a tinta não pegou
    uso = liso(.30, 1., f + .35 * r3) * liso(-.6, .5, r2) + .35 * liso(3.5, 7, F.P[:, 2] - 1540) * liso(-.4, .5, r3)
    q["cor"] = PT.mix(q["cor"], c, np.clip(.40 * uso, 0, .6))
    # ourela crua, de tear: 5 de largo, com o sulco da bainha por dentro
    ou = liso(5.2 * k, 3.6 * k, d) * (d > -6)
    PT.pinta(q, LENCO["ourela"], .80 * ou * (1 - .30 * np.clip(-f, 0, 1)))
    if not le:
        q["cor"] = q["cor"] * (1 + ou * .10 * np.sin(along * 2 * np.pi / 3.2))[:, None]
    su = PT.g_(d, 7.6 * k, 1.5 * k)
    q["cor"], q["h"] = q["cor"] * (1 - .42 * su / (1 if not le else 1.6))[:, None], q["h"] + .7 * ou - .7 * su
    if not le:
        pt, _ = PT.pontos_de_linha(d, along, 11., 6.5, 3.6, .75)
        PT.pinta(q, LENCO["ourela"], .55 * pt * (d < 40))
    _tapa(q, .80 * ou)
    # debaixo do anel: só um resto de sombra, porque ele cai na `death`
    if nm in ("lenco", "lenco_barra"):
        q["cor"] = q["cor"] * (1 - .30 * liso(1534, 1550, z) * liso(125, 90, np.hypot(x, y + 50)))[:, None]
    q["cor"] = q["cor"] * (1 - .34 * liso(30, 12, r) * (nm != "lenco_no"))[:, None]
    return q


# ==========================================================================
# Pele, olhos, cabelo, sapatos
# ==========================================================================
ROSTO = dict(sobr=1491.5, boca=(24., 1415.6), frente=-112., x_orelha=76., labio=(3.4, 5.6), palpebra=6.4, cilio=3.8, cilio_b=4.6, fecha=.66, cor_labio="#9C5F50", corado="#B4715A", testa="#C79B80", frio="#93705F", sol=.20, sulco=1.2)
PELE, SOL = "#BD8F76", "#A06E54"


def cabeca(F):
    x, y, z = F.P.T
    ax, g = np.abs(x), PT.g_
    c = I["olho"]["olho_E"][0]
    k = np.where((ax < 6) & (z > 1430) & (z < 1470))[0]
    k = k[np.argmin(y[k])]                                    # ponta do nariz, medida
    M = dict(ROSTO, olho=(c[0] + .3, c[2] + .2), base=lin(PELE), queimado=lin(SOL), nariz=float(z[k]), y_nariz=float(y[k]))
    F.longe = .30 + .70 * F.longe
    q = PT.rosto(F, M)
    n = PT.ruido(F.P, 22, 3301, 3, texel=F.passo)
    fr = liso(-104, -128, y)
    xo, zo = M["olho"]
    w = 1. if not F.leve else 2.1
    PT.pinta(q, "#8E6656", .30 * g(z - .10 * (ax - xo), zo - 13, 5.) * g(ax, xo - 1, 13) * fr)
    L = .60 * sum(g(z - .04 * ax, zz + 1.1 * np.sin(x * .09 + zz), .85 * w) for zz in (1506., 1514.)) * liso(42, 24, ax) * fr      # duas rugas na testa
    L = L + .75 * sum(g(z, zo + dz + (ax - xo - 15) * dz * .12, .75 * w) for dz in (-5, 0, 4.5)) * liso(xo + 15, xo + 18, ax) * liso(xo + 32, xo + 23, ax)      # canto do olho
    L = L + .5 * g(ax, 5.5 + .05 * (z - 1490), .9 * w) * g(z, 1490, 6) * fr
    q["cor"], q["h"] = q["cor"] * (1 - .15 * np.clip(L, 0, 1.2))[:, None], q["h"] - .28 * L
    PT.boca_entreaberta(F, q, M, "#8E5A4B")
    u = np.clip((ax - 11) / 39, 0, 1)
    zs = 1491.5 + 3.4 * np.sin(np.pi * (.10 + .75 * u)) - 3.0 * u
    fio = PT.ruido(np.c_[ax - .9 * (z - zs), z + .5 * ax], 1.6 * (2 if F.leve else 1), 3302, 1, (1, 4))
    PT.pinta(q, "#54453A", (.62 if not F.leve else .72) * np.exp(-((z - zs) / (3.4 if not F.leve else 4.)) ** 2) * liso(8, 13, ax) * liso(53, 46, ax) * fr * np.clip(.62 + .55 * fio, 0, 1))
    if F.leve:                                                # a órbita, a ~3 mm por ponto: uma sombra só, igual dos dois lados
        PT.pinta(q, "#9C6C55", .30 * np.exp(-(((ax - xo) / 18) ** 2 + ((z - zo) / 8) ** 2) ** 2) * fr)
    q["cor"] = q["cor"] * (1 - .24 * liso(1386, 1362, z))[:, None]      # a cara faz sombra no pescoço
    PT.pinta(q, "#7C5844", .22 * liso(1300, 1288, z) * (.8 + .4 * n))
    q["rug"] = np.clip(q["rug"] + .01, .48, .75)
    return q


def olho(F, nm):
    c, r = I["olho"][nm]
    le = F.leve
    q = PT.olho(F, np.array(c) - [0, 0, .5], r, "#5A4B3A" if not le else "#4A3A2A", (-.27, .20) if not le else (-.20, .30))
    q["cor"] = q["cor"] * .92
    if le:                                                    # o buraco da malha tem bicos: fica o olho, uma amêndoa igual dos dois lados, e o resto é pele
        dx, dz = F.x - c[0] - .6 * np.sign(c[0]), F.z - c[2]
        k = liso(.80, 1.20, (dx / 10.2) ** 2 + ((dz - .2) / 5.0) ** 2)
        pe = np.exp(-((dz - 4.9 + .028 * dx * dx) / 1.6) ** 2)
        PT.pinta(q, "#35231A", .75 * pe * (np.abs(dx) < 11))
        PT.pinta(q, "#A97A62", k * (1 - .5 * pe))
        q["rug"] = q["rug"] + (.60 - q["rug"]) * k
    return q


def mao(F, nm):
    q = PT.mao(F, I["junta"], I["ponta"], lin(PELE), lin(SOL), .18, homem=False, unha="#CDA58F", sujo="#5E4030")
    ax, n = np.abs(F.x), PT.ruido(F.P, 16, 3311, 3, texel=F.passo)
    J = I["junta"]
    ag = liso(J["LeftHand"][0] - 70, J["LeftHand"][0] + 15, ax)      # vermelhas da água do linho
    PT.pinta(q, "#A65C48", np.clip(.30 + .16 * n, 0, .5) * ag * (.45 + .55 * liso(-.3, .4, F.N[:, 2])))
    return q


def cabelo(F, nm):
    p = I["p"]["cabelo"]
    if nm == "sobrancelha":
        return PT.sobrancelha(F, dict(base="#6A5A4B", ponta="#8A7A69", raiz="#43372D"))
    x, y, z = F.P.T
    b, pt, rz = (lin(p[k]) for k in ("base", "ponta", "raiz"))
    k = 1. if not F.leve else 3.
    lado = liso(48, 62, np.abs(x))                            # da risca do meio para as têmporas; ali, para baixo do lenço
    s = np.where(lado > .5, y - .25 * (z - 1480), z + .45 * np.abs(x)) + 1.2 * PT.ruido(F.P, 18, 3321, 2)
    t = np.where(lado > .5, z, np.abs(x))
    f1, f2 = PT.ruido(np.c_[s, t], 1.5 * k, 3322, 1, (1, 22)), PT.ruido(np.c_[s, t], 4.2 * k, 3323, 1, (1, 12))
    f = .55 * f1 + .55 * f2
    cor = PT.mix(np.broadcast_to(rz, (len(F), 3)), b, liso(-.85, .05, f))
    cor = PT.mix(cor, pt, .75 * liso(.10, .8, f))
    cor = cor * (1 - .55 * _linha(F, x, 1.4) * (y < -100))[:, None]
    ao = .45 * F.perto + .55 * F.longe
    cor = PT.mix(cor, rz * .6, np.clip(1 - ao, 0, 1) ** 1.2 * .6)
    return PT.saida(cor, np.clip(.72 - .10 * liso(.1, .9, f), .55, .85), .40 * f1 + .70 * f2)


def sapato(F, nm):
    x, y, z = F.P.T
    q = PT.couro(F, COURO, .60, quina=.9)
    r, r3 = PT.ruido(F.P, 26, 3331, 3, texel=F.passo), PT.ruido(F.P, 7, 3332, 2, texel=F.passo)
    y0 = float(y.min())
    bi = liso(y0 + 60, y0 + 6, y + 10 * r) * (z > 12) * liso(-.7, .4, r + .4 * r3)
    PT.pinta(q, COURO["quina"], .55 * bi)
    q["rug"] = q["rug"] + .12 * bi
    q = PT.terra_no_calcado(F, q, 11.)
    PT.pinta(q, SAIA["po"], .30 * liso(45, 10, z + 10 * r) * np.clip(.7 + .4 * r3, 0, 1))
    return q


# ==========================================================================
# Rodilha e vassoura: o volume é de Props; aqui a matéria
# ==========================================================================
def rodilha(F, c, PR):
    """Linho torcido: cordões de fio que correm com a volta, sulco fundo entre os gomos, buraco sem luz."""
    L, zona, le = c["loc"].astype(np.float32), c["zona"], F.leve
    Z = PR.ZONAS
    v, t = c["rel"][:, 0], c["rel"][:, 1]
    b, va, cr = _pal(LINHO, "base", "vale", "crista")
    n1, n2, n3 = PT.ruido(L, 60, 3401, 2), PT.ruido(L, 20, 3402, 3, texel=F.passo), PT.ruido(L, 6, 3403, 2, texel=F.passo)
    go = np.clip((1 - np.abs(2 * np.remainder(2 * v, 1) - 1)) ** 1.35 + .10 * n2, 0, 1)      # 0 no alto do gomo, 1 no fundo do sulco
    # cordões: N1 à volta da secção e N2 ao longo do anel, inteiros, para o fim casar com o começo
    N1, N2 = (34, 46) if not le else (12, 16)
    fa = N1 * v + N2 * t + .16 * n2 + .10 * n3
    i, e = np.floor(fa), np.remainder(fa, 1) - .5
    tom = PT._h(np.remainder(i, N1 + N2), 1, 4) - .5
    vale_ = liso(.26, .5, np.abs(e))
    fio = PT.ruido(np.c_[e * 6, t * 585 + 30 * i], 1.5, 3404, 1, (1, 9)) if not le else 0.
    cor = PT.mix(np.broadcast_to(b, (len(F), 3)), cr, np.clip(.62 - .9 * go + .30 * n1 + .35 * tom, 0, 1))
    cor = cor * (1 + .16 * tom + .06 * fio + .03 * n3)[:, None]
    cor = PT.mix(cor, va, (.50 if not le else .34) * vale_ * (1 - .5 * go))
    alto = L[:, 2] / PR.ROLO
    cor = PT.mix(cor, lin(LINHO["sujo"]), .55 * liso(.74, .98, alto + .06 * n2) * (1 - .5 * go) * liso(-.7, .4, n1 + .5 * n2))      # onde o cântaro pousa
    cor = PT.mix(cor, va * .80, np.clip(liso(.40, .95, go), 0, 1) * .92)
    cor = cor * (1 - .55 * liso(.80, 1, go))[:, None] * (1 - .42 * liso(.32, .02, alto))[:, None]
    raio = np.hypot(L[:, 0], L[:, 1])
    dentro = liso(80, 62, raio) * liso(.95, .30, alto)
    cor = cor * (1 - .58 * dentro)[:, None]                   # a parede de dentro já vai na sombra
    h = 2.2 * (1 - go ** 2) + (.75 if not le else 1.2) * (1 - vale_) * (1 - go) + .12 * fio
    q = PT.saida(cor, np.clip(.90 + .04 * go - .08 * liso(.8, 1, alto), .7, .96), h)
    w = zona == Z["ponta"]
    if w.any():
        dp = PT.ruido(np.stack([L[:, 1] * .8 - L[:, 0] * .6, (L[:, 0] * .8 + L[:, 1] * .6)], 1), 4., 3405, 2, (1, 9))
        cp = PT.mix(np.broadcast_to(b, (len(F), 3)), va, np.clip(.16 - .5 * dp + .6 * liso(128, 112, raio), 0, .85))
        q["cor"], q["h"] = np.where(w[:, None], cp, q["cor"]), np.where(w, 1.4 * dp, q["h"])
    w = zona == Z["fundo"]
    fu = lin("#33271E") * (1 - .72 * liso(18, 66, raio))[:, None] * (1 + .10 * n2)[:, None]
    q["cor"], q["rug"], q["h"] = np.where(w[:, None], fu, q["cor"]), np.where(w, .95, q["rug"]), np.where(w, 0, q["h"])
    return q


def vassoura(F, c, PR):
    L, zona, le = c["loc"].astype(np.float32), c["zona"], F.leve
    Z, O = PR.ZONAS, PR.ORIGEM_S
    n = len(F)
    ca = c["mat"] == "madeira"
    # eixos da vassoura na T-pose (deitada, molho para a frente): s ao comprido, l na largura do leque, e na grossura
    m = np.isin(zona, [Z["cabo"]])
    y0, x0, z0 = np.median(F.y[m] + L[m, 2]), np.median(F.x[m] + L[m, 1]), np.median(F.z[m] - L[m, 0])
    s, l_, g = (y0 - F.y) + O, x0 - F.x, F.z - z0
    from types import SimpleNamespace
    ob = SimpleNamespace(data=SimpleNamespace(polygons=range(100 if le else 1000)))      # o pintor só pergunta quantas faces há
    cor, rug, met, h = PR.pintor_vassoura({**c, "ob": ob})
    q = PT.saida(cor, rug, h, met)
    # ---- cabo: pau descascado, mais escuro onde a mão não vai, claro e liso nas pegas
    r1, r2 = PT.ruido(L, 40, 3501, 3, (1, 1, 3), F.passo), PT.ruido(L, 10, 3502, 2, (1, 1, 5), F.passo)
    pg = np.maximum.reduce([np.exp(-((s + 16 * r1 - a) / 90) ** 4) for a in (175., 500., 690.)])
    k = np.where(ca, 1., 0.)
    q["cor"] = q["cor"] * (1 - k * (.20 * (1 - pg) - .06 * pg + .08 * r1))[:, None]
    PT.pinta(q, "#6E5232", k * .40 * np.exp(-((pg - .35) / .20) ** 2))      # sebo à beira das pegas
    q["rug"] = np.where(ca, np.clip(q["rug"] + .10 * (1 - pg) - .06 * pg, .34, .9), q["rug"])
    # ---- giesta
    mo = np.isin(zona, [Z["tufo"], Z["miolo"], Z["haste"]]) & ~ca
    t = np.clip((s - 1060) / 440, 0, 1.05)
    ab = np.interp(s, [950, 1060, 1500], [.13, .24, 1.])      # o leque aberto: l / ab é o ramo, do atilho à ponta
    ra = l_ / ab
    if le:
        id_ = np.floor((ra + 190) / 47.5 + .12 * r1)
        face = np.where(zona == Z["miolo"], 7, np.where(g > 0, 0, 3))
        sorte = PT._h(id_, face, 9)
        claro = np.where(np.remainder(id_ + (g > 0), 2) < .5, .75, .12) + .30 * (sorte - .5)
    else:
        id_ = np.where(zona == Z["haste"], 40 + np.floor(ra / 9), np.round(L[:, 0] / 90) + 4 * np.round(L[:, 1] / 110))
        sorte = PT._h(id_, 2, 9)
        claro = np.where(np.remainder(np.round(L[:, 0] / 90), 2) < .5, .72, .20) + .40 * (sorte - .5)
    G = np.c_[(ra if le else ra * .45 + 7 * id_), g * 1.2, s]
    w = 1. if not le else 1.
    f1 = PT.ruido(G, 2.7 if not le else 12., 3503, 2, (1, 1, 30 if not le else 18))
    f2 = PT.ruido(G, 8. if not le else 26., 3504, 2, (1, 1, 22 if not le else 10))
    ramo = np.clip(claro + .42 * f2 + (.38 if not le else .22) * f1, 0, 1)      # ramos claros e escuros, lado a lado
    b, cl, es, va, po = _pal(GIESTA, "base", "claro", "escuro", "vale", "ponta")
    cg = PT.mix(PT.mix(np.broadcast_to(es, (n, 3)), b, liso(0, .5, ramo)), cl, liso(.42, .95, ramo))
    fr = np.exp(-(f1 / (.16 if not le else .20)) ** 2) * (.70 if not le else .40)      # frincha entre as hastes
    cg = PT.mix(cg, va, fr * (1 - .5 * t))
    cg = PT.mix(cg, va, .62 * liso(.20, .0, t))               # apertado no atilho, sem luz
    if le:                                                    # sombra a prumo entre os oito molhos, que abre para as pontas
        lb = np.abs(np.remainder((ra + 190) / 47.5, 1) - .5) * 2
        cg = cg * (1 - .62 * liso(.60, 1., lb) * liso(.05, .35, t) * (zona == Z["tufo"]))[:, None]
    else:
        nx = np.abs(c["nrm"][:, 0])                           # o flanco do tufo fica na sombra do vizinho
        cg = cg * np.where(zona == Z["tufo"], .40 + .60 * liso(.10, .75, nx), 1)[:, None]
    # pontas: secas, quase brancas, esfiapadas; do lado que varre, comidas e com terra
    fim = 1500 - 70 * liso(0, -170, l_)
    pt = liso(fim - 150, fim - 25, s + 26 * f2 + (14 * f1 if not le else 0))
    cg = PT.mix(cg, po, (.80 if not le else .72) * pt * (1 - .6 * fr))
    cg = PT.mix(cg, lin("#6B573A"), .50 * liso(fim - 26, fim - 2, s + 10 * f1) * liso(-.5, .5, r1))
    cg = np.where((zona == Z["miolo"])[:, None] & (not le), va * (.55 + .25 * f2)[:, None], cg)
    if le:
        cg = np.where((zona == Z["miolo"])[:, None], cg * .55, cg)
    # atilhos: dois cordéis cosidos ao través do molho, com o ponto que os prende
    at, pe = np.zeros(n, np.float32), np.zeros(n, np.float32)
    for s0, la in ((1128., 3.6), (1196., 3.6)):
        x_ = s - s0 + .00055 * l_ ** 2 * 1.0
        la = la if not le else 6.5
        at = np.maximum(at, liso(la, la * .62, np.abs(x_)))
        pe = np.maximum(pe, liso(la * 2.4, la, np.abs(x_)))
    tf = np.isin(zona, [Z["tufo"]] if not le else [Z["tufo"], Z["miolo"]])
    tor = np.sin((l_ + .9 * s) * 2 * np.pi / 6.5) if not le else 0.
    cg = cg * (1 - .55 * pe * tf)[:, None]
    cg = PT.mix(cg, lin(GIESTA["cordel"]) * (1 + .20 * tor * np.ones(n))[:, None] * (.62 + .38 * liso(.1, .7, np.abs(c["nrm"][:, 0])))[:, None], .94 * at * tf)
    ao = .45 * F.perto + .55 * F.longe
    cg = PT.mix(cg, va, np.clip(1 - ao, 0, 1) ** 1.2 * .55)
    q["cor"] = np.where(mo[:, None], cg, q["cor"])
    q["rug"] = np.where(mo, np.clip(.80 + .06 * fr - .05 * ramo + .05 * pt, .6, .95), q["rug"])
    q["h"] = np.where(mo, (1.1 if not le else 2.2) * (1 - fr) * liso(-1, 1, f1) + .6 * f2 + 1.6 * at * tf - .8 * pe * tf, q["h"])
    # ---- atado de vime: três voltas claras, com o vão escuro entre elas
    vi = zona == Z["vime"]
    x_ = np.remainder((s - 987) / 25., 1) - .5
    va_ = liso(.36, .48, np.abs(x_)) if not le else .8 * liso(.28, .5, np.abs(x_))
    fv = PT.ruido(np.c_[c["rel"][:, 0], s], 1.8 if not le else 7, 3505, 2, (26, 1), F.passo)
    cv = PT.mix(lin(GIESTA["vime"]) * (1 + .20 * fv)[:, None], va, .88 * va_) * (.70 + .30 * liso(0, .8, ao))[:, None]
    q["cor"] = np.where(vi[:, None], cv, q["cor"])
    q["rug"], q["h"] = np.where(vi, .60 + .2 * va_, q["rug"]), np.where(vi, .3 * fv - 2.2 * va_, q["h"])
    return q


def prop(nm, F, c):
    import props as PR
    return {"rodilha": rodilha, "vassoura": vassoura}[nm](F, c, PR)


# ==========================================================================
def peca(nm, F):
    q = _peca(nm, F)
    sup = np.array(I["sup"])[F.sup]
    k = np.zeros((len(F), 4), np.float32)
    for a, i in CANAL.items():
        k[:, i] = np.where(sup == a, 1, k[:, i])
    k *= 1 - np.broadcast_to(np.asarray(q.pop("tapa", 0.), np.float32), len(F))[:, None]
    k[:, 2] = q.pop("lista", 0.)
    if k.any():
        np.save(I["pasta"] / f"tinge_{nm}.npy", k.astype(np.float16))
    return q


def _peca(nm, F):
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        return olho(F, nm)
    if nm[:4] == "mao_":
        return mao(F, nm)
    if nm in ("cabelo", "sobrancelha"):
        return cabelo(F, nm)
    if nm == "saia":
        return saia(F, nm)
    if nm in ("saia_corpo", "saia_cintura") or nm[:4] == "cava":
        return corpete(F, nm)
    if nm == "saia_avesso":
        q = la(F, SAIA, np.full(len(F), -.2, np.float32), 0., True)
        PT.pinta(q, SAIA["lama"], .45 * liso(170, 112, F.z + 20 * PT.ruido(F.P, 40, 3601, 3, texel=F.passo)))
        return q
    if nm in ("avental", "avental_beirada"):
        q = avental(F, nm)
        k = np.array(I["sup"])[F.sup] == "avental__avesso"
        if k.any():
            r = avental(F.so(k), nm, True)
            for a in q:
                q[a][k] = r[a]
        return q
    if nm == "avental_avesso":
        return avental(F, nm, True)
    if nm in ("fita", "gola") or nm[:5] == "manga" or nm[:4] in ("rolo", "meia"):
        return linho(F, nm)
    if nm[:5] == "lenco":
        return lenco(F, nm)
    if nm[:6] == "sapato":
        return sapato(F, nm)
    if nm == "forro":
        return forro(F, np.array(F.nomes)[F.sup])
    raise ValueError(f"peça sem material: {nm}")


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * .7, .95)
    for x in np.unique(s):
        k = s == x
        G = F.so(k)
        z = np.full(len(G), -.3, np.float32)
        r = None
        if x.split("__")[0] == "saia":
            r = la(G, SAIA, z, 0., True)
        elif x.split("__")[0] == "lenco":
            b = lin(LENCO["avesso"])
            r = PT.pano(G, b, b * .5, b * 1.2, 1.9, "tafeta", .92, .08, .2, .05, None, f=z)
        if r:
            for a in q:
                q[a][k] = r[a]
    return q


# ==========================================================================
# Variações: o que se tinge
# ==========================================================================
def mascara(versao):
    """Vermelho = saia e corpete, verde = lenço, azul = riscas do avental; vermelho E verde juntos = cabelo e sobrancelha (assim cabem quatro
    peças em três canais, sem alfa: o cabelo é min(R, G), a saia R menos ele, o lenço G menos ele). O pó, o cordão e a ourela crua ficam de
    fora. Corre depois de `pintar` (sem `rapido`)."""
    import json

    from PIL import Image
    from scipy.ndimage import distance_transform_edt
    d = MT._pasta_base(SLUG, versao)
    z, info = np.load(d / "pontos.npz"), json.loads((d / "info.json").read_text(encoding="utf-8"))
    n = info["n"]
    m, a = np.zeros((n, n), bool), np.zeros((n, n, 4), np.float32)
    iy, ix = z["iy"].astype(int), z["ix"].astype(int)
    m[iy, ix] = True
    for i, nm in enumerate(info["pecas"]):
        k, f = z["peca"] == i, d / f"tinge_{nm}.npy"
        if f.exists():
            t = np.load(f)
            if len(t) != k.sum():
                raise SystemExit(f"{f.name} é de uma pintura rápida: rode `pintar` sem `rapido` antes da máscara")
            a[iy[k], ix[k]] = t
    y, x = distance_transform_edt(~m, return_distances=False, return_indices=True)
    a = MT._reduz(a[y, x], n // MT.LADO[versao])
    a = np.clip(np.stack([a[..., 0] + a[..., 3], a[..., 1] + a[..., 3], a[..., 2]], -1), 0, 1)
    f = pathlib.Path(__file__).resolve().parent / f"{MT.nome(SLUG, versao)}_mascara.png"
    Image.fromarray((np.round(a * 31) / 31 * 255 + .5).astype(np.uint8)[::-1]).save(f, optimize=True)
    MT.diz(f.name, f.stat().st_size // 1024, "KB")


def variar(versao, *a):
    """cor x (1 + peso x (fator - 1)) por peça, em linear: a mesma conta que o shader do jogo faz."""
    from PIL import Image
    *tons, saida = a
    c = T.linear(np.asarray(Image.open(MT.imagem(MT.mapas(SLUG, versao), "cor")).convert("RGB"), np.float32) / 255)
    m = np.asarray(Image.open(pathlib.Path(__file__).resolve().parent / f"{MT.nome(SLUG, versao)}_mascara.png"), np.float32) / 255
    ca = np.minimum(m[..., 0], m[..., 1])
    for (k, t), w in zip(zip(TONS, tons), (m[..., 0] - ca, m[..., 1] - ca, m[..., 2], ca)):
        c = c * (1 + w[..., None] * (np.float32(TONS[k][t]) - 1))
    Image.fromarray((np.clip(T.srgb(np.clip(c, 0, 1)), 0, 1) * 255 + .5).astype(np.uint8)).save(saida, quality=90, subsampling=0, optimize=True)


if __name__ == "__main__":
    {"mascara": mascara, "variar": variar}[sys.argv[1]](*sys.argv[2:])
