"""Materiais da Bruxa do Fogo: lã queimada, linho, couro, cobre batido, madeira carbonizada, pele com fuligem, olhos, cabelo, brasa."""
import cena as Z
from cena import No, rgba


def _ao(s, d, a=4):
    return s.n("AmbientOcclusion", samples=a, e={"Distance": d}).outputs["AO"]


def couro(nome, claro, meio, escuro, gasto, rug=(.46, .74), gr=1.0, fenda=False):
    """Couro grosso: tom em manchas, quinas gastas até ao claro, vales com fuligem, poro e risco."""
    s = No(nome)
    loc, q, dn, tom = s.atr("loc", True), s.atr("quina"), s.atr("dentro"), s.atr("tom")
    n1, n2, n3 = s.ruido(loc, 7, 6, .66), s.ruido(loc, 26, 6, .7), s.ruido(loc, 110, 4, .7)
    c = s.mix(s.faixa(n1, .34, .66), rgba(claro), rgba(meio))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .50, .72), .6), c, rgba(escuro))
    c = s.mix(s.mat("MULTIPLY", tom, .35), c, rgba("#9C8C80"), "MULTIPLY")
    risco = s.ruido(loc, 34, 3, .6, (1, .10, .5))
    c = s.mix(s.mat("MULTIPLY", s.faixa(risco, .64, .74), .28), c, rgba(gasto))
    ao = _ao(s, .035)
    suj = s.faixa(s.mat("ADD", ao, s.mat("MULTIPLY", s.mat("SUBTRACT", n2, .5), .5)), .92, .35)
    c = s.mix(s.mat("MULTIPLY", suj, .85), c, rgba("#120D0A"))
    g = s.faixa(s.mat("ADD", q, s.mat("MULTIPLY", s.mat("SUBTRACT", s.mat("ADD", s.mat("MULTIPLY", s.ruido(loc, 22, 7, .75), .55), s.mat("MULTIPLY", n1, .45)), .5), 4.4)), .74, 1.42)
    c = s.mix(s.mat("MULTIPLY", g, .62), c, rgba(gasto))
    c = s.mix(s.mat("MULTIPLY", dn, .9), c, rgba("#0C0908"))
    kk = s.faixa(s.mat("ADD", s.atr("carvao"), s.mat("MULTIPLY", s.mat("SUBTRACT", n2, .5), 1.4)), .15, .85)
    c = s.mix(s.mat("MULTIPLY", kk, .85), c, rgba("#1A1614"))
    poro = s.n("TexVoronoi", feature="DISTANCE_TO_EDGE", e={"Vector": loc, "Scale": 210.0 * gr}).outputs[0]
    racha = s.n("TexVoronoi", feature="DISTANCE_TO_EDGE", e={"Vector": s.n("VectorMath", operation="ADD", e={0: loc, 1: s.n("VectorMath", operation="SCALE", e={0: s.n("TexNoise", e={"Vector": loc, "Scale": 20.0}).outputs[1], "Scale": .05}).outputs[0]}).outputs[0], "Scale": 30.0}).outputs[0]
    rc = s.mat("MULTIPLY", s.faixa(racha, .035, .0), s.faixa(n1, .54, .66))
    c = s.mix(s.mat("MULTIPLY", rc, .28), c, rgba("#160F0A"))
    r = s.mat("ADD", s.faixa(n2, .3, .7, *rug), s.mat("MULTIPLY", suj, .15))
    r = s.mat("SUBTRACT", r, s.mat("MULTIPLY", g, .06))
    h = s.mat("ADD", s.mat("ADD", s.mat("MULTIPLY", s.faixa(poro, .0, .14), .22), s.mat("MULTIPLY", n3, .35)), s.mat("MULTIPLY", n2, 1.3))
    h = s.mat("SUBTRACT", h, s.mat("MULTIPLY", rc, .22))
    b = s.n("Bump", e={"Strength": .55, "Distance": .0032, "Height": h}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Specular IOR Level": .30})
    if not fenda:
        return s.fim(p)
    # carvão aceso por dentro: rachas de duas grossuras, interrompidas, que se fecham até sumirem; brasa cheia só onde `fenda` é máxima
    k = s.atr("fenda")
    to = s.n("VectorMath", operation="ADD", e={0: loc, 1: s.n("VectorMath", operation="SCALE", e={0: s.n("TexNoise", e={"Vector": loc, "Scale": 22.0, "Detail": 6.0}).outputs[1], "Scale": .055}).outputs[0]}).outputs[0]
    v1 = s.n("TexVoronoi", feature="DISTANCE_TO_EDGE", e={"Vector": to, "Scale": 25.0}).outputs[0]
    v2 = s.n("TexVoronoi", feature="DISTANCE_TO_EDGE", e={"Vector": to, "Scale": 78.0}).outputs[0]
    m1, m2 = s.faixa(s.mat("ADD", s.ruido(loc, 19, 4, .6), s.mat("MULTIPLY", k, .10)), .46, .64), s.faixa(s.ruido(loc, 27, 4, .6), .52, .66)
    f1 = s.mat("MULTIPLY", s.faixa(s.mat("SUBTRACT", s.mat("MULTIPLY", k, .050), v1), -.010, .034), m1)
    f2 = s.mat("MULTIPLY", s.faixa(s.mat("SUBTRACT", s.mat("MULTIPLY", k, .050), v2), -.004, .050), s.mat("MULTIPLY", m2, .55))
    cheio = s.mat("MULTIPLY", s.faixa(s.mat("ADD", k, s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(loc, 60, 5, .7), .5), .9)), .92, 1.25), .75)
    fe = s.mat("MULTIPLY", s.mat("MAXIMUM", cheio, s.mat("MAXIMUM", f1, f2)), s.faixa(k, .02, .35))
    e = s.n("Emission", e={"Color": s.mix(s.faixa(fe, .15, .95), rgba("#B82406"), rgba("#FF8A26")), "Strength": s.mat("MULTIPLY", fe, 4.2)})
    e.name = "FOGO"
    return s.fim(s.n("AddShader", e={0: p, 1: e}))


