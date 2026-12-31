"""As peças das telas para o motor: bolsa (deitada e em pé), chapa lisa, molduras, bolso solto e a parede do fundo.
python3 motor/telas.py [bolsa_6x4 bolsa_8x3 chapa molduras bolso parede]"""
import sys, os; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A + "/../fonte")
from figuras import *
from pecas import ferros, costura
SAI = RAIZ + "/motor"; os.makedirs(SAI, exist_ok=True)


def luz_da_tela(k=1.0):
    mundo(0.25 * k, "sepulchral_chapel_basement.hdr", gira=2.0); luz("AREA", (-9, 6, 6), (0, 0, 0), 2600 * k, (1.0, 0.78, 0.54), 1.5); luz("AREA", (7, 4, 4), (0, 0, 0), 120 * k, (0.45, 0.65, 1.0), 2)


def couros():
    return (m_foto("couro", "fabric_leather_02", 0.33, (0.30, 0.21, 0.14), 1.0, 1.0, 0.7, 0.03, sat=0.60, val=0.60, sujo=0.9, fr_dist=0.16),
            m_foto("couro2", "brown_leather", 0.5, (0.42, 0.30, 0.22), 1.0, 1.0, 0.7, 0.02, sat=0.7, val=0.75, sujo=0.95, fr_dist=0.22))


def almofada(cx, cy, meio, mat, sem=0):
    m = 18; v, fa = [], []
    for i in range(m + 1):
        for j in range(m + 1):
            u, w = i / m * 2 - 1, j / m * 2 - 1; v.append(P(cx + u * meio, cy + w * meio, -0.075 + 0.055 * (1 - u ** 4) * (1 - w ** 4) + 0.008 * math.sin(u * 3 + sem) * math.cos(w * 2 + sem * 2)))
    for i in range(m):
        for j in range(m): a = i * (m + 1) + j; fa.append((a, a + m + 1, a + m + 2, a + 1))
    malha("bolso", v, fa, mat)


def bolsa(col, fil, T, mx, cima, baixo, nome):
    """A pele com os bolsos: `T` de bolso a bolso, `mx` de margem ao lado. As argolas ficam em cima."""
    L, A_ = col * T + 2 * mx, fil * T + cima + baixo; limpar(28, L, A_, 2); f, f2, l, fu = ferros(); couro, couro2 = couros()
    ox, oy = 640 - L / 2, 296 - A_ / 2; r0 = random.Random(3); n = 72; pts = []; base = box(ox + 5, oy + 12, ox + L - 5, oy + A_ - 5).buffer(-12).buffer(12)
    for i in range(n * 2):
        p = base.exterior.interpolate(i / (n * 2), normalized=True); pts.append((p.x + r0.uniform(-2.2, 2.2), p.y + r0.uniform(-2.2, 2.2)))
    pele = Polygon(pts).buffer(3).buffer(-3); PX, PY = ox + mx, oy + cima; d = 3.0
    cel = [box(PX + c * T + d, PY + r * T + d, PX + (c + 1) * T - d, PY + (r + 1) * T - d).buffer(-8).buffer(8) for r in range(fil) for c in range(col)]
    # a pele vai em tiras de meio bolso a meio bolso, sem furos fechados (com furos, o Blender tapava alguns); as beiras metem-se na tira vizinha
    chapa(pele.buffer(-4), -0.16, 0.10, 0.02, couro2); furada = pele.difference(unary_union(cel)); meios = [ox - 20] + [PX + (c + .5) * T for c in range(col)] + [ox + L + 20]
    for a_, b_ in zip(meios, meios[1:]):
        t = furada.intersection(box(a_ - 4, oy - 20, b_ + 4, oy + A_ + 20)); chapa(t, 0, 0.13, 0.03, couro, 4)
    for k, g in enumerate(cel): almofada(g.centroid.x, g.centroid.y, T / 2 - 1.6, couro2, k)
    linha = N("linha").poe(cor=(0.42, 0.33, 0.20), rug=0.8)
    for i in range(1, col): costura([(PX + i * T, PY + 2), (PX + i * T, PY + fil * T - 2)], linha, 8.6, 0.009, 0.135)
    for i in range(1, fil): costura([(PX + 2, PY + i * T), (PX + col * T - 2, PY + i * T)], linha, 8.6, 0.009, 0.135)
    costura(list(base.buffer(-5).exterior.coords), linha, 11, 0.013, 0.135)
    for x in (ox + 18, ox + L - 18):
        torno([(0.022, 0.0), (0.03, 0.05), (0.06, 0.065), (0.09, 0.045), (0.10, 0.0)], P(x, oy + 20, 0.13), l, 40)
        tubo(bezier(P(x, oy + 20, 0.05), P(x, oy + 20, 0.35), P(x, oy + 8, 0.40), P(x, oy + 1, 0.10), 16), [0.033] * 17, f2, 12)
    luz_da_tela(); render(f"{SAI}/{nome}.png")


