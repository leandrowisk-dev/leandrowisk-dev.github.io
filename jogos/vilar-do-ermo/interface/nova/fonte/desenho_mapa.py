"""O mapa a tinta, tirado das medidas do jogo (mundo.json e locais.json). Escreve desenho_mapa.svg."""
import json, math, random, os
D = "/home/user/leandrowisk-dev.github.io/jogos/vilar-do-ermo/projeto/dados/"
mundo = json.load(open(D + "mundo.json"))["regioes"][0]; loc = json.load(open(D + "locais.json"))["fatia_2"]
K, MG = 6.4, 96; LW, LH = 380 * K + 2 * MG, 240 * K + 2 * MG
def T(x, a): return MG + x * K, MG + (240 - a) * K
r = random.Random(12); o = []; TINTA = "#2a180b"
def lin(pts, w=2.6, op=0.9, fill="none", cor=TINTA, extra=""): o.append(f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}" fill="{fill}" stroke="{cor}" stroke-width="{w}" opacity="{op}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')
def curva(pts, n=14):
    q = [(2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1]), *pts, (2 * pts[-1][0] - pts[-2][0], 2 * pts[-1][1] - pts[-2][1])]; s = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for k in range(n):
            t = k / n; s.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return s + [pts[-1]]
PAPEL = "#cbb48e"
ocup = []
def livre(x, y, d): return all(math.hypot(x - a, y - b) > c + d for a, b, c in ocup)
centros = {l["id"]: T(l["centro"]["x"], l["centro"]["avanco"]) for l in mundo["lugares"]}
rm = T(180, 25)
for k, (x, y) in centros.items(): ocup.append((x, y, {"casal_do_souto": 130, "vilar_do_ermo": 200, "pedralva": 235}[k]))
ocup.append((*rm, 150))
for l in loc["lugares"]: ocup.append((*T(l["x"], l["avanco"]), 100)); ocup.append((T(l["x"], l["avanco"])[0], T(l["x"], l["avanco"])[1] + 95, 110))
estr = [curva([T(*p) for p in e["pontos"]]) for e in mundo["estradas"]]; estr.append(curva([T(108, 55), T(95, 60), T(80, 83)])); estr.append(curva([T(270, 105), T(268, 125), T(240, 140), T(210, 145)])); estr.append(curva([T(95, 135), T(95, 150)]))
for e in estr:
    for p in e[::4]: ocup.append((*p, 26))
rio = curva([T(-12, 107), T(40, 101), T(95, 105), T(140, 96), T(180, 98), T(230, 104), T(270, 100), T(325, 95), T(392, 102)], 20)
for p in rio[::3]: ocup.append((*p, 52))
# rio: aguada, margens e veios
def desl(l, d):
    s = []
    for i, p in enumerate(l):
        a, b = l[max(0, i - 1)], l[min(len(l) - 1, i + 1)]; n = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; s.append((p[0] - (b[1] - a[1]) / n * d, p[1] + (b[0] - a[0]) / n * d))
    return s
w = [30 + 5 * math.sin(i * 0.33) for i in range(len(rio))]
m1 = [desl(rio, -w[i])[i] for i in range(len(rio))]; m2 = [desl(rio, w[i] * 0.95)[i] for i in range(len(rio))]
o.append(f'<path d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in m1 + m2[::-1])}Z" fill="#4d6a68" opacity=".5"/>'); lin(m1, 4.4); lin(m2, 3.2)
for d in (-19, -9, 1, 10, 19):
    l = desl(rio, d); i = r.randrange(6)
    while i < len(l) - 8: n = r.randint(4, 15); lin(l[i:i + n], 1.7, 0.55); i += n + r.randint(4, 11)
# estradas: duas linhas e o pó entre elas
for e in estr: lin(e, 17, 1, cor="#b59c72"); 
for e in estr:
    for d in (-8, 8):
        l = desl(e, d); i = 0
        while i < len(l) - 1: n = r.randint(3, 7); lin(l[i:i + n + 1], 2.4, 0.8); i += n + 1
