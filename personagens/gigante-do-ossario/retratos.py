"""As imagens de prova, tiradas dos .glb exportados: preview, vistas, silhueta, poses, tamanho do jogo e comparação com o desenho.

  python3 personagens/gigante-do-ossario/retratos.py [preview materiais comparacao vistas silhueta rig jogo]"""
from __future__ import annotations

import math
import pathlib
import sys
import tempfile

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw

AQUI = pathlib.Path(__file__).resolve().parent
PERS = AQUI.parent
sys.dont_write_bytecode = True
if str(AQUI) not in sys.path:
    sys.path.insert(0, str(AQUI))

import animacao as AN  # noqa: E402  (antes de `forma`, que põe outras pastas no caminho)
import forma as FO  # noqa: E402  (põe conceitos/ no caminho)
import cena as Z  # noqa: E402
import postura as PO  # noqa: E402

G = FO.G
LADO = 540                                                   # recorte da câmera do jogo (px)
NOME = "gigante-do-ossario"
VIZINHOS = {"venancio": (["corpo", "peito_t0", "bracos_t0", "pes_t0", "arma_t0"], "venancio-cardo/kits/glb_leve"), "lacaio": (["lacaio-do-ermo_leve"], "lacaio-do-ermo")}


def fonte(t):
    from folha import letra
    return letra(t, False)


# ==========================================================================
# Trazer e pôr em pose
# ==========================================================================
def trazer(versao, nome="besta"):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(AQUI / f"{NOME}{'' if versao == 'cheia' else '_leve'}.glb"))
    novos = [o for o in bpy.data.objects if o not in antes]
    arm = next(o for o in novos if o.type == "ARMATURE")
    ob = next(o for o in novos if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers))
    for o in novos:
        if o not in (arm, ob) and o.type == "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    arm.name = nome
    arm.animation_data_clear()                               # as acções do ficheiro mandavam na pose
    return ob, arm


def posar(arm, p):
    """Leva a pose aos ossos tal como o importador os deixou (só conta o giro desde o descanso)."""
    L = p.leva()
    M0 = {b.name: np.array(b.matrix_local) for b in arm.data.bones}
    M = {n: L[n] @ M0[n] for n in M0}
    for b in arm.pose.bones:
        n, q = b.name, b.parent.name if b.parent else None
        r = M[q] @ np.linalg.inv(M0[q]) @ M0[n] if q else M0[n]
        b.matrix_basis = Matrix(np.linalg.inv(r) @ M[n])
    bpy.context.view_layer.update()


def copia(ob, M=None, nome="gig_copia"):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o = bpy.data.objects.new(nome, me)
    o.matrix_world = (M or Matrix.Identity(4)) @ ob.matrix_world
    bpy.context.scene.collection.objects.link(o)
    return o


def geometria(ob):
    """{osso: vértices} no descanso, para a pose do monte."""
    g = {}
    nomes = {i.index: i.name for i in ob.vertex_groups}
    for v in ob.data.vertices:
        q = max(v.groups, key=lambda x: x.weight)
        g.setdefault(nomes[q.group], []).append(tuple(ob.matrix_world @ v.co))
    return {k: np.array(v) for k, v in g.items()}


def pose(n, geo):
    """Uma pose de prova, ou `acao:quadro`."""
    if ":" in n:
        a, q = n.split(":")
        return AN.acao(a).P[int(q) - 1]
    return PO.POSES[n]()


