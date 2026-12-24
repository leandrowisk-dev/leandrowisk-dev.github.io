"""Flecha solta do jogo com a pintura final: tira do .glb pronto do personagem a flecha que ela tem na mão (mesma malha) e recorta do atlas só os pedaços dela, texel por texel.

    python3 personagens/sancha-rodrigues/flecha_solta.py [DESTINO]        # grava flecha.glb e flecha_leve.glb (padrão: props/)

A avulsa que já está em props/ dá o eixo e diz que triângulos são dela. Origem no entalhe da corda, +Y (glTF) para a ponta, como antes: no disparo ela nasce em cima da que some da mão. Rode depois de pintar ou exportar o personagem.
Só precisa de numpy e Pillow."""
import io
import itertools
import json
import pathlib
import struct
import sys

import numpy as np
from PIL import Image

AQUI = pathlib.Path(__file__).resolve().parent
FOLHA = {"": (128, 1024), "_leve": (64, 256)}                                    # px; os texels não mudam de tamanho
FOLGA = 3                                                                        # px do atlas em volta de cada pedaço
TIPOS = {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
LADOS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def ler(arq):
    d = arq.read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    return json.loads(d[20:20 + n]), d[28 + n:]


def dados(g, b, i):
    a = g["accessors"][i]
    v = g["bufferViews"][a["bufferView"]]
    k = LADOS[a["type"]]
    return np.frombuffer(b, TIPOS[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)


def imagem(g, b, tex):
    v = g["bufferViews"][g["images"][g["textures"][tex]["source"]]["bufferView"]]
    return Image.open(io.BytesIO(b[v.get("byteOffset", 0):][:v["byteLength"]])).convert("RGB")


def da_mao(g, b):
    """Triângulos da flecha no referencial do osso `sec_arma`: posição, normal, UV, índices."""
    p, s = g["meshes"][0]["primitives"][0], g["skins"][0]
    at, k = p["attributes"], [g["nodes"][j]["name"] for j in s["joints"]].index("sec_arma")
    J, W = dados(g, b, at["JOINTS_0"]), dados(g, b, at["WEIGHTS_0"]).astype(float)
    dela = (J[np.arange(len(J)), W.argmax(1)] == k)
    F = dados(g, b, p["indices"]).reshape(-1, 3)
    F = F[dela[F].all(1)]
    ids, F = np.unique(F, return_inverse=True)
    M = dados(g, b, s["inverseBindMatrices"])[k].reshape(4, 4).T
    V, N = dados(g, b, at["POSITION"])[ids], dados(g, b, at["NORMAL"])[ids]
    return V @ M[:3, :3].T + M[:3, 3], N @ M[:3, :3].T, dados(g, b, at["TEXCOORD_0"])[ids].astype(float), F.reshape(-1, 3)


def como_antes(V, velha):
    """Dos 24 giros de um cubo, o que põe a flecha como na avulsa que já está em props/ (a diferença média, em m, vem primeiro)."""
    m = []
    for e in itertools.permutations(range(3)):
        for s in itertools.product((1, -1), repeat=3):
            R = np.zeros((3, 3))
            R[range(3), e] = s
            if np.linalg.det(R) > 0:
                X = V @ R.T
                m.append((np.linalg.norm(velha[:, None] - X[None], axis=2).min(1).mean(), len(m), R))
    return min(m, key=lambda x: x[:2])


def ilhas(U, F):
    """Grupo de UV de cada vértice."""
    par = list(range(len(U)))

    def raiz(x):
        while par[x] != x:
            x = par[x]
        return x
    vis = {}
    for i, u in enumerate(map(tuple, np.round(U, 6))):
        par[raiz(i)] = raiz(vis.setdefault(u, i))
    for a, x, y in F:
        par[raiz(x)] = raiz(a)
        par[raiz(y)] = raiz(a)
    return np.array([raiz(i) for i in range(len(U))])


def arruma(U, g, lado, folha):
    """Deslocamento inteiro (px) de cada ilha do atlas para a folha: a haste na coluna da esquerda, o resto em prateleiras ao lado."""
    cx = {}
    for i in np.unique(g):
        u = U[g == i] * lado
        a, z = np.floor(u.min(0)).astype(int) - FOLGA, np.ceil(u.max(0)).astype(int) + FOLGA
        cx[i] = (a, z - a)
    ordem = sorted(cx, key=lambda i: -cx[i][1][1])
    pos = {ordem[0]: (0, 0)}
    x0 = x = int(cx[ordem[0]][1][0])
    y = alto = 0
    for i in ordem[1:]:
        w, h = cx[i][1]
        if x + w > folha[0]:
            x, y, alto = x0, y + alto, 0
        pos[i] = (x, y)
        x, alto = x + int(w), max(alto, int(h))
    assert y + alto <= folha[1] and cx[ordem[0]][1][1] <= folha[1], "a folha é pequena"
    return cx, pos


def gravar(arq, V, N, U, F, folhas):
    b, bv, ac = b"", [], []

    def poe(x, alvo=None):
        nonlocal b
        b += b"\0" * (-len(b) % 4)
        bv.append(dict(buffer=0, byteOffset=len(b), byteLength=len(x)) | ({"target": alvo} if alvo else {}))
        b += x
        return len(bv) - 1
    for x, t in ((V, "VEC3"), (N, "VEC3"), (U, "VEC2")):
        x = x.astype("<f4")
        ac.append(dict(bufferView=poe(x.tobytes(), 34962), componentType=5126, count=len(x), type=t) | (dict(min=x.min(0).tolist(), max=x.max(0).tolist()) if t == "VEC3" else {}))
    ac.append(dict(bufferView=poe(F.astype("<u2").tobytes(), 34963), componentType=5123, count=F.size, type="SCALAR"))
    im = []
    for n, f in folhas:
        o = io.BytesIO()
        f.save(o, "PNG", optimize=True)
        im.append(dict(name=f"flecha_{n}", mimeType="image/png", bufferView=poe(o.getvalue())))
    b += b"\0" * (-len(b) % 4)
    g = dict(asset=dict(version="2.0", generator="Estudio de Personagens, flecha_solta.py"), scene=0, scenes=[dict(name="Scene", nodes=[0])], nodes=[dict(mesh=0, name="flecha")],
             meshes=[dict(name="flecha", primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2), indices=3, material=0)])],
             materials=[dict(name="flecha", doubleSided=True, normalTexture=dict(index=0), occlusionTexture=dict(index=1), pbrMetallicRoughness=dict(baseColorTexture=dict(index=2), metallicRoughnessTexture=dict(index=1)))],
             textures=[dict(sampler=0, source=i) for i in range(3)], images=im, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], accessors=ac, bufferViews=bv, buffers=[dict(byteLength=len(b))])
    j = json.dumps(g, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    arq.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(b), b"BIN\0") + b)


