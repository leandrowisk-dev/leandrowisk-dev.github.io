"""
Biblioteca compartilhada do Estúdio de Personagens.

Usa o Blender como módulo Python (pacote `bpy` do PyPI), sem interface gráfica,
para montar personagens low-poly com primitivas, exportar .glb e renderizar
imagens de conferência (preview colorido e silhueta).

Convenções
----------
- Unidades em metros, eixo Z para cima, personagem de frente para -Y,
  pés em z = 0, centro em x = 0. (O exportador glTF converte para Y-up.)
- Cada cor da paleta do `design.json` vira um material com o MESMO nome da
  chave (ex.: paleta["pele"] -> material "pele"). O Revisor confere isso.
- Cores no design.json são hex sRGB ("#RRGGBB").

Uso típico em personagens/<nome>/modelo.py:

    import sys, pathlib
    AQUI = pathlib.Path(__file__).resolve().parent
    sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
    from blender_lib import *

    design = carregar_design(AQUI)
    preparar_cena()
    m = materiais_da_paleta(design["paleta"])
    esfera("cabeca", (0, 0, 1.55), (0.12, 0.12, 0.14), m["pele"])
    ...
    gerar_saidas(AQUI, design["nome"])
"""

from __future__ import annotations

import json
import math
import pathlib
from typing import Iterable, Sequence

import bpy
from mathutils import Matrix, Vector

Vec3 = Sequence[float]

__all__ = [
    "carregar_design", "preparar_cena", "hex_para_linear", "linear_para_hex",
    "material", "materiais_da_paleta", "esfera", "caixa", "cilindro", "cone",
    "segmento", "capsula", "toro", "par", "suavizar", "limites",
    "fita", "girar", "girar_ponto",
    "agrupar", "exportar_glb", "renderizar_preview", "renderizar_silhueta",
    "gerar_saidas",
]


# --------------------------------------------------------------------------
# Design e cena
# --------------------------------------------------------------------------

def carregar_design(pasta: pathlib.Path | str) -> dict:
    """Lê personagens/<nome>/design.json."""
    caminho = pathlib.Path(pasta) / "design.json"
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def preparar_cena() -> None:
    """Cena vazia, unidades métricas."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cena = bpy.context.scene
    cena.unit_settings.system = "METRIC"
    cena.unit_settings.scale_length = 1.0


# --------------------------------------------------------------------------
# Cores e materiais
# --------------------------------------------------------------------------

def _srgb_para_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _linear_para_srgb(c: float) -> float:
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


def hex_para_linear(hexa: str) -> tuple[float, float, float, float]:
    h = hexa.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Cor inválida: {hexa!r} (use #RRGGBB)")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return (_srgb_para_linear(r), _srgb_para_linear(g), _srgb_para_linear(b), 1.0)


def linear_para_hex(rgba: Iterable[float]) -> str:
    r, g, b = list(rgba)[:3]
    return "#" + "".join(f"{round(_linear_para_srgb(c) * 255):02X}" for c in (r, g, b))


def material(nome: str, hexa: str, rugosidade: float = 0.6, metalico: float = 0.0,
             emissao: float = 0.0) -> bpy.types.Material:
    """Material Principled BSDF simples (exporta limpo para glTF)."""
    mat = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    cor = hex_para_linear(hexa)
    bsdf.inputs["Base Color"].default_value = cor
    bsdf.inputs["Roughness"].default_value = rugosidade
    bsdf.inputs["Metallic"].default_value = metalico
    if emissao > 0:
        bsdf.inputs["Emission Color"].default_value = cor
        bsdf.inputs["Emission Strength"].default_value = emissao
    mat.diffuse_color = cor
    return mat


def materiais_da_paleta(paleta: dict, ajustes: dict | None = None) -> dict:
    """
    Cria um material por cor da paleta, com o mesmo nome da chave.

    paleta  = {"pele": "#C68642", "metal": "#B0B0B0", ...}
    ajustes = {"metal": {"metalico": 1.0, "rugosidade": 0.3}}  (opcional)

    Valores da paleta que não sejam strings "#RRGGBB" (ex.: comentários) são ignorados.
    """
    ajustes = ajustes or {}
    mats = {}
    for chave, valor in paleta.items():
        hexa = valor if isinstance(valor, str) else (valor or {}).get("hex")
        if not (isinstance(hexa, str) and hexa.startswith("#")):
            continue
        mats[chave] = material(chave, hexa, **ajustes.get(chave, {}))
    return mats


# --------------------------------------------------------------------------
# Primitivas (todas retornam o objeto criado)
# --------------------------------------------------------------------------

def _finaliza(obj, nome: str, mat, suave: bool = True):
    obj.name = nome
    obj.data.name = nome
    if mat is not None:
        obj.data.materials.clear()
        obj.data.materials.append(mat)
    if suave:
        suavizar(obj)
    return obj


def esfera(nome: str, local: Vec3, escala: Vec3 | float = 1.0, mat=None,
           segmentos: int = 24, aneis: int = 16, rot: Vec3 = (0, 0, 0)):
    """Esfera de raio 1 escalada (use escala como 'raios' em x, y, z)."""
    if isinstance(escala, (int, float)):
        escala = (escala, escala, escala)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segmentos, ring_count=aneis, radius=1,
                                         location=local, rotation=rot)
    obj = bpy.context.object
    obj.scale = escala
    return _finaliza(obj, nome, mat)


def caixa(nome: str, local: Vec3, dimensoes: Vec3, mat=None, chanfro: float = 0.0,
          rot: Vec3 = (0, 0, 0)):
    """Caixa com dimensões totais (x, y, z). `chanfro` arredonda as quinas."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=local, rotation=rot)
    obj = bpy.context.object
    obj.scale = dimensoes
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if chanfro > 0:
        mod = obj.modifiers.new("chanfro", "BEVEL")
        mod.width = chanfro
        mod.segments = 3
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return _finaliza(obj, nome, mat, suave=chanfro > 0)


