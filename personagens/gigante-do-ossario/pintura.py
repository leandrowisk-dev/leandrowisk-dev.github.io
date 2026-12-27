"""A pintura da Besta do Ossário, por código: cada superfície é calculada na posição 3D do ponto (m), por isso não há emendas entre ilhas.
Entrada: os campos guardados por `materiais.py campos`. Saída: cor linear, normal, oclusão/aspereza/metal e emissão, a 2048."""
from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

import texturas as T

C = {  # paleta do design e os seus degraus
    "osso": "#DDD0AE", "quina": "#F3EBD3", "mel": "#A0835A", "ocre": "#BFA274", "veio": "#7E6644", "cinza": "#A79C86", "cova": "#241810", "racha": "#1E150E", "poro": "#3A2A1B",
    "dente": "#EDE3C4", "dente_velho": "#A88A55",
    "chifre": "#67503B", "chifre_crista": "#CBBD9F", "chifre_ponta": "#4A3526", "chifre_fio": "#8C7150", "chifre_vale": "#37291E",
    "ferro": "#5A4339", "ferrugem": "#6B4632", "ferro_escuro": "#2A211D", "ferrugem_viva": "#8A5230", "metal": "#A39C92",
    "corda": "#836C46", "corda_clara": "#A08658", "corda_funda": "#3A2D1C",
    "mortalha": "#4A4038", "mortalha_clara": "#8A7C6C", "mortalha_beira": "#15110E",
    "terra": "#33271C", "terra_clara": "#5A4632", "terra_seca": "#4A3A29", "luz": "#3DFFC4", "luz_miolo": "#B4FFE6", "orbita": "#130F0B"}


def lin(h):
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)


L = {k: lin(v) for k, v in C.items()}


def s(a, b, x):
    """0 em a, 1 em b, suave (a pode ser maior do que b)."""
    t = np.clip((x - a) / (b - a), 0, 1)
    return (t * t * (3 - 2 * t)).astype(np.float32)


def mix(c, d, f):
    d = L[d] if isinstance(d, str) else d
    return c + (d - c) * np.asarray(f, np.float32)[:, None]


def un(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def ruido(p, celula, sem, oit=4, per=.5, estica=None):
    q = p / np.asarray(estica, np.float32) if estica is not None else p
    return T.ruido3(q, celula, sem, oit, per)


def rede(p, sem):
    """Distância (em células) à parede mais próxima de um Voronoi 3D: a linha das rachas."""
    rng = np.random.default_rng(sem)
    tab = rng.random((1 << 16, 3)).astype(np.float32)
    i = np.floor(p).astype(np.int64)
    viz = [np.array([x, y, z]) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)]
    perto, d1 = np.zeros_like(p), np.full(len(p), 99., np.float32)
    for v in viz:
        c = i + v
        r = (c + tab[T._hash3(c[:, 0], c[:, 1], c[:, 2])] - p).astype(np.float32)
        d = (r * r).sum(1)
        m = d < d1
        perto[m], d1[m] = r[m], d[m]
    out = np.full(len(p), 9., np.float32)
    for v in viz:
        c = i + v
        r = (c + tab[T._hash3(c[:, 0], c[:, 1], c[:, 2])] - p).astype(np.float32)
        e = r - perto
        n = np.sqrt((e * e).sum(1))
        d = np.where(n > 1e-4, ((r + perto) * .5 * e).sum(1) / np.maximum(n, 1e-4), 9.)
        out = np.minimum(out, d)
    return out


# ==========================================================================
# Osso
# ==========================================================================
VALOR = {"cranio": 1.0, "queixo_e_dentes": .92, "punhos": 1.0, "crista": 1.0, "costelas": .80, "omoplatas": .97, "umeros": .95, "radios_e_cubitos": .95, "vertebras": .70, "bacia": .74, "femures": .84, "tibias_fibulas_patelas": .86, "pes": .84}
# manchas mel, desgaste das quinas e rachas de cada grupo (0 a 1)
MEL = {"cranio": 1.0, "costelas": .9, "crista": 1.0, "punhos": .95}
SEMENTE = 51                                                 # sorteio das rachas
OCRE = {"cranio": .42, "queixo_e_dentes": .3, "crista": 1.0, "punhos": .8, "omoplatas": .6}
RACHAS = {"cranio": .52, "punhos": .50, "crista": .455, "omoplatas": .48, "costelas": .53, "umeros": .43, "queixo_e_dentes": .66, "vertebras": .7}