def serra(x, y, w, h):
    n = 9; pts = []; pk = r.uniform(0.38, 0.56)
    for i in range(n + 1):
        t = i / n; b = (t / pk) if t < pk else (1 - t) / (1 - pk); pts.append((x + (t - 0.5) * w, y - h * b ** 1.15 + r.uniform(-.05, .05) * h * (0 < i < n)))
    o.append(f'<path d="M{" L".join(f"{a:.1f} {b:.1f}" for a, b in pts)}Z" fill="{PAPEL}" stroke="none"/>'); lin(pts, 3.6)
    c = max(range(n + 1), key=lambda i: -pts[i][1]); px, py = pts[c]
    for i in range(15):
        t = (i + 0.6) / 15.5; j = c + (n - c) * t; a = pts[int(j)]; b = pts[min(n, int(j) + 1)]; f = j - int(j); sx, sy = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f; L = (y - sy) * r.uniform(.45, .92); lin([(sx, sy), (sx - L * .18, sy + L * .5), (sx - L * .30, sy + L)], 2.0, .72)
    for i in range(3): t = r.uniform(.15, .8); a = pts[int(c * t)]; L = (y - a[1]) * .35; lin([a, (a[0] + 5, a[1] + L)], 1.6, .5)
def arvore(x, y, s):
    p = []
    for i in range(15): a = math.pi * 2 * i / 15; q = s * (1 + .17 * math.sin(i * 2.4) + r.uniform(-.09, .09)); p.append((x + math.cos(a) * q, y - s * 1.0 + math.sin(a) * q * .86))
    lin([(x, y + s * .5), (x, y - s * .2)], 3); o.append(f'<path d="M{" L".join(f"{a:.1f} {b:.1f}" for a, b in p)}Z" fill="{PAPEL}" stroke="{TINTA}" stroke-width="2.3"/>')
    for i in range(5): a = -.6 + i * .42; lin([(x + math.cos(a) * s * .85, y - s + math.sin(a) * s * .7), (x + math.cos(a) * s * .85 - s * .42, y - s + math.sin(a) * s * .7 + s * .26)], 1.7, .7)
itens = []
for _ in range(900):
    x, a = r.uniform(4, 376), r.uniform(206, 224)
    if r.random() < .75 and livre(*T(x, a), 60): itens.append((T(x, a)[1], "s", *T(x, a), r.uniform(120, 200), r.uniform(70, 125))); ocup.append((*T(x, a), 44))
for _ in range(500):
    x, a = r.uniform(334, 376), r.uniform(135, 206)
    if livre(*T(x, a), 60): itens.append((T(x, a)[1], "s", *T(x, a), r.uniform(100, 165), r.uniform(60, 100))); ocup.append((*T(x, a), 46))
for _ in range(500):
    x, a = r.uniform(4, 40), r.uniform(118, 206)
    if livre(*T(x, a), 60): itens.append((T(x, a)[1], "s", *T(x, a), r.uniform(100, 150), r.uniform(50, 90))); ocup.append((*T(x, a), 46))
def espalha(n, x0, x1, a0, a1, d, s0, s1):
    for _ in range(n):
        x, a = r.uniform(x0, x1), r.uniform(a0, a1)
        if livre(*T(x, a), d): itens.append((T(x, a)[1], "a", *T(x, a), r.uniform(s0, s1))); ocup.append((*T(x, a), d * .62))
