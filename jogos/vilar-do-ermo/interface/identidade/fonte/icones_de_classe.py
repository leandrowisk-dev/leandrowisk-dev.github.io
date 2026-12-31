"""Ícones do Cavaleiro da Morte e da Bruxa do Fogo, com o palco e a luz de ../../nova/fonte/icones.py. python3 icones_de_classe.py [nome ...]"""
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [A_, A_ + "/../../nova/fonte"]
from icones import *
import emblemas as E
from pecas_de_classe import forjado
EST = os.environ.get("EST", RAIZ + "/est") + "/"; CAV, BRX = EST + "cavaleiro-da-morte/", EST + "bruxa-do-fogo/"
VIO, RUB = (.30, .13, 1.0), (1.0, .16, .05)
LAB = ((.55, .01, .01), (1.0, .16, .02), (1.0, .55, .12))


def arma(arq, comp, vira=False):
    """A arma de pé: o eixo mais comprido fica em Z, a face larga para a câmera."""
    m = solto(arq, 1.0, 1); co = np.array([v.co[:] for v in m.vertices]); t = np.ptp(co, axis=0); o = np.argsort(t); R = Matrix.Identity(4)
    R = Matrix(((*[1. if i == o[1] else 0. for i in range(3)], 0), (*[1. if i == o[0] else 0. for i in range(3)], 0), (*[1. if i == o[2] else 0. for i in range(3)], 0), (0, 0, 0, 1)))
    if R.determinant() < 0: R = Matrix.Diagonal((1, -1, 1, 1)) @ R
    if vira: R = Matrix.Rotation(math.pi, 4, "Y") @ R
    m.transform(Matrix.Scale(comp / t[o[2]], 4) @ R); m.transform(Matrix.Translation((0, 0, 0))); print(os.path.basename(arq), t.round(2)); return m


def corpo(glb, acao, q, gira, esc_, z=-1.05, x=0.):
    ob = importar(glb); a = next(o for o in ob if o.type == "ARMATURE"); posar(a, acao, q); r = bpy.data.objects.new("r", None); bpy.context.scene.collection.objects.link(r)
    for o in ob:
        if o.parent is None: o.parent = r
    r.rotation_euler.z = math.radians(gira); r.scale = (esc_,) * 3; r.location = (x, 0, z); return r, a


def cav_golpe():
    palco(ACO_, .42); poe_malha(arma(CAV + "arma_espada.glb", 2.5, ESP), (.02, 0, -.02), (0, 38, 0)); arco_luz((-.15, -.45), 1.15, 20, 150, .06, (.72, .80, .95), 1.5, .8); arco_luz((-.15, -.45), 1.0, 40, 140, .022, (.9, .95, 1.), 1.6, .8)


ESP = bool(int(os.environ.get("ESP", 1))); MAC = bool(int(os.environ.get("MAC", 1)))
def cav_esquiva():
    palco(ACO_, .45); corpo(CAV + "cavaleiro-da-morte.glb", "dash", 8, 62, 1.12, x=.2); luz("AREA", (-1.5, -3, 2.5), (.2, 0, 0), 420, (.8, .9, 1.), .6)
    for z, c, w in ((.42, 1.2, .10), (.05, 1.5, .15), (-.32, 1.3, .12), (-.62, 1., .07)): risco((.05, .6, z), (1, 0, .04), c, w, (.62, .70, .84), .9)


def cav_escudada():
    palco(VIO, .8); poe_malha(arma(CAV + "arma_escudo.glb", 1.75), (-.12, 0, 0), (6, -14, -32))
    for i, r in enumerate((.78, .98)): arco_luz((-.05, 0), r, -52, 52, .055 - .02 * i, (.34, .18, 1.), 1.7 - .6 * i, -.3)


def cav_varrida():
    palco(VIO, .6); poe_malha(arma(CAV + "arma_machado.glb", 2.2, MAC), (.10, 0, .02), (0, 40, 0)); arco_luz((0, -.1), 1.0, 5, 130, .075, (.34, .18, 1.), 1.5, .5); arco_luz((0, -.1), .84, 15, 120, .028, (.5, .36, 1.), 1.8, .5)