def osso(g):
    """g = campos só dos pontos de osso. Devolve cor, aspereza, altura (m)."""
    X, loc, gr, cav, junta, nome = g["X"], g["loc"], g["gr"], g["cav"], g["junta"], g["nome"]
    n = len(X)
    por = lambda t, d: np.array([t.get(k, d) for k in g["grupos"]], np.float32)[g["pc"]]  # noqa: E731
    eh = lambda *k: np.isin(gr, k)  # noqa: E731
    comprido = ~eh("cranio", "queixo_e_dentes", "vertebras", "bacia", "omoplatas")
    # veio ao comprido do osso: nos crânios corre do focinho para a nuca; nas lâminas, ao longo da peça
    p = loc.copy()
    q = eh("cranio", "queixo_e_dentes")
    p[q] = p[q][:, [0, 2, 1]]
    q = eh("omoplatas")
    p[q] = p[q][:, [2, 1, 0]]
    largo = ruido(loc, .42, 11, 3, .5)                       # zonas grandes, calmas
    manchas = ruido(loc + .05 * (ruido(loc, .10, 5, 2)[:, None] - .5), .19, 12, 4, .55)
    recorte = ruido(loc, .045, 13, 3, .55)                   # parte a beira das manchas
    veio = ruido(p, .030, 14, 4, .55, (1, 1, 11))
    veio_l = ruido(p, .085, 15, 3, .5, (1, 1, 6))
    grao = ruido(loc, .010, 16, 2, .5)
    calma = s(.38, .60, largo)                               # 0 = zona lisa, 1 = zona trabalhada
    # --- cor
    c = np.repeat(L["osso"][None], n, 0)
    c = mix(c, "cinza", .55 * s(.54, .66, ruido(loc, .30, 17, 3) + .22 * (recorte - .5)))             # osso lavado pela chuva
    c = mix(c, "quina", .60 * s(.55, .30, largo) * s(.62, .40, manchas))                              # osso queimado do sol
    # cada osso esteve meio enterrado de um lado: a metade da terra ficou ocre, com a linha da terra marcada
    lado = un(np.random.default_rng(77).normal(size=(len(g["grupos"]), 3)) * [1, 1, 0])[g["pc"]].astype(np.float32)
    fundo_ = (loc[:, :2] * lado[:, :2]).sum(1)
    meio = np.array([np.median(fundo_[g["pc"] == i]) if (g["pc"] == i).any() else 0 for i in range(len(g["grupos"]))], np.float32)[g["pc"]]
    larg = np.array([np.percentile(np.abs(fundo_[g["pc"] == i] - meio[g["pc"] == i][0]), 85) if (g["pc"] == i).any() else 1 for i in range(len(g["grupos"]))], np.float32)[g["pc"]] + 1e-4
    enterrado = (fundo_ - meio) / larg + 2.6 * (manchas - .5) + .9 * (recorte - .5) + .5 * (veio_l - .5)
    ocre = s(.25, .75, enterrado) * por(OCRE, .75)
    linha = np.exp(-((enterrado - .25) / .16) ** 2) * por(OCRE, .75)
    c = mix(c, "ocre", .62 * ocre)
    c = mix(c, "mel", .30 * linha * (.4 + .6 * recorte))
    et = .26 * (manchas - .5) + .16 * (recorte - .5) + .10 * (veio_l - .5)                            # beira rasgada, para a mancha não acabar a direito
    ponta = np.where(comprido, np.maximum(s(.30, .0, g["eixo"] + et), s(.72, 1.0, g["eixo"] - et)), 0)
    perto = np.maximum(s(.11, .015, junta), .75 * ponta)
    q = eh("cranio")
    perto[q] = np.maximum(perto[q], s(.95, .55, g["ao2"][q]) + .5 * s(-1.75, -2.15, X[q, 1]))
    mel = s(.55, .74, .62 * manchas + .18 * recorte + .40 * perto + .10 * veio_l)
    c = mix(c, "mel", mel * (.58 + .40 * recorte) * por(MEL, .8))
    c = mix(c, "veio", .45 * s(.68, .90, .62 * manchas + .22 * recorte + .40 * perto) * por(MEL, .8))
    c = mix(c, "veio", .50 * s(.60, .80, veio_l) * s(.44, .62, manchas))
    c = mix(c, "veio", .52 * s(.57, .78, veio) * (.45 + .55 * calma))
    c = mix(c, "quina", .30 * s(.42, .24, veio) * calma)
    # hastes gretadas ao sol: fendas finas ao comprido, só em bocados
    greta = s(.018, .004, np.abs(ruido(p, .026, 18, 2, .5, (1, 1, 16)) - .5)) * s(.52, .64, ruido(loc, .24, 19, 3)) * (g["dente"] < .3)
    c = mix(c, "cova", .60 * greta)
    # quinas gastas, mais claras; covas escuras
    quina = s(-.30, -1.05, cav) * (.55 + .45 * s(.35, .6, recorte))
    c = mix(c, "quina", .72 * quina * (1 - .5 * s(.35, .8, mel)))
    cova = s(.22, 1.0, cav)
    c = mix(c, "veio", .55 * s(.05, .5, cav))
    c = mix(c, "cova", .72 * cova)
    # --- poros: só nas pontas esponjosas dos ossos, à volta do nariz e no alto da testa
    d1, _, val = T.voronoi3(loc, .021, 31)
    onde = perto * s(.47, .60, ruido(loc, .13, 32, 2)) + .55 * eh("cranio") * s(.60, .70, ruido(loc, .16, 33, 2))
    furo = s(.30, .16, d1) * (val > .35) * np.clip(onde, 0, 1) * (g["dente"] < .3)
    c = mix(c, "poro", .70 * furo)
    # --- rachas compridas e poucas: abrem e fecham, com os lábios gastos
    torce = np.stack([ruido(loc, .13, 41 + i, 3, .42) for i in range(3)], 1) - .5
    d = rede((p + .13 * torce) / np.array([.27, .27, .80], np.float32), SEMENTE)
    corta = por(RACHAS, .55)
    forca = s(corta, corta + .11, ruido(loc, .36, 45, 2) + .05 * (recorte - .5)) * (g["dente"] < .3)
    esp = .0140 * forca + 1e-5
    racha = np.clip(1.25 - d / esp, 0, 1) * (forca > .02)
    beira = np.clip(1 - np.abs(d - esp * 2.1) / (esp * 1.3), 0, 1) * (forca > .2)
    halo = np.exp(-(d / .05) ** 2) * forca
    c = mix(c, "mel", .42 * halo)
    c = mix(c, "quina", .40 * beira)
    c = mix(c, "racha", .92 * racha)
    # --- dentes
    de = g["dente"]
    cd = mix(np.repeat(L["dente"][None], n, 0), "dente_velho", np.clip(.75 * s(.42, .66, manchas) + .5 * s(.55, .75, veio), 0, 1))
    c = mix(c, cd, .85 * de)
    ondas_r = grao
    # --- valor por peça: separa costelas, omoplatas, espinha e crista
    v = por(VALOR, .9) * (.90 + .20 * g["tom_peca"])
    rug = .60 + .42 * (manchas - .5) + .14 * (ondas_r - .5) + .16 * mel + .10 * (veio - .5) + .10 * s(.2, .9, cav) - .15 * quina - .10 * s(.55, .30, largo) + .2 * racha + .15 * furo + .10 * ocre + .12 * greta
    rug = rug + (.36 - rug) * .8 * de
    ondas = ruido(p, .034, 20, 3, .5, (1, 1, 2.2))           # osso corroído: a superfície nunca é lisa
    alt = .0050 * (ondas - .5) * (.45 + .55 * calma) + .0022 * (veio - .5) * (.4 + .6 * calma) + .0016 * (veio_l - .5) + .0009 * (grao - .5) * (.3 + .7 * calma) - .0042 * racha + .0010 * beira - .0022 * furo - .0018 * greta - .0016 * mel * recorte + .0030 * (manchas - .5)
    return c * v[:, None], rug, alt, dict(mel=mel, racha=racha, recorte=recorte, manchas=manchas, veio=veio)


