"""Folgas medidas na malha e as três folhas do cinzento. Chamado por `provas.py`."""
import json
import math

import numpy as np
import bpy  # noqa: F401  (antes de mathutils)
from PIL import Image, ImageDraw, ImageFont
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import esqueleto as E
import modelo as M
import montar
import poses
import provas as Pv
from comum import A3, unit

FUNDO = (16, 18, 24)
TESTES = [("baixar 10", (10, 0, 0)), ("levantar 25", (-25, 0, 0)), ("virar 30 E", (0, 30, 0)), ("virar 40 E, levantar 8", (-8, 40, 0)), ("virar 40 D, levantar 8", (-8, -40, 0)), ("tombar 12 E", (0, 0, 12)), ("tombar 12 D", (0, 0, -12))]


def amostra(V, F, passo=.006):
    """Pontos à volta de cada `passo` metros na superfície."""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    n = np.maximum(1, (ar / passo ** 2).astype(int))
    i = np.repeat(np.arange(len(F)), n)
    r = np.random.default_rng(0).random((len(i), 2))
    s = np.sqrt(r[:, :1])
    return np.vstack([V, (1 - s) * a[i] + s * (1 - r[:, 1:]) * b[i] + s * r[:, 1:] * c[i]])


def junta(ps, Vs, quais, filtro=None):
    V, F, k = [], [], 0
    for p in ps:
        if any(p.nome.startswith(q) for q in quais):
            V.append(Vs[p.nome])
            F.append(p.F + k)
            k += len(Vs[p.nome])
    V, F = np.vstack(V), np.vstack(F)
    if filtro is not None:
        F = F[filtro(V[F].mean(1))]
    return V, F


def folga(A, B):
    """Menor distância (m) entre duas malhas; negativa = quanto entram uma na outra (aproximado pelo que se cruza)."""
    ta, tb = BVHTree.FromPolygons(A[0].tolist(), A[1].tolist()), BVHTree.FromPolygons(B[0].tolist(), B[1].tolist())
    d = min(min(tb.find_nearest(Vector(p))[3] for p in amostra(*A)), min(ta.find_nearest(Vector(p))[3] for p in amostra(*B)))
    cruza = len(ta.overlap(tb))
    return (0.0 if cruza else d), cruza


FOCINHO = ("cranio", "queixada")


