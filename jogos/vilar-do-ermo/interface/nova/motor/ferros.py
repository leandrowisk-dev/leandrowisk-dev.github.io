"""As peças da luta, soltas, para o motor montar: aros, globos, haste, ponta, nicho, caveiras, barra do chefe, minimapa e livro.
python3 motor/ferros.py -> $NOVA_TMP/motor/<peça>.png, em dobro. A luz vem de longe: é igual em toda a folha."""
import sys, os; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A + "/../fonte")
from figuras import *
from pecas import ferros, aro
L, H_ = 820, 415; SAI = RAIZ + "/motor"; os.makedirs(SAI, exist_ok=True)
CORTES = {}
def q(x, y): return (640 - L / 2 + x, 296 - H_ / 2 + y)
def marca(nome, x, y, w, h): CORTES[nome] = (x - w / 2, y - h / 2, w, h); return q(x, y)


def rebite(p, z=.18, r=.04, m=None): torno([(0, r * 1.75), (r * .62, r * 1.5), (r * .9, r * .75), (r, 0)], P(*p, z), m or l, 24)
def espinho(base, dirr, curva, comp, r0, mat, z=0.1, ergue=0.16):
    d = Vector((dirr[0], -dirr[1], 0)).normalized(); lt = Vector((d.y, -d.x, 0)) * curva; b = P(*base, z)
    pts = bezier(b - d * 0.06, b + d * comp * 0.45 + Vector((0, 0, ergue)), b + d * comp * 0.85 + lt * comp * 0.25 + Vector((0, 0, ergue)), b + d * comp * 0.95 + lt * comp * 0.85 + Vector((0, 0, ergue * 0.3)), 16)
    return tubo(pts, [r0 * (1 - i / 16) ** 0.75 * (0.75 + 0.25 * math.sin(math.pi * min(1, i / 6))) + 0.004 for i in range(17)], mat, 12, achata=0.8)


s = limpar(int(os.environ.get("AMOSTRAS", 40)), L, H_, 2); f, f2, l, fu = ferros(); fu = N("breu").poe(cor=(.004, .004, .004), rug=1, espec=0); f2 = m_ferro("aro", 1.35, .45, 1.0, .30, 1.3)
# aros das ações: fundo escuro, o desenho da habilidade entra por cima dele e por baixo da sombra
def anel(nome, x, y, r, larg, mat, alto, sem, lado):
    p = marca(nome, x, y, lado, lado); chapa(Point(*p).buffer(r), -.12, .05, .005, fu); aro(p, r - 1, mat, alto, sem, larg); return p
p = anel("atacar", 80, 80, 57, .10, f2, .24, 9, 154)
torno([(.57 + .095, .18), (.57 + .11, .235), (.57 + .135, .24), (.57 + .15, .18)], P(*p), l, 128)
anel("redondo", 205, 50, 34, .075, f2, .17, 1, 90)
p = anel("suprema", 330, 80, 41, .095, l, .22, 12, 152)
for g, c in ((90, .30), (138, .27), (42, .27), (186, .20), (-6, .20)):
    d = (math.cos(math.radians(g)), -math.sin(math.radians(g))); r = 47; espinho((p[0] + d[0] * r, p[1] + d[1] * r), d, 0 if g == 90 else (.8 if g > 90 else -.8), c, .08, l if g == 90 else f2)
# o aro do globo: sem fundo, com quatro rebites; o copo vazio e o fundo vão à parte
p = marca("orbe_aro", 480, 70, 132, 132); aro(p, 49, f2, .10, 1, .085)
for a in (0, 90, 180, 270): g = math.radians(a); rebite((p[0] + math.cos(g) * 54, p[1] - math.sin(g) * 54), .16, .05)
# minimapa
p = marca("mapa_aro", 645, 86, 168, 168); aro(p, 59, f2, .17, 3, .085)
for a in (45, 135, 225, 315):
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); c = P(*p); w = lambda r, z: c + Vector((ca * r, sa * r, z))
    tubo([w(.61, .24), w(.70, .25), w(.80, .14)], [.055, .045, .006], f2, 12, achata=.7); torno([(0, .06), (.028, .05), (.038, .02), (.04, 0)], w(.635, .25), l, 24)
