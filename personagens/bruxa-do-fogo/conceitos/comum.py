"""O que as três propostas partilham: corpo vivo, cabelo, lume, fotografias, prova e folha."""
import argparse
import math
import pathlib

import numpy as np

import base as Ba
import cabelo as H
import corpo_b as B  # noqa: F401
import fogo as Fo
import roupa as R
from base import A3, C, Pele, gauss, liso, ruido, unit  # noqa: F401

AQUI = pathlib.Path(__file__).resolve().parent
LUME, LUME2 = "#FF9A3C", "#FF6A1C"


def corpo_vivo(f, Z, olhar):
    """Pele de perto: cara, pescoço, antebraços e mãos, com fuligem, rubor e rugas; olhos virados para o alvo."""
    import bpy
    ps = f.pose
    fora = ps.V0 * 1000
    usa = np.zeros(len(fora), bool)
    usa |= fora[:, 2] > 1380
    usa |= np.abs(fora[:, 0]) > 330
    F = ps.F[(ps.mi == 0) & usa[ps.F].all(1)]
    us, inv = np.unique(F, return_inverse=True)
    F = inv.reshape(-1, 3)

    def densa(V, niv=2):
        o = Z.malha("_d", V, F, None)
        m = o.modifiers.new("s", "SUBSURF")
        m.levels = m.render_levels = niv
        m.subdivision_type = "CATMULL_CLARK"
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        X = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", X)
        me.calc_loop_triangles()
        G = np.empty(len(me.loop_triangles) * 3, np.int32)
        me.loop_triangles.foreach_get("vertices", G)
        bpy.data.objects.remove(o, do_unlink=True)
        return X.reshape(-1, 3), G.reshape(-1, 3)
    V, G = densa(ps.pele()[us])
    V0, _ = densa(ps.V0[us])
    q = V0 * 1000
    ol = np.unique(ps.F[ps.mi == 1])
    olhos = ps.V0[ol] * 1000
    ce = {k: olhos[olhos[:, 0] * k > 0].mean(0) for k in (-1, 1)}
    ax = np.abs(q[:, 0])
    c = ce[1]
    x, z = ax - c[0], q[:, 2] - c[2]                                     # medidas a partir do olho
    cara = liso(-70, -100, q[:, 1]) * (q[:, 2] > 1480)
    e = lambda x0, z0, a, b: np.exp(-((x - x0) / a) ** 2 - ((z - z0) / b) ** 2)  # noqa: E731
    boca = MEDE["boca"]
    lab = cara * liso(1.15, .80, np.sqrt((q[:, 0] / 25.) ** 2 + ((q[:, 2] - boca) / 7.5) ** 2))
    rub = cara * np.clip(.8 * e(6, -30, 20, 15) + .9 * np.exp(-(ax / 11) ** 2 - ((q[:, 2] - MEDE["nariz"]) / 12) ** 2) + .35 * np.exp(-(ax / 16) ** 2 - ((q[:, 2] - 1500) / 14) ** 2), 0, 1) + .5 * (q[:, 0] ** 2 + 0 > 0) * (ax > 640)
    d = np.min([np.linalg.norm(q - ce[k], axis=1) - np.linalg.norm(olhos[olhos[:, 0] * k > 0] - ce[k], axis=1).max() for k in (-1, 1)], 0)
    som = cara * np.clip(1.0 * liso(2.6, .4, d) + .40 * e(0, 0, 21, 14) + .30 * e(-10, -14, 11, 5), 0, 1)
    tr = lambda v, w: np.exp(-(v / w) ** 2)  # noqa: E731
    ru = np.zeros(len(q))
    for k, z0 in enumerate((34, 43, 52)):                                 # testa
        ru += tr(z - z0 - 2.5 * np.sin(q[:, 0] / 13. + k) + .0018 * q[:, 0] ** 2, 1.0) * liso(52, 26, ax) * (.22 - .05 * k)
    for x0 in (4.5, -5.5):                                                # entre as sobrancelhas
        ru += .22 * tr(q[:, 0] - x0 - .08 * (z - 14), 1.0) * liso(4, 9, z) * liso(28, 18, z)
    for a in (-24, -4, 16, 34):                                           # canto do olho
        dx, dz = x - 21, z + 1
        an, rr = np.degrees(np.arctan2(dz, dx)), np.hypot(dx, dz)
        ru += .6 * tr((an - a) * rr / 57, .9) * liso(3, 6, rr) * liso(20, 11, rr) * (dx > 0)
    ru *= cara
    ful = np.clip(liso(400, 500, ax) * 1.0, 0, 1) * (ax > 330)
    ful = np.maximum(ful, .30 * liso(1660, 1690, q[:, 2]))
    esf = cara * np.clip(1.15 * e(3, 1, 17, 9.5) + .75 * e(21, 3, 15, 6.5) + .35 * e(-2, -9, 15, 6), 0, 1)       # fuligem à volta dos olhos, a esfumar para as têmporas
    ful = np.maximum(ful, .80 * esf)
    fen = liso(645, 735, -q[:, 0])                                       # a mão que manda no lume: brasa nas fendas, dos dedos ao punho
    N = C.normais(V, G)
    V = V - N * (ru * .00035)[:, None]
    f.panos.append(("pele", V, G, "pele", dict(loc=V0, fuligem=ful, rubor=rub, labio=lab, sombra=som, ruga=ru, fenda=fen), 0))
    # olhos
    Rh = ps.R["Head"]
    alvo = Rh.T @ unit(np.asarray(olhar, float) - ps.p["Head"])
    Fo_ = np.searchsorted(ol, ps.F[ps.mi == 1])
    dire = np.where(olhos[:, :1] > 0, ce[1], ce[-1])
    di = unit(olhos - dire)
    ang = np.degrees(np.arccos(np.clip(di @ alvo, -1, 1)))
    f.panos.append(("olho", ps.pele()[ol], Fo_, "olho", dict(loc=ps.V0[ol], iris=ang / 27.), 2))


