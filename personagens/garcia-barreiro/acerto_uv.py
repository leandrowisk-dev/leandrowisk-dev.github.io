"""Garcia: a UV do fundo do `fundilho`, que o modelo.py deixa toda num ponto só, passa para a parte escura do próprio fundilho.

    python3 personagens/garcia-barreiro/acerto_uv.py PASTA [cheia|leve]        # .glb e .fbx da pasta, no lugar; não abre o Blender

`animacao.py exportar` já o chama no fim. O ponto antigo caía na borda de outra peça: na leve apanhava a cor e a máscara da touca (mancha
avermelhada entre as coxas na `death`); na cheia a cor passava, mas a máscara não era a da calça. Só mudam a UV destes triângulos: no .glb, os
bytes dela; no .fbx, os índices de UV. Rodar outra vez não muda nada. Se a contagem não bater (atlas novo), para sem gravar.

As UV novas são cantos que o fundilho já tem no atlas. Assim o `materiais.py base` continua a reconhecer a UV do .glb como a do modelo.
"""
import json
import pathlib
import struct
import sys
import zlib

import numpy as np

SLUG = "garcia-barreiro"
# Em pontos do atlas, v para baixo. `leque`: (ponto antigo, triângulos) do fundo; `verso`: o mesmo para o triângulo de `forro` por dentro dele.
# `meio` e `volta`: cantos do fundilho, os mais longe das outras peças. O anel do leque vai pelos três de `volta` e torna, tantas vezes quantas
# couber: nenhum triângulo fica sem área, e a tangente do mapa de normais existe.
TABELA = {
    "leve": dict(lado=512, leque=((283, 16), 8), verso=None, meio=(227, 100.487), volta=[(234.219, 95.231), (234.219, 100.487), (234.219, 107)]),
    "cheia": dict(lado=2048, leque=((1607, 102), 12), verso=((1623, 102), 1), meio=(2016.52, 538.831), volta=[(2035.161, 538.831), (2035.161, 554.463), (2016.52, 554.463)]),
}
PERTO = .01                                                                     # pontos do atlas: a tabela está arredondada


