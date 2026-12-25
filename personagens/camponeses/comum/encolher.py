"""Encolhe as ações de um .glb já exportado, para a versão leve caber no limite de peso. Não toca em malha, imagens, ossos nem nomes.

    python3 personagens/camponeses/comum/encolher.py entrada.glb saida.glb [ação=mm ...]

- giros em 16 bits normalizados (o glTF 2.0 aceita sem extensão);
- `ação=mm`: nessa ação, cada série guarda um quadro em cada 2, 3... enquanto o erro dela, na pele mais longe do osso, ficar abaixo de `mm`; e saem os canais que em todas
  as ações repetem o descanso do osso. A duração não muda;
- séries iguais guardadas uma vez só, todas num bloco só do arquivo; fora as séries que nenhuma ação usa (sem perda).

    python3 personagens/camponeses/comum/encolher.py prova antes.glb depois.glb     # quanto a pele anda, em mm, em quartos de quadro
"""
import json
import struct
import sys

import numpy as np

N = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
D = {5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
Z = {5121: 255., 5122: 32767., 5123: 65535.}


class Glb:
    def __init__(self, arquivo):
        d = open(arquivo, "rb").read()
        n = struct.unpack("<I", d[12:16])[0]
        self.g, self.b = json.loads(d[20:20 + n]), d[28 + n:]

    def le(self, i):
        a = self.g["accessors"][i]
        v, k = self.g["bufferViews"][a["bufferView"]], N[a["type"]]
        assert "byteStride" not in v and "sparse" not in a
        return np.frombuffer(self.b, D[a["componentType"]], a["count"] * k, v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, k)

    def valor(self, i):
        a, x = self.g["accessors"][i], self.le(i)
        return np.maximum(x / Z[a["componentType"]], -1) if a.get("normalized") else x.astype(float)


PASSOS = (12, 10, 9, 8, 6, 5, 4, 3, 2)


def alcance(f):
    """{nó: (m) da pele mais longe que ele leva, para o giro; e a escala que o mundo dá aos metros dele}."""
    a, o = f.V, {}                                                                # a malha do glTF está na pose das inversas
    M = {n: np.linalg.inv(f.ib[k]) for k, n in enumerate(f.juntas)}
    filhos = {n: [c for c in f.g["nodes"][n].get("children", ()) if c in M] for n in M}

    def leva(n):
        return {n}.union(*[leva(c) for c in filhos[n]])
    for n in M:
        k = [f.juntas.index(x) for x in leva(n)]
        v = a[(np.isin(f.J, k) & (f.W > 0)).any(1)]
        o[n] = float(np.linalg.norm(v - M[n][:3, 3], axis=1).max()) if len(v) else 0., float(np.linalg.norm(M[f.pai[n]][:3, 0])) if f.pai.get(n) in M else 1.
    return o


def ralo(t, y, onde, raio, metro, tol):
    """Índices que bastam: o maior passo cujo erro entre chaves fica abaixo de `tol` (m)."""
    T = len(t)
    for n in PASSOS:
        k = np.unique(np.r_[np.arange(0, T, n), T - 1])
        if len(k) > T * .7:
            continue
        i = np.clip(np.searchsorted(k, np.arange(T), side="right") - 1, 0, len(k) - 2)
        a, b = y[k[i]], y[k[i + 1]]
        w = ((t[:, 0] - t[k[i], 0]) / (t[k[i + 1], 0] - t[k[i], 0]))[:, None]
        if onde == "rotation":
            b = np.where((a * b).sum(1, keepdims=True) < 0, -b, b)
            x = a * (1 - w) + b * w
            x /= np.linalg.norm(x, axis=1, keepdims=True)
            e = 2 * np.arccos(np.clip(abs((x * y).sum(1) / np.linalg.norm(y, axis=1)), 0, 1)) * raio
        else:
            e = np.linalg.norm(a * (1 - w) + b * w - y, axis=1) * (metro if onde == "translation" else raio)
        if e.max() < tol:
            return k
    return np.arange(T)


def encolher(entrada, saida, passo=None):
    f, passo = Pele(entrada), passo or {}
    g = f.g
    raio = alcance(f) if passo else {}
    # canais que nunca saem do descanso do osso
    padrao, mexe = {"rotation": [0, 0, 0, 1], "scale": [1, 1, 1], "translation": [0, 0, 0]}, set()
    for a in g["animations"]:
        for c in a["channels"]:
            n, onde = c["target"]["node"], c["target"]["path"]
            y, r = f.valor(a["samplers"][c["sampler"]]["output"]), np.array(g["nodes"][n].get(onde, padrao[onde]), float)
            if min(abs(y - r).max(), abs(y + r).max() if onde == "rotation" else 9) > 2e-6:
                mexe.add((n, onde))
    for a in g["animations"]:
        if a["name"] in passo:
            a["channels"] = [c for c in a["channels"] if (c["target"]["node"], c["target"]["path"]) in mexe]
            usados = sorted({c["sampler"] for c in a["channels"]})
            a["samplers"] = [a["samplers"][i] for i in usados]
            for c in a["channels"]:
                c["sampler"] = usados.index(c["sampler"])
    usa = {i for a in g["animations"] for m in a["samplers"] for i in (m["input"], m["output"])}
    velhos = g["accessors"]
    out, vistas, novos, troca = bytearray(), [], [], {}
    # malha, pele e imagens: como estavam
    fica = sorted({i for me in g["meshes"] for p in me["primitives"] for i in (*p["attributes"].values(), p["indices"])} | {s["inverseBindMatrices"] for s in g["skins"]})
    assert not usa & set(fica)
    vv = {}
    for v in sorted({velhos[i]["bufferView"] for i in fica} | {im["bufferView"] for im in g.get("images", ())}):
        x = g["bufferViews"][v]
        out += b"\0" * (-len(out) % 4)
        vv[v] = len(vistas)
        vistas.append(x | dict(byteOffset=len(out)))
        out += f.b[x.get("byteOffset", 0):][:x["byteLength"]]
    for i in fica:
        troca[i] = len(novos)
        novos.append(velhos[i] | dict(bufferView=vv[velhos[i]["bufferView"]]))
    for im in g.get("images", ()):
        im["bufferView"] = vv[im["bufferView"]]
    # ações: uma vista só
    out += b"\0" * (-len(out) % 4)
    ini, ja, vista = len(out), {}, len(vistas)

    def poe(x, tipo, comp, extra):
        nonlocal out
        k = (tipo, comp, x.tobytes())
        if k not in ja:
            out += b"\0" * (-len(out) % 4)
            ja[k] = len(novos)
            o = len(out) - ini
            novos.append(dict(bufferView=vista) | ({"byteOffset": o} if o else {}) | dict(componentType=comp, count=len(x), type=tipo) | extra)
            out += x.tobytes()
        return ja[k]
    for a in g["animations"]:
        giro = {c["sampler"] for c in a["channels"] if c["target"]["path"] == "rotation"}
        alvo, tol = {c["sampler"]: c["target"] for c in a["channels"]}, passo.get(a["name"], 0) / 1000
        for s, m in enumerate(a["samplers"]):
            t, y = f.le(m["input"]), f.le(m["output"])
            comp, extra = velhos[m["output"]]["componentType"], {"normalized": True} if velhos[m["output"]].get("normalized") else {}
            if tol and len(t) > 2 and m.get("interpolation", "LINEAR") == "LINEAR":
                k = ralo(t.astype(float), f.valor(m["output"]), alvo[s]["path"], *raio[alvo[s]["node"]], tol) if alvo[s]["node"] in raio else np.arange(len(t))
                t, y = t[k], y[k]
            if s in giro and comp == 5126:
                y, comp, extra = np.round(y.clip(-1, 1) * 32767).astype("<i2"), 5122, {"normalized": True}
            if m.get("interpolation") == "LINEAR":                               # é o padrão do glTF
                del m["interpolation"]
            m["input"] = poe(t, "SCALAR", 5126, dict(min=[float(t.min())], max=[float(t.max())]))
            m["output"] = poe(y, velhos[m["output"]]["type"], comp, extra)
    vistas.append(dict(buffer=0, byteLength=len(out) - ini, byteOffset=ini))
    out += b"\0" * (-len(out) % 4)
    for me in g["meshes"]:
        for p in me["primitives"]:
            p["attributes"] = {k: troca[i] for k, i in p["attributes"].items()}
            p["indices"] = troca[p["indices"]]
    for s in g["skins"]:
        s["inverseBindMatrices"] = troca[s["inverseBindMatrices"]]
    g["accessors"], g["bufferViews"], g["buffers"] = novos, vistas, [dict(byteLength=len(out))]
    j = json.dumps(g, separators=(",", ":"), ensure_ascii=False).encode()
    j += b" " * (-len(j) % 4)
    d = struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(out)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(out), b"BIN\0") + out
    open(saida, "wb").write(d)
    return len(d)


