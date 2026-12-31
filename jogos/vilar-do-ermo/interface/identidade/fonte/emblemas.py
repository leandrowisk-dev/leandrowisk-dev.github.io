"""Os seis emblemas, as seis cores e as peças pequenas de cada classe, em formas do shapely (caixa de -100 a 100, y para baixo).
Servem ao Blender (relevo), às montagens (svg) e, um dia, ao jogo. python3 emblemas.py prova -> $NOVA_TMP/emblemas.png"""
import math, os, re, sys
import numpy as np
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union as U
from shapely import affinity as A

CLASSES = ["necromante", "cavaleiro", "aguas", "fogo", "clerigo", "cacador"]
NOME = dict(necromante="Necromante", cavaleiro="Cavaleiro da Morte", aguas="Bruxa das Águas", fogo="Bruxa do Fogo", clerigo="Clérigo Sombrio", cacador="Caçador Sombrio")
LUZ = dict(necromante="#2FE0B0", cavaleiro="#7A4CFF", aguas="#23A3B8", fogo="#DB1742", clerigo="#B92DBB", cacador="#E7F2FA")


def caminho(d, n=18):
    """Caminho svg absoluto (M L C Z) -> lista de anéis."""
    t = re.findall(r"[MLCZ]|-?\d+\.?\d*", d); i = 0; r = []; p = None; an = []; c = ""
    def f():
        nonlocal i; v = float(t[i]); i += 1; return v
    while i < len(t):
        if t[i] in "MLCZ": c = t[i]; i += 1
        if c == "Z":
            r.append(an); an = []; continue
        if c == "M": p = (f(), f()); an = [p]; c = "L"
        elif c == "L": p = (f(), f()); an.append(p)
        else:
            a, b, q = (f(), f()), (f(), f()), (f(), f())
            for k in range(1, n + 1):
                u = k / n; w = 1 - u; an.append(tuple(p[j] * w**3 + 3 * a[j] * w * w * u + 3 * b[j] * w * u * u + q[j] * u**3 for j in (0, 1)))
            p = q
    if an: r.append(an)
    return r


def cheio(d): return U([Polygon(a).buffer(0) for a in caminho(d)])
def espelho(g): return A.scale(g, -1, 1, origin=(0, 0))
def par(g): return U([g, espelho(g)]).buffer(.3).buffer(-.3)


def suave(pts, n=10):
    q = [np.array(p, float) for p in pts]; q = [2 * q[0] - q[1], *q, 2 * q[-1] - q[-2]]; s = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for k in range(n): t = k / n; s.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return s + [q[-2]]


def traco(pts, larg, n=10, curva=True):
    """Pincelada com a grossura a mudar: `larg` = lista de meias-larguras ao longo do traço."""
    q = suave(pts, n) if curva else [np.array(p, float) for p in pts]; m = len(q); e, d = [], []
    for i, p in enumerate(q):
        t = q[min(i + 1, m - 1)] - q[max(i - 1, 0)]; t = t / (np.linalg.norm(t) or 1); k = np.interp(i / (m - 1), np.linspace(0, 1, len(larg)), larg); u = np.array([-t[1], t[0]])
        e.append(p + u * k); d.append(p - u * k)
    g = [Polygon([e[i], e[i + 1], d[i + 1], d[i]]).buffer(.05) for i in range(m - 1)] + [Point(q[i]).buffer(np.interp(i / (m - 1), np.linspace(0, 1, len(larg)), larg)) for i in range(0, m, 3)]
    return U([x for x in g if not x.is_empty])


def folha(p, ang, comp, larg):
    """Folha ou grão: bico nas duas pontas."""
    g = cheio("M0 0 C1 -0.25 0.9 -0.7 0 -1 C-0.9 -0.7 -1 -0.25 0 0 Z"); return A.translate(A.rotate(A.scale(g, larg, comp, origin=(0, 0)), ang, origin=(0, 0)), *p)


def chama(p, alt, larg=.36, pende=.0):
    g = cheio("M0 0 C0.62 0 0.62 -0.34 0.42 -0.52 C0.26 -0.68 0.10 -0.80 0.06 -1 C-0.06 -0.84 -0.20 -0.74 -0.36 -0.56 C-0.62 -0.30 -0.56 0 0 0 Z"); g = A.scale(g, larg * alt * 1.3, alt, origin=(0, 0)); return A.translate(A.skew(g, pende, 0, origin=(0, 0)), *p)


