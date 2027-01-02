"""Materiais do Caçador Sombrio: couro negro de quina gasta, lã acolchoada, forro de prata, ferro, chifre, pele, cabelo e o luar. Tudo por código."""
import homem  # noqa: F401  (põe os caminhos)
import cena as Z
from cena import No, rgba

LUAR = "#CBC7DB"
DENTRO = "#1A1719"


def _ao(s, d, a=4):
    return s.n("AmbientOcclusion", samples=a, e={"Distance": d}).outputs["AO"]


def _torto(s, loc, esc, k):
    return s.n("VectorMath", operation="ADD", e={0: loc, 1: s.n("VectorMath", operation="SCALE", e={0: s.n("TexNoise", e={"Vector": loc, "Scale": esc}).outputs[1], "Scale": k}).outputs[0]}).outputs[0]


def _com_luar(s, bsdf):
    """A sombra violeta que o luar pinta nas paredes do corte e à volta (atributo `lume`, 0 a 1)."""
    k = s.atr("lume")
    e = s.n("Emission", e={"Color": s.mix(s.faixa(k, .55, 1.0), rgba("#5D4E7E"), rgba("#B7AECF")), "Strength": s.mat("MULTIPLY", s.mat("POWER", k, 1.6), .55)})
    e.name = "LUAR"
    return s.fim(s.n("AddShader", e={0: bsdf, 1: e}))


