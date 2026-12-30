"""Imagens de prova das armas do jogo, sempre a partir dos `.glb` entregues e dos encaixes de `armas.json`.

    LACAIO_CACHE=<pasta> BRUXA_TRAB=<pasta> python3 personagens/bruxa-do-fogo/provas_armas.py [--so varinha ...] [--que solo perto mao pega jogo folha] [--versao cheia leve] [--apagada]

`solo` e `perto`: a arma sozinha; `mao`: na mão dela, na pose e com a luz do desenho; `pega`: a mão de perto; `jogo`: câmera do jogo (42 graus, 14 m).
O fogo é o do desenho, posto no ponto que `armas.json` indica: não faz parte do modelo.
"""
import argparse
import json
import math

import armas_jogo as J  # primeiro: põe os caminhos

import bpy  # noqa: E402
import numpy as np  # noqa: E402
from mathutils import Matrix  # noqa: E402

D, A, Z, K, V, P3b, Fo = J.D, J.D.A, J.D.Z, J.D.K, J.D.V, J.D.P3b, J.D.Fo
A3, h4 = J.A3, J.h4
TRAB = J.pathlib.Path(J.os.environ["BRUXA_TRAB"]) / "armas"
REG = lambda: json.loads((J.AQUI / "armas.json").read_text())["armas"]  # noqa: E731


def importa(nome, versao, G=np.eye(4), aceso=True):
    antes = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(J.AQUI / ("pecas" if versao == "cheia" else "pecas_leve") / f"arma_{nome}.glb"))
    novos = [o for o in bpy.data.objects if o not in antes]
    for o in novos:
        o.matrix_world = Matrix((G @ np.array(o.matrix_world)).tolist())
        if not aceso and o.type == "MESH":
            for n in o.active_material.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Emission Strength"].default_value = 0
    bpy.context.view_layer.update()
    return novos


def ponto_da_chama(nome, G):
    """Ponto da chama no mundo; G = desenho -> mundo."""
    c = REG()[nome]["chama"]
    return (G @ np.r_[c.get("y", 0), 0, c["metros"], 1])[:3]


def fogo(nome, p, cel=.003):
    c = REG()[nome]["chama"]
    A.lume(p, c["largura"], c["altura"], c["luz"], 3, faul=22, cel=.0018 if nome == "varinha" else cel)


def sozinha(nome, versao, k, am, quais, aceso=True, chama=True):
    Z.limpar()
    D.materiais()
    R = D.giro((0, 1, 0), A.GIRA[nome]) @ D.giro((0, 0, 1), {"livro": 24, "orbe": 0}.get(nome, 0))
    importa(nome, versao, h4(R @ J.FICHEIRO[nome].T), aceso)
    if chama:
        fogo(nome, ponto_da_chama(nome, h4(R)), .0025)
    al, h = A.QUADRO[nome]
    el = dict(livro=24, orbe=10).get(nome, 6)
    if "solo" in quais:
        al = R @ A3(*al)
        A.luzes_solo(1.0, al)
        Z.camera(Z.Vector(tuple(al)) + Z.orbita(0, el, 6), tuple(al), fov=math.degrees(2 * math.atan(h / 12)))
        K.bate(Z, TRAB / f"solo_{nome}_{versao}.png", (int(900 * k), int(1900 * k)), am, .30, chama)
    if "perto" in quais:
        p = ponto_da_chama(nome, h4(R)) + A3(*dict(varinha=(-.012, 0, -.050), orbe=(0, 0, -.04), livro=(0, 0, .02), cajado=(-.05, 0, .02))[nome])
        A.luzes_solo(1.0, p)
        Z.camera(Z.Vector(tuple(p)) + Z.orbita(-14, max(el, 14), 6), tuple(p), fov=math.degrees(2 * math.atan(A.PERTO[nome] / 12)))
        K.bate(Z, TRAB / f"perto_{nome}_{versao}.png", (int(660 * k), int(840 * k)), am, .30, chama)


