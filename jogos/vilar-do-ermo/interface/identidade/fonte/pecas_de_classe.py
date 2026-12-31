"""O que é de cada classe na luta, solto e transparente: remate da haste, coroa da suprema, a peça do meio e o globo do recurso.
python3 pecas_de_classe.py folha [classe ...] -> $NOVA_TMP/classe/<classe>_<peça>.png, em dobro; mesma luz do ferro."""
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A_, A_ + "/../../nova/fonte"]
from figuras import *
import emblemas as E, medidas as M
from shapely import affinity as AF
SAI = RAIZ + "/classe"; os.makedirs(SAI, exist_ok=True)
AM = int(os.environ.get("AMOSTRAS", 40))

_render = render
def render(arq):
    """PEQ=1: prova a metade do tamanho."""
    if os.environ.get("PEQ"): bpy.context.scene.render.resolution_percentage = 50
    _render(arq)


def luzes():
    mundo(0.5, "sepulchral_chapel_basement.hdr", gira=2.0)
    luz("AREA", (-9, 7, 9), (0, 0, 0), 9000, (1.0, 0.82, 0.60), 1.6); luz("AREA", (9, 5, 5), (0, 0, 0), 1100, (0.45, 0.65, 1.0), 2)


def folha(base, d, comp, curva, r0, mat, z=.1, ergue=.10, larga=1.0):
    """Lâmina forjada que nasce em `base` (px) na direção `d` (graus) e dobra `curva`."""
    a = math.radians(d); u = Vector((math.cos(a), math.sin(a), 0)); l = Vector((-u.y, u.x, 0)) * curva; b = P(*base, z)
    pts = bezier(b - u * .05, b + u * comp * .42 + Vector((0, 0, ergue)), b + u * comp * .85 + l * comp * .30 + Vector((0, 0, ergue)), b + u * comp * .98 + l * comp * .85 + Vector((0, 0, ergue * .3)), 18)
    return tubo(pts, [r0 * larga * (1 - i / 18) ** .75 * (.72 + .28 * math.sin(math.pi * min(1, i / 7))) + .003 for i in range(19)], mat, 14, achata=.75)


def forjado(g, z, alt, largo, mat, passo=1.1, quina=.75, nome="forjado"):
    """Forma em px -> peça batida: sobe da borda até um vinco no meio (a altura vem da distância à borda), sem o chanfro que estraga as pontas."""
    from scipy.spatial import Delaunay, cKDTree
    import shapely
    for p in (g.geoms if hasattr(g, "geoms") else [g]):
        if p.geom_type != "Polygon" or p.area < 1: continue
        an = [np.array([a.interpolate(d).coords[0] for d in np.arange(0, a.length, passo * .7)]) for a in [p.exterior, *p.interiors]]; b = np.vstack(an)
        x0, y0, x1, y1 = p.bounds; gx, gy = np.meshgrid(np.arange(x0, x1, passo), np.arange(y0, y1, passo)); gx[1::2] += passo / 2; d = np.column_stack([gx.ravel(), gy.ravel()])
        d = d[shapely.contains_xy(p.buffer(-passo * .45), d[:, 0], d[:, 1])]; q = np.vstack([b, d]); t = Delaunay(q).simplices; m = q[t].mean(1); t = t[shapely.contains_xy(p, m[:, 0], m[:, 1])]
        k = np.clip(np.concatenate([np.zeros(len(b)), cKDTree(b).query(d)[0] if len(d) else []]) / largo, 0, 1); h = alt * (.30 + .70 * (1 - (1 - k) ** 2) ** quina); h[:len(b)] = alt * .22
        v = [tuple(P(a, c, z + e)) for (a, c), e in zip(q, h)]; f = []
        for i in t: a, c, e = q[i]; f.append(tuple(i) if (c[0] - a[0]) * (e[1] - a[1]) - (c[1] - a[1]) * (e[0] - a[0]) < 0 else tuple(i[::-1]))
        n = len(v); ini = 0; v += [tuple(P(a, c, z - .02)) for a, c in b]
        for a in an:
            for i in range(len(a)): j = (i + 1) % len(a); f.append((ini + i, ini + j, n + ini + j, n + ini + i))
            ini += len(a)
        malha(nome, v, f, mat)


