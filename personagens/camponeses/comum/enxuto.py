"""Emagrece o .glb leve: tira das rotações dos dedos os quadros que a interpolação entre os vizinhos refaz com erro até tantos
graus, e do binário o que deixou de ter uso. O primeiro e o último quadro ficam; os outros ossos, a malha e as imagens não mudam."""
import json
import re
import struct

import numpy as np

TAM = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
LARG = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
DEDO = re.compile(r"Hand(Thumb|Index|Middle|Ring|Pinky)")


def guardar(t, q, graus):
    """Índices dos quadros que ficam (divide no pior quadro até caber no erro)."""
    fica, pilha = {0, len(t) - 1}, [(0, len(t) - 1)]
    while pilha:
        i, j = pilha.pop()
        if j - i < 2:
            continue
        u = ((t[i + 1:j] - t[i]) / (t[j] - t[i]))[:, None]
        r = q[i] * (1 - u) + (q[j] if q[i] @ q[j] >= 0 else -q[j]) * u
        r /= np.linalg.norm(r, axis=1, keepdims=True)
        e = np.degrees(2 * np.arccos(np.clip(np.abs((r * q[i + 1:j]).sum(1)), 0, 1)))
        if e.max() > graus:
            k = i + 1 + int(e.argmax())
            fica.add(k)
            pilha += [(i, k), (k, j)]
    return sorted(fica)


def rarear_dedos(glb, graus):
    d = glb.read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    g, b = json.loads(d[20:20 + n]), d[28 + n:]
    ACC, VIS = g["accessors"], g["bufferViews"]

    def bruto(a):
        v = VIS[a["bufferView"]]
        assert "byteStride" not in v and "sparse" not in a, "acessor intercalado ou esparso"
        i = v.get("byteOffset", 0) + a.get("byteOffset", 0)
        return b[i:i + a["count"] * TAM[a["type"]] * LARG[a["componentType"]]]

    novos, tempos, antes, depois = {}, {}, 0, 0                                          # índice novo -> bytes
    for an in g["animations"]:
        for c in an["channels"]:
            sm = an["samplers"][c["sampler"]]
            if c["target"]["path"] != "rotation" or not DEDO.search(g["nodes"][c["target"]["node"]]["name"]) or sm.get("interpolation", "LINEAR") != "LINEAR":
                continue
            t, q = (np.frombuffer(bruto(ACC[sm[k]]), "<f4") for k in ("input", "output"))
            q = q.reshape(-1, 4)
            k = guardar(t.astype(float), q.astype(float), graus)
            antes, depois = antes + len(t), depois + len(k)
            tk = t[k].tobytes()
            if tk not in tempos:
                tempos[tk] = len(ACC)
                novos[len(ACC)] = tk
                ACC.append({"componentType": 5126, "count": len(k), "type": "SCALAR", "min": [float(t[k[0]])], "max": [float(t[k[-1]])]})
            novos[len(ACC)] = q[k].tobytes()
            ACC.append({"componentType": 5126, "count": len(k), "type": "VEC4"})
            sm["input"], sm["output"] = tempos[tk], len(ACC) - 1

    bin_, vis, acc, mapa = bytearray(), [], [], {}

    def grava(x, alvo=None):
        bin_.extend(b"\0" * (-len(bin_) % 4))
        vis.append({"buffer": 0, "byteLength": len(x), "byteOffset": len(bin_)} | ({"target": alvo} if alvo else {}))
        bin_.extend(x)
        return len(vis) - 1

    def leva(i):
        if i not in mapa:
            a = dict(ACC[i])
            x, alvo = (novos[i], None) if i in novos else (bruto(a), VIS[a["bufferView"]].get("target"))
            a.pop("byteOffset", None)
            a["bufferView"] = grava(x, alvo)
            acc.append(a)
            mapa[i] = len(acc) - 1
        return mapa[i]

    corrido, iguais = bytearray(), {}                                                    # as amostras das ações vão todas num bloco só, sem repetir as iguais

    def amostra(i):
        a = {k: v for k, v in ACC[i].items() if k not in ("byteOffset", "bufferView")}
        x = novos[i] if i in novos else bruto(ACC[i])
        k = (a["type"], a["componentType"], x)
        if k not in iguais:
            acc.append(a | {"byteOffset": len(corrido)})
            corrido.extend(x)
            iguais[k] = len(acc) - 1
        return iguais[k]

    for me in g["meshes"]:
        for p in me["primitives"]:
            assert "targets" not in p
            p["attributes"] = {k: leva(i) for k, i in p["attributes"].items()}
            if "indices" in p:
                p["indices"] = leva(p["indices"])
    for sk in g.get("skins", []):
        if "inverseBindMatrices" in sk:
            sk["inverseBindMatrices"] = leva(sk["inverseBindMatrices"])
    for im in g.get("images", []):
        v = VIS[im["bufferView"]]
        im["bufferView"] = grava(b[v.get("byteOffset", 0):][:v["byteLength"]])
    for an in g["animations"]:
        for sm in an["samplers"]:
            sm["input"], sm["output"] = amostra(sm["input"]), amostra(sm["output"])
    v = grava(bytes(corrido))
    for x in iguais.values():
        acc[x]["bufferView"] = v
    bin_.extend(b"\0" * (-len(bin_) % 4))
    g["accessors"], g["bufferViews"], g["buffers"] = acc, vis, [{"byteLength": len(bin_)}]
    j = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode()
    j += b" " * (-len(j) % 4)
    glb.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(bin_)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(bin_), b"BIN\0") + bytes(bin_))
    print(f"  dedos: {depois} de {antes} chaves")
