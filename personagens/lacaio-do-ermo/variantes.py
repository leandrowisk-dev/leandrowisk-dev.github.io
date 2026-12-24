"""As variantes do Lacaio num arquivo só: `comum`, `rala`, `remendada` e `elite`. Ver variantes.md.

    python3 variantes.py glb [cheia|leve]     # lacaio-do-ermo_variantes.glb e lacaio-do-ermo_variantes_leve.glb, com as dez ações e a death_elite
    python3 variantes.py fbx                  # os .fbx, a partir desses .glb
    python3 variantes.py medir [ação ...]     # régua: as dez ações nas quatro malhas (LACAIO_FIOS processos, LACAIO_TRAB pasta)
    python3 variantes.py imagem               # variantes.png
    python3 variantes.py tudo                 # glb, fbx, medir e imagem

Tudo parte dos .glb aprovados, que não mudam: corpo, linho, gola, esqueleto, ações e atlas são lidos deles. A malha `comum` e
suas listas são copiadas byte a byte. O que é novo vem de `capa_variantes.py` (capas), `props/rocadoura_elite*.glb` (a lâmina) e
`atlas_variantes.py` (três ladrilhos em blocos vazios do atlas).
"""
import json
import math
import os
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [p for p in (str(AQUI), str(AQUI.parents[1] / "estudio")) if p not in sys.path]
import acoes_novas as N  # noqa: E402

NOME = "lacaio-do-ermo"
MALHAS = ("comum", "rala", "remendada", "elite")
VERSOES = ("cheia", "leve")
LADO = {"cheia": 1024, "leve": 512}
TETO = {"cheia": 12000, "leve": 4000}
P = "mixamorig:"
G2B = N.G2B[:3, :3]


def arquivo(versao, ext=".glb"):
    return AQUI / f"{NOME}_variantes{'' if versao == 'cheia' else '_leve'}{ext}"


