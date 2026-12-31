"""A capa: o vale ao anoitecer, a vila murada a arder ao longe e seis estandartes cravados no monte. Nenhum personagem.
python3 capa.py [rascunho] -> $NOVA_TMP/capa_cena.png; python3 capa.py longe -> $NOVA_TMP/capa_longe.png (a distância, para a névoa)"""
from pecas_de_classe import *
import pendoes as PD
R_ = "rascunho" in sys.argv; LONGE = "longe" in sys.argv; r0 = random.Random(7); rn = np.random.RandomState(7)
import lume
CAM = (0, 0, 3.0); VILA = (6, 235)


def fbm(x, y, s, sem, o=5): return lume.ruido(np.asarray(x, float) / s + 300, np.asarray(y, float) / s + 300, sem, o) - .5
def rio(y): return 25 * np.sin((y - 42) / 37)
def passo(a, b, v): t = np.clip((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def alt(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); perto = .15 - 1.75 * np.exp(-(x / 2.9) ** 2) * passo(6, 13, y) + .25 * fbm(x, y, 3, 1) + 0.02 * np.abs(x) ; cai = passo(11.5 + .3 * np.abs(x), 78, y)
    vale = -33 + 9 * fbm(x, y, 60, 2) + 2.2 * fbm(x, y, 12, 3); lado = np.clip(np.abs(x - 5) - 70 - .10 * y, 0, 999) * .33; vale = vale + lado * (1 + fbm(x, y, 70, 5)) + passo(330, 900, y) * 95 * (.75 + 1.5 * fbm(x, y, 190, 6, 6)) + passo(420, 1000, y) * 24 * fbm(x, y, 60, 9, 6)
    d = np.hypot((x - VILA[0]) / 1.5, y - VILA[1]); vale = vale + 17 * (1 - passo(26, 70, d)); m = np.abs(x - rio(y)); k = (y < 330) * (y > 56); vale = np.where(k, vale * passo(5, 24, m) + (-36.5) * (1 - passo(5, 24, m)), vale); return perto * (1 - cai) + vale * cai


def vert(v, f, mat, nome="m", liso=False): return malha(nome, v, f, mat, liso)
def terreno():
    ys = np.concatenate([np.linspace(1.5, 18, 120), np.linspace(18.3, 90, 90), np.linspace(91, 330, 200), np.linspace(333, 1500, 150)]); nx = 360; v, f = [], []; U_ = np.linspace(-1, 1, nx)
    for y in ys: xs = U_ * (y * .85 + 7); v += list(zip(xs, np.full(nx, y), alt(xs, np.full(nx, y))))
    for j in range(len(ys) - 1):
        for i in range(nx - 1): a = j * nx + i; f.append((a, a + 1, a + nx + 1, a + nx))
    k = N("erva"); n = k.ruido(.05, 8, .7); n2 = k.ruido(1.6, 7, .75); n3 = k.ruido(9, 5, .8); c = k.mistura(k.rampa(n, (.38, 0.), (.62, 1.)), (.030, .034, .014), (.075, .062, .030)); c = k.mistura(k.rampa(n2, (.42, 0.), (.66, .8)), c, (.022, .018, .013)); c = k.mistura(k.rampa(n3, (.55, 0.), (.75, .5)), c, (.13, .105, .05)); malha("terra", v, f, k.poe(cor=c, rug=.95, nrm=k.relevo(n2, .8, .12, k.relevo(n3, .9, .04))))
    w = N("agua").poe(cor=(.010, .014, .018), rug=.10, metal=.0, espec=1.0, verniz=.6); ys = np.linspace(58, 330, 80); v, f = [], []
    for y in ys: v += [(rio(y) - 19, y, -34.2), (rio(y) + 19, y, -34.2)]
    malha("rio", v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(79)], w)


def arvores():
    fo = N("folha"); n = fo.ruido(.6, 5, .7); m = fo.poe(cor=fo.mistura(n, (.012, .017, .008), (.040, .036, .014)), rug=1.); tipos = []
    for s in range(4):
        bm = bmesh.new()
        for b in range(9): q = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r0.uniform(.9, 1.6)); d = Vector((r0.uniform(-1.3, 1.3), r0.uniform(-1.3, 1.3), 2.2 + r0.uniform(-.7, 2.1))); [setattr(v, "co", v.co * r0.uniform(.82, 1.15) + d) for v in q["verts"]]
        bmesh.ops.create_cone(bm, segments=6, radius1=.28, radius2=.2, depth=2.6, matrix=Matrix.Translation((0, 0, 1.0))); me = bpy.data.meshes.new("arv"); bm.to_mesh(me); bm.free(); me.materials.append(m); tipos.append(me)
    n = 0
    while n < 2600:
        y = 45 + 700 * rn.rand() ** 1.6; x = (rn.rand() * 2 - 1) * (y * .72 + 5); d = math.hypot((x - VILA[0]) / 1.5, y - VILA[1])
        if d < 52 or (y < 330 and abs(x - rio(y)) < 21) or (y < 175 and abs(x) < 9 + y * .05) or fbm(x, y, 34, 12, 3) < -.01: continue
        o = bpy.data.objects.new("a", tipos[n % 4]); o.location = (x, y, float(alt(x, y)) - .3); o.scale = (r0.uniform(.9, 1.9),) * 3; o.rotation_euler.z = r0.uniform(0, 6); bpy.context.scene.collection.objects.link(o); n += 1


