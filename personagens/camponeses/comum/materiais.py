"""Materiais dos camponeses: 1 malha, 1 material opaco e 1 atlas (cor, normal, ORM) por versão. Ver materiais.md de cada um.

    python3 personagens/camponeses/comum/materiais.py base    SLUG VERSAO          lê o modelo e assa a oclusão (~4 min)
    ... materiais.py pintar  SLUG VERSAO [rapido]                                  mapas finais em TRABALHO/final/SLUG/VERSAO
    ... materiais.py aplicar SLUG VERSAO                                           regrava .glb e .fbx SEM ações na pasta do personagem
    ... materiais.py trocar  PASTA ARQ.glb ARQ.fbx ...                             troca só as imagens de arquivos prontos, já animados;
                                                                                   PASTA contém cheia/ e leve/

SLUG = pasta em personagens/; VERSAO = cheia ou leve. TRABALHO = MAT_TRABALHO (padrão: estudio/vendor/texturas/gerado/camponeses,
fora do git). Quem pinta: `pintura.py` (superfícies comuns) e `personagens/SLUG/materiais.py` (o que é só dele).

Para o Animador, e para qualquer script que exporte com o material certo:
    from comum import materiais as MT
    MT.ligar(ob, MT.mapas("estevao-gil", "cheia"))              # antes do .glb
    MT.ligar(ob, MT.mapas("estevao-gil", "cheia"), fbx=True)    # antes do .fbx (o FBX não lê o ORM)
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import struct
import sys
import time

COMUM = pathlib.Path(__file__).resolve().parent
PERS = COMUM.parents[1]
sys.path[:0] = [p for p in (str(COMUM.parent), str(PERS.parent / "estudio")) if p not in sys.path]
import numpy as np  # noqa: E402

TRABALHO = pathlib.Path(os.environ.get("MAT_TRABALHO", PERS.parent / "estudio/vendor/texturas/gerado/camponeses"))
FIOS = int(os.environ.get("MAT_FIOS", "2"))
LADO = {"cheia": 2048, "leve": 512}
SOBRE = {"cheia": 2, "leve": 4}                  # superamostra da pintura
ARMAS = ("machado", "foice", "cunha", "martelo", "tenaz", "tenaz_b", "pa", "forcado", "cabo", "elo", "pirtigo", "batedor", "cutelo", "tampa",
         "funda", "pedra", "arco", "corda", "flecha")      # peças que se afastam do corpo: a oclusão delas é só delas
QUALI = {"cheia": dict(cor=93, normal=95, orm=90), "leve": dict(cor=93, normal=94, orm=92)}
# final do nome de cada imagem (o começo é o slug, com _leve na leve)
IMAGENS = dict(cor="cor.jpg", normal="normal.jpg", orm="orm.jpg", rugosidade="rugosidade.jpg", metal="metal.png", emissao="emissao.jpg")
FORCA_EMISSAO = 1.2                              # a chama da Dórdia: com 4 estourava e saía branca. Só vale para quem tem *_emissao.jpg


def diz(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


def nome(slug, versao):
    return slug if versao == "cheia" else f"{slug}_{versao}"


def mapas(slug, versao):
    """Pasta com os mapas finais de uma versão."""
    return TRABALHO / "final" / slug / versao


def tem_emissao(pasta):
    """A emissão é opcional: só existe em quem tem chama (EMISSAO = True no materiais.py do personagem)."""
    return bool(list(pathlib.Path(pasta).glob("*_" + IMAGENS["emissao"])))


def imagem(pasta, papel):
    f = sorted(pathlib.Path(pasta).glob("*_" + IMAGENS[papel]))
    if len(f) != 1:
        raise FileNotFoundError(f"esperava uma imagem *_{IMAGENS[papel]} em {pasta}, achei {len(f)}")
    return f[0]


# ==========================================================================
# 1. Ligar os mapas no Blender
# ==========================================================================
def ligar(alvo, pasta, fbx=False):
    """`alvo`: objeto (fica com UM material) ou material. `pasta`: mapas(slug, versao). Com fbx=True, rugosidade e metal
    entram como imagens separadas, ligadas direto; sem ele, vai o ORM (com a oclusão no R)."""
    import bpy
    import texturas as T
    pasta = pathlib.Path(pasta)
    if isinstance(alvo, bpy.types.Object):
        me = alvo.data
        mat = next((m for m in me.materials if m), None) or bpy.data.materials.new(alvo.name)
        while len(me.materials) > 1:
            me.materials.pop(index=len(me.materials) - 1)
        if len(me.materials):
            me.materials[0] = mat
        else:
            me.materials.append(mat)
        me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
    else:
        mat = alvo
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    sai, b = N.new("ShaderNodeOutputMaterial"), N.new("ShaderNodeBsdfPrincipled")
    sai.location = (400, 0)
    L.new(b.outputs[0], sai.inputs["Surface"])
    b.inputs["Specular IOR Level"].default_value = .5
    mat.use_backface_culling = False                         # duas faces: pano dobrado na queda não abre furo
    mat.surface_render_method = "DITHERED"

    def img(papel, y):
        i = N.new("ShaderNodeTexImage")
        i.name = papel
        i.image = bpy.data.images.load(str(imagem(pasta, papel)), check_existing=True)
        i.image.colorspace_settings.name = "sRGB" if papel in ("cor", "emissao") else "Non-Color"
        i.location = (-700, y)
        return i.outputs["Color"]
    L.new(img("cor", 400), b.inputs["Base Color"])
    nm = N.new("ShaderNodeNormalMap")
    nm.location = (-300, -200)
    L.new(img("normal", -200), nm.inputs["Color"])
    L.new(nm.outputs[0], b.inputs["Normal"])
    if tem_emissao(pasta):
        L.new(img("emissao", 700), b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = FORCA_EMISSAO
    if fbx:
        L.new(img("rugosidade", 100), b.inputs["Roughness"])
        L.new(img("metal", -500), b.inputs["Metallic"])
    else:
        sp = N.new("ShaderNodeSeparateColor")
        sp.location = (-300, 100)
        L.new(img("orm", 100), sp.inputs[0])
        L.new(sp.outputs[1], b.inputs["Roughness"])
        L.new(sp.outputs[2], b.inputs["Metallic"])
        g = N.new("ShaderNodeGroup")
        g.node_tree, g.location = T._grupo_ao(), (0, -500)
        L.new(sp.outputs[0], g.inputs[0])
    return mat


# ==========================================================================
# 2. Trocar as imagens dentro de um arquivo pronto (malha, pesos e ações ficam byte a byte)
# ==========================================================================
def _trocar_glb(dados, nova):
    """`nova(papel, bytes antigos)` devolve os bytes novos. Papel pelo lugar no material: cor, normal, orm."""
    n = struct.unpack("<I", dados[12:16])[0]
    j, bin_ = json.loads(dados[20:20 + n]), dados[28 + n:]
    papel = {}
    for m in j["materials"]:
        p = m.get("pbrMetallicRoughness", {})
        for k, t in (("cor", p.get("baseColorTexture")), ("orm", p.get("metallicRoughnessTexture")), ("normal", m.get("normalTexture")), ("emissao", m.get("emissiveTexture"))):
            if t:
                papel[j["images"][j["textures"][t["index"]]["source"]]["bufferView"]] = k
    if sorted(set(papel.values()) - {"emissao"}) != ["cor", "normal", "orm"]:
        raise ValueError(f"esperava um material com cor, normal e orm; achei {sorted(papel.values())}")
    out, vs = bytearray(), j["bufferViews"]
    for i in sorted(range(len(vs)), key=lambda i: vs[i].get("byteOffset", 0)):
        a = vs[i].get("byteOffset", 0)
        b = bin_[a:a + vs[i]["byteLength"]]
        if i in papel:
            b = nova(papel[i], b)
        out += b"\0" * (-len(out) % 4)
        vs[i]["byteOffset"], vs[i]["byteLength"] = len(out), len(b)
        out += b
    j["buffers"][0]["byteLength"] = len(out)
    out += b"\0" * (-len(out) % 4)
    t = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
    t += b" " * (-len(t) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(out)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(out), b"BIN\0") + bytes(out)


def _trocar_fbx(dados, nova):
    """FBX binário: só o campo Content de cada Video muda; os endereços dos blocos seguintes são recalculados."""
    versao = struct.unpack("<I", dados[23:27])[0]
    fmt, tam = ("<QQQB", 25) if versao >= 7500 else ("<IIIB", 13)
    achadas = []

    def texto(p):                                            # primeira propriedade, se for texto
        return dados[p + 5:p + 5 + struct.unpack("<I", dados[p + 1:p + 5])[0]] if dados[p:p + 1] == b"S" else b""

    def no(pos, base, dono):
        """Lê o nó em `pos` e o reescreve para começar em `base`. Devolve (bytes, posição do próximo)."""
        fim, nprop, lprop, ln = struct.unpack(fmt, dados[pos:pos + tam])
        if fim == 0:
            return dados[pos:pos + tam], pos + tam
        nm = dados[pos + tam:pos + tam + ln]
        p0 = pos + tam + ln
        prop, q = dados[p0:p0 + lprop], p0 + lprop
        if nm == b"Video":
            dono = {"nome": b""}
            k = q                                            # o nome do arquivo está num nó irmão do Content
            while k < fim:
                f2, _, _, l2 = struct.unpack(fmt, dados[k:k + tam])
                if f2 == 0:
                    break
                if dados[k + tam:k + tam + l2] in (b"RelativeFilename", b"Filename"):
                    dono["nome"] = texto(k + tam + l2) or dono["nome"]
                k = f2
        elif nm == b"Content" and dono and prop[:1] == b"R" and lprop > 5:
            arq = dono["nome"].decode("utf-8", "replace").replace("\\", "/").split("/")[-1].lower()
            papel = next((k for k, v in IMAGENS.items() if arq.endswith("_" + v)), None)
            if papel is None:
                raise ValueError(f"imagem desconhecida no FBX: {arq} (exporte com ligar(..., fbx=True))")
            b = nova(papel, prop[5:])
            achadas.append(papel)
            prop = b"R" + struct.pack("<I", len(b)) + b
        corpo = bytearray()
        ini = base + tam + ln + len(prop)
        while q < fim:
            b, q = no(q, ini + len(corpo), dono)
            corpo += b
        return struct.pack(fmt, ini + len(corpo), nprop, len(prop), ln) + nm + prop + bytes(corpo), fim

    out, pos = bytearray(dados[:27]), 27
    while True:
        nulo = struct.unpack(fmt, dados[pos:pos + tam])[0] == 0
        b, pos = no(pos, len(out), None)
        out += b
        if nulo:
            break
    # rodapé: 16 bytes de marca, 4 zeros, zeros até múltiplo de 16 (1 a 16), versão, 120 zeros e marca final
    out += dados[pos:pos + 20]
    out += b"\0" * (16 - len(out) % 16) + dados[-140:]
    if sorted(x for x in achadas if x != "emissao") != ["cor", "metal", "normal", "rugosidade"]:
        raise ValueError(f"imagens achadas no FBX: {sorted(achadas)}; esperava cor, metal, normal e rugosidade")
    return bytes(out)


def _lado(b):
    import io

    from PIL import Image
    return Image.open(io.BytesIO(b)).size[0]


def trocar(pasta, arquivos):
    """`pasta`: a de UMA versão, ou a do personagem com cheia/ e leve/ dentro (escolhe pelo tamanho da imagem do arquivo).
    Muda cada .glb ou .fbx no lugar; se algo não bater, para sem gravar nada."""
    pasta = pathlib.Path(pasta)

    def nova(papel, velho):
        v = next((k for k, n in LADO.items() if n == _lado(velho)), None)
        d = pasta / v if v and (pasta / v).is_dir() else pasta
        b = imagem(d, papel).read_bytes()
        if b[:2] != velho[:2]:
            raise ValueError(f"{papel}: o arquivo guarda outro formato de imagem")
        return b
    for a in map(pathlib.Path, arquivos):
        dados = a.read_bytes()
        f = {".glb": _trocar_glb, ".fbx": _trocar_fbx}[a.suffix.lower()]
        if a.suffix.lower() == ".fbx" and f(dados, lambda _p, b: b) != dados:
            raise ValueError(f"{a.name}: FBX com formato inesperado; nada foi mudado")
        novo = f(dados, nova)
        tmp = a.with_name(a.name + ".tmp")
        tmp.write_bytes(novo)
        tmp.replace(a)
        diz(f"{a.name}: {len(dados) / 1024:.0f} -> {len(novo) / 1024:.0f} KB, só as imagens")


# ==========================================================================
# 3. Base: a malha do modelo aprovado (sem mexer nela), ponto a ponto do atlas, e a oclusão assada
# ==========================================================================
def _modelo(slug):
    """Módulos do personagem (modelo, pose). Um personagem por processo."""
    import importlib
    p = PERS / slug
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
    os.environ.setdefault("OMP_NUM_THREADS", str(FIOS))
    return importlib.import_module("modelo"), importlib.import_module("pose")


def _pasta_base(slug, versao):
    p = TRABALHO / "base" / f"{slug}_{versao}"
    p.mkdir(parents=True, exist_ok=True)
    return p


def _confere_uv(J, glb):
    """A UV do .glb entregue tem de ser a mesma que vai ser pintada."""
    d = glb.read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    j, b = json.loads(d[20:20 + n]), d[28 + n:]
    a = j["accessors"][j["meshes"][0]["primitives"][0]["attributes"]["TEXCOORD_0"]]
    v = j["bufferViews"][a["bufferView"]]
    uv = np.frombuffer(b, np.float32, a["count"] * 2, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, 2)
    uv = np.c_[uv[:, 0], 1 - uv[:, 1]]
    msk = J.F >= 0
    nossa = J.UV01[msk]
    from scipy.spatial import cKDTree
    return float(cKDTree(nossa).query(uv)[0].max())           # triângulo sem área, que o exportador tira, não conta


def base(slug, versao):
    """Roda o modelo sem exportar, confere a UV com o .glb da pasta e grava em TRABALHO/base: pontos.npz (um registro por
    ponto do atlas), cena.blend (malha final + esqueleto na pose parada) e ao.npz."""
    import bpy
    from comum import atlas as A
    from comum.malha import SUPS
    X, PZ = _modelo(slug)
    out = _pasta_base(slug, versao)
    c, ob, J, p, _, inf = X.gerar(versao, False)
    e = _confere_uv(J, PERS / slug / f"{nome(slug, versao)}.glb")
    diz(f"{slug} {versao}: diferença de UV para o .glb da pasta = {e:.2e}")
    if e > 2e-5:
        raise SystemExit("a UV do modelo não é a do .glb aprovado; nada foi pintado")
    n = LADO[versao] * SOBRE[versao]
    dono, B, T, of, oc, dup = A._raster(J, J.UV01, n)
    if dup > 200:                                             # UV repetida de propósito (remendo que espelha a face vizinha): manda a face original, a primeira
        class Avesso:
            tris = staticmethod(lambda: tuple(x[::-1] for x in (T, of, oc)))
        d2, B, *_ = A._raster(Avesso, J.UV01, n)
        dono = np.where(d2 >= 0, len(T) - 1 - d2, -1)
        diz(f"{slug} {versao}: {dup} pontos de UV repetida")
    iy, ix = np.where(dono >= 0)
    k, b = dono[iy, ix], B[iy, ix]
    fk = of[k]
    interp = lambda Q: np.einsum("nk,nki->ni", b, Q[T[k]]).astype(np.float32)  # noqa: E731
    P_ = interp(J.V)
    cv = interp(J.cor)
    cv0 = cv.copy()                                           # só a sombra da dobra, sem o desenho provisório do modelador
    extra = np.zeros(len(k), np.float32)
    for a0, b0, f in J.tintas:                                # dobras e desenho do modelador, avaliados no ponto
        q = (fk >= a0) & (fk < b0)
        if q.any():
            r = f(np.einsum("nk,nki->ni", b[q], J.V[T[k[q]]]), cv[q].astype(float))
            cv[q], extra[q] = r if isinstance(r, tuple) else (r, 0)
    fx = inf["fx"]
    pecas = list(fx)
    dono_peca = np.zeros(len(J.F), np.int16)
    for i, (a0, b0) in enumerate(fx.values()):
        dono_peca[a0:b0] = i
    # quina (+) e canto (-) por vértice da malha: curvatura média em 1/mm
    N = J.normais(0)
    E = J.arestas()
    d = J.V[E[:, 1]] - J.V[E[:, 0]]
    L = np.maximum(np.linalg.norm(d, axis=1), 1e-6)
    s, q = np.zeros(len(J.V)), np.zeros(len(J.V))
    for i, sg in ((0, 1), (1, -1)):
        np.add.at(s, E[:, i], -sg * (N[E[:, i]] * d).sum(1) / L)
        np.add.at(q, E[:, i], 1)
    curva = (s / np.maximum(q, 1))[:, None]
    # tamanho do ponto em mm: da UV em metros para a do atlas
    t3, t2 = J.UV[of[:, None], oc] * 1000, J.UV01[of[:, None], oc] * LADO[versao]
    ar = lambda t: np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 1, 1] - t[:, 0, 1]) * (t[:, 2, 0] - t[:, 0, 0]))  # noqa: E731
    dens = np.sqrt(ar(t2) / np.maximum(ar(t3), 1e-9))
    D = dict(iy=iy.astype(np.int16), ix=ix.astype(np.int16), P=P_ * 1000, N=interp(N), uv=np.einsum("nk,nki->ni", b, J.UV[fk[:, None], oc[k]]).astype(np.float32) * 1000, cv=cv, cv0=cv0, h0=(extra * 1000).astype(np.float32),
             curva=interp(curva)[:, 0], dens=dens[k].astype(np.float32), peca=dono_peca[fk], sup=J.sup[fk].astype(np.int8), ilha=J.ilha[fk].astype(np.int16))
    # bainhas: beira de baixo de cada peça, com a distância e a posição ao longo dela
    Bh = {}
    for nm, (a0, b0) in fx.items():
        m = J.filtra(np.arange(a0, b0))
        be = m.borda()
        if len(be):
            Bh[nm] = m.V[be]
    np.savez(out / "bordas.npz", **{k_: v.astype(np.float32) for k_, v in Bh.items()})
    pr = {}
    for i, (a0, b0, p_) in enumerate(J.props):                # campos do pintor de Props
        q = np.where((fk >= a0) & (fk < b0))[0]
        ff, cc, bb = fk[q] - a0, oc[k[q]], b[q]
        mm = lambda Z: np.einsum("nk,nki->ni", bb, Z[ff[:, None], cc]).astype(np.float32)  # noqa: E731
        pr[f"{i}_idx"], pr[f"{i}_loc"], pr[f"{i}_rel"], pr[f"{i}_nrm"] = q.astype(np.int32), mm(p_["loc"]), mm(p_["rel"]), mm(p_["nrm"])
        pr[f"{i}_zona"], pr[f"{i}_face"] = p_["zona"][ff].astype(np.int8), p_["face"][ff].astype(np.int32)
        o = p_.get("ob")
        if o is not None:                                     # dedais: em que dedo está cada face
            g = {x.index: x.name for x in o.vertex_groups}
            pv = [max(v.groups, key=lambda x: x.weight).group for v in o.data.vertices]
            nomes = sorted(set(g.values()))
            pr[f"{i}_osso"] = np.array([nomes.index(g[pv[f.vertices[0]]]) for f in o.data.polygons], np.int8)[p_["face"][ff]]
            pr[f"{i}_ossos"] = np.array(nomes)
            pr[f"{i}_nfaces"] = np.array(len(o.data.polygons))
    np.savez(out / "pontos.npz", **D)
    np.savez(out / "props.npz", **pr)
    olho = {}
    for k_ in ("olho_E", "olho_D"):                           # a malha é só a calota da frente: esfera que melhor passa por ela
        q = p[k_].V * 1000
        s_ = np.linalg.lstsq(np.c_[2 * q, np.ones(len(q))], (q * q).sum(1), rcond=None)[0]
        olho[k_] = [s_[:3].tolist(), float(np.sqrt(s_[3] + (s_[:3] ** 2).sum()))]
    info = dict(n=n, pecas=pecas, sup=list(SUPS), props=[pecas[int(dono_peca[a0])] for a0, _, _ in J.props], junta={k_: (v * 1000).tolist() for k_, v in c.junta.items()}, ponta={k_: (v * 1000).tolist() for k_, v in c.ponta.items()}, olho=olho,
                paleta=c.design["cores_pintadas"])
    (out / "info.json").write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
    diz(f"{slug} {versao}: {len(k)} pontos em {n} px; peças: {pecas}")
    # --- oclusão na T-pose: a roupa solta e os braços se mexem, então só entra o que nunca se afasta
    c.arm.name, c.arm.data.name = slug, slug + "_esqueleto"
    for b_ in c.arm.pose.bones:
        b_.matrix_basis.identity()
    for o in [o for o in bpy.data.objects if o not in (ob, c.arm)]:
        bpy.data.objects.remove(o, do_unlink=True)
    arma = [x for x in _armas(_do_personagem(slug)) if x in fx]
    me = ob.data
    so = lambda nomes_, dentro=True: _parte(ob, [i for nm in fx for i in range(*fx[nm]) if (nm in nomes_) == dentro])  # noqa: E731
    corpo, ar_ = so(arma, False), so(arma)
    na = min(n, 2048)
    ao = {k_: _ao([corpo], na, dist, am) for k_, dist, am in (("perto", .022, 48), ("longe", .16, 48))}
    # poses que abrem a axila (materiais.py do personagem): de cada ponto fica a vez em que ele esteve mais aberto
    for f in _do_personagem(slug).__dict__.get("poses_de_oclusao", lambda *_: ())(PZ, c):
        f.aplicar()
        bpy.context.view_layer.update()
        m_ = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        V_ = np.empty(len(m_.vertices) * 3, np.float32)
        m_.vertices.foreach_get("co", V_)
        bpy.data.objects.remove(corpo, do_unlink=True)
        corpo = _parte(ob, [i for nm in fx for i in range(*fx[nm]) if nm not in arma], V_)
        for k_, dist in (("perto", .022), ("longe", .16)):
            ao[k_] = np.maximum(ao[k_], _ao([corpo], na, dist, 48))
        for b_ in c.arm.pose.bones:
            b_.matrix_basis.identity()
        bpy.context.view_layer.update()
        diz(f"{slug} {versao}: oclusão em mais uma pose")
    if arma:
        ao["arma"] = _ao([ar_], na, .030, 48)
    np.savez(out / "ao.npz", **{k_: v.astype(np.float16) for k_, v in ao.items()})
    for o in (corpo, ar_):
        bpy.data.objects.remove(o, do_unlink=True)
    ob.hide_render = False
    f = PZ.POSES["parada"](c)[0]
    f.aplicar()
    for x in ("superficie",):
        if me.attributes.get(x):
            me.attributes.remove(me.attributes[x])
    for cl in list(bpy.data.collections):
        for o in list(cl.objects):
            cl.objects.unlink(o)
        bpy.data.collections.remove(cl)
    for o in (ob, c.arm):
        if o.name not in bpy.context.scene.collection.objects:
            bpy.context.scene.collection.objects.link(o)
    for l_ in [x for x in bpy.data.lights]:
        bpy.data.lights.remove(l_)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    (out / "volta.json").write_text(json.dumps(X.PE.VOLTA, default=float))
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "cena.blend"), compress=True)
    diz(f"{slug} {versao}: base pronta")


def _do_personagem(slug):
    """O materiais.py da pasta do personagem."""
    import importlib.util
    sp = importlib.util.spec_from_file_location("mat_" + slug.replace("-", "_"), PERS / slug / "materiais.py")
    X = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(X)
    return X


def _armas(X):
    """Peças que se afastam do corpo. O materiais.py do personagem pode ter a sua lista em ARMAS (no Soeiro, `corda` é a de puxar,
    vestida, e não a do arco)."""
    return getattr(X, "ARMAS", ARMAS)


def _parte(ob, faces, V=None):
    """Cópia da malha só com `faces` (para assar a oclusão sem a arma fazer sombra no corpo). V: vértices noutra pose."""
    import bmesh
    import bpy
    o = ob.copy()
    o.data = ob.data.copy()
    bpy.context.scene.collection.objects.link(o)
    if V is not None:
        o.data.vertices.foreach_set("co", V)
    o.modifiers.clear()
    o.parent = None
    ob.hide_render = True
    bm = bmesh.new()
    bm.from_mesh(o.data)
    fica = set(faces)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in fica], context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    return o


def _ao(obs, n, dist, amostras):
    """Oclusão por raio (Cycles), cada peça de `obs` por ela mesma. Devolve (n, n), linha 0 = v 0 (como o atlas)."""
    import bpy
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device, s.cycles.samples = "CPU", amostras
    s.render.threads_mode, s.render.threads = "FIXED", FIOS
    w = bpy.data.worlds.new("_ao")
    w.light_settings.distance = dist
    s.world = w
    im = bpy.data.images.new("_ao", n, n, float_buffer=True, is_data=True)
    for o in s.objects:
        if o.type == "MESH":
            o.hide_render = o not in obs
    b = s.render.bake
    b.use_selected_to_active, b.use_clear, b.margin, b.target = False, False, 0, "IMAGE_TEXTURES"
    for o in obs:
        for m in o.data.materials:
            no = m.node_tree.nodes.get("_ao") or m.node_tree.nodes.new("ShaderNodeTexImage")
            no.image, no.name = im, "_ao"
            m.node_tree.nodes.active = no
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type="AO", margin=0, use_clear=False)
        for m in o.data.materials:
            m.node_tree.nodes.remove(m.node_tree.nodes["_ao"])
    a = np.empty(n * n * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(n, n, 4)[..., 0].copy()


# ==========================================================================
# 4. Pintura: chama o pintor de cada peça e monta os três mapas
# ==========================================================================
def _oclusao(A, chave, lin_, col, n, mask_n):
    """Oclusão nos pontos: limpa o que está enterrado noutra peça (sairia preto) e tira o grão do assado."""
    from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
    a = np.clip(A[chave].astype(np.float32), 0, 1)
    m0 = a.shape[0]
    k = n // m0
    mk = mask_n.reshape(m0, k, m0, k).any((1, 3)) if k > 1 else mask_n
    ruim = mk & (np.clip(A["longe" if chave != "arma" else chave].astype(np.float32), 0, 1) < .10)
    y, x = distance_transform_edt(~(mk & ~ruim), return_distances=False, return_indices=True)
    a = a[y, x]
    a = gaussian_filter(a, .9)
    return map_coordinates(a, [(lin_ + .5) * m0 / n - .5, (col + .5) * m0 / n - .5], order=1, mode="nearest").astype(np.float32)


class _Falso:                                                 # o pintor dos dedais só pergunta quantas faces a malha tem
    def __init__(self, n):
        self.data = self
        self.polygons = range(n)


def pintar(slug, versao, rapido=""):
    """Grava os cinco arquivos de imagem em mapas(slug, versao). `rapido`: sem superamostra e em TRABALHO/rapido."""
    from PIL import Image
    from scipy.ndimage import distance_transform_edt, gaussian_filter

    import texturas as T
    from comum import pintura as PT
    t0 = time.time()
    d = _pasta_base(slug, versao)
    sys.path.insert(0, str(PERS / slug))
    X = _do_personagem(slug)
    info = json.loads((d / "info.json").read_text(encoding="utf-8"))
    Z = {k: v for k, v in np.load(d / "pontos.npz").items()}
    pr, ao, bo = np.load(d / "props.npz"), np.load(d / "ao.npz"), dict(np.load(d / "bordas.npz"))
    n, passo = info["n"], (2 if rapido else 1)
    lin_, col = Z["iy"].astype(np.int64), Z["ix"].astype(np.int64)
    mask = np.zeros((n, n), bool)
    mask[lin_, col] = True
    perto, longe = (_oclusao(ao, k, lin_, col, n, mask) for k in ("perto", "longe"))
    if "arma" in ao:
        q = np.isin(Z["peca"], [info["pecas"].index(x) for x in _armas(X) if x in info["pecas"]])
        perto[q] = longe[q] = _oclusao(ao, "arma", lin_, col, n, mask)[q]
    fica = (lin_ % passo == 0) & (col % passo == 0)
    ns = n // passo
    ss = ns // LADO[versao]
    ordem = np.where(fica)[0]
    volta = np.full(len(lin_), -1, np.int64)
    volta[ordem] = np.arange(len(ordem))
    Z = {k: v[ordem] for k, v in Z.items()}
    lin_, col = lin_[ordem] // passo, col[ordem] // passo
    Z["perto"], Z["longe"] = perto[ordem], longe[ordem]
    N_ = len(ordem)
    C, R, M, H = np.zeros((N_, 3), np.float32), np.full(N_, .9, np.float32), np.zeros(N_, np.float32), np.zeros(N_, np.float32)
    E = np.zeros((N_, 3), np.float32) if getattr(X, "EMISSAO", False) else None      # luz própria: o pintor devolve "emi" (linear) onde há
    X.preparar(info, versao)
    for i, nm in enumerate(info["pecas"]):
        k = np.where(Z["peca"] == i)[0]
        if not len(k):
            continue
        z = {a: b[k] for a, b in Z.items()}
        z["N"] = z["N"] / np.maximum(np.linalg.norm(z["N"], axis=1, keepdims=True), 1e-9)
        F = PT.Pontos(P=z["P"], N=z["N"], u=z["uv"][:, 0], v=z["uv"][:, 1], cv=z["cv"], cv0=z.get("cv0"), h0=z["h0"], curva=z["curva"], perto=z["perto"], longe=z["longe"], dens=z["dens"], ilha=z["ilha"], sup=z["sup"],
                      peca=nm, borda=bo, leve=versao == "leve", passo=float(np.median(1 / np.maximum(z["dens"], 1e-3)) / ss), nomes=info["sup"])
        if nm in info["props"]:
            j = info["props"].index(nm)
            idx = volta[pr[f"{j}_idx"]]
            q = idx >= 0
            o = np.argsort(idx[q])
            g = lambda c_: pr[f"{j}_{c_}"][q][o]  # noqa: E731
            campo = dict(loc=g("loc"), rel=g("rel"), nrm=g("nrm"), zona=g("zona").astype(np.int64), face=g("face"), mat=np.array(info["sup"])[z["sup"]], texel=F.passo * ss)
            if f"{j}_osso" in pr:
                campo["osso"], campo["ob"] = pr[f"{j}_ossos"][g("osso")], _Falso(int(pr[f"{j}_nfaces"]))
            q = X.prop(nm, F, campo)
        else:
            q = X.peca(nm, F)
        for a in ("cor", "rug", "met", "h"):
            if not np.isfinite(q[a]).all():
                raise ValueError(f"{nm}: {a} com valor inválido")
        C[k], R[k], M[k], H[k] = np.clip(q["cor"], 0, 1), q["rug"], q["met"], q["h"]
        if E is not None and "emi" in q:
            E[k] = np.clip(q["emi"], 0, 1)
    # --- mapas --------------------------------------------------------------------------
    m = np.zeros((ns, ns), bool)
    m[lin_, col] = True
    alt, ilha, den = np.zeros((ns, ns), np.float32), np.full((ns, ns), -1, np.int32), np.zeros((ns, ns), np.float32)
    alt[lin_, col], ilha[lin_, col], den[lin_, col] = H, Z["ilha"], Z["dens"]
    gx, gy = (np.where((np.roll(ilha, 1, e) == ilha) & (np.roll(ilha, -1, e) == ilha) & m, (np.roll(alt, -1, e) - np.roll(alt, 1, e)) / 2, 0) * den * ss for e in (1, 0))
    k = np.minimum(1, 1.3 / np.maximum(np.hypot(gx, gy), 1e-6))
    nr = np.stack([-gx * k, -gy * k, np.ones_like(gx)], -1)
    dist, (y, x) = distance_transform_edt(~m, return_indices=True)
    longe_ = dist > 9 * ss                                     # fora do alcance do filtro: cor lisa, que não pesa no arquivo

    def cheio(v, dim):
        a = np.zeros((ns, ns, dim) if dim > 1 else (ns, ns), np.float32)
        a[lin_, col] = v
        a = a[y, x]
        a[longe_] = v.mean(0)
        return _reduz(a, ss)
    nr = nr[y, x]
    nr[longe_] = (0, 0, 1)
    nr = _reduz(nr, ss)
    nr /= np.linalg.norm(nr, axis=-1, keepdims=True)
    cor = cheio(C, 3)
    oc = np.clip(.40 * Z["perto"] + .60 * Z["longe"], 0, 1)
    orm = np.stack([cheio(.34 + .66 * oc, 1), cheio(np.clip(R, .06, 1), 1), cheio(M, 1)], -1)
    u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]  # noqa: E731
    out = (TRABALHO / "rapido" / slug / versao) if rapido else mapas(slug, versao)
    out.mkdir(parents=True, exist_ok=True)
    b = out / nome(slug, versao)
    Q = {**QUALI[versao], **getattr(X, "QUALI", {}).get(versao, {})}
    Image.fromarray(u8(T.srgb(cor))).save(f"{b}_cor.jpg", quality=Q["cor"], subsampling=0, optimize=True)
    Image.fromarray(u8(nr * .5 + .5)).save(f"{b}_normal.jpg", quality=Q["normal"], subsampling=0, optimize=True)
    Image.fromarray(u8(orm)).save(f"{b}_orm.jpg", quality=Q["orm"], subsampling=0, optimize=True)
    if E is not None:
        e_ = cheio(E, 3)
        e_[_reduz(longe_.astype(np.float32), ss) > 0] = 0
        Image.fromarray(u8(T.srgb(e_))).save(f"{b}_emissao.jpg", quality=Q["cor"], subsampling=0, optimize=True)
    # o FBX não lê o ORM: rugosidade e metal em separado (suavidade no alfa do metal, formato da Unity)
    Image.fromarray(u8(orm[..., 1])).save(f"{b}_rugosidade.jpg", quality=Q["orm"], optimize=True)
    su = np.round((1 - orm[..., 1]) * 15) / 15
    Image.fromarray(u8(np.stack([orm[..., 2]] * 3 + [su], -1))).save(f"{b}_metal.png", optimize=True)
    del gaussian_filter
    diz(f"pintura {slug} {versao}{' rápida' if rapido else ''}: {time.time() - t0:.0f} s;", {f.name.split('_')[-1]: f"{f.stat().st_size / 1024:.0f} KB" for f in sorted(out.iterdir())})


def _reduz(a, k):
    if k == 1:
        return a
    n = a.shape[0] // k
    return a.reshape(n, k, n, k, *a.shape[2:]).mean((1, 3))


# ==========================================================================
# 5. Aplicar nos arquivos da pasta (sem ações ainda) e pôr a malha numa cena para foto
# ==========================================================================
def abrir(slug, versao, pasta=None, fbx=False):
    """Abre a malha final com o esqueleto na pose parada e os mapas ligados. Devolve (objeto, esqueleto). A cena guardada pela etapa
    `base` é a do modelo.py, com as frestas da gola abertas: quem tem tabela em comum/gola.py é acertado aqui, em repouso."""
    import bpy
    bpy.ops.wm.open_mainfile(filepath=str(_pasta_base(slug, versao) / "cena.blend"))
    ob = next(o for o in bpy.data.objects if o.type == "MESH")
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    ob.hide_render = False
    from comum import gola
    if (slug, versao) in gola.TABELA:
        diz(f"gola: {gola.acertar_gola(ob, slug, versao)} vértices")
    ligar(ob, pasta or mapas(slug, versao), fbx)
    return ob, arm


def _animado(a):
    if not a.exists():
        return False
    d = a.read_bytes()
    if a.suffix == ".glb":
        return bool(json.loads(d[20:20 + struct.unpack("<I", d[12:16])[0]]).get("animations"))
    return b"FbxAnimStack" in d                               # só existe quando há ação; "AnimationStack" sozinho enganava


def aplicar(slug, versao):
    """Regrava .glb, .fbx (e _mixamo.fbx, na cheia) da pasta do personagem com o material final. Arquivo que já tem ações não é
    regravado: só troca as imagens."""
    import bpy
    import humano as H
    from comum import montar as MO
    from types import SimpleNamespace
    dest, nm, mp = PERS / slug, nome(slug, versao), mapas(slug, versao)
    ob, arm = abrir(slug, versao)
    for b in arm.pose.bones:
        b.matrix_basis.identity()
    bpy.context.view_layer.update()
    g, f = dest / f"{nm}.glb", dest / f"{nm}.fbx"
    if _animado(g):
        trocar(mp, [g])
    else:
        bpy.ops.export_scene.gltf(filepath=str(g), export_format="GLB", export_apply=False, export_skins=True, export_cameras=False, export_lights=False, export_yup=True, export_influence_nb=4,
                                  export_animations=False, export_image_format="AUTO", export_attributes=False, export_vertex_color="NONE")
    ligar(ob, mp, fbx=True)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    if _animado(f):
        trocar(mp, [f])
    else:
        H.exportar_fbx(mp / f.name)                           # ao lado das imagens: o caminho gravado some inteiro
        (mp / f.name).replace(f)
    arqs = [g, f]
    if versao == "cheia":
        volta = json.loads((_pasta_base(slug, versao) / "volta.json").read_text())
        c = SimpleNamespace(arm=arm, ossos=[b.name for b in arm.data.bones])
        x = dest / f"{slug}_mixamo.fbx"
        MO._mixamo(ob, c, mp / x.name, volta)
        (mp / x.name).replace(x)
        arqs.append(x)
    for a in arqs:
        d = a.read_bytes()
        sujo = [s for s in (b"/home/", b"/tmp/", b"/root/", b"/usr/") if s in d]
        diz(f"{a.name}: {len(d) / 1024:.0f} KB,", f"CAMINHO DE MÁQUINA: {sujo}" if sujo else "sem caminho de máquina")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 3 or a[0] not in ("base", "pintar", "aplicar", "trocar"):
        raise SystemExit(__doc__)
    if a[0] == "trocar":
        trocar(a[1], a[2:])
    else:
        globals()[a[0]](*a[1:])