def fundo_do_osso(c, rug, g, m):
    """Profundidade: pé das pontas, raiz e lado de dentro das costelas, ventre da espinha, entre dedos, terra nos apoios, órbita."""
    P, N, gr, nome = g["P"], g["nh"], g["gr"], g["nome"]
    eh = lambda *k: np.isin(gr, k)  # noqa: E731
    k = np.ones(len(c), np.float32)
    rec = m["recorte"] - .5
    # entre ossos: contacto apertado e sombra larga
    junto = s(.80, .22, g["ao1"] + .25 * rec)
    c = mix(c, "cova", .62 * junto)
    k *= 1 - .42 * s(.72, .20, g["ao2"])
    q = eh("crista")
    if q.any():
        i = np.char.replace(nome[q], "crista_", "").astype(int) - 1
        a, b = g["crista"][i, 0], g["crista"][i, 1]
        t = ((P[q] - a) * (b - a)).sum(1) / ((b - a) ** 2).sum(1) + .14 * rec[q] + .22 * (m["manchas"][q] - .5)
        c[q] = mix(c[q], "veio", .55 * s(.52, .16, t))
        k[q] *= .30 + .70 * s(.13, .46, t)
        c[q] = mix(c[q], "quina", .24 * s(.60, .95, t) * (1 - m["racha"][q]))
    q = eh("costelas")
    if q.any():
        eixo = np.stack([np.zeros(q.sum()), P[q, 1], np.interp(P[q, 1], [-.7, 1.1], [1.62, 1.45])], 1)
        dentro = s(.10, -.45, (N[q] * un(P[q] - eixo)).sum(1))                                      # face virada para o peito
        t = g["eixo"][q] + .06 * rec[q]
        dentro = dentro * (1 - .68 * s(.50, .82, t))
        c[q] = mix(c[q], "veio", .60 * np.maximum(dentro, s(.30, .06, t)))
        k[q] *= (1 - .74 * dentro) * (.34 + .66 * s(.07, .34, t)) * (1 - .30 * s(.86, 1.0, t))
        # beira de cada fita mais escura do que o meio: de cima, as costelas separam-se
        k[q] *= 1 - .45 * s(.93, .55, g["ao2"][q]) * (1 - dentro)
    q = eh("vertebras", "bacia")
    k[q] *= 1 - .62 * s(.15, -.55, N[q, 2])
    q = eh("omoplatas")
    if q.any():
        c[q] = mix(c[q], "mel", .42 * s(-.05, .55, g["cav"][q]))
        dentro = s(.10, -.5, N[q, 0] * np.sign(P[q, 0]))
        k[q] *= 1 - .60 * dentro
        c[q] = mix(c[q], "quina", .35 * s(-.35, -1.0, g["cav"][q]))
    q = eh("queixo_e_dentes")
    k[q] *= 1 - .45 * s(.2, -.6, N[q, 2] * -1) * s(.75, .35, g["ao2"][q])
    q = eh("punhos", "pes")
    k[q] *= 1 - .40 * s(.70, .30, g["ao1"][q])
    # céu da boca e fundo do crânio
    q = eh("cranio")
    k[q] *= 1 - .50 * s(-.35, -.9, N[q, 2]) * s(.8, .4, g["ao2"][q])
    c = c * k[:, None]
    # terra: sobe dos nós dos dedos e das solas, com a beira rasgada; pega nas covas e larga as quinas
    q = eh("punhos", "pes", "radios_e_cubitos", "tibias_fibulas_patelas")
    z = P[:, 2] + .34 * (m["manchas"] - .5) + .16 * rec - .10 * np.clip(g["cav"], -1, 1) * -1
    lama = np.where(q, s(.50, .02, z), 0) * np.where(gr == "pes", .62 * (.55 + .9 * m["recorte"]), 1)
    seca = np.where(q, s(.62, .20, z), 0) * s(.45, .62, m["veio"])
    c = mix(c, "terra_seca", np.clip(.80 * lama + .22 * seca, 0, 1))
    c = mix(c, "terra", .60 * np.where(q, s(.17, .0, z), 0) * np.where(gr == "pes", .6, 1))
    rug = rug + (.93 - rug) * np.clip(lama + .4 * seca, 0, 1) + .10 * junto
    return c, rug