# ---- cada emblema: (silhueta, relevo por cima). O relevo fica mais alto e é o que apanha a luz.
def necromante():
    c = par(cheio("M0 -46 C36 -47 58 -24 57 5 C56 17 53 22 46 27 C44 34 38 37 32 38 C31 48 31 56 28 66 C24 72 14 75 0 75 Z"))
    olho = par(cheio("M9 19 C9 9 20 -1 33 -3 C43 -3 43 14 35 22 C27 29 12 28 9 19 Z")); nariz = par(cheio("M0 25 C4 29 9 40 7 45 C4 46 2 43 0 41 Z"))
    dente = U([box(x - 1.5, 55, x + 1.5, 80) for x in (-19, -9.5, 0, 9.5, 19)])
    f = U([chama((0, -51), 52, .30), chama((-31, -44), 34, .32, 8), chama((31, -44), 34, .32, -8)])
    c = c.difference(U([olho, nariz, dente])); testa = par(cheio("M0 -38 C27 -39 48 -22 49 -1 C38 -13 20 -10 9 1 C6 3 3 3 0 2 Z"))
    g = [U([c, f]), U([testa, par(cheio("M20 33 C34 32 44 26 50 16 C49 27 42 31 33 34 C28 36 24 37 20 33 Z")), U([box(x - 2.6, 59, x + 2.6, 71) for x in (-14.2, -4.8, 4.8, 14.2)]), A.scale(f, .55, .62)])]
    return tuple(A.scale(x, 1.12, 1.12, origin=(0, 0)) for x in g)


def cavaleiro():
    e = par(cheio("M0 -60 C14 -52 34 -50 54 -56 C60 -10 48 44 0 92 Z")); fora = e.difference(e.buffer(-6.5)); dentro = e.buffer(-10.5)
    lan = lambda s: A.rotate(U([box(-3.2, -84, 3.2, 104), folha((0, -80), 0, 36, 8.5), box(-8, -86, 8, -81)]), 40 * s, origin=(0, 14))
    l2 = U([lan(1), lan(-1)]).difference(e.buffer(4.5))
    esp = U([Polygon([(-5.5, -22), (5.5, -22), (4.2, 58), (0, 68), (-4.2, 58)]), traco([(-22, -19), (0, -24), (22, -19)], [3, 4, 3]), box(-3, -40, 3, -22), Point(0, -42).buffer(5.4)])
    return U([fora, dentro.difference(esp.buffer(4)), esp, l2]), U([fora.buffer(-1.6), esp.buffer(-1.4)])


def aguas():
    farpa = lambda x, y, k=1: Polygon([(x, y - 30 * k), (x + 10 * k, y - 4 * k), (x + 3.4, y - 7 * k), (x + 3.4, y + 4), (x - 3.4, y + 4), (x - 3.4, y - 7 * k), (x - 10 * k, y - 4 * k)])
    t = U([box(-4, -72, 4, 96), farpa(0, -68, 1.05), farpa(40, -58, .95), farpa(-40, -58, .95), traco([(-40, -56), (-39, -34), (-24, -18), (0, -14), (24, -18), (39, -34), (40, -56)], [3.6, 4.4, 5.2, 5.6, 5.2, 4.4, 3.6]), Point(0, -14).buffer(8)])
    # duas ondas que rebentam para dentro, uma de cada lado do cabo
    onda = traco([(98, 66), (86, 34), (58, 14), (32, 24), (26, 45), (40, 58), (53, 48), (47, 38)], [8, 9.5, 9, 7, 5.6, 4.6, 3.6, 2.4], 14)
    base = traco([(98, 80), (74, 66), (48, 74), (24, 82), (9, 76)], [3, 5.2, 5, 4, 1.4], 12); o = U([onda, base])
    return U([t, o, espelho(o)]), U([t.buffer(-2), onda.buffer(-3), espelho(onda.buffer(-3))])


def fogo():
    f = cheio("M8 -100 C10 -74 34 -58 48 -34 C58 -46 57 -56 54 -68 C74 -44 80 -8 72 26 C64 64 36 92 0 92 C-38 92 -68 64 -72 24 C-74 0 -64 -22 -46 -44 C-45 -30 -41 -22 -32 -16 C-34 -52 -14 -72 8 -100 Z")
    dentro = cheio("M4 -46 C8 -28 30 -14 38 10 C46 36 32 74 0 76 C-32 74 -48 44 -40 16 C-36 24 -30 30 -23 32 C-24 4 -8 -18 4 -46 Z")
    chave = U([Point(0, 30).buffer(13.5), Polygon([(-6.5, 36), (6.5, 36), (12, 67), (-12, 67)])]); lume = f.difference(dentro.buffer(4.5))
    return U([lume, dentro.difference(chave)]), U([lume.buffer(-3.2), dentro.buffer(-4).difference(chave.buffer(4.5))])