def cobre(nome="cobre"):
    """Cobre batido em planos largos, escurecido: fuligem nos fundos, óxido castanho, quina clara."""
    s = No(nome)
    loc, q, dn, ful = s.atr("loc", True), s.atr("quina"), s.atr("dentro"), s.atr("fuligem")
    n1, n2, n3 = s.ruido(loc, 8, 6, .64), s.ruido(loc, 30, 6, .7), s.ruido(loc, 140, 3, .7)
    c = s.mix(s.faixa(n1, .36, .62), rgba("#A65A34"), rgba("#683722"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .46, .70), .75), c, rgba("#4B3026"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.ruido(loc, 13, 5, .6), .58, .74), .35), c, rgba("#8A4A5A"))        # roxo de recozido
    g = s.faixa(s.mat("ADD", q, s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(loc, 24, 7, .75), .5), 2.0)), .45, 1.05)
    ao = _ao(s, .035)
    suj = s.faixa(s.mat("ADD", ao, s.mat("MULTIPLY", s.mat("SUBTRACT", n2, .5), .7)), .88, .35)
    f2 = s.faixa(s.mat("ADD", ful, s.mat("MULTIPLY", s.mat("SUBTRACT", n2, .5), 1.2)), .25, .85)
    c = s.mix(s.mat("MULTIPLY", g, .75), c, rgba("#CC8256"))
    esc = s.mat("MAXIMUM", s.mat("MULTIPLY", suj, .9), s.mat("MAXIMUM", s.mat("MULTIPLY", f2, .85), dn))
    c = s.mix(esc, c, rgba("#17110F"))
    r = s.faixa(s.mat("ADD", s.mat("MULTIPLY", n2, .6), s.mat("MULTIPLY", n1, .4)), .36, .64, .30, .52)
    r = s.mat("ADD", r, s.mat("MULTIPLY", esc, .36))
    metal = s.mat("SUBTRACT", .96, s.mat("MULTIPLY", esc, .75))
    # martelo: planos com aresta mole
    v = s.n("TexVoronoi", feature="SMOOTH_F1", e={"Vector": loc, "Scale": 52.0, "Smoothness": .35}).outputs[0]
    h = s.mat("ADD", s.mat("MULTIPLY", v, 1.5), s.mat("ADD", s.mat("MULTIPLY", n3, .10), s.mat("MULTIPLY", n2, .35)))
    b = s.n("Bump", e={"Strength": .42, "Distance": .0045, "Height": h}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Metallic": metal, "Specular IOR Level": .4}))


def la(nome, claro, meio, medio, escuro, desbota, queima=True, trama=330, brilho=.10):
    """Lã grossa: não brilha. Crista desbotada, vale escuro, fio torcido e pelo; a barra queimada passa a carvão."""
    s = No(nome)
    uv, pos = s.atr("tela", True), s.n("NewGeometry").outputs["Position"]
    n1, n2 = s.ruido(uv, 3.2, 6, .65), s.ruido(uv, 15, 6, .7, (1, .35, 1))
    c = s.mix(s.faixa(n1, .34, .66), rgba(claro), rgba(meio))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .48, .74), .6), c, rgba(medio))
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.ruido(uv, 6, 5, .7), .55, .74), .40), c, rgba(desbota))
    cr = s.mat("ADD", s.atr("crista"), s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(uv, 30, 6, .75), .5), 1.6))
    c = s.mix(s.mat("MULTIPLY", s.faixa(cr, .15, 1.0), .55), c, rgba(desbota))
    c = s.mix(s.mat("MULTIPLY", s.faixa(cr, -.10, -.95), .70 if queima else .25), c, rgba(escuro))
    n4 = s.ruido(uv, 4.5, 7, .72, (1, .45, 1))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n4, .55, .70), .35 if queima else .18), c, rgba(escuro))
    c = s.mix(s.faixa(_ao(s, .10), .85, .25, 0, .88), c, rgba(escuro))
    r = .95
    if queima:
        k = s.atr("carvao")
        n3 = s.ruido(uv, 60, 6, .75)
        kk = s.faixa(s.mat("ADD", k, s.mat("MULTIPLY", s.mat("SUBTRACT", n3, .5), .8)), .15, .85)
        c = s.mix(s.mat("MULTIPLY", s.faixa(kk, .02, .45), .75), c, rgba("#4A2A1A"))                  # chamuscado antes do carvão
        c = s.mix(kk, c, s.mix(s.faixa(n3, .4, .7), rgba("#211D1B"), rgba("#4A4541")))
    c = s.mix(s.mat("MULTIPLY", s.atr("avesso"), .65), c, rgba("#1B110D"))
    br = s.mat("MULTIPLY", s.atr("lume"), s.faixa(s.ruido(uv, 90, 5, .7), .42, .60))
    w = s.n("SeparateXYZ", e={0: uv})
    a1, a2 = s.mat("MULTIPLY", w.outputs[0], trama * 6.283), s.mat("MULTIPLY", w.outputs[1], trama * 6.283)
    fio = s.mat("SINE", s.mat("ADD", s.mat("ADD", a1, a2), s.mat("MULTIPLY", s.mat("SINE", a2), .8)))
    h = s.mat("ADD", s.mat("MULTIPLY", fio, .16), s.mat("ADD", s.mat("MULTIPLY", s.ruido(uv, 80, 5, .7), 1.3), s.mat("MULTIPLY", n2, 1.6)))
    b = s.n("Bump", e={"Strength": .75, "Distance": .004, "Height": h}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Specular IOR Level": .10, "Sheen Weight": brilho, "Sheen Roughness": .55, "Sheen Tint": rgba("#A08678")})
    em = s.n("Emission", e={"Color": s.mix(s.faixa(br, .2, .8), rgba("#C8300A"), rgba("#FF9A30")), "Strength": s.mat("MULTIPLY", br, 9.0)})
    em.name = "FOGO"
    p = s.n("AddShader", e={0: p, 1: em})
    viv = s.mat("ADD", s.atr("vivo"), s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(uv, 130, 5, .7, (1, .22, 1)), .5), 1.1))
    return s.fim(s.n("MixShader", e={0: s.mat("GREATER_THAN", viv, 0.0), 1: s.n("BsdfTransparent"), 2: p}))


