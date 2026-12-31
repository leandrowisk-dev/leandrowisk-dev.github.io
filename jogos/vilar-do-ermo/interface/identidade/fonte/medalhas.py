"""Os seis sinetes: disco de ferro forjado igual para todos, esmalte escuro na cor da classe e o emblema batido por cima.
python3 medalhas.py -> $NOVA_TMP/classe/medalha_<classe>.png (600 px)"""
from pecas_de_classe import *
R = 150


def esmalte(q):
    c = E.linear(E.LUZ[q]); k = N("esm" + q); n = k.ruido(3.0, 7, .65, dist=1.2); f = k.fresta(.25); esc = (.10, .18) if q != "cacador" else (.035, .085); tom = c if q != "cacador" else (.42, .55, .80)
    base = k.mistura(k.rampa(n, (.35, 0.), (.68, 1.)), tuple(x * esc[0] + .002 for x in tom), tuple(x * esc[1] * 2.2 + .004 for x in tom)); base = k.mistura(k.rampa(f, (.15, .9), (.8, 0.)), base, (.004, .004, .005))
    return k.poe(cor=base, rug=k.rampa(n, (.3, .22), (.7, .42)), verniz=.8, verniz_rug=.12, nrm=k.relevo(k.ruido(16, 6, .7), .25, .015))


def medalha(q, c):
    x, y = c; r = R / 100; fe, lt = m_ferro("fm" + q, 1.5, .45, 1., .32, .8), m_latao("lm"); p = P(x, y)
    torno([(0, .02), (r * .80, .02), (r * .83, .0)], p, esmalte(q), 160)
    torno([(r * .79, .0), (r * .80, .13), (r * .815, .17), (r * .835, .17), (r * .85, .13), (r * .87, .12), (r * .90, .19), (r * .945, .215), (r * .985, .19), (r, .12), (r, -.02)], p, fe, 200, ruido=.004, sem=E.CLASSES.index(q))
    torno([(r * .775, .02), (r * .785, .06), (r * .797, .06), (r * .805, .02)], p, lt, 160)
    for i in range(12): a = math.radians(i * 30 + 15); torno([(0, .055), (.035, .045), (.052, .02), (.055, 0)], P(x + math.cos(a) * R * .944, y - math.sin(a) * R * .944, .205), lt, 20)
    s, rel = E.emblema(q); k = 1.02 if q not in ("aguas", "cacador", "clerigo") else 1.0; dy = {"necromante": 4, "cavaleiro": -2, "aguas": -6, "fogo": 3, "clerigo": 2, "cacador": 2}[q]
    m = m_ferro("em" + q, 5.5, .10, 1., .12, 1.6); bate(s, x, y + dy, k, .03, .16, 5.5, m); 
    if q in ("necromante", "clerigo", "fogo", "cavaleiro"): bate(rel, x, y + dy, k, .15, .10, 5, lt if q != "necromante" else m)


if __name__ == "__main__":
    from PIL import Image
    qs = sys.argv[1:] or E.CLASSES; n = len(qs); cols = min(3, n); lin = math.ceil(n / cols); L, H_ = 310 * cols, 310 * lin; limpar(AM, L, H_, 2); pos = {q: (640 - L / 2 + 155 + 310 * (i % cols), 296 - H_ / 2 + 155 + 310 * (i // cols)) for i, q in enumerate(qs)}
    for q, c in pos.items(): medalha(q, c)
    luzes(); render(SAI + "/medalhas.png"); im = Image.open(SAI + "/medalhas.png")
    for q, (x, y) in pos.items(): a, b = x - 640 + L / 2, y - 296 + H_ / 2; im.crop([round(v * 2) for v in (a - 155, b - 155, a + 155, b + 155)]).save(f"{SAI}/medalha_{q}.png")