FOGOS = []      # (x, y, z, tamanho) para a montagem pôr o lume e o fumo por cima
def caixa(x, y, z, w, d, h, g, mat): c, s = math.cos(g), math.sin(g); q = [(x + a * c - b * s, y + a * s + b * c) for a, b in ((-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2))]; return malha("cx", [(*p, z) for p in q] + [(*p, z + h) for p in q], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], mat, False)
def vila():
    pd = m_foto("muro", "castle_wall_slates", .10, (.9, .8, .66), .6, 1., 1., .2, sat=.5, val=.95); cal = m_foto("cal", "castle_wall_slates", .16, (.85, .76, .62), .7, 1., .8, .1, sat=.4, val=.8); te = m_foto("telha", "castle_wall_slates", .35, (.42, .22, .14), .9, 1., 1., .1, val=.8); jan = m_luz("janela", (1., .48, .12), 9); X, Y = VILA; ax, ay = 58, 38
    n = 30; an = [2 * math.pi * i / n + .1 for i in range(n)]; pos = [(X + ax * math.cos(a) * (1 + .05 * math.sin(3 * a)), Y + ay * math.sin(a)) for a in an]
    for i in range(n):
        (x0, y0), (x1, y1) = pos[i], pos[(i + 1) % n]; l = math.hypot(x1 - x0, y1 - y0); g = math.atan2(y1 - y0, x1 - x0); mx, my = (x0 + x1) / 2, (y0 + y1) / 2; z = float(alt(mx, my)); caixa(mx, my, z - 6, l + .6, 2.2, 14.5, g, pd)
        for k in range(int(l / 1.9)): t = (k + .5) / int(l / 1.9); caixa(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z + 8.4, 1.0, 2.2, 1.3, g, pd)
        if i % 3 == 0:
            z = float(alt(x0, y0)); caixa(x0, y0, z - 6, 6.4, 6.4, 20.5, g, pd)
            for a in range(3):
                for b in range(3):
                    if a != 1 or b != 1: caixa(x0 + (a - 1) * 2.5, y0 + (b - 1) * 2.5, z + 14.4, 1.4, 1.4, 1.5, 0, pd)
            if r0.random() < .6: caixa(x0 + math.sin(g) * 0, y0 - 3.3, z + 9.5, .7, .3, 1.5, 0, jan)
    gx, gy = X - 4, Y - ay - .6; z = float(alt(gx, gy + 2))                                    # a porta, virada para nós
    for s in (-1, 1): caixa(gx + s * 5.6, gy, z - 6, 5.4, 7, 23, 0, pd); [caixa(gx + s * 5.6 + (a - 1) * 2, gy - 3, z + 17, 1.1, 1.2, 1.4, 0, pd) for a in range(3)]
    caixa(gx, gy, z + 6.5, 7, 5, 6, 0, pd); caixa(gx, gy - 1.2, z - 6, 6, 1, 12.6, 0, m_foto("pt", "dark_wood", .3, (.4, .28, .2), .9, val=.5)); luz("POINT", (gx - 5, gy - 6, z + 5), forca=5000, cor=(1, .45, .14), tam=.6); luz("POINT", (gx + 5, gy - 6, z + 5), forca=5000, cor=(1, .45, .14), tam=.6)
    def casa(x, y, w, d, h, g, z=None):
        z = float(alt(x, y)) if z is None else z; caixa(x, y, z - 2, w, d, h + 2, g, cal); c, s = math.cos(g), math.sin(g); q = lambda a, b, e: (x + a * c - b * s, y + a * s + b * c, z + e); w2, d2, t = w / 2 + .5, d / 2 + .5, d * .55
        malha("te", [q(-w2, -d2, h - .3), q(w2, -d2, h - .3), q(w2, d2, h - .3), q(-w2, d2, h - .3), q(-w2, 0, h + t), q(w2, 0, h + t)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], te, False)
        for _ in range(2):
            if r0.random() < .5: a = r0.uniform(-w * .35, w * .35); b = -d / 2 - .06; malha("j", [q(a - .38, b, h * .45), q(a + .38, b, h * .45), q(a + .38, b, h * .45 + 1.1), q(a - .38, b, h * .45 + 1.1)], [(0, 1, 2, 3)], jan, False)
    k = 0; usadas = []
    while k < 105:
        a, r = r0.uniform(0, 6.28), math.sqrt(r0.random()) * .86; x, y = X + ax * r * math.cos(a), Y + ay * r * math.sin(a)
        if any(math.hypot(x - u, (y - v) * 1.1) < 6.6 for u, v in usadas[-200:]) and r0.random() < .97: continue
        usadas.append((x, y)); casa(x, y, r0.uniform(6, 10), r0.uniform(5, 7), r0.uniform(4.5, 8.5) + 5 * (1 - r), r0.choice((0, 0, 1.57)) + r0.uniform(-.2, .2)); k += 1
    x, y = X + 9, Y + 6; z = float(alt(x, y)); caixa(x, y, z, 8.5, 8.5, 33, .05, pd); caixa(x + 13, y, z, 20, 12, 17, .05, cal); casa(x + 13, y, 20, 12, 17, .05, z)        # a igreja da colina
    for s in (-1, 1): caixa(x + s * 1.7, y - 4.3, z + 24, 1.7, .3, 4.6, .05, N("sineira").poe(cor=(.01, .01, .01), rug=1))
    malha("cor", [(x - 4.6, y - 4.6, z + 33), (x + 4.6, y - 4.6, z + 33), (x + 4.6, y + 4.6, z + 33), (x - 4.6, y + 4.6, z + 33), (x, y, z + 42)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], te, False)
    for dx, dy, t in ((-34, -8, 13), (-20, 10, 9), (31, -10, 15), (24, 12, 10), (-2, -22, 8)): z = float(alt(X + dx, Y + dy)); FOGOS.append((X + dx, Y + dy, z + 7, t)); luz("POINT", (X + dx, Y + dy - 3, z + 14), forca=26000 * t / 10, cor=(1, .36, .07), tam=2)


