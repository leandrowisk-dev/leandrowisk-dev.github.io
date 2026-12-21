"""
Inspeciona um .glb e confere contra o design.json do personagem.

Uso:
    python3 estudio/inspecionar_glb.py personagens/<nome>

Saída: JSON com dimensões, malhas, triângulos e materiais do .glb, e uma lista
de `problemas` (vazia = tudo coerente). Código de saída 1 se houver problemas.

Confere:
- o .glb existe e abre no Blender;
- cada cor da paleta do design.json existe como material de mesmo nome e com a
  mesma cor (tolerância pequena por arredondamento);
- não há materiais "soltos" fora da paleta;
- a altura do modelo bate com design.json["altura_m"] (±5%);
- o número de triângulos está abaixo de design.json["limite_triangulos"]
  (padrão 60 000).
"""

from __future__ import annotations

import json
import pathlib
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from blender_lib import limites, linear_para_hex  # noqa: E402


def _distancia_hex(a: str, b: str) -> int:
    a, b = a.lstrip("#"), b.lstrip("#")
    return max(abs(int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) for i in (0, 2, 4))


def inspecionar(pasta: pathlib.Path) -> dict:
    design = json.loads((pasta / "design.json").read_text(encoding="utf-8"))
    nome = design["nome"]
    glb = pasta / f"{nome}.glb"
    problemas: list[str] = []

    if not glb.exists():
        return {"glb": str(glb), "problemas": [f"Arquivo {glb.name} não encontrado."]}

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(glb))
    malhas = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    mn, mx = limites()

    materiais = {}
    for m in bpy.data.materials:
        if not m.users or m.node_tree is None:
            continue
        bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf:
            materiais[m.name] = linear_para_hex(bsdf.inputs["Base Color"].default_value)

    paleta = {k: (v if isinstance(v, str) else (v or {}).get("hex"))
              for k, v in design.get("paleta", {}).items()}
    paleta = {k: v.upper() for k, v in paleta.items() if isinstance(v, str) and v.startswith("#")}

    for chave, hexa in paleta.items():
        if chave not in materiais:
            problemas.append(f"Cor da paleta '{chave}' ({hexa}) não foi usada como material no modelo.")
        elif _distancia_hex(materiais[chave], hexa) > 2:
            problemas.append(f"Material '{chave}' tem cor {materiais[chave]}, mas a paleta pede {hexa}.")
    for chave in materiais:
        if chave not in paleta:
            problemas.append(f"Material '{chave}' não existe na paleta do design.json.")

    altura = mx.z - mn.z
    alvo = design.get("altura_m")
    if alvo and abs(altura - alvo) / alvo > 0.05:
        problemas.append(f"Altura do modelo {altura:.2f} m difere de altura_m={alvo} m (>5%).")

    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in malhas)
    limite = design.get("limite_triangulos", 60000)
    if tris > limite:
        problemas.append(f"{tris} triângulos excede o limite de {limite}.")

    return {
        "glb": str(glb),
        "tamanho_kb": round(glb.stat().st_size / 1024, 1),
        "altura_m": round(altura, 3),
        "largura_m": round(mx.x - mn.x, 3),
        "profundidade_m": round(mx.y - mn.y, 3),
        "malhas": sorted(o.name for o in malhas),
        "triangulos": tris,
        "materiais": materiais,
        "problemas": problemas,
    }


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if not args:
        print(__doc__)
        sys.exit(2)
    resultado = inspecionar(pathlib.Path(args[0]))
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    sys.exit(1 if resultado["problemas"] else 0)
