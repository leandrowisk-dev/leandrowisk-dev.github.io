"""Modelo 3D do Cavaleiro da Morte (Mem Cerdeira). Etapa: esqueleto e formas em cinzento.

    python3 personagens/cavaleiro-da-morte/modelo.py [--so corpo peito ...] [--exporta]

Cada encaixe tem o seu módulo (`peca_corpo.py`, `peca_peito.py`, `peca_bracos.py`, `peca_pernas.py`) e guarda-se sozinho em
`$CAVALEIRO_TRAB/<encaixe>.pkl`; `--so` refaz só esses. `provas.py` faz as poses, as folgas e as imagens.
"""
import argparse
import os
import pathlib
import pickle
import sys
import tempfile
import time

AQUI = pathlib.Path(__file__).resolve().parent
TRAB = pathlib.Path(os.environ.get("CAVALEIRO_TRAB", pathlib.Path(tempfile.gettempdir()) / "cavaleiro-da-morte"))
os.environ.setdefault("LACAIO_CACHE", str(TRAB / "cache"))
sys.path.insert(0, str(AQUI))

import esqueleto as E  # noqa: E402  (põe os módulos do conceito no caminho)
import numpy as np  # noqa: E402

ENCAIXES = ("corpo", "cabeca", "peito", "bracos", "pernas", "pes", "manta")
VER = ("descanso", "desenho", "agachar", "ao_alto", "duas_maos", "corrida")


def faz(nome, e):
    import montar
    import peca_bracos
    import peca_corpo
    import peca_peito
    import peca_pernas
    if nome == "manta":                                               # cai por cima do que já está vestido
        ps = [p for q in ("corpo", "peito", "pernas") for p in ler(q) if p.nome.split("_")[0] not in ("ombreira", "crina", "topete", "crista", "cranio", "queixada", "goela")]
        V = np.vstack([montar.deforma(p, {o: np.eye(4) for o in p.W}) for p in ps] + [p.V[p.F].mean(1) for p in ps] + [(p.V[p.F[:, 0]] + p.V[p.F[:, 1]]) / 2 for p in ps])
        return [peca_peito.manta(e, V[V[:, 1] > -.12])]
    fn = {"corpo": peca_corpo.corpo, "cabeca": peca_corpo.cabeca, "peito": peca_peito.peito, "bracos": peca_bracos.bracos, "pernas": peca_pernas.pernas, "pes": peca_pernas.pes}[nome]
    ps = fn(e)
    n = montar.limpa_escondidos(ps, e, nome, VER)
    print(f"[{nome}] {n} triângulos nunca vistos, tirados")
    return ps


def ler(nome):
    with open(TRAB / f"{nome}.pkl", "rb") as f:
        return pickle.load(f)


def tudo():
    return [p for q in ENCAIXES for p in ler(q)]


def conta(partes):
    out = {}
    for p in partes:
        out.setdefault(p.encaixe, {})[p.nome] = len(p.F)
    return out


def exporta(e, partes):
    """Um objeto por encaixe, com o esqueleto de 64 ossos: `cavaleiro-da-morte_cinza.glb`. Confere a pose do Blender com a da conta."""
    import bpy
    import montar
    import poses
    bpy.ops.wm.read_factory_settings(use_empty=True)
    arm = E.armadura(e)
    mt = montar.materiais()
    obs = {}
    for p in partes:
        o = montar.objeto(p, mt[p.cor])
        montar.riggar(p, o, arm)
        obs[p.nome] = o
    e.zera()
    poses.duas_maos(e)
    E.aplica(arm, e)
    m = e.matrizes()
    dg = bpy.context.evaluated_depsgraph_get()
    pior = 0
    for p in partes:
        me = obs[p.nome].evaluated_get(dg).data
        V = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", V)
        pior = max(pior, float(np.abs(V.reshape(-1, 3) - montar.deforma(p, m)).max()))
    for b in arm.pose.bones:
        b.matrix_basis.identity()
    inf = max(int(sum((w > 0).astype(int) for w in p.W.values()).max()) for p in partes)
    solto = sum(int((sum(p.W.values()) < .99).sum()) for p in partes)
    print(f"ossos {len(arm.data.bones)}; influências por vértice, máximo {inf}; vértices sem peso {solto}; maior diferença para a pose no Blender {pior * 1000:.2f} mm")
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=str(AQUI / "cavaleiro-da-morte_cinza.glb"), export_format="GLB", export_apply=False, export_animations=False, export_yup=True)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--so", nargs="*", default=ENCAIXES)
    a.add_argument("--exporta", action="store_true")
    a = a.parse_args()
    TRAB.mkdir(parents=True, exist_ok=True)
    e = E.Esqueleto()
    for q in ENCAIXES:
        if q in a.so or not (TRAB / f"{q}.pkl").exists():
            t = time.time()
            ps = faz(q, e)
            with open(TRAB / f"{q}.pkl", "wb") as f:
                pickle.dump(ps, f)
            print(f"[{q}] {sum(len(p.F) for p in ps)} triângulos em {time.time() - t:.0f} s", flush=True)
    t = conta(tudo())
    for q, d in t.items():
        print(q, sum(d.values()), d)
    print("total", sum(sum(d.values()) for d in t.values()))
    if a.exporta:
        exporta(e, tudo())


if __name__ == "__main__":
    main()