def ponte():
    import cripta as CR; pd = CR.m_granito("ponte", 1.5, .35); y = 157; x0 = float(rio(y)); L = 46
    p = Polygon([(-L / 2, -5), (-L / 2, 2.2)] + [(t, 2.2 + 3.4 * (1 - (2 * t / L) ** 2)) for t in np.linspace(-L / 2, L / 2, 20)] + [(L / 2, 2.2), (L / 2, -5)])
    for c, r in ((-13.5, 5), (0, 6), (13.5, 5)): p = p.difference(U([Point(c, -.6).buffer(r, 24), box(c - r, -9, c + r, -.6)]))
    import shapely; q = list(p.geoms) if hasattr(p, "geoms") else [p]
    for g in q:
        c = bpy.data.curves.new("pt", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = 2.6; s = c.splines.new("POLY"); pts = list(g.exterior.coords)[:-1]; s.points.add(len(pts) - 1); s.use_cyclic_u = True
        for a, b in zip(s.points, pts): a.co = (b[0], b[1], 0, 1)
        o = bpy.data.objects.new("pt", c); por(o, pd); o.matrix_world = Matrix.Translation((x0, y, -32.6)) @ Matrix.Rotation(-.34, 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")


def arraial():
    """O cerco: tendas pequenas e fogueiras no vale, do lado de cá do rio."""
    lona = N("lona").poe(cor=(.20, .16, .11), rug=.95)
    for i in range(46):
        y = r0.uniform(120, 205); x = r0.choice((-1, 1)) * r0.uniform(26, 78) + 4
        if abs(x - rio(y)) < 17 or math.hypot((x - VILA[0]) / 1.5, y - VILA[1]) < 55: continue
        z = float(alt(x, y)); g = r0.uniform(0, 3); c, s = math.cos(g), math.sin(g); q = lambda a, b, e: (x + a * c - b * s, y + a * s + b * c, z + e); malha("t", [q(-2.4, -1.7, 0), q(2.4, -1.7, 0), q(2.4, 1.7, 0), q(-2.4, 1.7, 0), q(-2.2, 0, 2.9), q(2.2, 0, 2.9)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)], lona, False)
        if i % 3 == 0: FOGOS.append((x + 4, y - 3, z, 1.7)); luz("POINT", (x + 4, y - 3, z + 1.6), forca=900, cor=(1, .42, .10), tam=.4)


ESTANDARTES = [("cavaleiro", -4.35, 9.1, 0, 4), ("aguas", -3.95, 11.3, .0, -2), ("clerigo", -3.35, 13.9, .0, 3), ("necromante", 3.25, 14.1, .0, -3), ("fogo", 3.95, 11.1, .0, 3), ("cacador", 4.30, 8.9, 0, -4)]
def estandartes():
    lt, fe = m_latao("ltc", .8), m_ferro("vc", 1.6, .5); pau = m_foto("pau", "dark_wood", 1.0, (.8, .6, .45), .9, val=.9, sat=.5)
    for i, (q, x, y, dz, inc) in enumerate(ESTANDARTES):
        antes = set(bpy.data.objects); PD.pendao(q, 640, i, lt, fe); z = float(alt(x, y)); tubo([(0, 2.45, -.10), (0, 0, -.12), (0, -4.4, -.14)], .055, pau, 12); torno([(0, .34), (.02, .26), (.075, .10), (.05, 0), (.07, -.04), (.05, -.10)], (0, 0, 0), lt, 16).matrix_world = Matrix.Translation((0, 2.45, -.10)) @ Matrix.Rotation(math.radians(-90), 4, "X")
        W = Matrix.Translation((x, y, z + 2.95 + dz)) @ Matrix.Rotation(math.radians(-x * 3.2), 4, "Z") @ Matrix.Rotation(math.radians(inc), 4, "Y") @ Matrix.Rotation(math.radians(90), 4, "X")
        for o in set(bpy.data.objects) - antes: o.matrix_world = W @ o.matrix_world
        s = 1 if x < 0 else -1; luz("POINT", (x + s * 1.30, y - .7, z + .55), forca=42, cor=(1, .46, .15), tam=.18); luz("AREA", (x * .35, y - 6.5, z + 6.0), (x, y, z + 3), 105, (1., .78, .56), 2.0); FOGOS.append((x + s * 1.30, y - .4, z + .28, .75))
        ba = torno([(.10, 0), (.24, .06), (.30, .26), (.27, .28), (.20, .10), (0, .06)], (x + s * 1.30, y - .4, z + .02), fe, 32); [tubo([(x + s * 1.30 + .2 * math.cos(a), y - .4 + .2 * math.sin(a), z + .12), (x + s * 1.30 + .32 * math.cos(a), y - .4 + .32 * math.sin(a), z - .15)], .022, fe, 8) for a in (0.4, 2.5, 4.6)]
    pe = m_foto("pedra", "dark_rock_02", .8, (.8, .75, .68), .6, val=1.0)
    for i in range(60): x = r0.uniform(-7, 7); y = r0.uniform(6, 16); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r0.uniform(.06, .30), location=(x, y, float(alt(x, y)))); o = bpy.context.object; o.scale = (1.2, 1, .6); rugoso(o, .15, .5); o.data.materials.append(pe)
    ev = N("capim").poe(cor=(.10, .085, .035), rug=1.); v, f = [], []
    for i in range(15000):
        y = 4.2 + 13 * rn.rand(); x = (rn.rand() * 2 - 1) * (y * .75 + 1)
        if lume.ruido(x * .9 + 20, y * .9 + 20, 3, 3) < .47: continue
        z = float(alt(x, y)); h = r0.uniform(.10, .34); a = r0.uniform(0, 3.1); e = r0.uniform(-.12, .12); w = .009; b = len(v); v += [(x - w * math.cos(a), y - w * math.sin(a), z - .03), (x + w * math.cos(a), y + w * math.sin(a), z - .03), (x + e, y + e * .5, z + h)]; f.append((b, b + 1, b + 2))
    malha("capim", v, f, ev, False)


