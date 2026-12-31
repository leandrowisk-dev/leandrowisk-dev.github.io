"""O mapa para o motor: a mesa com o pergaminho sem marca nenhuma, e os lacres e pregos soltos, com a sombra que fazem.
python3 motor/mapa.py fundo|canto|missoes|pecas   -> $NOVA_TMP/motor/mapa_fundo.png (1280 x 960: numa tela alta vê-se mais mesa) e mapa_pecas.png
Quem põe as marcas é o jogo (`mundo/folha_do_mapa.gd`), nas mesmas contas de `fonte/mapa.py`. A tinta é $NOVA_TMP/mapa_tinta.png, de
`fonte/desenho_mapa.py` (fotografado a 2624 x 1728 por `fonte/tiro.js`): refaz-se tudo quando `mundo.json` mudar de lugar alguma coisa."""
import sys, os, json; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A + "/../fonte")
import mapa as D; from mapa import *
SAI = RAIZ + "/motor"; os.makedirs(SAI, exist_ok=True); ESC = float(os.environ.get("ESCALA", 1.5)); AM = int(os.environ.get("AMOSTRAS", 28)); VISTA = sys.argv[1]


def camera(largura):
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = largura / 100; o = bpy.data.objects.new("c", c); o.location = Vector((0, -math.sin(INC), math.cos(INC))) * 20; o.rotation_euler = (INC, 0, 0); s.collection.objects.link(o); s.camera = o


COR_DA_FOLHA = (0.597, 0.456, 0.270, 1)      # a média da folha do mapa


def folha(F, tinta, sem):
    ESTE = F[3] / F[2]; AGITA = 1 if tinta else 1.5
    # folha de pergaminho: enrola nos cantos e ondula
    k = N("pergaminho"); im = k.t.nodes.new("ShaderNodeTexImage") if tinta else k.t.nodes.new("ShaderNodeRGB")
    if tinta: im.image = bpy.data.images.load(tinta); im.interpolation = "Cubic"
    else: im.outputs[0].default_value = COR_DA_FOLHA
    tc = k.t.nodes.new("ShaderNodeTexCoord"); tinta and k.t.links.new(tc.outputs["UV"], im.inputs[0])
    man = k.ruido(0.55, 8, 0.65, dist=0.6); fino = k.ruido(14, 8, 0.7); xyz = k.t.nodes.new("ShaderNodeSeparateXYZ"); k.t.links.new(tc.outputs["UV"], xyz.inputs[0])
    bx = k.conta("MINIMUM", xyz.outputs["X"], k.conta("SUBTRACT", 1.0, xyz.outputs["X"])); by = k.conta("MULTIPLY", k.conta("MINIMUM", xyz.outputs["Y"], k.conta("SUBTRACT", 1.0, xyz.outputs["Y"])), ESTE)
    beira = k.conta("ADD", k.conta("MINIMUM", bx, by), k.conta("MULTIPLY", k.conta("SUBTRACT", k.ruido(1.6, 8, 0.7), 0.5), 0.10))
    cor = k.mistura(k.rampa(man, (0.38, 0.0), (0.66, 0.8)), im.outputs[0], k.mistura(1.0, im.outputs[0], (0.62, 0.45, 0.28), "MULTIPLY")); cor = k.mistura(k.rampa(fino, (0.35, 0.22), (0.6, 0.0)), cor, k.mistura(1.0, cor, (0.5, 0.36, 0.22), "MULTIPLY"))
    cor = k.mistura(k.rampa(beira, (0.0, 0.92), (0.035, 0.5), (0.11, 0.0)), cor, k.mistura(1.0, cor, (0.22, 0.12, 0.06), "MULTIPLY"))
    cor = k.mistura(1.0, cor, (0.96, 0.93, 0.88), "MULTIPLY")
    k.poe(cor=cor, rug=0.72, nrm=k.relevo(fino, 0.35, 0.02, k.relevo(k.ruido(2.2, 6, 0.6, dist=1.0), 0.45, 0.06)), espec=0.3)
    nx, ny = 150, 96; v, f, uv = [], [], []; q0 = random.Random(sem); fs = [q0.uniform(0, 6.28) for _ in range(8)]
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, w = i / nx, j / ny; dx = 0.0022 * AGITA * (math.sin(w * 47 + fs[0]) + math.sin(w * 113 + fs[1]) * .7) * (1 if i in (0, nx) else 0); dy = 0.003 * AGITA / ESTE * .66 * (math.sin(u * 61 + fs[2]) + math.sin(u * 137 + fs[3]) * .7) * (1 if j in (0, ny) else 0)
            p = M3(F[0] + (u + dx) * F[2], F[1] + (1 - w + dy) * F[3]); z = 0.05 + 0.028 * math.sin(u * 9 + fs[4]) * math.sin(w * 6 + fs[5]) + 0.02 * math.sin(u * 4 - w * 7 + fs[6])
            for (cu, cw, h_, r_) in ((1, 1, 0.75, 0.13), (1, 0, 0.55, 0.12), (0, 0, 0.5, 0.10), (0, 1, 0.12, 0.10)):
                d = max(0, 1 - math.hypot(u - cu, (w - cw) * ESTE) / r_); z += h_ * d ** 1.8; p.x -= (1 if cu else -1) * 0.28 * h_ * d ** 2; p.y -= (1 if cw else -1) * 0.25 * h_ * d ** 2
            p.z = z; v.append(p); uv.append((u, w))
    for j in range(ny):
        for i in range(nx): a = j * (nx + 1) + i; f.append((a, a + 1, a + nx + 2, a + nx + 1))
    pg = malha("folha", v, f, k.m); ul = pg.data.uv_layers.new()
    for l in pg.data.loops: ul.data[l.index].uv = uv[l.vertex_index]