def esc(g, x, y, k, gira=0): return AF.translate(AF.rotate(AF.scale(g, k, k, origin=(0, 0)), gira, origin=(0, 0)), x, y)
def relevo(g, x, y, k, z, alt, ch, mat, gira=0): return chapa(esc(g, x, y, k, gira).simplify(.05), z, alt, ch, mat, 3)
def bate(g, x, y, k, z, alt, largo, mat, gira=0): return forjado(esc(g, x, y, k, gira), z, alt, largo * k, mat, passo=max(.45, 1.0 * min(k, 1.2)))


def lingua(p, alt, larg, s=1):
    """Uma labareda forjada: ventre cheio, ponta torcida."""
    q = E.traco([(0, 4), (-s * larg * .35, -alt * .28), (s * larg * .30, -alt * .62), (-s * larg * .10, -alt)], [larg * .20, larg * .60, larg * .30, .2], 12); return AF.translate(q, *p)


def espiga(k=1.0, n=3): return [E.folha((0, -2 - n * 9), 0, 27, 6.8)] + [E.folha((s * 1.5, -8 - j * 9 + 9), s * 32, 21, 6.4) for j in range(n) for s in (1, -1)]


def galho_cervo(s, k=1.0):
    g = [E.traco([(4, 6), (17, -10), (27, -34), (19, -66)], [5.4, 5, 3.8, .4], 14), E.traco([(10, -2), (13, -14), (8, -26)], [3.6, 3, .4]), E.traco([(24, -20), (38, -30), (43, -48)], [3.6, 2.8, .4]), E.traco([(26, -36), (14, -44), (7, -56)], [3.2, 2.4, .4])]
    return AF.scale(E.U(g), s * k, k, origin=(0, 0))


def remate(q, c, fe, lt):
    """O fim da haste, virado à esquerda. `c` = o botão onde encaixa. Desenha-se para cima e deita-se."""
    x, y = c; B = lambda g, mat, z=.06, alt=.17, largo=7, k=1: bate(AF.rotate(g, -90, origin=(0, 0)), x - 5, y, k, z, alt, largo, mat)
    if q == "necromante": folha((x - 8, y), 180, .44, 0, .10, fe, .16, 0); folha((x, y - 8), 110, .30, 1, .062, fe); folha((x, y + 8), 250, .30, -1, .062, fe)
    elif q == "cavaleiro": B(E.U([E.folha((0, 0), 0, 56, 12.5), box(-4, -8, 4, 8)]), fe, alt=.20, largo=9); B(E.traco([(-19, -13), (-12, -6), (0, -5), (12, -6), (19, -13)], [1.4, 3, 3.6, 3, 1.4]), lt, .12, .16, 4)
    elif q == "aguas":
        farpa = lambda a, b: Polygon([(a, b - 17), (a + 7, b + 1), (a + 2, b - 2), (a - 2, b - 2), (a - 7, b + 1)])
        B(E.U([E.traco([(-17, -28), (-17, -14), (-8, -5), (0, -4), (8, -5), (17, -14), (17, -28)], [2.6, 3.6, 4.2, 4.6, 4.2, 3.6, 2.6]), box(-3, -40, 3, 6), farpa(0, -38), farpa(17, -26), farpa(-17, -26)]), fe, alt=.17, largo=4.4)
    elif q == "fogo": B(lingua((0, 0), 58, 15), fe, .08, .20, 7); [B(AF.rotate(lingua((0, 0), 42, 11, s), s * 34, origin=(0, 8)), fe, .05, .16, 5.5) for s in (1, -1)]; B(lingua((0, 0), 30, 6), lt, .26, .07, 3)
    elif q == "clerigo": [B(h, lt, .07, .17, 4.6) for h in espiga()]; B(box(-2.6, -34, 2.6, 8), fe, .05, .12, 2.6)
    else: [B(AF.rotate(galho_cervo(s, .84), s * 6, origin=(0, 0)), fe, .07, .17, 4.6) for s in (1, -1)]; B(E.folha((0, 2), 0, 32, 6), lt, .10, .18, 5)


