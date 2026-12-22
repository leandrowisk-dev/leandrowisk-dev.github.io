"""
Kits de equipamento do Venâncio Cardo: a roupa não muda; 5 encaixes de armadura + arma trocam em 6 níveis.

  VENANCIO_BLEND=<base.blend> python3 modelo.py                 (uma vez: guarda a cena pronta)
  python3 kits/kits.py --base <base.blend> --corpo --atual       corpo.glb (roupa, props, esqueleto, animações) e as peças do nível 0
  python3 kits/kits.py --base <base.blend> --nivel 6 [--encaixes peito,cabeca] [--variante marfim] [--saida pasta]

Saída: kits/glb/corpo.glb e kits/glb/<encaixe>_t<n>.glb (malha + o MESMO esqueleto em T-pose, sem animação).
Trocar = tirar a malha do encaixe e pôr a outra no esqueleto do corpo (ver LEIA.md).

Cada encaixe é um módulo (cabeca, peito, bracos, pernas, pes, arma) com
  modelar(nivel, ctx) -> [objetos]     malhas em T-pose, já pesadas, materiais de ctx.mat("<nome na paleta>")
(a arma é do setor Props: devolve {parte: [objetos]} no referencial da pega, e `colocar_arma` a leva para a mão).
As ferramentas estão em comum.py; o desenho, em ../kits.md e ../kits.json.
"""
from __future__ import annotations

import argparse
import contextlib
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

import armadura as ARM  # noqa: E402
import comum as C  # noqa: E402
import humano as H  # noqa: E402
import materiais as MAT  # noqa: E402
import pintura as PT  # noqa: E402

ENCAIXES = ("cabeca", "peito", "bracos", "pernas", "pes", "arma")
# peça do modelo -> encaixe; o resto é "corpo" e nunca troca (as tiras do pé saem de pes_panos em `tiras_do_pe`)
DE_PECA = {"ombreira_esquerda": "peito", "ombreira_direita": "peito", "ombreira_correias": "peito",
           "escapulario_coluna": "peito", "bracadeira": "bracos", "cajado_haste": "arma", "campainha": "arma"}
aviso = C.aviso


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


def tiras_do_pe(ob, ids, vals):
    """Faces das tiras de pano enroladas no pé: as ilhas de `pes_panos` que não são a bota (as 2 maiores)."""
    pai = {}

    def raiz(i):
        while pai.setdefault(i, i) != i:
            pai[i] = pai[pai[i]]
            i = pai[i]
        return i
    fs = [p for p in ob.data.polygons if vals[p.vertices[0]] == ids["pes_panos"]]
    chave = [tuple(round(x, 5) for x in v.co) for v in ob.data.vertices]
    for p in fs:
        a = raiz(chave[p.vertices[0]])
        for i in p.vertices[1:]:
            pai[raiz(chave[i])] = a
    ilhas = {}
    for p in fs:
        ilhas.setdefault(raiz(chave[p.vertices[0]]), []).append(p.index)
    ord_ = sorted(ilhas.values(), key=lambda q: -sum(ob.data.polygons[i].area for i in q))
    aviso("ilhas do pé:", [(len(q), round(sum(ob.data.polygons[i].area for i in q) * 1e4)) for q in ord_][:8], len(ord_))
    return {i for q in ord_[N_BOTA:] for i in q}


N_BOTA = 2


def separar():
    """Divide as malhas do modelo por encaixe: {encaixe: [objetos]}; "corpo" = nunca troca."""
    por = {}
    for ob in [o for o in bpy.data.objects if o.type == "MESH" and o.get("pecas")]:
        ids, vals = MAT._pecas(ob)
        nome = {i: n for n, i in ids.items()}
        lado = np.array([DE_PECA.get(nome.get(vals[p.vertices[0]]), "corpo") for p in ob.data.polygons], object)
        if "pes_panos" in ids:
            lado[list(tiras_do_pe(ob, ids, vals))] = "pes"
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


def tris(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


# ==========================================================================
# Saída
# ==========================================================================
def juntar(obs, nome):
    if len(obs) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in obs:
            o.hide_set(False)
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        bpy.ops.object.join()
    obs[0].name = obs[0].data.name = nome
    return obs[0]


def exportar(obs, arm, caminho, animacoes=False, cor=False):
    bpy.ops.object.select_all(action="DESELECT")
    for o in obs + [arm]:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    caminho.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(caminho), export_format="GLB", use_selection=True, export_apply=False, export_skins=True,
        export_yup=True, export_influence_nb=4, export_attributes=False, export_extras=False,
        export_vertex_color="ACTIVE" if cor else "NONE", export_all_vertex_colors=False,
        export_image_format="AUTO", export_animations=animacoes,
        **(dict(export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_step=1,
                export_anim_slide_to_zero=True, export_reset_pose_bones=True) if animacoes else {}))
    return caminho.stat().st_size