def bolsa_6x4(): bolsa(6, 4, 61, 13, 26, 13, "bolsa_6x4")
def bolsa_8x3(): bolsa(8, 3, 69, 10, 26, 12, "bolsa_8x3")


def bolso():
    """Um bolso sozinho, para as grades das outras telas."""
    limpar(40, 100, 100, 2); couro, couro2 = couros(); fora = box(592, 248, 688, 344).buffer(-10).buffer(10); g = fora.buffer(-7)
    chapa(fora.difference(g), 0, .13, .04, couro, 4); almofada(640, 296, 43, couro2, 1); costura(list(fora.buffer(-3.4).exterior.coords), N("linha").poe(cor=(.42, .33, .20), rug=.8), 9, .010, .125); luz_da_tela(); render(SAI + "/bolso.png")


def chapa_lisa():
    """O ferro dos botões que não decidem, sem rebites: estica nas nove fatias."""
    limpar(40, 200, 120, 2); f, f2, l, fu = ferros(); f = m_ferro("ferro_c", .85, .45, .8, .35)
    c = box(640 - 94, 296 - 54, 640 + 94, 296 + 54); g = c.difference(unary_union([Point(x, y).buffer(9) for x in (546, 734) for y in (242, 350)])).buffer(1.5).buffer(-1.5)
    chapa(g, 0, .13, .04, f, 4); chapa(g.buffer(-4.5).difference(g.buffer(-7)), .10, .06, .012, f2, 3)
    mundo(0.35, "sepulchral_chapel_basement.hdr", gira=2.0); luz("AREA", (-6, 6, 5), (0, 0, 0), 1500, (1.0, 0.82, 0.60), 1.3); luz("AREA", (5, 4, 3), (0, 0, 0), 160, (0.45, 0.65, 1.0), 1.5); render(SAI + "/chapa.png")


def molduras():
    """Três grossuras de ferro forjado, só o quadro. A grossa tem um cravo de latão em cada canto."""
    for nome, L, g in (("grossa", 160, 9), ("fina", 120, 5.5), ("fio", 80, 3)):
        limpar(40, L, L, 2); f, f2, l, fu = ferros(); h = L / 2 - 4; q = box(640 - h, 296 - h, 640 + h, 296 + h)
        if nome != "fio": q = q.difference(unary_union([Point(640 + x * h, 296 + y * h).buffer(g * .9) for x in (-1, 1) for y in (-1, 1)])).buffer(1).buffer(-1)
        chapa(q.difference(q.buffer(-g, join_style=2)), 0, .05 + g * .010, .02 + g * .002, f, 4)
        if nome != "fio": chapa(q.buffer(-g - 2.4, join_style=2).difference(q.buffer(-g - 3.8, join_style=2)), 0, .03, .006, l, 2)
        if nome == "grossa":
            for x in (-1, 1):
                for y in (-1, 1): torno([(0, .07), (.030, .06), (.043, .03), (.047, 0)], P(640 + x * (h - 13), 296 + y * (h - 13), .02), l, 24)
        luz_da_tela(.8); render(f"{SAI}/moldura_{nome}.png")


def parede():
    """Atrás das telas ainda por refazer: a mesma pedra da cripta, quase no escuro."""
    import cripta; s = limpar(24, 1280, 720, 1.25, transparente=False); g = cripta.m_granito(); cripta.parede(Point(0, 0).buffer(1), -40, 1330, -120, 720, g, random.Random(4)); chapa(box(-60, -140, 1350, 740), -.95, .05, .01, N('breu').poe(cor=(.002, .002, .002), rug=1, espec=0)); mundo(.03, cor=(.35, .45, .6))
    luz("AREA", (-8, 5, 2.6), (0, 0, 0), 210, (1, .74, .48), 1.0); luz("AREA", (7, 3, 2), (2, 0, 0), 60, (.42, .62, 1), 1.5); render(SAI + "/parede.png")


def ogiva():
    """A janela em bico onde se veem as pessoas: ferro com nervura de latão, no lugar das costelas."""
    limpar(36, 440, 510, 2); f, f2, l, fu = ferros(); h, w = 215, 168; R = (h * h + w * w) / (2 * w); arco = lambda r: Point(640 - (R - w), 296).buffer(r, 128).intersection(Point(640 + (R - w), 296).buffer(r, 128))
    fora = arco(R + 9); chapa(fora.difference(arco(R - 3)), 0, .12, .045, f, 4); chapa(arco(R - 6).difference(arco(R - 8.5)), 0, .05, .010, l, 2)
    for i in range(8):
        p = fora.exterior.interpolate((i + .5) / 8, normalized=True); q = arco(R + 3).exterior.interpolate(arco(R + 3).exterior.project(p)); torno([(0, .07), (.032, .06), (.045, .03), (.05, 0)], P(q.x, q.y, .11), l, 24)
    luz_da_tela(.9); render(SAI + "/ogiva.png")


if __name__ == "__main__":
    for n in (sys.argv[1:] or ["bolsa_6x4", "bolsa_8x3", "bolso", "chapa_lisa", "molduras", "ogiva", "parede"]): globals()[n](); print("OK", n, flush=True)