def coroa(q, c, fe, lt):
    """A coroa da suprema: à volta do aro, do lado de fora e nunca por baixo do polegar."""
    x, y = c; r = 52
    def em(g): a = math.radians(g); return (x + math.cos(a) * r, y - math.sin(a) * r)
    def B(g, forma, mat, z=.05, alt=.17, largo=6, k=1, dr=0): a = math.radians(g); bate(forma, x + math.cos(a) * (r + dr), y - math.sin(a) * (r + dr), k, z, alt, largo, mat, 90 - g)
    if q == "necromante":
        for g, l in ((90, .36), (138, .32), (42, .32), (186, .24), (-6, .24)): folha(em(g), g, l, 0 if g == 90 else (.8 if g > 90 else -.8), .082, lt if g == 90 else fe)
    elif q == "cavaleiro":
        for g, k in ((90, 1.0), (130, .82), (50, .82), (172, .66), (8, .66)): B(g, E.U([E.folha((0, -2), 0, 40, 10), box(-3.4, -8, 3.4, 5)]), lt if g == 90 else fe, .06, .20, 8, k); B(g, E.traco([(-14, -9), (-8, -3), (0, -2), (8, -3), (14, -9)], [1, 2.6, 3.2, 2.6, 1]), fe if g == 90 else lt, .11, .15, 3.4, k)
    elif q == "aguas":
        B(90, E.U([box(-2.8, -26, 2.8, 5), Polygon([(0, -42), (8, -23), (2.6, -27), (-2.6, -27), (-8, -23)])]), lt, .07, .17, 4)
        w = E.traco([(-30, 5), (-22, -14), (-4, -26), (13, -20), (15, -7), (5, -3), (2, -10)], [1.4, 6, 7.6, 6, 4.6, 3, 1.4], 14)
        for s in (1, -1):
            for g, k in ((54, 1.0), (17, .82), (-12, .62)): B(90 + s * (90 - g), AF.scale(w, s, 1, origin=(0, 0)), fe, k=k)
    elif q == "fogo":
        for g, l in ((90, 48), (117, 30), (63, 30), (142, 40), (38, 40), (167, 26), (13, 26), (188, 20), (-8, 20)): B(g, lingua((0, 0), l, l * .30 + 3, 1 if g >= 90 else -1), lt if g == 90 else fe, alt=.15, largo=9)
    elif q == "clerigo":
        for g, k in ((90, 1.0), (132, .84), (48, .84), (172, .68), (8, .68)): [B(g, h, lt if g == 90 else fe, .06, .17, 4.6, k) for h in espiga(n=2)]
    else:
        for s in (1, -1): B(90 - s * 24, galho_cervo(s, .95), fe, .07, .18, 5); B(90 - s * 74, E.folha((0, 3), s * 16, 24, 6), fe, .06, .15, 5); B(90 - s * 98, E.folha((0, 3), s * 16, 18, 5), fe, .06, .13, 5)
        B(90, E.U([box(-2.4, -16, 2.4, 5), Polygon([(0, -36), (8, -12), (2.4, -16), (-2.4, -16), (-8, -12)])]), lt, .08, .17, 4)


U = E.U
def m_luzida(nome, cor, f=1.6, base=.25):
    k = N(nome); return k.poe(cor=tuple(c * base for c in cor), rug=.35, brilho=cor, forca=f)


