"""O castanheiro morto: a árvore de habilidades. python3 arvore.py [rascunho] [ramo]
Escreve também arvore.json: a curva de cada galho, em píxeis, para o jogo acender o caminho."""
import sys, os, json; sys.path.insert(0, os.path.dirname(__file__))
from figuras import *
from shapely.geometry import LineString
R_ = "rascunho" in sys.argv; RAMO = "ramo" in sys.argv
NOS = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/nos_da_arvore.json"))
r0 = random.Random(21)


def v2(p, z=0.0): return P(p[0], p[1], z)


def galho(pts, r_a, r_b, mat, torce=0.0, nome="galho", lados=20, z=None):
    """Galho por pontos (px, py, z): grosso na origem, nodoso, com a casca torcida."""
    q = suave(pts, 12); n = len(q); fs = [r0.uniform(0, 6.28) for _ in range(4)]
    P3 = [P(x, y, zz) for x, y, zz in q]; t = np.linspace(0, 1, n)
    rs = [(r_a + (r_b - r_a) * u ** 0.8) * (1 + 0.10 * math.sin(u * 17 + fs[0]) + 0.07 * math.sin(u * 41 + fs[1])) / 100 for u in t]
    o = tubo(P3, rs, mat, lados, nome=nome)
    # sulcos: a secção não é redonda
    for i in range(n):
        for j in range(lados):
            w = o.data.vertices[i * lados + j]; a = 2 * math.pi * j / lados + t[i] * 2.2 + torce; d = 1 + 0.14 * math.sin(a * 3 + fs[2]) + 0.10 * math.sin(a * 5 + fs[3] + t[i] * 6); w.co = P3[i] + (w.co - P3[i]) * d
    return q, rs


def gravetos(q, rs, mat, quantos, comp, prof=0, evita=(), ini=0.25):
    """Ramos secos, que se partem em outros mais finos."""
    n = len(q)
    for _ in range(quantos):
        i = min(n - 2, int(n * r0.uniform(ini, 0.99))); a, b = np.array(q[i]), np.array(q[i + 1]); d = (b - a)[:2]; d = d / (np.linalg.norm(d) or 1); s = r0.choice((-1, 1)); g = s * r0.uniform(0.45, 1.15)
        c, e = math.cos(g), math.sin(g); d = np.array([d[0] * c - d[1] * e, d[0] * e + d[1] * c]); d[1] -= 0.30; L = comp * r0.uniform(0.5, 1.15); pts = [tuple(a)]; p = a.copy(); zz = a[2]
        for k in range(5): d = d + np.array([r0.uniform(-.38, .38), r0.uniform(-.38, .28)]); d /= np.linalg.norm(d); p = p + np.array([*(d * L / 5), 0]); zz += r0.uniform(-6, 6) / 100; pts.append((p[0], p[1], zz))
        if any(math.hypot(x - ex, y - ey) < er for x, y, _z in pts[1:] for ex, ey, er in evita): continue
        ra = min(rs[i] * 100 * 0.55, 1.2 + comp / 26); s2 = suave(pts, 6); tubo([P(*w) for w in s2], [(ra * (1 - u) ** 0.9 + 0.35) / 100 for u in np.linspace(0, 1, len(s2))], mat, 7)
        if prof: gravetos(s2, [ra / 100 * (1 - u) + .003 for u in np.linspace(0, 1, len(s2))], mat, 3, comp * 0.55, prof - 1, evita, 0.2)


def veio(q, rs, mat, a0=0.0, a1=1.0, fios=3, grosso=1.0):
    """Seiva acesa nas frestas da casca, do lado de quem vê."""
    n = len(q)
    for k in range(fios):
        f, g = r0.uniform(0, 6), r0.uniform(0, 6); pts, w = [], []
        for i in range(int(n * a0), max(int(n * a1), 2)):
            u = i / n; a = 0.80 * math.sin(u * 7 + f) * math.sin(u * 3 + g) + (k - (fios - 1) / 2) * 0.5; j = min(i, n - 1); p, b = np.array(q[max(j - 1, 0)]), np.array(q[min(j + 1, n - 1)]); d = (b - p)[:2]; d = d / (np.linalg.norm(d) or 1); lat = Vector((-d[1], -d[0], 0)); c = P(*q[j])
            R = rs[j] * 1.07; pts.append(c + lat * math.sin(a) * R + Vector((0, 0, math.cos(a) * R))); w.append(max(0.004, rs[j] * 0.085) * grosso * (0.6 + 0.6 * abs(math.sin(u * 23 + f))))
        if len(pts) > 2: tubo(pts, w, mat, 7)


