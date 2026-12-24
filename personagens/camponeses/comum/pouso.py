"""Quem morre pousa no chão: cabeça, ombros, cotovelos, mãos, joelhos e pés no fim da `death`, sem nada pairando.

MEDIR (do .glb entregue, qualquer personagem, da raiz do repositório):
    python3 personagens/camponeses/comum/pouso.py <slug> [<slug>...] [leve]
MEDIR (do TRAB, sem exportar):  pouso.alturas(modelo, M, quadro)
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

P = "mixamorig:"
LADOS = {"Left": 1, "Right": -1}
DEDOS = tuple(f"Hand{d}{k}" for d in ("Index", "Middle", "Ring", "Pinky", "Thumb") for k in (1, 2, 3, 4))


def partes(V, W, ossos, cab):
    """{parte: índices} no descanso. V (n, 3), W (n, ossos), `cab` = cabeça de cada osso (m). Conta pele, roupa e o que se veste; pendurados `sec_*` ficam de fora."""
    col = lambda *ns: sum((W[:, ossos.index(P + n)] for n in ns if P + n in ossos), np.zeros(len(V)))  # noqa: E731
    perto = lambda o, r: np.linalg.norm(V - np.asarray(cab[P + o]), axis=1) < r  # noqa: E731
    sec = sum((W[:, i] for i, o in enumerate(ossos) if not o.startswith(P)), np.zeros(len(V)))
    r = {"cabeca": col("Head", "HeadTop_End") > .6, "costas": (col("Spine2", "Spine1") > .5) & (V[:, 1] > 0), "bacia": col("Hips") > .5}
    for l in LADOS:
        s = "E" if l == "Left" else "D"
        r["ombro_" + s] = (col(l + "Arm", l + "Shoulder", "Spine2") > .6) & perto(l + "Arm", .11) & (col(l + "Arm", l + "Shoulder") > .2)
        r["cotovelo_" + s] = (col(l + "Arm", l + "ForeArm") > .6) & perto(l + "ForeArm", .075)
        r["mao_" + s] = col(l + "Hand", *(l + d for d in DEDOS)) > .7
        r["joelho_" + s] = (col(l + "UpLeg", l + "Leg") > .6) & perto(l + "Leg", .10)
        r["pe_" + s] = col(l + "Foot", l + "ToeBase") > .6
    return {k: np.nonzero(v & (sec < .2))[0] for k, v in r.items()}


def alturas(m, M, quadro=-1):
    """{parte: altura do ponto mais baixo (mm)} no quadro (0..T-1; -1 = o último). `m`: `animacao.Modelo`; `M`: matrizes da ação."""
    M1 = {o: x[quadro][None] for o, x in M.items()}
    return {k: round(float(m.pele_lote(M1, i)[0, :, 2].min()) * 1000, 1) for k, i in partes(m.V, m.W, m.ossos, m.cab).items() if len(i)}


def do_glb(arq, acao="death"):
    """As mesmas alturas, medidas no .glb entregue: último quadro da ação."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(arq))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    a = next(x for x in bpy.data.actions if x.name.startswith(acao))
    ossos = [b.name for b in arm.data.bones]
    cab = {b.name: np.array(arm.matrix_world @ b.head_local) for b in arm.data.bones}
    obs = [o for o in bpy.data.objects if o.type == "MESH" and any(x.type == "ARMATURE" for x in o.modifiers)]
    V, W = [], []
    for o in obs:
        nomes = {g.index: ossos.index(g.name) for g in o.vertex_groups if g.name in ossos}
        w = np.zeros((len(o.data.vertices), len(ossos)))
        for v in o.data.vertices:
            for g in v.groups:
                if g.group in nomes:
                    w[v.index, nomes[g.group]] = g.weight
        V.append(np.array([o.matrix_world @ v.co for v in o.data.vertices])), W.append(w)
    p = partes(np.concatenate(V), np.concatenate(W), ossos, cab)
    arm.animation_data.action = a
    if getattr(a, "slots", None):
        arm.animation_data.action_slot = a.slots[0]
    bpy.context.scene.frame_set(int(round(a.frame_range[1])))
    dg, Z = bpy.context.evaluated_depsgraph_get(), []
    for o in obs:
        e = o.evaluated_get(dg)
        Z.append(np.array([(e.matrix_world @ v.co).z for v in e.data.vertices]))
    Z = np.concatenate(Z)
    return {k: round(float(Z[i].min()) * 1000, 1) for k, i in p.items() if len(i)}


if __name__ == "__main__":
    nomes = [x for x in sys.argv[1:] if x != "leve"]
    raiz = pathlib.Path(__file__).resolve().parents[2]
    for s_ in nomes:
        r_ = do_glb(raiz / s_ / f"{s_}{'_leve' if 'leve' in sys.argv else ''}.glb")
        print(f"POUSO {s_}{' leve' if 'leve' in sys.argv else ''} (mm, ponto mais baixo no último quadro da death): " + "  ".join(f"{k} {v:.0f}" for k, v in r_.items()))
