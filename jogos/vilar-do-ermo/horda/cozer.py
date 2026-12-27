"""
Passa a pintura, os pesos e a luz do modelo aprovado para a malha reduzida, que tem costura nova.

Uso: python3 jogos/vilar-do-ermo/horda/cozer.py        (chamado por trazer.py, entre as duas idas de assar.gd)

Para cada ponto da imagem nova acha o ponto mais perto da pele original, virado para o mesmo lado, e copia a cor já
vezes a sombra das dobras. Nenhum traço é inventado: tudo vem do modelo leve aprovado.
"""

import io
import json
import pathlib
import struct
import sys

import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

PROJETO = pathlib.Path(__file__).resolve().parent / "projeto"
BRUTO = PROJETO / "assado/bruto"
LADO = 512
TIPO = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def ler_glb(arq, qual):
    b = arq.read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    j, bin_ = json.loads(b[20:20 + n]), b[28 + n:]

    def ac(i):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        t, k = TIPO[a["componentType"]], N[a["type"]]
        de = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        passo = v.get("byteStride", 0)
        if passo and passo != k * np.dtype(t).itemsize:
            return np.lib.stride_tricks.as_strided(np.frombuffer(bin_, t, offset=de), (a["count"], k), (passo, np.dtype(t).itemsize)).copy()
        return np.frombuffer(bin_, t, a["count"] * k, de).reshape(-1, k)

    malha = next(m for m in j["meshes"] if not qual or m["name"] == qual)["primitives"][0]
    at = malha["attributes"]
    mat = j["materials"][malha["material"]]

    def img(ref):
        im = j["images"][j["textures"][ref["index"]]["source"]]
        v = j["bufferViews"][im["bufferView"]]
        return np.asarray(Image.open(io.BytesIO(bin_[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])).convert("RGB"), np.float32) / 255

    cor = img(mat["pbrMetallicRoughness"]["baseColorTexture"])
    ao = mat.get("occlusionTexture") or mat["pbrMetallicRoughness"].get("metallicRoughnessTexture")
    w = ac(at["WEIGHTS_0"]).astype(np.float32)
    if ac(at["WEIGHTS_0"]).dtype != np.float32:
        w /= np.iinfo(ac(at["WEIGHTS_0"]).dtype).max
    uv = ac(at["TEXCOORD_0"])
    if uv.dtype != np.float32:  # algumas malhas guardam a costura em inteiros
        uv = uv.astype(np.float32) / np.iinfo(uv.dtype).max
    return dict(p=ac(at["POSITION"]), n=ac(at["NORMAL"]), uv=uv, o=ac(at["JOINTS_0"]).astype(int), w=w,
                i=ac(malha["indices"]).reshape(-1, 3).astype(int), cor=cor, ao=img(ao)[..., 0] if mat.get("occlusionTexture") else None)


def pegar(im, uv):
    h, w = im.shape[:2]
    x, y = (uv[:, 0] % 1) * w - .5, (uv[:, 1] % 1) * h - .5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - x0, y - y0
    if im.ndim == 3:
        fx, fy = fx[:, None], fy[:, None]
    g = lambda a, b: im[b % h, a % w]
    return (g(x0, y0) * (1 - fx) + g(x0 + 1, y0) * fx) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx) + g(x0 + 1, y0 + 1) * fx) * fy


def amostrar(m, quantos=500_000):
    """Pontos espalhados pela pele original, com cor e lado."""
    r = np.random.default_rng(7)
    t = m["p"][m["i"]]
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
    q = r.choice(len(t), quantos, p=area / area.sum())
    a, b = r.random(quantos), r.random(quantos)
    a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
    peso = np.stack([1 - a - b, a, b], 1)[..., None]
    p, n, uv = [(m[k][m["i"][q]] * peso).sum(1) for k in ("p", "n", "uv")]
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    c = pegar(m["cor"], uv)
    if m["ao"] is not None:
        c = c * (0.2 + 0.8 * pegar(m["ao"], uv))[:, None]
    return p, n, c