def ceu():
    k = N("ceu"); s = k.t.nodes.new("ShaderNodeSeparateXYZ"); k.liga(k.co(), s.inputs[0]); h = k.conta("DIVIDE", s.outputs["Z"], 900.); mp = k.t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.0016, .0016, .0062); k.liga(k.co(), mp.inputs[0])
    def rd(e, o, sem):
        q = k.t.nodes.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = e; q.inputs["Detail"].default_value = o; q.inputs["Roughness"].default_value = .62; q.inputs["Distortion"].default_value = .6; k.t.links.new(mp.outputs[0], q.inputs["Vector"]); return q.outputs[0]
    n = rd(1.6, 10, 0); h2 = k.conta("ADD", h, k.conta("MULTIPLY", k.conta("SUBTRACT", n, .5), .12)); c = k.rampa(h2, (0., (1.0, .36, .085)), (.075, (.62, .20, .075)), (.20, (.17, .098, .095)), (.42, (.050, .056, .080)), (1., (.013, .018, .032)))
    nu = k.rampa(n, (.46, 0.), (.62, 1.)); c = k.mistura(k.conta("MULTIPLY", nu, .80), c, k.rampa(h, (0., (.42, .13, .05)), (.16, (.085, .048, .045)), (.6, (.013, .014, .020)))); k.poe(cor=(0, 0, 0), brilho=c, forca=1.35, espec=0.)
    malha("ceu", [(-2600, 1700, -200), (2600, 1700, -200), (2600, 1700, 1500), (-2600, 1700, 1500)], [(0, 1, 2, 3)], k.m, False)


