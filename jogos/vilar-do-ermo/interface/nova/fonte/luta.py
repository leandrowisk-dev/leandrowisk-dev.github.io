"""O báculo: a peça única da luta. python3 luta.py [rascunho]"""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from base import *
import medidas as M
R_ = "rascunho" in sys.argv
esc = 1 if R_ else 2
cena = limpar(24 if R_ else 56, escala=esc)
mundo(0.5, "sepulchral_chapel_basement.hdr", gira=2.0)
luz("AREA", (-9, 7, 9), (2, -1, 0), 9000, (1.0, 0.82, 0.60), 1.6)     # uma luz só, quente, de cima à esquerda
luz("AREA", (9, 5, 5), (3, -1, 0), 1100, (0.45, 0.65, 1.0), 2)        # recorte frio
ferro = m_ferro("ferro", 1.15, 0.55, 1.0, 0.45)
ferro2 = m_ferro("ferro_aro", 1.7, 0.35, 1.0, 0.22, 1.3)
latao = m_latao(); osso = m_osso()
fundo = N("fundo").poe(cor=(0.012, 0.011, 0.011), rug=0.8)

arco = [M.no(a) for a in np.linspace(203, 58, 60)]
def faixa(pts, larg):
    e, d = [], []
    for i, p in enumerate(pts):
        a, b = np.array(pts[max(i - 1, 0)]), np.array(pts[min(i + 1, len(pts) - 1)]); t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]]); w = larg(i / (len(pts) - 1)) / 2
        e.append(np.array(p) + n * w); d.append(np.array(p) - n * w)
    return Polygon(e + d[::-1]).buffer(0)
# haste do báculo: da ponta, por baixo dos globos, até o Atacar. A volta nasce dela e leva as habilidades.
haste = suave([(400, 551), (490, 551), (640, 551), (790, 551), (900, 552), (1022, 553), (1100, 540)], 14)
corpo = faixa(haste, lambda t: 26 - 6 * t)
volta = faixa(arco, lambda t: 10)
subida = faixa(suave([M.no(60.4), (1238, 318), M.SUPREMA], 14), lambda t: 10)
furos = [(M.ESQUIVA, M.RE), (M.H1, M.RH), (M.H2, M.RH), (M.H3, M.RH), (M.H4, M.RH), (M.POCAO, M.RP)]
globos = [(M.VIDA, M.RV), (M.MANA, M.RV)]
chao = unary_union([corpo, volta, subida, Point(M.SUPREMA).buffer(M.RS + 6), Point(M.A).buffer(M.RA + 6)] + [Point(p).buffer(r + 4) for p, r in furos + globos]).buffer(4).buffer(-4)
vaos = [Point(p).buffer(r - 1) for p, r in furos + globos] + [Point(M.SUPREMA).buffer(M.RS - 1), Point(M.A).buffer(M.RA - 1)]
nicho = Polygon([(544, 536), (550, 531), (734, 531), (740, 536), (740, 561), (734, 566), (550, 566), (544, 561)])
haste_larga = Polygon([(526, 528), (548, 523), (736, 523), (756, 528), (756, 569), (736, 574), (548, 574), (526, 569)])
chao = chao.union(haste_larga).buffer(3).buffer(-3)
p0 = chao.difference(unary_union(vaos + [nicho])); p0 = max(p0.geoms, key=lambda g: g.area) if hasattr(p0, "geoms") else p0
p0 = p0.buffer(-0.6).buffer(0.6).simplify(0.25); print("furos", len(p0.interiors), p0.is_valid)
chapa(p0, 0.0, 0.18, 0.04, ferro, 4)
chapa(unary_union([Point(p).buffer(r) for p, r in furos] + [nicho.buffer(2), Point(M.A).buffer(M.RA), Point(M.SUPREMA).buffer(M.RS)]), -0.12, 0.05, 0.005, fundo)