def vizinho(quem, acao, quadro, pos, rot):
    """Venâncio ou Lacaio, versão leve, numa pose das suas acções."""
    fs, pasta = VIZINHOS[quem]
    antes, aa, base, out = set(bpy.data.objects), set(bpy.data.actions), None, []
    M = Matrix.Translation(pos) @ Matrix.Rotation(math.radians(rot), 4, "Z")
    for f in fs:
        c = PERS / pasta / f"{f}.glb"
        if not c.exists():
            continue
        a0 = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=str(c))
        novos = [o for o in bpy.data.objects if o not in a0]
        arm = next(o for o in novos if o.type == "ARMATURE")
        if base is None:
            base = arm
            ac = next(x for x in bpy.data.actions if x not in aa and x.name.split(".")[0] == acao)
            ad = arm.animation_data or arm.animation_data_create()
            for t in list(ad.nla_tracks):
                ad.nla_tracks.remove(t)
            ad.action = ac
            if ac.slots:
                ad.action_slot = ac.slots[0]
            i, k = ac.frame_range
            bpy.context.scene.frame_set(int(round(i + (k - i) * quadro)))
        else:
            if arm.animation_data:
                arm.animation_data_clear()
            for b in arm.pose.bones:
                if b.name in base.pose.bones:
                    b.matrix_basis = base.pose.bones[b.name].matrix_basis
        bpy.context.view_layer.update()
        for o in novos:
            if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers):
                out.append(copia(o, M, "escala_" + quem))
    for o in [o for o in bpy.data.objects if o not in antes and o not in out]:
        bpy.data.objects.remove(o, do_unlink=True)
    return out


# ==========================================================================
# Câmera e folhas
# ==========================================================================
def foto(az, el, alvo, d, fov, px, am=32, luz=None, brilho=.0, vinheta=0., **k):
    G.luz_apresenta(Z, az if luz is None else luz, None)
    Z.camera(Vector(alvo) + Z.orbita(az, el, d), alvo, fov=fov)
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / "a.png"
        Z.render(f, px, am, **k)
        if brilho or vinheta:
            Z.acabar(f, brilho=brilho, vinheta=vinheta)
        return Image.open(f).convert("RGB")


def letreiro(im, t, tam=20):
    ImageDraw.Draw(im).text((10, 8), t, fill="#E9E6DE", font=fonte(tam))
    return im