def cav_linha():
    palco(VIO, .9); m = arma(CAV + "arma_escudo.glb", 1.25)
    for x, y, e in ((-.66, .5, .92), (.66, .5, .92), (-.24, .15, 1.0), (.26, -.2, 1.06)): poe_malha(m, (x, y, -.08), (4, 0, -10), e); l = arma(CAV + "arma_lanca.glb", 2.6, LAN); poe_malha(l, (x + .22, y + .3, .35), (0, 4, 0), .9)
    luz("POINT", (0, 1.2, -.4), forca=60, cor=VIO, tam=.2)


LAN = bool(int(os.environ.get("LAN", 0)))
def disco(r0, z, y, mat): return tubo([(r0 * math.cos(a), y, z + r0 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 65)[:-1]], .035, mat, 10, True)


def cav_toque():
    """O tambor do capitão, visto de cima e de lado, com o som a sair em anéis."""
    palco(VIO, .8); fe = m_ferro("f", 1.8); cou = m_foto("pele", "fabric_leather_02", .9, (.92, .76, .55), .9, .8, .6, .02, sat=.5, val=1.9); mad = m_foto("mad", "dark_wood", .9, (.9, .5, .3), .8, forca=.8, dist=.02, val=1.5)
    p = bpy.data.objects.new("t", None); bpy.context.scene.collection.objects.link(p); g = [torno([(.62, -.42), (.64, 0), (.62, .42)], (0, 0, 0), mad, 64), torno([(0, .435), (.60, .43), (.625, .40)], (0, 0, 0), cou, 64)]
    for z in (-.42, .40): g.append(torno([(.62, z - .06), (.68, z - .06), (.70, z), (.68, z + .06), (.62, z + .06)], (0, 0, 0), fe, 64))
    corda = N("corda").poe(cor=(.55, .42, .26), rug=.9); n = 14
    for i in range(n): a, b = 2 * math.pi * i / n, 2 * math.pi * (i + .5) / n; c = 2 * math.pi * (i + 1) / n; g.append(tubo([(.70 * math.cos(a), .70 * math.sin(a), .38), (.70 * math.cos(b), .70 * math.sin(b), -.40), (.70 * math.cos(c), .70 * math.sin(c), .38)], .018, corda, 6))
    for o in g: o.parent = p
    p.rotation_euler = (math.radians(42), math.radians(-10), 0); p.location = (0, 0, -.22)
    for r, f in ((.95, 1.5), (1.18, .8)): arco_luz((0, 0), r, 35, 145, .05, (.34, .18, 1.), f, .5)


def cav_companhia():
    """A bandeira do rei: pano rasgado na lança, com o emblema."""
    palco(VIO, 1.5); fe = m_ferro("f", 1.8); tubo([(-.62, 0, -1.3), (-.52, 0, 1.0)], .035, m_foto("m", "dark_wood", 1.5, (.7, .45, .3), .8, val=1.6), 12); lt = m_latao()
    o = poe_malha(arma(CAV + "arma_lanca.glb", 3.0, LAN), (-.57, 0, -.35), (0, 3, 0))
    nx, nz = 60, 44; v, f = [], []; r0 = random.Random(5)
    for j in range(nz + 1):
        for i in range(nx + 1):
            t = i / nx; s = j / nz; L = 1.42 - .30 * abs(math.sin(s * math.pi * 2.0)) * 1.0 - .05 * r0.random(); v.append((-.52 + t * L, .10 * math.sin(t * 7 + s * 1.4) * (t ** .6), .74 - s * 1.10 + .07 * math.sin(t * 5.2 + .4) * t))
    for j in range(nz):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    pano = m_foto("pano", "velour_velvet", 1.4, (.055, .022, .21), 1.0, .95, forca=.6, dist=.01, sat=0, val=2.2); w = malha("pano", v, f, pano); so = w.modifiers.new("s", "SOLIDIFY"); so.thickness = .012
    s, rel = E.emblema("cavaleiro"); antes = set(bpy.data.objects); forjado(AFF.translate(AFF.scale(s, .44, .44, origin=(0, 0)), 640, 296), 0, .07, 3, m_ferro('ouro', 6.0, .05, 1., .1), .8); luz('AREA', (-.6, -3, 1.2), (0, 0, .2), 14, (1, .86, .62), .8)
    for q in set(bpy.data.objects) - antes: q.matrix_world = Matrix.Translation((.0, -.22, .22)) @ Matrix.Rotation(math.radians(90), 4, "X") @ q.matrix_world


