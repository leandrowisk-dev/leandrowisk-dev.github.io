"""A porta e o ramo para o motor: a cena de porta.py com os lugares do jogo, sem aros nem estados cozidos (os aros desenha-os o jogo).
python3 motor_porta.py arvore|ramo [luz] [rascunho] -> $NOVA_TMP/motor/<vista>_{ferro,luz}.png e <vista>_curvas.json
A luz sai branca: a cor é a da classe, e quem a acende, caminho a caminho, é o sombreador do jogo (levar_porta.py)."""
import sys; ARGS = sys.argv[1:]; sys.argv = sys.argv[:1] + [a for a in ARGS if a in ("luz", "rascunho")]
import porta as D; from porta import *
VISTA = next(a for a in ARGS if a in ("arvore", "ramo")); LUZ_ = "luz" in ARGS; R_ = "rascunho" in ARGS; ESC = float(os.environ.get("ESCALA", 1 if R_ else 1.5)); SAI = RAIZ + "/motor"; os.makedirs(SAI, exist_ok=True)
NOS = {k: v for k, v in json.load(open(A_ + "/../../nova/motor/nos_do_jogo.json"))[VISTA].items()}; r0 = random.Random(11)
if VISTA == "arvore":
    XP = 866; NOS["oficio_de_trevas"][0], NOS["ossario_aberto"][0] = 374, 522
    LIG = {"golpe": [(446, 640), (444, 560), (442, 470), (440, 390), (450, 310), (447, 238)], "oficio_de_trevas": [(447, 250), (440, 210), (412, 186), (374, 132)], "ossario_aberto": [(447, 250), (456, 210), (484, 186), (522, 132)],
           "estilhaco": [(442, 478), (392, 502), (325, 506), (262, 468)], "corrente": [(262, 468), (214, 508), (158, 474), (104, 410)], "erguer": [(441, 400), (402, 366), (362, 350), (318, 318)], "avancar": [(318, 318), (258, 344), (190, 306), (128, 262)], "cortejo": [(318, 318), (300, 256), (268, 212), (232, 170)],
           "estalar": [(442, 478), (492, 500), (566, 504), (640, 462)], "cova_antiga": [(640, 462), (690, 500), (750, 456), (800, 398)], "sopro": [(441, 396), (484, 360), (530, 346), (588, 312)], "vela_posta": [(588, 312), (650, 338), (720, 296), (784, 248)], "apagar": [(588, 312), (604, 254), (630, 208), (656, 170)]}
    GROSSO = {"golpe": (17, 12), "oficio_de_trevas": (11, 8), "ossario_aberto": (11, 8), "estilhaco": (11, 7.5), "erguer": (11, 7.5), "estalar": (11, 7.5), "sopro": (11, 7.5)}
    VOLTAS = {"golpe": ((.10, 1), (.10, -1), (.62, 1), (.62, -1)), "oficio_de_trevas": ((.42, 1),), "ossario_aberto": ((.42, -1),)}; LIVRE = []
else:
    XP = 892                                                                       # uma dobradiça de leme, que sai da ombreira e se abre
    LIG = {"meio": [(-60, 330), (60, 332), (170, 330), (300, 322), (430, 320), (540, 320)], "a1": [(262, 322), (300, 300), (322, 258), (330, 212)], "a1_0": [(330, 220), (334, 192), (350, 166), (372, 146)], "a1_1": [(331, 212), (420, 218), (505, 184), (590, 128)],
           "a2": [(262, 326), (304, 344), (332, 384), (346, 424)], "a2_0": [(345, 418), (352, 442), (368, 462), (392, 478)], "a2_1": [(346, 424), (440, 418), (520, 446), (606, 488)],
           "t_0": [(530, 320), (616, 300), (700, 250), (792, 160)], "t_1": [(530, 320), (630, 330), (730, 326), (828, 306)], "t_2": [(530, 320), (616, 344), (700, 384), (792, 456)]}
    GROSSO = {"meio": (18, 13), "a1": (11, 9), "a2": (11, 9), "a1_0": (9, 7.5), "a2_0": (9, 7.5), "t_0": (11, 7.5), "t_1": (11, 7.5), "t_2": (11, 7.5)}
    VOLTAS = {"meio": ((.09, 1), (.09, -1)), "a1": ((.55, 1),), "a2": ((.55, -1),), "a1_0": (), "a2_0": (), "t_1": ((.42, 1), (.42, -1))}; LIVRE = [(170, 330, 62)]
FITA = {n: E.suave(p, 14) for n, p in LIG.items()}
json.dump({n: [[[round(float(x), 1), round(float(y), 1), 9.0] for x, y in q]] for n, q in FITA.items()}, open(SAI + f"/{VISTA}_curvas.json", "w"))


