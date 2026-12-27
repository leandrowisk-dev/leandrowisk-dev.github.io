"""
Passa a pintura, os pesos e a luz do modelo aprovado para a malha de multidão. Chamado por `../multidao.py`.

- `cozer`: malha reduzida, de costura nova. Para cada ponto da imagem nova acha o ponto mais perto da pele original, virado para
  o mesmo lado, e copia a cor já vezes a sombra das dobras.
- `a_mao`: malha feita à mão no Estúdio de Personagens (`<slug>_horda.glb`). Entra como veio.
Nenhum traço é inventado: tudo vem do modelo aprovado.

A transparência da imagem diz o que é roupa (1) e o que não é (0: pele, cabelo, chapéu, calçado, ferramenta): a tinta de cada tipo
de gente só pega na roupa. Sai dos ossos que mandam em cada ponto e, em braço e perna, da cor da pele das mãos.
"""

import io
import json
import struct

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
from scipy.spatial import cKDTree

LADO = 512
# Osso que nunca veste roupa. Dos `sec_` (panos e objetos soltos), só estes são roupa.
SEM_ROUPA = ("Head", "Neck", "Hand", "Foot", "ToeBase", "sec_")
SEC_DE_ROUPA = ("saia", "tunica", "avental", "capa", "manto", "xaile", "manga")
# Metal reflete o que está em volta, e na luz do jogo isso é escuro: a multidão não tem reflexo, por isso já vai escurecido.
METAL = 0.8
TIPO = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def ler_glb(b):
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

    malha = j["meshes"][0]["primitives"][0]
    at = malha["attributes"]
    mat = j["materials"][malha["material"]]

    def img(ref):
        im = j["images"][j["textures"][ref["index"]]["source"]]
        v = j["bufferViews"][im["bufferView"]]
        return np.asarray(Image.open(io.BytesIO(bin_[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])).convert("RGB"), np.float32) / 255

    cor = img(mat["pbrMetallicRoughness"]["baseColorTexture"])
    pbr = mat["pbrMetallicRoughness"]
    metal = pbr.get("metallicFactor", 1.0) * img(pbr["metallicRoughnessTexture"])[..., 2] if "metallicRoughnessTexture" in pbr else None
    w = ac(at["WEIGHTS_0"]).astype(np.float32)
    if ac(at["WEIGHTS_0"]).dtype != np.float32:
        w /= np.iinfo(ac(at["WEIGHTS_0"]).dtype).max
    uv = ac(at["TEXCOORD_0"])
    if uv.dtype != np.float32:  # algumas malhas guardam a costura em inteiros
        uv = uv.astype(np.float32) / np.iinfo(uv.dtype).max
    return dict(p=ac(at["POSITION"]), n=ac(at["NORMAL"]), uv=uv, o=ac(at["JOINTS_0"]).astype(int), w=w,
                i=ac(malha["indices"]).reshape(-1, 3).astype(int), cor=cor, metal=metal,
                ao=img(mat["occlusionTexture"])[..., 0] if "occlusionTexture" in mat else None, nomes=[j["nodes"][k]["name"] for k in j["skins"][0]["joints"]])


def pintura(m, uv):
    """A cor final: a do modelo, com a sombra das dobras e o metal escurecido."""
    c = pegar(m["cor"], uv)
    if m["ao"] is not None:
        c = c * (0.2 + 0.8 * pegar(m["ao"], uv))[:, None]
    if m["metal"] is not None:
        c = c * (1 - m.get("escurece", METAL) * pegar(m["metal"], uv))[:, None]
    return c