def fundo():
    # tampo: tábuas grossas, com folga
    r0 = random.Random(4); y = -7.0
    while y < 7.0:
        h = r0.uniform(1.25, 1.7); b = Polygon([(640 - 1300, 296 - (y + h) * 100), (640 + 1300, 296 - (y + h) * 100), (640 + 1300, 296 - y * 100), (640 - 1300, 296 - y * 100)]).buffer(-1.6)
        m = m_foto("tabua%.1f" % y, "wood_table_worn", 0.13, (0.50, 0.44, 0.40), 1.0, 1.1, 1.0, 0.05, sat=0.55, val=r0.uniform(0.52, 0.75), sujo=0.9)
        t = chapa(b, -0.42 + r0.uniform(-.015, .015), 0.4, 0.04, m); t.location.x += r0.uniform(-3, 3); y += h
    if VISTA == "missoes":
        for i in range(3): folha((34, 76 + i * 168, 826, 156), None, 11 + i)
    else: folha(FOLHA, RAIZ + "/mapa_tinta.png", 9)
    # o que está na mesa: velas, tinteiro, crânio a segurar a folha
    vela(M3(938, 118), 0.17, 0.62, m_cera_clara(luzd=1.2), 21, luzw=0, alt_chama=0.5); vela(M3(988, 84), 0.13, 0.36, m_cera_clara("c2", 1.2), 4, alt_chama=0.42); disco(938, 120, 0.33, 0.05, m_cera_clara("poca"), 2)
    luz("POINT", M3(944, 118, 1.2), forca=48, cor=(1.0, 0.60, 0.30), tam=0.12)
    if VISTA == "missoes": return
    # uma pedra do rio segura o canto: o mapa é de qualquer classe
    v, f = [], []; nu, nv = 48, 28
    for j in range(nv + 1):
        for i in range(nu):
            a, b = i / nu * 2 * math.pi, j / nv * math.pi; d = Vector((math.cos(a) * math.sin(b), math.sin(a) * math.sin(b), math.cos(b)))
            r = 1 + 0.10 * math.sin(d.x * 2.3 + 1.1) * math.cos(d.y * 2.9) + 0.05 * math.sin(d.y * 5 + d.z * 3) + 0.02 * math.sin(d.x * 11 + d.y * 7); v.append(Vector((d.x * 0.47 * r, d.y * 0.38 * r, d.z * 0.23 * r)))
    for j in range(nv):
        for i in range(nu): f.append((j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i))
    k = N("seixo"); fino = k.ruido(9, 9, 0.72); man = k.ruido(1.7, 6, 0.6, dist=0.8)
    cor = k.mistura(k.rampa(man, (0.36, 0.0), (0.66, 1.0)), (0.17, 0.158, 0.14), (0.33, 0.305, 0.265)); cor = k.mistura(k.rampa(fino, (0.40, 0.55), (0.62, 0.0)), cor, (0.055, 0.052, 0.050))
    k.poe(cor=cor, rug=0.62, nrm=k.relevo(fino, 0.45, 0.015, k.relevo(man, 0.4, 0.05)), espec=0.35)
    q = malha("seixo", v, f, k.m); q.matrix_world = Matrix.Translation(M3(64, 576, 0.42)) @ Matrix.Rotation(math.radians(24), 4, "Z")
    for pl in q.data.polygons: pl.use_smooth = True