def folha(I, n):
    w, h = I[0].size
    T = Image.new("RGB", (w * n, h * math.ceil(len(I) / n)), "#15171D")
    for i, a in enumerate(I):
        T.paste(a, (i % n * w, i // n * h))
    return T


def guarda(im, arq, largura=None):
    """Folhas grandes em PNG de 256 cores, para não pesarem no repositório."""
    if largura and im.width > largura:
        im = im.resize((largura, round(im.height * largura / im.width)), Image.LANCZOS)
    # 60 das 256 cores vão para o que tem cor viva: sem isso o verde dos olhos e a ferrugem saíam cinzentos ou brancos
    a = np.asarray(im).reshape(-1, 3)
    b = a[:: max(1, len(a) // 2_000_000)].astype(int)
    viva = b[(b[:, 1] > b[:, 0] + 30) | (b[:, 0] > b[:, 2] * 1.9) & (b[:, 0] > 60)]
    P = np.asarray(im.quantize(196, method=Image.Quantize.MEDIANCUT).getpalette()[: 196 * 3]).reshape(-1, 3)
    if len(viva) > 100:
        V = Image.fromarray(viva[None].astype(np.uint8))
        P = np.vstack([P, np.asarray(V.quantize(60, method=Image.Quantize.MEDIANCUT).getpalette()[: 60 * 3]).reshape(-1, 3)])
    pal = Image.new("P", (1, 1))
    pal.putpalette(P.astype(np.uint8).tobytes())
    im.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG).save(arq, optimize=True)


def palco(versao, p="desenho", chao=True):
    Z.limpar()
    Z.materiais()
    ob, arm = trazer(versao)
    geo = geometria(ob)
    posar(arm, pose(p, geo))
    if chao:
        G.terreiro(Z)
    return ob, arm, geo


def apresenta(versao, px, am, gente=True):
    """A mesma câmera, luz e companhia da imagem escolhida."""
    palco(versao)
    az, alvo = G.VISTA[2]
    if gente:
        c, s = math.cos(math.radians(az)), math.sin(math.radians(az))
        for sl, ac, qd, pos, rot in G.ESCALA[2]:
            Z.personagem(sl, ac, qd, (pos[0] * c - pos[1] * s, pos[0] * s + pos[1] * c, 0), rot + az)
    G.luz_apresenta(Z, az, None)
    Z.camera(Vector((0, 0, alvo - .40)) + Z.orbita(az, 2.5, 13.5), (0, 0, alvo - .50), fov=24)
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / "a.png"
        Z.render(f, px, am)
        Z.acabar(f)
        return Image.open(f).convert("RGB")


def preview(pasta, k=1.0):
    im = apresenta("cheia", (int(1800 * k), int(1560 * k)), int(72 * k) + 8, False)
    w, h = im.size
    im.crop((int(w * .12), int(h * .06), int(w * .74), int(h * .84))).save(pasta / "preview.png", optimize=True)


def comparacao(pasta, k=.6):
    px = (int(1800 * k), int(1560 * k))
    D = Image.open(AQUI / "conceitos" / "proposta_2.png").convert("RGB").resize(px, Image.LANCZOS)
    I = [letreiro(D, "desenho escolhido", 26)]
    for v, t in (("cheia", "modelo, cheia"), ("leve", "modelo, leve (a do jogo)")):
        I.append(letreiro(apresenta(v, px, 40), t, 26))
    folha(I, 3).save(pasta / "comparacao.jpg", quality=88)


CLOSES = [("crânio", 27, 6, (.05, -1.62, 1.92), 9, 9.5), ("crânio, de lado", 105, 4, (.1, -1.5, 1.95), 9, 10.5), ("punho", 6, 14, (-1.30, -1.25, .45), 9, 7.0), ("punho, por dentro", 75, 10, (-1.25, -1.2, .45), 9, 7.0),
          ("crista", 40, 14, (0, .1, 2.75), 11, 11.5), ("garupa e mortalha", 150, 16, (0, 1.1, 1.45), 11, 12)]


def vistas(pasta, k=1.0):
    I = []
    for v in ("cheia", "leve"):
        palco(v)
        px, am = (int(620 * k), int(560 * k)), 28
        for t, az, el, alvo, d, f in (("frente", 0, 4, (0, 0, 1.75), 13, 19), ("costas", 180, 8, (0, 0, 1.75), 13, 19), ("esquerda dela", 90, 5, (0, -.45, 1.75), 13, 19), ("direita dela", -90, 5, (0, -.45, 1.75), 13, 19),
                                      ("de cima", 0, 88, (0, -.4, 1.2), 14, 20)):
            I.append(letreiro(foto(az, el, alvo, d, f, px, am, brilho=.35), f"{v}: {t}"))
        for t, *c in CLOSES:
            I.append(letreiro(foto(*c, px, am, brilho=.3), f"{v}: {t}"))
        I.append(letreiro(_barro(lambda: foto(31, 4, (0, 0, 1.75), 13, 19, px, am)), f"{v}: só a forma"))
    guarda(folha(I, 6), pasta / "vistas.png", 2700)


def _barro(f):
    m = bpy.data.materials.new("_barro")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (.42, .40, .36, 1), .8
    s = bpy.context.scene.view_layers[0]
    s.material_override = m
    im = f()
    s.material_override = None
    return im


def silhueta(pasta):
    I = []
    for v in ("cheia", "leve"):
        palco(v, chao=False)
        for az, el in ((0, 6), (31, 6), (90, 6), (180, 6), (0, 42), (140, 42)):
            d = Vector((0, 0, .3 if az == 140 else 0))         # visto de trás a 42°, o chifre sobe
            Z.camera(Vector((0, 0, 1.75)) + d + Z.orbita(az, el, 14), Vector((0, 0, 1.75)) + d, escala=5.4)
            with tempfile.TemporaryDirectory() as t:
                Z.silhueta(pathlib.Path(t) / "a.png", (420, 380))
                im = Image.open(pathlib.Path(t) / "a.png").convert("RGB")
            ImageDraw.Draw(im).text((8, 6), f"{v}, {az}°{', a 42°' if el == 42 else ''}", fill="#444", font=fonte(17))
            I.append(im)
    folha(I, 6).save(pasta / "silhueta.png", optimize=True)


PROVA = [("idle-loop:1", "idle q 1 (o desenho)"), ("stomp-loop:10", "stomp q 10 (aviso)"), ("stomp-loop:19", "stomp q 19"), ("stomp-loop:22", "stomp q 22 (acerto)"), ("stomp-loop:40", "stomp q 40"),
         ("stomp-loop:55", "stomp q 55 (aviso)"), ("stomp-loop:67", "stomp q 67 (acerto)"), ("walk-loop:10", "walk q 10"), ("walk-loop:28", "walk q 28"), ("spawn:21", "spawn q 21"), ("death:20", "death q 20"), ("death:67", "death q 67")]


def rig(pasta, versao="leve", quais=None, k=1.0, am=16):
    ob, arm, geo = palco(versao)
    I = []
    for n, t in PROVA:
        if quais and n not in quais:
            continue
        posar(arm, pose(n, geo))
        z = {"death:67": .45, "death:20": 1.2, "spawn:21": 1.1}.get(n, 1.8)
        for r, az, el in (("frente", 0, 5), ("diagonal", -50, 8), ("lado", 90, 6), ("42°", 20, 42), ("42°, costas", 200, 42)):
            I.append(letreiro(foto(az, el, (0, -.2, z), 14, 19.5, (int(500 * k), int(450 * k)), am, brilho=.3), f"{t}: {r}", 17))
    im = folha(I, 5)
    if pasta:
        guarda(im, pasta / "rig_teste.png", 1750)
    return im


def jogo(pasta):
    """Câmera do jogo: 42° abaixo da horizontal, 32° de campo, 14 m, 720 linhas. Seis ângulos, o golpe e a besta inteira em 64 px."""
    ob, arm, geo = palco("leve")
    vizinho("venancio", "idle-loop", 0, (0, 0, 0), 0)
    vizinho("lacaio", "idle-loop", 0, (0, 0, 0), 0)
    P = {q: [o for o in bpy.data.objects if o.name.startswith("escala_" + q)] for q in ("venancio", "lacaio")}
    M0 = {o.name: o.matrix_world.copy() for q in P.values() for o in q}
    G.luz_apresenta(Z, 20, None)
    Z.ambiente("#6F7C94", .22, Z.NEVOA, Z.NOITE)

    def uma(p, az, vira=0):
        posar(arm, pose(p, geo))
        a = math.radians(az)
        for q, x in (("venancio", -2.35), ("lacaio", 2.25)):      # sempre dos dois lados, a olhar para a câmera
            R = Matrix.Rotation(a, 4, "Z")
            for o in P[q]:
                o.matrix_world = R @ Matrix.Translation((x, -1.1, 0)) @ M0[o.name]
        G.luz_apresenta(Z, az + 20, None)
        Z.ambiente("#6F7C94", .22, Z.NEVOA, Z.NOITE)
        # só o meio da imagem de 1280 x 720, à mesma escala
        Z.camera(Vector((0, 0, 1.0)) + Z.orbita(az, 42, 14), (0, 0, 1.0), fov=2 * math.degrees(math.atan(math.tan(math.radians(16)) * LADO / 720)), shift=(0, 60 / LADO))
        with tempfile.TemporaryDirectory() as t:
            f = pathlib.Path(t) / "a.png"
            Z.render(f, (LADO, LADO), 24)
            return Image.open(f).convert("RGB")
    ang = [(0, "frente"), (45, "45"), (90, "lado"), (180, "costas"), (225, "225"), (315, "315")]
    A_ = [(uma("desenho", a), f"{t}" + ("°" if t.isdigit() else "")) for a, t in ang]
    B_ = [(uma("stomp-loop:10", a), f"golpe, {t}" + ("°" if t.isdigit() else "")) for a, t in ang]
    L = LADO
    T = Image.new("RGB", (L * 6, L * 2 + 350), "#15171D")
    for i, (im, t) in enumerate(A_ + B_):
        T.paste(letreiro(im.copy(), t), (i % 6 * L, i // 6 * L))
    ImageDraw.Draw(T).text((10, L * 2 + 8), "a besta inteira em 64 px de alto: tamanho real, e seis delas ampliadas 3 vezes", fill="#E9E6DE", font=fonte(18))
    p64 = [im.resize((round(L * 64 / 330),) * 2, Image.LANCZOS) for im, _ in A_ + B_]
    x = 10
    for p in p64:
        T.paste(p, (x, L * 2 + 90))
        x += p.width + 6
    for i in (0, 3, 6, 9, 7, 11):
        p = p64[i].crop((9, 3, p64[i].width - 9, p64[i].height - 3))
        T.paste(p.resize((p.width * 3, p.height * 3), Image.NEAREST), (x + 10, L * 2 + 36))
        x += p.width * 3 + 10
    guarda(T, pasta / "tamanho_jogo.png")


CLOSES_MAT = [("crânio", 27, 6, (.05, -1.62, 1.92), 9, 9.5), ("punho", 6, 14, (-1.30, -1.25, .45), 9, 7.0), ("crista", 40, 14, (0, .1, 2.75), 11, 11.5), ("mortalha", 150, 16, (0, 1.1, 1.45), 11, 12), ("argola", 50, 6, (.55, -2.15, 1.12), 9, 6.5)]


def do_alto(az, px, am=32):
    """A câmera do jogo (42°, 14 m), aproximada para se ver a pintura."""
    G.luz_apresenta(Z, az + 20, None)
    Z.ambiente("#6F7C94", .22, Z.NEVOA, Z.NOITE)
    Z.camera(Vector((0, 0, 1.4)) + Z.orbita(az, 42, 14), (0, 0, 1.4), fov=20)
    with tempfile.TemporaryDirectory() as t:
        f = pathlib.Path(t) / "a.png"
        Z.render(f, px, am)
        return Image.open(f).convert("RGB")


def materiais(pasta, k=1.0):
    """materiais_preview.png: desenho, cheia e leve na mesma câmera; closes das duas; câmera do jogo de frente e de costas."""
    L_ = int(1080 * k)
    px = (int(L_ / .62), int(L_ / .62 * 1560 / 1800))
    corta = lambda im: im.crop((int(px[0] * .13), int(px[1] * .06), int(px[0] * .13) + L_, int(px[1] * .82)))  # noqa: E731
    A_ = [letreiro(corta(Image.open(AQUI / "conceitos" / "proposta_2.png").convert("RGB").resize(px, Image.LANCZOS)), "desenho escolhido", 26)]
    B_, C_ = [], []
    for v, t in (("cheia", "cheia (2048)"), ("leve", "leve (1024), a do jogo")):
        A_.append(letreiro(corta(apresenta(v, px, 48, False)), t, 26))
        palco(v)
        c = L_ * 3 // 5
        B_ += [letreiro(foto(*q, (c, int(c * .92)), 32, brilho=.3), f"{v}: {n}") for n, *q in CLOSES_MAT]
        c = L_ * 3 // 4
        C_ += [letreiro(do_alto(az, (c, int(c * .85))), f"{v}: câmera do jogo, {n}") for n, az in (("frente", 15), ("costas", 195))]
    F_ = [folha(A_, 3), folha(B_, 5), folha(C_, 4)]
    T = Image.new("RGB", (F_[0].width, sum(f.height for f in F_)), "#15171D")
    y = 0
    for f in F_:
        T.paste(f, (0, y))
        y += f.height
    guarda(T, pasta / "materiais_preview.png")


TUDO = {"preview": preview, "materiais": materiais, "comparacao": comparacao, "vistas": vistas, "silhueta": silhueta, "rig": rig, "jogo": jogo}


def tirar(pasta=AQUI, quais=None):
    for n in quais or TUDO:
        TUDO[n](pasta)
        print("[retratos]", n, flush=True)


if __name__ == "__main__":
    tirar(AQUI, sys.argv[1:] or None)
