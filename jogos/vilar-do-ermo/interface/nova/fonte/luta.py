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

arco = [M.no(a) for a in np.linspace(207, 60, 60)]
# haste: vem da esquerda, por baixo, e sobe para a volta
haste = suave([(352, 549), (446, 549), (610, 550), (776, 549), (890, 551), (950, 556), M.no(207)], 14)
def faixa(pts, larg):
    e, d = [], []
    for i, p in enumerate(pts):
        a, b = np.array(pts[max(i - 1, 0)]), np.array(pts[min(i + 1, len(pts) - 1)]); t = (b - a) / np.linalg.norm(b - a); n = np.array([-t[1], t[0]]); w = larg(i / (len(pts) - 1)) / 2
        e.append(np.array(p) + n * w); d.append(np.array(p) - n * w)
    return Polygon(e + d[::-1]).buffer(0)
corpo = faixa(haste, lambda t: 30 + 20 * math.sin(min(t * 2.2, 1) * math.pi / 2))
grosso = lambda t: 26 + 36 * min(1, t * 5) ** 0.7                     # a lâmina engrossa ao entrar na volta
volta = Polygon([M.no(a, M.R + grosso((207 - a) / 147)) for a in np.linspace(207, 60, 80)] + [M.no(a, M.R - 40) for a in np.linspace(60, 207, 60)]).buffer(0)
furos = [(M.ESQUIVA, M.RE), (M.H1, M.RH), (M.H2, M.RH), (M.H3, M.RH), (M.H4, M.RH), (M.POCAO, M.RP)]
globos = [(M.VIDA, M.RV), (M.MANA, M.RV)]
# a ponta sobe para a Suprema como a crista do báculo
crista = Polygon([(1262, 330), (1272, 262), (1258, 214), (1170, 214), (1164, 262), (1196, 296)]).buffer(8).buffer(-8)
chao = unary_union([corpo, volta, crista, Point(M.SUPREMA).buffer(M.RS + 7), Point(M.A).buffer(M.RA + 8)] + [Point(p).buffer(r + 6) for p, r in furos + globos])
# raios que prendem o Atacar à volta
for a in (179.7, 147.2, 114.7, 82.2):
    c, s = math.cos(math.radians(a)), -math.sin(math.radians(a)); n = np.array([-s, c]); o = np.array(M.A); d = np.array([c, s])
    chao = chao.union(Polygon([o + d * 78 + n * 15, o + d * 104 + n * 5.5, o + d * 146 + n * 14, o + d * 146 - n * 14, o + d * 104 - n * 5.5, o + d * 78 - n * 15]))
chao = chao.buffer(5).buffer(-9).buffer(4)
vaos = [Point(p).buffer(r - 1) for p, r in furos + globos] + [Point(M.SUPREMA).buffer(M.RS - 1), Point(M.A).buffer(M.RA - 1)]
# nicho do exército, aberto na haste
nicho = Polygon([(503, 533), (511, 526), (719, 526), (727, 533), (727, 561), (719, 568), (511, 568), (503, 561)])
haste_larga = Polygon([(480, 524), (505, 517), (725, 517), (742, 524), (742, 571), (725, 577), (505, 577), (480, 571)])
chao = chao.union(haste_larga).buffer(3).buffer(-3)
p0 = chao.difference(unary_union(vaos + [nicho]))
# remates vazados entre os aros, à maneira da pedra gótica
for a in (179.7, 147.2, 114.7):
    c = np.array(M.no(a, 216)); t = math.radians(a)
    for g in (90, 210, 330):
        q = c + 5.2 * np.array([math.cos(t + math.radians(g - 90)), -math.sin(t + math.radians(g - 90))]); p0 = p0.difference(Point(q).buffer(4.6))