espalha(1500, 222, 376, 4, 88, 26, 15, 23); espalha(260, 118, 330, 112, 200, 34, 14, 20); espalha(300, 4, 215, 3, 92, 40, 13, 18)
for it in sorted(itens): (serra if it[1] == "s" else arvore)(*it[2:])
# searas: regos de centeio perto do Casal
for (x, a, w_, h_, g) in ((30, 82, 26, 13, -.2), (22, 32, 26, 15, .25), (124, 74, 20, 11, .1), (140, 18, 20, 9, -.1)):
    cx, cy = T(x, a); c, s = math.cos(g), math.sin(g); q = lambda u, v: (cx + (u * c - v * s) * K, cy + (u * s + v * c) * K); W, H = w_ / 2, h_ / 2
    lin([q(-W, -H), q(W, -H), q(W, H), q(-W, H), q(-W, -H)], 2.2, .8)
    for i in range(1, 9):
        v = -H + h_ * i / 9
        for j in range(13): u = -W + w_ * (j + .5) / 13; lin([q(u - .55, v), q(u + .35, v - .75)], 1.7, .62)
def casa(x, y, w, h, f=1, torre=False):
    L = w * .62 * f; th = h * .95
    o.append(f'<path d="M{x} {y}V{y - h}l{w * .5} {-th}l{w * .5} {th}V{y}Z" fill="{PAPEL}" stroke="{TINTA}" stroke-width="2.7" stroke-linejoin="round"/>')
    o.append(f'<path d="M{x + w} {y}V{y - h}l{-w * .5} {-th}h{L + w * .5}l{w * .5} {th}V{y}Z" fill="#8a4b2c" fill-opacity=".62" stroke="{TINTA}" stroke-width="2.7" stroke-linejoin="round"/>')
    o.append(f'<path d="M{x + w} {y}V{y - h}h{L + w * .5}V{y}Z" fill="{PAPEL}" stroke="{TINTA}" stroke-width="2.4"/>')
    for i in range(3): lin([(x + w + 4 + i * 7, y - h + 3), (x + w + 4 + i * 7, y - 3)], 1.5, .55)
    o.append(f'<path d="M{x + w * .36} {y}v{-h * .6}h{w * .28}v{h * .6}Z" fill="{TINTA}"/>')
def igreja(x, y, s): 
    casa(x, y, 30 * s, 30 * s, 1.5); o.append(f'<path d="M{x - 24 * s} {y}V{y - 72 * s}l{13 * s} {-26 * s}l{13 * s} {26 * s}V{y}Z" fill="{PAPEL}" stroke="{TINTA}" stroke-width="3"/>'); lin([(x - 11 * s, y - 98 * s), (x - 11 * s, y - 120 * s)], 3); lin([(x - 18 * s, y - 112 * s), (x - 4 * s, y - 112 * s)], 3)
    o.append(f'<path d="M{x - 17 * s} {y - 52 * s}v-{8 * s}a{6 * s} {6 * s} 0 0 1 {12 * s} 0v{8 * s}Z" fill="{TINTA}"/>')
def vila(c, n, rx, ry, seed, buraco=0):
    q = random.Random(seed); ps = []
    for _ in range(4000):
        a, d = q.uniform(0, 6.28), math.sqrt(q.random()); x, y = c[0] + math.cos(a) * d * rx, c[1] + math.sin(a) * d * ry
        if len(ps) < n and math.hypot((x - c[0]) / 1.2, y - c[1]) > buraco and all(abs(x - u) > 58 or abs(y - v) > 36 for u, v in ps): ps.append((x, y))
    for x, y in sorted(ps, key=lambda p: p[1]): casa(x - 26, y + 12, q.uniform(20, 26), q.uniform(15, 21), q.uniform(.8, 1.4))