def orbita(c, rug, g, em):
    """A órbita funda e escura; a parede apanha a luz do disco."""
    q = np.where(g["gr"] == "cranio")[0]
    P = g["P"][q]
    lado = np.where(P[:, 0] >= 0, 1, -1)[:, None] * np.array([1, 0, 0], np.float32) + np.array([0, 1, 1], np.float32)
    d = P - g["olho"] * lado
    o = g["olhar"] * lado
    a = (d * o).sum(1)
    r = np.linalg.norm(d - o * a[:, None], axis=1)
    paraeixo = s(-.05, .45, -(g["nh"][q] * un(d - o * a[:, None])).sum(1))
    dentro = s(.105, .080, r) * np.maximum(paraeixo, s(.0, -.03, a)) * s(.075, .035, a)
    c[q] = mix(c[q], "orbita", .97 * dentro)
    rug[q] += (.72 - rug[q]) * dentro
    # luz: mais forte junto do disco, a morrer para o aro
    f = dentro * np.exp(-np.maximum(a + .012, 0) / .020) * s(-.12, -.02, a)
    em[q] += L["luz"] * (.115 * f)[:, None]
    aro = s(.135, .085, r) * (1 - dentro) * s(.09, .04, np.abs(a)) * paraeixo
    em[q] += L["luz"] * (.030 * aro)[:, None]
    return c, rug, em


