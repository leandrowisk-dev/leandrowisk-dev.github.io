"""Os quatro baús das Ondas em cima da mesa da cripta, duas vezes: todos fechados e todos abertos. O jogo põe a dos fechados e, por cima,
o pedaço da outra em cada baú que ele abriu (`interface/tela_das_ondas.gd`).
python3 motor/baus.py fechados|abertos   -> $NOVA_TMP/motor/baus_*.png ; depois motor/levar_baus.py"""
import sys, os; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A + "/../fonte")
import mapa as D; from mapa import *
SAI = RAIZ + "/motor"; os.makedirs(SAI, exist_ok=True); ESC = float(os.environ.get("ESCALA", 1.25)); AM = int(os.environ.get("AMOSTRAS", 40)); ABERTOS = sys.argv[1] == "abertos"
# centro da base de cada baú, em píxeis da tela de 1280 x 592 (o jogo tem as mesmas contas)
ONDE = {"ouro": (240, 228), "ferro": (654, 228), "pecas": (240, 490), "lendario": (654, 490)}; TAM = 0.86
L, F, A_, T = 2.55, 1.25, 0.72, 0.42        # largura, fundo, altura do corpo, altura da tampa


def solido(v, f, mat, raio=0.025, passos=3, liso=False):
    o = malha("s", v, f, mat, liso); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
    if raio: m = o.modifiers.new("b", "BEVEL"); m.width = raio; m.segments = passos; m.limit_method = "ANGLE"
    o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(38)); return o