p0 = max(p0.geoms, key=lambda g: g.area) if hasattr(p0, "geoms") else p0
p0 = p0.buffer(-0.6).buffer(0.6).simplify(0.25); print("furos", len(p0.interiors), p0.is_valid)
chapa(p0, 0.0, 0.20, 0.045, ferro, 4)
chapa(unary_union([Point(p).buffer(r) for p, r in furos] + [nicho.buffer(2), Point(M.A).buffer(M.RA), Point(M.SUPREMA).buffer(M.RS)]), -0.12, 0.05, 0.005, fundo)

# cordão batido: um fio gasto acompanha a beira de fora
fio = p0.buffer(-6.5).simplify(0.4)
for g in (fio.geoms if hasattr(fio, "geoms") else [fio]):
    L = g.exterior.length; n = int(L / 3)
    pts = [g.exterior.interpolate(i / n, True).coords[0] for i in range(n)]
    tubo([P(x, y, 0.205) for x, y in pts], [0.020 + 0.006 * math.sin(i * 1.05) for i in range(n)], ferro2, 8, True)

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
for a, c in ((179.7, 0.42), (147.2, 0.46), (114.7, 0.42)):
    for g, k, cc in ((-5.5, -1, 0.72), (0, 0, 1.0), (5.5, 1, 0.72)):
        p = M.no(a + g * 0.8, 234); d = (math.cos(math.radians(a + g * 2.6)), -math.sin(math.radians(a + g * 2.6)))
        espinho(p, d, k * 1.0 if k else -0.35, c * cc, 0.085 if k else 0.10, ferro2 if k else ferro)
for x, d, c in ((1160, (-0.9, -0.45), 1), (1172, (-0.55, -0.9), 1), (1262, (0.45, -1), -1)):
    espinho((x, 172 if x != 1160 else 214), d, c, 0.42, 0.085, ferro2)
espinho((1214, 146), (0, -1), 0, 0.42, 0.10, latao)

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
    for a in (38, 142, 218, 322):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = lambda rr, z, g=0: c + Vector((math.cos(math.radians(a + g)) * rr, math.sin(math.radians(a + g)) * rr, z))
        pts = bezier(q(r + 0.14, -0.05), q(r + 0.17, 0.30), q(r * 0.95, 0.44, 4), q(r * 0.70, r * 0.80, 7), 18)
        tubo(pts, [0.075 * (1 - i / 18) ** 0.6 + 0.010 for i in range(19)], ferro2, 12, achata=0.8)
        q0 = q(r + 0.12, 0.10); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.055, location=q0); bpy.context.object.data.materials.append(latao); bpy.ops.object.shade_smooth()
globo(M.VIDA, (0.50, 0.006, 0.005), 0.74, 1)
globo(M.MANA, (0.020, 0.10, 0.62), 0.58, 2)

# conto da haste: a ponta, à esquerda
torno([(0.0, 0.33), (0.10, 0.30), (0.15, 0.2), (0.13, 0.1), (0.13, 0.0)], P(372, 549, 0.05), ferro2)
espinho((362, 549), (-1, 0), 0, 0.50, 0.12, ferro2, 0.16, 0.0)
espinho((372, 540), (-0.35, -1), -1, 0.34, 0.07, ferro2); espinho((372, 558), (-0.35, 1), 1, 0.34, 0.07, ferro2)
# rebites
for x, y in ((494, 530), (494, 564), (735, 530), (735, 564), (838, 548)):
    torno([(0.0, 0.07), (0.03, 0.062), (0.045, 0.03), (0.05, 0.0)], P(x, y, 0.2), latao, 24)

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
        s = 0.345 / tam
        o.matrix_world = Matrix.Translation(P(x, y, 0.10)) @ Matrix.Rotation(math.radians(-90 + 6), 4, "X") @ Matrix.Rotation(math.radians([5, -8, 3, 9, -5, 2, 0][i]), 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation(-cen)
        if m.name == "x": pass
sys.stdout.flush()
render(RAIZ + ("/luta_r.png" if R_ else "/luta_peca.png"))