def clerigo():
    pag = cheio("M4 34 C22 20 54 17 92 26 L92 76 C54 67 24 70 4 86 Z"); capa = cheio("M2 92 C24 76 56 73 98 82 L98 89 C56 81 26 84 2 100 Z")
    risc = U([Polygon([(x, y0), (x + 4, y0 - .4), (x + 4, y0 + 20), (x, y0 + 20.4)]) for x, y0 in ((26, 38), (36, 35), (46, 33.6), (56, 33.4))] + [traco([(20, 58), (66, 34)], [2.1, 2.1], curva=False), traco([(76, 38), (84, 39.5)], [2, 2], curva=False), traco([(76, 50), (84, 51.5)], [2, 2], curva=False), traco([(30, 66), (84, 63)], [1.7, 1.7], curva=False)])
    grao = [folha((0, -66), 0, 32, 10)]
    for i, y in enumerate((-50, -31, -12, 7)): grao += [folha((3, y + 6), 33, 31, 9.4), folha((-3, y + 6), -33, 31, 9.4)]
    aresta = [traco([(s * 14, y), (s * 40, y - 42)], [1.5, .5], curva=False) for s in (1, -1) for y in (-40, -21, -2)]
    e = U(grao + aresta + [box(-3, -60, 3, 34)])
    return U([par(U([pag.difference(risc), capa])), e]), U([par(pag.difference(risc.buffer(2)).buffer(-3)), U([g.buffer(-2.2) for g in grao])])


def cacador():
    g = [traco([(9, 60), (24, 44), (50, 28), (68, -2), (66, -42), (46, -82)], [7.4, 7, 6.6, 6, 4.8, .8], 14)]
    for pts, w in (([(38, 36), (34, 16), (22, 0)], [5, 4, .7]), ([(62, 14), (48, -4), (38, -28)], [5, 4.2, .7]), ([(69, -22), (54, -36), (30, -62)], [4.6, 3.8, .7]), ([(66, 8), (84, -10), (92, -36)], [4.8, 3.8, .7]), ([(66, -34), (80, -52), (80, -76)], [4.2, 3.2, .7])): g.append(traco(pts, w, 12))
    ar = par(U(g)); coroa = traco([(-16, 64), (0, 56), (16, 64)], [5, 6.4, 5])
    fl = U([box(-3, -70, 3, 96), Polygon([(0, -102), (13, -62), (3, -69), (-3, -69), (-13, -62)])] + [par(Polygon([(2, y), (15, y + 9), (15, y + 19), (2, y + 10)])) for y in (64, 77)])
    ar = U([ar, coroa]).difference(fl.buffer(3.4))
    return U([ar, fl]), U([ar.buffer(-2.4), fl.buffer(-1.4)])


def clara(q, t=.38):
    """A luz para letra e traço fino: a mesma cor com branco."""
    if q == "fogo": return "#FF6B57"          # com branco ficava cor-de-rosa
    c = [int(LUZ[q][i:i + 2], 16) for i in (1, 3, 5)]; return "#%02X%02X%02X" % tuple(round(v + (255 - v) * t) for v in c)


def linear(cor):
    """'#rrggbb' -> cor linear, como o Blender a quer."""
    return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)))


def emblema(q): return globals()[q]()


def svg(g):
    """Forma -> atributo d de um path svg (regra evenodd)."""
    s = ""
    for p in (g.geoms if hasattr(g, "geoms") else [g]):
        if p.geom_type != "Polygon": continue
        for an in [p.exterior, *p.interiors]: s += "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in list(an.simplify(.12).coords)[:-1]) + "Z"
    return s


if __name__ == "__main__":
    T = os.environ["NOVA_TMP"]
    h = "<body style='margin:0;background:#191614;display:grid;grid-template-columns:repeat(6,250px);width:1500px;color:#ddd;font:16px sans-serif;text-align:center'>"
    for q in CLASSES: s, r = emblema(q); h += f"<div><svg width=240 height=240 viewBox='-112 -112 224 224'><path fill-rule=evenodd fill='#8d8678' d='{svg(s)}'/><path fill-rule=evenodd fill='#efe4c8' d='{svg(r)}'/></svg></div>"
    for t in (64, 32):
        for q in CLASSES: h += f"<div><svg width={t} height={t} viewBox='-112 -112 224 224'><path fill-rule=evenodd fill='{LUZ[q]}' d='{svg(emblema(q)[0])}'/></svg></div>"
    open(T + "/emblemas.html", "w").write(h)
    import json; open(os.path.dirname(os.path.abspath(__file__)) + "/classes.js", "w").write("// feito por emblemas.py: não editar\nconst K=" + json.dumps({q: dict(nome=NOME[q], luz=LUZ[q], clara=clara(q), emb=svg(emblema(q)[0])) for q in CLASSES}, ensure_ascii=False) + ";\n")