def roupa(m, tri, peso, uv):
    """1 onde é roupa. `tri` e `peso` dizem onde cada ponto está na malha."""
    nu = np.array([any(x in n for x in SEM_ROUPA) and not ("sec_" in n and any(x in n for x in SEC_DE_ROUPA)) for n in m["nomes"]])
    mao = np.array(["Hand" in n for n in m["nomes"]])
    canto = (nu[m["o"]] * m["w"]).sum(1)
    das_maos = pegar(m["cor"], m["uv"][(mao[m["o"]] * m["w"]).sum(1) > 0.9])
    c = pegar(m["cor"], uv) + 1e-3
    veste = (canto[m["i"][tri]] * peso).sum(1) < 0.5
    if len(das_maos):
        pele = np.median(das_maos, 0)
        parecida = (np.abs(c[:, 0] / c[:, 1] - pele[0] / pele[1]) < 0.13) & (np.abs(c[:, 1] / c[:, 2] - pele[1] / pele[2]) < 0.13)
        parecida &= np.abs(c.sum(1) / pele.sum() - 1) < 0.3
        veste &= ~parecida
    return veste.astype(np.float32)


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
    """Pontos espalhados pela pele original, com cor, lado e triângulo."""
    r = np.random.default_rng(7)
    t = m["p"][m["i"]]
    area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
    q = r.choice(len(t), quantos, p=area / area.sum())
    a, b = r.random(quantos), r.random(quantos)
    a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
    peso = np.stack([1 - a - b, a, b], 1)[..., None]
    p, n, uv = [(m[k][m["i"][q]] * peso).sum(1) for k in ("p", "n", "uv")]
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    return p, n, np.concatenate([pintura(m, uv), roupa(m, q, peso[..., 0], uv)[:, None]], 1), q


def a_vista(p, n, vistas=96, malha_m=0.004, folga_m=0.0035):
    """De quantos lados se vê cada ponto espalhado pela pele. Zero = está debaixo de outra camada de roupa ou de um elmo."""
    k = np.arange(vistas) + 0.5
    alto, volta = np.arccos(1 - 2 * k / vistas), np.pi * (1 + 5 ** 0.5) * k
    conta = np.zeros(len(p), int)
    for d in np.stack([np.cos(volta) * np.sin(alto), np.cos(alto), np.sin(volta) * np.sin(alto)], 1):
        a = np.cross(d, [0.0, 1.0, 0.0] if abs(d[1]) < 0.9 else [1.0, 0.0, 0.0])
        a /= np.linalg.norm(a)
        x, y = p @ a, p @ np.cross(d, a)
        x, y = ((x - x.min()) / malha_m).astype(int), ((y - y.min()) / malha_m).astype(int)
        casa, fundo = x * (y.max() + 1) + y, p @ d
        frente = np.full(casa.max() + 1, -np.inf)
        np.maximum.at(frente, casa, fundo)
        conta += (fundo > frente[casa] - folga_m) & (n @ d > 0.15)
    return conta


VISTO = 3  # lados de onde tem de se ver, para uma fresta entre pontos não contar


def escondidos(bruto, quem, leve):
    """Os triângulos que ninguém vê ficam de fora antes de reduzir: a camada de baixo furava a de cima. Guarda o centro de cada um."""
    m = ler_glb(leve)
    p, n, _, q = amostrar(m, 1_200_000)
    visto = np.zeros(len(m["i"]), int)
    np.maximum.at(visto, q, a_vista(p, n))
    fora = m["p"][m["i"][visto < VISTO]].mean(1)
    (bruto / f"{quem}_escondidos.json").write_text(json.dumps(fora.ravel().round(6).tolist()))
    return len(fora), len(m["i"])


def espalhar(uv, ind):
    """Cada ponto da imagem que cai num triângulo: [triângulo], [peso dos três cantos], [linha, coluna]."""
    qual, pesos, onde = [], [], []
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
            pesos.append(np.stack([a[den], b[den], g[den]], 1))
            qual.append(np.full(den.sum(), t))
            onde.append(np.stack([gy[den].astype(int), gx[den].astype(int)], 1))
    return np.concatenate(qual), np.concatenate(pesos), np.concatenate(onde)


def guardar(im, cheio, onde):
    """Estende a pintura para fora das costuras e grava."""
    idx = distance_transform_edt(~cheio, return_distances=False, return_indices=True)
    im = im[idx[0], idx[1]]
    im[..., 3] = 0.1 + 0.9 * im[..., 3]  # nunca de todo transparente: a compressão deita fora a cor desses pontos
    Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(onde)


