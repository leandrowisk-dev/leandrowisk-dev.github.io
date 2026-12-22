"""
Kits de equipamento do Venâncio Cardo: 5 encaixes + arma, 6 níveis, peças que se misturam.

  VENANCIO_BLEND=<base.blend> python3 modelo.py          (uma vez: guarda a cena pronta)
  python3 kits/kits.py --base <base.blend> --nivel 4 [--encaixes peito,arma] [--saida pasta] [--px 1024]
  python3 kits/kits.py --base <base.blend> --corpo       (corpo base: o que nunca troca, com as animações)

Saída: kits/glb/<encaixe>_t<n>.glb (malha + esqueleto em T-pose, sem animação) e kits/glb/corpo.glb
(corpo, livro, almas, esqueleto e as 11 animações). Trocar = esconder um .glb e mostrar outro no MESMO
esqueleto: os ossos têm os mesmos nomes e as mesmas matrizes de repouso.

Cada nível é um módulo kits/nivel_<n>.py (ver kits/LEIA.md) com, tudo opcional:
  COR       = {...}                 cores do materiais.py trocadas neste nível
  TIRAR     = {"peito": ["escapulario_franja", ...]}   peças do nível 3 que somem
  modelar(ctx) -> {"peito": [obj, ...]}  peças novas, já pesadas no esqueleto (T-pose), materiais com
                                    chave nova "<nome>"; UV em metros (ctx.uv)
  aparar(ctx)                       mexe nas malhas do nível 3 já separadas (ctx.ob[encaixe])
  PINTORES  = {"<material>": dict(pintor=..., n=1024, n_nrm=1024, pal="#hex", ...)}  troca ou acrescenta
"""
from __future__ import annotations

import argparse
import importlib
import json
import os
import pathlib
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent
PERS = AQUI.parent
for _p in (PERS, PERS.parents[1] / "estudio", AQUI):
    sys.path.insert(0, str(_p))

import bpy  # noqa: E402  (antes do bmesh)
import bmesh  # noqa: E402
import numpy as np  # noqa: E402

import materiais as MAT  # noqa: E402
import texturas as T  # noqa: E402

P = "mixamorig:"
Z_CORTE = 1.000                 # J4: a saia é cortada aqui, sob a corda
ENCAIXES = ("cabeca", "peito", "bracos", "pernas", "pes", "arma")
# peça do modelo -> encaixe (as que se dividem entre dois encaixes estão em `encaixe_da_face`)
DE_PECA = {
    "capuz": "cabeca", "capuz_forro": "cabeca",
    "mozeta": "peito", "escapulario_frente": "peito", "escapulario_costas": "peito", "escapulario_coluna": "peito",
    "escapulario_franja": "peito", "ombreira_esquerda": "peito", "ombreira_direita": "peito", "ombreira_correias": "peito",
    "manga_esquerda": "bracos", "manga_direita": "bracos", "faixa_braco": "bracos", "bracadeira": "bracos",
    "cinto_corda": "pernas", "cinto_couro": "pernas", "cinto_argolas": "pernas",   # o cinto é igual nos 6: só a cor segue a saia
    "pes_panos": "pes", "cajado_haste": "arma", "campainha": "arma",
}


def aviso(*a):
    print("[kits]", *a, flush=True)


# ==========================================================================
# Separação por encaixe
# ==========================================================================
def _guardar_normais(ob):
    me = ob.data
    a = me.attributes.get("_n") or me.attributes.new("_n", "FLOAT_VECTOR", "CORNER")
    n = np.array([c.vector for c in me.corner_normals], np.float32)
    a.data.foreach_set("vector", n.ravel())


def _devolver_normais(ob):
    me = ob.data
    a = me.attributes["_n"]
    n = np.zeros(len(me.loops) * 3, np.float32)
    a.data.foreach_get("vector", n)
    me.attributes.remove(a)
    me.normals_split_custom_set(n.reshape(-1, 3).tolist())


def cortar_z(ob, peca, z):
    """Corta as faces de `peca` no plano z (a borda fica nos mesmos pontos dos dois lados)."""
    ids, vals = MAT._pecas(ob)
    _guardar_normais(ob)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    lay = bm.verts.layers.int["peca"]
    fs = [f for f in bm.faces if f.verts[0][lay] == ids[peca] and min(v.co.z for v in f.verts) < z < max(v.co.z for v in f.verts)]
    geo = list({e for f in fs for e in f.edges} | {v for f in fs for v in f.verts} | set(fs))
    bmesh.ops.bisect_plane(bm, geom=geo, plane_co=(0, 0, z), plane_no=(0, 0, 1), dist=1e-5)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()
    _devolver_normais(ob)
    return len(fs)