def _escudo(comp): return arma(CAV + "arma_escudo.glb", comp)
def cav_cunha():
    palco(VIO, .9)
    for x, y, e, g in ((0, -.5, 1.0, 0), (-.44, .1, .86, 22), (.44, .1, .86, -22), (-.80, .7, .74, 30), (.80, .7, .74, -30)): poe_malha(_escudo(1.35), (x, y, -.12 + y * .22), (4, 0, g), e)
    luz("POINT", (0, 1.4, 0), forca=70, cor=VIO, tam=.2)


def cav_quadrado():
    """Quatro escudos, um para cada lado, vistos de cima."""
    palco(VIO, 1.0); p = bpy.data.objects.new("q", None); bpy.context.scene.collection.objects.link(p)
    for g in (0, 90, 180, 270): o = poe_malha(_escudo(1.05)); o.matrix_world = Matrix.Rotation(math.radians(g), 4, "Z") @ Matrix.Translation((0, -.56, 0)) @ Matrix.Rotation(math.radians(-10), 4, "X"); o.parent = p
    p.rotation_euler = (math.radians(32), 0, math.radians(0)); p.rotation_euler.z = 0; q = bpy.data.objects.new("q2", None); bpy.context.scene.collection.objects.link(q); luz("POINT", (0, 0, .1), forca=30, cor=VIO, tam=.2)


def cav_neve():
    palco((.25, .55, 1.), .6); poe_malha(arma(CAV + "arma_espada.glb", 2.5, ESP), (.02, 0, -.02), (0, 38, 0)); k = N("gelo"); n = k.ruido(4, 7, .7); k.poe(cor=k.mistura(k.rampa(n, (.4, 0.), (.65, 1.)), (.10, .34, .62), (.75, .92, 1.)), rug=.16, trans=.4, ior=1.3, brilho=(.12, .45, .85), forca=.3, nrm=k.relevo(n, .5, .05)); r = random.Random(3); d = Vector((math.sin(math.radians(38)), 0, math.cos(math.radians(38)))); l = Vector((d.z, 0, -d.x))
    for i in range(18): t = r.uniform(-.25, 1.05); s = r.choice((-1, 1)); p = d * t + l * s * .10; v = (l * s + d * r.uniform(.3, 1.) + Vector((0, r.uniform(-.7, .2), 0))); lasca(p + v.normalized() * .10, v, r.uniform(.22, .46), r.uniform(.035, .065), k.m, i)


def cav_passo():
    palco(VIO, .8); ob = importar(CAV + "pes_t1.glb"); r = bpy.data.objects.new("r", None); bpy.context.scene.collection.objects.link(r)
    for o in ob:
        if o.parent is None: o.parent = r
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); p = np.array([(o.matrix_world @ v.co)[:] for o in ob if o.type == "MESH" for v in o.evaluated_get(dg).data.vertices]); c = (p.min(0) + p.max(0)) / 2; e = 1.45 / np.ptp(p, axis=0).max(); r.matrix_world = Matrix.Rotation(math.radians(52), 4, "Z") @ Matrix.Scale(e, 4) @ Matrix.Translation(-Vector(c))
    for z, w in ((-.55, .12), (-.2, .10), (.15, .07)): risco((-.2, .7, z), (1, 0, .04), 1.0, w, (.34, .18, 1.), 1.2)