# haste (estica no meio) e elo (liga dois aros)
def barra(nome, x, y, w, h, folga=8):
    p = marca(nome, x, y, w + folga, h + folga); g = box(p[0] - w / 2, p[1] - h / 2, p[0] + w / 2, p[1] + h / 2); chapa(g, 0, .16, .045, f, 4)
    chapa(g.buffer(-4).difference(g.buffer(-5.6)), .13, .05, .012, f2, 3); return p
barra("haste", 130, 185, 230, 22); barra("elo", 330, 185, 90, 12, 6)
# a ponta da haste, à esquerda
p = marca("ponta_haste", 435, 190, 84, 64); q0 = (p[0] + 26, p[1])
torno([(0, .30), (.09, .27), (.13, .18), (.115, .1), (.115, 0)], P(q0[0], q0[1], .05), f2); chapa(box(q0[0], q0[1] - 11, q0[0] + 16, q0[1] + 11), 0, .16, .045, f, 4)
espinho((q0[0] - 8, q0[1]), (-1, 0), 0, .46, .10, f2, .16, 0); espinho((q0[0], q0[1] - 8), (-.35, -1), -1, .28, .06, f2); espinho((q0[0], q0[1] + 8), (-.35, 1), 1, .28, .06, f2)
# o nicho do exército: em três fatias
p = marca("nicho", 140, 250, 240, 56); w, h = 230, 46; g = box(p[0] - w / 2, p[1] - h / 2, p[0] + w / 2, p[1] + h / 2).buffer(-5, join_style=3).buffer(5, join_style=3); v = g.buffer(-8, join_style=2)
chapa(g.difference(v), 0, .18, .045, f, 4); chapa(v.buffer(3), -.13, .05, .004, fu)
pts = [P(*v.buffer(2).exterior.interpolate(i / 260, normalized=True).coords[0], .185) for i in range(260)]; tubo(pts, .018, f2, 8, True)
for sx in (-1, 1):
    for sy in (-1, 1): rebite((p[0] + sx * (w / 2 - 6), p[1] + sy * (h / 2 - 5.5)), .17, .034)
# barra do chefe: lança com janela, o sangue cheio e a marca de fase
def lanca(p, x0, x1):
    y = p[1]; X0, X1 = x0 + 12, x1 - 12
    corpo = Polygon([(x0 - 40, y), (x0 - 6, y - 14), (x0 + 24, y - 16.5), (x1 - 24, y - 16.5), (x1 + 6, y - 14), (x1 + 40, y), (x1 + 6, y + 14), (x1 - 24, y + 16.5), (x0 + 24, y + 16.5), (x0 - 6, y + 14)])
    vao = Polygon([(X0, y), (X0 + 12, y - 9), (X1 - 12, y - 9), (X1, y), (X1 - 12, y + 9), (X0 + 12, y + 9)])
    chapa(corpo.difference(vao), 0, .17, .045, f, 4); tubo([P(*vao.buffer(2.5).exterior.interpolate(i / 260, normalized=True).coords[0], .175) for i in range(260)], .022, f2, 10, True)
    for x in (x0 - 2, x1 + 2): rebite((x, y), .17, .055)
p = marca("chefe", 230, 310, 420, 44); lanca(p, p[0] - 162, p[0] + 162)
def sangue(nome, cor, em):
    k = N(nome); man = k.ruido(3.2, 7, .6, dist=1.5)
    return k.poe(cor=k.mistura(k.rampa(man, (.35, 0), (.68, 1)), tuple(c * .12 for c in cor), cor), rug=.6, espec=.1, brilho=k.mistura(k.rampa(man, (.42, 0), (.72, 1)), (0, 0, 0), em), forca=.12, verniz=0)