def encaixe_da_face(ob, arm):
    """Encaixe (texto) de cada face; "corpo" = nunca troca."""
    ids, vals = MAT._pecas(ob)
    nome = {i: n for n, i in ids.items()}
    x_cava = arm.data.bones[P + "LeftArm"].head_local.x
    out = []
    for p in ob.data.polygons:
        n = nome.get(vals[p.vertices[0]])
        e = DE_PECA.get(n, "corpo")
        if n == "habito_saia":
            e = "peito" if p.center.z > Z_CORTE else "pernas"
        elif n == "habito_tronco":
            e = "bracos" if abs(p.center.x) > x_cava else "peito"
        out.append(e)
    return np.array(out, object)


def separar(arm):
    """Divide as malhas do modelo por encaixe. Devolve {encaixe: [objetos]} e "corpo"."""
    aviso("saia cortada em z", Z_CORTE, "faces:", cortar_z(bpy.data.objects["roupa"], "habito_saia", Z_CORTE))
    por = {}
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and o.get("pecas")]:
        lado = encaixe_da_face(ob, arm)
        _guardar_normais(ob)
        for e in sorted(set(lado.tolist())):
            novo = ob.copy()
            novo.data = ob.data.copy()
            bpy.context.scene.collection.objects.link(novo)
            bm = bmesh.new()
            bm.from_mesh(novo.data)
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(lado != e)[0]], context="FACES")
            bm.to_mesh(novo.data)
            bm.free()
            _devolver_normais(novo)
            novo.name = novo.data.name = f"{e}__{ob.name}"
            MAT._limpar_slots(novo)
            por.setdefault(e, []).append(novo)
        bpy.data.objects.remove(ob, do_unlink=True)
    return por


def tirar_pecas(ob, nomes):
    ids, vals = MAT._pecas(ob)
    alvo = {ids[n] for n in nomes if n in ids}
    if not alvo or not (alvo & set(vals)):
        return 0
    return apagar(ob, [p.index for p in ob.data.polygons if vals[p.vertices[0]] in alvo])


def apagar(ob, faces):
    """Apaga faces guardando as normais do resto."""
    if not len(faces):
        return 0
    _guardar_normais(ob)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in faces], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    _devolver_normais(ob)
    return len(faces)


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


# ==========================================================================
# Materiais por encaixe
# ==========================================================================
def _limpar_nos(m, pal=None):
    """Volta o material ao estado sem textura (só o Principled), pronto para pintar de novo."""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    cor = list(m.get("paleta_lin", b.inputs["Base Color"].default_value))
    for n in list(nt.nodes):
        if n.type not in ("BSDF_PRINCIPLED", "OUTPUT_MATERIAL"):
            nt.nodes.remove(n)
    if pal:
        cor = list(T.lin_hex(pal)) + [1.0]
    b.inputs["Base Color"].default_value = cor
    return b


def material(nome, pal, metal=0.0, rug=0.9, emissao=None, forca=0.0):
    """Material novo de kit. `pal` = teto da pintura (a textura só escurece)."""
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    m.use_nodes = True
    m.use_backface_culling = False
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = list(T.lin_hex(pal)) + [1.0]
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = metal, rug
    if emissao:
        b.inputs["Emission Color"].default_value = list(T.lin_hex(emissao)) + [1.0]
        b.inputs["Emission Strength"].default_value = forca
    return m


PANO_PINTADO = ("osso__la", "osso__tunica", "habito", "osso__escapulario", "cinza_mortalha__corda", "cinza_mortalha__madeira",
                "osso__correia", "couro")


