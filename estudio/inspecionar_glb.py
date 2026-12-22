"""
Inspeciona um .glb e confere contra o design.json do personagem.

Uso:
    python3 estudio/inspecionar_glb.py personagens/<nome> [versao]

`versao` (ex.: "leve") confere `<nome>_<versao>.glb` com os limites de
design.json["versoes"][versao].

Saída: JSON com dimensões, malhas, triângulos e materiais do .glb, e uma lista
de `problemas` (vazia = tudo coerente). Código de saída 1 se houver problemas.

Confere:
- o .glb existe e abre no Blender;
- cada cor da paleta do design.json existe como material de mesmo nome e com a
  mesma cor (tolerância pequena por arredondamento);
- não há materiais "soltos" fora da paleta (variantes "<cor>__<superfície>",
  como "habito__couro", contam como a cor "<cor>");
- com textura, a cor conferida é o fator multiplicado pela textura;
- a altura do modelo bate com design.json["altura_m"] (±5%);
- o número de triângulos está abaixo de design.json["limite_triangulos"]
  (padrão 60 000);
- se design.json tiver "material_unico": o .glb tem UMA malha e UM material com
  textura, opaco, e nenhuma imagem maior que versoes[<versao>]["atlas_px"]
  (padrão "cheia"). As cores ficam no atlas, então a paleta não é conferida aqui;
- se design.json tiver "rig" (ex.: "mixamo"): existe UM esqueleto com os 22
  ossos humanoides essenciais (nomes Mixamo), toda malha está ligada a ele,
  todo vértice tem peso e nenhum vértice tem mais de 4 influências.
"""

from __future__ import annotations

import json
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from blender_lib import limites, linear_para_hex  # noqa: E402


def _cor_base(entrada):
    """
    Cor base de um material. Sem textura, é o valor do Base Color. Com textura,
    é o fator constante multiplicado por ela (nó Mix em Multiply ou RGB), que é
    como o glTF guarda baseColorFactor × baseColorTexture.
    """
    if not entrada.is_linked:
        return entrada.default_value
    visitados, fila = set(), [entrada.links[0].from_node]
    while fila:
        n = fila.pop(0)
        if n.name in visitados:
            continue
        visitados.add(n.name)
        if n.type == "RGB":
            return n.outputs[0].default_value
        for e in n.inputs:
            if e.type == "RGBA":
                if e.is_linked:
                    fila.append(e.links[0].from_node)
                elif n.type in ("MIX", "MIX_RGB") and e.name not in ("Factor", "Fac"):
                    return e.default_value
    return (1.0, 1.0, 1.0, 1.0)


def _json_do_glb(glb: pathlib.Path) -> dict:
    dados = glb.read_bytes()
    return json.loads(dados[20:20 + int.from_bytes(dados[12:16], "little")])


def _distancia_hex(a: str, b: str) -> int:
    a, b = a.lstrip("#"), b.lstrip("#")
    return max(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (0, 2, 4))