def medidas():
    ps = M.tudo()
    e = E.Esqueleto()
    out = {}

    def na(nome, extra=None):
        e.zera()
        poses.POSES[nome](e)
        if extra:
            extra(e)
        m = e.matrizes()
        return {p.nome: montar.deforma(p, m) for p in ps}

    def bola(Vs, r):
        """Pares medidos em todas as posições da cabeça."""
        dentes = junta(ps, Vs, ("cranio",), None)
        c0 = e.leva("Head", CR)
        d = np.linalg.norm(dentes[0][dentes[1]].mean(1) - c0, axis=1)
        dentes = dentes[0], dentes[1][d < .10]
        f = {"dentes -> peito e costelas": folga(dentes, junta(ps, Vs, ("peito", "costela", "correias", "grampos"))),
             "focinho -> ombreiras": folga(junta(ps, Vs, FOCINHO), junta(ps, Vs, ("ombreira",))),
             "queixada -> gorjal": folga(junta(ps, Vs, ("queixada",)), junta(ps, Vs, ("gorjal",))),
             "queixada -> peito e costelas": folga(junta(ps, Vs, ("queixada",)), junta(ps, Vs, ("peito", "costela"))),
             "nuca e crânio atrás -> nuca de baixo": folga(junta(ps, Vs, ("cranio",)), junta(ps, Vs, ("nuca_3", "nuca_4", "costas")))}
        return f
    import peca_corpo as PC
    leva = PC.Cranio(e)
    CR = leva((0, -385, -20))
    for nome, g in [("parado", (0, 0, 0))] + TESTES:
        out["cabeça: " + nome] = bola(na("parado", lambda e, g=g: poses.cabeca(e, *g)), 0)
    out["descanso"] = bola(na("descanso"), 0)
    # proporções
    V = na("descanso")
    lim = lambda q: (np.vstack([V[p.nome] for p in ps if p.nome.startswith(q)]).min(0), np.vstack([V[p.nome] for p in ps if p.nome.startswith(q)]).max(0))  # noqa: E731
    pr = {}
    for q in ("cranio", "crista", "topete", "crina", "elmo", "manta", "cinto", "ombreira"):
        a, b = lim(q)
        pr[q] = [a.round(3).tolist(), b.round(3).tolist()]
    out["limites em descanso"] = pr
    V = na("parado")
    a, b = lim("ombreira")
    out["ombros, braço caído"] = [round(a[0], 3), round(b[0], 3), round(a[1], 3), round(b[2], 3)]
    a, b = lim("crina")
    out["crina parado"] = [a.round(3).tolist(), b.round(3).tolist()]
    # poses de prova
    for nome, pares in {
            "agachar": [("escarcela -> barriga e costelas", ("escarcela",), ("barriga", "costela", "peito")), ("asa do joelho -> escarcela", ("joelho_asa",), ("escarcela",)), ("dentes -> joelhos", ("cranio",), ("joelho", "coxa"))],
            "ao_alto": [("ombreiras -> crânio", ("ombreira",), ("cranio", "queixada")), ("ombreiras -> crina", ("ombreira",), ("crina", "crista")), ("braço -> crânio", ("braco", "cotovelo", "bracal"), ("cranio",)), ("ombreiras -> nuca", ("ombreira",), ("nuca", "gorjal"))],
            "duas_maos": [("antebraço -> costelas", ("bracal", "canhao", "cotovelo"), ("costela", "peito", "correias")), ("mãos -> costelas", ("luva", "dorso"), ("costela", "peito")), ("focinho -> braços", FOCINHO, ("bracal", "canhao", "luva", "dorso", "cotovelo")), ("focinho -> ombreiras", FOCINHO, ("ombreira",))],
            "corrida": [("dentes -> peito", ("cranio",), ("peito", "costela")), ("manta -> pernas", ("manta",), ("canela", "joelho", "coxa", "malha_das_pernas"))],
            "queda": [("focinho -> ombreiras", FOCINHO, ("ombreira",)), ("dentes -> peito", ("cranio",), ("peito", "costela"))]}.items():
        V = na(nome)
        out["pose: " + nome] = {t: folga(junta(ps, V, x), junta(ps, V, y)) for t, x, y in pares}
        out["pose: " + nome]["z mínimo da manta"] = round(float(V["manta"][:, 2].min()), 3)
        out["pose: " + nome]["z mínimo de tudo"] = [round(float(v[:, 2].min()), 3) for k, v in [min(V.items(), key=lambda x: x[1][:, 2].min())]][0]
        if nome == "duas_maos":
            a, b = poses.HASTE["duas_maos"]
            t = np.linspace(0, 1, 300)[:, None]
            H = a * (1 - t) + b * t
            for x, y in (("haste -> focinho", FOCINHO), ("haste -> peito e costelas", ("peito", "costela", "correias")), ("haste -> escarcelas", ("escarcela", "saiote", "cinto"))):
                Q = junta(ps, V, y)
                bt = BVHTree.FromPolygons(Q[0].tolist(), Q[1].tolist())
                out["pose: " + nome][x] = (min(bt.find_nearest(Vector(p))[3] for p in H) - .020, 0)
            out["pose: " + nome]["punhos (erro em graus)"] = round(e.erro_punho, 1)
        if nome == "queda":
            z0 = min(v[:, 2].min() for k, v in V.items() if k != "manta")
            q = junta(ps, V, ("cranio",))[0]
            out["pose: queda"]["crânio acima do chão"] = round(float(q[:, 2].min() - z0), 3)
    return out