def cozer(bruto, quem, leve, pontos, sem=(), metal=METAL):
    """`leve` = o .glb aprovado. `pontos` = ossos de que o jogo quer saber o lugar."""
    m = {**ler_glb(leve), "escurece": metal}
    sp, sn, sc, _ = amostrar(m, 1_200_000)
    fora = a_vista(sp, sn) >= VISTO  # a cor e a luz vêm só do que se vê
    sp, sn, sc = sp[fora], sn[fora], sc[fora]
    arv = cKDTree(sp)
    f = json.loads((bruto / f"{quem}.json").read_text())
    p, uv, ind = np.array(f["p"], np.float64).reshape(-1, 3), np.array(f["uv"]).reshape(-1, 2), np.array(f["i"]).reshape(-1, 3)
    # a Godot gira os triângulos no sentido do relógio
    face = np.cross(p[ind[:, 2]] - p[ind[:, 0]], p[ind[:, 1]] - p[ind[:, 0]])
    area = np.linalg.norm(face, axis=1, keepdims=True)
    face = face / (area + 1e-12)
    # luz macia: a do original no mesmo ponto, entre as que olham para o lado desta face
    va, vb = cKDTree(m["p"]), {}
    perto = va.query_ball_point(p, 2e-4)
    em_volta = arv.query(p, k=160)[1]
    lado = np.zeros_like(p)
    for k in range(3):
        np.add.at(lado, ind[:, k], face * area)
    lado /= np.linalg.norm(lado, axis=1, keepdims=True) + 1e-9
    n, o, w = lado.copy(), np.zeros((len(p), 4), int), np.zeros((len(p), 4))
    for v, cand in enumerate(perto):
        if not cand:
            cand = [va.query(p[v])[1]]
        nn = m["n"][cand]
        # a luz é a da pele em volta, e não a de um canto só: onde a redução juntou uma dobra, o canto sozinho dava uma face escura
        bons = sn[em_volta[v]][(sn[em_volta[v]] @ lado[v]) > 0.3]
        if len(bons):
            s = bons.sum(0)
            n[v] = s / (np.linalg.norm(s) + 1e-9)
        melhor = cand[int(np.argmax(nn @ lado[v]))]
        o[v], w[v] = m["o"][melhor], m["w"][melhor]
    # pinta
    im, cheio = np.zeros((LADO, LADO, 4), np.float32), np.zeros((LADO, LADO), bool)
    qual, pesos, onde = espalhar(uv, ind)
    pts, nrm = (p[ind[qual]] * pesos[..., None]).sum(1), face[qual]
    _, viz = arv.query(pts, k=24)
    ok = np.einsum("ijk,ik->ij", sn[viz], nrm) > 0.25
    ok[~ok.any(1), 0] = True
    # média dos 3 primeiros que servem, para não chuviscar
    ordem = np.cumsum(ok, 1)
    usa = ok & (ordem <= 3)
    im[onde[:, 0], onde[:, 1]] = (sc[viz] * usa[..., None]).sum(1) / usa.sum(1)[:, None]
    cheio[onde[:, 0], onde[:, 1]] = True
    guardar(im, cheio, bruto / f"{quem}.png")
    (bruto / f"{quem}_pronta.json").write_text(json.dumps(dict(pontos=pontos, sem=list(sem),
        p=p.ravel().tolist(), n=n.ravel().round(4).tolist(), uv=uv.ravel().tolist(), i=ind.ravel().tolist(), o=o.ravel().tolist(), w=w.ravel().round(5).tolist())))


def ossos_da_pele(b):
    j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]])
    return [j["nodes"][k]["name"] for k in j["skins"][0]["joints"]]


def a_mao(bruto, quem, leve, horda, pontos, sem=()):
    """Só troca o sentido dos triângulos (a Godot gira ao contrário), põe os ossos na ordem do leve e junta a sombra das dobras à cor."""
    m = ler_glb(horda)
    do_leve = ossos_da_pele(leve)
    troca = np.array([do_leve.index(n) for n in ossos_da_pele(horda)])
    im, cheio = np.zeros((LADO, LADO, 4), np.float32), np.zeros((LADO, LADO), bool)
    qual, pesos, onde = espalhar(m["uv"] % 1, m["i"])
    uv = (np.stack([onde[:, 1], onde[:, 0]], 1) + .5) / LADO
    im[onde[:, 0], onde[:, 1]] = np.concatenate([pintura(m, uv), roupa(m, qual, pesos, uv)[:, None]], 1)
    cheio[onde[:, 0], onde[:, 1]] = True
    guardar(im, cheio, bruto / f"{quem}.png")
    (bruto / f"{quem}_pronta.json").write_text(json.dumps(dict(pontos=pontos, sem=list(sem), duas_faces=True,
        p=m["p"].ravel().tolist(), n=m["n"].ravel().tolist(), uv=m["uv"].ravel().tolist(), i=m["i"][:, [0, 2, 1]].ravel().tolist(),
        o=troca[m["o"]].ravel().tolist(), w=m["w"].ravel().tolist())))