def ferragem(fe):
    livre = U([Point(x, y).buffer(11) for x, y, r in NOS.values()])      # o ferro entra por baixo do aro: em pé, a pintura estica e o aro não
    for n, q in FITA.items():
        a, b = GROSSO.get(n, (8.5, 6.5)); barra = E.traco(q, [a, (a + b) / 2, b], curva=False); m = len(q); cur = []
        for t, s in VOLTAS.get(n, ((.32, 1), (.44, -1), (.66, 1))):
            i = int(t * m); v = np.array(q[min(i + 2, m - 1)]) - np.array(q[i]); cur.append(voluta(q[i], math.degrees(math.atan2(v[1], v[0])), s, 74 if n in ("golpe", "meio") else 56))
        g = E.U([E.U(cur).buffer(0), barra] if cur else [barra]).buffer(.4).buffer(-.4).difference(livre); g = U([p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.area > 150])
        forjado(g, .02, .17, 6.5, fe, 1.5)
        for t in np.linspace(.10, .92, {"golpe": 7, "meio": 0, "a1": 2, "a2": 2, "a1_0": 2, "a2_0": 2}.get(n, 5)):
            x, y = q[int(t * (m - 1))]
            if not livre.contains(Point(x, y)): torno([(0, .085), (.03, .075), (.05, .04), (.056, 0)], P(x, y, .165), fe, 14)
        fio = LineString(q).difference(livre.buffer(1)); mt = m_luz("sulco", (1, 1, 1), 5) if LUZ_ else N("sulco").poe(cor=(.006, .006, .006), rug=.9)
        for l in (fio.geoms if hasattr(fio, "geoms") else [fio]):
            c = list(l.coords)
            if len(c) > 2: tubo([P(x, y, .185) for x, y in c], .020, mt, 8, achata=.7)


def cena():
    s = limpar(int(os.environ.get("AMOSTRAS", 12)), escala=ESC, transparente=False)
    malha("fundo", [tuple(P(-200, 800, -1.2)), tuple(P(1500, 800, -1.2)), tuple(P(1500, -200, -1.2)), tuple(P(-200, -200, -1.2))], [(0, 1, 2, 3)], N("breu").poe(cor=(.003, .003, .003), rug=1)); x = -24.; i = 0
    while x < XP:
        w = r0.uniform(70, 104); w = XP - x if XP - x - w < 50 else w; f = r0.uniform(3.0, 5.5); t = r0.uniform(.78, 1.12); mt = m_foto("tabua%d" % i, "dark_wood", .30, (t, t * .80, t * .62), .85, .95, 1.4, .05, gira=D.GIRA, sat=.42, val=1.25 * t, sujo=.8)
        e = lambda y, s_: (x + (w - f if s_ else 0) + 1.6 * math.sin(y / 47 + i * 2 + s_) + .8 * math.sin(y / 17 + i), y); ys = np.linspace(-30, 640, 60); chapa(Polygon([e(y, 0) for y in ys] + [e(y, 1) for y in ys[::-1]]), -.40 + r0.uniform(-.05, .05), .36, .05, mt, 3); x += w; i += 1
    fe = m_ferro("ferragem", 1.9, .55, 1., .40, .9)
    for y in (66, 570):
        forjado(box(-30, y - 13, XP - 6, y + 13), -.02, .10, 5, fe, 3)
        for k in range(14): torno([(0, .10), (.045, .085), (.07, .045), (.078, 0)], P(20 + k * 64, y, .07), fe, 18)
    ferragem(fe)
    for x, y, r in NOS.values(): torno([(0, .27), (.07, .25), (.13, .20), (.165, .12), (.17, .02)], P(x, y, .04), fe, 32)      # o remate de cada ponta: vê-se onde a habilidade não tem escolha
    if VISTA == "ramo":                                                            # o leme da dobradiça: o pino e os anéis, na beira
        for y, h in ((300, 26), (330, 30), (360, 26)): chapa(box(-20, y - h / 2, 26, y + h / 2), .1, .34, .10, fe, 4)
    pedra = m_foto("silhar", "dark_rock_02", .30, (.86, .82, .76), .5, .95, 1.1, .05, sat=.5, val=1.5, sujo=.7); y = -40; k = 0
    while y < 640:
        h = r0.uniform(74, 104); x = XP + r0.uniform(0, 6); prim = True
        while x < 1330:
            w = (120 if k % 2 else 176) if prim else r0.uniform(120, 230); prim = False; chapa(box(x, y, x + w, y + h).buffer(-1.6), -.55 + r0.uniform(-.05, .05), .75 if x < XP + 10 else .62, .06, pedra, 3); x += w
        y += h; k += 1
    if LUZ_:
        mundo(0.0); br = m_luz("atras", (1, 1, 1), .30)
        for n, q in FITA.items():
            chapa(LineString(q).buffer(26 if n not in ("golpe", "meio") else 36), -.98, .02, .005, br, 1)
            for t in (.3, .7): x, y = q[int(t * (len(q) - 1))]; luz("POINT", P(x, y, .55), forca=1.2, cor=(1, 1, 1), tam=.2)
        for x, y, r in [*NOS.values(), *LIVRE]: luz("POINT", P(x, y + r + 20, .6), forca=1.3, cor=(1, 1, 1), tam=.15)
    else:
        mundo(0.16, cor=(.42, .46, .52)); luz("AREA", (-9.5, 6.5, 5.2), (-2.0, 0, 0), 1700, (1.0, .84, .64), 1.2); luz("AREA", (4.5, 6.0, 3.0), (-1, 0, 0), 420, (.55, .68, 1.0), 2.2); luz("POINT", P(-10, 640, 2.2), forca=130, cor=(1, .50, .18), tam=.4)
    render(f"{SAI}/{VISTA}_{'luz' if LUZ_ else 'ferro'}{'_r' if R_ else ''}.png")


if __name__ == "__main__": cena(); print("OK", VISTA, LUZ_)
