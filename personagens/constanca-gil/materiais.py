"""Constança Gil: que superfície vai em cada peça e onde o ofício gastou. Os pintores estão em ../camponeses/comum/pintura.py;
o processo (base, pintar, aplicar, trocar), em ../camponeses/comum/materiais.py. Medidas em mm, T-pose."""
import numpy as np

from comum import pintura as PT
from comum.malha import lin, liso

# fotos de materiais.png: (título, azimute, altura, alvo, largura em m, luz)
CENTRO_X = -.13
CLOSES = [("rosto e lenço", 10, 0, (0, -.24, 1.40), .30, ""), ("chapéu de palha", 24, 30, (0, -.18, 1.50), .46, ""), ("vestido e saia apanhada", 32, 8, (.02, -.08, .82), .66, ""), ("remendo e barra, costas", 200, 8, (.02, .05, .66), .50, ""),
          ("dedais de cana e mão", 30, 28, (.10, -.44, 1.0), .30, ""), ("foice, estúdio de painéis", 14, 50, (-.36, -.42, .72), .46, "paineis"), ("manga e punho", 55, 10, (.22, -.25, 1.08), .40, ""), ("sapatos e barra", 25, 8, (.02, -.12, .16), .60, "")]
CLOSES_LEVE = [("rosto e gola", 10, 2, (0, -.22, 1.40), .46, ""), ("saia apanhada", 32, 8, (.02, -.08, .82), .66, ""), ("remendo, costas", 200, 8, (.02, .05, .70), .60, ""), ("foice, estúdio de painéis", 14, 50, (-.36, -.42, .72), .46, "paineis")]

I = {}
ZC, CY, Z_BAIXO = 1000., -50., 230.
ROSTO = dict(olho=(30.5, 1524.5), sobr=1538.5, boca=(23., 1455.), nariz=1488., y_nariz=-160., frente=-90., x_orelha=62., labio=(5.6, 7.6), palpebra=8.6, cilio=4.4, cilio_b=4.6, cor_labio="#94503F", corado="#A9674C", testa="#C8A180", frio="#9C7562", sol=.22)


def preparar(info, versao):
    I.clear()
    I.update(info, versao=versao, p=info["paleta"])


def _cores(k):
    d = I["p"][k]
    b = lin(d["base"]) * (.90 if k == "ruivo" else 1)
    return b, lin(d.get("vale", d.get("dobra", d["base"]))), lin(d["crista"]) if "crista" in d else np.clip(b * 1.16, 0, 1)


def ruivo(F, avesso=False, ponto=None, f=None):
    p = I["p"]["ruivo"]
    if avesso:
        a = lin(p["avesso"])
        F.cores = (a, a * .45, a * 1.35)
    else:
        F.cores = _cores("ruivo")
    if ponto:
        f = np.zeros(len(F), np.float32)
    return PT.la_ruiva(F, p, avesso, f, ponto)


def aveia(F, escuro=1., f=None):
    F.cores = _cores("aveia")
    p = I["p"]["aveia"]
    b = lin(p["base"]) * escuro
    return PT.la_aberta(F, b, lin(p["vale"]) * .85, np.clip(b * 1.20, 0, 1), f=f)


def linho(F, f=None):
    p = I["p"]["linho"]
    li, do = lin(p["base"]), lin(p["dobra"])
    F.cores = (li, do * .75, np.clip(li * 1.08, 0, 1))
    return PT.linho(F, li, do * .82, lin("#CFC4A8"), f)