def cav_rearmar():
    palco(VIO, .8); ob = importar(CAV + "peito_t1.glb"); r = bpy.data.objects.new("r", None); bpy.context.scene.collection.objects.link(r)
    for o in ob:
        if o.parent is None: o.parent = r
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); p = np.array([(o.matrix_world @ v.co)[:] for o in ob if o.type == "MESH" for v in o.evaluated_get(dg).data.vertices]); c = (p.min(0) + p.max(0)) / 2; e = 1.7 / np.ptp(p, axis=0)[2]; r.matrix_world = Matrix.Rotation(math.radians(-20), 4, "Z") @ Matrix.Scale(e, 4) @ Matrix.Translation(-Vector(c))


def cav_volta():
    palco(ACO_, .5); poe_malha(arma(CAV + "arma_maca.glb", 1.9, MAC), (.05, 0, 0), (0, 40, 0))
    for a in (20, 200): arco_luz((0, 0), .92, a, a + 130, .06, (.34, .18, 1.), 1.7, .5)


from shapely import affinity as AFF


def fogo_golpe():
    palco(RUB, .5); poe_malha(arma(BRX + "arma_varinha.glb", 1.9, VAR), (-.18, 0, -.2), (0, 40, 0)); luz("POINT", (.5, -.6, .5), forca=18, cor=RUB, tam=.1)


VAR = bool(int(os.environ.get("VAR", 0)))
def fogo_esquiva():
    palco(ACO_, .45); corpo(BRX + "bruxa-do-fogo.glb", "dash", 8, 62, 1.15, x=.2); luz("AREA", (-1.5, -3, 2.5), (.2, 0, 0), 420, (1., .9, .8), .6)
    for z, c, w in ((.42, 1.2, .10), (.05, 1.5, .15), (-.32, 1.3, .12), (-.62, 1., .07)): risco((.05, .6, z), (1, 0, .04), c, w, (.80, .70, .62), .9)


def m_brasa(nome="brasa", f=5):
    k = N(nome); n = k.ruido(5, 8, .75, dist=.6); q = k.rampa(n, (.47, 0.), (.60, 1.)); return k.poe(cor=(.022, .018, .016), rug=.95, brilho=k.mistura(q, (0, 0, 0), (1., .13, .015)), forca=f, nrm=k.relevo(n, .9, .06))


def fogo_brasas():
    palco(RUB, .45); r0 = random.Random(8)
    for i in range(24):
        a = r0.uniform(0, 6.28); r = .72 * r0.random() ** .6; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r0.uniform(.15, .27), location=(r * math.cos(a), r0.uniform(-.4, .3), -.42 + .40 * r * math.sin(a) + r0.uniform(0, .22))); o = bpy.context.object; o.scale = (r0.uniform(.7, 1.1), r0.uniform(.7, 1.1), r0.uniform(.6, .95)); o.rotation_euler = [r0.uniform(0, 3) for _ in range(3)]; rugoso(o, .10, .16); o.data.materials.append(m_brasa("b%d" % (i % 3), 4))
    for i in range(16): p = Vector((r0.uniform(-.7, .7), -.5, r0.uniform(-.1, .85))); bpy.ops.mesh.primitive_uv_sphere_add(radius=r0.uniform(.010, .026), location=p); bpy.context.object.data.materials.append(m_luz("f", (1., .30, .05), 5))


TODOS = [cav_golpe, cav_esquiva, cav_escudada, cav_varrida, cav_linha, cav_toque, cav_companhia, cav_cunha, cav_quadrado, cav_neve, cav_passo, cav_rearmar, cav_volta, fogo_golpe, fogo_esquiva, fogo_brasas]     # os que são só lume saem de lume.py
if __name__ == "__main__":
    os.makedirs(RAIZ + "/ic", exist_ok=True); quais = sys.argv[1:]
    for f in TODOS:
        if quais and f.__name__ not in quais: continue
        random.seed(1)
        try: f(); render(f"{RAIZ}/ic/{f.__name__}.png"); brilhar(f"{RAIZ}/ic/{f.__name__}.png"); print("OK", f.__name__)
        except Exception as e: import traceback; traceback.print_exc(); print("FALHOU", f.__name__)