def _novas(T, uv, F, V):
    """`uv` (n, 2) em pontos do atlas, v para baixo; `F` (t, 3) índices de `uv` por canto; `V` (t, 3) vértice de cada canto.
    Devolve {(triângulo, canto): índice da UV nova}; vazio se já estava certo."""
    def acha(p):
        d = np.abs(uv - p).max(1)
        if d.min() > PERTO:
            raise ValueError(f"o atlas não tem o ponto {p}: a UV do modelo mudou; reveja a TABELA")
        return int(d.argmin())

    def no_ponto(p):
        return np.where((np.abs(uv[F] - p).max(-1) < PERTO).all(1))[0]
    meio, volta = acha(T["meio"]), [acha(p) for p in T["volta"]]
    leque, verso = no_ponto(T["leque"][0]), no_ponto(T["verso"][0]) if T["verso"] else np.zeros(0, int)
    nv = T["verso"][1] if T["verso"] else 0
    if not len(leque) and not len(verso):
        ja = (np.abs(uv[F][:, :, None] - uv[[meio, *volta]]).max(-1) < PERTO).any(2).all(1).sum()
        if ja < T["leque"][1] + nv:
            raise ValueError("não achei o fundo do fundilho, nem no ponto antigo nem no novo")
        return {}
    if (len(leque), len(verso)) != (T["leque"][1], nv):
        raise ValueError(f"esperava {T['leque'][1]} e {nv} triângulos no ponto antigo; achei {len(leque)} e {len(verso)}")
    centro = set.intersection(*(set(V[t].tolist()) for t in leque))
    if len(centro) != 1:
        raise ValueError("o fundo do fundilho já não é um leque")
    centro = centro.pop()
    segue = {}
    for t in leque:
        k = V[t].tolist().index(centro)
        segue[int(V[t, (k + 1) % 3])] = int(V[t, (k + 2) % 3])
    ordem, v = [], int(V[leque[0], (V[leque[0]].tolist().index(centro) + 1) % 3])
    for _ in leque:
        ordem.append(v)
        v = segue[v]
    if v != ordem[0] or len(leque) % 4:
        raise ValueError("o anel do fundo não fecha")
    nova = dict(zip(ordem, (volta + volta[1:2]) * (len(leque) // 4))) | {centro: meio}
    r = {(int(t), k): nova[int(V[t, k])] for t in leque for k in range(3)}
    return r | {(int(t), k): (meio, volta[0], volta[1])[k] for t in verso for k in range(3)}


def no_glb(d, T):
    n = struct.unpack("<I", d[12:16])[0]
    g, b0 = json.loads(d[20:20 + n]), 28 + n
    p, = g["meshes"][0]["primitives"]

    def lugar(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        assert "byteStride" not in v and "sparse" not in a
        return b0 + v.get("byteOffset", 0) + a.get("byteOffset", 0), a
    o, a = lugar(p["attributes"]["TEXCOORD_0"])
    assert a["componentType"] == 5126 and "min" not in a
    uv = np.frombuffer(d, "<f4", a["count"] * 2, o).reshape(-1, 2).copy()
    oi, ai = lugar(p["indices"])
    F = np.frombuffer(d, {5123: "<u2", 5125: "<u4"}[ai["componentType"]], ai["count"], oi).reshape(-1, 3).astype(int)
    r = _novas(T, uv.astype(float) * T["lado"], F, F)
    if not r:
        return d, 0
    troca, ts = {}, {t for t, _ in r}
    for (t, k), i in r.items():
        assert troca.setdefault(int(F[t, k]), i) == i
    if np.isin(np.delete(F, sorted(ts), 0), list(troca)).any():
        raise ValueError("há outra peça a usar os mesmos vértices")
    antes = uv.copy()
    for v, i in troca.items():
        uv[v] = antes[i]
    return d[:o] + uv.tobytes() + d[o + uv.nbytes:], len(ts)


def _nos(d, muda=lambda caminho, prop: prop):
    """Lê o FBX binário nó a nó e torna a escrevê-lo, com os endereços refeitos. `muda(caminho, propriedades)` devolve as propriedades."""
    fmt, tam = ("<QQQB", 25) if struct.unpack("<I", d[23:27])[0] >= 7500 else ("<IIIB", 13)

    def no(pos, base, pai):
        fim, np_, lp, ln = struct.unpack(fmt, d[pos:pos + tam])
        if fim == 0:
            return d[pos:pos + tam], pos + tam
        q = pos + tam + ln
        nome = d[pos + tam:q]
        prop = muda(pai + (nome,), d[q:q + lp])
        q += lp
        ini, corpo = base + tam + ln + len(prop), bytearray()
        while q < fim:
            b, q = no(q, ini + len(corpo), pai + (nome,))
            corpo += b
        return struct.pack(fmt, ini + len(corpo), np_, len(prop), ln) + nome + prop + bytes(corpo), fim
    out, pos, nulo = bytearray(d[:27]), 27, False
    while not nulo:
        nulo = struct.unpack(fmt, d[pos:pos + tam])[0] == 0
        b, pos = no(pos, len(out), ())
        out += b
    out += d[pos:pos + 20]                                                      # rodapé: marca, 4 zeros, zeros até múltiplo de 16, versão e marca final
    return bytes(out + b"\0" * (16 - len(out) % 16) + d[-140:])


def _vetor(p):
    """Propriedade de um nó que é uma lista só: (tipo, valores)."""
    n, cod, lb = struct.unpack("<III", p[1:13])
    b = zlib.decompress(p[13:13 + lb]) if cod else p[13:13 + lb]
    return p[:1], np.frombuffer(b, {b"d": "<f8", b"f": "<f4", b"i": "<i4", b"l": "<i8"}[p[:1]], n)


def no_fbx(d, T):
    G, UV = (b"Objects", b"Geometry"), (b"Objects", b"Geometry", b"LayerElementUV")
    quer = {G + (b"PolygonVertexIndex",): "V", UV + (b"UV",): "uv", UV + (b"UVIndex",): "F"}
    L = {}

    def le(c, p):
        if c in quer:
            assert quer[c] not in L, "esperava uma malha com uma UV"
            L[quer[c]] = _vetor(p)[1]
        return p
    if _nos(d, le) != d:
        raise ValueError("FBX com formato inesperado")
    fim = np.where(L["V"] < 0)[0]                                               # o último canto de cada face vem negado
    ini = np.r_[0, fim[:-1] + 1]
    canto = ini[fim - ini == 2][:, None] + np.arange(3)                         # só os triângulos: o fundo é feito deles
    V = np.where(L["V"] < 0, -L["V"] - 1, L["V"])[canto].astype(int)
    uv, F = L["uv"].reshape(-1, 2), L["F"].copy()
    r = _novas(T, np.c_[uv[:, 0], 1 - uv[:, 1]] * T["lado"], F[canto], V)
    if not r:
        return d, 0
    for (t, k), i in r.items():
        F[canto[t, k]] = i
    b = zlib.compress(F.astype("<i4").tobytes(), 1)
    novo = b"i" + struct.pack("<III", F.size, 1, len(b)) + b
    return _nos(d, lambda c, p: novo if c == UV + (b"UVIndex",) else p), len({t for t, _ in r})


def acertar(pasta, versao):
    """Os dois arquivos ou nenhum."""
    nome, sai = SLUG + ("" if versao == "cheia" else "_leve"), []
    for ext, f in ((".glb", no_glb), (".fbx", no_fbx)):
        a = pathlib.Path(pasta) / (nome + ext)
        sai.append((a, *f(a.read_bytes(), TABELA[versao])))
    for a, d, n in sai:
        if n:
            tmp = a.with_name(a.name + ".tmp")
            tmp.write_bytes(d)
            tmp.replace(a)
        print(f"  {a.name}: UV do fundilho,", f"{n} triângulos acertados" if n else "já estava certa")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3) or sys.argv[2:] not in ([], ["cheia"], ["leve"]):
        raise SystemExit(__doc__)
    for v in sys.argv[2:] or TABELA:
        acertar(sys.argv[1], v)