# ==========================================================================
# 1. O modelo pronto, por canto de triângulo (m, eixos do Blender)
# ==========================================================================
class Pronto:
    def __init__(self, versao):
        self.versao = versao
        self.j, self.b = N.ler_glb(N.GLB[versao])
        pr = self.j["meshes"][0]["primitives"][0]
        a = {k: N.vetor(self.j, self.b, i) for k, i in pr["attributes"].items()}
        self.F = N.vetor(self.j, self.b, pr["indices"]).reshape(-1, 3).astype(int)
        F = self.F
        self.co, self.no = (a[k].astype(float)[F] @ G2B.T for k in ("POSITION", "NORMAL"))
        self.uv, self.J, self.W = a["TEXCOORD_0"].astype(float)[F], a["JOINTS_0"].astype(int)[F], a["WEIGHTS_0"].astype(float)[F]
        self.ossos = [self.j["nodes"][i]["name"] for i in self.j["skins"][0]["joints"]]
        ibm = N.vetor(self.j, self.b, self.j["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
        self.rest = {o: N.G2B @ np.linalg.inv(ibm[i]) for i, o in enumerate(self.ossos)}
        self.dono = np.array([self.ossos[i] for i in self.J[:, 0][np.arange(len(F)), self.W[:, 0].argmax(1)]])
        px = np.c_[self.uv[..., 0].mean(1), 1 - self.uv[..., 1].mean(1)] * 1024
        self.capa = (px[:, 0] < 462) & (px[:, 1] < 790) & np.char.startswith(self.dono, "sec_capa")
        self.gola = self.capa & (px[:, 0] > 274) & (px[:, 1] > 652)
        self.folhas = self.capa & ~self.gola

    def cantos(self, m):
        return {"co": self.co[m], "no": self.no[m], "uv": self.uv[m], "J": self.J[m], "W": self.W[m]}


def juntar(*partes):
    return {k: np.concatenate([p[k] for p in partes]) for k in partes[0]}


def _pesos(ossos, d, forma):
    """{osso: peso por canto} -> (índices, pesos) das quatro maiores influências."""
    W = np.zeros((*forma, len(ossos)))
    for o, w in d.items():
        W[..., ossos.index(o)] = w
    J = np.argsort(-W, -1, kind="stable")[..., :4]
    q = np.take_along_axis(W, J, -1)
    return np.where(q > 0, J, 0), q / q.sum(-1, keepdims=True)


def capa_nova(pr, qual):
    import capa_variantes as CV
    import modelo as MO
    out = []
    for n, V, F, no, uv, inf in CV.capa(qual, pr.versao):
        # a asa segue a regra da camada de cima, 12 mm mais cedo: abre junto com a camada do meio, que está por dentro
        w = MO.pesos_capa([(c, u, s + (12 if c == "asa" else 0), q) for c, u, s, q in inf])
        J, W = _pesos(pr.ossos, {k: v[F] for k, v in w.items()}, F.shape)
        out.append({"co": V[F] / 1000, "no": no, "uv": np.stack([uv[..., 0], 1 - uv[..., 1]], -1), "J": J, "W": W})
    return juntar(*out)


def montar(versao):
    """{malha: cantos}"""
    pr = Pronto(versao)
    out = {"comum": pr.cantos(np.ones(len(pr.F), bool))}
    for q in ("rala", "remendada"):
        out[q] = juntar(pr.cantos(~pr.folhas), capa_nova(pr, q))
    out["elite"] = juntar(elite_corpo(pr), capa_nova(pr, "elite"))
    return pr, out


def lamina_elite(pr):
    """A roçadoura grande de Props, presa em sec_arma, lendo o atlas do lacaio."""
    j, b = N.ler_glb(AQUI / "props" / ("rocadoura_elite.glb" if pr.versao == "cheia" else "rocadoura_elite_leve.glb"))
    out = []
    M = pr.rest["sec_arma"]
    for n in j["nodes"]:
        for p in j["meshes"][n["mesh"]]["primitives"] if "mesh" in n else ():
            F = N.vetor(j, b, p["indices"]).reshape(-1, 3).astype(int)
            x, no, uv = (N.vetor(j, b, p["attributes"][k]).astype(float) for k in ("POSITION", "NORMAL", "TEXCOORD_0"))
            T = N.trs(n)
            x = (x @ T[:3, :3].T + T[:3, 3]) @ G2B.T
            no = no @ T[:3, :3].T @ G2B.T
            uv = np.c_[(768 + uv[:, 0] * 256) / 1024, 1 - (1 - uv[:, 1]) * 492 / 1024]
            J, W = _pesos(pr.ossos, {"sec_arma": np.ones(F.shape)}, F.shape)
            out.append({"co": (x @ M[:3, :3].T + M[:3, 3])[F], "no": (no @ M[:3, :3].T)[F], "uv": uv[F], "J": J, "W": W})
    return juntar(*out)


def _girar_normais(antes, depois, no):
    """Normal levada pela mesma rotação que a face sofreu (deformação pequena)."""
    def quadro(t):
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-20
        e = t[:, 1] - t[:, 0]
        e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-20
        return np.stack([e, np.cross(n, e), n], 2)
    R = quadro(depois) @ quadro(antes).transpose(0, 2, 1)
    return np.einsum("fij,fcj->fci", R, no)


def _ponta_direita(pr):
    """A tira inteira do linho que cai para a direita dele (as duas cruzam o meio do corpo)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    k = np.nonzero(pr.dono == "sec_linho")[0]
    i = np.unique(np.round(pr.co[k].reshape(-1, 3) * 1e5).astype(int), axis=0, return_inverse=True)[1].reshape(-1, 3)
    n = i.max() + 1
    g = connected_components(coo_matrix((np.ones(2 * len(i)), (i[:, [0, 1]].ravel(), i[:, [1, 2]].ravel())), shape=(n, n)), False)[1][i[:, 0]]
    lado = {q: pr.co[k][g == q][..., 0].mean() for q in np.unique(g)}
    m = np.zeros(len(pr.F), bool)
    m[k[g == min(lado, key=lado.get)]] = True
    return m


def elite_corpo(pr):
    """O corpo pronto com a lâmina grande, o nó do linho 15 mais largo e uma terceira ponta, curta (220)."""
    from campo import liso
    fica = ~pr.folhas & (pr.dono != "sec_arma")
    if pr.versao == "leve":                                   # por baixo da gola trançada, dentro da asa
        fn = np.cross(pr.co[:, 1] - pr.co[:, 0], pr.co[:, 2] - pr.co[:, 0])
        fica &= ~(pr.gola & (fn[:, 2] < -.35 * np.linalg.norm(fn, axis=1)))
    c = {k: v.copy() for k, v in pr.cantos(fica).items()}
    linho = (pr.uv[fica][..., 0].mean(1) * 1024 > 466) & (pr.dono[fica] == "sec_capa")
    x = c["co"][linho] * 1000
    ax = np.abs(x[..., 0])
    w = liso(-88, -102, x[..., 1]) * (1 - liso(36, 66, ax))
    y = x.copy()
    y[..., 0] += np.sign(x[..., 0]) * 7.5 * np.clip(ax / 26, 0, 1) * w
    y[..., 1] -= 4 * w * (1 - liso(20, 36, ax))
    c["no"][linho] = _girar_normais(x, y, c["no"][linho])
    c["co"][linho] = y / 1000
    # terceira ponta: a direita, copiada, encurtada e posta à frente das outras duas
    p = pr.cantos(_ponta_direita(pr))
    p = {k: v.copy() for k, v in p.items()}
    x = p["co"] * 1000
    t = np.clip((1337 - x[..., 2]) / 370, 0, 1)
    y = np.stack([x[..., 0] * .72 + 6 + 16 * t, x[..., 1] - 9 * liso(0, .25, t) - 6 * t, 1337 - (1337 - x[..., 2]) * 220 / 370], -1)
    p["no"], p["co"] = _girar_normais(x, y, p["no"]), y / 1000
    return juntar(c, p, lamina_elite(pr))


# ==========================================================================
# 2. Gravar: um .glb com quatro malhas, um material e um esqueleto
# ==========================================================================
def soldar(c):
    """Cantos iguais viram um vértice só. Devolve (listas por vértice, índices)."""
    n = len(c["co"]) * 3
    W = np.round(c["W"].reshape(n, 4) * 255).astype(int)
    W[np.arange(n), W.argmax(1)] += 255 - W.sum(1)            # soma exata
    J = np.where(W > 0, c["J"].reshape(n, 4), 0)
    no = c["no"].reshape(n, 3)
    no = no / np.linalg.norm(no, axis=1, keepdims=True)
    ch = np.c_[np.round(c["co"].reshape(n, 3) * 1e6), np.round(no * 2000), np.round(c["uv"].reshape(n, 2) * 65535), J, W].astype(np.int64)
    _, um, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True)
    ordem = np.argsort(um)                                    # mantém a ordem dos triângulos: melhor para a placa de vídeo
    volta = np.empty_like(ordem)
    volta[ordem] = np.arange(len(ordem))
    um = um[ordem]
    return {"POSITION": c["co"].reshape(n, 3)[um], "NORMAL": no[um], "TEXCOORD_0": c["uv"].reshape(n, 2)[um], "JOINTS_0": J[um], "WEIGHTS_0": W[um]}, volta[inv.ravel()].reshape(-1, 3)


class Arquivo:
    """glTF com as listas agrupadas em poucos bufferViews (o texto do .glb pesa tanto quanto as malhas)."""

    def __init__(self):
        self.blob, self.vistas, self.aces, self.feito = bytearray(), [], [], {}

    def vista(self, dados, alvo=None, passo=None):
        self.blob += b"\0" * (-len(self.blob) % 4)
        v = {"buffer": 0, "byteOffset": len(self.blob), "byteLength": len(dados)}
        if alvo:
            v["target"] = alvo
        if passo:
            v["byteStride"] = passo
        self.blob += dados
        self.vistas.append(v)
        return len(self.vistas) - 1

    def acessor(self, x, tipo, vista=None, alvo=None, norma=False, limites=False, desloca=0):
        ch = (x.tobytes(), tipo, x.dtype.str, alvo)
        if ch in self.feito:
            return self.feito[ch]
        if vista is None:
            vista = self.vista(x.tobytes(), alvo)
        a = {"bufferView": vista, "componentType": {"f4": 5126, "u2": 5123, "u1": 5121, "i2": 5122}[x.dtype.str[1:]], "count": len(x), "type": tipo}
        if desloca:
            a["byteOffset"] = desloca
        if norma:
            a["normalized"] = True
        if limites:
            f = [float, int][x.dtype.kind in "ui"]
            a["min"], a["max"] = ([f(v) for v in np.atleast_1d(g)] for g in (x.min(0), x.max(0)))
        self.aces.append(a)
        self.feito[ch] = len(self.aces) - 1
        return self.feito[ch]


def _acoes(pr):
    """As sete aprovadas e as de acoes_novas.py: [(nome, [(osso, via, tempos, valores)])], valores como estão nos arquivos."""
    out = []
    for arq in (N.GLB[pr.versao], N.SAIDA):
        j, b = N.ler_glb(arq)
        for a in j["animations"]:
            out.append((a["name"], [(j["nodes"][c["target"]["node"]]["name"], c["target"]["path"], N.vetor(j, b, a["samplers"][c["sampler"]]["input"]),
                                     N.vetor(j, b, a["samplers"][c["sampler"]]["output"])) for c in a["channels"]]))
    return out


def _curto(via, v):
    """Rotação em 16 bits (o glTF aceita): metade do peso, erro de 0,003 grau no máximo."""
    return np.round(v * 32767).astype("<i2") if via == "rotation" else v.astype("<f4")


def imagens(j, b):
    """{papel: bytes} das quatro imagens do .glb."""
    m = j["materials"][0]
    p = m["pbrMetallicRoughness"]
    out = {}
    for k, t in (("cor", p["baseColorTexture"]), ("orm", p["metallicRoughnessTexture"]), ("normal", m["normalTexture"]), ("emissao", m["emissiveTexture"])):
        i = j["textures"][t["index"]]["source"]
        v = j["bufferViews"][j["images"][i]["bufferView"]]
        out[k] = (i, b[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])
    return out


def gravar(versao, pr, malhas):
    import atlas_variantes as AV
    a, o = Arquivo(), pr.j
    # --- a comum: as mesmas listas, byte a byte
    prim = o["meshes"][0]["primitives"][0]

    def igual(i, alvo):
        x = o["accessors"][i]
        v = o["bufferViews"][x["bufferView"]]
        a.aces.append({**x, "bufferView": a.vista(pr.b[v.get("byteOffset", 0):][:v["byteLength"]], alvo)})
        return len(a.aces) - 1
    ms = [{"name": "comum", "primitives": [{"attributes": {k: igual(i, 34962) for k, i in prim["attributes"].items()}, "indices": igual(prim["indices"], 34963), "material": 0}]}]
    info = {"comum": (len(pr.F), o["accessors"][prim["attributes"]["POSITION"]]["count"])}
    for n in MALHAS[1:]:
        v, F = soldar(malhas[n])
        at = {k: a.acessor((v[k] @ G2B).astype("<f4"), "VEC3", alvo=34962, limites=k == "POSITION") for k in ("POSITION", "NORMAL")}
        at["TEXCOORD_0"] = a.acessor(np.round(v["TEXCOORD_0"] * 65535).astype("<u2"), "VEC2", alvo=34962, norma=True)
        at["JOINTS_0"] = a.acessor(v["JOINTS_0"].astype("u1"), "VEC4", alvo=34962)
        at["WEIGHTS_0"] = a.acessor(v["WEIGHTS_0"].astype("u1"), "VEC4", alvo=34962, norma=True)
        ms.append({"name": n, "primitives": [{"attributes": at, "indices": a.acessor(F.ravel().astype("<u2"), "SCALAR", alvo=34963), "material": 0}]})
        info[n] = (len(F), len(v["POSITION"]))
    # --- atlas
    im = imagens(o, pr.b)
    antes = {k: x for k, (_, x) in im.items() if k != "emissao"}
    novas = AV.por(antes, LADO[versao])
    imgs = [None] * len(im)
    for k, (i, x) in im.items():
        imgs[i] = {**o["images"][i], "bufferView": a.vista(novas.get(k, x))}
    # --- esqueleto: um nó por malha, todos na mesma pele
    nos = [dict(n) for n in o["nodes"]]
    im_ = next(i for i, n in enumerate(nos) if "mesh" in n)
    pai = next((n for n in nos if im_ in n.get("children", ())), None)
    nos[im_] = {"name": "comum", "mesh": 0, "skin": 0}
    novos = []
    for k, n in enumerate(MALHAS[1:], 1):
        nos.append({"name": n, "mesh": k, "skin": 0})
        novos.append(len(nos) - 1)
    cena = {**o["scenes"][0], "nodes": list(o["scenes"][0]["nodes"])}
    if pai is not None:
        pai["children"] = list(pai["children"]) + novos
    else:
        cena["nodes"] += novos
    pele = {**o["skins"][0], "inverseBindMatrices": a.acessor(N.vetor(o, pr.b, o["skins"][0]["inverseBindMatrices"]).astype("<f4"), "MAT4")}
    # --- ações: todas as listas numa vista só
    aqui, anims = {n["name"]: i for i, n in enumerate(nos)}, []
    acoes = _acoes(pr)
    gr, onde = bytearray(), {}
    for _, canais in acoes:
        for _, via, t, v in canais:
            for x in (t.astype("<f4"), _curto(via, v)):
                if x.tobytes() not in onde:
                    onde[x.tobytes()] = len(gr)
                    gr += x.tobytes()
    vista = a.vista(bytes(gr))
    for nome, canais in acoes:
        ch, sm = [], []
        for osso, via, t, v in canais:
            t, v = t.astype("<f4"), _curto(via, v)
            sm.append({"input": a.acessor(t, "SCALAR", vista, limites=True, desloca=onde[t.tobytes()]),
                       "output": a.acessor(v, "VEC4" if via == "rotation" else "VEC3", vista, norma=via == "rotation", desloca=onde[v.tobytes()])})
            ch.append({"sampler": len(sm) - 1, "target": {"node": aqui[osso], "path": via}})
        anims.append({"name": nome, "channels": ch, "samplers": sm})
    j = {"asset": {"version": "2.0", "generator": "variantes.py"}, "extensionsUsed": o["extensionsUsed"], "scene": 0, "scenes": [cena], "nodes": nos, "meshes": ms, "skins": [pele],
         "materials": o["materials"], "textures": o["textures"], "samplers": o.get("samplers", []), "images": imgs, "animations": anims, "accessors": a.aces, "bufferViews": a.vistas}
    if not j["samplers"]:
        del j["samplers"]
    N.gravar_glb(arquivo(versao), j, a.blob)
    print(f"{arquivo(versao).name}: {arquivo(versao).stat().st_size / 1024:.0f} KB; triângulos / vértices " + ", ".join(f"{n} {t}/{v}" for n, (t, v) in info.items()))
    # --- conferência
    usados = _usados(pr)
    d, em_uso = AV.conferir({k: x for k, x in antes.items()}, novas, LADO[versao], usados)
    assert d == 0 and em_uso == 0, "o atlas mudou onde já é usado"
    for n, (t, _) in info.items():
        if t > TETO[versao]:
            print(f"  AVISO: {n} passa do teto: {t} > {TETO[versao]}")
    return info


def _usados(pr):
    from PIL import Image, ImageDraw
    n = LADO[pr.versao]
    im = Image.new("L", (n * 4, n * 4))
    d = ImageDraw.Draw(im)
    for t in pr.uv * n * 4:
        d.polygon([tuple(p) for p in t], fill=255, outline=255)
    return np.asarray(im).reshape(n, 4, n, 4).max((1, 3)) > 0


def fazer_glb(versoes=VERSOES):
    for v in versoes:
        pr, m = montar(v)
        gravar(v, pr, m)


# ==========================================================================
# 3. Régua: as dez ações nas quatro malhas, lidas do .glb novo
# ==========================================================================
N.TIPO[5122] = np.int16                                       # as rotações deste arquivo vêm em 16 bits
ACOES = ("idle-loop", "walk-loop", "run-loop", "attack", "attack_2", "attack_wide", "hit", "carry-loop", "spawn", "death")
SO_DO = {"death_elite": "elite"}                             # ação feita para uma malha só


class Modelo(N.Modelo):
    """Uma das quatro malhas, com a interface de `animacao.Modelo`."""

    def __init__(self, versao, malha):
        ler = N.ler_glb

        def so(_):
            j, b = ler(arquivo(versao))
            j["meshes"] = [x for x in j["meshes"] if x["name"] == malha]
            j["nodes"] = [{**n, "mesh": 0} if "mesh" in n else n for n in j["nodes"]]
            return j, b
        N.ler_glb = so
        try:
            super().__init__(None, versao)
        finally:
            N.ler_glb = ler

    def _pecas(self, uvf):
        uvf = uvf.copy()
        uvf[uvf[:, 0] > 740] = 0                              # remendos e beira da asa são capa, e não linho
        super()._pecas(uvf)


def poses(versao, acao):
    return N.poses_do_glb(arquivo(versao), acao)


def _medir_uma(versao, malha, acao, saida):
    A, regua = N.A, "death" if acao.startswith("death") else acao
    A.Modelo, A.ler = (lambda _, v: Modelo(v, malha)), (lambda _, n: poses(versao, acao if n == regua else n))
    r = A.medir_uma(None, versao, regua) | {"malha": malha, "acao": acao}
    if acao.startswith("death"):                                     # deitada: altura da capa (e da asa) no último quadro
        m = Modelo(versao, malha)
        M = poses(versao, acao)
        z = m.pele(M, len(M["sec_arma"]) - 1)[np.unique(m.F[m.peca["capa"]])][:, 2] * 1000
        r["capa_no_chao"] = [round(float(x), 1) for x in (z.min(), np.percentile(z, 50), z.max())]
    pathlib.Path(saida).write_text(json.dumps(r, default=float, ensure_ascii=False))


COLUNAS = (("braço à capa", ("umeros x capa", "antebracos x capa", "maos x capa")), ("arma à capa", ("arma x capa",)), ("arma às pernas", ("arma x femures", "arma x canelas")),
           ("cabeça à capa", ("Head x capa",)), ("linho à arma", ("pontas_livres x arma",)), ("chão: ossos", ("chao_ossos",)), ("chão: arma", ("chao_arma",)), ("chão: capa", ("chao_capa",)))


def medir(acoes=ACOES, pasta=None):
    """Mede e imprime a tabela. `mínimo@quadro (n)`: n = quadros em que uma peça entra na outra."""
    import subprocess
    import tempfile
    pasta = pathlib.Path(pasta or os.environ.get("LACAIO_TRAB") or tempfile.mkdtemp())
    casos = [(v, m, a) for a in acoes for v in VERSOES for m in MALHAS if SO_DO.get(a, m) == m]
    fila, vivos = [c for c in casos if not (pasta / f"var_{'_'.join(c)}.json").exists()], []
    while fila or vivos:
        while fila and len(vivos) < int(os.environ.get("LACAIO_FIOS", 2)):
            c = fila.pop(0)
            vivos.append((c, subprocess.Popen([sys.executable, str(AQUI / "variantes.py"), "_medir", *c, str(pasta / f"var_{'_'.join(c)}.json")])))
        c, p = vivos.pop(0)
        if p.wait():
            raise SystemExit(f"falhou: {c}")
    print("| Ação | Versão | Malha | " + " | ".join(n for n, _ in COLUNAS) + " |")
    for v, m, a in casos:
        r = json.loads((pasta / f"var_{v}_{m}_{a}.json").read_text())
        cel = []
        for _, ks in COLUNAS:
            x = min((r["min"][k] for k in ks if k in r["min"]), key=lambda q: q[0], default=None)
            cel.append("" if x is None else "> 90" if x[0] > 900 else f"{x[0]:.1f}@{x[1]}" + (f" ({x[2]})" if x[2] and "chao" not in ks[0] else ""))
        print(f"| {a} | {v} | {m} | " + " | ".join(cel) + " |" + (f" capa no fim: mín/meio/máx {r['capa_no_chao']}" if "capa_no_chao" in r else ""))


# ==========================================================================
# 4. FBX, a partir do .glb
# ==========================================================================
def abrir(versao):
    """Importa o .glb novo numa cena vazia, a 30 quadros por segundo. Devolve (esqueleto, {malha: objeto})."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps, bpy.context.scene.render.fps_base = N.FPS, 1.0
    bpy.ops.import_scene.gltf(filepath=str(arquivo(versao)))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    for o in [o for o in bpy.data.objects if o.type == "MESH" and o.name not in MALHAS]:      # enfeite do importador
        bpy.data.objects.remove(o, do_unlink=True)
    return arm, {n: bpy.data.objects[n] for n in MALHAS}


def fazer_fbx(versao):
    import io
    import tempfile
    import bpy
    from mathutils import Matrix
    from PIL import Image
    import humano as H
    import materiais as MT
    arm, obs = abrir(versao)
    ad = arm.animation_data
    ad.action = None
    for t in list(ad.nla_tracks):
        ad.nla_tracks.remove(t)
    for b in arm.pose.bones:
        b.matrix_basis = Matrix()
        b.custom_shape = None
    for ac in bpy.data.actions:
        ac.use_fake_user = True
    mat = obs["comum"].data.materials[0]
    j, b = N.ler_glb(arquivo(versao))
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d)
        im = {k: x for k, (_, x) in imagens(j, b).items()}
        (d / "lacaio_cor.jpg").write_bytes(im["cor"])
        (d / "lacaio_normal.jpg").write_bytes(im["normal"])
        (d / "lacaio_emissao.png").write_bytes(im["emissao"])
        _, rug, met = np.moveaxis(np.asarray(Image.open(io.BytesIO(im["orm"])).convert("RGB")), -1, 0)
        Image.fromarray(rug).save(d / "lacaio_fbx_rugosidade.jpg", quality=88)
        Image.fromarray(np.stack([met, met, met, 255 - rug], -1)).save(d / "lacaio_fbx_metal.png", optimize=True)
        for i in list(bpy.data.images):
            bpy.data.images.remove(i)
        MT.ligar(mat, d, fbx=True)
        arq = arquivo(versao, ".fbx")
        H.exportar_fbx(d / arq.name, animacoes=True)          # ao lado das imagens: o caminho gravado some
        arq.write_bytes((d / arq.name).read_bytes())
    N.A._limpo(arq)


# ==========================================================================
# 5. Imagem: as quatro lado a lado
# ==========================================================================
def fazer_imagem(am=48, px=440):
    """variantes.png: 45° e 52°, de frente e de costas (cheia), e embaixo a leve a 52° com o lacaio em 64 px."""
    import tempfile
    import bpy
    from PIL import Image, ImageDraw
    import conferir as CF
    nome, pasta = N.A.NOME, AQUI
    linhas = []
    with tempfile.TemporaryDirectory() as d:
        d = pathlib.Path(d) / "q.png"

        def quatro(versao, az, el, larg, lado, am):
            out = []
            for n in MALHAS:
                for k, o in obs.items():
                    o.hide_render = k != n
                CF.foto(d, az, el, (-.05, -.10, .78), larg, (lado, lado), am)
                out.append(Image.open(d).convert("RGB"))
            return out
        for versao in VERSOES:
            N.A.NOME = NOME + "_variantes"                    # a mesma cena, luz e chão das imagens das ações
            try:
                arm = N.A._abrir_glb(pasta, versao)
            finally:
                N.A.NOME = nome
            obs = {n: bpy.data.objects[n] for n in MALHAS}
            N.A._acao(arm, "idle-loop")
            bpy.context.scene.frame_set(1)
            if versao == "cheia":
                for az, el, t in ((30, 45, "45 graus"), (30, 52, "52 graus"), (205, 52, "52 graus, costas")):
                    linhas.append((quatro(versao, az, el, 1.85, px, am), t))
            pq = [[x.resize((px // 2, px // 2), Image.NEAREST) for x in quatro(versao, az, 52, 2.36, 110, 40)] for az in (20, 200)]   # 1,37 m de altura vista = 64 px
            linhas.append(([im for par in zip(*pq) for im in par], f"{versao}, 64 px de altura, ampliada 2x: frente e costas"))
    W, faixa = px * 4, 26
    O = Image.new("RGB", (W, sum(l[0].height + faixa for l, _ in linhas)), (30, 32, 40))
    d, y = ImageDraw.Draw(O), 0
    for l, t in linhas:
        for i, x in enumerate(l):
            O.paste(x, (i * x.width, y + faixa))
        for i, n in enumerate(MALHAS):
            d.text((i * px + 8, y + 7), f"{n}   {t}", fill=(235, 235, 220))
        y += l[0].height + faixa
    O.save(AQUI / "variantes.png", optimize=True)
    print(f"variantes.png: {O.size}")


def principal(a):
    if not a:
        raise SystemExit(__doc__)
    if a[0] == "_medir":
        return _medir_uma(*a[1:])
    if a[0] in ("glb", "tudo"):
        fazer_glb(a[1:] or VERSOES)
    if a[0] in ("fbx", "tudo"):
        for v in a[1:] or VERSOES:
            fazer_fbx(v)
    if a[0] in ("medir", "tudo"):
        medir(a[1:] or ACOES + tuple(SO_DO))
    if a[0] in ("imagem", "tudo"):
        fazer_imagem()


if __name__ == "__main__":
    principal(sys.argv[1:])
