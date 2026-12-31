"""O canto de cima, igual para todos: o aro do minimapa sem espinhos e a bolsa de couro no lugar do livro do Venâncio.
-> $NOVA_TMP/canto.png, 200x140 px em dobro, com a origem em (1080, 0) da tela"""
from pecas_de_classe import *
limpar(AM, 200, 140, 2); fe, lt = m_ferro("ferro_aro", 1.7, .35, 1., .22, 1.3), m_latao(); D = lambda x, y: (x - 1080 + 540, y + 226)
r = .58; torno([(r, -.02), (r - .005, .10), (r + .012, .15), (r + .045, .16), (r + .062, .12), (r + .085, .115), (r + .10, .07), (r + .10, -.02)], P(*D(1206, 76)), fe, 200, ruido=.005, sem=2)
for g in (0, 90, 180, 270): a = math.radians(g); torno([(0, .08), (.034, .068), (.05, .035), (.056, 0)], P(*D(1206 + math.cos(a) * 63, 76 - math.sin(a) * 63), .12), lt, 24)
cou = m_foto("couro", "brown_leather", 1.6, (.62, .42, .28), .9, .75, .9, .02, sat=.8, val=1.5); esc_ = m_foto("couro2", "brown_leather", 1.6, (.40, .25, .16), .9, .75, .9, .02, sat=.8, val=1.3)
x, y = D(1098, 50); F = lambda d, z, alt, larg, m: forjado(AF.translate(E.par(E.cheio(d)), x, y), z, alt, larg, m, .8)
F("M0 -14 C14 -15 20 -12 21 -4 C23 8 23 20 18 25 C12 30 6 30 0 30 Z", 0, .24, 13, cou)                      # o saco
F("M0 -18 C13 -18 21 -15 21 -7 C21 2 15 11 0 14 Z", .20, .10, 7, esc_)                                       # a pala
alca = [P(x + 17 * math.cos(a), y - 14 - 15 * math.sin(a), .10) for a in np.linspace(0, math.pi, 24)]; tubo(alca, .036, esc_, 12, achata=.6)
p = AF.translate(E.par(E.cheio("M0 -16 C12 -16 19 -13 19 -7 C19 1 13 9 0 11.6 Z")).exterior, x, y); n = 34
for i in range(n): q = p.interpolate(i / n, normalized=True); t = p.interpolate((i + .5) / n, normalized=True); tubo([P(q.x, q.y, .285), P(t.x, t.y, .285)], .008, N("linha").poe(cor=(.62, .50, .30), rug=.8), 6)
forjado(AF.translate(box(-3.4, 2, 3.4, 22), x, y), .27, .06, 3, cou, .8); forjado(AF.translate(box(-6, 9, 6, 18).difference(box(-3.6, 11.4, 3.6, 15.6)), x, y), .31, .07, 1.6, lt, .6)
luzes(); render(RAIZ + "/canto.png")