def folgas(so=None):
    o = medidas()
    f = lambda x: f"{x[0] * 1000:6.0f} mm" + (f"  CRUZA ({x[1]})" if x[1] else "") if isinstance(x, tuple) else str(x)  # noqa: E731
    for k, v in o.items():
        print("##", k)
        for a, b in (v.items() if isinstance(v, dict) else (("", v),)):
            print("  ", a, f(b))
    (M.TRAB / "folgas.json").write_text(json.dumps(o, ensure_ascii=False, indent=1, default=float))


# --------------------------------------------------------------------------
# Folhas
# --------------------------------------------------------------------------
def letra(t):
    for n in ("DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"):
        try:
            return ImageFont.truetype(n, t)
        except OSError:
            pass
    return ImageFont.load_default(t)


def nome_em(im, t, tam=22):
    ImageDraw.Draw(im).text((14, 10), t, fill=(220, 222, 226), font=letra(tam))
    return im


def grade(ims, cols, v=10):
    w, h = ims[0].size
    li = math.ceil(len(ims) / cols)
    W = Image.new("RGB", (cols * w + (cols + 1) * v, li * h + (li + 1) * v), FUNDO)
    for i, im in enumerate(ims):
        W.paste(im, (v + (i % cols) * (w + v), v + (i // cols) * (h + v)))
    return W


def abre(p):
    return Image.open(p).convert("RGB")


def grava(im, nome):
    Pv.RENDERS.mkdir(exist_ok=True)
    im.save(Pv.RENDERS / nome, quality=90)
    print(nome, im.size)


def comparacao(ps):
    """A mesma câmera da prancha: azimute 28, 9,5 m, campo de 16,9 graus."""
    az = 28
    co, se = math.cos(math.radians(az)), math.sin(math.radians(az))
    Pv.cena(ps, "desenho", liso=True)
    Pv.luzes(az)
    al = A3(-.49 * co, -.49 * se, 1.09)
    Pv.camera(al + Pv.orbita(az, -1.2, 9.5), al, fov=16.9)
    b = (.50, 1.0, 0, 1)
    Pv.render(M.TRAB / "comp.png", (1710, 1710), 40, borda=b)
    m = abre(M.TRAB / "comp.png")
    d = abre(M.AQUI / "conceitos" / "proposta_1b.png")
    k = d.width / 1710
    d = d.resize((1710, 1710)) if k != 1 else d
    x0 = int(1710 * b[0])
    d = d.crop((x0, 0, x0 + m.width, 1710))
    q = (0, 120, m.width, 1620)
    grava(grade([nome_em(d.crop(q), "desenho escolhido"), nome_em(m.crop(q), "modelo, em cor lisa e sem pintura")], 2), "cinza_comparacao.jpg")


def jogo(ps, pose, az, arq, px=1280, am=40, corte=True):
    """Câmera do jogo: 42 graus, campo de 32, a 14 m."""
    al = A3(0, 0, .95)
    Pv.luzes(az, 1.15)
    Pv.camera(al + Pv.orbita(az, 42, 14), al, fov=32)
    return Pv.render(arq, (px, int(px * 9 / 16)), am, borda=(.36, .64, .24, .74) if corte else None)


def vistas(ps):
    def altura(_):
        """Altura da figura no quadro recortado (0 a 1), pelos vértices."""
        from bpy_extras.object_utils import world_to_camera_view as wv
        c = bpy.context.scene
        ys = [wv(c, c.camera, v.co)[1] for o in c.objects if o.type == "MESH" and o.name not in ("chao", "manta") for v in o.data.vertices]
        return (max(ys) - min(ys)) / .50
    t = M.TRAB
    ims = []
    Pv.cena(ps, "descanso")
    px = (760, 900)
    for n, a in (("frente", 0), ("lado", 90), ("costas", 180), ("três quartos", 35)):
        Pv.ver(ps, "descanso", a, 6, (0, 0, 1.06), 2.45, px, 24, t / "v.png", nova=False)
        ims.append(nome_em(abre(t / "v.png"), n + ", em T"))
    Pv.cena(ps, "desenho", liso=True)
    for n, a in (("costas", 206), ("três quartos", -30)):
        Pv.ver(ps, "desenho", a, 6, (0, 0, 1.06), 2.45, px, 24, t / "v.png", nova=False)
        ims.append(nome_em(abre(t / "v.png"), n + ", na pose"))
    peq = []
    for n, a in (("câmera do jogo, frente", 20), ("câmera do jogo, costas", 200)):
        jogo(ps, "desenho", a, t / "v.png", 3000, 24)
        im = abre(t / "v.png")
        k = px[1] / im.height
        im = im.resize((int(im.width * k), px[1]), Image.LANCZOS)
        x = (im.width - px[0]) // 2
        ims.append(nome_em(im.crop((x, 0, x + px[0], px[1])), n))
        # figura inteira (sem a manta) em 64 px
        s = im.height * altura(n) / 64
        q = im.resize((int(im.width / s), int(im.height / s)), Image.LANCZOS)
        peq.append(q)
    W = grade(ims, 4)
    f = Image.new("RGB", (W.width, W.height + 260), FUNDO)
    f.paste(W, (0, 0))
    x = 20
    for q in peq:
        f.paste(q, (x, W.height + 90))
        x += q.width + 20
        g = q.resize((q.width * 3, q.height * 3), Image.NEAREST)
        f.paste(g, (x, W.height + 10))
        x += g.width + 40
    ImageDraw.Draw(f).text((x, W.height + 100), "64 px de altura: tamanho real e ampliado 3 vezes", fill=(200, 204, 210), font=letra(22))
    grava(f, "cinza_vistas.jpg")


def poses_(ps):
    t = M.TRAB
    ims, px = [], (640, 720)
    for n, nome, vs, al, esc in (("agachar", "agachar", (32, 215), (0, -.05, .80), 2.1), ("braço ao alto", "ao_alto", (24, 200), (0, 0, 1.25), 2.75), ("golpe a duas mãos", "duas_maos", (30, -52), (0, -.15, 1.05), 2.35),
                                 ("corrida", "corrida", (62, 215), (0, 0, 1.05), 2.4), ("queda", "queda", (25, -60), (-.25, -.1, .35), 2.5)):
        Pv.cena(ps, nome, arma=True)
        for a in vs:
            Pv.ver(ps, nome, a, 10, al, esc, px, 20, t / "v.png", nova=False)
            ims.append(nome_em(abre(t / "v.png"), n))
    for n, g, a in (("cabeça: baixar 10°", (10, 0, 0), 62), ("cabeça: levantar 25°", (-25, 0, 0), 62), ("virar 40° e levantar 8°", (-8, 40, 0), 12), ("virar 30°", (0, -30, 0), -12), ("levantar 25°, costas", (-25, 0, 0), 205)):
        Pv.cena(ps, "parado", extra=lambda e: poses.cabeca(e, *g))
        Pv.ver(ps, "parado", a, 8, (0, -.08, 1.72), 1.25, px, 20, t / "v.png", nova=False)
        ims.append(nome_em(abre(t / "v.png"), n))
    grava(grade(ims, 5), "cinza_poses.jpg")


def carrega(ficheiros, pose, extra=None):
    """Abre os `.glb` entregues e põe-nos na pose: prova o que sai, não o que está na memória."""
    e, _ = Pv.cena([], pose, extra=extra)
    return posa(ficheiros, e.matrizes())


def posa(ficheiros, mats):
    """Importa os ficheiros e leva cada osso ao lugar; devolve o número de triângulos."""
    from mathutils import Matrix
    n = 0
    for f in ficheiros:
        antes = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(f))
        novos = [o for o in bpy.data.objects if o not in antes]
        arm = next(o for o in novos if o.type == "ARMATURE")
        bpy.context.view_layer.objects.active = arm
        for b in arm.pose.bones:                                      # os pais vêm antes dos filhos
            D = Matrix([list(l) for l in mats[b.name.replace(E.P, "")]])
            b.matrix = arm.matrix_world.inverted() @ D @ arm.matrix_world @ b.bone.matrix_local
            bpy.context.view_layer.update()
        for o in novos:
            if o.type == "MESH" and o.parent is not arm and not any(m.type == "ARMATURE" for m in o.modifiers):
                bpy.data.objects.remove(o, do_unlink=True)            # o desenho dos ossos do importador
            elif o.type == "MESH":
                n += len(o.data.polygons)
    return n


def malhas(_=None):
    """Cheia e leve lado a lado, dos ficheiros vestidos."""
    t, ims = M.TRAB, {}
    cab = E.Esqueleto()
    poses.POSES["desenho"](cab)
    c = cab.p["Head"]
    for v in ("cheia", "leve"):
        n = carrega([M.AQUI / f"{M.NOME[v]}.glb"], "desenho")
        rot = f"{v}, {n} triângulos"
        for k, a, el, al, esc, px in (("frente", 28, 4, (0, 0, 1.08), 2.5, (560, 860)), ("costas", 206, 4, (0, 0, 1.08), 2.5, (560, 860)), ("cranio", 52, 6, (c[0], c[1] - .13, c[2] + .02), .74, (560, 560))):
            Pv.ver(None, None, a, el, al, esc, px, 32, t / "v.png", nova=False)
            ims[v, k] = nome_em(abre(t / "v.png"), rot if k == "frente" else v, 20)
        jogo(None, "desenho", 20, t / "v.png", 1280, 48)
        im = abre(t / "v.png")
        ims[v, "jogo"] = im
    W, H = 4 * 560 + 50, 860 + 560 + 30
    f = Image.new("RGB", (W, H), FUNDO)
    x = 10
    for k in ("frente", "costas"):
        for v in ("cheia", "leve"):
            f.paste(ims[v, k], (x, 10))
            x += 570
    x = 10
    for v in ("cheia", "leve"):
        f.paste(ims[v, "cranio"], (x, 880))
        x += 570
    for v in ("cheia", "leve"):                                       # câmera do jogo: tamanho real em 1280x720 e ampliada
        im = ims[v, "jogo"]
        g = im.resize((int(im.width * 1.9), int(im.height * 1.9)), Image.LANCZOS)
        q = Image.new("RGB", (560, 560), (5, 6, 8))
        q.paste(g.crop(((g.width - 400) // 2, 0, (g.width + 400) // 2, g.height)), (0, 40))
        d = im.crop(((im.width - 150) // 2, 0, (im.width + 150) // 2, im.height))
        q.paste(d, (405, 90))
        f.paste(nome_em(q, f"{v}: câmera do jogo x1,9 e real", 20), (x, 880))
        x += 570
    grava(f, "malhas.jpg")


def bases(_=None):
    """As peças de base, montadas a partir dos ficheiros soltos da leve."""
    t, ims, P = M.TRAB, [], M.AQUI / "pecas_leve"
    enc = ("cabeca", "peito", "bracos", "pernas", "pes")
    casos = [("tudo vazio", enc, 28), ("tudo vazio, costas", enc, 206), ("cabeça vazia", ("cabeca",), 28), ("peito vazio", ("peito",), 28), ("peito vazio, costas", ("peito",), 206), ("braços vazios", ("bracos",), 28), ("pernas vazias", ("pernas",), 28), ("pés vazios", ("pes",), 28)]
    for n, vz, a in casos:
        fs = [P / "corpo.glb"] + [P / (f"{q}_t0.glb" if q in vz else f"{q}_t1.glb") for q in enc if not (q == "cabeca" and q in vz)]
        k = carrega(fs, "desenho")
        Pv.ver(None, None, a, 4, (0, 0, 1.08), 2.5, (560, 860), 32, t / "v.png", nova=False)
        ims.append(nome_em(abre(t / "v.png"), f"{n}, {k} tri.", 20))
    grava(grade(ims, 4), "bases.jpg")


def folhas(so=None):
    if so and set(so) & {"malhas", "bases"}:
        for q in so:
            {"malhas": malhas, "bases": bases}[q]()
        return
    ps = M.tudo()
    for n, f in (("comparacao", comparacao), ("vistas", vistas), ("poses", poses_)):
        if not so or n in so:
            f(ps)