def aro(p, r, mat, z, espinhos=0, sem=0, larg=0.075):
    a = r / 100; e = larg / 0.075; h = 0.13
    o = torno([(a - 0.050, -0.10), (a - 0.052, h - 0.03), (a - 0.035, h - 0.005), (a - 0.028, h + 0.045), (a - 0.012, h + 0.062), (a + 0.030 * e, h + 0.062), (a + 0.044 * e, h + 0.040), (a + 0.048 * e, h - 0.004), (a + 0.062 * e, h - 0.006), (a + 0.078 * e, h - 0.030), (a + 0.080 * e, 0.0)], P(p[0], p[1], z), mat, 128, ruido=0.006, sem=sem)
    chapa(Point(p[0], p[1]).buffer(r), z - 0.12, 0.05, 0.004, FUNDO)
    for i in range(espinhos):
        g = 2 * math.pi * i / espinhos + 0.3; c = P(p[0], p[1], z); q = lambda rr, zz: c + Vector((math.cos(g) * rr, math.sin(g) * rr, zz)); tubo([q(a, 0.10), q(a + 0.12, 0.13), q(a + 0.24, 0.08)], [0.055, 0.035, 0.004], mat, 10, achata=.8)
    return o


def m_casca(cor=None, forca=1.0, ate=None, tom=1.0):
    """Casca seca. Com `cor`, a seiva arde no fundo das frestas; `ate` = altura (em unidades) onde ela se apaga."""
    k = N("casca"); c = k.foto("bark_brown_02_cor.jpg", 0.42, gira=0.0); h = k.n("HueSaturation", Saturation=0.35, Value=0.72 * tom, Color=c).outputs[0]; fr = k.fresta(0.22)
    h = k.mistura(k.rampa(fr, (0.2, 0.95), (0.95, 0.0)), h, (0.004, 0.004, 0.004)); h = k.mistura(0.45, h, k.mistura(1.0, h, (0.75, 0.82, 0.95), "MULTIPLY"))
    alt = k.foto("bark_brown_02_alt.jpg", 0.42, True); nr = k.relevo(alt, 1.0, 0.07, k.relevo(k.ruido(5, 7, 0.7), 0.5, 0.05)); m = k.poe(cor=h, rug=0.85, nrm=nr, espec=0.35)
    if cor:
        def racha(esc, larg, det):
            v = k.n("TexVoronoi", Scale=esc, Randomness=1.0, _feature="DISTANCE_TO_EDGE"); w = k.t.nodes.new("ShaderNodeVectorMath"); w.operation = "ADD"; q = k.n("TexNoise", Scale=det, Detail=5.0, Roughness=0.7); k.liga(k.co(), q.inputs["Vector"])
            e = k.t.nodes.new("ShaderNodeVectorMath"); e.operation = "SCALE"; k.t.links.new(q.outputs["Color"], e.inputs[0]); e.inputs["Scale"].default_value = 0.55 / esc * 2.2; k.liga(k.co(), w.inputs[0]); k.t.links.new(e.outputs[0], w.inputs[1]); k.t.links.new(w.outputs[0], v.inputs["Vector"])
            return k.rampa(v.outputs["Distance"], (0.0, 1.0), (larg * 0.35, 0.55), (larg, 0.0))
        f1, f2 = racha(2.7, 0.042, 2.2), racha(7.0, 0.040, 5.0); mancha = k.rampa(k.ruido(1.7, 6, 0.7), (0.42, 0.0), (0.60, 1.0))
        f = k.conta("ADD", k.conta("MULTIPLY", f1, k.conta("ADD", k.conta("MULTIPLY", mancha, 0.72), 0.28)), k.conta("MULTIPLY", k.conta("MULTIPLY", f2, mancha), 0.40))
        f = k.conta("ADD", f, k.conta("MULTIPLY", k.rampa(alt, (0.10, 1.0), (0.32, 0.0)), k.conta("MULTIPLY", mancha, 0.10)))
        if ate is not None:
            x = k.t.nodes.new("ShaderNodeSeparateXYZ"); k.liga(k.co(), x.inputs[0]); f = k.conta("MULTIPLY", f, k.rampa(k.conta("DIVIDE", k.conta("SUBTRACT", x.outputs["Y"], ate - 1.1), 1.1), (0.0, 1.0), (1.0, 0.0)))
        br = k.rampa(f, (0.0, (0, 0, 0)), (0.30, tuple(q * 0.30 for q in cor)), (0.75, cor), (1.0, tuple(min(1, q * 0.75 + 0.30) for q in cor)))
        k.poe(brilho=br, forca=forca)
    return m