def cilindro(nome: str, local: Vec3, raio: float, altura: float, mat=None,
             rot: Vec3 = (0, 0, 0), vertices: int = 24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=raio, depth=altura,
                                        location=local, rotation=rot)
    return _finaliza(bpy.context.object, nome, mat)


def cone(nome: str, local: Vec3, raio_base: float, raio_topo: float, altura: float,
         mat=None, rot: Vec3 = (0, 0, 0), vertices: int = 24):
    """Cone/tronco de cone ao longo de Z local (base embaixo)."""
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=raio_base, radius2=raio_topo,
                                    depth=altura, location=local, rotation=rot)
    return _finaliza(bpy.context.object, nome, mat)


def segmento(nome: str, a: Vec3, b: Vec3, raio_a: float, raio_b: float | None = None,
             mat=None, vertices: int = 20):
    """Tronco de cone ligando o ponto `a` ao ponto `b` (bom para braços, pernas, pescoço)."""
    raio_b = raio_a if raio_b is None else raio_b
    va, vb = Vector(a), Vector(b)
    eixo = vb - va
    meio = (va + vb) / 2
    rot = Vector((0, 0, 1)).rotation_difference(eixo.normalized()).to_euler()
    return cone(nome, meio, raio_a, raio_b, eixo.length, mat, rot=rot, vertices=vertices)


def capsula(nome: str, a: Vec3, b: Vec3, raio: float, mat=None):
    """Segmento com pontas arredondadas, unido num único objeto."""
    corpo = segmento(nome, a, b, raio, raio, mat)
    p1 = esfera(nome + "_p1", a, raio, mat, segmentos=20, aneis=12)
    p2 = esfera(nome + "_p2", b, raio, mat, segmentos=20, aneis=12)
    return _juntar([corpo, p1, p2], nome)


