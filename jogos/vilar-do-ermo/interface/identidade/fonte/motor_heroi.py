"""O muro do herói para o motor: 720 de altura, sem ninguém. O que se vê dentro do arco é da classe e sai à parte (levar_muro.py corta).
python3 motor_heroi.py necromante            -> $NOVA_TMP/motor/muro_necromante.png, o muro inteiro
python3 motor_heroi.py cavaleiro so_o_arco   -> $NOVA_TMP/motor/muro_cavaleiro.png, só o arco (o resto fica preto)
Classe nova: uma função em ARCOS, e mais nada."""
import sys, os; ARGS = sys.argv[1:]; sys.argv = sys.argv[:1] + ["vazia"]
from heroi import *
QUAL = next(a for a in ARGS if a in E.CLASSES); SO = "so_o_arco" in ARGS; SAI = RAIZ + "/motor"; os.makedirs(SAI, exist_ok=True); CX = CR.CX


def ossuario(yb):
    """Três prateleiras de carvalho com crânios, e o lume dele por trás."""
    CR.ossario(yb, random.Random(5)); c = E.linear(E.LUZ["necromante"]); luz("AREA", (0, 1.4, -.9), (0, -1.0, -1.5), 34, c, 1.6); luz("AREA", P(CX, 470, -.6), P(CX, 330, -1.5), 9, c, 1.2)


ARCOS = {"necromante": ossuario, "cavaleiro": tenda}
CR.NICHOS = []; s, yb = CR.cena(); s.cycles.samples = int(os.environ.get("AMOSTRAS", 16)); s.render.resolution_percentage = int(62.5 * float(os.environ.get("ESCALA", 1)))
mad = m_foto("carv", "dark_wood", .5, (1, .80, .60), .85, .95, 1.4, .04, sat=.38, val=1.15, sujo=.85); fe = m_ferro("cinta", 1.8, .5); cou = m_foto("forro", "brown_leather", .8, (.34, .24, .18), .9, .9, .7, .02, sat=.6, val=1.0)
if QUAL == "cavaleiro":
    for o in bpy.data.objects:
        if o.type == "CURVE" and o.data.materials and o.data.materials[0].name.startswith("fundo"): o.hide_render = True
if not SO:
    for x, y in PRAT: prateleira(x, y, mad, fe, cou); luz("AREA", P(x - 14, y - 30, .95), P(x + 4, y + 8, .1), 2.0, (1., .74, .46), .35)
    giro = Matrix.Rotation(math.radians(-90), 4, "X"); mc = m_cera_clara(luzd=.9)
    for x, z, r, h, w in ((-2.02, 1.35, .10, .44, 22), (-1.78, 1.75, .085, .27, 12), (2.30, 1.25, .085, .32, 14), (2.54, 1.65, .075, .17, 0)):
        antes = set(bpy.data.objects); vela((0, 0, 0), r, h, mc, int(x * 7 + z * 13), luzw=0, alt_chama=r * 3.4)
        for o in set(bpy.data.objects) - antes: o.matrix_world = Matrix.Translation((x, yb, z)) @ giro @ o.matrix_basis
        if w: luz("POINT", (x, yb + h + r * 2.6, z), forca=w, cor=(1., .50, .19), tam=.10)
else: r = s.render; r.use_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (CX - 150) / 1280, (CX + 150) / 1280, 1 - 545 / 720, 1 - 130 / 720
ARCOS[QUAL](yb)
mundo(.05, cor=(.35, .45, .6)); luz("AREA", (-7.5, 6.5, 8.5), (-.1, -.2, 1.5), 640, (1., .70, .42), 1.3); luz("AREA", (5., 5., 1.), (.2, -.3, 2.4), 150, (.42, .62, 1.), 1.2)
render(f"{SAI}/muro_{QUAL}.png"); print("OK muro", QUAL)