def pano_peca(nome, claro, meio, escuro, fio=420.):
    """Pano das peças por campo (calças, pano do pescoço): sem tela, só ruído no espaço do corpo."""
    s = No(nome)
    loc = s.atr("loc", True)
    n1, n2 = s.ruido(loc, 6, 6, .65), s.ruido(loc, 40, 6, .7)
    c = s.mix(s.faixa(n1, .34, .66), rgba(claro), rgba(meio))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .46, .68), .7), c, rgba(escuro))
    kk = s.faixa(s.mat("ADD", s.atr("carvao"), s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(loc, 34, 6, .75), .5), 1.3)), .15, .85)
    c = s.mix(s.mat("MULTIPLY", s.faixa(kk, .02, .45), .7), c, rgba("#3E2216"))
    c = s.mix(kk, c, s.mix(s.faixa(n2, .4, .7), rgba("#1E1A18"), rgba("#3A3532")))
    c = s.mix(s.faixa(_ao(s, .035), .92, .30, 0, .9), c, rgba(escuro))
    w = s.n("SeparateXYZ", e={0: loc})
    f1 = s.mat("MULTIPLY", s.mat("SINE", s.mat("MULTIPLY", w.outputs[0], fio * 6.283)), s.mat("SINE", s.mat("MULTIPLY", w.outputs[2], fio * 6.283)))
    h = s.mat("ADD", s.mat("MULTIPLY", f1, .22), s.mat("ADD", s.mat("MULTIPLY", s.ruido(loc, 160, 4, .7), .6), s.mat("MULTIPLY", n2, .8)))
    b = s.n("Bump", e={"Strength": .8, "Distance": .004, "Height": h}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": .93, "Normal": b, "Specular IOR Level": .12, "Sheen Weight": .08, "Sheen Roughness": .5}))


def pegada(nome="pegada"):
    """Marca no chão: fuligem que se esbate e, dentro da sola, brasa em fendas. `forca` = 1 acabada de pisar, 0 só fuligem."""
    s = No(nome)
    loc, sol, fo = s.atr("loc", True), s.atr("sola"), s.atr("forca")
    n, m = s.ruido(loc, 26, 6, .7), s.ruido(loc, 90, 5, .7)
    treme = s.mat("ADD", s.mat("MULTIPLY", s.mat("SUBTRACT", n, .5), 5.0), s.mat("MULTIPLY", s.mat("SUBTRACT", m, .5), 1.8))
    d = s.mat("ADD", sol, treme)                                          # cm: negativo dentro da sola
    alfa = s.mat("MAXIMUM", s.faixa(d, .8, -.4, 0, .97), s.faixa(d, 7.5, .5, 0, .62))
    to = s.n("VectorMath", operation="ADD", e={0: loc, 1: s.n("VectorMath", operation="SCALE", e={0: s.n("TexNoise", e={"Vector": loc, "Scale": 24.0, "Detail": 6.0}).outputs[1], "Scale": .06}).outputs[0]}).outputs[0]
    v = s.n("TexVoronoi", feature="DISTANCE_TO_EDGE", e={"Vector": to, "Scale": 46.0}).outputs[0]
    den = s.faixa(d, .5, -.6)
    br = s.mat("MULTIPLY", den, s.mat("MAXIMUM", s.mat("MULTIPLY", s.faixa(v, .09, .01), s.faixa(m, .38, .58)), s.mat("MULTIPLY", s.faixa(n, .40, .62), fo)))
    br = s.mat("MULTIPLY", br, s.mat("ADD", .16, s.mat("MULTIPLY", fo, .9)))
    e = s.n("Emission", e={"Color": s.mix(s.faixa(br, .10, .80), rgba("#A82206"), rgba("#FF9A30")), "Strength": s.mat("MULTIPLY", br, 5.0)})
    e.name = "FOGO"
    p = s.n("BsdfPrincipled", e={"Base Color": s.mix(s.faixa(m, .4, .65), rgba("#0D0B0A"), rgba("#262220")), "Roughness": .95, "Specular IOR Level": .1})
    return s.fim(s.n("MixShader", e={0: alfa, 1: s.n("BsdfTransparent"), 2: s.n("AddShader", e={0: p, 1: e})}))


def madeira():
    """Tábua queimada: pele de carvão em escamas, veio, e o castanho só onde a mão gastou."""
    s = No("tabua")
    loc = s.atr("loc", True)
    v, n = s.ruido(loc, 40, 6, .7, (1, 1, .05)), s.ruido(loc, 6, 5)
    c = s.mix(s.faixa(v, .36, .66), rgba("#3A312B"), rgba("#1A1614"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n, .52, .72), .55), c, rgba("#5A4433"))
    es = s.n("TexVoronoi", feature="DISTANCE_TO_EDGE", e={"Vector": s.n("VectorMath", operation="MULTIPLY", e={0: s.n("VectorMath", operation="ADD", e={0: loc, 1: s.n("VectorMath", operation="SCALE", e={0: s.n("TexNoise", e={"Vector": loc, "Scale": 26.0}).outputs[1], "Scale": .03}).outputs[0]}).outputs[0], 1: (110, 110, 34)}).outputs[0], "Scale": 1.0}).outputs[0]
    fen = s.mat("MULTIPLY", s.faixa(es, .10, .0), s.faixa(n, .58, .40))
    c = s.mix(s.mat("MULTIPLY", fen, .6), c, rgba("#080706"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(s.mat("ADD", s.atr("quina"), s.mat("MULTIPLY", s.mat("SUBTRACT", v, .5), 1.4)), .4, 1.0), .55), c, rgba("#8A6D50"))
    c = s.mix(s.faixa(_ao(s, .04), .85, .3, 0, .8), c, rgba("#0B0908"))
    h = s.mat("SUBTRACT", v, s.mat("MULTIPLY", fen, 1.6))
    b = s.n("Bump", e={"Strength": .8, "Distance": .005, "Height": h}).outputs[0]
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": s.faixa(n, .3, .7, .62, .9), "Normal": b, "Specular IOR Level": .3}))