def peca(nm, F):
    p = I["p"]
    s = np.array(F.nomes)[F.sup]
    if nm == "cabeca":
        return cabeca(F)
    if nm[:4] == "olho":
        c, r = I["olho"][nm]
        return PT.olho(F, c, r)
    if nm[:3] == "mao":
        F.sem_unha = ("LeftHandMiddle", "LeftHandRing", "LeftHandPinky") if nm == "mao_E" else ()
        q = PT.mao(F, I["junta"], I["ponta"], lin(p["pele"]["base"]), lin(p["pele"]["queimado"]), .30, homem=False)
        return q
    if nm == "cabelo":
        return PT.cabelo(F, p["cabelo"])
    if nm == "sobrancelha":
        return PT.sobrancelha(F, p["cabelo"])
    if nm in ("vestido_corpo", "vestido_gola") or nm[:5] in ("manga", "rolo_"):
        x = np.abs(F.x)                                       # ombro: corpo e manga se atravessam; sombra de um no outro virava remendo rasgado
        w = liso(1235, 1262, F.z) * (liso(150, 164, x) if nm == "vestido_corpo" else liso(222, 208, x) if nm[:5] == "manga" else 0)
        F.perto, F.longe = F.perto + (np.maximum(F.perto, .98) - F.perto) * w, F.longe + (np.maximum(F.longe, .96) - F.longe) * w
        q = ruivo(F)
        if nm[:5] == "manga":
            q["cor"] = q["cor"] * (1 + .045 * w)[:, None]
        # ombro e alto das costas desbotados de sol; axila e linha do cinto, não
        k = liso(1255, 1350, F.z) * (.75 + .25 * PT.ruido(F.P, 60, 5, 3, texel=F.passo)) if nm != "vestido_gola" else .5
        q = PT.gasto(q, .42 * k * (nm[:5] != "rolo_") + (.30 * liso(.10, .5, F.curva * 3) if nm[:5] == "rolo_" else 0), q["cor"] * PT.DESBOTA)
        if nm == "vestido_corpo":                             # gola: beirada virada e pesponto
            d, a = PT.bainha(F, lambda m: (m[:, 2] > 1330) & (np.abs(m[:, 0]) < 112))
            if F.leve:                                        # 10 mm são dois pontos do mapa: só o vinco da dobra, sem linha
                q["cor"] = q["cor"] * (1 - .30 * PT.g_(d, 12, 5))[:, None]
            else:
                q = PT.beira(F, q, d, a, 10., puido=.25, passo=7., ponto=3.6)
        return q
    if nm in ("saia_presa", "saia_aba", "presa_avesso", "saia_avesso", "remendo"):
        if nm == "remendo":
            return remendo(F)
        if nm == "saia_avesso":
            return aveia(F, .62, np.full(len(F), -.45, np.float32))
        q = ruivo(F, nm != "saia_presa")
        if nm == "saia_presa":
            d, a = PT.bainha(F, lambda m: m[:, 2] < 900, (0, CY))
            q = PT.beira(F, q, d, a, 14.)
            # a crista dos gomos roça no molho e na mão: desbota
            gomo = liso(150, 235, np.abs(F.x)) * PT.g_(F.z, 850, 75) * liso(-.1, .8, PT.dobra(F, *F.cores) + .5 * PT.ruido(F.P, 40, 6, 3, texel=F.passo))
            q = PT.gasto(q, .34 * gomo, q["cor"] * PT.DESBOTA)
            q = PT.poeira(F, q, 430, 60, forca=.22)
        return q
    if nm == "remendo_ponto":
        q = linho(F, np.zeros(len(F), np.float32))
        q["cor"] = q["cor"] * 1.05
        return q
    if nm == "saia_de_baixo":
        q = aveia(F)
        d, a = PT.bainha(F, lambda m: m[:, 2] < 300, (0, CY))
        q = PT.beira(F, q, d, a, 12., linha="#C9BD9E", puido=.45)
        # pesponto da tomada, 90 acima da barra
        t = F.z - (Z_BAIXO + 90) - 1.5 * np.sin(np.arctan2(F.x, F.y) * 9)
        fio, _ = PT.pontos_de_linha(t, a, 12.5, 9. if not F.leve else 20., 5.6 if not F.leve else 13., 1.0 if not F.leve else 2.4)
        q["cor"] = PT.mix(q["cor"], lin("#CFC4A8"), .6 * fio * (np.abs(t - 12) < 8))
        return PT.poeira(F, q, Z_BAIXO, 78, forca=.55)
    if nm[:4] == "meia":
        q = aveia(F, .90)
        c = .5 + .5 * np.sin(2 * np.pi * F.u / (4.4 if not F.leve else 11.))       # malha de agulha: colunas em pé
        q["cor"] = q["cor"] * (1 - .13 * (1 - c))[:, None]
        q["h"] = q["h"] + .30 * c
        return PT.poeira(F, q, 80, 150, forca=.40)
    if nm[:6] in ("sapato", "tira_E", "tira_D"):
        q = PT.couro(F, p["couro"], tira=nm[:4] == "tira")
        bico = liso(-165, -215, F.y) * liso(8, 20, F.z)
        q = PT.gasto(q, bico * (.45 + .35 * PT.ruido(F.P, 8, 7, 3, texel=F.passo)), lin(p["couro"]["quina"]) * 1.12, .66)
        return PT.terra_no_calcado(F, q, 9.) if nm[:6] == "sapato" else q
    if nm == "cinto":
        q = PT.couro(F, p["couro"], .56, 1., tira=True)
        return q
    if nm[:5] in ("lenco", "camis", "punho"):
        q = linho(F)
        if nm == "lenco":
            su = liso(1550, 1566, F.z) * liso(-60, -90, F.y)       # testa: mais liso e um pouco suado
            q["rug"] = q["rug"] - .06 * su
            q["cor"] = PT.mix(q["cor"], lin("#A89670"), .28 * su * (.6 + .4 * PT.ruido(F.P, 25, 8, 2)))
        if nm == "lenco_queda":
            d = np.minimum(F.z - 1235 + 60 * (F.ilha != F.ilha.min()), 999)
            q = PT.beira(F, q, np.abs(d), F.x, 12., linha="#D8CEB4", alt=.9, puido=.2)
        if nm[:5] == "punho":                                 # punho encardido de quem trabalha
            q["cor"] = PT.mix(q["cor"], lin("#8E7C5C"), .30 * liso(-.3, .9, PT.ruido(F.P, 20, 9, 3, texel=F.passo)))
        return q
    if nm == "forro":
        return forro(F, s)
    raise KeyError(nm)


