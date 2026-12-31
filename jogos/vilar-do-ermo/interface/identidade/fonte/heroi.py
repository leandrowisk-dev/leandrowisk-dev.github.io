"""A tela do herói. O muro, o arco e as prateleiras são de todos; o que está dentro do arco é da classe (aqui: a tenda do Cavaleiro).
python3 heroi.py [rascunho] -> $NOVA_TMP/heroi.png; python3 heroi.py itens -> $NOVA_TMP/itens/*.png"""
from pecas_de_classe import *
import json, cripta as CR
R_ = "rascunho" in sys.argv; CAV = os.environ.get("EST", RAIZ + "/est") + "/cavaleiro-da-morte/"; PRAT = [(446, y) for y in (166, 272, 378)] + [(818, y) for y in (166, 272, 378)]
VIO = E.linear(E.LUZ["cavaleiro"]); C = Matrix.Rotation(math.radians(90), 4, "X")


def acende(f):
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED" and n.inputs["Emission Color"].is_linked: n.inputs["Emission Strength"].default_value = f


def cavaleiro(acao, quadro, mao, braco=None):
    ob = importar(CAV + "cavaleiro-da-morte.glb"); a = next(o for o in ob if o.type == "ARMATURE"); raiz = bpy.data.objects.new("cav", None); bpy.context.scene.collection.objects.link(raiz)
    posar(a, acao, quadro); bpy.context.view_layer.update(); arm = json.load(open(CAV + "armas.json"))
    for peca, nome in ((mao, None), (braco, None)):
        if not peca: continue
        d = arm[peca] if peca in arm else arm["armas"][peca]; d = d.get("encaixe", d); b = a.pose.bones["mixamorig:" + d["osso"].split(":")[-1].replace("mixamorig_", "")]; x, y, z, w = d["rotacao"]
        T = C @ Matrix.Translation(d["posicao"]) @ Quaternion((w, x, y, z)).to_matrix().to_4x4() @ C.inverted(); M_ = a.matrix_world @ b.matrix @ T
        for o in importar(CAV + f"arma_{peca}.glb"):
            if o.parent is None: o.matrix_world = M_ @ o.matrix_world; o.parent = raiz
    for o in ob:
        if o.parent is None: o.parent = raiz
    return raiz


from mathutils import Quaternion
def prateleira(x, y, mad, fe, couro):
    a = 41
    for b in (box(x - a - 9, y - a - 9, x + a + 9, y - a), box(x - a - 13, y + a, x + a + 13, y + a + 12), box(x - a - 9, y - a, x - a, y + a), box(x + a, y - a, x + a + 9, y + a)): chapa(b.buffer(-.5), .02, .46 if b.bounds[1] < y else .56, .035, mad, 3)
    chapa(box(x - a, y - a, x + a, y + a), .0, .06, .01, couro)
    for s in (-1, 1):
        for t in (-1, 1): X, Y = x + s * (a + 4.5), y + t * (a + 4.5) + (1.5 if t > 0 else 0); g = E.U([box(min(X, X - s * 22) - 3, Y - 3, max(X, X - s * 22) + 3, Y + 3), box(X - 3, min(Y, Y - t * 22) - 3, X + 3, max(Y, Y - t * 22) + 3)]); chapa(g, .44 if t < 0 else .54, .05, .012, fe, 2); torno([(0, .05), (.026, .04), (.034, 0)], P(X, Y, .48 if t < 0 else .58), fe, 14)


def tenda(yb):
    """Pano de tenda ao fundo, lanças em pé, a bandeira do rei e escudos encostados."""
    cx = CR.CX; pano = m_foto("lona", "velour_velvet", .9, (.13, .085, .36), 1., .95, 1.2, .02, sat=0, val=2.6, sujo=.5); v, f = [], []; nx, ny = 120, 40
    for j in range(ny + 1):
        for i in range(nx + 1): u, t = i / nx, j / ny; x = cx - 185 + 370 * u; v.append(tuple(P(x, 20 + 470 * t, -1.35 + .10 * math.sin(u * 46 + 1.3 * math.sin(t * 2)) * (.4 + t) + .06 * math.sin(u * 17 + 2))))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + nx + 1, a + nx + 2, a + 1))
    malha("lona", v, f, pano); giro = Matrix.Rotation(math.radians(-90), 4, "X")
    def poe(arq, x, z, alt, inc=0, gira=0, y=None):
        from icones_de_classe import arma
        m = arma(CAV + arq, alt); o = bpy.data.objects.new("p", m); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation(((x - 640) / 100, (yb + alt / 2 - .02) if y is None else y, z)) @ Matrix.Rotation(math.radians(inc), 4, "Z") @ giro @ Matrix.Rotation(math.radians(gira), 4, "Z"); return o
    for x, z, i in ((524, -.85, 2.5), (548, -.95, .6), (718, -.95, -1.2), (742, -.85, -3)): poe("arma_lanca.glb", x, z, 3.55, i, 30)
    poe("arma_escudo.glb", 733, -.45, 1.15, -5); poe("arma_escudo.glb", 527, -.45, 1.15, 6)
    luz("AREA", P(cx, 170, -.55), P(cx, 330, -1.4), 60, VIO, 1.6)