vila(centros["casal_do_souto"], 6, 120, 78, 3, 52); vila((centros["vilar_do_ermo"][0], centros["vilar_do_ermo"][1] + 6), 17, 185, 112, 5, 58); vila(centros["pedralva"], 30, 225, 158, 8, 58)
igreja(centros["pedralva"][0] + 86, centros["pedralva"][1] - 96, .8); igreja(rm[0] - 4, rm[1] + 34, 1.15)
# ponte
bx, by = T(270, 100); o.append(f'<path d="M{bx - 17} {by - 50}V{by + 48}H{bx + 17}V{by - 50}Z" fill="{PAPEL}" stroke="{TINTA}" stroke-width="3.4"/>')
for i in range(9): lin([(bx - 15, by - 44 + i * 11), (bx + 15, by - 44 + i * 11)], 1.8, .65)
for (x, a) in ((95, 104), (180, 98)):
    cx, cy = T(x, a)
    for i in range(5): o.append(f'<ellipse cx="{cx + r.uniform(-5, 5):.0f}" cy="{cy - 26 + i * 13}" rx="8" ry="4.5" fill="{PAPEL}" stroke="{TINTA}" stroke-width="2"/>')
def sinal(t, x, y):
    if t == "cemiterio":
        for i, (u, v) in enumerate(((-36, 6), (-12, -8), (14, 6), (38, -5))): lin([(x + u, y + v + 14), (x + u, y + v - 24)], 4.4); lin([(x + u - 10, y + v - 11), (x + u + 10, y + v - 11)], 4.4); lin([(x + u - 14, y + v + 15), (x + u + 14, y + v + 15)], 2)
    elif t == "moinho": casa(x - 30, y + 14, 28, 26); [lin([(x + 34 + 19 * math.cos(a), y + 2 + 19 * math.sin(a)), (x + 34 - 19 * math.cos(a), y + 2 - 19 * math.sin(a))], 2.4) for a in (0, .785, 1.57, 2.356)]; o.append(f'<circle cx="{x + 34}" cy="{y + 2}" r="20" fill="none" stroke="{TINTA}" stroke-width="4"/>')
    elif t == "carvoaria": o.append(f'<path d="M{x - 34} {y + 16}Q{x} {y - 48} {x + 34} {y + 16}Z" fill="#6b5236" stroke="{TINTA}" stroke-width="3.4"/>'); lin(curva([(x, y - 18), (x + 10, y - 34), (x - 4, y - 48), (x + 10, y - 64)]), 3, .7)
    elif t == "pedreira":
        for u, v, s in ((-26, 8, 20), (8, 12, 24), (-6, -14, 20), (30, -8, 17)): o.append(f'<path d="M{x + u - s} {y + v}l{s * .4} {-s * .8}l{s} {-s * .1}l{s * .6} {s * .8}l{-s * .5} {s * .5}h{-s}Z" fill="{PAPEL}" stroke="{TINTA}" stroke-width="3"/>'); lin([(x + u + s * .4, y + v - s * .8), (x + u + s * .1, y + v + s * .4)], 2, .7)
    elif t == "anta": o.append(f'<path d="M{x - 40} {y - 16}q38 -20 80 -3l-3 15q-38 -9 -74 2Z" fill="{PAPEL}" stroke="{TINTA}" stroke-width="3.6"/>'); [o.append(f'<path d="M{x + u} {y - 6}l-4 26h15l-1 -27Z" fill="#7a5f40" stroke="{TINTA}" stroke-width="3"/>') for u in (-28, -4, 20)]
    elif t == "ermida": casa(x - 26, y + 16, 26, 24, 1.1); lin([(x - 13, y - 32), (x - 13, y - 52)], 3); lin([(x - 20, y - 44), (x - 6, y - 44)], 3)
    elif t == "arraial":
        for u, v in ((-26, 6), (22, 0), (0, 18)): o.append(f'<path d="M{x + u - 24} {y + v}l24 -36l24 36Z" fill="{PAPEL}" stroke="{TINTA}" stroke-width="3.2"/>'); o.append(f'<path d="M{x + u - 7} {y + v}l7 -26l7 26Z" fill="{TINTA}"/>')