p = marca("chefe_vida", 230, 355, 300, 18); tubo([P(x, p[1], -.01) for x in np.linspace(p[0] - 160, p[0] + 160, 40)], .092, sangue("sg", (.40, .005, .004), (.6, .01, .008)), 24)
# globos cheios: o motor corta-os pelo nível
def globo(nome, x, y, cor, sem):
    p = marca(nome, x, y, 100, 100); k = N(nome); man = k.ruido(2.6, 7, .6, dist=1.6); c = P(*p, .12)
    k.poe(cor=k.mistura(k.rampa(man, (.35, 0), (.68, 1)), tuple(x * .10 for x in cor), cor), rug=.6, brilho=k.mistura(k.rampa(man, (.42, 0), (.72, 1)), (0, 0, 0), cor), forca=.28, espec=.1, nrm=k.relevo(man, .25, .06))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=.5, location=c); o = bpy.context.object; o.scale = (1, 1, .6); bpy.ops.object.shade_smooth(); o.data.materials.append(k.m)
globo("orbe_vida", 535, 235, (.50, .006, .005), 1); globo("orbe_mana", 645, 235, (.020, .10, .62), 2)
p = marca("orbe_vazio", 760, 235, 100, 100); torno([(.001, -.26), (.30, -.23), (.46, -.10), (.505, .02)], P(*p, .1), N("copo").poe(cor=(.020, .020, .023), rug=.35))
# círculo da conta (ferro) e o aviso (cera)
p = marca("conta", 775, 60, 40, 40); torno([(0, .05), (.12, .05), (.135, .085), (.165, .085), (.18, .04), (.18, 0)], P(*p), f2, 64)
p = marca("aviso", 775, 110, 40, 40); chapa(Point(*p).buffer(15.5).union(Point(p[0] + 6, p[1] + 5).buffer(12)), 0, .10, .045, m_cera("cera", (.16, .005, .006), (.27, .012, .012)), 6)
# o livro pendurado
p = marca("ic_livro", 520, 350, 84, 104); antes = set(bpy.data.objects); importar(PES + "venancio-cardo/props/livro.glb"); bpy.context.view_layer.update()
co = np.array([(o.matrix_world @ v.co)[:] for o in bpy.data.objects if o not in antes and o.type == "MESH" for v in o.data.vertices]); lo, hi = co.min(0), co.max(0)
g = Matrix.Translation(P(*p, .3)) @ Matrix.Rotation(math.radians(-78), 4, "X") @ Matrix.Rotation(math.radians(24), 4, "Z") @ Matrix.Scale(.95 / (hi[2] - lo[2]), 4) @ Matrix.Translation(-Vector((lo + hi) / 2))
for o in bpy.data.objects:
    if o not in antes and o.parent is None: o.matrix_world = g @ o.matrix_world
# caveira do lacaio
lo_, la = lacaio(); cr = centrar(parte(lo_, ["Head"]), 1.0); lo_.hide_render = la.hide_render = True
p = marca("cranio", 600, 335, 44, 48); ob = bpy.data.objects.new("cr", cr); s.collection.objects.link(ob); ob.matrix_world = Matrix.Translation(P(*p, .1)) @ Matrix.Rotation(math.radians(-84), 4, "X") @ Matrix.Rotation(math.radians(6), 4, "Z") @ Matrix.Scale(.42, 4)
# botão que não decide: a chapa e os seus estados mudam de luz no motor; e o losango vazado
p = marca("laje", 720, 370, 200, 68); c = box(p[0] - 94, p[1] - 27, p[0] + 94, p[1] + 27); g = c.difference(unary_union([Point(x, y).buffer(9) for x in (p[0] - 94, p[0] + 94) for y in (p[1] - 27, p[1] + 27)])).buffer(1.5).buffer(-1.5)
chapa(g, 0, .13, .04, f, 4); chapa(g.buffer(-4.5).difference(g.buffer(-7)), .10, .06, .012, f2, 3)
for x in (-84, 84): rebite((p[0] + x, p[1]), .13, .04)
mundo(.5, "sepulchral_chapel_basement.hdr", gira=2.0)
luz("AREA", (-36, 30, 38), (0, 0, 0), 8200 * 13, (1, .82, .60), 5); luz("AREA", (36, 22, 22), (0, 0, 0), 1100 * 13, (.45, .65, 1), 7)
render(SAI + "/ferros.png")
from PIL import Image
im = Image.open(SAI + "/ferros.png")
for n, (x, y, w, h) in CORTES.items(): im.crop((round(x * 2), round(y * 2), round((x + w) * 2), round((y + h) * 2))).save(f"{SAI}/{n}.png")
print("OK ferros")