def lugar(nome, mats, versao, rest=None):
    """Matriz do objeto importado, com as contas do glTF: osso posto x encaixe."""
    from scipy.spatial.transform import Rotation
    enc = REG()[nome]["encaixe"]
    o = enc["osso"].replace("mixamorig:", "")
    M_ = mats[o] @ (rest or J.descanso(versao))[o]
    if "flutua" in enc:
        p = (M_ @ np.r_[enc["posicao"], 1])[:3] + J.YUP @ A3(*enc["flutua"]["acima"])
        return h4(t=p)
    return M_ @ h4(Rotation.from_quat(enc["rotacao"]).as_matrix(), enc["posicao"]) @ h4(J.YUP.T)


def corpo(nome, versao):
    """O modelo entregue, na pose do desenho, como malha solta."""
    TRAB.mkdir(parents=True, exist_ok=True)
    velho = D.AQUI
    arq = J.AQUI / f"{J.M.NOME[versao]}.glb"
    import mexer
    g = mexer.Glb(arq)
    g.sem_acoes() if callable(getattr(g, "sem_acoes", None)) else None
    g.grava(TRAB / f"corpo_{versao}.glb")
    D.AQUI = velho
    ma, arm, e = V.poe(D.pose(nome), versao, arquivo=TRAB / f"corpo_{versao}.glb")
    dep = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ma.evaluated_get(dep), preserve_all_data_layers=True, depsgraph=dep)
    o = bpy.data.objects.new("fig_bruxa", me)
    bpy.context.scene.collection.objects.link(o)
    o.matrix_world = ma.matrix_world.copy()
    for x in (ma, arm):
        bpy.data.objects.remove(x, do_unlink=True)
    return e


def na_mao(nome, versao, k, am, quais, chama=True, aceso=True):
    Z.limpar()
    Z.NEVOA = K.NEVOA
    D.materiais()
    e = corpo(nome, versao)
    arma = "varinha" if nome == "lancar" else nome
    G = lugar(arma, e.matrizes(), versao)
    importa(arma, versao, G, aceso)
    G = G @ h4(J.FICHEIRO[arma])                                       # desenho -> mundo
    if chama:
        p = ponto_da_chama(arma, G)
        fogo(arma, p)
        if arma == "varinha" and "pega" not in quais:
            D.risco(p)
        if nome == "livro":
            palma = e.leva("RightHand", e.h0("RightHand") + J.PALMA)
            Fo.acende(Z, palma + A3(0, 0, .03), np.eye(3), [[(x * .6, y * .6, z, r * .62) for x, y, z, r in q] for q in Fo.TOCHA], 12, 1.75, 11., K.LUME, .003, (-.3, 0), 16, 1.2)
        for l, alto, longe, sem, w in (("Left", .27, 1.15, 5, 5.0), ("Right", .15, .85, 14, 3.0)):
            s = 1 if l == "Left" else -1
            h = e.leva(l + "Foot", A3(s * .180, .030, .024))
            P3b.solto(Z, h, P3b.lume_do_pe(alto, longe), sem, .003, [((0, .12, .10), w), ((s * .12, -.05, .05), w * .3), ((-s * .11, -.12, .05), w * .25)], torce=(.013, .011, .006), solta=.12, come=.40)
    bpy.context.view_layer.update()
    P3b.chao(Z)
    az, al, h = D.VISTA[nome]
    if "mao" in quais:
        A.luz(az)
        Z.camera(Z.Vector(al) + Z.orbita(az, 5, 9.5), al, fov=math.degrees(2 * math.atan(h / 19)))
        K.bate(Z, TRAB / f"mao_{nome}_{versao}.png", (int(1160 * k), int(1900 * k)), am, .30, chama)
    if "jogo" in quais:
        for q, a in (("jf", az), ("jc", 180 + az)):
            A.luz(a, 1.12)
            al_ = (dict(varinha=-.16, orbe=-.08, livro=.06, cajado=-.20)[nome], 0, 1.0)
            Z.camera(Z.Vector(al_) + Z.orbita(a, 42, 14), al_, fov=11.0)
            K.bate(Z, TRAB / f"{q}_{nome}_{versao}.png", (int(660 * k), int(840 * k)), am, .25, chama)
    if "pega" in quais:
        l = "Left" if nome == "livro" else "Right"
        p = e.leva(l + "Hand", e.h0(l + "Hand") + A3(.07 if l == "Left" else -.07, 0, -.02))
        if nome == "varinha":
            p = (G @ A3(0, 0, .045, 1))[:3]
        for i, (a, el) in enumerate(D.DEDOS if nome == "varinha" else ((-35, 10), (60, 10))):
            A.luz(a)
            Z.camera(Z.Vector(tuple(p)) + Z.orbita(a, el, 6), tuple(p), fov=3.0 if nome == "varinha" else 4.4)
            K.bate(Z, TRAB / f"pega{i}_{nome}_{versao}.png", (int(800 * k), int(800 * k)), am, .30, chama)