MEDE = dict(boca=1533., nariz=1556.)


def cabeleira(f, Z, lado=-1):
    """lado: -1 = trança à frente do ombro direito; 1 = esquerdo; 0 = ao meio das costas."""
    ps = f.pose
    k_ = lado or 1
    nuca = A3(26 * k_, 50, 1524)
    X, tom = H.penteado(nuca)
    n, k = X.shape[:2]
    lv = lambda Y: f.leva("Head", Y.reshape(-1, 3)).reshape(Y.shape)  # noqa: E731
    H.poe(Z, "cabelo", lv(X), tom, r=.00030)
    pe = Pele(70)
    a = f.leva("Head", nuca + [0, 2, -2])
    if lado:
        d, dn = pe.assenta([(96 * k_, -96, 1392), (84 * k_, -128, 1320), (78 * k_, -140, 1240), (80 * k_, -140, 1165), (86 * k_, -138, 1095)], 58)
        d2, dn2 = pe.assenta([(112 * k_, -8, 1430), (110 * k_, -62, 1424)], 54)
        P, N = ps.veste(np.vstack([d2, d]) / 1000, np.vstack([dn2, dn]))
        pts = np.vstack([a, f.leva("Spine2", (88 * k_, 46, 1498)), P * 1000])
        fr = np.vstack([ps.R["Head"] @ A3(.2 * k_, .9, .3), (.75 * k_, .45, .6), N])
    else:
        d, dn = pe.assenta([(0, 60, 1440), (4, 60, 1370), (-4, 60, 1290), (5, 60, 1200), (0, 60, 1110), (6, 60, 1030)], 46)
        P, N = ps.veste(d / 1000, dn)
        pts = np.vstack([a, f.leva("Spine2", (0, 84, 1496)), P * 1000])
        fr = np.vstack([ps.R["Head"] @ A3(0, .9, .3), (0, 1, .3), N])
    X, tom, qu, nuc, fim = H.fios_da_tranca(pts, fr)
    H.poe(Z, "tranca", X, tom, qu, r=.00030, afina=1.0)
    for m, r in nuc:
        t = Ba.tubo(m, r, 12, 3.0)
        f.solta(t, "miolo", tom=.5)
    p, t, nn, r = fim
    # atilho de couro
    q = np.linspace(0, 2 * math.pi, 14, endpoint=False)
    b = np.cross(t, nn)
    volta = lambda h, k: [p + t * h + (b * math.cos(x) * 1.0 + nn * math.sin(x) * .82) * r * k for x in q]  # noqa: E731
    f.solta(Ba.junta([Ba.tubo(volta(h, .80), 4.4, 10, 2.0, fechado=True) for h in (-9, -1, 7)]), "correia", tom=.6)
    X, tom, qu = H.pincel((p + t * 6, t, nn, r))
    H.poe(Z, "ponta", X, tom, qu, r=.00028)
    # madeixas soltas: o ar quente leva-as
    M = [((-40, -112, 1645), (-74, -128, 1604), (-84, -116, 1530)), ((26, -120, 1650), (62, -142, 1626), (84, -128, 1560)), ((60, -84, 1626), (86, -86, 1575), (82, -78, 1500)), ((-62, -80, 1624), (-88, -78, 1570), (-80, -72, 1505)),
         ((-10, -114, 1656), (-34, -146, 1650), (-62, -146, 1606)), ((34, -60, 1688), (64, -36, 1696), (98, -14, 1690)), ((-30, -30, 1694), (-60, 10, 1696), (-92, 40, 1672)), ((8, -80, 1690), (4, -40, 1704), (30, 0, 1712))]
    for i, (r0, m, e) in enumerate(M):
        X, tom, qu = H.soltos(lv(A3(*r0)[None])[0], lv(A3(*m)[None])[0], lv(A3(*e)[None])[0], (40, 34, 44, 40, 14, 9, 9, 7)[i], (4, 4, 4.5, 4.5, 2.4, 5, 5, 4)[i], 3 + i)
        H.poe(Z, "solto", X, tom, qu, r=.00026)
    X = H.pelos_da_cara(ps)
    H.poe(Z, "sobrancelha", lv(X), np.random.default_rng(2).uniform(0, .5, len(X)), r=.00020, afina=.2)


