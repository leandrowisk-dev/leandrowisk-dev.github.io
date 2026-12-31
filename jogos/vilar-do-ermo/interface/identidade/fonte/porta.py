"""A porta da vila: o fundo comum da árvore de habilidades. A ferragem abre-se como uma árvore, nos mesmos doze lugares de nova/.
python3 porta.py [rascunho] [luz] -> $NOVA_TMP/porta.png; com `luz`, só a luz branca que o jogo tinge: $NOVA_TMP/porta_luz.png"""
from pecas_de_classe import *
import json, importlib.util
LUZ_ = "luz" in sys.argv; R_ = "rascunho" in sys.argv; r0 = random.Random(11)
NOS = json.load(open(A_ + "/../../nova/fonte/nos_da_arvore.json")); XP = 866              # onde a porta acaba e começa a ombreira
LIG = {  # os mesmos caminhos do castanheiro, agora em ferro
 "tronco": [(446, 640), (444, 560), (442, 462), (440, 390), (450, 310), (440, 230), (446, 128)],
 "estilhaco": [(442, 470), (392, 502), (325, 506), (262, 468)], "corrente": [(262, 468), (214, 508), (158, 474), (104, 410)], "erguer": [(441, 400), (402, 366), (362, 350), (318, 318)], "avancar": [(318, 318), (258, 344), (190, 306), (128, 262)], "cortejo": [(318, 318), (300, 256), (268, 212), (232, 170)],
 "estalar": [(442, 470), (492, 500), (566, 504), (640, 462)], "cova": [(640, 462), (690, 500), (750, 456), (800, 398)], "sopro": [(441, 396), (484, 360), (530, 346), (588, 312)], "vela_posta": [(588, 312), (650, 338), (720, 296), (784, 248)], "apagar": [(588, 312), (604, 254), (630, 208), (656, 170)]}
VIVOS = ("tronco", "estilhaco", "erguer", "estalar", "cova", "sopro")


def voluta(p, d, s, tam):
    """Volta de ferro, como nas portas de igreja: sai da barra, abre um arco largo e fecha em caracol com uma folha na ponta."""
    d = math.radians(d); q = np.array(p, float); pts = [q.copy()]; a = d + s * .62; n = 22; r = tam * .55
    for i in range(n): t = i / n; raio = r * (1 - .82 * t ** .8); da = 5.0 / n * (1 + .5 * t); q = q + np.array([math.cos(a), math.sin(a)]) * raio * da; pts.append(q.copy()); a -= s * da
    fo = AF.translate(AF.rotate(E.folha((0, 0), 0, tam * .30, tam * .085), math.degrees(d + s * .1) + 90, origin=(0, 0)), *(np.array(pts[4])))
    return E.U([E.traco(pts, [4.4, 4.0, 3.4, 2.8, 2.3, 3.8], 4), fo])


def ferragem(fe):
    cheio_ = {n: E.suave(p, 14) for n, p in LIG.items()}; livre = U([Point(x, y).buffer(r + 17) for x, y, r in NOS.values()]); grossa = {"tronco": (17, 10)}
    for n, q in cheio_.items():
        a, b = grossa.get(n, (11, 7.5) if n in ("estilhaco", "erguer", "estalar", "sopro") else (8.5, 6)); barra = E.traco(q, [a, (a + b) / 2, b], curva=False); m = len(q); cur = []
        for k, (t, s) in enumerate(((.30, 1), (.40, -1), (.62, 1)) if n != "tronco" else ((.10, 1), (.10, -1), (.38, 1), (.38, -1), (.62, 1), (.62, -1))):
            i = int(t * m); v = np.array(q[min(i + 2, m - 1)]) - np.array(q[i]); cur.append(voluta(q[i], math.degrees(math.atan2(v[1], v[0])), s, 58 if n != "tronco" else 74))
        g = E.U([E.U(cur).buffer(0), barra]).buffer(.4).buffer(-.4).difference(livre); g = U([p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.area > 150])
        forjado(g, .02, .17, 6.5, fe, 1.5)
        for t in np.linspace(.10, .92, 7 if n == "tronco" else 5):                      # cravos de cabeça larga
            x, y = q[int(t * (m - 1))]
            if not livre.contains(Point(x, y)): torno([(0, .085), (.03, .075), (.05, .04), (.056, 0)], P(x, y, .165), fe, 14)
        if n in VIVOS:       # o sulco: escuro sem luz, aceso quando o caminho é seu
            fio = E.U([LineString(q).difference(livre.buffer(1))]); mt = m_luz("sulco", (1, 1, 1), 5) if LUZ_ else N("sulco").poe(cor=(.006, .006, .006), rug=.9)
            for l in (fio.geoms if hasattr(fio, "geoms") else [fio]): c = list(l.coords); tubo([P(x, y, .185) for x, y in c], .020, mt, 8, achata=.7)