DESENHO = dict(varinha=(24, 2230, 333, 2514), orbe=(24, 3563, 333, 3847), livro=(24, 4897, 333, 5181), cajado=(24, 6231, 333, 6616))      # as vistas de perto em conceitos/armas_2.jpg
TITULO = dict(varinha="Varinha", orbe="Orbe", livro="Livro", cajado="Cajado")


def folha(L=1000, M_=24, G=12):
    """Uma coluna: de cada arma o desenho, a cheia e a leve; ela com a arma na mão; e a leve na câmera do jogo."""
    from PIL import Image, ImageDraw

    import folha as Fl
    reg, blocos = REG(), []
    fundo, claro, cinza = (21, 23, 29), (241, 238, 228), (178, 182, 190)
    abre = lambda n: Image.open(TRAB / f"{n}.png").convert("RGB")  # noqa: E731

    def texto(t, tam, cor, topo=4):
        b = Image.new("RGB", (L, topo + int(tam * 1.3) + 4), fundo)
        ImageDraw.Draw(b).text((M_, topo), t, font=Fl.letra(tam), fill=cor)
        blocos.append(b)

    def fila(ims, nomes, alt):
        w = (L - 2 * M_ - G * (len(ims) - 1)) // len(ims)
        b = Image.new("RGB", (L, alt + 38 + G), fundo)
        for i, (im, t) in enumerate(zip(ims, nomes)):
            b.paste(Fl.recorta(im, w, alt), (M_ + i * (w + G), 0))
            ImageDraw.Draw(b).text((M_ + i * (w + G), alt + 6), t, font=Fl.letra(22), fill=cinza)
        blocos.append(b)
    conc = Image.open(J.AQUI / "conceitos" / "armas_2.jpg").convert("RGB")
    texto("Bruxa do Fogo: as armas no jogo", 48, claro, 18)
    texto("O fogo é efeito à parte. A versão leve é a do celular.", 25, cinza)
    for n in D.NOMES:
        r = reg[n]
        texto(TITULO[n], 44, claro, 22)
        texto(f"{r['cheia']['triangulos']} triângulos na cheia, {r['leve']['triangulos']} na leve", 24, cinza)
        fila([conc.crop(DESENHO[n]), abre(f"perto_{n}_cheia"), abre(f"perto_{n}_leve")], ("Desenho", "Cheia", "Leve"), 385 if n == "cajado" else 290)
        w, w2, alt = 520, L - 2 * M_ - 520 - G, 850
        b = Image.new("RGB", (L, alt + 38 + G), fundo)
        b.paste(Fl.recorta(abre(f"mao_{n}_cheia"), w, alt), (M_, 0))
        for i, q in enumerate(("jf", "jc")):
            im = abre(f"{q}_{n}_leve")
            if n == "cajado":                                          # a cabeça do cajado fica no alto da imagem
                im = im.crop((0, 0, im.width, im.width))
            b.paste(Fl.recorta(im, w2, (alt - G) // 2), (M_ + w + G, i * ((alt - G) // 2 + G)))
        for x, t in ((M_, "Na mão"), (M_ + w + G, "No jogo, versão leve, de frente e de costas")):
            ImageDraw.Draw(b).text((x, alt + 6), t, font=Fl.letra(20), fill=cinza)
        blocos.append(b)
        if n == "varinha":
            fila([abre("pega0_varinha_cheia"), abre("pega1_varinha_cheia")], ("Como ela segura", "Vista de cima"), 380)
    T = Image.new("RGB", (L, sum(x.height for x in blocos) + M_), fundo)
    y = 0
    for x in blocos:
        T.paste(x, (0, y))
        y += x.height
    Fl.grava(T, J.AQUI / "renders" / "armas_modelo.jpg", 2.6e6)


def medir(versao):
    """Folga (mm) entre a arma, na pose de prova, e cada peça do corpo; distância da chama à cara."""
    import esqueleto as E
    import montar
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    pecas = [p for q in J.M.ENCAIXES for p in J.M.ler(q, versao)]
    for n in D.NOMES:
        Z.limpar()
        e = E.Esqueleto()
        D.pose(n)(e)
        mats = e.matrizes()
        G = lugar(n, mats, versao)
        Q = [np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in importa(n, versao, G) if o.type == "MESH"]
        tri = [np.array([t.vertices[:] for t in (o.data.calc_loop_triangles(), o.data.loop_triangles)[1]]) for o in bpy.data.objects if o.type == "MESH"]
        P = np.vstack([(v[t][:, None] * np.random.default_rng(1).dirichlet((1, 1, 1), 60)[None, :, :, None]).sum(2).reshape(-1, 3) for v, t in zip(Q, tri)])
        fora = {}
        for p in pecas:
            V = montar.deforma(p, mats)
            b = BVHTree.FromPolygons(V.tolist(), p.F.tolist())
            fora[p.nome] = min(b.find_nearest(Vector(x), .5)[3] or 9 for x in P[::3].tolist() if b.find_nearest(Vector(x), .5)[3] is not None) if min(np.linalg.norm(V - P.mean(0), axis=1)) < 1.6 and any(b.find_nearest(Vector(x), .5)[0] for x in P[::50].tolist()) else 9
            if p.nome.startswith("mao"):                               # quanto a arma entra na mão
                x = [b.find_nearest(Vector(q), .03) for q in P[::2].tolist()]
                f = [(Vector(q) - h[0]).dot(h[1]) for q, h in zip(P[::2].tolist(), x) if h[0] is not None]
                print(f"   {p.nome}: a arma entra até {max(0, -min(f, default=0)) * 1000:.1f} mm; a menos de 2 mm da pele {np.mean(np.abs(f) < np.float64(.002)) if f else 0:.0%}")
            if p.nome == "cabeca":
                c = ponto_da_chama(n, G @ h4(J.FICHEIRO[n]))
                print(f"[{versao}/{n}] chama à cabeça: {b.find_nearest(Vector(c.tolist()))[3]:.2f} m; chama em {np.round(c, 2)}")
        print("   mais perto (mm):", {k: round(v * 1000) for k, v in sorted(fora.items(), key=lambda x: x[1])[:9]}, "| gola", {k: round(v * 1000) for k, v in fora.items() if k.startswith(("gola", "cabeca", "cabelo", "tranca")) and v < 1}, flush=True)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--so", nargs="*", default=D.NOMES)
    a.add_argument("--que", nargs="*", default=["solo", "perto", "mao", "pega", "jogo", "folha"])
    a.add_argument("--versao", nargs="*", default=["cheia", "leve"])
    a.add_argument("--k", type=float, default=1.0)
    a.add_argument("--am", type=int, default=48)
    a.add_argument("--apagada", action="store_true", help="sem brasas nem fogo: só a tinta")
    a.add_argument("--sem-fogo", action="store_true", help="com as brasas, sem a chama do efeito")
    a = a.parse_args()
    if a.que == ["medir"]:
        return [medir(v) for v in a.versao]
    TRAB.mkdir(parents=True, exist_ok=True)
    ch = not (a.apagada or a.sem_fogo)
    for n in a.so:
        for v in a.versao:
            if {"solo", "perto"} & set(a.que):
                sozinha(n, v, a.k, a.am, a.que, not a.apagada, ch)
            if {"mao", "jogo"} & set(a.que):
                na_mao(n, v, a.k, a.am, set(a.que) - {"pega"}, ch, not a.apagada)
            if "pega" in a.que:
                na_mao(n, v, a.k, a.am, {"pega"}, False, not a.apagada)
    if "folha" in a.que:
        folha()


if __name__ == "__main__":
    main()
