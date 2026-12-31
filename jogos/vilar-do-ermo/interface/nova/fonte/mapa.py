"""O mapa do vale em cima da mesa da cripta. python3 mapa.py [rascunho]
Câmera ortogonal inclinada 20 graus: o que é alto (vela, lacre) mostra-se de pé, e a folha continua direita."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from figuras import *
R_ = "rascunho" in sys.argv; INC = math.radians(35); CI = math.cos(INC)
FOLHA = (34, 66, 826, 544)       # x0, y0, largura, altura na tela
LW, LH, K, MG = 2624, 1728, 6.4, 96


def tela(x, a):
    """metros do vale -> píxeis da tela"""
    u, v = (MG + x * K) / LW, (MG + (240 - a) * K) / LH; return FOLHA[0] + u * FOLHA[2], FOLHA[1] + v * FOLHA[3]


def M3(x, y, z=0.0):
    """píxel da tela -> ponto no tampo (compensa a inclinação)"""
    return Vector(((x - 640) / 100, (296 - y) / 100 / CI, z))


def disco(cx, cy, r, alt, mat, sem=0, pingo=0.10, z=0.0):
    r0 = random.Random(sem); fs = [r0.uniform(0, 6.28) for _ in range(5)]; n = 96; v, f = [], []; c = M3(cx, cy, z)
    prof = [(1.0, 0.0), (1.02, alt * .35), (0.97, alt * .75), (0.88, alt), (0.80, alt * .97), (0.74, alt * .70), (0.40, alt * .66), (0.0, alt * .66)]
    for i in range(n):
        a = 2 * math.pi * i / n; e = 1 + pingo * (math.sin(2 * a + fs[0]) * .45 + math.sin(3 * a + fs[1]) * .4 + math.sin(7 * a + fs[2]) * .25 + math.sin(12 * a + fs[3]) * .1)
        for q, z_ in prof: k = q * (e if q > .85 else 1); v.append(c + Vector((math.cos(a) * r * k, math.sin(a) * r * k, z_)))
    m = len(prof)
    for i in range(n):
        for j in range(m - 1): q = (i + 1) % n; f.append((i * m + j, q * m + j, q * m + j + 1, i * m + j + 1))
    return malha("lacre", v, f, mat)


def emblema(cx, cy, s, formas, mat, z, alt=0.06):
    for g in formas:
        o = chapa(Polygon([(640 + x * s, 296 + y * s) for x, y in g]), 0, alt, alt * .45, mat, 4); o.location = M3(cx, cy, z + alt / 2)


TORRE = [[(-9, 13), (-7, -4), (-11, -4), (-11, -13), (-6.5, -13), (-6.5, -9), (-2.4, -9), (-2.4, -13), (2.4, -13), (2.4, -9), (6.5, -9), (6.5, -13), (11, -13), (11, -4), (7, -4), (9, 13), (3, 13), (3, 6), (0, 3), (-3, 6), (-3, 13)]]
CRUZ = [[(-2.6, 13), (-2.6, -3), (-9, -3), (-9, -8), (-2.6, -8), (-2.6, -14), (2.6, -14), (2.6, -8), (9, -8), (9, -3), (2.6, -3), (2.6, 13)]]

if __name__ == "__main__":
    s = limpar(20 if R_ else 26, escala=1 if R_ else 2, transparente=False, camera=False)
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 12.8; o = bpy.data.objects.new("c", c); o.location = Vector((0, -math.sin(INC), math.cos(INC))) * 20; o.rotation_euler = (INC, 0, 0); s.collection.objects.link(o); s.camera = o
    # tampo: tábuas grossas, com folga
    r0 = random.Random(4); y = -5.2
    while y < 5.5:
        h = r0.uniform(1.25, 1.7); b = Polygon([(640 - 1300, 296 - (y + h) * 100), (640 + 1300, 296 - (y + h) * 100), (640 + 1300, 296 - y * 100), (640 - 1300, 296 - y * 100)]).buffer(-1.6)
        m = m_foto("tabua%.1f" % y, "wood_table_worn", 0.13, (0.50, 0.44, 0.40), 1.0, 1.1, 1.0, 0.05, sat=0.55, val=r0.uniform(0.52, 0.75), sujo=0.9)
        t = chapa(b, -0.42 + r0.uniform(-.015, .015), 0.4, 0.04, m); t.location.x += r0.uniform(-3, 3); y += h
    # folha de pergaminho: enrola nos cantos e ondula
    k = N("pergaminho"); im = k.t.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(RAIZ + "/mapa_tinta.png"); im.interpolation = "Cubic"; tc = k.t.nodes.new("ShaderNodeTexCoord"); k.t.links.new(tc.outputs["UV"], im.inputs[0])
    man = k.ruido(0.55, 8, 0.65, dist=0.6); fino = k.ruido(14, 8, 0.7); xyz = k.t.nodes.new("ShaderNodeSeparateXYZ"); k.t.links.new(tc.outputs["UV"], xyz.inputs[0])
    bx = k.conta("MINIMUM", xyz.outputs["X"], k.conta("SUBTRACT", 1.0, xyz.outputs["X"])); by = k.conta("MULTIPLY", k.conta("MINIMUM", xyz.outputs["Y"], k.conta("SUBTRACT", 1.0, xyz.outputs["Y"])), 0.66)
    beira = k.conta("ADD", k.conta("MINIMUM", bx, by), k.conta("MULTIPLY", k.conta("SUBTRACT", k.ruido(1.6, 8, 0.7), 0.5), 0.10))
    cor = k.mistura(k.rampa(man, (0.38, 0.0), (0.66, 0.8)), im.outputs[0], k.mistura(1.0, im.outputs[0], (0.62, 0.45, 0.28), "MULTIPLY")); cor = k.mistura(k.rampa(fino, (0.35, 0.22), (0.6, 0.0)), cor, k.mistura(1.0, cor, (0.5, 0.36, 0.22), "MULTIPLY"))
    cor = k.mistura(k.rampa(beira, (0.0, 0.92), (0.035, 0.5), (0.11, 0.0)), cor, k.mistura(1.0, cor, (0.22, 0.12, 0.06), "MULTIPLY"))
    cor = k.mistura(1.0, cor, (0.96, 0.93, 0.88), "MULTIPLY")
    k.poe(cor=cor, rug=0.72, nrm=k.relevo(fino, 0.35, 0.02, k.relevo(k.ruido(2.2, 6, 0.6, dist=1.0), 0.45, 0.06)), espec=0.3)
    nx, ny = 150, 96; v, f, uv = [], [], []; q0 = random.Random(9); fs = [q0.uniform(0, 6.28) for _ in range(8)]
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, w = i / nx, j / ny; dx = 0.0022 * (math.sin(w * 47 + fs[0]) + math.sin(w * 113 + fs[1]) * .7) * (1 if i in (0, nx) else 0); dy = 0.003 * (math.sin(u * 61 + fs[2]) + math.sin(u * 137 + fs[3]) * .7) * (1 if j in (0, ny) else 0)
            p = M3(FOLHA[0] + (u + dx) * FOLHA[2], FOLHA[1] + (1 - w + dy) * FOLHA[3]); z = 0.05 + 0.028 * math.sin(u * 9 + fs[4]) * math.sin(w * 6 + fs[5]) + 0.02 * math.sin(u * 4 - w * 7 + fs[6])
            for (cu, cw, h_, r_) in ((1, 1, 0.75, 0.13), (1, 0, 0.55, 0.12), (0, 0, 0.5, 0.10), (0, 1, 0.12, 0.10)):
                d = max(0, 1 - math.hypot(u - cu, (w - cw) * .66) / r_); z += h_ * d ** 1.8; p.x -= (1 if cu else -1) * 0.28 * h_ * d ** 2; p.y -= (1 if cw else -1) * 0.25 * h_ * d ** 2
            p.z = z; v.append(p); uv.append((u, w))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    pg = malha("folha", v, f, k.m); ul = pg.data.uv_layers.new()
    for l in pg.data.loops: ul.data[l.index].uv = uv[l.vertex_index]
    # estado do vale: o Casal já é dele; Vilar escolhida; Pedralva por vencer
    verm = m_cera("lacre_vermelho", (0.20, 0.007, 0.007), (0.36, 0.016, 0.014)); neg = m_cera("lacre_negro", (0.008, 0.010, 0.010), (0.028, 0.034, 0.032)); fe, ltz = m_ferro("f", 1.5), m_latao()
    casal, vilar, pedr, rom = tela(80, 55), tela(270, 140), tela(95, 180), tela(180, 25)
    disco(*pedr, 0.38, 0.15, verm, 3); emblema(*pedr, 1.55, TORRE, verm, 0.09)
    disco(*vilar, 0.45, 0.17, verm, 6); emblema(*vilar, 1.8, TORRE, verm, 0.10)
    disco(*casal, 0.40, 0.14, neg, 8); emblema(casal[0] - 9, casal[1], 1.3, TORRE, neg, 0.085)
    disco(*rom, 0.40, 0.14, neg, 11); emblema(rom[0] - 9, rom[1], 1.3, CRUZ, neg, 0.085)
    mc = m_cera_clara(luzd=0.5)
    for (x, y), h in ((casal, 0.34), (rom, 0.48)): vela(M3(x + 22, y + 2, 0.12), 0.085, h, mc, int(x), VERDE, luzw=5, corluz=(0.08, 0.9, 0.55), alt_chama=0.34)
    # linha vermelha: o caminho até a fortaleza escolhida, presa com pregos
    fio = m_foto("fio", "velour_velvet", 2.0, val=0.5); cam = suave([tela(*p) for p in ((186, 32), (235, 55), (268, 81), (270, 104), (270, 128))], 16)
    tubo([M3(x, y, 0.115 + 0.03 * math.sin(i * .5)) for i, (x, y) in enumerate(cam)], 0.030, fio, 8)
    for p in ((235, 55), (270, 100)): x, y = tela(*p); torno([(0, 0.17), (0.045, 0.155), (0.075, 0.11), (0.08, 0.07), (0.03, 0.06), (0.02, 0.0)], M3(x, y, 0.08), fe, 24)
    # lugares: pregos de latão; os feitos, com a cabeça queimada de cera preta
    import json
    for l in json.load(open(JOGO + "dados/locais.json"))["fatia_2"]["lugares"]:
        x, y = tela(l["x"], l["avanco"]); feito = l["dono"] == "casal_do_souto"
        if feito: disco(x + 26, y - 4, 0.12, 0.06, neg, 5, 0.12, 0.05)
        torno([(0, 0.15), (0.04, 0.135), (0.065, 0.10), (0.07, 0.06), (0.03, 0.05), (0.02, 0.0)], M3(x + 26, y - 4, 0.10 if feito else 0.06), neg if feito else ltz, 24)
    # a Maré dos mortos: o pergaminho arde por baixo, em verde
    mx, my = tela(222, 176); k2 = N("mare"); nz = k2.ruido(2.4, 9, 0.75, dist=1.5); g = k2.t.nodes.new("ShaderNodeVectorMath"); g.operation = "DISTANCE"; k2.liga(k2.co(), g.inputs[0]); g.inputs[1].default_value = M3(mx, my, 0.1)
    d = k2.conta("ADD", g.outputs["Value"], k2.conta("MULTIPLY", k2.conta("SUBTRACT", nz, 0.5), 0.55)); al = k2.rampa(d, (0.0, 0.50), (0.33, 0.62), (0.42, 1.0), (0.50, 0.75), (0.60, 0.0)); br = k2.rampa(d, (0.0, (0.006, 0.05, 0.035)), (0.36, (0.01, 0.12, 0.08)), (0.44, (0.30, 1.0, 0.68)), (0.50, (0.02, 0.16, 0.10)), (0.6, (0, 0, 0)))
    k2.poe(cor=(0.004, 0.012, 0.009), rug=0.5, brilho=br, forca=2.2, alfa=al); n = 60; v = [M3(mx, my, 0.115)] + [M3(mx, my, 0.115) + Vector((0.8 * math.cos(a), 0.8 * math.sin(a), 0.0)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; malha("mare", v, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], k2.m)
    luz("POINT", M3(mx, my, 0.5), forca=4, cor=(0.1, 0.9, 0.55), tam=0.3)
    # o que está na mesa: velas, tinteiro, crânio a segurar a folha
    vela(M3(938, 118), 0.17, 0.62, m_cera_clara(luzd=1.2), 21, luzw=0, alt_chama=0.5); vela(M3(988, 84), 0.13, 0.36, m_cera_clara("c2", 1.2), 4, alt_chama=0.42); disco(938, 120, 0.33, 0.05, m_cera_clara("poca"), 2)
    luz("POINT", M3(944, 118, 1.2), forca=48, cor=(1.0, 0.60, 0.30), tam=0.12)
    lo, la = lacaio(); cr = centrar(parte(lo, ["Head"]), 1.0); lo.hide_render = la.hide_render = True; cr.materials.clear(); cr.materials.append(m_osso("osso_mesa", 0.85, 1.0))
    q = bpy.data.objects.new("cr", cr); s.collection.objects.link(q); q.matrix_world = Matrix.Translation(M3(60, 580, 0.42)) @ Matrix.Rotation(math.radians(38), 4, "Z") @ Matrix.Rotation(math.radians(-24), 4, "X") @ Matrix.Scale(0.95, 4)
    mundo(0.06, cor=(0.4, 0.5, 0.65)); luz("AREA", (-7.5, 6.0, 7.5), (-0.8, 0, 0), 1250, (1.0, 0.86, 0.68), 1.2); luz("AREA", (7, -4, 5), (0, 0, 0), 60, (0.45, 0.62, 1.0), 2.5)
    render(RAIZ + ("/mapa_r.png" if R_ else "/mapa_cena.png"))