def ceu(luar):
    """Céu de névoa com a lua por trás da copa; tudo o que é longe é só valor."""
    k = N("ceu"); g = k.t.nodes.new("ShaderNodeVectorMath"); g.operation = "DISTANCE"; k.liga(k.co(), g.inputs[0]); g.inputs[1].default_value = (*luar, -6)
    n = k.ruido(0.35, 9, 0.62, dist=0.8); n2 = k.ruido(1.3, 8, 0.7, dist=0.5); d = k.conta("ADD", k.conta("DIVIDE", g.outputs["Value"], 9.5), k.conta("MULTIPLY", k.conta("SUBTRACT", n, 0.5), 0.42))
    c = k.rampa(d, (0.0, (0.62, 0.70, 0.70)), (0.13, (0.27, 0.33, 0.35)), (0.36, (0.066, 0.088, 0.102)), (0.85, (0.006, 0.009, 0.013))); c = k.mistura(k.rampa(n2, (0.38, 0.0), (0.68, 0.42)), c, (0.010, 0.014, 0.019)); k.poe(cor=(0, 0, 0), brilho=c, forca=1.0, espec=0.0)
    malha("ceu", [(-11, -6, -6), (11, -6, -6), (11, 6, -6), (-11, 6, -6)], [(0, 1, 2, 3)], k.m)


def serras():
    """Dois cabeços com pinhal, que se desfazem na bruma pelo pé."""
    for z, y, cor, sem, amp in ((-5.2, 440, (0.050, 0.066, 0.076), 3, 52), (-4.6, 505, (0.020, 0.028, 0.034), 8, 34)):
        q = random.Random(sem); fs = [q.uniform(0, 6) for _ in range(4)]; pts, x = [], -120
        while x < 1420:
            b_ = y - amp * (math.sin(x / 170 + fs[0]) + .5 * math.sin(x / 71 + fs[1]) + .2 * math.sin(x / 23 + fs[2])); h = q.uniform(3, 13) * (1 if z > -5 else .5) * (1 if q.random() < .55 else .15); L = q.uniform(2.6, 5.5); pts += [(x, b_), (x + L * .5, b_ - h), (x + L, b_ + 1)]; x += L * q.uniform(1.0, 1.8)
        k = N("serra"); sp = k.t.nodes.new("ShaderNodeSeparateXYZ"); k.liga(k.co(), sp.inputs[0]); t = k.conta("DIVIDE", k.conta("SUBTRACT", k.conta("ADD", sp.outputs["Y"], k.conta("MULTIPLY", k.ruido(.8, 7, .65), 1.1)), (296 - y - 175) / 100), 2.3)
        k.poe(cor=(0, 0, 0), brilho=k.rampa(t, (0.30, (0.098, 0.128, 0.140)), (0.62, tuple(c * 1.5 for c in cor)), (1.0, cor)), forca=1.0, espec=0.0); chapa(Polygon(pts + [(1420, 760), (-120, 760)]).buffer(0), z, 0.02, 0.004, k.m)


def coroa(p, r, mat, z, estados, larg=17, sem=0, raio_cravo=5.0):
    """Aro com sete cravos, um por escolha: aceso, por escolher, ou fechado (None)."""
    aro(p, r, mat, z, 0, sem, .06); f = Point(*p).buffer(r + larg, 48).difference(Point(*p).buffer(r + 1, 48)); chapa(f, z - .06, .16, .045, mat, 4); torno([((r + larg - 2) / 100, .06), ((r + larg + 1.5) / 100, .13), ((r + larg + 4) / 100, .10), ((r + larg + 4) / 100, -.10)], P(p[0], p[1], z), mat, 128, ruido=.004, sem=sem + 1)
    for i, e in enumerate(estados):
        a = math.radians((210, 180, 142, 112, 74, 42, 10)[i]); c = P(p[0] + (r + larg * .56) * math.cos(a), p[1] - (r + larg * .56) * math.sin(a), z + .09); q = raio_cravo / 100 * (1.18 if i > 3 else 1)
        torno([(q * .95, 0.0), (q, .035), (q * 1.25, .035), (q * 1.35, 0.0)], c, LTZ if i > 3 else mat, 28); torno([(0, .055 if e else -.02), (q * .55, .045 if e else -.02), (q * .95, .01 if e else -.012)], c, FLOR if e else MORTO, 24)