# cordão batido: um fio gasto acompanha a beira de fora
fio = p0.buffer(-5).simplify(0.4)
for g in (fio.geoms if hasattr(fio, "geoms") else [fio]):
    L = g.exterior.length; n = int(L / 3)
    pts = [g.exterior.interpolate(i / n, True).coords[0] for i in range(n)]
    tubo([P(x, y, 0.205) for x, y in pts], [0.015 + 0.004 * math.sin(i * 1.05) for i in range(n)], ferro2, 8, True)

def aro(p, r, mat, alto=0.17, sem=0, larg=0.10):
    a = r / 100
    e = larg / 0.075
    torno([(a - 0.050, -0.12), (a - 0.052, alto - 0.03), (a - 0.035, alto - 0.005), (a - 0.028, alto + 0.045), (a - 0.012, alto + 0.062), (a + 0.030 * e, alto + 0.062), (a + 0.044 * e, alto + 0.040), (a + 0.048 * e, alto - 0.004),
           (a + 0.062 * e, alto - 0.006), (a + 0.078 * e, alto - 0.030), (a + 0.080 * e, 0.05)], P(*p), mat, 160, nome="aro", ruido=0.006, sem=sem)
for i, (p, r) in enumerate(furos): aro(p, r - 2, ferro2, sem=i, larg=0.075)
aro(M.A, M.RA - 2, ferro2, 0.24, 9, 0.11)
torno([(M.RA / 100 + 0.115, 0.18), (M.RA / 100 + 0.13, 0.235), (M.RA / 100 + 0.155, 0.24), (M.RA / 100 + 0.17, 0.18)], P(*M.A), latao, 128)
aro(M.SUPREMA, M.RS - 2, latao, 0.22, 12, 0.095)

# espinhos: folhas de ferro que seguem a volta, como nos báculos góticos
def espinho(base, dirr, curva, comp, r0, mat, z=0.1, ergue=0.16):
    d = Vector((dirr[0], -dirr[1], 0)).normalized(); l = Vector((d.y, -d.x, 0)) * curva; b = P(*base, z)
    pts = bezier(b - d * 0.06, b + d * comp * 0.45 + Vector((0, 0, ergue)), b + d * comp * 0.85 + l * comp * 0.25 + Vector((0, 0, ergue)), b + d * comp * 0.95 + l * comp * 0.85 + Vector((0, 0, ergue * 0.3)), 16)
    return tubo(pts, [r0 * (1 - i / 16) ** 0.75 * (0.75 + 0.25 * math.sin(math.pi * min(1, i / 6))) + 0.004 for i in range(17)], mat, 12, achata=0.8)
# garras só na suprema e na ponta da haste
for g, c in ((90, 0.36), (138, 0.32), (42, 0.32), (186, 0.24), (-6, 0.24)):
    d = (math.cos(math.radians(g)), -math.sin(math.radians(g))); r = M.RS + 5; espinho((M.SUPREMA[0] + d[0] * r, M.SUPREMA[1] + d[1] * r), d, 0 if g == 90 else (0.8 if g > 90 else -0.8), c, 0.085, latao if g == 90 else ferro2)

# globos: o copo de vidro preso por garras
vidro = N("vidro").poe(cor=(1, 1, 1), rug=0.02, trans=1.0, ior=1.18)
def globo(p, cor, nivel, sem):
    c = P(*p, 0.12); r = M.RV / 100
    esf = lambda rr, seg=64: None
    k = N("sangue%d" % sem); man = k.ruido(2.6, 7, 0.6, dist=1.6)
    k.poe(cor=k.mistura(k.rampa(man, (0.35, 0.0), (0.68, 1.0)), tuple(x * 0.10 for x in cor), cor), rug=0.22, brilho=k.mistura(k.rampa(man, (0.42, 0.0), (0.72, 1.0)), (0, 0, 0), cor), forca=0.28, verniz=1.0, verniz_rug=0.05,
          nrm=k.relevo(man, 0.25, 0.06))
    y0 = -r + 2 * r * nivel
    # líquido: esfera cortada na altura do nível
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=72, v_segments=40, radius=r * 0.93)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    s = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, y0, 0), plane_no=(0, 1, 0.16), clear_outer=True)
    bmesh.ops.edgeloop_fill(bm, edges=[e for e in s["geom_cut"] if isinstance(e, bmesh.types.BMEdge)])
    m = bpy.data.meshes.new("liq"); bm.to_mesh(m); bm.free(); m.shade_smooth(); o = por(bpy.data.objects.new("liq", m), k.m); o.location = c
    # fundo escuro atrás
    torno([(0.001, -r * 0.55), (r * 0.6, -r * 0.5), (r * 0.98, -0.05)], c, fundo)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r, location=c); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(vidro)
    aro(p, M.RV + 0, ferro2, 0.10, sem, 0.085)
    for a in (0, 90, 180, 270):          # quatro rebites, sem garras: o vidro fica à vista
        g = math.radians(a); torno([(0, 0.07), (0.03, 0.06), (0.045, 0.03), (0.05, 0)], c + Vector((math.cos(g) * (r + 0.035), math.sin(g) * (r + 0.035), 0.14)), latao, 24)