# --------------------------------------------------------------------------
# Cena
# --------------------------------------------------------------------------
def cena(P, aceso=True, solto=True, cel=.003):
    """P = módulo da proposta: figura(Z, solto, olhar) e lume(f, Z, cel)."""
    import cena as Z
    import materia
    Z.limpar()
    Z.NEVOA = NEVOA
    materia.materiais()
    materia.couro("miolo", "#2B2623", "#1C1816", "#100E0C", "#3A332E")
    Fo.material()
    Fo.material_faulha()
    a = math.radians(P.AZ)
    f = P.figura(Z, solto, (9.5 * math.sin(a), -9.5 * math.cos(a), 1.30))
    f.monta(Z)
    if aceso:
        P.lume(f, Z, cel)
    else:
        for m in Z.bpy.data.materials:
            if m.node_tree:
                for n in m.node_tree.nodes:
                    if n.name.startswith("FOGO") and "Strength" in n.inputs:
                        for li in list(n.inputs["Strength"].links):
                            m.node_tree.links.remove(li)
                        n.inputs["Strength"].default_value = 0
    Z.bpy.context.view_layer.update()
    return Z, f


NEVOA, NOITE = "#444C5A", "#1A1D24"


def direitos(az):
    """Direita e fundo da câmera, no chão."""
    a = math.radians(az)
    return A3(math.cos(a), math.sin(a), 0), A3(-math.sin(a), math.cos(a), 0)




def luzes(Z, az, onde=(0, 0, 0), k=1.0, so=None, nome="luz"):
    """Principal neutra e contida, duas contraluzes frias; o quente vem todo do lume. `so` = coleção que recebe a luz."""
    d, f = direitos(az)
    p = Z.Vector(tuple(A3(*onde) + [0, 0, 1.15]))
    v = lambda x, y, z: p + Z.Vector(tuple(d * x + f * y + A3(0, 0, z)))  # noqa: E731
    o = [Z.luz("AREA", v(-2.7, -3.6, 2.9), p + Z.Vector((0, 0, .15)), 330 * k, 1.1, Z.lin("#F2EEE8"), nome),
         Z.luz("AREA", v(3.0, 3.0, 2.4), p + Z.Vector((0, 0, .15)), 400 * k, 1.2, (.62, .77, 1), nome),
         Z.luz("AREA", v(-3.4, 2.6, 2.1), p, 235 * k, 1.1, (.66, .79, 1), nome),
         Z.luz("AREA", v(1.2, -4.8, .2), p, 34 * k, 2.6, (.78, .86, 1), nome)]
    if so is not None:
        for x in o:
            x.light_linking.receiver_collection = so
    return o