# ==========================================================================
# Chifre, ferro, corda, pano, terra
# ==========================================================================
def chifre(g):
    X, P = g["X"], g["P"]
    c0 = g["loc"][:, 2] - g["loc"][:, 2].min()               # metros desde a raiz, pela curva
    t = c0 / c0.max()
    man = ruido(X, .16, 62, 4, .55)
    rec = ruido(X, .035, 63, 3, .55)
    fibra = ruido(g["loc"], .013, 61, 4, .55, (1, 1, 16))
    onda = np.sin((c0 + .006 * (rec - .5)) * 2 * np.pi / .045 + 2 * np.sin(c0 * 9))                   # os anéis da própria forma: + na crista
    vivo = s(.78, .42, t + .16 * (man - .5))                 # os anéis gastam-se antes da ponta
    puido = s(.40, .64, ruido(X, .085, 64, 3, .55))          # onde os anéis se gastaram e quase não se vêem
    onda = onda * (1 - .78 * puido)
    crista = s(-.35, .85, onda + 1.3 * (rec - .5) + .9 * (man - .5)) * vivo
    vale = s(.15, -.95, onda + 1.2 * (rec - .5)) * (.25 + .75 * vivo) * (1 - .62 * puido)
    c = mix(np.repeat(L["chifre"][None], len(X), 0), "chifre_ponta", .75 * s(.30, .72, t + .2 * (man - .5)))
    c = mix(c, "chifre_crista", crista * (.92 - .55 * s(.25, .75, t)) * (.72 + .28 * s(.62, .40, man)))
    c = mix(c, "chifre_vale", .86 * vale)
    c = mix(c, "chifre_vale", .55 * s(.54, .72, fibra) * (.45 + .55 * s(.3, .7, t)))
    c = mix(c, "chifre_fio", .40 * s(.44, .28, fibra) * s(.45, .75, t))
    c = c * (.32 + .68 * s(.0, .10, c0 + .03 * (rec - .5)))[:, None]                                   # raiz escura: solta o chifre da testa
    c = mix(c, "chifre_vale", .60 * s(.16, .03, c0.max() - c0))
    # fio gasto na quina de cima da ponta, para ela não se perder no chão escuro
    alto = s(.30, .85, g["nh"][:, 2] * .75 + .65 * g["nh"][:, 0] * np.sign(P[:, 0]))
    c = mix(c, "chifre_fio", .80 * alto * s(.50, .12, c0.max() - c0) * s(.30, .55, rec + .25 * (fibra - .5)))
    rug = .54 + .24 * (man - .5) + .22 * vale - .14 * s(.5, .85, t) - .10 * crista + .20 * (fibra - .5)
    alt = .0018 * (fibra - .5) + .0012 * (rec - .5) + .0020 * onda * vivo
    return c * (1 - .45 * s(.75, .25, g["ao2"]))[:, None], rug, alt


def ferro(g):
    X, P, nome = g["X"], g["P"], g["nome"]
    n = len(X)
    man, rec, pic = ruido(X, .055, 71, 4, .6), ruido(X, .016, 72, 3, .6), ruido(X, .0075, 73, 2, .5)
    c = mix(np.repeat(L["ferro"][None], n, 0), "ferro_escuro", .90 * s(.53, .36, man + .25 * (rec - .5)))
    c = mix(c, "ferrugem", .90 * s(.55, .66, man + .30 * (rec - .5)))
    c = mix(c, "ferrugem_viva", .60 * s(.64, .74, man + .35 * (rec - .5)))
    c = mix(c, "ferro_escuro", .70 * s(.60, .74, pic))
    # metal vivo só onde os aros roçam: lado de fora da argola, topos dos elos
    roca = np.zeros(n, np.float32)
    q = nome == "argola"
    ce = g["aro"].mean(0)
    r = np.linalg.norm(P[q] - ce, axis=1)
    roca[q] = s(.158, .169, r) * .9
    roca[q] = np.maximum(roca[q], s(-.10, -.14, P[q, 2] - ce[2]) * s(.142, .132, r))                 # onde a corrente pende
    for i in np.unique(nome[~q]):
        k = nome == i
        D = P[k] - P[k].mean(0)
        w = np.linalg.eigh(D.T @ D)[1][:, -1]
        u = np.abs(D @ w)
        u /= u.max()
        roca[k] = np.maximum(s(.74, .95, u), .72 * s(.80, .97, np.abs(D @ np.linalg.eigh(D.T @ D)[1][:, 1]) / np.abs(D @ np.linalg.eigh(D.T @ D)[1][:, 1]).max()))
    met = s(.34, .46, roca * (.45 + 1.0 * rec))
    c = mix(c, "metal", met)
    c = c * (1 - .50 * s(.70, .20, g["ao1"]) * (1 - met))[:, None]
    fosco = .90 - .30 * s(.53, .36, man) + .10 * (pic - .5)
    rug = fosco + (.34 + .20 * rec - fosco) * met
    alt = .0020 * (man - .5) + .0016 * (rec - .5) - .0012 * s(.60, .78, pic) - .0010 * met
    return c, rug, met, alt


