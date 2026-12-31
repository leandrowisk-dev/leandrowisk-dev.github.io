"""O que muda no ferro da luta, solto, para o motor: a Suprema sem garras, o botão onde encaixa o remate da classe, o aro do minimapa com rebites e a bolsa.
python3 motor_ferro.py -> $NOVA_TMP/motor/{suprema,ponta_haste,mapa_aro,bolsa}.png, em dobro. Mesma luz de ../../nova/motor/ferros.py."""
import sys, os; A_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A_)
from pecas_de_classe import *
from pecas import ferros, aro
L, H_ = 600, 190; SAI = RAIZ + "/motor"; os.makedirs(SAI, exist_ok=True); CORTES = {}; limpar(AM, L, H_, 2); f, f2, l, fu = ferros(); fu = N("breu").poe(cor=(.004, .004, .004), rug=1, espec=0); f2 = m_ferro("aro", 1.35, .45, 1.0, .30, 1.3)
def marca(nome, x, y, w, h): CORTES[nome] = (x - w / 2, y - h / 2, w, h); return 640 - L / 2 + x, 296 - H_ / 2 + y
def rebite(p, z, r): torno([(0, r * 1.75), (r * .62, r * 1.5), (r * .9, r * .75), (r, 0)], P(*p, z), l, 24)
p = marca("suprema", 80, 95, 152, 152); chapa(Point(*p).buffer(41), -.12, .05, .005, fu); aro(p, 40, l, .22, 12, .095)
for a in (45, 135, 225, 315): g = math.radians(a); rebite((p[0] + math.cos(g) * 47, p[1] - math.sin(g) * 47), .27, .05)
p = marca("ponta_haste", 195, 95, 64, 56); torno([(0, .22), (.07, .205), (.115, .15), (.125, .08), (.125, 0)], P(p[0] - 10, p[1], .08), f2); chapa(box(p[0] - 10, p[1] - 11, p[0] + 28, p[1] + 11), 0, .16, .045, f, 4)
p = marca("mapa_aro", 330, 95, 168, 168); aro(p, 59, f2, .17, 3, .085)
for a in (0, 90, 180, 270): g = math.radians(a); rebite((p[0] + math.cos(g) * 63.5, p[1] - math.sin(g) * 63.5), .22, .05)
# a bolsa de couro, com fivela e pesponto (canto.py)
cou = m_foto("couro", "brown_leather", 1.6, (.62, .42, .28), .9, .75, .9, .02, sat=.8, val=1.5); esc_ = m_foto("couro2", "brown_leather", 1.6, (.40, .25, .16), .9, .75, .9, .02, sat=.8, val=1.3); x, y = marca("bolsa", 500, 95, 84, 104); y -= 2; K = 1.5
FG = lambda g: AF.translate(AF.scale(g, K, K, origin=(0, 0)), x, y); F = lambda d, z, alt, larg, m: forjado(FG(E.par(E.cheio(d))), z, alt, larg * K, m, .9)
F("M0 -14 C14 -15 20 -12 21 -4 C23 8 23 20 18 25 C12 30 6 30 0 30 Z", 0, .34, 13, cou); F("M0 -18 C13 -18 21 -15 21 -7 C21 2 15 11 0 14 Z", .28, .14, 7, esc_)
tubo([P(x + 17 * K * math.cos(a), y - (14 + 13 * math.sin(a)) * K, .12) for a in np.linspace(0, math.pi, 30)], .052, esc_, 12, achata=.6)
q = FG(E.par(E.cheio("M0 -16 C12 -16 19 -13 19 -7 C19 1 13 9 0 11.6 Z")).exterior); n = 34
for i in range(n): a, b = q.interpolate(i / n, normalized=True), q.interpolate((i + .55) / n, normalized=True); tubo([P(a.x, a.y, .395), P(b.x, b.y, .395)], .011, N("linha").poe(cor=(.62, .50, .30), rug=.8), 6)
forjado(FG(box(-3.4, 2, 3.4, 22)), .37, .08, 4, cou, .8); forjado(FG(box(-6, 9, 6, 18).difference(box(-3.6, 11.4, 3.6, 15.6))), .43, .10, 2.2, l, .6)
mundo(.5, "sepulchral_chapel_basement.hdr", gira=2.0); luz("AREA", (-36, 30, 38), (0, 0, 0), 8200 * 13, (1, .82, .60), 5); luz("AREA", (36, 22, 22), (0, 0, 0), 1100 * 13, (.45, .65, 1), 7)
render(SAI + "/ferro_novo.png")
from PIL import Image
im = Image.open(SAI + "/ferro_novo.png")
for n, (x, y, w, h) in CORTES.items(): im.crop([round(v * 2) for v in (x, y, x + w, y + h)]).save(f"{SAI}/{n}.png")
print("OK ferro")