from shapely.geometry import LineString
def cena():
    global LTZ
    limpar(12 if R_ else (12 if LUZ_ else 16), escala=1 if R_ else 2, transparente=False)
    malha("fundo", [tuple(P(-200, 800, -1.2)), tuple(P(1500, 800, -1.2)), tuple(P(1500, -200, -1.2)), tuple(P(-200, -200, -1.2))], [(0, 1, 2, 3)], N("breu").poe(cor=(.003, .003, .003), rug=1))
    # as tábuas: largas, tortas, com frestas
    x = -24.; i = 0
    while x < XP:
        w = r0.uniform(70, 104); w = XP - x if XP - x - w < 50 else w; f = r0.uniform(3.0, 5.5); t = r0.uniform(.78, 1.12); mt = m_foto("tabua%d" % i, "dark_wood", .30, (t, t * .80, t * .62), .85, .95, 1.4, .05, gira=GIRA, sat=.42, val=1.25 * t, sujo=.8)
        e = lambda y, s: (x + (w - f if s else 0) + 1.6 * math.sin(y / 47 + i * 2 + s) + .8 * math.sin(y / 17 + i), y); ys = np.linspace(-30, 640, 60); g = Polygon([e(y, 0) for y in ys] + [e(y, 1) for y in ys[::-1]])
        c = chapa(AF.translate(g, 0, 0), -.40 + r0.uniform(-.05, .05), .36, .05, mt, 3); x += w; i += 1
    # travessas da porta, em ferro, em cima e em baixo
    fe, lt = m_ferro("ferragem", 1.9, .55, 1., .40, .9), m_latao("lp", .5)
    for y in (66, 570):
        forjado(box(-30, y - 13, XP - 6, y + 13), -.02, .10, 5, fe, 3)
        for k in range(14): torno([(0, .10), (.045, .085), (.07, .045), (.078, 0)], P(20 + k * 64, y, .07), fe, 18)
    ferragem(fe)
    spec = importlib.util.spec_from_file_location("arv", A_ + "/../../nova/fonte/arvore.py"); av = importlib.util.module_from_spec(spec); spec.loader.exec_module(av); av.LTZ = lt; av.FUNDO = av.FLOR = av.MORTO = N("morto").poe(cor=(.010, .0095, .009), rug=.8)
    est = {"golpe": "ppppppp", "estilhaco": "ppppppp", "erguer": "ppppppp", "estalar": "ppppfff", "cova": "ppppfff", "sopro": "ppppfff"}
    for n, (x, y, r) in NOS.items(): chapa(Point(x, y).buffer(r + 14, 48), .0, .12, .03, fe, 2); av.coroa((x, y), r - 5, lt if n == "trevas" else fe, .26, est.get(n, "fffffff"), 15, len(n))
    # a ombreira e o muro: silhares grandes, onde assenta o texto
    pedra = m_foto("silhar", "dark_rock_02", .30, (.86, .82, .76), .5, .95, 1.1, .05, sat=.5, val=1.5, sujo=.7); y = -40; k = 0
    while y < 640:
        h = r0.uniform(74, 104); x = XP + r0.uniform(0, 6); prim = True
        while x < 1330:
            w = (120 if k % 2 else 176) if prim else r0.uniform(120, 230); prim = False; chapa(box(x, y, x + w, y + h).buffer(-1.6), -.55 + r0.uniform(-.05, .05), .75 if x < XP + 10 else .62, .06, pedra, 3); x += w
        y += h; k += 1
    if LUZ_:
        mundo(0.0); br = m_luz("atras", (1, 1, 1), 1.0)
        for n in VIVOS:
            q = E.suave(LIG[n], 10); g = LineString(q).buffer(34 if n != "tronco" else 46); chapa(g, -.98, .02, .005, br, 1)
            for t in (.3, .7): x, y = q[int(t * (len(q) - 1))]; luz("POINT", P(x, y, .55), forca=.9, cor=(1, 1, 1), tam=.2)
        for n in ("golpe", "estilhaco", "erguer", "estalar", "cova", "sopro", "trevas"): x, y, r = NOS[n]; luz("POINT", P(x, y + r + 20, .6), forca=1.3, cor=(1, 1, 1), tam=.15)
    else:
        mundo(0.16, cor=(.42, .46, .52)); luz("AREA", (-9.5, 6.5, 5.2), (-2.0, 0, 0), 1700, (1.0, .84, .64), 1.2); luz("AREA", (4.5, 6.0, 3.0), (-1, 0, 0), 420, (.55, .68, 1.0), 2.2); luz("POINT", P(-10, 640, 2.2), forca=130, cor=(1, .50, .18), tam=.4)
    render(RAIZ + "/porta" + ("_luz" if LUZ_ else "") + ("_r" if R_ else "") + ".png")


GIRA = float(os.environ.get("GIRA", 1.5708))
if __name__ == "__main__": cena(); print("OK porta")