def ficha(q, c, k, fe, lt, acesa=True):
    """Uma conta da peça do meio: soldado, lume, espiga ou ferro. Apagada = lugar vago."""
    x, y = c; cor = E.linear(E.LUZ[q]); apag = N("apagado").poe(cor=(.035, .032, .03), rug=.6, metal=.6)
    if q == "cavaleiro":
        e = E.par(E.cheio("M0 -60 C14 -52 34 -50 54 -56 C60 -10 48 44 0 92 Z")); relevo(e, x, y - 4 * k * 10, k, 0, .10, .035, fe if acesa else apag)
        relevo(U([Polygon([(-7, -26), (7, -26), (5, 60), (0, 72), (-5, 60)]), box(-24, -26, 24, -17), box(-4, -44, 4, -24)]), x, y - 4 * k * 10, k, .09, .05, .018, m_luzida("l", cor, .7, .5) if acesa else apag)
    elif q == "fogo":
        torno([(0, 0), (.055, .0), (.085, .03), (.09, .07), (.07, .075)], P(x, y + 12, .02), fe, 32)
        if acesa: o = chama((0, 0, 0), .34, ((.75, .02, .05), (1, .10, .02), (1, .42, .06)), 2.0, sem=int(x)); o.matrix_world = Matrix.Translation(P(x, y + 13, .16)) @ Matrix.Rotation(math.radians(-90), 4, "X"); luz("POINT", P(x, y - 6, .4), forca=.35, cor=(1, .35, .1), tam=.05)
        else: pass
    elif q == "clerigo":
        for h in espiga(): bate(h, x, y + 12, .80, .02, .13, 5, lt if acesa else apag)
        bate(E.U([box(-2, -30, 2, 12)]), x, y + 12, .8, 0, .08, 2, lt if acesa else apag)
        if acesa: relevo(box(-7, 1, 7, 6), x, y + 12, .8, .08, .06, .02, m_luzida("l", cor, .7, .5))
    elif q == "cacador":
        bate(U([Polygon([(0, -20), (9, -1), (2.6, -5), (2.6, 4), (-2.6, 4), (-2.6, -5), (-9, -1)]), box(-1.8, 3, 1.8, 22)]), x, y, 1, .02, .15, 4, fe if acesa else apag)
        if acesa: relevo(box(-3.4, 5, 3.4, 9), x, y, 1, .08, .08, .02, m_luzida("l", cor, .6, .5))


def tambor(c, r, bate):
    """O tambor do capitão, de frente: pele, aro de ferro, cordas. Aceso no tempo de bater."""
    x, y = c; pele = m_foto("pele", "fabric_leather_02", .8, (.9, .74, .52), .9, .8, .6, .01, sat=.5, val=1.7); chapa(Point(x, y).buffer(r - 2, 48), .02, .08, .02, pele); fe = m_ferro("ar", 1.7, .3, 1, .22, 1.3)
    torno([((r - 3) / 100, .06), ((r - 2) / 100, .15), ((r + 1.5) / 100, .15), ((r + 2.5) / 100, .06), ((r + 2.5) / 100, 0)], P(x, y), fe, 96)
    for i in range(8): a = math.radians(i * 45 + 22); torno([(0, .05), (.016, .04), (.022, 0)], P(x + math.cos(a) * r, y + math.sin(a) * r, .14), m_latao(), 16)
    if bate: torno([((r + 4) / 100, .02), ((r + 5) / 100, .05), ((r + 6.2) / 100, .02)], P(x, y), m_luzida("b", E.linear(E.LUZ["cavaleiro"]), 1.3, .5), 96)