if __name__ == "__main__":
    s = limpar(12, escala=1 if R_ else 2, transparente=False, camera=False); s.view_settings.look = "AgX - Medium High Contrast"; c = bpy.data.cameras.new("c"); c.sensor_width = 36; c.lens = 30; c.clip_end = 4000; o = bpy.data.objects.new("c", c); o.location = CAM; o.rotation_euler = (math.radians(90 - 1.2), 0, 0); s.collection.objects.link(o); s.camera = o
    terreno(); arvores(); vila(); ponte(); arraial(); estandartes(); ceu(); mundo(.62, cor=(.34, .36, .50)); q = luz("SUN", (0, 0, 0), forca=1.5, cor=(1., .46, .18)); q.rotation_euler = (math.radians(-80), 0, math.radians(152)); q.data.angle = .05
    from bpy_extras.object_utils import world_to_camera_view as w2c
    json_ = []; bpy.context.view_layer.update()
    for x, y, z, t in FOGOS: v = w2c(s, o, Vector((x, y, z))); json_.append([round(v.x * 1280, 1), round((1 - v.y) * 592, 1), round(t / y * 1280 / 1.2, 1), round(y, 1)])
    import json; json.dump(json_, open(RAIZ + "/capa_fogos.json", "w"))
    if LONGE:
        k = N("longe"); g = k.t.nodes.new("ShaderNodeCameraData"); k.poe(cor=(0, 0, 0), espec=0., brilho=k.rampa(k.conta("DIVIDE", g.outputs["View Distance"], 1600.), (0., (0, 0, 0)), (1., (1, 1, 1))), forca=1.); s.view_layers[0].material_override = k.m; s.cycles.samples = 8; s.view_settings.view_transform = "Raw"; s.render.image_settings.color_depth = "16"; mundo(0.); 
        for l in list(bpy.data.objects):
            if l.type == "LIGHT": l.hide_render = True
        render(RAIZ + "/capa_longe.png")
    else: render(RAIZ + "/capa" + ("_r" if R_ else "_cena") + ".png")
    print("OK capa")
