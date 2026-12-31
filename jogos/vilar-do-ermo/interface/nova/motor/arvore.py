"""A árvore e o ramo para o motor: a mesma cena do desenho (fonte/arvore.py), sem estado nenhum cozido.
python3 motor/arvore.py arvore|ramo apagada|acesa  -> $NOVA_TMP/motor/<vista>_<estado>.png, e <vista>_curvas.json
python3 motor/arvore.py pecas                      -> os aros, soltos
A acesa menos a apagada dá a seiva; quem a acende, galho a galho, é o sombreador do jogo (levar_arvore.py corta e junta)."""
import sys, os, json; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A + "/../fonte")
import arvore as D; from arvore import *
ARGS = sys.argv[1:]; VISTA = ARGS[0]; ACESA = "acesa" in ARGS; SAI = RAIZ + "/motor"; os.makedirs(SAI, exist_ok=True); r0 = D.r0
ESC = float(os.environ.get("ESCALA", 1.5)); AM = int(os.environ.get("AMOSTRAS", 30)); LUME = (0.03, 0.80, 0.43)


def cena_arvore():
    ceu((-1.7, 1.2)); g, curvas = {}, {}; sombra = m_casca(tom=0.55)
    pe, deit = (m_casca(LUME, 2.8, corre=(1.6, .36)), m_casca(LUME, 2.6, corre=(.42, 1.5))) if ACESA else (casca, casca)
    nos = json.load(open(A + "/nos_do_jogo.json"))["arvore"]; evita = [(x, y, r + 24) for x, y, r in nos.values()]
    def lig(nome, pts, a, b, lados=30, m=None):
        g[nome] = galho(pts, a, b, m or (pe if abs(pts[-1][1] - pts[0][1]) > abs(pts[-1][0] - pts[0][0]) * 1.4 else deit), r0.uniform(0, 6), nome, lados)
        curvas.setdefault(nome, []).append([[round(float(x), 1), round(float(y), 1), round(float(q) * 100, 1)] for (x, y, _z), q in zip(*g[nome])])
    lig("golpe", [(462, 680, 0), (450, 600, 0), (434, 528, 0), (446, 455, 0), (436, 390, 0), (452, 320, 0), (440, 262, 0), (447, 205, 0)], 84, 27, 56, pe)
    for i, (x, y, rr) in enumerate(((262, 640, 30), (330, 662, 26), (560, 668, 30), (668, 640, 26), (190, 628, 16), (740, 634, 15))): lig("golpe", [(448, 545, .15), ((448 * 1.2 + x) / 2.2, 572 + 9 * (i % 3), .30), (x, y, 0)], rr, 8, 20, deit if i < 4 else casca)
    for x0, y0, x1, y1, x2, y2, ra in ((440, 330, 330, 238, 172, 96, 21), (446, 300, 395, 190, 330, 62, 17), (452, 330, 560, 236, 742, 118, 21), (448, 270, 520, 176, 566, 60, 16), (436, 430, 300, 392, 40, 338, 19), (452, 430, 610, 392, 872, 318, 19), (440, 380, 250, 300, 60, 176, 17), (452, 380, 650, 312, 850, 178, 17), (444, 230, 452, 120, 446, 20, 12)):
        q = galho([(x0, y0, -.35), ((x0 + x1) / 2 + r0.uniform(-14, 14), (y0 + y1) / 2 + 12, -.55), (x1, y1, -.75), ((x1 + x2) / 2 + r0.uniform(-20, 20), (y1 + y2) / 2 + r0.uniform(-14, 14), -.85), (x2, y2, -.9)], ra, 2.6, sombra, r0.uniform(0, 6), "copa"); gravetos(q[0], q[1], sombra, 15, 135, 2, (), .18)
    lig("oficio_de_trevas", [(445, 250, .05), (436, 214, .12), (408, 176, .1), (386, 132, 0)], 25, 13); lig("ossario_aberto", [(448, 250, .05), (460, 212, .1), (488, 176, .1), (510, 132, 0)], 24, 13)
    lig("estilhaco", [(436, 512, .1), (385, 494, .18), (325, 504, .12), (262, 468, 0)], 34, 15); lig("corrente", [(300, 498, .1), (225, 507, .05), (165, 454, .05), (104, 410, 0)], 19, 11)
    lig("erguer", [(442, 408, .1), (408, 372, .2), (365, 358, .12), (318, 318, 0)], 32, 15); lig("avancar", [(345, 342, .1), (270, 347, .1), (200, 302, .05), (128, 262, 0)], 19, 10); lig("cortejo", [(330, 328, .1), (300, 262, .15), (268, 215, .05), (232, 170, 0)], 19, 11)
    lig("estalar", [(440, 516, .1), (500, 490, .2), (565, 502, .12), (640, 462, 0)], 35, 15); lig("cova_antiga", [(600, 484, .1), (680, 494, .05), (745, 442, .05), (800, 398, 0)], 20, 11)
    lig("sopro", [(444, 402, .1), (485, 362, .2), (530, 350, .12), (588, 312, 0)], 32, 15); lig("vela_posta", [(560, 332, .1), (635, 334, .1), (712, 287, .05), (784, 248, 0)], 19, 10); lig("apagar", [(575, 322, .1), (598, 262, .12), (628, 215, .05), (656, 170, 0)], 18, 10)
    for n, (q, rs) in g.items(): gravetos(q, rs, casca, 10 if n != "golpe" else 6, 95 if n != "golpe" else 80, 1, evita, 0.3 if n != "golpe" else 0.62)
    for x, y in ((180, 566), (232, 582), (700, 572), (770, 584)):
        m = m_foto("pedra", "dark_rock_02", 0.6, val=1.4); h = r0.uniform(38, 54); g_ = r0.uniform(-7, 7); c, s_ = math.cos(math.radians(g_)), math.sin(math.radians(g_))
        for b in (box(x - 5, y - h, x + 5, y + 20), box(x - 15, y - h * .74, x + 15, y - h * .74 + 9)): chapa(Polygon([(x + (u - x) * c - (v - y) * s_, y + (u - x) * s_ + (v - y) * c) for u, v in b.exterior.coords]), 0.2, .13, .03, m)
    chao = [(x, 583 + 10 * math.sin(x / 90) + 5 * math.sin(x / 31) + 3 * math.sin(x / 11)) for x in range(-40, 1330, 6)]; m = m_foto("terra", "dark_rock_02", 0.5, (0.7, 0.8, 0.9), .8, forca=1.0, dist=.08); chapa(Polygon(chao + [(1330, 700), (-40, 700)]), 0.15, .6, .12, m, 5)
    for i in range(620):
        x = r0.uniform(-20, 1300); y = 586 + 10 * math.sin(x / 90) + 5 * math.sin(x / 31); h = r0.uniform(7, 24); e = r0.uniform(-7, 7); z = r0.uniform(.3, .85); tubo([P(x, y + 6, z), P(x + e * .4, y - h * .6, z), P(x + e, y - h, z)], [.012, .008, .001], casca, 4)
    mc = m_cera_clara(luzd=1.0)
    for x, y, h, r in ((352, 584, .30, .065), (372, 588, .18, .055), (532, 586, .24, .06)):
        antes = set(bpy.data.objects); vela((0, 0, 0), r, h, mc, int(x), alt_chama=.23); nv = [o for o in bpy.data.objects if o not in antes]
        for o in nv: o.matrix_world = Matrix.Translation(P(x, y, 1.0)) @ Matrix.Rotation(math.radians(-90), 4, "X") @ o.matrix_basis
        luz("POINT", P(x, y - h * 100 - 14, 1.15), forca=2.6, cor=(1, .52, .2), tam=.05)
    return curvas