def toro(nome: str, local: Vec3, raio_maior: float, raio_menor: float, mat=None,
         rot: Vec3 = (0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=raio_maior, minor_radius=raio_menor,
                                     major_segments=32, minor_segments=12,
                                     location=local, rotation=rot)
    return _finaliza(bpy.context.object, nome, mat)


def fita(nome: str, a: Vec3, b: Vec3, largura: float, espessura: float, normal: Vec3,
         mat=None, chanfro: float = 0.0):
    """
    Caixa fina de `a` até `b` (alça, faixa, cinto reto, pena achatada...), com a face
    larga voltada para `normal` (ex.: (0, -1, 0) = face para a frente do personagem).
    `largura` é medida perpendicular a `normal`; `espessura`, ao longo dela.
    """
    va, vb = Vector(a), Vector(b)
    z = (vb - va).normalized()
    n = Vector(normal)
    y = n - n.dot(z) * z
    if y.length < 1e-6:
        raise ValueError("fita: `normal` não pode ser paralela a b - a")
    y.normalize()
    x = y.cross(z)
    rot = Matrix((x, y, z)).transposed().to_euler()
    return caixa(nome, tuple((va + vb) / 2), (largura, espessura, (vb - va).length),
                 mat, chanfro, rot)


def _matriz_giro(pivo: Vec3, graus: float, eixo: str) -> Matrix:
    p = Vector(pivo)
    return (Matrix.Translation(p) @ Matrix.Rotation(math.radians(graus), 4, eixo)
            @ Matrix.Translation(-p))


def girar(objs, pivo: Vec3, graus: float, eixo: str = "X") -> None:
    """
    Gira objetos já criados em torno de um pivô (coordenadas de mundo).
    Ex.: inclinar tronco+cabeça 7° para a frente (-Y) em torno da cintura:
        girar(objs_do_tronco, (0, 0, z_cintura), 7, "X")
    (ângulo positivo em X leva o que está ACIMA do pivô para -Y).
    """
    m = _matriz_giro(pivo, graus, eixo)
    for o in objs:
        o.matrix_world = m @ o.matrix_world
    bpy.context.view_layer.update()


def girar_ponto(ponto: Vec3, pivo: Vec3, graus: float, eixo: str = "X") -> tuple:
    """Mesmo giro de `girar`, aplicado a um ponto (para ligar peças giradas e não giradas)."""
    return tuple(_matriz_giro(pivo, graus, eixo) @ Vector(ponto))


def par(funcao, nome: str, *args, **kwargs):
    """
    Cria a peça dos dois lados (x e -x). Pontos/locais em args e kwargs que sejam
    tuplas de 3 números têm o X espelhado no lado direito.
    Ex.: par(capsula, "braco", (0.2, 0, 1.4), (0.25, 0, 1.0), 0.04, m["pele"])
    Gera "braco_E" (x positivo = esquerda do personagem) e "braco_D".
    """
    def espelha(v):
        if isinstance(v, (tuple, list)) and len(v) == 3 and all(isinstance(c, (int, float)) for c in v):
            return (-v[0], v[1], v[2])
        return v

    esq = funcao(nome + "_E", *args, **kwargs)
    dir_args = [espelha(a) for a in args]
    dir_kwargs = {k: espelha(v) for k, v in kwargs.items()}
    if "rot" in kwargs:  # espelha rotação em Y e Z
        r = kwargs["rot"]
        dir_kwargs["rot"] = (r[0], -r[1], -r[2])
    dire = funcao(nome + "_D", *dir_args, **dir_kwargs)
    return esq, dire


def suavizar(obj) -> None:
    for p in obj.data.polygons:
        p.use_smooth = True


def _juntar(objs: list, nome: str):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    obj = bpy.context.object
    obj.name = nome
    obj.data.name = nome
    return obj


# --------------------------------------------------------------------------
# Montagem, exportação e renders
# --------------------------------------------------------------------------

def _malhas():
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]


def limites() -> tuple[Vector, Vector]:
    """Caixa envolvente (mín, máx) de todas as malhas, em coordenadas de mundo."""
    pts = [o.matrix_world @ Vector(c) for o in _malhas() for c in o.bound_box]
    if not pts:
        raise RuntimeError("Nenhuma malha na cena.")
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return mn, mx


def agrupar(nome_raiz: str):
    """Coloca todas as malhas sob um Empty raiz (vira o nó principal do .glb)."""
    bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
    raiz = bpy.context.object
    raiz.name = nome_raiz
    for o in _malhas():
        if o.parent is None:
            o.parent = raiz
    return raiz


def exportar_glb(caminho: pathlib.Path | str) -> pathlib.Path:
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=str(caminho),
        export_format="GLB",
        export_apply=True,
        export_cameras=False,
        export_lights=False,
        export_yup=True,
    )
    return caminho


def _camera(alvo: Vector, distancia: float, azimute_graus: float, elevacao_graus: float,
            escala_orto: float):
    az, el = math.radians(azimute_graus), math.radians(elevacao_graus)
    # azimute 0 = de frente (câmera em -Y olhando para +Y)
    pos = alvo + Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el))) * distancia
    bpy.ops.object.camera_add(location=pos)
    cam = bpy.context.object
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = escala_orto
    cam.data.clip_end = distancia * 4
    bpy.ops.object.empty_add(location=alvo)
    mira = bpy.context.object
    mira.name = "_mira"
    c = cam.constraints.new("TRACK_TO")
    c.target = mira
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam, mira


def _render(caminho, resolucao: int, amostras: int):
    cena = bpy.context.scene
    cena.render.engine = "CYCLES"          # Eevee/Workbench precisam de GPU/EGL; Cycles roda em CPU
    cena.cycles.device = "CPU"
    cena.cycles.samples = amostras
    cena.cycles.use_denoising = False
    cena.render.resolution_x = resolucao
    cena.render.resolution_y = resolucao
    cena.render.image_settings.file_format = "PNG"
    cena.view_settings.view_transform = "Standard"   # cores do PNG = cores da paleta (sem AgX/Filmic)
    cena.view_settings.look = "None"
    cena.render.filepath = str(caminho)
    for m in ("filename", "date", "time", "render_time", "camera", "scene", "frame", "hostname", "memory"):
        if hasattr(cena.render, "use_stamp_" + m):   # sem caminho nem dados da máquina no PNG
            setattr(cena.render, "use_stamp_" + m, False)
    bpy.ops.render.render(write_still=True)


def _limpa(objs):
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)