def colocar_arma(mod, nivel, ctx):
    """O gerador da arma (Props) devolve {parte: [objetos]} no referencial da pega; aqui ela vai para a mão, em T-pose:
    a mesma conta do props.py (pega ancorada no osso, sino a prumo no gancho)."""
    import cajado as CJ
    import props as PR
    from mathutils import Matrix, Vector
    P, arm = C.P, ctx.arm
    ctx.posar(json.loads((PERS / "design.json").read_text(encoding="utf-8"))["pose_apresentacao"])
    pb = arm.pose.bones[P + "RightHand"]
    eixo = (pb.matrix.to_3x3() @ Vector((0, 0, 1))).normalized()
    eixo = -eixo if eixo.z < 0 else eixo
    fr = Vector((0, -1, 0))
    fr = (fr - fr.dot(eixo) * eixo).normalized()
    M = PR.matriz_eixos((-fr).cross(eixo).normalized(), -fr, eixo, arm.matrix_world @ pb.matrix @ PR.PEGA_NO_OSSO)
    fh = Vector((fr.x, fr.y, 0)).normalized()
    S = PR.matriz_eixos(fh.cross(Vector((0, 0, 1))) * -1, -fh, Vector((0, 0, 1)), M @ Vector(CJ._m(CJ.SINO)))
    inv = PR.matriz_osso(arm, P + "RightHand").inverted()
    ctx.posar()
    partes = mod.modelar(nivel, {"material": lambda chave, d: ctx.mat(chave), "paleta": ctx.paleta})
    out = []
    for parte, obs in partes.items():
        for o in obs:
            o.data = o.data.copy()
            C.transformar(o, inv @ (S @ Matrix.Translation(-Vector(CJ._m(CJ.SINO))) if parte == "sino" else M) @ o.matrix_world)
            o.matrix_world.identity()
            for q, v in zip(("quina", "cavidade"), C.curvatura(o)):      # peça que não veio de campo não traz o gasto
                if not o.data.attributes.get(q):
                    C.V.atributo(o, q, v)
            H.prender(o, arm, "sec_campainha_1" if parte == "sino" else P + "RightHand")
            out.append(o)
    C.V.ao_raios(out, [], n=12)
    return out


def rodar(a):
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=a.base)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    if arm.animation_data:
        arm.animation_data.action = None
    H.pose_descanso(arm)
    bpy.context.view_layer.update()
    por = separar()
    saida = pathlib.Path(a.saida).resolve() if a.saida else AQUI / "glb"
    dados = json.loads((PERS / "kits.json").read_text(encoding="utf-8"))
    aviso("cena aberta e separada em", round(time.time() - t0, 1), "s", {e: sum(map(tris, v)) for e, v in por.items()})
    rel = {}

    def grava(e, nome, obs, **k):
        ob = juntar(obs, nome)
        rel[nome] = dict(tris=tris(ob), kB=exportar([ob], arm, saida / f"{nome}.glb", **k) // 1024)
        aviso(nome, rel[nome], round(time.time() - t0, 1), "s")

    ARM._juntar = PT.marcando(ARM._juntar)          # cada pedaço guarda o nome depois do join (a pintura casa por nome)
    for nivel in [int(x) for x in a.nivel.split(",") if x]:
        pinta = nivel in PT.NIVEIS and not a.sem_pintura and not a.variante      # a variante de cor só existe no rascunho
        ctx = C.Contexto(arm, por, dados, nivel, a.variante)
        for e in (a.encaixes.split(",") if a.encaixes else ENCAIXES):
            t1 = time.time()
            try:
                mod = importlib.import_module(e)
            except ModuleNotFoundError as x:
                if x.name != e:
                    raise
                aviso(e, "sem gerador ainda")
                continue
            with PT.desenho_na_textura(C) if pinta else contextlib.nullcontext():
                obs = [o for o in (colocar_arma(mod, nivel, ctx) if e == "arma" else mod.modelar(nivel, ctx)) if o]
            ctx.posar()
            if not obs:
                continue
            C.acabar(obs, nivel)
            if pinta:                             # uma textura por encaixe no lugar da cor de vértice
                obs = PT.pintar_kit(e, nivel, obs)
            teto = dados["encaixes"][e]["triangulos_max"]
            n = sum(map(tris, obs))
            if n > teto:
                aviso(f"AVISO: {e}_t{nivel} tem {n} triângulos (teto {teto})")
            grava(e, f"{e}_t{nivel}{'m' if a.variante else ''}", obs, cor=not pinta)
            aviso("   ", e, round(time.time() - t1, 1), "s")
    if a.atual:                                   # nível 0: as peças de hoje, com a textura delas
        for e in [e for e in ENCAIXES if por.get(e)]:
            grava(e, f"{e}_t0", por[e])
    if a.corpo:
        grava("corpo", "corpo", por["corpo"], animacoes=True)
    aviso("total", round(time.time() - t0, 1), "s;", {k: v["tris"] for k, v in rel.items()})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=os.environ.get("VENANCIO_BLEND"))
    ap.add_argument("--nivel", default="", help="1 a 6, ou vários: 6,1")
    ap.add_argument("--encaixes")
    ap.add_argument("--variante", choices=list(C.VARIANTES))
    ap.add_argument("--corpo", action="store_true")
    ap.add_argument("--atual", action="store_true")
    ap.add_argument("--sem-pintura", action="store_true", help="rascunho em cor de vértice, mesmo nos níveis já pintados")
    ap.add_argument("--saida")
    rodar(ap.parse_args())