def cena_ramo():
    ceu((-3.0, 1.6)); g, curvas = {}, {}; H = (170, 330); pe, deit = (m_casca(LUME, 2.6, corre=(1.5, .42)), m_casca(LUME, 2.8, corre=(.36, 1.6))) if ACESA else (casca, casca)
    def lig(nome, pts, a, b, m, lados=30, corta=None):
        g[nome] = q, rs = galho(pts, a, b, m, 0.0, nome, lados); c = [[round(float(x), 1), round(float(y), 1), round(float(k) * 100, 1)] for (x, y, _z), k in zip(q, rs)]
        for nm, p in ([(nome, c)] if not corta else [(corta[0], c[:corta[2]]), (corta[1], c[corta[2]:])]): curvas.setdefault(nm, []).append(p)
    lig("meio", [(-120, 480, -.2), (-20, 420, 0), (70, 368, .1), (170, 330, .1), (300, 322, .1), (430, 312, .1), (560, 318, .05), (650, 326, -.15)], 66, 9, deit, 56)
    lig("a1", [(268, 318, .1), (322, 262, .2), (330, 205, .15), (372, 146, .05)], 29, 17, pe, corta=("a1", "a1_0", 24)); lig("a1_1", [(336, 200, .1), (420, 214, .1), (505, 176, .1), (590, 128, .05)], 18, 11, deit)
    lig("a2", [(300, 330, .1), (352, 388, .2), (356, 432, .15), (392, 478, .05)], 29, 17, pe, corta=("a2", "a2_0", 24)); lig("a2_1", [(360, 430, .1), (440, 424, .1), (520, 452, .1), (606, 488, .05)], 18, 11, deit)
    lig("t_0", [(520, 316, .1), (610, 292, .15), (690, 262, .1), (792, 160, .05)], 25, 14, deit); lig("t_1", [(540, 318, .1), (640, 330, .15), (720, 326, .1), (828, 306, .05)], 25, 14, deit); lig("t_2", [(530, 320, .1), (610, 356, .15), (690, 384, .1), (792, 456, .05)], 25, 14, deit)
    nos = json.load(open(A + "/nos_do_jogo.json"))["ramo"]; evita = [(x, y + 20, r + 62) for x, y, r in nos.values()] + [(170, 330, 110), (380, 316, 60)]
    for n, (q, rs) in g.items(): gravetos(q, rs, casca, 7, 120, 1, evita, 0.15)
    for i, (x0, y0, x1, y1, x2, y2, ra) in enumerate(((60, 372, 250, 210, 470, 20, 30), (200, 340, 420, 250, 700, 60, 26), (120, 400, 330, 470, 560, 610, 28), (330, 330, 560, 420, 760, 590, 22), (420, 320, 620, 220, 900, 90, 20))): q = galho([(x0, y0, -.8), ((x0 + x1) / 2, (y0 + y1) / 2 + 20, -1.1), (x1, y1, -1.3), ((x1 + x2) / 2, (y1 + y2) / 2 - 16, -1.4), (x2, y2, -1.5)], ra, 1.0, m_casca(tom=.5), i, "copa"); gravetos(q[0], q[1], casca, 12, 190, 2, (), .2)
    return curvas


