"""Remendos num .glb pronto, sem abrir o Blender: trocar uma imagem ou mexer no material. Serve às duas versões da segunda família."""
from __future__ import annotations

import io
import json
import pathlib
import struct

import numpy as np
from PIL import Image


def abrir(caminho):
    b = pathlib.Path(caminho).read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def imagem(j, dados, i):
    v = j["bufferViews"][j["images"][i]["bufferView"]]
    o = v.get("byteOffset", 0)
    return Image.open(io.BytesIO(dados[o:o + v["byteLength"]]))


def gravar(caminho, j, dados, trocas=None):
    """`trocas`: {índice da imagem: bytes}. O resto dos blocos vai igual."""
    troca = {j["images"][i]["bufferView"]: b for i, b in (trocas or {}).items()}
    buf = bytearray()
    for k, v in enumerate(j["bufferViews"]):
        o = v.get("byteOffset", 0)
        b = troca.get(k, dados[o:o + v["byteLength"]])
        while len(buf) % 4:
            buf.append(0)
        v["byteOffset"], v["byteLength"] = len(buf), len(b)
        buf += b
    while len(buf) % 4:
        buf.append(0)
    j["buffers"] = [{"byteLength": len(buf)}]
    t = json.dumps(j, separators=(",", ":")).encode()
    t += b" " * (-len(t) % 4)
    pathlib.Path(caminho).write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(buf)) + struct.pack("<I4s", len(t), b"JSON") + t +
                                      struct.pack("<I4s", len(buf), b"BIN\0") + bytes(buf))


def lin(s):
    s = np.asarray(s, np.float32)
    return np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)


def srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)


def cor_de_luz(hexa, forca):
    return dict(emissiveFactor=[round(float(lin(int(hexa[i:i + 2], 16) / 255)), 5) for i in (1, 3, 5)], forca=forca)


def acender(caminho, hexa, forca, cinza=False):
    """A cor e a força da luz no material; com `cinza`, a imagem de luz passa antes a tons de cinza, branca no miolo.
    Assim o jogo troca só a cor e a força: no nível 6 a mesma imagem serve ao violeta."""
    j, dados = abrir(caminho)
    m, c = j["materials"][0], cor_de_luz(hexa, forca)
    i = j["textures"][m["emissiveTexture"]["index"]]["source"]
    trocas = {}
    if cinza:
        a = lin(np.asarray(imagem(j, dados, i).convert("RGB"), np.float32) / 255) @ np.array([.2126, .7152, .0722], np.float32)
        a = np.interp(a, [0, .20, .766, .93], [0, .07, .36, 1])              # com força 3, a cor cheia fica em 1/3 e só o miolo passa dela
        s = io.BytesIO()
        Image.fromarray((srgb(a) * 255 + .5).astype(np.uint8)).save(s, "JPEG", quality=90)
        trocas[i] = s.getvalue()
    m["emissiveFactor"] = c["emissiveFactor"]
    m.setdefault("extensions", {})["KHR_materials_emissive_strength"] = {"emissiveStrength": forca}
    j["extensionsUsed"] = sorted(set(j.get("extensionsUsed", [])) | {"KHR_materials_emissive_strength"})
    gravar(caminho, j, dados, trocas)


def descolorir(caminho, cor, forca):
    """Na leve a luz foi assada já com a cor: volta a cinza e a cor passa para o material."""
    j, dados = abrir(caminho)
    m = j["materials"][0]
    i = j["textures"][m["emissiveTexture"]["index"]]["source"]
    veio = m.get("extensions", {}).get("KHR_materials_emissive_strength", {}).get("emissiveStrength", 1.0)
    k = int(np.argmax(cor))
    a = lin(np.asarray(imagem(j, dados, i).convert("RGB"), np.float32)[..., k] / 255) * veio / (cor[k] * forca)
    s = io.BytesIO()
    Image.fromarray((srgb(a) * 255 + .5).astype(np.uint8)).save(s, "JPEG", quality=88)
    m["emissiveFactor"] = list(cor)
    m.setdefault("extensions", {})["KHR_materials_emissive_strength"] = {"emissiveStrength": forca}
    j["extensionsUsed"] = sorted(set(j.get("extensionsUsed", [])) | {"KHR_materials_emissive_strength"})
    gravar(caminho, j, dados, {i: s.getvalue()})


def piso_da_sombra(caminho, piso):
    """Levanta o fundo da imagem de oclusão: na leve, a face que tapa a prega funda lia o preto do fundo dela."""
    j, dados = abrir(caminho)
    i = j["textures"][j["materials"][0]["occlusionTexture"]["index"]]["source"]
    a = np.asarray(imagem(j, dados, i).convert("RGB")).copy()
    a[..., 0] = np.maximum(a[..., 0], int(piso * 255))
    s = io.BytesIO()
    Image.fromarray(a).save(s, "JPEG", quality=82, subsampling=0)
    gravar(caminho, j, dados, {i: s.getvalue()})