def fazer(suf, destino):
    g, b = ler(AQUI / f"sancha-rodrigues{suf}.glb")
    V, N, U, F = da_mao(g, b)
    h, c = ler(AQUI / f"props/flecha{suf}.glb")
    velha = np.concatenate([dados(h, c, p["attributes"]["POSITION"]) for p in h["meshes"][0]["primitives"]])
    _, _, R = como_antes(V, velha)
    V, N = V @ R.T, N @ R.T
    perto = np.concatenate([np.linalg.norm(velha[None] - x[:, None], axis=2).min(1) for x in np.array_split(V, 8)]) < 2e-4
    F = F[perto[F].all(1)]                                                       # fora fica o forro do personagem, que também anda com o osso
    ids, F = np.unique(F, return_inverse=True)
    V, N, U, F = V[ids], N[ids], U[ids], F.reshape(-1, 3)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    mt = g["materials"][0]
    ts = [("normal", mt["normalTexture"]["index"]), ("orm", mt["occlusionTexture"]["index"]), ("cor", mt["pbrMetallicRoughness"]["baseColorTexture"]["index"])]
    im = [(n, imagem(g, b, t)) for n, t in ts]
    lado, folha = np.array(im[0][1].size), FOLHA[suf]
    ilha = ilhas(U, F)
    cx, pos = arruma(U, ilha, lado, folha)
    U2, fs = U.copy(), []
    for i, (a, _) in cx.items():
        U2[ilha == i] = (U[ilha == i] * lado - a + pos[i]) / folha
    for n, x in im:
        assert tuple(x.size) == tuple(lado)
        f = Image.new("RGB", folha, (128, 128, 255) if n == "normal" else tuple(int(v) for v in np.median([x.getpixel(tuple(int(q) for q in u * lado)) for u in U], axis=0)))
        for i, (a, t) in cx.items():
            f.paste(x.crop((*a, *(a + t))), pos[i])
        fs.append((n, f))
    arq = destino / f"flecha{suf}.glb"
    gravar(arq, V, N, U2, F, fs)
    print(f"{arq.name}: {len(F)} triângulos, {len(cx)} pedaços do atlas, {arq.stat().st_size / 1024:.0f} KB; do entalhe à ponta {V[:, 1].max() * 1000:.0f} mm")


if __name__ == "__main__":
    d = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "props"
    for s in ("", "_leve"):
        fazer(s, d)