for l in loc["lugares"]: sinal(l["tipo"], *T(l["x"], l["avanco"]))
# moldura, título e rosa
for d, w_ in ((30, 6), (42, 2.2), (62, 2.2)): o.append(f'<rect x="{d}" y="{d}" width="{LW - 2 * d}" height="{LH - 2 * d}" fill="none" stroke="{TINTA}" stroke-width="{w_}" opacity=".85"/>')
n = 76
for i in range(n):
    if i % 2: o.append(f'<rect x="{42 + (LW - 84) * i / n:.1f}" y="42" width="{(LW - 84) / n:.1f}" height="20" fill="{TINTA}" opacity=".8"/><rect x="{42 + (LW - 84) * i / n:.1f}" y="{LH - 62}" width="{(LW - 84) / n:.1f}" height="20" fill="{TINTA}" opacity=".8"/>')
n = 48
for i in range(n):
    if i % 2: o.append(f'<rect y="{42 + (LH - 84) * i / n:.1f}" x="42" height="{(LH - 84) / n:.1f}" width="20" fill="{TINTA}" opacity=".8"/><rect y="{42 + (LH - 84) * i / n:.1f}" x="{LW - 62}" height="{(LH - 84) / n:.1f}" width="20" fill="{TINTA}" opacity=".8"/>')
cx, cy = T(346, 52); o.append(f'<circle cx="{cx}" cy="{cy}" r="112" fill="{PAPEL}" opacity=".9"/><circle cx="{cx}" cy="{cy}" r="74" fill="none" stroke="{TINTA}" stroke-width="3"/><circle cx="{cx}" cy="{cy}" r="66" fill="none" stroke="{TINTA}" stroke-width="1.6"/>')
for i in range(8):
    a = math.pi / 4 * i - math.pi / 2; R = 100 if i % 2 == 0 else 60; e = .30; p = (cx + R * math.cos(a), cy + R * math.sin(a))
    for s, f in ((1, TINTA), (-1, PAPEL)): b = (cx + 20 * math.cos(a + s * math.pi / 4 * 1), cy + 20 * math.sin(a + s * math.pi / 4)); o.append(f'<path d="M{cx} {cy}L{b[0]:.1f} {b[1]:.1f}L{p[0]:.1f} {p[1]:.1f}Z" fill="{f}" stroke="{TINTA}" stroke-width="2"/>')
def nome(t, x, y, s=54, anc="middle", cor=TINTA): o.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{s}" text-anchor="{anc}" stroke="{PAPEL}" stroke-width="12" stroke-linejoin="round" opacity=".92">{t}</text><text x="{x:.0f}" y="{y:.0f}" font-size="{s}" text-anchor="{anc}" fill="{cor}">{t}</text>')
desv = {"pedreira_da_ponte": (-52, 84), "arraial_da_vigia": (92, 88), "carvoaria_do_cepo": (0, 74)}
for l in []: x, y = T(l["x"], l["avanco"]); d = desv.get(l["id"], (0, 78)); nome(l["nome"], x + d[0], y + d[1])
#nome("Rio do Ermo", T(38, 90)[0], T(38, 90)[1] + 12, 44, cor="#2f4a4a")
svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{LW:.0f}" height="{LH:.0f}" viewBox="0 0 {LW:.0f} {LH:.0f}"><defs><style>@font-face{{font-family:Fell;src:url(letras/IMFellDPSC.ttf)}}text{{font-family:Fell}}</style>
<filter id="pena" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".035" numOctaves="3" seed="4" result="t"/><feDisplacementMap in="SourceGraphic" in2="t" scale="7" result="a"/><feTurbulence type="fractalNoise" baseFrequency=".5" numOctaves="2" seed="9" result="u"/><feDisplacementMap in="a" in2="u" scale="3.2" result="b"/></filter></defs>
<rect width="100%" height="100%" fill="{PAPEL}"/><g filter="url(#pena)">{"".join(o)}</g></svg>'''
AQ = os.path.dirname(os.path.abspath(__file__)); open(AQ + "/desenho_mapa.svg", "w").write(svg); open(AQ + "/desenho_mapa.html", "w").write(f"<meta charset=utf8><style>body{{margin:0}}</style>{svg}"); print(int(LW), int(LH))