LTZ = FLOR = MORTO = None
FUNDO = None
if __name__ == "__main__":
    s = limpar(20 if R_ else 26, escala=1 if R_ else 2, transparente=False)
    FUNDO = N("fundo").poe(cor=(0.012, 0.011, 0.011), rug=0.8); casca = m_casca(); fe, ltz, osso = m_ferro("aro", 1.9, 0.35, 1.0, 0.22, 1.3), m_latao(), m_osso("osso", 0.8)
    LUME = (0.03, 0.80, 0.43); aceso = m_luz("seiva", LUME, 1.6); FLOR = m_luz("flor", (0.10, 1.0, 0.58), 3.2); MORTO = N("morto").poe(cor=(0.010, 0.0095, 0.009), rug=0.8); LTZ = ltz
    viva = m_casca(LUME, 2.6)
    saida = {}
    if not RAMO:
        ceu((-1.7, 1.2)); serras(); T = {k: tuple(v) for k, v in NOS.items()}; evita = [(x, y, r + 24) for x, y, r in T.values()]
        tronco_vivo = m_casca(LUME, 2.8, ate=0.55); sombra = m_casca(tom=0.55)
        tr = [(462, 680, 0), (450, 600, 0), (434, 528, 0), (446, 455, 0), (436, 390, 0), (452, 320, 0), (438, 250, 0), (449, 190, 0), (446, 128, 0)]
        g = {"tronco": galho(tr, 84, 15, tronco_vivo, nome="tronco", lados=56)}
        for i, (x, y, rr) in enumerate(((262, 640, 30), (330, 662, 26), (560, 668, 30), (668, 640, 26), (190, 628, 16), (740, 634, 15))): galho([(448, 545, 0.15), ((448 * 1.2 + x) / 2.2, 572 + 9 * (i % 3), 0.30), (x, y, 0.0)], rr, 8, tronco_vivo if i < 4 else casca)
        # a copa: galhos grossos por trás, que não são de tocar e fazem a árvore ser árvore
        for i, (x0, y0, x1, y1, x2, y2, ra) in enumerate(((440, 330, 330, 238, 172, 96, 21), (446, 300, 395, 190, 330, 62, 17), (452, 330, 560, 236, 742, 118, 21), (448, 270, 520, 176, 566, 60, 16), (436, 430, 300, 392, 40, 338, 19), (452, 430, 610, 392, 872, 318, 19), (440, 380, 250, 300, 60, 176, 17), (452, 380, 650, 312, 850, 178, 17), (444, 230, 470, 130, 500, 40, 12))):
            q = galho([(x0, y0, -.35), ((x0 + x1) / 2 + r0.uniform(-14, 14), (y0 + y1) / 2 + 12, -.55), (x1, y1, -.75), ((x1 + x2) / 2 + r0.uniform(-20, 20), (y1 + y2) / 2 + r0.uniform(-14, 14), -.85), (x2, y2, -.9)], ra, 2.6, sombra, r0.uniform(0, 6), "copa"); gravetos(q[0], q[1], sombra, 15, 135, 2, (), .18)
        vivos = ("estilhaco", "erguer", "cortejo", "estalar", "sopro", "cova")
        def lig(nome, pts, a, b): g[nome] = galho(pts, a, b, viva if nome in vivos else casca, r0.uniform(0, 6), nome, 30)
        lig("estilhaco", [(436, 512, .1), (385, 494, .18), (325, 504, .12), (262, 468, 0)], 34, 15); lig("corrente", [(300, 498, .1), (225, 507, .05), (165, 454, .05), (104, 410, 0)], 19, 11)
        lig("erguer", [(442, 408, .1), (408, 372, .2), (365, 358, .12), (318, 318, 0)], 32, 15); lig("avancar", [(345, 342, .1), (270, 347, .1), (200, 302, .05), (128, 262, 0)], 19, 10); lig("cortejo", [(330, 328, .1), (300, 262, .15), (268, 215, .05), (232, 170, 0)], 19, 11)
        lig("estalar", [(440, 516, .1), (500, 490, .2), (565, 502, .12), (640, 462, 0)], 35, 15); lig("cova", [(600, 484, .1), (680, 494, .05), (745, 442, .05), (800, 398, 0)], 20, 11)
        lig("sopro", [(444, 402, .1), (485, 362, .2), (530, 350, .12), (588, 312, 0)], 32, 15); lig("vela_posta", [(560, 332, .1), (635, 334, .1), (712, 287, .05), (784, 248, 0)], 19, 10); lig("apagar", [(575, 322, .1), (598, 262, .12), (628, 215, .05), (656, 170, 0)], 18, 10)
        for n, (q, rs) in g.items(): gravetos(q, rs, casca, 10 if n != "tronco" else 6, 95 if n != "tronco" else 80, 1, evita, 0.3 if n != "tronco" else 0.62)
        comprado = {"golpe": "1010001", "estilhaco": "1001100", "erguer": "0100000", "cortejo": "0010000", "estalar": "1000000"}
        for n, (x, y, r) in T.items():
            z = 0.95 if n == "golpe" else 0.42; coroa((x, y), r - 5, ltz if n == "trevas" else fe, z, [c == "1" for c in comprado.get(n, "0000000")], 15, len(n))
            if n in vivos + ("golpe",): luz("POINT", P(x, y + r + 26, z + .35), forca=1.6, cor=(.1, .9, .55), tam=.2)
        for n, (q, rs) in g.items(): saida[n] = [[round(float(a), 1), round(float(b), 1)] for a, b, _ in q[::3]]
        json.dump({"nos": NOS, "galhos": saida}, open(os.path.dirname(os.path.abspath(__file__)) + "/arvore.json", "w"))
        for x, y in ((180, 566), (232, 582), (700, 572), (770, 584)):          # cruzes no monte
            m = m_foto("pedra", "dark_rock_02", 0.6, val=1.4); h = r0.uniform(38, 54); g_ = r0.uniform(-7, 7)
            for b in (box(x - 5, y - h, x + 5, y + 20), box(x - 15, y - h * .74, x + 15, y - h * .74 + 9)): o = chapa(Polygon([(x + (u - x) * math.cos(math.radians(g_)) - (v - y) * math.sin(math.radians(g_)), y + (u - x) * math.sin(math.radians(g_)) + (v - y) * math.cos(math.radians(g_))) for u, v in b.exterior.coords]), 0.2, .13, .03, m)
        chao = [(x, 583 + 10 * math.sin(x / 90) + 5 * math.sin(x / 31) + 3 * math.sin(x / 11)) for x in range(-40, 1330, 6)]; m = m_foto("terra", "dark_rock_02", 0.5, (0.7, 0.8, 0.9), .8, forca=1.0, dist=.08); chapa(Polygon(chao + [(1330, 700), (-40, 700)]), 0.15, .6, .12, m, 5)
        for i in range(620):
            x = r0.uniform(-20, 1300); y = 586 + 10 * math.sin(x / 90) + 5 * math.sin(x / 31); h = r0.uniform(7, 24); e = r0.uniform(-7, 7); z = r0.uniform(.3, .85); tubo([P(x, y + 6, z), P(x + e * .4, y - h * .6, z), P(x + e, y - h, z)], [.012, .008, .001], casca, 4)
        mc = m_cera_clara(luzd=1.0)
        for x, y, h, r in ((372, 584, .34, .065), (392, 588, .20, .055), (512, 586, .26, .06)):
            antes = set(bpy.data.objects); vela((0, 0, 0), r, h, mc, int(x), alt_chama=.23); nv = [o for o in bpy.data.objects if o not in antes]
            for o in nv: o.matrix_world = Matrix.Translation(P(x, y, 1.0)) @ Matrix.Rotation(math.radians(-90), 4, "X") @ o.matrix_basis
            luz("POINT", P(x, y - h * 100 - 14, 1.15), forca=2.6, cor=(1, .52, .2), tam=.05)
    else:
        ceu((-3.0, 1.6)); H = (170, 330); brasa = m_casca((1.0, 0.36, 0.05), 1.5)
        tr = galho([(-120, 480, -.2), (-20, 420, 0), (70, 368, .1), (170, 330, .1), (300, 322, .1), (430, 312, .1), (560, 318, .1)], 66, 30, m_casca(LUME, 2.8), lados=56)
        g = {"meio": tr, "a1": galho([(268, 318, .1), (322, 262, .2), (330, 205, .15), (372, 150, .05)], 29, 17, viva), "a1b": galho([(336, 200, .1), (420, 214, .1), (505, 176, .1), (590, 128, .05)], 18, 11, casca),
             "a2": galho([(300, 330, .1), (352, 388, .2), (356, 440, .15), (392, 492, .05)], 29, 17, casca), "a2b": galho([(360, 430, .1), (440, 424, .1), (520, 462, .1), (606, 506, .05)], 18, 11, casca),
             "t1": galho([(520, 316, .1), (610, 292, .15), (690, 262, .1), (792, 170, .05)], 25, 14, casca), "t2": galho([(540, 318, .1), (640, 330, .15), (720, 326, .1), (828, 316, .05)], 25, 14, casca), "t3": galho([(530, 320, .1), (610, 356, .15), (690, 384, .1), (792, 460, .05)], 25, 14, brasa)}
        F = {"a11": (372, 150, 40), "a12": (590, 128, 40), "a21": (392, 492, 40), "a22": (606, 506, 40), "t1": (792, 170, 46), "t2": (828, 316, 46), "t3": (792, 460, 46)}
        evita = [(x, y + 20, r + 62) for x, y, r in F.values()] + [(170, 330, 110), (380, 316, 60)]
        for n, (q, rs) in g.items(): gravetos(q, rs, casca, 7, 120, 1, evita, 0.15)
        for i, (x0, y0, x1, y1, x2, y2, ra) in enumerate(((60, 372, 250, 210, 470, 20, 30), (200, 340, 420, 250, 700, 60, 26), (120, 400, 330, 470, 560, 610, 28), (330, 330, 560, 420, 760, 590, 22), (420, 320, 620, 220, 900, 90, 20))): q = galho([(x0, y0, -.8), ((x0 + x1) / 2, (y0 + y1) / 2 + 20, -1.1), (x1, y1, -1.3), ((x1 + x2) / 2, (y1 + y2) / 2 - 16, -1.4), (x2, y2, -1.5)], ra, 5, m_casca(tom=.5), i, "copa"); gravetos(q[0], q[1], casca, 12, 190, 2, (), .2)
        coroa(H, 62, fe, .85, [True, False, False, False, False, False, False], 19, 4, 6.5)
        for n, (x, y, r) in F.items(): aro((x, y), r, ltz if n[0] == "t" else fe, .30, 8 if n[0] == "t" else 0, hash(n) % 30, .085)
        for i in range(5):                # os graus: nós no galho, acesos até onde se comprou
            x = 296 + i * 42; y = 322 - 6 * math.sin(i * .8); torno([(0, .16), (.05, .155), (.09, .12), (.115, .05), (.12, -.02)], P(x, y, .38), FLOR if i < 3 else MORTO, 32); torno([(.115, .10), (.13, .14), (.155, .13), (.165, .05), (.165, -.05)], P(x, y, .38), fe, 40)
        saida = {n: [[round(float(a), 1), round(float(b), 1)] for a, b, _ in q[::3]] for n, (q, rs) in g.items()}
        json.dump({"nos": F, "galhos": saida}, open(os.path.dirname(os.path.abspath(__file__)) + "/ramo.json", "w"))
    mundo(0.12, cor=(0.35, 0.45, 0.55)); luz("AREA", (-7.5, 6.5, 5.0), (-1.5, 0, 0), 1700, (0.74, 0.85, 1.0), 1.6); luz("AREA", (-1.0, 3.5, -4.0), (-1.5, 0, 0), 1500, (0.62, 0.78, 0.95), 2); luz("AREA", (6, -3, 5), (-1, 0, 0), 130, (1.0, 0.62, 0.32), 2)
    render(RAIZ + "/" + ("ramo" if RAMO else "arvore") + ("_r" if R_ else "_cena") + ".png")