globo(M.VIDA, (0.50, 0.006, 0.005), 0.72, 1)
globo(M.MANA, (0.020, 0.10, 0.62), 0.36, 2)

# conto da haste: a ponta, à esquerda
torno([(0.0, 0.30), (0.09, 0.27), (0.13, 0.18), (0.115, 0.1), (0.115, 0.0)], P(414, 551, 0.05), ferro2)
espinho((406, 551), (-1, 0), 0, 0.42, 0.10, ferro2, 0.16, 0.0)
espinho((414, 543), (-0.35, -1), -1, 0.28, 0.06, ferro2); espinho((414, 559), (-0.35, 1), 1, 0.28, 0.06, ferro2)
for x, y in ((535, 534), (535, 563), (749, 534), (749, 563), (846, 551)): torno([(0.0, 0.07), (0.025, 0.06), (0.036, 0.03), (0.04, 0.0)], P(x, y, 0.18), latao, 24)

# o exército: as caveirinhas do nicho
for o in importar("/home/user/leandrowisk-dev.github.io/personagens/lacaio-do-ermo/lacaio-do-ermo.glb"):
    if o.type == "ARMATURE": arm = o
crs = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == arm or (o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers))]
bpy.context.view_layer.update()
def cranio():
    vs, fs, uv, mat = [], [], [], None
    for o in crs:
        g = {x.index for x in o.vertex_groups if "Head" in x.name or "jaw" in x.name.lower()}
        sel = {v.index for v in o.data.vertices if sum(q.weight for q in v.groups if q.group in g) > 0.6}
        fcs = [f for f in o.data.polygons if all(i in sel for i in f.vertices)]
        print("cranio", o.name, len(fcs), [m.name for m in o.data.materials])
        if not fcs: continue
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.index not in {q.index for q in fcs}], context="FACES")
        m = bpy.data.meshes.new("cranio"); b.to_mesh(m); b.free(); m.transform(o.matrix_world)
        for x in o.data.materials: m.materials.append(x)
        fs.append(m)
    return fs
ms = cranio()
for o in list(bpy.data.objects):
    if o in crs or o == arm: o.hide_render = True
co = np.array([v.co[:] for m in ms for v in m.vertices]); lo, hi = co.min(0), co.max(0); print("caixa", lo, hi)
cen = Vector((lo + hi) / 2); tam = hi[2] - lo[2]
vivos = 6
for i, (x, y) in enumerate(M.CORPOS):
    if i >= vivos: continue
    for m in ms:
        o = bpy.data.objects.new("cr", m); bpy.context.scene.collection.objects.link(o)
        s = 0.31 / tam
        o.matrix_world = Matrix.Translation(P(x, y, 0.10)) @ Matrix.Rotation(math.radians(-90 + 6), 4, "X") @ Matrix.Rotation(math.radians([5, -8, 3, 9, -5, 2, 0][i]), 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation(-cen)
        if m.name == "x": pass
sys.stdout.flush()
render(RAIZ + ("/luta_r.png" if R_ else "/luta_peca.png"))
