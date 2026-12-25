"""Corta e junta: o corpo aprovado do lacaio mais as peças novas de cada pessoa. Usado por `modelo.py`.

Corpo, linho, gola, pesos, esqueleto e atlas são lidos do .glb do lacaio, que não muda. As peças vêm de `pecas.py` e a pintura delas de
`tinta.py`. Saem uma malha, um material e a T-pose como descanso, sem animações.
"""
import io
import json
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
LACAIO = AQUI.parent / "lacaio-do-ermo"
sys.path[:0] = [p for p in (str(AQUI), str(LACAIO), str(AQUI.parents[1] / "estudio")) if p not in sys.path]
import variantes as VR  # noqa: E402

import pecas as PC  # noqa: E402

N = VR.N
NOMES = {"aldara": "aldara-tourem", "rui": "rui-fragoso", "telo": "telo-alvao"}
TETO = {"cheia": 14000, "leve": 4999}
LADO = VR.LADO


def arquivo(quem, versao, ext=".glb"):
    n = NOMES[quem]
    return AQUI / n / f"{n}{'' if versao == 'cheia' else '_leve'}{ext}"


# ==========================================================================
# 1. O que fica do lacaio
# ==========================================================================
class Base(VR.Pronto):
    def __init__(self, versao):
        super().__init__(versao)
        px = np.c_[self.uv[..., 0].mean(1), 1 - self.uv[..., 1].mean(1)] * 1024
        d, mm = self.dono, self.co * 1000
        self.mm = mm
        self.arma = d == "sec_arma"
        self.cabeca = d == "mixamorig:Head"
        self.linho = (d == "sec_capa") & (px[:, 0] > 466)
        self.pontas = d == "sec_linho"
        tronco = np.isin(d, ["mixamorig:Spine2", "mixamorig:Spine1", "mixamorig:LeftArm", "mixamorig:RightArm"])
        self.obst = PC.Obst({"cranio": mm[self.cabeca], "linho": mm[self.linho], "capa": mm[self.capa], "corpo": mm[tronco]})

    def cranio_escondido(self, chapeu=False, folga=.115):
        """Triângulos do crânio debaixo do pano, a mais de ~15 mm da beira do rosto. A face e o fundo das órbitas ficam."""
        from scipy.spatial import cKDTree
        us, vs = np.linspace(0, 1, 60), np.linspace(0, 1, 60)
        G = PC.calota(us, vs)
        kd = cKDTree(G.reshape(-1, 3))
        q = self.mm * [1, 1, 1]
        q[..., 0] = np.abs(q[..., 0])
        _, i = kd.query(q)
        u = us[i // 60]
        face = (q[..., 1] < -36) & (q[..., 0] < 58) & (q[..., 2] < 1548)
        fora = self.cabeca & ((u > folga) & ~face).all(1)
        if chapeu:                                            # e tudo o que entra na copa
            L, _ = PC._no_chapeu(self.mm)
            fora |= self.cabeca & ((L[..., 2] > -2).all(1) | (L[..., 2] > 7).any(1))
        return fora

    def pontas_curtas(self, c, fator=.50):
        """As pontas do linho do Telo com metade do comprimento, encolhidas a partir do nó; a UV não muda."""
        x = c["co"] * 1000
        s = np.clip((1337 - x[..., 2]) / 410, 0, 1)
        y = x.copy()
        y[..., 2] = 1337 - (1337 - x[..., 2]) * (1 - (1 - fator) * PC.liso(0, .5, s))
        y[..., 1] = x[..., 1] + (-172 - x[..., 1]) * 0
        c["no"], c["co"] = VR._girar_normais(x, y, c["no"]), y / 1000
        return c


def franja(b):
    """A palha que sobra por baixo do avental: a camada de baixo da capa de s 300 para fora, dos lados e atrás."""
    import baixa as B
    import capa as K
    import capa_variantes as CV
    cheia = b.versao == "cheia"
    todos = K.feixes(b.versao)
    out = []
    for painel in "ETD":
        fs = [f for f in todos["baixo"] if f.painel == painel]
        g = [abs(np.degrees(np.remainder(float(K.th_de("baixo", (f.a + f.b) / 2, 420.0)) + np.pi, 2 * np.pi) - np.pi)) for f in fs]
        fs = [f for f, a in zip(fs, g) if a > 55]
        m = B._folha(fs, "baixo", (300, 354), (300,), not cheia)
        CV.reler(m, "baixo", lambda s: s)
        CV._sem_boca(m)
        V, F = np.array(m.V, float), np.array(m.F, int)
        # nasce por dentro do couro e as pontas saem por baixo dele, abertas: é a beirada clara que recorta o quadrado
        r = np.hypot(V[:, 0], V[:, 1])
        s = np.array([i[2] for i in m.inf])
        V[:, :2] *= (1 + (-16 + 62 * PC.liso(372, 450, s)) / r)[:, None]
        V[:, 2] -= 10 * PC.liso(372, 440, s)
        uv = CV._uv(m)
        co = V[F]
        J, W = VR._pesos(b.ossos, PC.pesos("franja", co), F.shape)
        out.append({"co": co / 1000, "no": CV.normais(m), "uv": np.stack([uv[..., 0], 1 - uv[..., 1]], -1), "J": J, "W": W})
    return VR.juntar(*out)


def _correia(b, P):
    """A correia segue a palha que tem por baixo, painel por painel, e larga-a abaixo da beirada para seguir o tabuleiro."""
    from scipy.spatial import cKDTree
    c = b.cantos(b.capa)
    Q = P.copy()                                              # no ombro copia a palha de um palmo abaixo, que é a que sobe por cima dela
    Q[..., 2] -= 38 * PC.liso(1240, 1300, P[..., 2]) * PC.liso(1368, 1348, P[..., 2])
    _, i = cKDTree(c["co"].reshape(-1, 3) * 1000).query(Q.reshape(-1, 3), k=4)
    J, W = c["J"].reshape(-1, 4)[i], c["W"].reshape(-1, 4)[i].astype(float)
    W /= W.sum(-1, keepdims=True)
    w = PC.liso(995, 1085, P[..., 2])
    out = {n: ((J == k) * W).sum((1, 2)).reshape(w.shape) / 4 * w for k, n in enumerate(b.ossos) if (J == k).any()}
    return out | {"sec_arma": 1 - w}


def montar(quem, b):
    """(cantos da malha inteira, {peça: fatia de triângulos}, {peça: Peca})"""
    fica = ~b.arma
    if quem in ("aldara", "telo"):
        fica &= ~b.cranio_escondido(quem == "aldara")
    if quem == "rui":
        fica &= ~b.folhas & ~b.pontas
    if quem == "telo":
        fica &= ~b.pontas
    partes, nomes = [b.cantos(fica)], ["corpo"]
    if quem == "telo":
        partes.append({k: v.copy() for k, v in b.cantos(b.pontas).items()})
        b.pontas_curtas(partes[-1])
        nomes.append("pontas")
    if quem == "rui":
        partes.append(franja(b))
        nomes.append("franja")
    novas = PC.pecas_de(quem, b.versao, b.obst, b.rest["sec_arma"])
    for n, p in novas.items():
        J, W = VR._pesos(b.ossos, _correia(b, p.co) if n == "correia" else PC.pesos(n, p.co), p.co.shape[:2])
        uv = p.uv / 1024
        partes.append({"co": p.co / 1000, "no": p.normais(), "uv": np.stack([uv[..., 0], 1 - uv[..., 1]], -1), "J": J, "W": W})
        nomes.append(n)
    fat, i = {}, 0
    for n, p in zip(nomes, partes):
        fat[n] = slice(i, i + len(p["co"]))
        i += len(p["co"])
    return VR.juntar(*partes), fat, novas


# ==========================================================================
# 2. Gravar
# ==========================================================================
def gravar(quem, b, c, imagens):
    a, o = VR.Arquivo(), b.j
    v, F = VR.soldar(c)
    at = {k: a.acessor((v[k] @ VR.G2B).astype("<f4"), "VEC3", alvo=34962, limites=k == "POSITION") for k in ("POSITION", "NORMAL")}
    at["TEXCOORD_0"] = a.acessor(np.round(np.clip(v["TEXCOORD_0"], 0, 1) * 65535).astype("<u2"), "VEC2", alvo=34962, norma=True)
    at["JOINTS_0"] = a.acessor(v["JOINTS_0"].astype("u1"), "VEC4", alvo=34962)
    at["WEIGHTS_0"] = a.acessor(v["WEIGHTS_0"].astype("u1"), "VEC4", alvo=34962, norma=True)
    malha = {"name": quem, "primitives": [{"attributes": at, "indices": a.acessor(F.ravel().astype("<u2"), "SCALAR", alvo=34963), "material": 0}]}
    velhas = VR.imagens(o, b.b)
    imgs = [None] * len(velhas)
    for k, (i, _) in velhas.items():
        imgs[i] = {"name": f"mosteiro_{k}", "mimeType": o["images"][i]["mimeType"], "bufferView": a.vista(imagens[k])}
    # esqueleto: os nós do lacaio ficam na pose do parado dele; aqui voltam ao descanso (T-pose)
    pele = o["skins"][0]
    ibm = N.vetor(o, b.b, pele["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
    mundo = {i: np.linalg.inv(ibm[k]) for k, i in enumerate(pele["joints"])}
    nos = [dict(n) for n in o["nodes"]]
    pai = {f: i for i, n in enumerate(nos) for f in n.get("children", ())}
    from mathutils import Matrix
    for i, M in mundo.items():
        L = np.linalg.inv(mundo[pai[i]]) @ M if pai.get(i) in mundo else M
        t, q, _ = Matrix(L.tolist()).decompose()
        nos[i] = {k: x for k, x in nos[i].items() if k in ("name", "children")} | {"translation": [round(x, 7) for x in t], "rotation": [round(x, 8) for x in (q.x, q.y, q.z, q.w)]}
    im = next(i for i, n in enumerate(nos) if "mesh" in n)
    nos[im] = {"name": quem, "mesh": 0, "skin": 0}
    raiz = pai[im]
    nos[raiz]["name"] = NOMES[quem]
    mat = json.loads(json.dumps(o["materials"][0])) | {"name": "mosteiro", "doubleSided": True}
    j = {"asset": {"version": "2.0", "generator": "mosteiro/modelo.py"}, "extensionsUsed": o["extensionsUsed"], "scene": 0, "scenes": o["scenes"], "nodes": nos, "meshes": [malha],
         "skins": [{**pele, "name": NOMES[quem], "inverseBindMatrices": a.acessor(N.vetor(o, b.b, pele["inverseBindMatrices"]).astype("<f4"), "MAT4")}],
         "materials": [mat], "textures": o["textures"], "images": imgs, "accessors": a.aces, "bufferViews": a.vistas}
    if o.get("samplers"):
        j["samplers"] = o["samplers"]
    arq = arquivo(quem, b.versao)
    N.gravar_glb(arq, j, a.blob)
    print(f"{arq.name}: {arq.stat().st_size / 1024:.0f} KB, {len(F)} triângulos, {len(v['POSITION'])} vértices", "" if len(F) <= TETO[b.versao] else "  PASSA DO TETO")


def pintura():
    """O bloco das peças, pintado uma vez da malha cheia: serve às duas versões."""
    import tinta
    from mathutils.bvhtree import BVHTree
    b = Base("cheia")
    pecas, cenas = {}, {}
    for q in NOMES:
        c, _, pecas[q] = montar(q, b)
        cenas[q] = BVHTree.FromPolygons((c["co"] * 1000).reshape(-1, 3).tolist(), np.arange(len(c["co"]) * 3).reshape(-1, 3).tolist())
    return tinta.bloco(pecas, cenas, b.rest["sec_arma"])


def fazer_glb(quens=NOMES, versoes=VR.VERSOES):
    import tinta
    B = pintura()
    for v in versoes:
        b = Base(v)
        im = tinta.imagens(b, B)
        for q in quens:
            c, fat, _ = montar(q, b)
            gravar(q, b, c, im)
            design_de(q)
            print("   ", {n: s.stop - s.start for n, s in fat.items()})


# ==========================================================================
# 3. FBX e o design de cada um, para o inspetor
# ==========================================================================
ALTURA = {"aldara": 1.65, "rui": 1.62, "telo": 1.64}


def design_de(quem):
    """<nome>/design.json: só o que `estudio/inspecionar_glb.py` lê. O desenho continua no design.json do mosteiro."""
    d = json.loads((AQUI / "design.json").read_text(encoding="utf-8"))
    out = {"_sobre": "Gerado por modelo.py a partir de personagens/mosteiro/design.json, para o inspetor. Não editar.", "nome": NOMES[quem], "altura_m": ALTURA[quem], "rig": "mixamo", "material_unico": True,
           "limite_triangulos": TETO["cheia"], "versoes": {v: {"limite_triangulos": TETO[v], "atlas_px": LADO[v]} for v in TETO}, "paleta": d["paleta"]}
    (AQUI / NOMES[quem] / "design.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _ligar_fbx(mat, d, forca):
    """O material do .fbx: imagens soltas, sem os nós do glTF que o exportador não entende."""
    import bpy
    nt = mat.node_tree
    nt.nodes.clear()
    novo, liga = nt.nodes.new, nt.links.new
    b = novo("ShaderNodeBsdfPrincipled")
    liga(b.outputs[0], novo("ShaderNodeOutputMaterial").inputs["Surface"])
    b.inputs["Specular IOR Level"].default_value, b.inputs["Emission Strength"].default_value = .3, forca
    mat.use_backface_culling = False

    def img(arq, cor):
        i = novo("ShaderNodeTexImage")
        i.image = bpy.data.images.load(str(d / arq))
        i.image.colorspace_settings.name = "sRGB" if cor else "Non-Color"
        return i.outputs["Color"]
    nm = novo("ShaderNodeNormalMap")
    liga(img("mosteiro_normal.jpg", False), nm.inputs["Color"])
    liga(nm.outputs[0], b.inputs["Normal"])
    for arq, cor, e in (("cor.jpg", True, "Base Color"), ("emissao.png", True, "Emission Color"), ("fbx_rugosidade.jpg", False, "Roughness"), ("fbx_metal.png", False, "Metallic")):
        liga(img(f"mosteiro_{arq}", cor), b.inputs[e])


def fazer_fbx(quem, versao):
    import tempfile
    import bpy
    from PIL import Image
    import humano as H
    import materiais as MT
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arq = arquivo(quem, versao)
    bpy.ops.import_scene.gltf(filepath=str(arq))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for b in arm.pose.bones:
        b.custom_shape = None
    for o in list(bpy.data.objects):
        if o.type == "MESH" and not any(m.type == "ARMATURE" for m in o.modifiers):
            bpy.data.objects.remove(o, do_unlink=True)
    mat = next(o for o in bpy.data.objects if o.type == "MESH").data.materials[0]
    j, b = N.ler_glb(arq)
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        im = {k: x for k, (_, x) in VR.imagens(j, b).items()}
        (d / "mosteiro_cor.jpg").write_bytes(im["cor"])
        (d / "mosteiro_normal.jpg").write_bytes(im["normal"])
        (d / "mosteiro_emissao.png").write_bytes(im["emissao"])
        _, rug, met = np.moveaxis(np.asarray(Image.open(io.BytesIO(im["orm"])).convert("RGB")), -1, 0)
        Image.fromarray(rug).save(d / "mosteiro_fbx_rugosidade.jpg", quality=88)
        Image.fromarray(np.stack([met, met, met, 255 - rug], -1)).save(d / "mosteiro_fbx_metal.png", optimize=True)
        for i in list(bpy.data.images):
            bpy.data.images.remove(i)
        _ligar_fbx(mat, d, MT.FORCA_LUZ)
        arq = arquivo(quem, versao, ".fbx")
        H.exportar_fbx(d / arq.name, animacoes=False)         # ao lado das imagens: o caminho gravado some
        arq.write_bytes((d / arq.name).read_bytes())
    N.A._limpo(arq)
    print(f"{arq.name}: {arq.stat().st_size / 1024:.0f} KB")