def caixa(c, t, mat, raio=0.025):
    x, y, z = c; a, b, h = t[0] / 2, t[1] / 2, t[2] / 2
    v = [(x + i * a, y + j * b, z + k * h) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    return solido(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, raio)


def arco(n=12, f=F, t=T, d=0.0):
    """O perfil da tampa, no plano fundo x altura: da frente para trás."""
    return [(-(f / 2 + d) * math.cos(math.pi * i / n), (t + d) * math.sin(math.pi * i / n) ** 0.72) for i in range(n + 1)]


def casca(x0, x1, por_fora, por_dentro, mat, raio=0.02):
    v, f = [], []; n = len(por_fora)
    for x in (x0, x1):
        for p in por_fora + por_dentro: v.append((x, p[0], p[1]))
    m = 2 * n
    for i in range(n - 1):
        f += [(i, i + 1, m + i + 1, m + i), (n + i, m + n + i, m + n + i + 1, n + i + 1), (i, n + i, n + i + 1, i + 1), (m + i, m + i + 1, m + n + i + 1, m + n + i)]
    f += [(0, m, m + n, n), (n - 1, n + n - 1, m + n + n - 1, m + n - 1)]
    return solido(v, f, mat, raio)


def bau(nome, madeira, ferro, forro, sem):
    r = random.Random(sem); o0 = set(bpy.data.objects); e = 0.10
    # corpo: três tábuas à frente e atrás, duas dos lados, com folga entre elas
    for k in range(3):
        h = A_ / 3; z = h * (k + .5); q = lambda: r.uniform(-.008, .008)
        caixa((0, -F / 2 + e / 2 + q(), z), (L, e, h - .012), madeira); caixa((0, F / 2 - e / 2 + q(), z), (L, e, h - .012), madeira)
        for s_ in (-1, 1): caixa((s_ * (L / 2 - e / 2) + q(), 0, z), (e, F - e * 1.6, h - .012), madeira)
    caixa((0, 0, 0.05), (L - .1, F - .1, .1), madeira); caixa((0, 0, 0.13), (L - 2 * e, F - 2 * e, .06), forro, .01)
    # ferragens do corpo
    for x in (-0.86, 0.86):
        caixa((x, -F / 2 - .018, A_ / 2), (.17, .045, A_ + .03), ferro, .014); caixa((x, F / 2 + .018, A_ / 2), (.17, .045, A_ + .03), ferro, .014)
        for z in (.12, .36, .60): torno([(0, .045), (.022, .038), (.034, .016), (.036, 0)], (0, 0, 0), ferro, 16).matrix_world = Matrix.Translation((x, -F / 2 - .038, z)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (.13, A_ - .13): caixa((x * (L / 2 - .10), y * (F / 2 + .014), z), (.25, .04, .22), ferro, .012); caixa((x * (L / 2 + .014), y * (F / 2 - .10), z), (.04, .25, .22), ferro, .012)
    caixa((0, -F / 2 - .014, A_ - .02), (L, .04, .07), ferro, .012)
    caixa((0, -F / 2 - .035, A_ - .20), (.36, .06, .40), ferro, .02); torno([(0, .02), (.05, .02), (.07, .0)], (0, 0, 0), m_luz("furo" + nome, (0, 0, 0), 0), 24).matrix_world = Matrix.Translation((0, -F / 2 - .064, A_ - .24)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    corpo = [o for o in bpy.data.objects if o not in o0]; o1 = set(bpy.data.objects)
    # tampa abaulada em tábuas, com as mesmas cintas
    fora, dentro = arco(), arco(d=-.09)
    n = len(fora); casca(-L / 2, L / 2, fora, dentro, madeira, .02)
    for s_ in (-1, 1): solido([(s_ * (L / 2 - .10 * i), *p) for i in (0, 1) for p in dentro], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(n - 1, 0, n, 2 * n - 1)], madeira, 0)
    for x in (-0.86, 0.86): casca(x - .085, x + .085, arco(d=.032), arco(d=-.01), ferro, .012)
    for x in (-1, 1): casca(x * (L / 2 - .07) - .075, x * (L / 2 - .07) + .075, arco(d=.026), arco(d=-.01), ferro, .012)
    caixa((0, -F / 2 - .02, .05), (L, .045, .10), ferro, .012); caixa((0, -F / 2 - .05, -.02), (.17, .05, .30), ferro, .02)
    tampa = [o for o in bpy.data.objects if o not in o1]
    giro = Matrix.Translation((0, F / 2, A_ + .01)) @ Matrix.Rotation(math.radians(-104 if ABERTOS else 0), 4, "X") @ Matrix.Translation((0, -F / 2, 0))
    for o in tampa: o.matrix_world = giro @ o.matrix_world
    return corpo + tampa


def moedas(ouro, quantas=420):
    r = random.Random(8); perfil = [(0, .018), (.062, .018), (.070, .026), (.085, .026), (.090, .013), (.085, 0), (0, 0)]
    molde = torno(perfil, (0, 0, 0), ouro, 28); saida = [molde]; molde.location = (0, 0, .2)
    for i in range(quantas):
        x, y = r.uniform(-1.10, 1.10), r.uniform(-.46, .46); alto = .22 + .52 * max(0, 1 - (x / 1.15) ** 2 - (y / .62) ** 2) ** .8
        o = bpy.data.objects.new("moeda", molde.data); bpy.context.scene.collection.objects.link(o)
        o.matrix_world = Matrix.Translation((x, y, r.uniform(alto - .16, alto))) @ Matrix.Rotation(r.uniform(0, 6.28), 4, "Z") @ Matrix.Rotation(r.gauss(0, .42), 4, "X"); saida.append(o)
    v = []; f = []; nx, ny = 40, 20                       # o monte por baixo, para não haver buracos
    for j in range(ny + 1):
        for i in range(nx + 1): x, y = -1.17 + 2.34 * i / nx, -.525 + 1.05 * j / ny; v.append((x, y, .16 + .46 * max(0, 1 - (x / 1.15) ** 2 - (y / .62) ** 2) ** .8))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    saida.append(malha("monte", v, f, ouro)); return saida


def barras(ferro):
    r = random.Random(5); s_ = []
    for z, ys, gira in ((.25, (-.30, 0, .30), 0), (.43, (-.20, .16), .10), (.60, (-.02,), -.16)):
        for y in ys:
            for x in ((-.55, .55) if z < .5 else (0.02,)):
                v = [(i * (.47 - .05 * k), j * (.13 - .03 * k), k * .16) for k in (0, 1) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                o = solido(v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ferro, .022)
                o.matrix_world = Matrix.Translation((x, y, z - .08)) @ Matrix.Rotation(gira + r.uniform(-.07, .07), 4, "Z"); s_.append(o)
    return s_


def do_kit(ficheiro, tam, onde, giros, deitar=False, metade=False):
    """Uma peça do kit do Venâncio, toda junta, com `tam` no lado maior. `deitar` = o lado maior ao comprido do baú; `metade` = só a de um lado do corpo."""
    objs = importar(V + ficheiro + ".glb"); ms = [malha_solta(o) for o in objs if o.type == "MESH"]
    if metade:
        for o in ms:
            b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.x < 0], context="VERTS"); b.to_mesh(o.data); b.free()
        ms = [o for o in ms if len(o.data.vertices)]
    co = np.array([v.co[:] for o in ms for v in o.data.vertices]); lo, hi = co.min(0), co.max(0); lados = hi - lo
    m = Matrix.Scale(tam / lados.max(), 4) @ Matrix.Translation(-Vector((lo + hi) / 2))
    if deitar:
        ordem = np.argsort(-lados); r = np.zeros((3, 3))
        for para, de in enumerate(ordem): r[para, de] = 1
        if np.linalg.det(r) < 0: r[2] *= -1
        m = Matrix(r.tolist()).to_4x4() @ m
    for o in ms: o.matrix_world = Matrix.Translation(onde) @ Matrix.Rotation(giros[2], 4, "Z") @ Matrix.Rotation(giros[0], 4, "X") @ Matrix.Rotation(giros[1], 4, "Y") @ m
    for o in objs: bpy.data.objects.remove(o)
    return ms


def por_em(objs, x, y, k):
    m = Matrix.Translation(M3(x, y, 0.02)) @ Matrix.Rotation(math.radians(k), 4, "Z") @ Matrix.Scale(TAM, 4)
    for o in objs: o.matrix_world = m @ o.matrix_world


s = limpar(AM, 1280, 960, escala=ESC, transparente=False, camera=False)
c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 12.8; o = bpy.data.objects.new("c", c); o.location = Vector((0, -math.sin(INC), math.cos(INC))) * 20; o.rotation_euler = (INC, 0, 0); s.collection.objects.link(o); s.camera = o
r0 = random.Random(4); y = -7.0
while y < 7.0:
    h = r0.uniform(1.25, 1.7); b = Polygon([(640 - 1300, 296 - (y + h) * 100), (640 + 1300, 296 - (y + h) * 100), (640 + 1300, 296 - y * 100), (640 - 1300, 296 - y * 100)]).buffer(-1.6)
    m = m_foto("tabua%.1f" % y, "wood_table_worn", 0.13, (0.50, 0.44, 0.40), 1.0, 1.1, 1.0, 0.05, sat=0.55, val=r0.uniform(0.52, 0.75), sujo=0.9)
    t = chapa(b, -0.42 + r0.uniform(-.015, .015), 0.4, 0.04, m); t.location.x += r0.uniform(-3, 3); y += h
vela(M3(938, 118), 0.17, 0.62, m_cera_clara(luzd=1.2), 21, luzw=0, alt_chama=0.5); vela(M3(988, 84), 0.13, 0.36, m_cera_clara("c2", 1.2), 4, alt_chama=0.42); disco(938, 120, 0.33, 0.05, m_cera_clara("poca"), 2)
luz("POINT", M3(944, 118, 1.2), forca=48, cor=(1.0, 0.60, 0.30), tam=0.12)
forro = m_foto("forro", "velour_velvet", 0.7, (0.30, 0.05, 0.05), 1.0, val=0.5); fe = m_ferro("cinta", 1.9, 0.55)
carv = m_foto("carvalho", "dark_wood", 0.42, (1.0, 0.80, 0.60), 0.7, 0.8, 1.0, 0.05, sat=0.55, val=1.75, sujo=0.75); negra = m_foto("negra", "dark_wood", 0.42, (0.42, 0.50, 0.50), 1.0, 0.6, 1.0, 0.05, sat=0.4, val=0.9, sujo=0.8)
for nome, x, y, k, md, fr, sem in (("ouro", *ONDE["ouro"], 3, carv, m_latao("cinta_l"), 1), ("ferro", *ONDE["ferro"], -2, carv, fe, 2), ("pecas", *ONDE["pecas"], -3, carv, fe, 3), ("lendario", *ONDE["lendario"], 2, negra, m_latao("cinta_n", 0.4), 4)):
    objs = bau(nome, md, fr, forro, sem)
    if ABERTOS:
        if nome == "ouro":
            k2 = N("ouro"); objs += moedas(k2.poe(cor=k2.mistura(k2.ruido(9, 5), (0.80, 0.46, 0.10), (1.0, 0.72, 0.26)), metal=1.0, rug=0.26, brilho=(1.0, 0.55, 0.12), forca=0.05))
        elif nome == "ferro": objs += barras(m_ferro("lingote", 3.4, 0.25, 1.6, 0.3))
        elif nome == "pecas":
            objs += do_kit("cabeca_t1b", .78, (-.56, .06, .50), (math.radians(-8), 0, math.radians(24))) + do_kit("bracos_t4", .74, (.10, -.12, .44), (0, math.radians(-14), math.radians(28)), True, True) + do_kit("pernas_t5", .84, (.68, .06, .46), (math.radians(-34), 0, math.radians(-20)), True, True)
            l_ = bpy.data.lights.new("nas_pecas", "POINT"); l_.energy = 9; l_.color = (1.0, .80, .58); l_.shadow_soft_size = .3; lo2 = bpy.data.objects.new("nas_pecas", l_); lo2.location = (0, -.35, 1.5); s.collection.objects.link(lo2); objs.append(lo2)
        else:
            lo, la = lacaio(); cr = centrar(parte(lo, ["Head"]), .92); lo.hide_render = la.hide_render = True; cr.materials.clear(); kk = N("cranio_de_ouro")
            cr.materials.append(kk.poe(cor=kk.mistura(kk.rampa(kk.fresta(.12), (.2, 1.0), (.9, 0.0)), (0.95, 0.60, 0.20), (.05, .02, .008)), metal=1.0, rug=0.27, brilho=(1.0, .38, .05), forca=.03))
            q = bpy.data.objects.new("cr", cr); s.collection.objects.link(q); q.matrix_world = Matrix.Translation((0, .02, .62)) @ Matrix.Rotation(math.radians(-32), 4, "X"); objs.append(q)
            l_ = bpy.data.lights.new("de_dentro", "POINT"); l_.energy = 34; l_.specular_factor = 0; l_.color = (1.0, .36, .08); l_.shadow_soft_size = .25; lo2 = bpy.data.objects.new("de_dentro", l_); lo2.location = (0, -.05, .30); s.collection.objects.link(lo2); objs.append(lo2)
            l_ = bpy.data.lights.new("na_tampa", "POINT"); l_.energy = 6; l_.specular_factor = 0; l_.color = (1.0, .42, .10); l_.shadow_soft_size = .3; lo2 = bpy.data.objects.new("na_tampa", l_); lo2.location = (0, .1, 1.3); s.collection.objects.link(lo2); objs.append(lo2)
    bpy.context.view_layer.update()
    por_em(objs, x, y, k)
mundo(0.06, cor=(0.4, 0.5, 0.65)); luz("AREA", (-7.5, 6.0, 7.5), (-0.8, 0, 0), 1250, (1.0, 0.86, 0.68), 1.2); luz("AREA", (-3, -8, 6), (-1.5, 0, 0), 260, (1.0, 0.80, 0.60), 2.5); luz("AREA", (7, -4, 5), (0, 0, 0), 60, (0.45, 0.62, 1.0), 2.5)
if "RECORTE" in os.environ: x0, y0, x1, y1 = map(float, os.environ["RECORTE"].split(",")); s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_min_y, s.render.border_max_x, s.render.border_max_y = x0, y0, x1, y1
render(f"{SAI}/baus_{sys.argv[1]}{"_r" if "RECORTE" in os.environ else ""}.png")