def cozer(quem, alvo, m, arv, sn, sc):
    f = json.loads((BRUTO / f"{quem}_{alvo}.json").read_text())
    p, uv, ind = np.array(f["p"], np.float64).reshape(-1, 3), np.array(f["uv"]).reshape(-1, 2), np.array(f["i"]).reshape(-1, 3)
    # a Godot gira os triângulos no sentido do relógio
    face = np.cross(p[ind[:, 2]] - p[ind[:, 0]], p[ind[:, 1]] - p[ind[:, 0]])
    area = np.linalg.norm(face, axis=1, keepdims=True)
    face = face / (area + 1e-12)
    # luz macia: a do original no mesmo ponto, entre as que olham para o lado desta face
    va, vb = cKDTree(m["p"]), {}
    perto = va.query_ball_point(p, 2e-4)
    lado = np.zeros_like(p)
    for k in range(3):
        np.add.at(lado, ind[:, k], face * area)
    lado /= np.linalg.norm(lado, axis=1, keepdims=True) + 1e-9
    n, o, w = lado.copy(), np.zeros((len(p), 4), int), np.zeros((len(p), 4))
    for v, cand in enumerate(perto):
        if not cand:
            cand = [va.query(p[v])[1]]
        nn = m["n"][cand]
        bons = nn[(nn @ lado[v]) > 0.3]
        if len(bons):
            s = bons.sum(0)
            n[v] = s / (np.linalg.norm(s) + 1e-9)
        melhor = cand[int(np.argmax(nn @ lado[v]))]
        o[v], w[v] = m["o"][melhor], m["w"][melhor]
    # pinta
    im, cheio = np.zeros((LADO, LADO, 3), np.float32), np.zeros((LADO, LADO), bool)
    pts, nrm, onde = [], [], []
    for t, tri in enumerate(ind):
        c = uv[tri] * LADO
        x0, y0 = np.maximum(np.floor(c.min(0) - 1).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(c.max(0) + 1).astype(int), LADO)
        if x1 <= x0 or y1 <= y0:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        d = (c[1, 0] - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[2, 0] - c[0, 0]) * (c[1, 1] - c[0, 1])
        if abs(d) < 1e-9:
            continue
        b = ((gx - c[0, 0]) * (c[2, 1] - c[0, 1]) - (c[2, 0] - c[0, 0]) * (gy - c[0, 1])) / d
        g = ((c[1, 0] - c[0, 0]) * (gy - c[0, 1]) - (gx - c[0, 0]) * (c[1, 1] - c[0, 1])) / d
        a = 1 - b - g
        den = np.minimum(np.minimum(a, b), g) > -0.02
        if den.any():
            k = np.stack([a[den], b[den], g[den]], 1)
            pts.append(k @ p[tri]); nrm.append(np.repeat(face[t][None], len(k), 0))
            onde.append(np.stack([gy[den].astype(int), gx[den].astype(int)], 1))
    pts, nrm, onde = np.concatenate(pts), np.concatenate(nrm), np.concatenate(onde)
    _, viz = arv.query(pts, k=24)
    ok = np.einsum("ijk,ik->ij", sn[viz], nrm) > 0.25
    ok[~ok.any(1), 0] = True
    # média dos 3 primeiros que servem, para não chuviscar
    ordem = np.cumsum(ok, 1)
    usa = ok & (ordem <= 3)
    im[onde[:, 0], onde[:, 1]] = (sc[viz] * usa[..., None]).sum(1) / usa.sum(1)[:, None]
    cheio[onde[:, 0], onde[:, 1]] = True
    from scipy.ndimage import distance_transform_edt
    idx = distance_transform_edt(~cheio, return_distances=False, return_indices=True)
    im = im[idx[0], idx[1]]
    Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)).save(BRUTO / f"{quem}_{alvo}.png")
    (BRUTO / f"{quem}_{alvo}_pronta.json").write_text(json.dumps(dict(
        p=p.ravel().tolist(), n=n.ravel().round(4).tolist(), uv=uv.ravel().tolist(), i=ind.ravel().tolist(), o=o.ravel().tolist(), w=w.ravel().round(5).tolist())))


def ossos_da_pele(arq):
    b = arq.read_bytes()
    j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])
    return [j["nodes"][k]["name"] for k in j["skins"][0]["joints"]]


def a_mao():
    """As malhas de horda feitas no Estúdio de Personagens ficam no lugar das reduzidas a 1.500, sem tocar na malha:
    só se troca o sentido dos triângulos (a Godot gira ao contrário) e se junta a sombra das dobras à cor."""
    for arq in sorted(BRUTO.glob("*_horda.glb")):
        quem = arq.stem[:-6]
        m = ler_glb(arq, "")
        leve = ossos_da_pele(PROJETO / f"elenco/{quem}/{quem}_leve.glb")
        troca = np.array([leve.index(n) for n in ossos_da_pele(arq)])
        cor = m["cor"]
        if m["ao"] is not None:
            cor = cor * (0.2 + 0.8 * m["ao"][..., None])
        Image.fromarray((np.clip(cor, 0, 1) * 255 + .5).astype(np.uint8)).resize((LADO, LADO)).save(BRUTO / f"{quem}_1500.png")
        (BRUTO / f"{quem}_1500_pronta.json").write_text(json.dumps(dict(
            p=m["p"].ravel().tolist(), n=m["n"].ravel().tolist(), uv=m["uv"].ravel().tolist(), i=m["i"][:, [0, 2, 1]].ravel().tolist(),
            o=troca[m["o"]].ravel().tolist(), w=m["w"].ravel().tolist(), duas_faces=True)))
        print("à mão", quem, len(m["i"]), "triângulos", len(m["p"]), "vértices", (m["w"] > 0).sum(1).max(), "ossos por vértice", cor.shape, "com dobras" if m["ao"] is not None else "sem dobras")


def main():
    if "--a-mao" in sys.argv:
        return a_mao()
    pronta = {}
    for arq in sorted(BRUTO.glob("*.json")):
        if arq.stem.endswith("_pronta"):
            continue
        quem, alvo = arq.stem.rsplit("_", 1)
        if quem not in pronta:
            pronta.clear()
            if quem.startswith("lacaio-do-ermo-"):
                glb, qual = PROJETO / "elenco/lacaio-do-ermo/lacaio-do-ermo_variantes_leve.glb", quem.rsplit("-", 1)[1]
            else:
                glb, qual = PROJETO / f"elenco/{quem}/{quem}_leve.glb", ""
            m = ler_glb(glb, qual)
            sp, sn, sc = amostrar(m)
            pronta[quem] = (m, cKDTree(sp), sn, sc)
        cozer(quem, alvo, *pronta[quem])
        print("cozido", quem, alvo, flush=True)
    a_mao()


if __name__ == "__main__":
    sys.exit(main())