class Pele(Glb):
    def __init__(self, arquivo):
        super().__init__(arquivo)
        p, s = self.g["meshes"][0]["primitives"][0]["attributes"], self.g["skins"][0]
        self.V, self.J, self.W = self.valor(p["POSITION"]), self.le(p["JOINTS_0"]).astype(int), self.valor(p["WEIGHTS_0"])
        self.W = self.W / self.W.sum(1, keepdims=True)
        self.juntas, self.ib = s["joints"], self.valor(s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
        self.pai = {c: i for i, x in enumerate(self.g["nodes"]) for c in x.get("children", ())}

    def pose(self, nome, ts):
        A, T, L, M = next(a for a in self.g["animations"] if a["name"] == nome), len(ts), {}, {}
        for c in A["channels"]:
            m = A["samplers"][c["sampler"]]
            t, v = self.le(m["input"])[:, 0].astype(float), self.valor(m["output"])
            i = np.clip(np.searchsorted(t, ts, side="right") - 1, 0, max(len(t) - 2, 0))
            j = np.minimum(i + 1, len(t) - 1)
            k = np.clip((ts - t[i]) / np.maximum(t[j] - t[i], 1e-9), 0, 1)[:, None]
            k = (k >= 1) * 1. if m.get("interpolation") == "STEP" else k
            w = np.where((v[i] * v[j]).sum(1, keepdims=True) < 0, -v[j], v[j]) if c["target"]["path"] == "rotation" else v[j]
            L[c["target"]["node"], c["target"]["path"]] = v[i] * (1 - k) + w * k

        def mundo(n):
            if n not in M:
                x = self.g["nodes"][n]
                q, s, p = (L.get((n, a), np.tile(np.array(x.get(a, d), float), (T, 1))) for a, d in (("rotation", [0, 0, 0, 1]), ("scale", [1, 1, 1]), ("translation", [0, 0, 0])))
                a, b, c, w = (q / np.linalg.norm(q, axis=1, keepdims=True)).T
                R = np.stack([1 - 2 * (b * b + c * c), 2 * (a * b - c * w), 2 * (a * c + b * w), 2 * (a * b + c * w), 1 - 2 * (a * a + c * c), 2 * (b * c - a * w), 2 * (a * c - b * w), 2 * (b * c + a * w), 1 - 2 * (a * a + b * b)], 1).reshape(-1, 3, 3)
                H = np.tile(np.eye(4), (T, 1, 1))
                H[:, :3, :3], H[:, :3, 3] = R * s[:, None], p
                M[n] = mundo(self.pai[n]) @ H if n in self.pai else H
            return M[n]
        B, Vh = np.stack([mundo(n) @ self.ib[k] for k, n in enumerate(self.juntas)], 1), np.c_[self.V, np.ones(len(self.V))]
        return sum(np.einsum("tvij,vj->tvi", B[:, self.J[:, k], :3], Vh, optimize=True) * self.W[None, :, k, None] for k in range(4))


def provar(antes, depois):
    a, b = Pele(antes), Pele(depois)
    assert (a.V == b.V).all() and (a.J == b.J).all() and (a.W == b.W).all(), "a malha mudou"
    img = lambda x: [x.b[v["byteOffset"]:v["byteOffset"] + v["byteLength"]] for i in x.g["images"] for v in [x.g["bufferViews"][i["bufferView"]]]]  # noqa: E731
    assert img(a) == img(b) and a.g["nodes"] == b.g["nodes"] and a.g["materials"] == b.g["materials"], "imagens, nós ou material mudaram"
    canais = lambda x, n: {(c["target"]["node"], c["target"]["path"]) for q in x.g["animations"] if q["name"] == n for c in q["channels"]}  # noqa: E731
    pior = 0.
    for A in a.g["animations"]:
        n = A["name"]
        if not canais(b, n):
            print(f"{n:14} só no primeiro")
            continue
        assert canais(a, n) >= canais(b, n), n
        fim = max(a.g["accessors"][m["input"]]["max"][0] for m in A["samplers"])
        ts = np.arange(0, round(fim * 30) * 4 + 1) / 120.
        d = max(np.linalg.norm(a.pose(n, q) - b.pose(n, q), axis=2).max() * 1000 for q in np.array_split(ts, max(1, len(ts) // 40)))
        pior = max(pior, d)
        print(f"{n:14} {d:.3f} mm", flush=True)
    print(f"pior: {pior:.3f} mm")


if __name__ == "__main__":
    if sys.argv[1] == "prova":
        provar(*sys.argv[2:4])
    else:
        ps = dict(x.split("=") for x in sys.argv[3:])
        print(encolher(sys.argv[1], sys.argv[2], {k: float(v) for k, v in ps.items()}), "bytes")