def renderizar_preview(caminho, resolucao: int = 900, amostras: int = 48,
                       azimute: float = 30, elevacao: float = 12, fundo: str = "#E9E6E1"):
    """Render colorido em 3/4 (Cycles CPU), luz de três pontos."""
    mn, mx = limites()
    centro = (mn + mx) / 2
    tamanho = max(mx.z - mn.z, mx.x - mn.x, mx.y - mn.y)
    cam, mira = _camera(centro, tamanho * 3, azimute, elevacao, tamanho * 1.2)

    mundo = bpy.data.worlds.new("mundo")
    mundo.use_nodes = True
    mundo.node_tree.nodes["Background"].inputs["Color"].default_value = hex_para_linear(fundo)
    mundo.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8
    bpy.context.scene.world = mundo

    luzes = []
    for nome, rot, forca in (("chave", (50, 0, 35), 2.6), ("preenchimento", (60, 0, -50), 1.2),
                             ("recorte", (-60, 0, 160), 2.5)):
        bpy.ops.object.light_add(type="SUN", rotation=tuple(math.radians(r) for r in rot))
        luz = bpy.context.object
        luz.name = "_luz_" + nome
        luz.data.energy = forca
        luzes.append(luz)

    _render(caminho, resolucao, amostras)
    _limpa([cam, mira, *luzes])
    return pathlib.Path(caminho)


def renderizar_silhueta(caminho, resolucao: int = 600, azimute: float = 0):
    """Silhueta preta chapada sobre branco, de frente — para avaliar leitura da forma."""
    mn, mx = limites()
    centro = (mn + mx) / 2
    tamanho = max(mx.z - mn.z, mx.x - mn.x)
    cam, mira = _camera(centro, tamanho * 3, azimute, 0, tamanho * 1.15)

    preto = bpy.data.materials.new("_silhueta")
    preto.use_nodes = True
    nos = preto.node_tree.nodes
    nos.clear()
    em = nos.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0, 0, 0, 1)
    saida = nos.new("ShaderNodeOutputMaterial")
    preto.node_tree.links.new(em.outputs[0], saida.inputs[0])

    # troca cada slot no lugar (sem clear/append, que zeraria o material_index das
    # faces de peças com mais de um material)
    originais = {o.name: list(o.data.materials) for o in _malhas()}
    for o in _malhas():
        if len(o.data.materials) == 0:
            o.data.materials.append(preto)
        for i in range(len(o.data.materials)):
            o.data.materials[i] = preto

    mundo = bpy.data.worlds.new("mundo_branco")
    mundo.use_nodes = True
    mundo.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
    mundo.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    anterior = bpy.context.scene.world
    bpy.context.scene.world = mundo

    _render(caminho, resolucao, 4)

    for o in _malhas():
        orig = originais[o.name]
        if not orig:
            o.data.materials.clear()
        for i, m in enumerate(orig):
            o.data.materials[i] = m
    bpy.context.scene.world = anterior
    _limpa([cam, mira])
    return pathlib.Path(caminho)


def gerar_saidas(pasta: pathlib.Path | str, nome: str, preview: bool = True) -> dict:
    """Agrupa, exporta <nome>.glb e renderiza preview.png e silhueta.png na pasta."""
    pasta = pathlib.Path(pasta)
    agrupar(nome)
    glb = exportar_glb(pasta / f"{nome}.glb")
    mn, mx = limites()
    saidas = {
        "glb": str(glb),
        "altura_m": round(mx.z - mn.z, 3),
        "largura_m": round(mx.x - mn.x, 3),
        "profundidade_m": round(mx.y - mn.y, 3),
        "malhas": len(_malhas()),
        "triangulos": sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in _malhas()),
    }
    if preview:
        saidas["preview"] = str(renderizar_preview(pasta / "preview.png"))
        saidas["silhueta"] = str(renderizar_silhueta(pasta / "silhueta.png"))
        _registrar_iteracao(pasta, saidas)
    print("[estudio] " + json.dumps(saidas, ensure_ascii=False))
    return saidas


def _registrar_iteracao(pasta: pathlib.Path, saidas: dict) -> None:
    """
    Guarda uma cópia de cada render em personagens/<slug>/.iteracoes/ (fora do git)
    para o painel mostrar a evolução da modelagem.
    """
    import shutil
    from datetime import datetime

    pasta_it = pasta / ".iteracoes"
    pasta_it.mkdir(exist_ok=True)
    n = len(list(pasta_it.glob("*.png"))) + 1
    agora = datetime.now().astimezone()
    nome = f"{n:03d}.png"
    shutil.copyfile(pasta / "preview.png", pasta_it / nome)
    registro = {"n": n, "quando": agora.isoformat(timespec="seconds"), "arquivo": nome,
                **{k: saidas[k] for k in ("altura_m", "malhas", "triangulos")}}
    with open(pasta_it / "log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")