def colecao(nome, objs):
    import bpy
    c = bpy.data.collections.new(nome)
    for o in objs:
        c.objects.link(o)
    return c


def copia(Z, desl, graus):
    """Segunda figura, com o seu lume, noutro sítio."""
    import bpy
    M = Z.Matrix.Translation(tuple(desl)) @ Z.Matrix.Rotation(math.radians(graus), 4, "Z")
    out = []
    bpy.context.view_layer.update()
    for o in list(bpy.data.objects):
        if o.name.startswith("fig_") or o.name.split(".")[0] in ("chama", "luz_fogo"):
            q = o.copy()
            q.matrix_world = M @ o.matrix_world
            bpy.context.scene.collection.objects.link(q)
            out.append(q)
    return out


def bate(Z, arq, px, am, expo=.30, aceso=True, halo=.55):
    """Fotografia sem o lume em volume + passe do lume, juntos."""
    import bpy
    lu = [o for o in bpy.data.objects if o.name.split(".")[0] in ("chama", "fig_faulha")]
    for o in lu:
        o.hide_render = True
    a = arq.with_name("_a_" + arq.name)
    Z.render(a, px, am, expo)
    if aceso:
        b = arq.with_name("_b_" + arq.name)
        Fo.passe(Z, b, px, max(24, am // 2))
        Fo.junta_lume(a, b, arq, halo)
    else:
        a.replace(arq)


def atras(P):
    """Onde fica a figura de costas."""
    d, f = direitos(P.AZ)
    return d * P.AFASTA + f * 3.1


def chao(Z, P):
    """O terreiro do Cavaleiro, subido até as solas assentarem."""
    import fotos
    antes = set(Z.bpy.data.objects)
    fotos.terreiro(Z)
    for o in set(Z.bpy.data.objects) - antes:
        o.location.z += .012
    c = Z.bpy.data.objects["chao"].data                                   # debaixo dos pés o chão é quase plano
    X = np.empty(len(c.vertices) * 3, np.float32)
    c.vertices.foreach_get("co", X)
    X = X.reshape(-1, 3)
    for s in ((0, 0, 0), atras(P)):
        w = liso(1.1, .55, np.hypot(X[:, 0] - s[0], X[:, 1] - s[1]))
        X[:, 2] = X[:, 2] * (1 - .85 * w) - .010 * .85 * w
    c.vertices.foreach_set("co", X.ravel())
    c.update()


def grande(P, Z, f, trab, k, am, aceso=True):
    import bpy
    d = direitos(P.AZ)[0]
    bpy.context.view_layer.update()
    fig = [o for o in bpy.data.objects if o.name.startswith("fig_")]
    if aceso:
        chao(Z, P)
        onde = atras(P)
        cop = copia(Z, onde, P.VIRA)
        ch = [o for o in bpy.data.objects if o.name.startswith("chao")]
        luzes(Z, P.AZ, k=1.0, so=colecao("frente", fig + ch))
        luzes(Z, P.AZ, onde, 1.05, colecao("tras", [o for o in cop if o.type != "LIGHT"]))
        al = Z.Vector(tuple(d * P.CENTRO + A3(0, 0, P.ALTURA)))
        px, fov = (2100, 1800), P.FOV
    else:
        chao(Z, P)
        luzes(Z, P.AZ)
        al, px, fov = Z.Vector((0, 0, .95)), (1100, 1500), 12.9
    Z.ambiente("#7C89A2", .26, NEVOA, NOITE)
    Z.camera(al + Z.orbita(P.AZ, .5, 9.5), al, fov=fov)
    bate(Z, trab / ("grande.png" if aceso else "apagada.png"), tuple(int(x * k) for x in px), am, .30, aceso)


def jogo(P, Z, trab, k, am):
    chao(Z, P)
    r = Z.bpy.context.scene.render
    for q, az in (("jf", P.AZ), ("jc", 180 + P.AZ)):
        Z.tirar("luz")
        luzes(Z, az, k=1.15)
        Z.ambiente("#7C89A2", .32, NEVOA, NOITE)
        Z.camera(Z.Vector((0, 0, .95)) + Z.orbita(az, 42, 14), (0, 0, .95), fov=32)
        r.use_border, r.use_crop_to_border = True, True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = .385, .625, .335, .66
        bate(Z, trab / f"{q}.png", (int(4320 * k), int(2430 * k)), am, .20)
        r.use_border = r.use_crop_to_border = False


def recorte(Z, arq, az, el, chama=True):
    """Máscara (alfa) da figura à escala de 2,4 m na altura do quadro."""
    import bpy
    from PIL import Image
    s = bpy.context.scene
    for o in bpy.data.objects:
        if o.name.split(".")[0] in ("chao", "chao_pedras", "fig_faulha"):
            o.hide_render = True
        elif o.name.startswith("chama"):
            o.hide_render = not chama
    c = Z.Vector((0, 0, 1.0))
    Z.camera(c + Z.orbita(az, el, 14), c, escala=2.9)
    r = s.render
    r.resolution_x, r.resolution_y, r.film_transparent = 720, 720, True
    r.image_settings.file_format, r.image_settings.color_mode = "PNG", "RGBA"
    s.cycles.samples, s.cycles.use_denoising = 12, False
    r.filepath = str(arq)
    bpy.ops.render.render(write_still=True)
    r.film_transparent = False
    a = np.asarray(Image.open(arq).convert("RGBA"))[..., 3]
    Image.fromarray(np.where(a > 45, 0, 255).astype(np.uint8)).save(arq)


def contornos(P, Z, trab):
    for q, az, el in (("cb", P.AZ, 5), ("cbj", 180 + P.AZ, 42)):
        recorte(Z, trab / f"{q}.png", az, el)


def vizinhos(trab):
    """Venâncio e o Cavaleiro à mesma escala."""
    import bpy
    import cena as Z
    for q, slug in (("cv", "venancio-cardo"), ("cc", "cavaleiro-da-morte")):
        Z.limpar()
        Z.mat_negro()
        antes = len(bpy.data.objects)
        Z.personagem(slug, "idle-loop", .3, (0, 0, 0), 0)
        print("[bruxa]", slug, len(bpy.data.objects) - antes, flush=True)
        for s, az, el in (("", 20, 5), ("j", 200, 42)):
            recorte(Z, trab / f"{q}{s}.png", az, el)


def prancha(P, trab):
    from PIL import Image, ImageDraw
    import cena as Z
    import folha
    im = Image.open(trab / "grande.png").convert("RGB")
    im.save(trab / "_grande.png")
    Z.acabar(trab / "_grande.png", brilho=0, vinheta=.22)
    folha.grava(Image.open(trab / "_grande.png"), AQUI / f"proposta_{P.N}.png", 4.6e6)
    V, L, A = 18, 1010, 770
    apag = Image.open(trab / "apagada.png").convert("RGB")
    A2 = 1080
    T = Image.new("RGB", (2 * L + 3 * V, A + A2 + 3 * V), folha.FUNDO)
    for i, q in enumerate(("jf", "jc")):
        T.paste(folha.recorta(Image.open(trab / f"{q}.png").convert("RGB"), L, A, (.52, .46)[i], (.46, .43)[i], 1.16), (V + i * (L + V), V))
    y = A + 2 * V
    la_ = int(A2 * apag.width / apag.height)
    T.paste(apag.resize((la_, A2), Image.LANCZOS), (V, y))
    # contornos: em cima a 64 px verdadeiros, em baixo os mesmos píxeis ampliados
    x0 = 2 * V + la_
    w = T.width - V - x0
    C_ = Image.new("RGB", (w, A2), (233, 233, 233))
    esc = 64 / (1.90 / 2.9 * 720)                                        # 1,90 m = 64 px
    n = max(1, round(720 * esc))
    gr = 4
    pq = [(Image.open((trab if q == "cb" else trab.parent) / f"{q}{s}.png").convert("L").resize((n, n), Image.LANCZOS)) for s in ("", "j") for q in ("cv", "cb", "cc")]
    lc = w // 3
    for i, g in enumerate(pq):
        c, l = i % 3, i // 3
        b = g.resize((n * gr, n * gr), Image.NEAREST)
        cx = lc * c + lc // 2
        C_.paste(Image.merge("RGB", [b] * 3).point(lambda v: v * 233 // 255), (cx - n * gr // 2, 150 + l * 450))
        C_.paste(Image.merge("RGB", [g] * 3).point(lambda v: v * 233 // 255), (cx - n // 2 + (l * 2 - 1) * 45, 56))
    # fundo por igual
    a = np.asarray(C_).astype(np.float32)
    k = a.min(-1, keepdims=True) / a.min(-1).max()
    T.paste(Image.fromarray((k * np.array([0xE9, 0xE6, 0xDE])).clip(0, 255).astype(np.uint8)), (x0, y))
    d = ImageDraw.Draw(T)
    for tx, x, yy, cor in (("câmera do jogo, frente", V + 16, V + 12, folha.CLARO), ("câmera do jogo, costas", 2 * V + L + 16, V + 12, folha.CLARO), ("fogo apagado", V + 16, y + 12, folha.CLARO),
                           ("64 px: Venâncio, Bruxa, Cavaleiro", x0 + 16, y + 12, "#15171D")):
        d.text((x, yy), tx, font=folha.letra(24), fill=cor)
    folha.grava(T, AQUI / f"prova_{P.N}.jpg", 2.4e6)


def main(P):
    a = argparse.ArgumentParser()
    a.add_argument("--trab", required=True)
    a.add_argument("--so", nargs="*", default=["contorno", "jogo", "apagada", "grande", "vizinhos", "prancha"])
    a.add_argument("--amostras", type=int, default=40)
    a.add_argument("--escala", type=float, default=1.0)
    a = a.parse_args()
    trab = pathlib.Path(a.trab) / str(P.N)
    trab.mkdir(parents=True, exist_ok=True)
    k, am = a.escala, a.amostras
    if "jogo" in a.so or "contorno" in a.so:
        Z, _ = cena(P)
        if "jogo" in a.so:
            jogo(P, Z, trab, k, am)
        if "contorno" in a.so:
            contornos(P, Z, trab)
    if "apagada" in a.so:
        grande(P, *cena(P, False), trab, k * .6, am, False)
    if "grande" in a.so:
        grande(P, *cena(P), trab, k, am)
    if "vizinhos" in a.so:
        vizinhos(trab.parent)
    if "prancha" in a.so:
        prancha(P, trab)


# --------------------------------------------------------------------------
# Folha de telemóvel
# --------------------------------------------------------------------------
FRASES = [("1", "O Fole às Costas", "Ela carrega um fole de forja e sopra o fogo por um cano de cobre."),
          ("2", "A Canga dos Lumes", "Ela gira e joga o fogo com dois braseiros presos nos ombros."),
          ("3", "A Cauda de Brasa", "Ela dança, e as pontas do casaco deixam um rastro de fogo.")]


def folha_telemovel(raiz):
    """900 px de largura: em cada proposta o nome, a arte, uma frase e a câmera do jogo de costas."""
    import textwrap
    from PIL import Image, ImageDraw
    import folha
    L, M = 900, 30
    partes = []
    for n, nome, frase in FRASES:
        g = Image.open(AQUI / f"proposta_{n}.png").convert("RGB")
        g = g.resize((L, round(L * g.height / g.width)), Image.LANCZOS)
        j = folha.recorta(Image.open(raiz / n / "jc.png").convert("RGB"), L, 800, .46, .52 if n == "3" else .43, 1.12)
        linhas = textwrap.wrap(frase, 40)
        h = 96 + g.height + 40 + 50 * len(linhas) + 30 + j.height + 50
        T = Image.new("RGB", (L, h), folha.FUNDO)
        d = ImageDraw.Draw(T)
        d.text((M, 24), f"{n}. {nome}", font=folha.letra(48), fill=folha.CLARO)
        y = 96
        T.paste(g, (0, y))
        y += g.height + 30
        for li in linhas:
            d.text((M, y), li, font=folha.letra(38), fill=folha.CLARO)
            y += 50
        y += 30
        T.paste(j, (0, y))
        d.text((M, y + 18), "No jogo, de costas", font=folha.letra(30), fill=folha.CLARO)
        partes.append(T)
    T = Image.new("RGB", (L, sum(p.height for p in partes)), folha.FUNDO)
    y = 0
    for p in partes:
        T.paste(p, (0, y))
        y += p.height
    folha.grava(T, AQUI / "folha.jpg", 2.6e6)
    print("[bruxa] folha", T.size, flush=True)


if __name__ == "__main__":
    import sys
    folha_telemovel(pathlib.Path(sys.argv[1]))