def _eixo_da_corda(g, nome):
    """Linha do meio da corda, a mesma conta do desenho (`conceitos/coisas.py`: voltas e corda), e a direcção que olha para fora."""
    if nome == "voltas":
        a, b = g["voltas"].astype(float)
        d = un(b - a)
        u = un(np.array([0, 0, 1.]) - d * d[2])
        v = np.cross(d, u)
        rg, n, r = np.random.default_rng(2), 4, .036
        t = np.linspace(0, 1, n * 400)
        f = t * n * 2 * np.pi
        dz = np.interp(t * n, np.arange(n + 2), rg.normal(0, r * .5, n + 2))
        rd = .30 + np.interp(t * n * 2, np.arange(2 * n + 3), rg.normal(0, r * .35, 2 * n + 3))
        fora = u * np.cos(f)[:, None] + v * np.sin(f)[:, None]
        return a + (b - a) * t[:, None] + d * dz[:, None] + fora * rd[:, None], fora
    p = g[nome].astype(float)
    t = np.linspace(0, 1, 400)[:, None]
    c = p[0] * (1 - t) * (1 - 2 * t) + p[1] * 4 * t * (1 - t) + p[2] * t * (2 * t - 1)
    return c, np.repeat([[0, -1., 0]], 400, 0)


def corda(g):
    from scipy.spatial import cKDTree
    X, n = g["P"], len(g["P"])
    seg, gira, fora = np.zeros(n), np.zeros(n), np.ones(n)
    for i in np.unique(g["nome"]):
        q = g["nome"] == i
        c, f = _eixo_da_corda(g, i)
        L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
        k = cKDTree(c).query(X[q])[1]
        tg = un(np.gradient(c, axis=0))[k]
        o = un(f[k] - tg * (f[k] * tg).sum(1)[:, None])
        d = X[q] - c[k]
        x, y = (d * o).sum(1), (d * np.cross(tg, o)).sum(1)
        seg[q], gira[q] = L_[k] + (d * tg).sum(1), np.arctan2(y, x)
        fora[q] = np.cos(gira[q]) if i == "voltas" else 1
    # três cordões torcidos: uma volta inteira a cada 18 cm
    fase = 3 * (gira / (2 * np.pi) - seg / .18)
    x = np.abs((fase % 1) * 2 - 1)                           # 0 no meio do cordão, 1 no rego
    man, rec = ruido(X, .11, 82, 3), ruido(X, .03, 83, 3)
    q = np.stack([fase * .045 + seg * .0, seg, gira * .0], 1).astype(np.float32)
    fibra = ruido(q, .0085, 81, 3, .55, (1, 9, 1))
    rego = s(.52, .96, x + .22 * (rec - .5))
    c = mix(np.repeat(L["corda"][None], n, 0), "corda_clara", .85 * s(.65, .10, x) * (.35 + .65 * s(.35, .6, fibra)))
    c = mix(c, "corda_funda", .55 * s(.56, .70, fibra))
    c = mix(c, "terra_clara", .50 * s(.50, .66, man))
    c = mix(c, "corda_funda", .92 * rego)
    c = c * (.22 + .78 * s(-.25, .75, fora))[:, None]        # entre voltas, fundo
    c = c * (1 - .50 * s(.75, .22, g["ao2"]))[:, None]
    return c, .93 + .08 * (rec - .5) - .06 * s(.6, .1, x), .0095 * np.sqrt(np.clip(1 - x * x, 0, 1)) + .0024 * (fibra - .5)