def prega_brasa(forca=9.0):
    """Couro das pregas: quina gasta; no fundo, brasa partida que passa de vermelho escuro a laranja."""
    s = No("prega")
    loc, q, br = s.atr("loc", True), s.atr("quina"), s.atr("brasa")
    n1, n2 = s.ruido(loc, 9, 6, .66), s.ruido(loc, 44, 6, .7)
    c = s.mix(s.faixa(n1, .36, .66), rgba("#5A3826"), rgba("#2E1C13"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(n2, .48, .72), .6), c, rgba("#1A110C"))
    g = s.faixa(s.mat("ADD", q, s.mat("MULTIPLY", s.mat("SUBTRACT", s.ruido(loc, 26, 7, .75), .5), 1.9)), .50, 1.10)
    c = s.mix(s.mat("MULTIPLY", g, .85), c, rgba("#9C7350"))
    c = s.mix(s.faixa(br, .05, .6), c, rgba("#0A0706"))
    h = s.mat("ADD", s.mat("MULTIPLY", n2, 1.2), s.mat("MULTIPLY", s.ruido(loc, 130, 4, .7), .4))
    b = s.n("Bump", e={"Strength": .6, "Distance": .0035, "Height": h}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": s.faixa(n2, .3, .7, .50, .78), "Normal": b, "Specular IOR Level": .35})
    n4, n5 = s.ruido(loc, 11, 4, .55), s.ruido(loc, 75, 5, .7)
    k = s.mat("MULTIPLY", br, s.faixa(s.mat("ADD", s.mat("MULTIPLY", n4, .65), s.mat("MULTIPLY", n5, .35)), .34, .58, .40, 1.0))
    cor = s.mix(s.faixa(k, .12, .50), rgba("#7A1404"), s.mix(s.faixa(k, .45, .95), rgba("#F0560E"), rgba("#FFB040")))
    e = s.n("Emission", e={"Color": cor, "Strength": s.mat("MULTIPLY", s.faixa(k, .06, .85, 0, 1), forca)})
    e.name = "FOGO"
    return s.fim(s.n("AddShader", e={0: p, 1: e}))


def pele():
    """Pele de 52 anos ao lume: vermelho nas maçãs e no nariz, sardas, poro; fuligem dos dedos ao cotovelo, a esbater."""
    s = No("pele")
    loc = s.atr("loc", True)
    ful, rub, lab, som = s.atr("fuligem"), s.atr("rubor"), s.atr("labio"), s.atr("sombra")
    n1, n2, n3 = s.ruido(loc, 14, 6, .66), s.ruido(loc, 70, 5, .7), s.ruido(loc, 300, 3, .7)
    c = s.mix(s.faixa(n1, .36, .66), rgba("#B4815F"), rgba("#A06C4E"))
    c = s.mix(s.mat("MULTIPLY", rub, s.faixa(n1, .3, .6, .5, .95)), c, rgba("#9A4A38"))
    sar = s.n("TexVoronoi", e={"Vector": loc, "Scale": 150.0}).outputs[0]
    c = s.mix(s.mat("MULTIPLY", s.mat("MULTIPLY", s.faixa(sar, .32, .14), s.faixa(n1, .46, .6)), .30), c, rgba("#6E4330"))
    c = s.mix(s.mat("MULTIPLY", lab, .75), c, rgba("#8A4438"))
    c = s.mix(s.mat("MULTIPLY", som, .60), c, rgba("#5E382A"))
    c = s.mix(s.faixa(_ao(s, .012), .9, .3, 0, .55), c, rgba("#4A261B"))
    f = s.faixa(s.mat("ADD", ful, s.mat("MULTIPLY", s.mat("SUBTRACT", s.mat("ADD", s.mat("MULTIPLY", n1, .5), s.mat("MULTIPLY", n2, .5)), .5), 1.5)), .12, .80)
    c = s.mix(s.mat("MULTIPLY", f, .95), c, rgba("#1F1B1A"))
    r = s.mat("ADD", s.faixa(n2, .3, .7, .44, .60), s.mat("MULTIPLY", f, .30))
    ruga = s.atr("ruga")
    h = s.mat("ADD", s.mat("MULTIPLY", n3, .35), s.mat("ADD", s.mat("MULTIPLY", n2, .8), s.mat("MULTIPLY", ruga, -4.0)))
    b = s.n("Bump", e={"Strength": .35, "Distance": .0014, "Height": h}).outputs[0]
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": r, "Normal": b, "Specular IOR Level": .42, "Subsurface Weight": s.mat("MULTIPLY", s.mat("SUBTRACT", 1.0, f), .22), "Subsurface Radius": (1.0, .30, .16), "Subsurface Scale": .006})
    torto = s.n("VectorMath", operation="ADD", e={0: loc, 1: s.n("VectorMath", operation="SCALE", e={0: s.n("TexNoise", e={"Vector": loc, "Scale": 60.0}).outputs[1], "Scale": .012}).outputs[0]}).outputs[0]
    vo = s.n("TexVoronoi", feature="DISTANCE_TO_EDGE", e={"Vector": torto, "Scale": 62.0}).outputs[0]
    fe = s.mat("MULTIPLY", s.atr("fenda"), s.mat("MULTIPLY", s.faixa(vo, .042, .006), s.faixa(s.ruido(loc, 38, 3, .5), .44, .62)))
    e = s.n("Emission", e={"Color": s.mix(s.faixa(fe, .25, .9), rgba("#D2380A"), rgba("#FFAA3C")), "Strength": s.mat("MULTIPLY", fe, 5.5)})
    e.name = "FOGO"
    return s.fim(s.n("AddShader", e={0: p, 1: e}))


def olho():
    """Esfera do MakeHuman: branco com veia, íris castanha, pupila; o brilho vem da película lisa."""
    s = No("olho")
    r = s.atr("iris")
    n = s.ruido(s.atr("loc", True), 260, 4, .7)
    c = s.mix(s.faixa(n, .4, .7), rgba("#CDBFAF"), rgba("#B49A88"))
    iris = s.mix(s.faixa(s.mat("ADD", r, s.mat("MULTIPLY", s.mat("SUBTRACT", n, .5), .35)), .35, .9), rgba("#A5672C"), rgba("#3A2010"))
    c = s.mix(s.faixa(r, 1.06, .96), c, iris)
    c = s.mix(s.faixa(r, .46, .40), c, rgba("#030302"))
    p = s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": .12, "Specular IOR Level": .6, "Coat Weight": .6, "Coat Roughness": .03})
    lu = s.n("Emission", e={"Color": rgba("#FF7A1C"), "Strength": s.mat("MULTIPLY", s.mat("MULTIPLY", s.faixa(r, .44, .60), s.faixa(r, 1.04, .80)), .28)})       # o lume no olho
    lu.name = "FOGO"
    return s.fim(s.n("AddShader", e={0: p, 1: lu}))


def cabelo(nome="cabelo"):
    s = No(nome)
    t, k = s.atr("ao_longo"), s.atr("tom")
    c = s.mix(s.faixa(k, .10, .95), rgba("#47413D"), rgba("#A39E98"))
    c = s.mix(s.mat("MULTIPLY", s.faixa(k, .86, .99), .8), c, rgba("#D8D4CC"))
    q = s.faixa(s.mat("ADD", s.atr("queima"), s.mat("MULTIPLY", s.mat("SUBTRACT", k, .5), .35)), .2, .75)
    c = s.mix(q, c, rgba("#1C1512"))
    del t
    return s.fim(s.n("BsdfPrincipled", e={"Base Color": c, "Roughness": .46, "Specular IOR Level": .45, "Sheen Weight": .1}))


def materiais():
    couro("couro", "#3F2A1F", "#2C1E17", "#17110E", "#7A5A42", (.46, .72))
    couro("couro_ombro", "#38251B", "#271A13", "#15100D", "#6E4F38", (.44, .68), .8)
    couro("couro_bota", "#2E2019", "#211712", "#120D0A", "#5E4836", (.44, .70))
    couro("couro_queimado", "#2A201B", "#1D1714", "#0E0B0A", "#6A4C36", (.42, .66))
    couro("correia", "#4A3224", "#33221A", "#1B120D", "#86664A", (.42, .66), 1.4)
    cobre()
    la("ferrugem", "#7C3820", "#5E2917", "#3E1A0F", "#150A06", "#8A4A32", trama=520)
    la("ocre", "#7E5426", "#61401D", "#402913", "#170E06", "#8E6638", trama=520)
    la("carvao_la", "#38322F", "#282320", "#1B1715", "#0B0908", "#57504A", trama=520)
    la("linho", "#575049", "#443E39", "#332E2A", "#14110F", "#7A7168", False, 520, .05)
    pano_peca("linho_t", "#6A625A", "#4C4640", "#1C1816", 700.)
    pano_peca("manga_t", "#575049", "#443E39", "#14110F", 700.)
    pano_peca("carvao", "#312C2A", "#221E1C", "#0D0B0A", 800.)
    pano_peca("ferrugem_t", "#6E311D", "#4C2214", "#2A120A", 700.)
    pano_peca("ocre_t", "#6C4820", "#4C3217", "#2A1A0C", 700.)
    madeira()
    prega_brasa()
    pele()
    olho()
    cabelo()
    Z.mat_simples("pedra", "#4A4640", "#26231F", 6, .9, relevo=.8, dist=.02)
    Z.mat_chao()
    Z.mat_negro()
