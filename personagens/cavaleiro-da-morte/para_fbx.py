"""As ações em .fbx, para o Unity: só o esqueleto (`acoes/cavaleiro_acoes.fbx`) ou dentro do .fbx vestido.

O .fbx vestido entra no Blender, recebe uma ação por clipe e volta a sair. Malha, pesos e imagens passam sem conta nenhuma."""
import pathlib
import sys
import tempfile

import numpy as np

import mexer as X

AQUI = pathlib.Path(__file__).resolve().parent
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)              # Blender -> glTF


def deformacoes(arq):
    """{ação: (quadros, {osso: (n, 4, 4) que leva o osso do descanso à pose, eixos do Blender})}, lidas do .glb das ações."""
    from scipy.spatial.transform import Rotation
    g = X.Glb(arq)
    nos = g.j["nodes"]
    pai = {c: i for i, n in enumerate(nos) for c in n.get("children", [])}
    sk = g.j["skins"][0]
    ib = g.ler(sk["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    K = np.eye(4)
    K[:3, :3] = C
    out = {}
    for an in g.j["animations"]:
        D, n = {}, 0
        for c in an["channels"]:
            v = g.ler(an["samplers"][c["sampler"]]["output"])
            D[c["target"]["node"], c["target"]["path"]] = v
            n = max(n, len(v))
        G = {}

        def mundo(i):
            if i not in G:
                x = nos[i]
                M = np.tile(np.eye(4), (n, 1, 1))
                t, r = D.get((i, "translation"), np.array([x.get("translation", [0, 0, 0])])), D.get((i, "rotation"), np.array([x.get("rotation", [0, 0, 0, 1])]))
                M[:, :3, 3] = t if len(t) == n else t[:1]
                M[:, :3, :3] = Rotation.from_quat(r if len(r) == n else r[:1]).as_matrix()
                G[i] = mundo(pai[i]) @ M if i in pai else M
            return G[i]
        out[an["name"]] = n, {nos[i]["name"]: np.linalg.inv(K) @ mundo(i) @ ib[k] @ K for k, i in enumerate(sk["joints"])}
    return out


def _acoes(arm, defs):
    import bpy
    from mathutils import Matrix, Quaternion
    ossos = [b for b in arm.data.bones]
    MA = np.array(arm.matrix_world)
    rest = {b.name: np.array(b.matrix_local) for b in ossos}
    for b in arm.pose.bones:
        b.rotation_mode = "QUATERNION"
    ad = arm.animation_data_create()
    for nome, (n, D) in defs.items():
        ac = bpy.data.actions.new(nome)
        ac.use_fake_user = True
        ad.action = ac
        canais = {}
        for b in ossos:
            P = np.linalg.inv(MA) @ D[b.name] @ MA @ rest[b.name]
            if b.parent:
                L = np.linalg.inv(rest[b.parent.name]) @ rest[b.name]
                P = np.linalg.inv(np.linalg.inv(MA) @ D[b.parent.name] @ MA @ rest[b.parent.name] @ L) @ P
            else:
                P = np.linalg.inv(rest[b.name]) @ P
            q = []
            for M in P:
                w = Matrix(M.tolist()).to_quaternion()
                if q and w.dot(Quaternion(q[-1])) < 0:
                    w = -w
                q.append(tuple(w))
            canais[b.name] = P[:, :3, 3], np.array(q)
        arm.pose.bones[0].keyframe_insert("location", frame=1)         # cria a faixa da ação para esta armadura
        for f in list(_curvas(ac)):
            _curvas(ac).remove(f)
        for o, (t, q) in canais.items():
            for via, v in (("location", t), ("rotation_quaternion", q)):
                for i in range(v.shape[1]):
                    f = _curvas(ac).new(f'pose.bones["{o}"].{via}', index=i)
                    f.keyframe_points.add(n)
                    f.keyframe_points.foreach_set("co", np.c_[np.arange(1, n + 1), v[:, i]].astype(np.float32).ravel())
                    f.keyframe_points.foreach_set("interpolation", [1] * n)
                    f.update()
    ad.action = None


def _curvas(ac):
    if hasattr(ac, "fcurves"):
        return ac.fcurves
    return ac.layers[0].strips[0].channelbags[0].fcurves


def grava(vestido, saida, acoes, malha=True):
    """vestido: .fbx com o esqueleto; saida: onde gravar (pode ser o mesmo); acoes: .glb das ações."""
    import bpy
    sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
    import humano as H
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = X.FPS
    with tempfile.TemporaryDirectory() as t:
        bpy.ops.import_scene.fbx(filepath=str(vestido), use_anim=False, automatic_bone_orientation=False, ignore_leaf_bones=False)
        arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
        for o in list(bpy.data.objects):
            if o.type != "ARMATURE" and not malha:
                bpy.data.objects.remove(o)
        for a in list(bpy.data.actions):
            bpy.data.actions.remove(a)
        for i in bpy.data.images:                                      # o exportador só embute imagens que estejam em disco
            if malha and i.packed_file:
                i.filepath_raw = str(pathlib.Path(t) / pathlib.Path(i.filepath.replace("\\", "/")).name)
                pathlib.Path(i.filepath_raw).write_bytes(i.packed_file.data)
        _acoes(arm, deformacoes(acoes))
        H.exportar_fbx(saida, animacoes=True)
    return saida