def globo(p, cor, nivel, sem, fe, lt, fundo):
    import bmesh
    c = P(*p, .12); r = M.RV / 100; k = N("liq%d" % sem); man = k.ruido(2.6, 7, .6, dist=1.6)
    k.poe(cor=k.mistura(k.rampa(man, (.35, 0.), (.68, 1.)), tuple(x * .10 for x in cor), cor), rug=.22, brilho=k.mistura(k.rampa(man, (.42, 0.), (.72, 1.)), (0, 0, 0), cor), forca=.28, verniz=1., verniz_rug=.05, nrm=k.relevo(man, .25, .06))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=72, v_segments=40, radius=r * .93); s = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, -r + 2 * r * nivel, 0), plane_no=(0, 1, .16), clear_outer=True)
    bmesh.ops.edgeloop_fill(bm, edges=[e for e in s["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]); m = bpy.data.meshes.new("l"); bm.to_mesh(m); bm.free(); m.shade_smooth(); por(bpy.data.objects.new("l", m), k.m).location = c
    torno([(.001, -r * .55), (r * .6, -r * .5), (r * .98, -.05)], c, fundo)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r, location=c); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(N("vidro").poe(cor=(1, 1, 1), rug=.02, trans=1., ior=1.18))
    a = r; torno([(a - .050, -.12), (a - .052, .07), (a - .035, .095), (a - .028, .145), (a - .012, .162), (a + .034, .162), (a + .05, .14), (a + .054, .096), (a + .07, .094), (a + .088, .07), (a + .09, .05)], P(*p), fe, 160, ruido=.006, sem=sem)
    for g in (0, 90, 180, 270): g = math.radians(g); torno([(0, .07), (.03, .06), (.045, .03), (.05, 0)], c + Vector((math.cos(g) * (r + .035), math.sin(g) * (r + .035), .14)), lt, 24)


def folha_toda(quais):
    from PIL import Image
    LN = 150; L, H_ = 900, LN * len(quais); limpar(AM, L, H_, 2); fe, lt = m_ferro("ferro_aro", 1.7, .35, 1., .22, 1.3), m_latao(); fu = N("fundo").poe(cor=(.012, .011, .011), rug=.8); cortes = {}
    ox, oy = 640 - L / 2, 296 - H_ / 2
    for i, q in enumerate(quais):
        y = oy + i * LN + LN / 2
        remate(q, (ox + 84, y), fe, lt); cortes[q + "_remate"] = (0, i * LN + 40, 100, 70)                 # o botão fica em (84, 35)
        coroa(q, (ox + 200, y + 26), fe, lt); cortes[q + "_coroa"] = (110, i * LN, 180, 150)              # o aro da suprema em (90, 101)
        if q not in ("necromante", "aguas"):
            for j in (0, 1): c = (ox + 330 + j * 60, y); ficha(q, c, .20 if q != "fogo" else .2, fe, lt, j == 0); cortes[f"{q}_conta{'_vaga' if j else ''}"] = (305 + j * 60, i * LN + 48, 50, 54)
        if q == "cavaleiro":
            for j in (0, 1): tambor((ox + 460 + j * 70, y), 20, j); cortes["tambor" + ("_bate" if j else "")] = (428 + j * 70, i * LN + 43, 64, 64)
        cor = dict(necromante=(.020, .10, .62), aguas=(.020, .10, .62), fogo=(.020, .10, .62)).get(q) or tuple(v * .75 for v in E.linear(E.LUZ[q])); globo((ox + 680, y), cor, .62, i + 3, fe, lt, fu); cortes[q + "_globo"] = (614, i * LN + 9, 132, 132)
    luzes(); 
    if os.environ.get("ESB"): bpy.context.scene.render.resolution_percentage //= 2
    render(SAI + "/folha.png"); im = Image.open(SAI + "/folha.png")
    if os.environ.get("ESB"): return
    for n, (x, y, w, h) in cortes.items(): im.crop([round(v * 2) for v in (x, y, x + w, y + h)]).save(f"{SAI}/{n}.png")


if __name__ == "__main__": folha_toda(sys.argv[1:] or E.CLASSES); print("OK pecas")