def pano(g):
    uv, viv, X = g["tela"][:, :2], g["tela"][:, 2], g["X"]
    q = np.c_[uv, np.zeros(len(uv))].astype(np.float32)
    w = q + .012 * (ruido(q, .20, 90, 2)[:, None] - .5)
    urd, tra = ruido(w, .0115, 91, 2, .5, (1, 7, 1)), ruido(w, .0115, 92, 2, .5, (7, 1, 1))        # fios grossos, desiguais, nos dois sentidos
    trama = .5 * (urd + tra)
    man, rec = ruido(q, .34, 93, 4, .55), ruido(q, .055, 94, 4, .6)
    dobra = g["cav"]
    c = np.repeat(L["mortalha"][None], len(X), 0)
    c = mix(c, "mortalha_clara", .90 * s(.0, -.75, dobra + .5 * (man - .5)))
    c = mix(c, "mortalha_beira", .85 * s(.0, .75, dobra + .4 * (man - .5)))
    c = mix(c, "terra_clara", .40 * s(.52, .70, man))
    c = mix(c, "mortalha_clara", .34 * s(.55, .80, np.maximum(urd, tra)) * s(.66, .40, rec))
    c = mix(c, "mortalha_beira", .50 * s(.47, .30, trama))
    beira = s(.17, .015, viv + .10 * (ruido(q, .05, 95, 3, .6, (.35, 2.2, 1)) - .5))
    c = mix(c, "mortalha_beira", .90 * beira)
    baixo = s(.75, 1.5, uv[:, 1] + .3 * (man - .5))
    c = mix(c, "terra", .45 * baixo)
    c = c * (1 - .55 * s(.7, .2, g["ao2"]))[:, None]
    return c, .93 + .08 * (rec - .5) - .05 * s(0, -.8, dobra), .0042 * (trama - .5) + .0012 * (rec - .5)


def terra(g):
    X = g["X"]
    man, rec = ruido(X, .09, 96, 4, .6), ruido(X, .025, 97, 3, .6)
    raiz = np.char.startswith(g["nome"], "raiz")
    c = mix(np.repeat(L["terra"][None], len(X), 0), "terra_clara", np.where(raiz, .55, .40) * s(.45, .70, man))
    c = mix(c, "mortalha_beira", .65 * s(.52, .30, rec))
    return c * (1 - .5 * s(.7, .2, g["ao2"]))[:, None], .96 + .06 * (rec - .5), .006 * (man - .5) + .003 * (rec - .5)


# ==========================================================================
# Tudo junto
# ==========================================================================
def _sub(F, q):
    n = len(F["iy"])
    return {k: (v[q] if getattr(v, "shape", ())[:1] == (n,) else v) for k, v in F.items()}


def pintar(F, diz=print):
    """F = campos (dict). Devolve [cor, normal, orm, emissão] em (px, px, 3), linear, com as ilhas dilatadas."""
    px = int(F["px"])
    iy, ix = F["iy"].astype(int), F["ix"].astype(int)
    n = len(iy)
    cheio = np.zeros((px, px), bool)
    cheio[iy, ix] = True
    ind = ndi.distance_transform_edt(~cheio, return_distances=False, return_indices=True)

    def plano(x):
        Y = np.zeros((px, px, *x.shape[1:]), np.float32)
        Y[iy, ix] = x
        return Y[ind[0], ind[1]]
    F = dict(F)
    F["gr"], F["nome"] = F["grupos"][F["pc"]], F["nomes"][F["pc"]]
    for k, sg in (("ao1", 1.0), ("ao2", 1.6), ("ao3", 2.4), ("verde", 2.0)):                           # tira o grão do cálculo
        Y = np.zeros((px, px), np.float32)
        Y[iy, ix] = F[k]
        F[k] = (ndi.gaussian_filter(Y, sg) / (ndi.gaussian_filter(cheio.astype(np.float32), sg) + 1e-6))[iy, ix]
    F["tom_peca"] = np.random.default_rng(23).random(len(F["nomes"]))[F["pc"]].astype(np.float32)
    mat = F["mats"][F["pc"]]
    F["nh"] = np.where((mat == "corda")[:, None], F["N"], F["nh"])                                     # os cordões pintam-se de novo: o assado misturava as voltas vizinhas
    cor, rug, met, alt, em = np.zeros((n, 3), np.float32), np.full(n, .8, np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32), np.zeros((n, 3), np.float32)
    q = np.where(mat == "osso")[0]
    g = _sub(F, q)
    c, r, a, m = osso(g)
    c, r = fundo_do_osso(c, r, g, m)
    e = np.zeros_like(c)
    c, r, e = orbita(c, r, g, e)
    cor[q], rug[q], alt[q], em[q] = c, r, a, e
    diz("  osso pintado")
    for nomes, f in ((("chifre",), chifre), (("corda",), corda), (("mortalha",), pano), (("terra", "raiz"), terra), (("ferro",), ferro)):
        q = np.where(np.isin(mat, nomes))[0]
        if len(q):
            o = f(_sub(F, q))
            cor[q], rug[q], alt[q] = o[0], o[1], o[-1]
            if len(o) == 4:
                met[q] = o[2]
    em += _derramada(F)
    # olhos: miolo aceso que morre para a beira
    q = np.where(mat == "olho")[0]
    P = F["P"][q]
    lado = np.where(P[:, :1] >= 0, 1, -1) * np.array([1, 0, 0]) + np.array([0, 1, 1])
    d = P - (F["olho"] * lado)
    d[:, 2] -= .012
    u = np.linalg.norm(d * [1, 1, .62], axis=1) / .046
    em[q] = L["luz"] * (.10 + .90 * s(1.02, .62, u))[:, None]
    em[q] = mix(em[q], "luz_miolo", s(.62, .10, u))
    cor[q], rug[q] = L["luz"] * .05, .55
    diz("  resto pintado")
    nt = _normal(F, plano, cheio, alt, mat, iy, ix)
    ao = np.clip(.55 * F["ao2"] + .45 * F["ao1"], 0, 1) ** .9
    ao[mat == "olho"] = 1
    orm = np.stack([ao, np.clip(rug, .30, 1), np.clip(met, 0, 1)], 1)
    return [plano(x) for x in (np.clip(cor, .003, 1), nt * .5 + .5, orm, np.clip(em, 0, 1))]


