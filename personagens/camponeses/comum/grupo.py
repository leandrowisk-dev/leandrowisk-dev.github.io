"""grupo.png: os camponeses lado a lado, na mesma escala, de frente e a 52 graus, e a tira em cinza com cada um a 64 px de altura.

    python3 personagens/camponeses/comum/grupo.py [slugs...] [saida.png]     # sem slugs: os dez prontos

Quem já tem animação no .glb é fotografado no primeiro quadro da `idle-loop` (o arquivo só é lido). Quem ainda não tem usa as fotos
da pose parada que o `modelo.py` dele deixou na pasta temporária (rode-o antes)."""
import json
import pathlib
import struct
import sys
import tempfile

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path[:0] = [str(RAIZ.parent / "estudio"), str(AQUI.parent)]
from PIL import Image, ImageDraw  # noqa: E402

PX_M, LARG = 430, 1.62                                       # pixels por metro da folha; largura padrão das fotos
CIMA = np.cos(np.radians(52)) * 1.70 + .28                   # altura de uma pessoa na tela, a 52 graus (m)


def _acoes(glb):
    d = glb.read_bytes()
    return [a.get("name") for a in json.loads(d[20:20 + struct.unpack("<I", d[12:16])[0]]).get("animations", [])]


def _do_glb(slug, pasta):
    """Fotos do .glb no primeiro quadro da `idle-loop`, com a luz e a câmera do estúdio."""
    import bpy

    from comum import vista as VI
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(RAIZ / slug / f"{slug}.glb"))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    a = next(a for a in bpy.data.actions if a.name.startswith("idle-loop"))
    arm.animation_data_create()
    for t in arm.animation_data.nla_tracks:
        t.mute = True
    arm.animation_data.action = a
    if len(a.slots):
        arm.animation_data.action_slot = a.slots[0]
    bpy.context.scene.frame_set(int(a.frame_range[0]))
    VI.estudio()
    r = []
    for v, el, al in (("frente", 6, (-.12, -.10, .87)), ("cima", 52, (-.12, -.12, .92))):
        f = pasta / f"grupo_{v}.png"
        VI.foto(f, 14, el, al, LARG, (900, 1125), 40)
        r.append((f, LARG))
    return r


def _da_pasta(slug, pasta):
    import ast
    larg = LARG
    for no in ast.walk(ast.parse((RAIZ / slug / "modelo.py").read_text())):      # largura das fotos dele, sem importar o módulo
        if isinstance(no, ast.Assign) and getattr(no.targets[0], "id", "") == "QUADRO":
            larg = ast.literal_eval(no.value)[1]
    return [(pasta / f"dupla_{v}_cheia.png", larg) for v in ("frente", "cima")]


def _apara(im, fundo, margem=70):
    """Tira o vazio dos lados: cada um ocupa a largura que a ferramenta pede."""
    a = np.abs(np.asarray(im, int) - fundo).max(2)
    x = np.where((a[8:-8] > 24).sum(0) > 1)[0]
    return im.crop((max(x[0] - margem, 0), 0, min(x[-1] + margem, im.width), im.height))


def folha(slugs, saida):
    L = {"frente": [], "cima": []}
    for s in slugs:
        t = pathlib.Path(tempfile.gettempdir()) / "camponeses" / s
        t.mkdir(parents=True, exist_ok=True)
        fs = _do_glb(s, t) if "idle-loop" in _acoes(RAIZ / s / f"{s}.glb") else _da_pasta(s, t)
        for v, (f, larg) in zip(L, fs):
            im = Image.open(f).convert("RGB")
            k = PX_M * larg / im.width * max(1., im.height / im.width) / (im.height / im.width)
            L[v].append(im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS))
    fundo = L["frente"][0].getpixel((3, 3))
    linhas = []
    for v in L:                                              # corta o vazio de cima e de baixo e alinha pelo meio da foto
        h = round(PX_M * (2.0 if v == "frente" else 1.90))
        L[v] = [_apara(i, fundo) for i in L[v]]
        T = Image.new("RGB", (sum(i.width for i in L[v]), h), fundo)
        x = 0
        for im in L[v]:
            T.paste(im, (x, (h - im.height) // 2))
            x += im.width
        linhas.append(T)
    k = 64 / (CIMA * PX_M)                                   # a tira do jogo
    p = linhas[1].convert("L")
    p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
    tira = Image.new("RGB", (linhas[0].width, p.height * 4 + 20), "#15171D")
    tira.paste(p.convert("RGB"), (20, p.height * 2))
    g = p.resize((p.width * 4, p.height * 4), Image.NEAREST).convert("RGB")
    tira.paste(g, (min(p.width + 60, tira.width - g.width), 10))
    ImageDraw.Draw(tira).text((20, 12), "64 px, tamanho real e 4x", fill="#C8CCD8")
    ims = linhas + [tira]
    T = Image.new("RGB", (max(i.width for i in ims), sum(i.height for i in ims)), "#15171D")
    y = 0
    for i in ims:
        T.paste(i, (0, y))
        y += i.height
    T.save(saida)


if __name__ == "__main__":
    a = sys.argv[1:]
    sd = a.pop() if a and a[-1].endswith(".png") else AQUI.parent / "grupo.png"
    folha(a or ["estevao-gil", "constanca-gil", "maria-afonso", "domingos-vasques", "martim-peres", "pero-anes", "catarina-esteves", "guiomar-nunes", "afonso-pires", "sancha-rodrigues"], sd)