def tela():
    CR.NICHOS = []; s, yb = CR.cena(); mad = m_foto("carv", "dark_wood", .5, (1, .80, .60), .85, .95, 1.4, .04, sat=.38, val=1.15, sujo=.85); fe = m_ferro("cinta", 1.8, .5); cou = m_foto("forro", "brown_leather", .8, (.34, .24, .18), .9, .9, .7, .02, sat=.6, val=1.0)
    for o in bpy.data.objects:
        if o.type == "CURVE" and o.data.materials and o.data.materials[0].name.startswith("fundo"): o.hide_render = True
    for x, y in PRAT: prateleira(x, y, mad, fe, cou)
    tenda(yb); giro = Matrix.Rotation(math.radians(-90), 4, "X"); mc = m_cera_clara(luzd=.9)
    for x, z, r, h, w in ((-2.02, 1.35, .10, .44, 22), (-1.78, 1.75, .085, .27, 12), (2.30, 1.25, .085, .32, 14), (2.54, 1.65, .075, .17, 0)):
        antes = set(bpy.data.objects); vela((0, 0, 0), r, h, mc, int(x * 7 + z * 13), luzw=0, alt_chama=r * 3.4)
        for o in set(bpy.data.objects) - antes: o.matrix_world = Matrix.Translation((x, yb, z)) @ giro @ o.matrix_basis
        if w: luz("POINT", (x, yb + h + r * 2.6, z), forca=w, cor=(1., .50, .19), tam=.10)
    mundo(.05, cor=(.35, .45, .6)); luz("AREA", (-7.5, 6.5, 8.5), (-.1, -.2, 1.5), 640, (1., .70, .42), 1.3); luz("AREA", (5., 5., 1.), (.2, -.3, 2.4), 120, (.42, .62, 1.), 1.2)
    for x, y in PRAT: luz("AREA", P(x - 14, y - 30, .95), P(x + 4, y + 8, .1), 2.0, (1., .74, .46), .35)
    raiz = cavaleiro("idle-loop", 40, "espada"); acende(2.5); raiz.matrix_world = Matrix.Translation(((CR.CX - 640) / 100 + .05, yb, 3.0)) @ giro @ Matrix.Rotation(math.radians(float(os.environ.get("G", 14))), 4, "Z") @ Matrix.Scale(1.93, 4); bpy.context.view_layer.update()
    f = luz("SPOT", (-4.6, 3.8, 9.0), (.05, 0, 3.1), 2900, (1., .82, .60), .5); f.data.spot_size = math.radians(30); f.data.spot_blend = .8; luz("AREA", (3.4, 2.6, 1.0), (.2, .2, 3.1), 230, (.45, .60, 1.), .7); luz("AREA", (-2.6, 2.4, .6), (0, .2, 3.), 55, VIO, .6)
    render(RAIZ + "/heroi" + ("_r" if R_ else "") + ".png"); print("OK heroi")


def itens():
    os.makedirs(RAIZ + "/itens", exist_ok=True)
    for n in (sys.argv[2:] or ("arma_espada", "arma_escudo", "arma_lanca", "arma_maca", "arma_machado", "cabeca_t1", "peito_t0", "peito_t1", "bracos_t0", "bracos_t1", "pernas_t0", "pernas_t1", "pes_t0", "pes_t1")):
        s = limpar(24, 256, 256, 1, True, False); ob = [o for o in importar(CAV + n + ".glb")]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); pts = []
        if n.startswith("arma"): r = bpy.data.objects.new("r", None); s.collection.objects.link(r)
        for o in ob:
            if o.parent is None and n.startswith("arma"): o.parent = r
        if n.startswith("arma"):
            ps = np.array([(o.matrix_world @ v.co)[:] for o in ob if o.type == "MESH" for v in o.data.vertices]); t = np.ptp(ps, axis=0); e = int(np.argmax(t)); base = {0: Matrix.Rotation(math.radians(-90), 4, "Y"), 1: Matrix.Rotation(math.radians(90), 4, "X"), 2: Matrix.Identity(4)}[e]
            t2 = np.ptp((np.array(base.to_3x3()) @ ps.T).T, axis=0); gz = 0 if t2[0] >= t2[1] else 90
            r.matrix_world = Matrix.Rotation(math.radians(0 if n == "arma_escudo" else 222), 4, "Y") @ Matrix.Rotation(math.radians(gz + (0 if n != "arma_escudo" else 20)), 4, "Z") @ (Matrix.Identity(4) if n == "arma_escudo" else base)
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        for o in ob:
            if o.type == "MESH": ev = o.evaluated_get(dg); pts += [(ev.matrix_world @ v.co)[:] for v in ev.data.vertices]
        pts = [p for p in pts if p[0] > 0] if n[:3] in ("bra", "pes") else pts       # um só, de perto
        g = math.radians(0 if n.startswith("arma") else -18); p = np.array(pts); c0 = (p.min(0) + p.max(0)) / 2; d = np.array([math.sin(g), -math.cos(g), .12]); d /= np.linalg.norm(d); lx = np.array([math.cos(g), math.sin(g), 0]); up = np.cross(d, lx) * -1; up = up if up[2] > 0 else -up
        tam = max(np.ptp(p @ lx), np.ptp(p @ up)) * 1.06; ct = c0; ct = ct + lx * (((p @ lx).min() + (p @ lx).max()) / 2 - ct @ lx) + up * (((p @ up).min() + (p @ up).max()) / 2 - ct @ up)
        cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.ortho_scale = tam; o = bpy.data.objects.new("c", cd); o.location = Vector(ct + d * 6); o.rotation_euler = (Vector(ct) - o.location).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o); s.camera = o; acende(2.0)
        mundo(.55, "sepulchral_chapel_basement.hdr", gira=1.0); k = tam ** 2; L = lambda a, b, h, f, c, t: luz("AREA", Vector(ct + (lx * a + up * b) * tam + d * h * tam), Vector(ct), f * k, c, t * tam)
        L(-1.4, 1.5, 1.6, 90, (1., .86, .68), .5); L(1.6, .8, -.4, 60, (.6, .72, 1.), .8); render(f"{RAIZ}/itens/{n}.png"); print("OK", n)


if __name__ == "__main__": itens() if "itens" in sys.argv else tela()
