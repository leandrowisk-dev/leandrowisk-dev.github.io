"""A sala do início, igual para todos: parede de silhar, viga de carvalho e seis pendões de lã, um por classe.
python3 pendoes.py [rascunho] -> $NOVA_TMP/pendoes.png. Mais uma classe = mais um pendão e um emblema."""
from pecas_de_classe import *
sys.path.insert(0, A_ + "/../../nova/fonte"); import cripta as CR
R_ = "rascunho" in sys.argv; r0 = random.Random(4); X0, DX, LP, Y0, Y1 = 86, 138, 116, 108, 452


def dobra(x, y, sem):
    """Pregas do pano: apertadas em cima, soltas em baixo."""
    t = (y - Y0) / (Y1 - Y0); u = x / LP; return .08 + .105 * (.30 + .9 * t) * math.sin(u * 11 + sem * 1.7 + .5 * t) + .06 * t * math.sin(u * 5.1 + sem + t * 3) + .02 * math.sin(t * 7 + sem)


def pendao(q, cx, sem, lt, fe):
    c = E.linear(E.LUZ[q]); m = max(c); tom = tuple(.010 + .20 * (v / m) ** 1.45 for v in c) if q != "cacador" else (.085, .105, .145)
    pano = m_foto("la_" + q, "velour_velvet", 1.1, tuple(v * 1.0 for v in tom), 1.0, .95, 1.2, .015, sat=0, val=1.55, sujo=.9, fr_dist=.5, pelo=.5)
    orla = m_foto("orla_" + q, "velour_velvet", 1.4, (.40, .25, .09), 1.0, .8, 1.2, .015, sat=0, val=1.9)
    nx, ny = 70, 190; v, f = [], []; bico = lambda u: 46 * (1 - abs(2 * u - 1)) ** 1.0 - 5 * abs(math.sin(u * 9 + sem)) - 3 * abs(math.sin(u * 23 + sem * 2))        # ponta em bico
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, t = i / nx, j / ny; x = (u - .5) * LP * (1 - .05 * t); y = Y0 + t * (Y1 - 40 - Y0 + bico(u)); v.append(tuple(P(cx + x, y, dobra(x, y, sem))))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + nx + 1, a + nx + 2, a + 1))
    o = malha("pano", v, f, pano); o.data.materials.append(orla)
    for p in o.data.polygons:
        i, j = p.index % nx, p.index // nx
        if min(i, nx - 1 - i) in (3, 4, 6) or (ny - 1 - j) in (6, 7, 8, 9, 13): p.material_index = 1
    s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .02
    # franja
    fr = N("franja").poe(cor=(.42, .30, .14), rug=.9)
    for i in range(0, nx + 1, 1): p = Vector(v[ny * (nx + 1) + i]); tubo([p, p + Vector((r0.uniform(-.01, .01), -.10, .01)), p + Vector((r0.uniform(-.02, .02), -.17 - r0.uniform(0, .03), 0))], [.010, .010, .006], fr, 5)
    # emblema: chapa batida, cosida ao pano, que segue as pregas
    si, rel = E.emblema(q); antes = set(bpy.data.objects); mt = m_ferro("claro_" + q, 7.0, .05, 1., .12, 1.6)
    K = .56; yy = 250; bate(si, cx, yy, K, 0, .09, 5.5, mt); bate(rel, cx, yy, K, .07, .06, 5, lt)
    for o in set(bpy.data.objects) - antes:
        for w in o.data.vertices: w.co.z += dobra(w.co.x * 100 + 640 - cx, 296 - w.co.y * 100, sem) * .75 + .045
    # a vara com argolas, e o remate de cada ponta igual para todos
    tubo([P(cx - LP / 2 - 7, Y0 - 2, .10), P(cx + LP / 2 + 7, Y0 - 2, .10)], .055, fe, 16)
    for s_ in (-1, 1): torno([(0, .10), (.05, .085), (.082, .03), (.082, -.03), (.05, -.085), (0, -.10)], P(cx + s_ * (LP / 2 + 9), Y0 - 2, .10), lt, 24)
    for k in (-.36, 0, .36): x = cx + k * LP; tubo([P(x + 9 * math.cos(a), Y0 - 9 - 13 * math.sin(a), .10 + .10 * math.cos(a * 2)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], .020, fe, 8, True)
    for k in range(9): x = cx + (k / 8 - .5) * LP * .94; tubo([P(x + 7 * math.cos(a) * .4, Y0 - 1 + 8 * math.sin(a), .10 + .09 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 17)[:-1]], .013, orla, 6, True)


if __name__ == "__main__":
    limpar(12 if R_ else 16, escala=1 if R_ else 2, transparente=False); fe, lt = m_ferro("vara", 1.8, .5, 1., .4), m_latao("lt", .8)
    CR.parede(Point(0, 0).buffer(1), -40, 1330, -30, 640, CR.m_granito("muro", .50), r0)
    for o in list(bpy.data.objects):
        if o.type == "CURVE": o.location.z -= .35
    # a viga: carvalho falquejado, com cintas de ferro
    viga = m_foto("viga", "dark_wood", .28, (1, .80, .60), .85, .95, 1.6, .06, sat=.38, val=1.05, sujo=.8); ys = np.linspace(-20, 1300, 90); g = Polygon([(x, 62 + 2 * math.sin(x / 60) + 1.2 * math.sin(x / 19)) for x in ys] + [(x, 98 + 2 * math.sin(x / 71 + 1) + 1.2 * math.sin(x / 23)) for x in ys[::-1]]); chapa(g, -.25, .62, .07, viga, 4)
    for x in (18, 293, 569, 846, 1262):
        chapa(box(x - 9, 58, x + 9, 102), -.2, .62, .02, fe, 2)
        for y in (70, 91): torno([(0, .07), (.035, .055), (.05, .02), (.052, 0)], P(x, y, .42), fe, 16)
    for i, q in enumerate(E.CLASSES): pendao(q, X0 + DX * i, i, lt, fe)
    mundo(.07, cor=(.40, .46, .55)); luz("AREA", (-8.5, 5.5, 6.0), (-2, 0, 0), 1150, (1., .78, .52), 1.1); luz("AREA", (5, 5, 4), (0, 0, 0), 150, (.55, .68, 1.), 2.)
    for i in range(6): luz("AREA", P(X0 + DX * i - 10, 60, 2.6), P(X0 + DX * i, 260, 0), 44, (1., .80, .56), .4)
    render(RAIZ + "/pendoes" + ("_r" if R_ else "") + ".png"); print("OK pendoes")