def _derramada(F):
    """A luz dos olhos nas faces próximas: aro, costelas da frente por dentro, beira das omoplatas, corda, queixo. Nunca na crista nem nos punhos."""
    P, gr, nome = F["P"], F["gr"], F["nome"]
    alma = F["olho"] * [0, 1, 1] + [0, .30, -.05]
    d = np.linalg.norm(P - alma, axis=1)
    f = np.zeros(len(P), np.float32)
    v = np.clip(F["verde"] / (np.percentile(F["verde"][np.isin(gr, ("costelas", "corda", "omoplatas"))], 97) + 1e-9), 0, 1) ** .8
    q = np.isin(nome, ["costela_4_E", "costela_5_E", "costela_6_E"])
    f[q] = 1.45 * s(1.30, .45, d[q])
    q = gr == "omoplatas"
    f[q] = 1.0 * s(1.25, .55, d[q])
    q = gr == "corda"
    f[q] = .11 * s(1.0, .3, d[q])
    q = gr == "queixo_e_dentes"
    f[q] = .35 * s(.95, .25, d[q])
    return (L["luz"] * (.10 * f * v)[:, None]).astype(np.float32)


def _normal(F, plano, cheio, alt, mat, iy, ix):
    """Junta à normal da peça pesada o relevo pintado, com a medida real de cada texel."""
    px = cheio.shape[0]
    a, b = np.r_[1:px, px - 1], np.r_[0, 0:px - 1]
    Pp = plano(F["X"])
    H = ndi.gaussian_filter(plano(alt), .6)
    du, dv, hu, hv = Pp[:, a] - Pp[:, b], Pp[a] - Pp[b], H[:, a] - H[:, b], H[a] - H[b]
    den = ndi.binary_erosion(cheio)
    du, dv, hu, hv, den = (x[iy, ix] for x in (du, dv, hu, hv, den))
    nh, N, t = F["nh"], F["N"], F["T"]
    r1, r2 = np.cross(dv, nh), np.cross(nh, du)
    det = (du * r1).sum(1)
    ok = den & (np.abs(det) > 1e-10) & (np.linalg.norm(du, axis=1) < .03) & (np.linalg.norm(dv, axis=1) < .03)
    g = np.where(ok[:, None], (hu[:, None] * r1 + hv[:, None] * r2) / np.where(ok, det, 1)[:, None], 0)
    m = np.linalg.norm(g, axis=1, keepdims=True)
    g *= np.minimum(1, .9 / np.maximum(m, 1e-9))
    nn = un(nh - g)
    bt = np.cross(N, t) * F["S"][:, None]
    nt = un(np.stack([(nn * t).sum(1), (nn * bt).sum(1), np.maximum((nn * N).sum(1), .08)], 1))
    nt[mat == "olho"] = (0, 0, 1)
    return nt.astype(np.float32)
