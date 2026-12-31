"""A cripta de São Romão: o lugar da tela do herói. python3 cripta.py [rascunho] [vazia]"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from figuras import *
R_ = "rascunho" in sys.argv; VAZIA = "vazia" in sys.argv      # vazia: o fundo do jogo, com 720 de altura e sem o Venâncio
CX = 632                                   # eixo do Venâncio
NICHOS = [(446, y) for y in (166, 272, 378)] + [(818, y) for y in (166, 272, 378)]; LN = 41


def m_granito(nome="granito", tom=1.0, esc=1.0):
    k = N(nome); fr = k.fresta(0.30); ar = k.aresta(0.03)
    man = k.ruido(0.9 * esc, 8, 0.65); grao = k.ruido(34 * esc, 3, 0.8); g2 = k.ruido(13 * esc, 6, 0.75)
    bl = k.n("ObjectInfo").outputs["Random"]
    c = k.mistura(k.rampa(man, (0.33, 0.0), (0.66, 1.0)), (0.115 * tom, 0.105 * tom, 0.094 * tom), (0.245 * tom, 0.225 * tom, 0.195 * tom))
    c = k.mistura(k.conta("MULTIPLY", bl, 0.55), c, (0.10 * tom, 0.092 * tom, 0.085 * tom))
    c = k.mistura(k.rampa(grao, (0.50, 0.0), (0.62, 0.55)), c, (0.045, 0.042, 0.04)); c = k.mistura(k.rampa(g2, (0.58, 0.0), (0.72, 0.4)), c, (0.36 * tom, 0.33 * tom, 0.28 * tom))
    c = k.mistura(k.conta("MULTIPLY", ar, 0.25), c, (0.42 * tom, 0.38 * tom, 0.32 * tom))
    c = k.mistura(k.rampa(fr, (0.1, 0.96), (0.85, 0.0)), c, (0.006, 0.006, 0.006))
    n1 = k.relevo(k.ruido(3.2 * esc, 9, 0.7), 0.9, 0.09); n2 = k.relevo(g2, 0.55, 0.035, n1); n3 = k.relevo(grao, 0.35, 0.012, n2)
    return k.poe(cor=c, rug=k.rampa(man, (0.3, 0.62), (0.7, 0.85)), nrm=n3, espec=0.35)


def torto(g, r0, f=2.6):
    """Aresta de pedra talhada à mão: nada é bem reto, e os cantos estão comidos."""
    g = g.simplify(0.8).segmentize(26); q = Polygon([(x + r0.uniform(-f, f) * 0.5, y + r0.uniform(-f, f) * 0.5) for x, y in g.exterior.coords[:-1]]).buffer(0)
    q = q.buffer(-4, 6).buffer(4, 6).buffer(1.2, 4).buffer(-1.2, 4).simplify(0.25)
    return q if not q.is_empty else g


def parede(vao, x0, x1, y0, y1, mat, r0, junta=3.0, alt=(52, 84)):
    y = y1
    while y > y0:
        h = r0.uniform(*alt); x = x0 - r0.uniform(0, 80)
        while x < x1:
            w = r0.uniform(84, 205); b = box(x, y - h, x + w, y).buffer(-junta / 2).difference(vao)
            for g in (b.geoms if hasattr(b, "geoms") else [b]):
                if g.area < 260 or g.is_empty: continue
                g = max((q for q in [torto(g.simplify(0.5), r0)] if not q.is_empty), key=lambda q: q.area)
                if hasattr(g, "geoms"): g = max(g.geoms, key=lambda q: q.area)
                chapa(g, -0.6 + r0.uniform(-0.06, 0.05), 0.6, 0.055, mat, 3)
            x += w
        y -= h


def cena():
    s = limpar(20 if R_ else 26, altura=720 if VAZIA else H, escala=1 if R_ else 2, transparente=False, camera=False)
    s.view_settings.look = "AgX - Medium High Contrast"
    c = bpy.data.cameras.new("c"); D, cy = 26.0, 2.6; c.sensor_width = 36; c.lens = 36 * D / 12.8; c.shift_y = -cy / 12.8
    o = bpy.data.objects.new("c", c); o.location = (0, cy, D); s.collection.objects.link(o); s.camera = o
    r0 = random.Random(11); g = m_granito(); g2 = m_granito("cantaria", 1.35, 1.2)
    CHAO = 474
    # arco: aduelas à volta do vão central
    R0, R1, yc = 128, 172, 206
    vao = unary_union([Point(CX, yc).buffer(R0, 48), box(CX - R0, yc, CX + R0, CHAO + 5)])
    fora = unary_union([Point(CX, yc).buffer(R1 + 1, 48), box(CX - R1, yc, CX + R1, CHAO + 5)])
    nic = unary_union([box(x - LN - 11, y - LN - 11, x + LN + 11, y + LN + 13) for x, y in NICHOS])
    parede(unary_union([fora, nic]), -40, 1330, -120 if VAZIA else -30, CHAO, g, r0)
    n = 13
    for i in range(n):
        a0, a1 = math.pi * i / n + 0.008, math.pi * (i + 1) / n - 0.008; ex = 10 if i == n // 2 else r0.uniform(0, 3)
        p = [(CX + (R1 + ex) * math.cos(a), yc - (R1 + ex) * math.sin(a)) for a in np.linspace(a0, a1, 7)] + [(CX + R0 * math.cos(a), yc - R0 * math.sin(a)) for a in np.linspace(a1, a0, 7)]
        chapa(Polygon(p).buffer(-0.8), -0.75, 0.86 + (0.10 if i == n // 2 else r0.uniform(0, 0.03)), 0.06, g2, 3)
    for s_ in (-1, 1):
        y = yc
        while y < CHAO:
            h = min(r0.uniform(44, 66), CHAO - y + 1); a, b = sorted((CX + s_ * R0, CX + s_ * (R1 + r0.uniform(-6, 6)))); chapa(torto(box(a, y, b, y + h).buffer(-1.4), r0), -0.75, 0.86 + r0.uniform(0, 0.03), 0.055, g2, 3); y += h
    # fundo do vão: parede curva, mais escura, com três prateleiras de crânios
    parede(Point(0, 0).buffer(1), CX - 190, CX + 190, 20, CHAO + 10, m_granito("fundo", 0.75), r0, alt=(34, 50))
    for o_ in bpy.data.objects:
        if o_.type == "CURVE" and o_.data.materials[0].name == "fundo": o_.location.z -= 1.55
    for x, y, w, h in ((CX - R0 - 6, yc, 12, CHAO - yc), (CX + R0 - 6, yc, 12, CHAO - yc)): chapa(box(x, y, x + w, y + h), -1.9, 1.3, 0.02, g)
    # nichos do columbário: quatro pedras lavradas e um vão fundo
    for x, y in NICHOS:
        a = LN; q = [box(x - a - 10, y - a - 10, x + a + 10, y - a), box(x - a - 13, y + a, x + a + 13, y + a + 13), box(x - a - 10, y - a, x - a, y + a), box(x + a, y - a, x + a + 10, y + a)]
        for i, b in enumerate(q): chapa(torto(b.buffer(-0.7), r0, 1.2), -0.55, 0.62 + (0.12 if i == 1 else 0), 0.035, g2, 3)
        chapa(box(x - a - 8, y - a - 8, x + a + 8, y + a + 8), -0.80, 0.06, 0.01, m_granito("vao%d" % x, 0.42))
    # lajes do chão
    rot = Matrix.Rotation(math.radians(-90), 4, "X"); yb = (296 - CHAO) / 100; z = -1.6
    while z < (13 if VAZIA else 9):
        h = r0.uniform(1.0, 1.5); x = -7 - r0.uniform(0, 1)
        while x < 7:
            w = r0.uniform(1.1, 2.2); b = torto(box(640 + x * 100, 296 + z * 100, 640 + (x + w) * 100, 296 + (z + h) * 100).buffer(-2.0), r0, 3); q = chapa(b, 0, 0.3, 0.05, g2, 3); q.matrix_world = Matrix.Translation((0, yb - 0.15 + r0.uniform(-0.02, 0.02), 0)) @ rot; x += w
        z += h
    return s, yb


def ossario(yb, r0):
    o, a = lacaio(); m = centrar(parte(o, ["Head"]), 1.0); o.hide_render = a.hide_render = True
    m.materials.clear(); m.materials.append(m_osso("osso_velho", 0.55, 1.2)); pr = m_granito("prat", 1.0)
    for y in (300, 372, 444):
        chapa(box(CX - 126, y, CX + 126, y + 9), -1.62, 0.55, 0.03, pr)
        x = CX - 116
        while x < CX + 118:
            q = bpy.data.objects.new("cr", m); bpy.context.scene.collection.objects.link(q); t = r0.uniform(0.36, 0.43)
            q.matrix_world = Matrix.Translation(P(x, y - t * 50 + 1, -1.30 + r0.uniform(-0.06, 0.06))) @ Matrix.Rotation(math.radians(-90), 4, "X") @ Matrix.Rotation(math.radians(r0.uniform(-38, 38)), 4, "Z") @ Matrix.Rotation(math.radians(r0.uniform(-9, 9)), 4, "Y") @ Matrix.Scale(t, 4); x += r0.uniform(29, 37)


if __name__ == "__main__":
    s, yb = cena(); r0 = random.Random(5); ossario(yb, r0)
    mc = m_cera_clara(luzd=0.9); giro = Matrix.Rotation(math.radians(-90), 4, "X")
    def velas(lista):
        for x, z, r, h, w in lista:
            antes = set(bpy.data.objects); vela((0, 0, 0), r, h, mc, int(x * 7 + z * 13), luzw=0, alt_chama=r * 3.4); novos = [o for o in bpy.data.objects if o not in antes]
            for o in novos: o.matrix_world = Matrix.Translation((x, yb, z)) @ giro @ o.matrix_basis
            if w: luz("POINT", (x, yb + h + r * 2.6, z), forca=w, cor=(1.0, 0.50, 0.19), tam=0.10)
    velas([(-1.86, 1.35, 0.10, 0.44, 24), (-1.58, 1.75, 0.085, 0.27, 14), (-2.12, 1.70, 0.09, 0.22, 0), (-1.84, 2.15, 0.07, 0.13, 7), (1.90, 1.25, 0.085, 0.32, 14), (2.12, 1.65, 0.075, 0.17, 0)])
    mundo(0.05, cor=(0.35, 0.45, 0.6))
    luz("AREA", (-7.5, 6.5, 8.5), (-0.1, -0.2, 1.5), 620, (1.0, 0.70, 0.42), 1.3)              # a luz da tela: tocha alta, à esquerda
    luz("AREA", (5.0, 5.0, 1.0), (0.2, -0.3, 2.4), 210, (0.42, 0.62, 1.0), 1.2)                  # recorte frio
    luz("AREA", (0, 1.4, -0.9), (0, -1.0, -1.5), 26, (0.10, 0.85, 0.55), 1.6)                      # o lume dele, no fundo do vão
    for x, y in NICHOS: luz("AREA", P(x - 10, y - 26, 0.25), P(x + 4, y + 10, -0.75), 2.6, (1.0, 0.72, 0.44), 0.35)       # as peças têm luz própria
    if not VAZIA:
        raiz, ms = venancio(["arma_t5", "cabeca_manto_t1", "peito_manto_t1", "bracos_t5", "pernas_manto_t1", "pes_t1"], "idle-loop", 60, brilho=2.2)
        E = 2.12; raiz.matrix_world = Matrix.Translation(((CX - 640) / 100 + 0.10, yb, 3.1)) @ giro @ Matrix.Rotation(math.radians(float(os.environ.get("G", 12))), 4, "Z") @ Matrix.Scale(E, 4)
        bpy.context.view_layer.update()
        luz("POINT", (-1.05, 2.0, 3.5), forca=13, cor=(0.12, 0.9, 0.6), tam=0.15)
        f = luz("SPOT", (-4.6, 3.8, 9.0), (0.05, 0.0, 3.1), 2100, (1.0, 0.80, 0.56), 0.5); f.data.spot_size = math.radians(30); f.data.spot_blend = 0.8
        luz("AREA", (3.4, 2.6, 1.0), (0.2, 0.2, 3.1), 330, (0.42, 0.62, 1.0), 0.9)
    render(RAIZ + ("/cripta_r.png" if R_ else "/cripta_vazia.png" if VAZIA else "/cripta.png"))
