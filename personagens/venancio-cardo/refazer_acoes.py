"""
Regera só algumas ações do Venâncio numa cena pronta (segundos, em vez dos ~10 min do
modelo.py). A cena é a que o modelo.py grava com VENANCIO_BLEND=<arquivo.blend>: já traz
malhas, pesos, ossos sec_ e ações. O .blend de entrada nunca é sobrescrito.

    python3 personagens/venancio-cardo/refazer_acoes.py <cena.blend> <saida.glb> [acao ...]
        --medir            mede cada ação pedida (pernas à vista, chão, cabeça, props)
        --sem-glb          não exporta (só mede)
        --blend <arquivo>  salva também uma cópia da cena com as ações novas

Sem nomes de ação, regera todas. Criar ossos e pesar NÃO se repetem aqui: mudança em
criar_ossos() ou pesar() (animacao.py) exige o modelo.py inteiro.
"""
import argparse
import importlib.util
import json
import pathlib
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parents[1] / "estudio"), str(AQUI)]
import bpy  # noqa: E402


def _modulo(nome, caminho):
    sp = importlib.util.spec_from_file_location(nome, caminho)
    m = importlib.util.module_from_spec(sp)
    sys.modules[nome] = m
    sp.loader.exec_module(m)
    return m


def abrir(cena):
    """(módulo animacao, armature, Ator) da cena, prontos para gerar ações."""
    bpy.ops.wm.open_mainfile(filepath=str(cena))
    bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = 30, 1.0
    anim = _modulo("venancio_animacao", AQUI / "animacao.py")
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    if arm.data.bones["sec_livro"].use_connect:        # cena montada antes da correção do livro
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode="EDIT")
        arm.data.edit_bones["sec_livro"].use_connect = False
        bpy.ops.object.mode_set(mode="OBJECT")
    pose = anim.pose_apresentacao()
    ator, _ = anim.montar_ator(arm, pose)
    # direção do braço na pose de costura: o armadura.montar mede no build, aqui refazemos
    import armadura
    import humano
    arm.animation_data.action = None
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    humano.pose_descanso(arm)
    humano.posar(arm, armadura.POSE_COSTURA)
    bpy.context.view_layer.update()
    armadura.REF_BRACO.update({lado: tuple(armadura._dir_braco(arm, lado)) for lado in armadura.LADOS})
    humano.pose_descanso(arm)
    return anim, arm, ator


def exportar(arm, destino):
    import humano
    humano._limitar_influencias(arm)
    humano.pose_descanso(arm)
    arm.animation_data.action = None
    bpy.ops.export_scene.gltf(filepath=str(destino), export_format="GLB", export_apply=False, export_skins=True,
                              export_yup=True, export_influence_nb=4, export_animations=True,
                              export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_step=1,
                              export_anim_slide_to_zero=True, export_reset_pose_bones=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cena")
    ap.add_argument("glb")
    ap.add_argument("acoes", nargs="*")
    ap.add_argument("--medir", action="store_true")
    ap.add_argument("--sem-glb", action="store_true")
    ap.add_argument("--blend")
    a = ap.parse_args()
    t0 = time.time()
    anim, arm, ator = abrir(a.cena)
    nomes = a.acoes or list(anim.ACOES)
    novas = anim.gerar_acoes(ator, nomes)
    print(f"[refazer] ações em {time.time() - t0:.1f} s")
    import armadura
    armadura.animar_telhas(arm, nomes)
    for velha in [x for x in bpy.data.actions if x.name not in anim.ACOES]:      # saíram do elenco (attack_1, attack_2)
        bpy.data.actions.remove(velha)
    ordem = [bpy.data.actions[n] for n in anim.ACOES if n in bpy.data.actions]
    anim.A.preparar_nla(arm, ordem)
    if a.medir:
        for ac in novas:
            print(json.dumps({ac.name: anim.medir_acao(arm, ator.esq, ac)}, ensure_ascii=False))
        print(f"[refazer] medida em {time.time() - t0:.1f} s")
    if not a.sem_glb:
        exportar(arm, a.glb)
        print(f"[refazer] {a.glb} ({time.time() - t0:.1f} s)")
    if a.blend:
        assert pathlib.Path(a.blend).resolve() != pathlib.Path(a.cena).resolve(), "não sobrescreva a cena de entrada"
        bpy.ops.wm.save_as_mainfile(filepath=a.blend, copy=True, compress=True)


if __name__ == "__main__":
    main()