def remendo(F):
    q = ruivo(F, ponto=I["p"]["ruivo"]["remendo"])
    du = np.minimum(PT.bainha_uv(F, "esq"), PT.bainha_uv(F, "dir"))
    dv = np.minimum(PT.bainha_uv(F, "baixo"), PT.bainha_uv(F, "alto"))
    b = np.minimum(du, dv)
    q["cor"] = q["cor"] * (1 - .45 * liso(7, 1, b))[:, None]
    q["h"] = q["h"] + 1.0 * liso(3, 9, b)
    if F.leve:                                                # na leve o ponto em cruz é pintado
        q["cor"] = PT.mix(q["cor"], lin("#CFC4A8"), .85 * PT.cruz(F))
    return q


def forro(F, s):
    """Verso das faces: o mesmo pano, na sombra."""
    q = PT.saida(F.cv * 1.1, .95)
    for x in np.unique(s):
        k = s == x
        G = F.so(k)
        G.leve = True
        f = np.full(len(G), -.40, np.float32)
        r = ruivo(G, x.endswith("avesso"), f=f) if x[:5] == "ruivo" else aveia(G, .8, f) if x[:5] == "aveia" else linho(G, f) if x == "linho" else PT.couro(G, I["p"]["couro"]) if x == "couro" else None
        if r:
            for a in q:
                q[a][k] = r[a]
    return q


def cabeca(F):
    p = I["p"]["pele"]
    M = dict(ROSTO, base=lin(p["base"]), queimado=lin(p["queimado"]))
    q = PT.rosto(F, M)
    # a testa coberta é mais clara; o cabelo some sob o lenço
    import pecas as PE
    k = liso(4, -4, PE.rosto(F.P.astype(float) / 1000) * 1000 - 3.5) * liso(1500, 1520, F.z) * (F.y < -50)
    x = PT.ruido(np.c_[F.x, F.z], 2.2, 12, 2, (1, 9))
    PT.pinta(q, lin("#4A2F20") * .8, .92 * k * (1 + .12 * x))
    q["cor"] = q["cor"] * (1 + .25 * k * x)[:, None]
    return q


def prop(nm, F, c):
    import props as PR
    if nm == "dedais":
        o = list(PR.OSSOS_DEDAIS.values())
        PR._qual_dedo = lambda c_: np.array([o.index(x) if x in o else 0 for x in c_["osso"]])      # o cordão segue a mão
    cor, rug, met, h = getattr(PR, "pintor_" + nm)(c)
    q = PT.saida(cor, rug, h, met)
    m = c["mat"]
    if nm == "chapeu":
        k = m == "palha"
        a = PT.ruido(F.P, 55, 21, 3, texel=F.passo)
        q["cor"][k] = (q["cor"] * (1 + .10 * a)[:, None] * (1 - .16 * np.clip(-a, 0, 1))[:, None])[k]
        q["rug"][k] = np.clip(q["rug"][k] + .07, .60, .9)     # palha seca: 0,72 no meio, 0,60 na crista
        ao = .5 * F.perto + .5 * F.longe
        q["cor"] = PT.mix(q["cor"], q["cor"] * lin("#7E6230") / lin("#CBA75C"), np.clip(1 - ao, 0, 1) * .55 * k)
    if nm == "foice":
        PT.aco(F, q, m == "ferro", m == "ferro__fio", 12.)
    return q
