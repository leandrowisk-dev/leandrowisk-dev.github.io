"""Peças soltas: minimapa e barra do chefe (topo), livro, bolsa de couro, botão de cera, lanterna grande. python3 pecas.py [nome ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from figuras import *
import medidas as M
import luta_luz


def ferros():
    return m_ferro("ferro", 1.15, 0.55, 1.0, 0.45), m_ferro("ferro_aro", 1.7, 0.35, 1.0, 0.22, 1.3), m_latao(), N("fundo").poe(cor=(0.012, 0.011, 0.011), rug=0.8)


def aro(p, r, mat, alto=0.17, sem=0, larg=0.10):
    a = r / 100; e = larg / 0.075
    return torno([(a - 0.050, -0.12), (a - 0.052, alto - 0.03), (a - 0.035, alto - 0.005), (a - 0.028, alto + 0.045), (a - 0.012, alto + 0.062), (a + 0.030 * e, alto + 0.062), (a + 0.044 * e, alto + 0.040), (a + 0.048 * e, alto - 0.004),
           (a + 0.062 * e, alto - 0.006), (a + 0.078 * e, alto - 0.030), (a + 0.080 * e, 0.05)], P(*p), mat, 160, nome="aro", ruido=0.006, sem=sem)


def topo():
    limpar(28, 1280, 200, 2); luta_luz.luzes((0, 0, 0)); f, f2, l, fu = ferros()
    def Q(x, y): return (x, y + 196)          # a tela desta peça mostra y de 0 a 200
    aro(Q(*M.MINI), M.RM, f2, 0.17, 3, 0.085)
    for a in (45, 135, 225, 315):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); c = P(*Q(*M.MINI)); q = lambda r, z: c + Vector((ca * r, sa * r, z)); r = M.RM / 100
        tubo([q(r + 0.02, 0.24), q(r + 0.11, 0.25), q(r + 0.22, 0.14)], [0.055, 0.045, 0.006], f2, 12, achata=0.7)
        torno([(0, 0.06), (0.028, 0.05), (0.038, 0.02), (0.04, 0)], q(r + 0.045, 0.25), l, 24)
    # barra do chefe: uma lança de ferro com a janela do sangue
    x0, x1, y = 478, 802, 50; X0, X1 = x0 + 12, x1 - 12
    corpo = Polygon([(x0 - 40, y), (x0 - 6, y - 14), (x0 + 24, y - 16.5), (x1 - 24, y - 16.5), (x1 + 6, y - 14), (x1 + 40, y), (x1 + 6, y + 14), (x1 - 24, y + 16.5), (x0 + 24, y + 16.5), (x0 - 6, y + 14)])
    vao = Polygon([(X0, y), (X0 + 12, y - 9), (X1 - 12, y - 9), (X1, y), (X1 - 12, y + 9), (X0 + 12, y + 9)])
    T = lambda g: Polygon([Q(*p) for p in g.exterior.coords], [[Q(*p) for p in i.coords] for i in g.interiors])
    chapa(T(corpo.difference(vao)), 0, 0.17, 0.045, f, 4); chapa(T(vao.buffer(3)), -0.15, 0.05, 0.004, fu)
    pts = [P(*Q(*vao.buffer(2.5).exterior.interpolate(i / 260, normalized=True).coords[0]), 0.175) for i in range(260)]; tubo(pts, 0.022, f2, 10, True)
    nivel = X0 + (X1 - X0) * 0.62; k = N("sangue"); man = k.ruido(3.2, 7, 0.6, dist=1.5)
    k.poe(cor=k.mistura(k.rampa(man, (0.35, 0.0), (0.68, 1.0)), (0.05, 0.002, 0.002), (0.36, 0.005, 0.004)), rug=0.2, brilho=k.mistura(k.rampa(man, (0.42, 0.0), (0.72, 1.0)), (0, 0, 0), (0.6, 0.01, 0.008)), forca=0.12, verniz=1.0, verniz_rug=0.05)
    tubo([P(*Q(x, y), -0.01) for x in np.linspace(X0 + 3, nivel, 30)], [min(0.084, 0.02 + 0.007 * i * 1.8) for i in range(30)], k.m, 24)
    for s, x in ((-1, x0 - 2), (1, x1 + 2)): torno([(0, 0.07), (0.035, 0.06), (0.05, 0.03), (0.055, 0)], P(*Q(x, y), 0.17), l, 24)
    # marca dos 50%: ali ele chama gente
    xm = (X0 + X1) / 2; chapa(T(Polygon([(xm - 7, y - 18), (xm + 7, y - 18), (xm + 1.6, y - 8), (xm + 1.6, y + 8), (xm + 7, y + 18), (xm - 7, y + 18), (xm - 1.6, y + 8), (xm - 1.6, y - 8)])), 0.10, 0.12, 0.012, l)
    # o livro, pendurado no canto
    m = bpy.data.meshes; antes = set(bpy.data.objects)
    for o in importar(PES + "venancio-cardo/props/livro.glb"):
        if o.type == "MESH": bpy.context.view_layer.update(); q = o
    co = np.array([(o.matrix_world @ v.co)[:] for o in bpy.data.objects if o not in antes and o.type == "MESH" for v in o.data.vertices]); lo, hi = co.min(0), co.max(0); t = 0.84 / (hi[2] - lo[2])
    g = Matrix.Translation(P(*Q(*M.LIVRO), 0.3)) @ Matrix.Rotation(math.radians(-78), 4, "X") @ Matrix.Rotation(math.radians(24), 4, "Z") @ Matrix.Scale(t, 4) @ Matrix.Translation(-Vector((lo + hi) / 2))
    for o in bpy.data.objects:
        if o not in antes and o.parent is None: o.matrix_world = g @ o.matrix_world
    render(RAIZ + "/topo.png")


def costura(pts, mat, passo=9, r=0.012, z=0.0):
    """Ponto de sapateiro ao longo de uma linha em píxeis."""
    L = LineString(pts); n = int(L.length / passo)
    for i in range(n):
        a, b = L.interpolate(i * passo + 1.5), L.interpolate(i * passo + passo - 2.0); m = L.interpolate(i * passo + passo / 2)
        tubo([P(a.x, a.y, z - 0.012), P(a.x * .8 + m.x * .2, a.y * .8 + m.y * .2, z + 0.018), P(b.x * .8 + m.x * .2, b.y * .8 + m.y * .2, z + 0.018), P(b.x, b.y, z - 0.012)], r, mat, 6)


def bolsa():
    """Pele de couro com 5 x 4 bolsos cosidos; o resto corre com o dedo."""
    L, A = 392, 335; s = limpar(28, L, A, 2); f, f2, l, fu = ferros(); global_ = 0
    ox, oy = 640 - L / 2, 296 - A / 2
    couro = m_foto("couro", "fabric_leather_02", 0.33, (0.30, 0.21, 0.14), 1.0, 1.0, 0.7, 0.03, sat=0.60, val=0.60, sujo=0.9, fr_dist=0.16)
    couro2 = m_foto("couro2", "brown_leather", 0.5, (0.42, 0.30, 0.22), 1.0, 1.0, 0.7, 0.02, sat=0.7, val=0.75, sujo=0.95, fr_dist=0.22)
    # pele grande: beira irregular, com ondas
    r0 = random.Random(3); n = 72; pts = []
    base = box(ox + 14, oy + 18, ox + L - 14, oy + A - 14).buffer(-14).buffer(14)
    for i in range(n * 2):
        p = base.exterior.interpolate(i / (n * 2), normalized=True); pts.append((p.x + r0.uniform(-2.6, 2.6), p.y + r0.uniform(-2.6, 2.6)))
    pele = Polygon(pts).buffer(3).buffer(-3); PX, PY = ox + 23, oy + 32; T = 69.2
    cel = [[box(PX + c * T + 3.5, PY + r * T + 3.5, PX + (c + 1) * T - 3.5, PY + (r + 1) * T - 3.5).buffer(-9).buffer(9) for c in range(5)] for r in range(4)]
    alto = pele.difference(unary_union([b for q in cel for b in q])).simplify(0.7); print("bolsos", len(alto.interiors)); chapa(alto, 0, 0.13, 0.045, couro, 4); chapa(pele.buffer(-5), -0.16, 0.10, 0.02, couro2)
    # cada bolso é uma almofada: funda na beira
    for r in range(4):
        for c in range(5):
            g = cel[r][c]; cx, cy = g.centroid.x, g.centroid.y; m = 18; v, fa = [], []
            for i in range(m + 1):
                for j in range(m + 1):
                    u, w = i / m * 2 - 1, j / m * 2 - 1; z = -0.075 + 0.055 * (1 - u ** 4) * (1 - w ** 4) + 0.008 * math.sin(u * 3 + r) * math.cos(w * 2 + c)
                    v.append(P(cx + u * 33, cy + w * 33, z))
            for i in range(m):
                for j in range(m): a = i * (m + 1) + j; fa.append((a, a + m + 1, a + m + 2, a + 1))
            malha("bolso", v, fa, couro2)
    linha = N("linha").poe(cor=(0.42, 0.33, 0.20), rug=0.8)
    for i in range(1, 5):
        costura([(PX + i * T, PY + 2), (PX + i * T, PY + 4 * T - 2)], linha, 8.6, 0.010, 0.135)
        if i < 4: costura([(PX + 2, PY + i * T), (PX + 5 * T - 2, PY + i * T)], linha, 8.6, 0.010, 0.135)
    costura(list(base.buffer(-7).exterior.coords), linha, 11, 0.014, 0.135)
    for x, y in ((ox + 24, oy + 27), (ox + L - 24, oy + 27)):
        torno([(0.022, 0.0), (0.03, 0.05), (0.06, 0.065), (0.09, 0.045), (0.10, 0.0)], P(x, y, 0.13), l, 40)
        tubo(bezier(P(x, y, 0.05), P(x, y, 0.35), P(x, y - 16, 0.40), P(x, y - 30, 0.10), 16), [0.035] * 17, f2, 12)
    for x, y in ((ox + 22, oy + A - 24), (ox + L - 22, oy + A - 24)): torno([(0, 0.07), (0.04, 0.06), (0.06, 0.03), (0.065, 0)], P(x, y, 0.13), l, 24)
    mundo(0.25, "sepulchral_chapel_basement.hdr", gira=2.0); luz("AREA", (-9, 6, 6), (0, 0, 0), 2600, (1.0, 0.78, 0.54), 1.5); luz("AREA", (7, 4, 4), (0, 0, 0), 120, (0.45, 0.65, 1.0), 2)
    render(RAIZ + "/bolsa.png")


def botao():
    """Lacre comprido de cera: o botão de decidir. 372 x 104, e o apagado."""
    for nome, cor, claro in (("botao", (0.115, 0.004, 0.005), (0.21, 0.010, 0.010)), ("botao_fechado", (0.030, 0.028, 0.027), (0.07, 0.065, 0.06))):
        limpar(32, 372, 108, 2); r0 = random.Random(8); ce = m_cera("cera", cor, claro)
        def mancha(mx, my, f, n=46, sem=0):
            q = random.Random(sem); b = box(640 - mx, 296 - my, 640 + mx, 296 + my).buffer(-my * 0.7).buffer(my * 0.7); fs = [q.uniform(0, 6) for _ in range(5)]; pts = []
            for i in range(200):
                p = b.exterior.interpolate(i / 200, normalized=True); v = Vector((p.x - 640, (p.y - 296) * 2.5)).normalized(); t = i / 200 * 2 * math.pi; e = f * (math.sin(t * 5 + fs[0]) * 0.5 + math.sin(t * 11 + fs[1]) * 0.35 + math.sin(t * 19 + fs[2]) * 0.25); pts.append((p.x + v.x * e, p.y + v.y * e))
            return Polygon(pts).buffer(0)
        fora = mancha(168, 41, 5.5, sem=2); o = chapa(fora, 0, 0.17, 0.085, ce, 8)
        dentro = mancha(150, 28, 1.0, sem=5)
        # o rebaixo do sinete: borda dupla e cama funda
        chapa(fora.buffer(-5).difference(dentro), 0.13, 0.075, 0.036, ce, 6)
        chapa(dentro.buffer(-5).difference(dentro.buffer(-7.6)), 0.12, 0.066, 0.018, ce, 4)
        for x in (-1, 1):
            c = 640 + x * 133
            for a in (0, 90, 180, 270): chapa(Point(c + 5.5 * math.cos(math.radians(a)), 296 + 5.5 * math.sin(math.radians(a))).buffer(4.6), 0.13, 0.05, 0.02, ce, 4)
        for x, y, r in ((640 - 176, 296 + 34, 5.5), (640 + 172, 296 - 37, 4.2)): chapa(Point(x, y).buffer(r), 0, 0.08, 0.036, ce, 5)
        mundo(0.10, "sepulchral_chapel_basement.hdr", gira=2.0); luz("AREA", (-6, 6, 4), (0, 0, 0), 1100, (1.0, 0.80, 0.58), 1.4); luz("AREA", (5, 4, 3), (0, 0, 0), 120, (0.45, 0.65, 1.0), 1.5)
        render(f"{RAIZ}/{nome}.png")


def placa():
    """Chapa de ferro forjado: o botão que não decide. 200 x 64, em nove fatias."""
    limpar(32, 200, 68, 2); f, f2, l, fu = ferros(); c = box(646 - 100, 296 - 27, 634 + 100, 296 + 27); g = c.difference(unary_union([Point(x, y).buffer(9) for x in (546, 734) for y in (269, 323)])).buffer(1.5).buffer(-1.5)
    chapa(g, 0, .13, .04, f, 4); chapa(g.buffer(-4.5).difference(g.buffer(-7)), .10, .06, .012, f2, 3)
    for x in (556, 724): torno([(0, .06), (.028, .05), (.038, .02), (.04, 0)], P(x, 296, .13), l, 24)
    mundo(0.35, "sepulchral_chapel_basement.hdr", gira=2.0); luz("AREA", (-6, 6, 5), (0, 0, 0), 1500, (1.0, 0.82, 0.60), 1.3); luz("AREA", (5, 4, 3), (0, 0, 0), 160, (0.45, 0.65, 1.0), 1.5)
    render(RAIZ + "/placa.png")


def lanterna():
    """A arma comparada, grande, com a mesma luz da cripta."""
    limpar(36, 330, 200, 2, camera=False); s = bpy.context.scene; c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 3.3; o = bpy.data.objects.new("c", c); o.location = (0, -10, 0); o.rotation_euler = (math.radians(90), 0, 0); s.collection.objects.link(o); s.camera = o
    from icones import solto, poe_malha
    m = solto(V + "arma_t5.glb", 1.0, 1); co = np.array([v.co[:] for v in m.vertices]); larg = {q: np.ptp(co[(co[:, 1] * q) > 0.38][:, 0]) for q in (1, -1)}; q = max(larg, key=larg.get)
    for x in m.materials:
        for n in x.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED": n.inputs["Emission Strength"].default_value = 3.0
    E = 8.4; o = poe_malha(m, (0, 0, 0), (90 if q > 0 else -90, 0, 0), E); e = bpy.data.objects.new("e", None); s.collection.objects.link(e); o.parent = e; o.location = (0, 0, -E * 0.44); e.rotation_euler = (math.radians(-7), math.radians(64), math.radians(0)); e.location = (0.55, 0, 0.20)
    mundo(0.35, "sepulchral_chapel_basement.hdr", gira=2.0); luz("AREA", (-4, -4, 4), (0, 0, 0), 700, (1.0, 0.80, 0.58), 0.8); luz("AREA", (3, 2, 1.5), (0, 0, 0), 400, (0.45, 0.65, 1.0), 1.0); luz("POINT", (0.75, -0.8, 0.3), forca=12, cor=(0.12, 0.9, 0.6), tam=0.1)
    render(RAIZ + "/lanterna.png")


if __name__ == "__main__":
    for n in (sys.argv[1:] or ["topo", "bolsa", "botao", "lanterna"]): globals()[n](); print("OK", n, flush=True)