def pintar(por, nivel, px, a_nivel=3):
    """Um material por (encaixe, superfície), cada um com o seu atlas; pinta e devolve os itens."""
    pint = getattr(nivel, "PINTORES", {})
    for ob in [o for v in por.values() for o in v]:          # UV de render = metros; será empacotado por material
        T.guardar_uv_metros(ob) if not ob.data.uv_layers.get(T.UV_M) else None
        me = ob.data
        a = np.zeros(len(me.loops) * 2, np.float32)
        me.uv_layers[T.UV_M].data.foreach_get("uv", a)
        me.uv_layers[0].data.foreach_set("uv", a)
        me.uv_layers.active_index = 0
        me.uv_layers[0].active_render = True
        ob["uv_metros"] = True
        if "_uv0" in me.attributes:
            b = np.zeros(len(me.loops) * 2, np.float32)
            me.attributes["_uv0"].data.foreach_get("vector", b)
            MAT.UV0[ob.name] = b.reshape(-1, 2)
            me.attributes.remove(me.attributes["_uv0"])
    base_itens = {i["mat"]: i for i in MAT.itens_pintados({m.name for m in bpy.data.materials})}
    itens, fora = [], []
    for enc, obs in por.items():
        for velho in sorted({m.name for o in obs for m in o.data.materials if m}):
            cfg = dict(base_itens.get(velho, {}))
            if velho in pint:
                x = pint[velho]
                cfg.update(x(enc) if callable(x) else x)
            if not cfg.get("pintor"):
                fora.append((enc, velho))
                continue
            m = bpy.data.materials[velho].copy()
            m.name = f"{enc}__{velho}"
            _limpar_nos(m, cfg.pop("pal", None) or ("#D8D4D8" if a_nivel != 3 and velho in PANO_PINTADO else None))
            for o in obs:
                for k, mm in enumerate(o.data.materials):
                    if mm and mm.name == velho:
                        o.data.materials[k] = m
            area = sum(p.area for o in obs for p in o.data.polygons if o.data.materials[p.material_index] == m)
            n = min(cfg.get("n", 1024), px)
            if area < 0.05:
                n = min(n, max(256, px // 2))
            nn = min(cfg.get("n_nrm", n), n)
            cfg.update(mat=m.name, n=n, n_nrm=nn, area=area)
            cfg.setdefault("tipo", "pintado")
            cfg["pintor"] = _como(cfg["pintor"], velho)
            itens.append(cfg)
    aviso("sem pintor (material simples):", fora)
    # `c["mat"]` é usado pelos pintores para achar as faces: o nome novo basta
    T.pintar_pecas(itens, ocultar_ao=("corpo__almas",))
    for it in itens:
        b = next(n for n in bpy.data.materials[it["mat"]].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        base = it["mat"].split("__", 1)[1]
        if base in MAT.PANOS:
            b.inputs["Specular IOR Level"].default_value = 0.125
        if it.get("emissao") is not None:
            b.inputs["Emission Strength"].default_value = it["emissao"]
    return itens


def _como(pintor, velho):
    """Alguns pintores procuram o material pelo nome antigo (quinas); enquanto pintam, o nome vale."""
    def f(c):
        q = MAT._quina
        MAT._quina = lambda c_, mat, *a, **k: q(c_, c_["mat"], *a, **k)
        try:
            return pintor(c)
        finally:
            MAT._quina = q
    return f


# ==========================================================================
# Saída
# ==========================================================================
def exportar(obs, arm, caminho, animacoes=False):
    for o in [x for x in bpy.context.view_layer.objects if x]:
        o.select_set(False)
    for o in obs + [arm]:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    for o in obs:                                     # o jogo só precisa do atlas; metros e desenho ficam no .py
        lay = o.data.uv_layers.get(T.UV_M)
        if lay:
            o.data.uv_layers.remove(lay)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(caminho), export_format="GLB", use_selection=True, export_apply=False, export_skins=True,
        export_yup=True, export_influence_nb=4, export_attributes=False, export_extras=False,
        export_image_format="JPEG" if not animacoes else "AUTO", export_jpeg_quality=88, export_image_quality=88,
        export_animations=animacoes,
        **(dict(export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_step=1,
                export_anim_slide_to_zero=True, export_reset_pose_bones=True) if animacoes else {}))
    return caminho.stat().st_size


def juntar(obs, nome):
    if len(obs) > 1:
        for o in [x for x in bpy.context.view_layer.objects if x]:
            o.select_set(False)
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.join()
    obs[0].name = obs[0].data.name = nome
    return obs[0]


class Contexto:
    """O que o módulo do nível recebe."""

    def __init__(self, arm, por, design):
        self.arm, self.ob, self.design = arm, por, design
        self.material = material
        self.apagar, self.tirar = apagar, tirar_pecas

    def peca(self, nome):
        """(objeto, [índices das faces]) da peça do nível 3 com esse nome."""
        for o in [x for v in self.ob.values() for x in v]:
            ids, vals = MAT._pecas(o)
            if nome in ids and ids[nome] in set(vals):
                return o, [p.index for p in o.data.polygons if vals[p.vertices[0]] == ids[nome]]
        return None, []

    def solta(self, nome):
        """Cópia da peça num objeto próprio (pesada), para medir ou vestir algo nela."""
        o, fs = self.peca(nome)
        if o is None:
            return None
        k = o.copy()
        k.data = o.data.copy()
        bpy.context.scene.collection.objects.link(k)
        s = set(fs)
        apagar(k, [p.index for p in k.data.polygons if p.index not in s])
        k.name = f"medida_{nome}"
        return k


def rodar(a):
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=a.base)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    import humano as H
    if arm.animation_data:
        arm.animation_data.action = None
    H.pose_descanso(arm)
    bpy.context.view_layer.update()
    # uma pasta de texturas por processo: vários níveis rodam ao mesmo tempo
    T.pasta_unica = lambda nome="unico": T.GERADO / f"kits_{'corpo' if a.corpo else 't%d' % a.nivel}"
    uv0 = np.load(a.base + ".uv0.npz")
    for n in uv0.files:                               # UV do desenho em metros, por canto: sobrevive aos cortes
        at = bpy.data.objects[n].data.attributes.new("_uv0", "FLOAT2", "CORNER")
        at.data.foreach_set("vector", uv0[n].ravel())
    por = separar(arm)
    saida = pathlib.Path(a.saida).resolve() if a.saida else AQUI / "glb"
    rel = {}
    if a.corpo:
        for e in [e for e in por if e != "corpo"]:
            for o in por.pop(e):
                bpy.data.objects.remove(o, do_unlink=True)
        nivel, quais = argparse.Namespace(), ["corpo"]
    else:
        nivel = importlib.import_module(f"nivel_{a.nivel}")
        design = json.loads((PERS / "kits.json").read_text(encoding="utf-8"))
        MAT.COR.update(getattr(nivel, "COR", {}))
        MAT.LARG.update(getattr(nivel, "LARG", {}))
        for e, nomes in getattr(nivel, "TIRAR", {}).items():
            for o in por[e]:
                tirar_pecas(o, nomes)
        ctx = Contexto(arm, por, design)
        if hasattr(nivel, "aparar"):
            nivel.aparar(ctx)
        if hasattr(nivel, "modelar"):
            for e, obs in (nivel.modelar(ctx) or {}).items():
                for o in obs:
                    if not o.get("pecas"):
                        o["pecas"] = json.dumps({"1": o.name}, ensure_ascii=False)
                        at = o.data.attributes.get("peca") or o.data.attributes.new("peca", "INT", "POINT")
                        at.data.foreach_set("value", [1] * len(o.data.vertices))
                    if not o.data.uv_layers.get(T.UV_M):
                        T.uv_metros(o)
                        T.guardar_uv_metros(o)
                por.setdefault(e, []).extend(obs)
        for o in [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("medida_")]:
            bpy.data.objects.remove(o, do_unlink=True)
        for e in list(por):
            por[e] = [o for o in por[e] if len(o.data.polygons)]
        for o in [x for v in por.values() for x in v]:
            MAT._limpar_slots(o)
        quais = a.encaixes.split(",") if a.encaixes else list(ENCAIXES)
    aviso("separado em", round(time.time() - t0, 1), "s", {e: sum(map(tris, v)) for e, v in por.items()})
    if not a.corpo:                                   # o corpo fica com a pintura da cena pronta
        # o corpo e os outros encaixes ficam na cena só para a sombra (AO)
        pintar({e: por[e] for e in quais if por.get(e)}, nivel, a.px, a.nivel)
    for e in quais:
        if not por.get(e):
            continue
        ob = juntar(por[e], "corpo" if a.corpo else f"{e}_t{a.nivel}")
        nome = ob.name
        nt = tris(ob)
        kb = exportar([ob], arm, saida / f"{nome}.glb", a.corpo) // 1024
        rel[nome] = dict(tris=nt, kB=kb)
        aviso(nome, rel[nome])
    aviso("total", round(time.time() - t0, 1), "s;", sum(r["tris"] for r in rel.values()), "tris;",
          sum(r["kB"] for r in rel.values()), "kB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=os.environ.get("VENANCIO_BLEND"))
    ap.add_argument("--nivel", type=int, default=3)
    ap.add_argument("--corpo", action="store_true")
    ap.add_argument("--encaixes")
    ap.add_argument("--saida")
    ap.add_argument("--px", type=int, default=1024)
    rodar(ap.parse_args())