def pecas():
    """[x, y, largura, altura] em píxeis da tela, à volta de cada marca; o centro do corte é o ponto do mapa."""
    C = {}; verm = m_cera("lacre_vermelho", (0.20, 0.007, 0.007), (0.36, 0.016, 0.014)); neg = m_cera("lacre_negro", (0.008, 0.010, 0.010), (0.028, 0.034, 0.032)); ltz = m_latao(); mc = m_cera_clara(luzd=0.5)
    bpy.ops.mesh.primitive_plane_add(size=30); chao = bpy.context.object; chao.is_shadow_catcher = True
    def m(nome, x, y, l): C[nome] = (x - l / 2, y - l / 2, l, l); return x + 640 - 400, y + 296 - 90
    p = m("lacre_por_vencer", 80, 90, 130); disco(*p, 0.45, 0.17, verm, 6); emblema(*p, 1.8, TORRE, verm, 0.10)
    p = m("lacre_vencida", 230, 90, 130); disco(*p, 0.42, 0.15, neg, 8); emblema(p[0] - 10, p[1], 1.35, TORRE, neg, 0.09); vela(M3(p[0] + 23, p[1] + 2, 0.12), 0.085, 0.36, mc, 5, VERDE, luzw=5, corluz=(0.08, 0.9, 0.55), alt_chama=0.34)
    p = m("lacre_mosteiro", 380, 90, 130); disco(*p, 0.42, 0.15, neg, 11); emblema(p[0] - 10, p[1], 1.35, CRUZ, neg, 0.09); vela(M3(p[0] + 23, p[1] + 2, 0.12), 0.085, 0.48, mc, 9, VERDE, luzw=5, corluz=(0.08, 0.9, 0.55), alt_chama=0.34)
    for nome, x, mat in (("prego", 500, ltz), ("prego_feito", 570, neg)):
        p = m(nome, x, 90, 60)
        if nome == "prego_feito": disco(*p, 0.15, 0.07, neg, 5, 0.12)
        torno([(0, 0.19), (0.052, 0.17), (0.085, 0.13), (0.091, 0.078), (0.04, 0.065), (0.026, 0.0)], M3(*p, 0.05 if nome == "prego_feito" else 0), mat, 32)
    # a Maré dos mortos: o pergaminho arde por baixo, em verde
    p = m("mare", 690, 90, 150); q0 = M3(*p, .1); k2 = N("mare"); nz = k2.ruido(2.4, 9, 0.75, dist=1.5); g = k2.t.nodes.new("ShaderNodeVectorMath"); g.operation = "DISTANCE"; k2.liga(k2.co(), g.inputs[0]); g.inputs[1].default_value = q0
    d = k2.conta("ADD", g.outputs["Value"], k2.conta("MULTIPLY", k2.conta("SUBTRACT", nz, 0.5), 0.55)); al = k2.rampa(d, (0.0, 0.50), (0.33, 0.62), (0.42, 1.0), (0.50, 0.75), (0.60, 0.0)); br = k2.rampa(d, (0.0, (0.006, 0.05, 0.035)), (0.36, (0.01, 0.12, 0.08)), (0.44, (0.30, 1.0, 0.68)), (0.50, (0.02, 0.16, 0.10)), (0.6, (0, 0, 0)))
    k2.poe(cor=(0.004, 0.012, 0.009), rug=0.5, brilho=br, forca=2.2, alfa=al); n = 60; v = [q0] + [q0 + Vector((0.8 * math.cos(a), 0.8 * math.sin(a), 0.0)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]; o = malha("mare", v, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], k2.m); o.visible_shadow = False
    json.dump(C, open(SAI + "/mapa_pecas.json", "w"))


s = limpar(AM, *((800, 180) if VISTA == "pecas" else (1280, 960)), escala=2 if VISTA == "pecas" else ESC, transparente=VISTA == "pecas", camera=False)
camera(800 if VISTA == "pecas" else 1280); pecas() if VISTA == "pecas" else fundo()
mundo(0.06 if VISTA != "pecas" else .10, cor=(0.4, 0.5, 0.65)); luz("AREA", (-7.5, 6.0, 7.5), (-0.8, 0, 0), 1250, (1.0, 0.86, 0.68), 1.2); luz("AREA", (7, -4, 5), (0, 0, 0), 60, (0.45, 0.62, 1.0), 2.5)
if VISTA == "canto":  # só o canto da pedra; `python3 motor/mapa.py canto` e depois `levar_canto.py`
    s.render.use_border = True; s.render.use_crop_to_border = False; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = 0, 0.16, 0.05, 0.34
render(f"{SAI}/mapa_{VISTA}.png")