def inspecionar(pasta: pathlib.Path, versao: str | None = None) -> dict:
    design = json.loads((pasta / "design.json").read_text(encoding="utf-8"))
    nome = design["nome"]
    arquivo = f"{nome}_{versao}" if versao else nome
    dados_versao = (design.get("versoes") or {}).get(versao or "cheia") or {}
    unico = bool(design.get("material_unico"))
    glb = pasta / f"{arquivo}.glb"
    problemas: list[str] = []
    if versao and not dados_versao:
        problemas.append(f"Versão '{versao}' não existe em design.json['versoes'].")

    if not glb.exists():
        return {"glb": str(glb), "problemas": [f"Arquivo {glb.name} não encontrado."]}

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    formas_osso = {pb.custom_shape for o in bpy.context.scene.objects if o.type == "ARMATURE"
                   for pb in o.pose.bones if pb.custom_shape}
    for forma in formas_osso:  # o importador cria uma esfera só para desenhar os ossos
        bpy.data.objects.remove(forma, do_unlink=True)
    malhas = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if any(o.type == "ARMATURE" for o in bpy.context.scene.objects):
        for o in bpy.context.scene.objects:  # mede na pose de descanso
            if o.type == "ARMATURE":
                o.data.pose_position = "REST"
        bpy.context.view_layer.update()
    mn, mx = limites()

    materiais, texturas, tamanhos = {}, {}, {}
    for m in bpy.data.materials:
        if not m.users or m.node_tree is None:
            continue
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            materiais[m.name] = linear_para_hex(_cor_base(bsdf.inputs["Base Color"]))
            imgs = sorted({n.image.name for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image})
            if imgs:
                texturas[m.name] = imgs
                tamanhos.update({i: max(bpy.data.images[i].size) for i in imgs})

    paleta = {k: (v if isinstance(v, str) else (v or {}).get("hex"))
              for k, v in design.get("paleta", {}).items()}
    paleta = {k: v.upper() for k, v in paleta.items() if isinstance(v, str) and v.startswith("#")}

    # Variantes de superfície: "habito__couro" é a cor "habito" com outra textura.
    base = lambda nome: nome.split("__")[0]  # noqa: E731
    usadas = {base(n) for n in materiais}
    if unico:
        if len(malhas) != 1:
            problemas.append(f"Esperada 1 malha, encontradas {len(malhas)}.")
        if len(materiais) != 1 or not texturas:
            problemas.append(f"Esperado 1 material com textura, encontrados: {sorted(materiais)}.")
        teto_px = dados_versao.get("atlas_px")
        for imagem, px in tamanhos.items():
            if teto_px and px > teto_px:
                problemas.append(f"Imagem '{imagem}' tem {px} px, acima de {teto_px}.")
        modos = {m["name"]: m.get("alphaMode", "OPAQUE") for m in _json_do_glb(glb).get("materials", [])}
        if set(modos.values()) - {"OPAQUE"}:
            problemas.append(f"Material com transparência: {modos}.")
        paleta = {}
    for chave, hexa in paleta.items():
        if chave not in usadas:
            problemas.append(f"Cor da paleta '{chave}' ({hexa}) não foi usada como material no modelo.")
    for mat_nome, cor in materiais.items():
        chave = base(mat_nome)
        if unico:
            break
        if chave not in paleta:
            problemas.append(f"Material '{mat_nome}' não existe na paleta do design.json.")
        elif _distancia_hex(cor, paleta[chave]) > 2:
            problemas.append(f"Material '{mat_nome}' tem cor {cor}, mas a paleta pede {paleta[chave]}.")

    altura = mx.z - mn.z
    corpo = bpy.context.scene.objects.get("corpo")
    if design.get("rig") and corpo is not None:  # humano: altura do corpo, sem cajado/chapéu
        dg = bpy.context.evaluated_depsgraph_get()
        ev = corpo.evaluated_get(dg)
        zs = [(ev.matrix_world @ v.co).z for v in ev.to_mesh().vertices]
        ev.to_mesh_clear()
        altura = max(zs) - min(zs)
    alvo = design.get("altura_m")
    if alvo and abs(altura - alvo) / alvo > 0.05:
        problemas.append(f"Altura do modelo {altura:.2f} m difere de altura_m={alvo} m (>5%).")

    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in malhas)
    limite = dados_versao.get("limite_triangulos") or design.get("limite_triangulos", 60000)
    if tris > limite:
        problemas.append(f"{tris} triângulos excede o limite de {limite}.")

    rig_info = None
    if design.get("rig"):
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        from humano import OSSOS_ESSENCIAIS
        arms = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
        if len(arms) != 1:
            problemas.append(f"Esperado 1 esqueleto no .glb, encontrado(s) {len(arms)}.")
        else:
            arm = arms[0]
            nomes = {b.name for b in arm.data.bones}
            faltam = [b for b in OSSOS_ESSENCIAIS if b not in nomes]
            if faltam:
                problemas.append(f"Ossos humanoides ausentes: {', '.join(faltam)}.")
            sem_peso, max_inf, soltas = 0, 0, []
            for o in malhas:
                if not any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers):
                    soltas.append(o.name)
                    continue
                ossos_idx = {g.index for g in o.vertex_groups if g.name in nomes}
                for v in o.data.vertices:
                    inf = [g for g in v.groups if g.group in ossos_idx and g.weight > 1e-4]
                    max_inf = max(max_inf, len(inf))
                    if not inf:
                        sem_peso += 1
            if soltas:
                problemas.append(f"Malhas sem esqueleto (não vão animar): {', '.join(sorted(soltas))}.")
            if sem_peso:
                problemas.append(f"{sem_peso} vértices sem peso de osso.")
            if max_inf > 4:
                problemas.append(f"Há vértices com {max_inf} influências (máximo 4 para Godot/Unity).")
            rig_info = {"ossos": len(nomes), "max_influencias": max_inf, "vertices_sem_peso": sem_peso}
        fbx = pasta / f"{arquivo}.fbx"
        if not fbx.exists():
            problemas.append(f"Arquivo {fbx.name} (para Mixamo/Unity) não encontrado.")

    return {
        "glb": str(glb),
        "rig": rig_info,
        "tamanho_kb": round(glb.stat().st_size / 1024, 1),
        "altura_m": round(altura, 3),
        "largura_m": round(mx.x - mn.x, 3),
        "profundidade_m": round(mx.y - mn.y, 3),
        "malhas": sorted(o.name for o in malhas),
        "triangulos": tris,
        "materiais": materiais,
        "texturas": texturas,
        "tamanho_imagens_px": tamanhos,
        "problemas": problemas,
    }


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not args:
        print(__doc__)
        sys.exit(2)
    resultado = inspecionar(pathlib.Path(args[0]), args[1] if len(args) > 1 else None)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    sys.exit(1 if resultado["problemas"] else 0)