def cena_pecas():
    """Aros vistos de frente, em transparente. Os cravos da coroa vão abertos: quem lhes diz o estado é o jogo."""
    fe, ltz = D_fe, D_ltz; C = {}
    def m(nome, x, y, l): C[nome] = (x - l / 2, y - l / 2, l, l); return x, y
    p = m("coroa", 80, 80, 128); D.MORTO = MORTO_; D.LTZ = ltz; coroa(p, 33, fe, 0, "ppppppp", 15, 3)
    p = m("coroa_suprema", 230, 80, 140); coroa(p, 39, ltz, 0, "ppppppp", 15, 5)
    p = m("coroa_grande", 410, 100, 196); coroa(p, 62, fe, 0, "ppppppp", 19, 4, 6.5)
    p = m("no_ajuste", 570, 70, 108); aro(p, 38, fe, 0, 0, 7, .085)
    p = m("no_transforma", 700, 90, 150); aro(p, 44, ltz, 0, 8, 9, .085)
    p = m("grau_no", 800, 40, 42); torno([(0, .02), (.09, .02), (.115, .05), (.12, -.02)], P(*p, 0), MORTO_, 32); torno([(.115, .10), (.13, .14), (.155, .13), (.165, .05), (.165, -.05)], P(*p, 0), fe, 40)
    return C


s = limpar(AM, *( (860, 200) if VISTA == "pecas" else (W, H)), escala=2 if VISTA == "pecas" else ESC, transparente=VISTA == "pecas")
D.FUNDO = N("fundo").poe(cor=(0.012, 0.011, 0.011), rug=0.8); casca = m_casca(); D_fe, D_ltz = m_ferro("aro", 1.9, 0.35, 1.0, 0.22, 1.3), m_latao(); MORTO_ = N("morto").poe(cor=(0.010, 0.0095, 0.009), rug=0.8)
if VISTA == "pecas":
    s.camera.location = (*P(430, 100)[:2], 20)
    C = cena_pecas(); json.dump(C, open(SAI + "/arvore_pecas.json", "w"))
else: json.dump(cena_arvore() if VISTA == "arvore" else cena_ramo(), open(SAI + f"/{VISTA}_curvas.json", "w"))
mundo(0.12, cor=(0.35, 0.45, 0.55)); luz("AREA", (-7.5, 6.5, 5.0), (-1.5, 0, 0), 1700, (0.74, 0.85, 1.0), 1.6); luz("AREA", (6, -3, 5), (-1, 0, 0), 130, (1.0, 0.62, 0.32), 2)
if VISTA != "pecas": luz("AREA", (-1.0, 3.5, -4.0), (-1.5, 0, 0), 1500, (0.62, 0.78, 0.95), 2)
render(f"{SAI}/{VISTA}" + ("" if VISTA == "pecas" else "_acesa" if ACESA else "_apagada") + ".png")