def couro(nome, claro, meio, escuro, gasto, rug=(.48, .68), gr=1.0, quanto=.92):
    """Couro grosso e oleado: manchas largas, poro, gretas nas dobras e a quina comida até ao cru."""
    s = No(nome)
    loc, q, dn, tom, cr = s.atr("loc", True), s.atr("quina"), s.atr("dentro"), s.atr("tom"), s.atr("crista")
    n1, n2, n3 = s.ruido(loc, 6, 6, .66), s.ruido(loc, 24, 6, .7), s.ruido(loc, 120, 4, .7)
    c = s.mix(s.faixa(n1, .34, .66), rgba(claro), rgba(meio))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .50, .74), .6), c, rgba(escuro))
    c = s.mix(s.mat("MULTIPLY", tom, .30), c, rgba("#A89C98"), "MULTIPLY")
    risco = s.mat("MAXIMUM", s.faixa(s.ruido(loc, 30, 3, .6, (1, .10, .5)), .65, .74), s.faixa(s.ruido(loc, 26, 3, .6, (.35, .5, 1.2)), .67, .74))
    c = s.mix(s.mat("MULTIPLY", risco, .13), c, rgba(gasto))
    ao = _ao(s, .035)
    suj = s.faixa(s.mat("ADD", ao, s.mat("MULTIPLY", s.mat("SUBTRACT", n2, .5), .5)), .88, .30)
    c = s.mix(s.mat("MULTIPLY", suj, .8), c, rgba("#100D0E"))
    # gretas onde o couro dobra
    gre = s.n("TexVoronoi", feature="DISTANCE_TO_EDGE", e={"Vector": _torto(s, loc, 20., .05), "Scale": 34.0}).outputs[0]
    rc = s.mat("MULTIPLY", s.faixa(gre, .05, .0), s.mat("MAXIMUM", s.faixa(n1, .55, .68), s.faixa(cr, .1, .7)))
    c = s.mix(s.mat("MULTIPLY", rc, .35), c, rgba("#120E0F"))
    roi = s.mat("SUBTRACT", s.mat("ADD", s.mat("MULTIPLY", s.ruido(loc, 26, 7, .78), .6), s.mat("MULTIPLY", s.ruido(loc, 9, 4, .6), .4)), .5)
    dob = s.faixa(s.mat("ADD", cr, s.mat("MULTIPLY", roi, 2.2)), .35, 1.25)                     # crista das dobras: só puída
    c = s.mix(s.mat("MULTIPLY", dob, .42), c, rgba(gasto))
    g = s.faixa(s.mat("ADD", q, s.mat("MULTIPLY", roi, 4.2)), .62, 1.25)
    c = s.mix(s.mat("MULTIPLY", g, quanto), c, s.mix(s.faixa(n2, .35, .65), rgba(gasto, .62), rgba(gasto, 1.1)))
    c = s.mix(s.mat("MULTIPLY", dn, .85), c, rgba(DENTRO))
    r = s.mat("ADD", s.faixa(n2, .3, .7, *rug), s.mat("MULTIPLY", suj, .15))
    r = s.mat("ADD", s.mat("SUBTRACT", r, s.mat("MULTIPLY", dob, .12)), s.mat("MULTIPLY", g, .12))
    poro = s.n("TexVoronoi", feature="DISTANCE_TO_EDGE", e={"Vector": _torto(s, loc, 60., .006), "Scale": 190.0 * gr}).outputs[0]
    h = s.mat("ADD", s.mat("ADD", s.mat("MULTIPLY", s.faixa(poro, .0, .16), .20), s.mat("MULTIPLY", n3, .35)), s.mat("MULTIPLY", n2, 1.1))
    h = s.mat("SUBTRACT", h, s.mat("ADD", s.mat("MULTIPLY", rc, .35), s.mat("MULTIPLY", risco, .18)))
    b = s.n("Bump", e={"Strength": .60, "Distance": .0032, "Height": h}).outputs[0]
    return _com_luar(s, s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Specular IOR Level": .34}))


def la(nome, claro, meio, escuro, desbota, fio=420., pelo=.12):
    """Lã feltrada: fosca, com pelo, borboto e crista desbotada."""
    s = No(nome)
    loc = s.atr("loc", True)
    n1, n2 = s.ruido(loc, 6, 6, .65), s.ruido(loc, 40, 6, .7)
    c = s.mix(s.faixa(n1, .34, .66), rgba(claro), rgba(meio))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .46, .68), .55), c, rgba(escuro))
    cr = s.mat("ADD", s.mat("MAXIMUM", s.atr("quina"), s.atr("crista")), s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(loc, 30, 6, .75), .5), 1.7))
    c = s.mix(s.mat("MULTIPLY", s.faixa(cr, .30, 1.1), .60), c, rgba(desbota))
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.ruido(loc, 3.4, 4, .6), .54, .70), .30), c, rgba(escuro))
    c = s.mix(s.faixa(_ao(s, .035), .90, .28, 0, .9), c, rgba(escuro, .55))
    c = s.mix(s.mat("MULTIPLY", s.atr("dentro"), .5), c, rgba(escuro))
    w = s.n("SeparateXYZ", e={0: loc})
    f1 = s.mat("MULTIPLY", s.mat("SINE", s.mat("MULTIPLY", s.mat("ADD", w.outputs[0], w.outputs[1]), fio * 6.283)), s.mat("SINE", s.mat("MULTIPLY", w.outputs[2], fio * 6.283)))
    h = s.mat("ADD", s.mat("MULTIPLY", f1, .07), s.mat("ADD", s.mat("MULTIPLY", s.ruido(loc, 150, 5, .75), .9), s.mat("MULTIPLY", n2, .8)))
    b = s.n("Bump", e={"Strength": .8, "Distance": .004, "Height": h}).outputs[0]
    return _com_luar(s, s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": .95, "Normal": b, "Specular IOR Level": .10, "Sheen Weight": pelo, "Sheen Roughness": .5, "Sheen Tint": rgba("#B8B4C0")}))


def ferro(nome="ferro"):
    s = No(nome)
    loc, q = s.atr("loc", True), s.atr("quina")
    n1, n2, n3 = s.ruido(loc, 9, 6, .64), s.ruido(loc, 34, 6, .7), s.ruido(loc, 150, 3, .7)
    c = s.mix(s.faixa(n1, .36, .62), rgba("#6C6A6E"), rgba("#45434A"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .48, .70), .6), c, rgba("#3A3436"))
    ao = _ao(s, .03)
    suj = s.faixa(s.mat("ADD", ao, s.mat("MULTIPLY", s.mat("SUBTRACT", n2, .5), .7)), .85, .30)
    c = s.mix(s.mat("MULTIPLY", suj, .85), c, rgba("#1B1617"))
    g = s.faixa(s.mat("ADD", q, s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(loc, 30, 7, .75), .5), 2.0)), .40, 1.0)
    c = s.mix(s.mat("MULTIPLY", g, .85), c, rgba("#B3B0B2"))
    r = s.mat("ADD", s.faixa(n2, .36, .64, .36, .52), s.mat("MULTIPLY", suj, .30))
    v = s.n("TexVoronoi", feature="SMOOTH_F1", e={"Vector": loc, "Scale": 60.0, "Smoothness": .4}).outputs[0]
    h = s.mat("ADD", s.mat("MULTIPLY", v, 1.2), s.mat("ADD", s.mat("MULTIPLY", n3, .12), s.mat("MULTIPLY", n2, .5)))
    b = s.n("Bump", e={"Strength": .40, "Distance": .004, "Height": h}).outputs[0]
    return _com_luar(s, s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Metallic": s.mat("SUBTRACT", .95, s.mat("MULTIPLY", suj, .8)), "Specular IOR Level": .4}))


def chifre(nome="chifre", claro="#A8916F", meio="#7A6248", fundo="#5E4836"):
    """Chifre polido: veio comprido, fundos castanhos, quina quase branca."""
    s = No(nome)
    loc, q = s.atr("loc", True), s.atr("quina")
    v, n1, n2 = s.ruido(loc, 60, 6, .7, (1, 1, .12)), s.ruido(loc, 11, 5, .6), s.ruido(loc, 44, 5, .7)
    c = s.mix(s.faixa(v, .36, .66), rgba(claro), rgba(meio))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n1, .50, .70), .6), c, rgba(fundo))
    c = s.mix(s.faixa(_ao(s, .02), .88, .30, 0, .9), c, rgba("#3A2A20"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.mat("ADD", q, s.mat("MULTIPLY", s.mat("SUBTRACT", n2, .5), 1.5)), .45, 1.0), .7), c, rgba("#E2D3B8"))
    b = s.n("Bump", e={"Strength": .45, "Distance": .003, "Height": s.mat("ADD", v, s.mat("MULTIPLY", n2, .5))}).outputs[0]
    return _com_luar(s, s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": s.faixa(n1, .3, .7, .40, .58), "Normal": b, "Specular IOR Level": .45, "Subsurface Weight": .08, "Subsurface Radius": (1, .7, .4), "Subsurface Scale": .004}))


def teixo(nome="teixo"):
    """Casca de teixo raspada e encerada: lascas ao alto, vermelho-arroxeado, sulcos fundos. `madeira` = bisel cortado, claro."""
    s = No(nome)
    loc, q, su, ma = s.atr("loc", True), s.atr("quina"), s.atr("sulco"), s.atr("madeira")
    n1, n2 = s.ruido(loc, 7, 6, .66), s.ruido(loc, 30, 6, .7)
    v = s.ruido(loc, 46, 6, .72, (1, 1, .16))
    c = s.mix(s.faixa(n1, .34, .66), rgba("#604845"), rgba("#433231"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(v, .46, .66), .55), c, rgba("#77594F"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .52, .74), .45), c, rgba("#33272A"))
    c = s.mix(s.mat("MULTIPLY", su, .9), c, rgba("#3A2629"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(_ao(s, .03), .90, .30), .8), c, rgba("#1C1113"))
    roi = s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(loc, 30, 7, .78), .5), 2.2)
    g = s.faixa(s.mat("ADD", q, roi), .55, 1.1)
    c = s.mix(s.mat("MULTIPLY", g, .6), c, rgba("#94796D"))
    an = s.ruido(loc, 90, 5, .7, (1, 1, .10))
    md = s.mix(s.faixa(an, .36, .66), rgba("#AE9C82"), rgba("#806D57"))
    md = s.mix(s.faixa(_ao(s, .012), .9, .3, 0, .8), md, rgba("#755D48"))
    c = s.mix(ma, c, md)
    r = s.mat("ADD", s.faixa(n2, .3, .7, .38, .54), s.mat("MULTIPLY", s.mat("MAXIMUM", su, s.mat("MULTIPLY", ma, .5)), .30))
    h = s.mat("ADD", s.mat("MULTIPLY", v, 1.6), s.mat("ADD", s.mat("MULTIPLY", n2, .7), s.mat("MULTIPLY", s.ruido(loc, 140, 4, .7), .25)))
    b = s.n("Bump", e={"Strength": .55, "Distance": .0035, "Height": h}).outputs[0]
    return _com_luar(s, s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Specular IOR Level": .45, "Coat Weight": s.mat("MULTIPLY", s.mat("SUBTRACT", 1.0, ma), .22), "Coat Roughness": .35}))


def pelo(nome="pelo"):
    """Pele de lobo: raiz escura, ponta clara; madeixas inteiras mais claras ou mais escuras."""
    s = No(nome)
    a, k, g = s.atr("ao_longo"), s.atr("tom"), s.atr("queima")
    c = s.mix(s.faixa(s.mat("ADD", a, s.mat("MULTIPLY", s.mat("SUBTRACT", k, .5), .55)), .22, .95), rgba("#332F34"), rgba("#9C969C"))
    c = s.mix(s.mat("MULTIPLY", g, .75), c, rgba("#2B272C"))
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": .72, "Specular IOR Level": .25}))


def luar(nome="luar", forca=.95):
    """O fundo do corte: miolo claro, corpo prata, violeta ao chegar à parede (atributo `fundo` = mm até à parede). Apagado é osso de couro cru."""
    s = No(nome)
    loc, d = s.atr("loc", True), s.atr("fundo")
    n = s.ruido(loc, 9, 4, .55)
    k = s.faixa(s.mat("ADD", d, s.mat("MULTIPLY", s.mat("SUBTRACT", n, .5), 9.0)), -1.0, 43.0)
    c = s.mix(s.faixa(k, .05, .40), rgba("#5D4E7E"), s.mix(s.faixa(k, .30, .74), rgba("#9F90BC"), s.mix(s.faixa(k, .80, 1.0), rgba(LUAR), rgba("#F5F3FA"))))
    fi = s.ruido(loc, 90, 5, .7, (1, 1, .08))                              # veio da madeira cortada, muito ao de leve
    forca = s.mat("MULTIPLY", s.mat("SUBTRACT", 1.0, s.atr("menos")), forca)     # `menos` = quanto este corte fica abaixo do máximo
    e = s.n("Emission", e={"Color": c, "Strength": s.mat("MULTIPLY", s.mat("MULTIPLY", s.faixa(k, .05, 1.0, .30, .95), s.faixa(fi, .3, .7, .82, 1.06)), forca)})
    e.name = "LUAR"
    b = s.n("Bump", e={"Strength": .4, "Distance": .003, "Height": fi}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": s.mix(s.faixa(fi, .35, .65), s.mix(k, rgba("#3E3552"), rgba("#A29DA8")), s.mix(k, rgba("#2E273E"), rgba("#77717F"))), "Roughness": .8, "Normal": b})
    return s.fim(s.n("AddShader", e={0: p, 1: e}))


def pele():
    """Pele de 44 anos ao vento: vermelho no nariz e nas maçãs, poro, rugas, sombra de barba."""
    s = No("pele")
    loc = s.atr("loc", True)
    rub, lab, som, bar = s.atr("rubor"), s.atr("labio"), s.atr("sombra"), s.atr("barba")
    n1, n2, n3 = s.ruido(loc, 14, 6, .66), s.ruido(loc, 70, 5, .7), s.ruido(loc, 300, 3, .7)
    c = s.mix(s.faixa(n1, .36, .66), rgba("#A67B67"), rgba("#8A6353"))
    c = s.mix(s.mat("MULTIPLY", rub, s.faixa(n1, .3, .6, .4, .85)), c, rgba("#8E4E40"))
    c = s.mix(s.mat("MULTIPLY", lab, .7), c, rgba("#7C463C"))
    c = s.mix(s.mat("MULTIPLY", som, .55), c, rgba("#543830"))
    c = s.mix(s.mat("MULTIPLY", bar, .55), c, rgba("#4E4540"))
    c = s.mix(s.faixa(_ao(s, .012), .9, .3, 0, .6), c, rgba("#40241C"))
    h = s.mat("ADD", s.mat("MULTIPLY", n3, .45), s.mat("ADD", s.mat("MULTIPLY", n2, .9), s.mat("MULTIPLY", s.atr("ruga"), -4.0)))
    b = s.n("Bump", e={"Strength": .40, "Distance": .0015, "Height": h}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": s.faixa(n2, .3, .7, .46, .64), "Normal": b, "Specular IOR Level": .40, "Subsurface Weight": .18, "Subsurface Radius": (1.0, .32, .18), "Subsurface Scale": .006}))


def olho():
    s = No("olho")
    r = s.atr("iris")
    n = s.ruido(s.atr("loc", True), 260, 4, .7)
    c = s.mix(s.faixa(n, .4, .7), rgba("#C4B8AC"), rgba("#A8907F"))
    c = s.mix(s.faixa(r, 1.06, .96), c, s.mix(s.faixa(s.mat("ADD", r, s.mat("MULTIPLY", s.mat("SUBTRACT", n, .5), .35)), .35, .9), rgba("#7A5334"), rgba("#2E1C12")))
    c = s.mix(s.faixa(r, .46, .40), c, rgba("#030302"))
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": .14, "Specular IOR Level": .55, "Coat Weight": .5, "Coat Roughness": .04}))


def cabelo(nome="cabelo", escuro="#3E3833", claro="#6E665F", branco="#B4ADA9"):
    """Castanho-cinza; os fios com `queima` alta são as têmporas grisalhas."""
    s = No(nome)
    k, g = s.atr("tom"), s.atr("queima")
    c = s.mix(s.faixa(k, .10, .95), rgba(escuro), rgba(claro))
    c = s.mix(s.faixa(s.mat("ADD", g, s.mat("MULTIPLY", s.mat("SUBTRACT", k, .5), .9)), .35, .85), c, rgba(branco))
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": .48, "Specular IOR Level": .40}))


def chao():
    """Chão da prancha: terra fria com geada rala, que se perde na névoa."""
    s = No("chao")
    pos = s.n("NewGeometry").outputs["Position"]
    n1, n2 = s.ruido(pos, 1.3, 7, .65), s.ruido(pos, 14, 6, .7)
    c = s.mix(s.faixa(n1, .35, .65), rgba("#2A2B31"), rgba("#16171B"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .5, .75), .5), c, rgba("#3A3B41"))
    b = s.n("Bump", e={"Strength": .8, "Distance": .03, "Height": n2}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": s.faixa(n1, .3, .7, .6, .95), "Normal": b, "Specular IOR Level": .22})
    r = s.n("VectorMath", operation="LENGTH", e={0: pos}).outputs["Value"]
    e = s.n("Emission", e={"Color": rgba(Z.NEVOA), "Strength": 1.0})
    return s.fim(s.n("MixShader", e={0: s.faixa(r, 4.0, 19), 1: p, 2: e}))


def materiais():
    couro("couro_negro", "#3A3538", "#2A2629", "#1A171A", "#94806C")
    couro("couro_fino", "#37312F", "#292526", "#1A1719", "#6E5F50", (.66, .86), 1.5, .6)
    couro("couro_capa", "#3F3B43", "#2C292F", "#131115", "#77727A", (.62, .82), 1.3, .85)
    couro("couro_castanho", "#553E33", "#3E2D26", "#251B17", "#94785F", (.60, .82))
    couro("couro_bota", "#4C3A31", "#372A24", "#211916", "#8A7159", (.60, .82))
    couro("couro_luva", "#513A30", "#3C2B25", "#251A16", "#8A6E57", (.52, .74), 1.6, .7)
    la("ardosia", "#605E64", "#4C4A51", "#343238", "#858189")
    la("calca", "#4B484D", "#3B393E", "#28262A", "#68646A", 520.)
    la("prata", "#A4A1AB", "#8F8C98", "#6A6774", "#C2BFC8", 360., .22)
    la("prata_suja", "#827E87", "#6D6973", "#4B4752", "#9A96A0", 360., .22)
    la("linha", "#8C7A67", "#736353", "#4C4035", "#A08E79", 900.)
    la("avesso", "#7E7061", "#6B5E51", "#473C34", "#9A8A78", 700.)
    la("pelo_couro", "#3A363B", "#2E2A2F", "#221F23", "#4A464B", 700.)
    ferro()
    chifre()
    chifre("chifre_claro", "#CFC0A4", "#A08A6C", "#7D664E")
    chifre("haste", "#97805F", "#5E4936", "#3F2E22")
    teixo()
    pelo()
    luar()
    pele()
    olho()
    cabelo()
    Z.mat_simples("pedra", "#4A4B50", "#26272C", 6, .9, relevo=.8, dist=.02)
    chao()
    Z.mat_negro()


def apaga():
    """Luar apagado: tira a emissão sem mexer no resto."""
    for m in Z.bpy.data.materials:
        for n in (m.node_tree.nodes if m.node_tree else ()):
            if n.name.startswith("LUAR"):
                for li in list(n.inputs["Strength"].links):
                    m.node_tree.links.remove(li)
                n.inputs["Strength"].default_value = 0
