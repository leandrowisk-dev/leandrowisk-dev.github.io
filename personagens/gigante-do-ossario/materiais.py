"""Materiais finais da Besta do Ossário: pinta os quatro mapas (cor, normal, oclusão/aspereza/metal, emissão) e troca-os dentro dos
ficheiros prontos. Malha, UV, ossos, pesos e acções ficam como estão.

  python3 personagens/gigante-do-ossario/materiais.py                    tudo: campos (só se faltarem), pintura, troca nos .glb e .fbx
  python3 personagens/gigante-do-ossario/materiais.py campos|pintar|trocar [cheia] [leve]      uma etapa
A pasta de trabalho é BESTA_TRAB (por omissão, uma pasta temporária). `pintura.py` tem as cores e as superfícies."""
from __future__ import annotations

import json
import os
import pathlib
import struct
import sys
import tempfile
import time

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.dont_write_bytecode = True
TRAB = pathlib.Path(os.environ.get("BESTA_TRAB") or pathlib.Path(tempfile.gettempdir()) / "besta_do_ossario_materiais")
os.environ.setdefault("LACAIO_CACHE", str(TRAB / "pesadas"))
sys.path[:0] = [p for p in (str(AQUI), str(RAIZ / "estudio"), str(RAIZ / "personagens")) if p not in sys.path]

import numpy as np  # noqa: E402

import pintura  # noqa: E402  (já aqui: `forma` põe no caminho outra pasta com um ficheiro deste nome)

NOME = "gigante-do-ossario"
LADO = {"cheia": 2048, "leve": 1024}
PINTA = 2048                                                 # as duas pintam-se a 2048; a leve reduz-se no fim
QUALI = {"cheia": dict(cor=90, normal=88, orm=84, emissao=88), "leve": dict(cor=88, normal=86, orm=82, emissao=86)}
FORCA = 3.0                                                  # emissão dos olhos (o jogo baixa-a a zero na `death`)
T0 = time.time()


def diz(*a):
    print(f"[materiais {time.time() - T0:5.0f} s]", *a, flush=True)


# ==========================================================================
# 1. Campos: o que cada ponto do atlas sabe da peça
# ==========================================================================
def _ficheiro(versao):
    return AQUI / (f"{NOME}.glb" if versao == "cheia" else f"{NOME}_leve.glb")


def _le_glb(f):
    d = f.read_bytes()
    n = struct.unpack("<I", d[12:16])[0]
    return json.loads(d[20:20 + n]), d[28 + n:]


def _marca(v):
    """Impressão da UV do .glb: campos guardados para outro atlas não servem."""
    import hashlib
    j, b = _le_glb(_ficheiro(v))
    p = next(m for m in j["meshes"] if "TEXCOORD_0" in m["primitives"][0]["attributes"])["primitives"][0]
    x = j["bufferViews"][j["accessors"][p["attributes"]["TEXCOORD_0"]]["bufferView"]]
    a = x.get("byteOffset", 0)
    return hashlib.sha1(b[a:a + x["byteLength"]]).hexdigest()


def _servem(v):
    m = TRAB / f"campos_{v}.txt"
    return (TRAB / f"campos_{v}.npz").exists() and m.exists() and m.read_text() == _marca(v)


def _uv_do_glb(f, Q):
    """Põe em cada peça a UV que está no .glb. A malha refeita sai igual, mas o arrumador de ilhas do Blender não repete a ordem: o
    atlas que vale é o do ficheiro. Falha se a malha não for a mesma."""
    from scipy.spatial import cKDTree
    j, b = _le_glb(f)
    p = next(m for m in j["meshes"] if "TEXCOORD_0" in m["primitives"][0]["attributes"])["primitives"][0]

    def ac(i, c, t=np.float32):
        a = j["accessors"][i]
        v = j["bufferViews"][a["bufferView"]]
        return np.frombuffer(b, t, a["count"] * (c if a["type"] != "SCALAR" else 1), v.get("byteOffset", 0) + a.get("byteOffset", 0)).reshape(-1, c)
    uv, P = ac(p["attributes"]["TEXCOORD_0"], 2), ac(p["attributes"]["POSITION"], 3)
    I = ac(p["indices"], 3, {5123: np.uint16, 5125: np.uint32}[j["accessors"][p["indices"]]["componentType"]]).astype(int)
    uv, P = np.c_[uv[:, 0], 1 - uv[:, 1]].astype(float), np.c_[P[:, 0], -P[:, 2], P[:, 1]]
    A_ = cKDTree(np.vstack([P[np.roll(I, -r, 1)].reshape(-1, 9) for r in range(3)]))
    U = np.vstack([uv[np.roll(I, -r, 1)] for r in range(3)]).reshape(-1, 3, 2)
    fora = 0
    for q in Q:
        d, k = A_.query(q.V[q.F].reshape(-1, 9))
        bom = d < 1e-4                                       # meia dúzia de triângulos soltos pode não ter ido para o ficheiro
        q.F, q.UV, fora = q.F[bom], U[k[bom]], fora + (~bom).sum()
    assert fora < 8 and len(I) == sum(len(q.F) for q in Q), f"a malha refeita não é a do .glb ({fora} triângulos fora do sítio): corra modelo.py primeiro"


def campos(versoes, pecas=None, info=None):
    import bpy  # noqa: F401
    import modelo                                            # antes de `forma`, que põe outras pastas no caminho
    import forma
    import limpa
    if pecas is None:
        pecas, info = forma.montar()
        diz("peças pesadas prontas")
    for v in versoes:
        modelo.limpar()
        Q = limpa.montar(pecas, info, v)
        _uv_do_glb(_ficheiro(v), Q)
        ob = modelo.corpo(Q, modelo.armadura())
        TSN = modelo.tangentes(ob, Q)
        c = _campos(Q, pecas, info, TSN, PINTA)
        TRAB.mkdir(parents=True, exist_ok=True)
        np.savez(TRAB / f"campos_{v}.npz", **c)
        (TRAB / f"campos_{v}.txt").write_text(_marca(v))
        diz(v, "campos guardados", len(c["iy"]), "pontos")


def _campos(Q, pecas, info, TSN, px):
    import assar as AS
    import campo as C
    import limpa as LI
    from scipy.ndimage import gaussian_filter, map_coordinates
    from scipy.spatial import cKDTree
    un = AS.un
    unicas = [p for p in Q if p.par is None]
    D = {p.nome: p for p in pecas}
    U = np.vstack([p.UV for p in unicas])
    qual = np.concatenate([np.full(len(p.F), i) for i, p in enumerate(unicas)])
    inic = np.cumsum([0] + [len(p.F) for p in unicas])
    dono, B, _ = AS.raster(U, px)
    # triângulos mais finos do que um texel: guardam o seu sítio na margem, senão apanham a cor da ilha do lado
    poucos = np.where(np.bincount(dono[dono >= 0], minlength=len(U)) < 6)[0]
    w = np.array([(i, j, 12 - i - j) for i in range(13) for j in range(13 - i)]) / 12
    for f in poucos:
        x, y = np.clip((w @ U[f] * px).astype(int), 0, px - 1).T
        v = dono[y, x] < 0
        dono[y[v], x[v]], B[y[v], x[v]] = f, w[v]
    diz("  triângulos finos com sítio guardado:", len(poucos))
    iy, ix = np.where(dono >= 0)
    k, b = dono[iy, ix], B[iy, ix].astype(float)
    pc, n = qual[k], len(k)
    canto = np.vstack([p.V[p.F] for p in unicas])
    P = np.einsum("nk,nki->ni", b, canto[k])
    Tn, Sg, Nn = (np.concatenate([t[j] for t in TSN]) for j in range(3))
    N = un(np.einsum("nk,nki->ni", b, Nn[k]))
    t = np.einsum("nk,nki->ni", b, Tn[k])
    t = un(t - N * (t * N).sum(1, keepdims=True))
    X, nh = P.copy(), N.copy()
    loc, tela = np.zeros((n, 3)), np.zeros((n, 3))
    cav, dente, ao_longo, junta, tom = np.zeros(n), np.zeros(n), np.zeros(n), np.full(n, .5), np.zeros(n)
    # pano simulado
    m_, n_ = info.vivo.shape
    gy, gx = np.meshgrid(np.linspace(0, m_ - 1, m_ * 3), np.linspace(0, n_ - 1, n_ * 3), indexing="ij")
    GP = np.stack([map_coordinates(info.pano[..., i], [gy, gx], order=3, mode="nearest") for i in range(3)], -1)
    GN = un(np.cross(np.gradient(GP, axis=1), np.gradient(GP, axis=0)))
    GC = np.zeros(GP.shape[:2])                              # dobras: + na cova, - na crista
    for sg, w in ((3, .5), (8, .5)):
        d = ((np.stack([gaussian_filter(GP[..., i], sg, mode="nearest") for i in range(3)], -1) - GP) * GN).sum(-1)
        GC += w * np.clip(d / (np.percentile(np.abs(d), 92) + 1e-9), -1.5, 1.5)
    # pontos das outras peças, para saber onde um osso assenta noutro (em grupos: os carpos são um só)
    rg = np.random.default_rng(1)
    nuvem = [(a, a.V[rg.choice(len(a.V), min(len(a.V), 2500), replace=False)]) for a in pecas if a.mat in ("osso", "chifre")]
    for i, p in enumerate(unicas):
        q = np.where(pc == i)[0]
        if not len(q):
            continue
        if p.mat == "mortalha":
            uv = np.einsum("nk,nki->ni", b[q], p.uv[p.F][k[q] - inic[i]])
            c = [uv[:, 1] / 1.55 * (m_ * 3 - 1), uv[:, 0] / 2.30 * (n_ * 3 - 1)]
            h = np.stack([map_coordinates(GN[..., j], c, order=1) for j in range(3)], 1)
            sinal = np.sign((h * N[q]).sum(1) + 1e-9)
            nh[q] = un(h * sinal[:, None])
            cav[q] = map_coordinates(GC, c, order=1) * sinal
            tela[q, :2] = uv
            tela[q, 2] = map_coordinates(info.vivo, [uv[:, 1] / 1.55 * (m_ - 1), uv[:, 0] / 2.30 * (n_ - 1)], order=1)
            continue
        if not p.alto:
            continue
        A_ = [D[a] for a in p.alto]
        V, F = LI.junta(*[(a.V, a.F) for a in A_])
        f, w, x = AS.procura(V, F, P[q], N[q], None, .05)
        ponto = lambda Y: np.einsum("nk,nk...->n...", w, Y[F[f]])  # noqa: E731, B023
        X[q] = x
        nh[q] = un(ponto(np.vstack([C.normais(a.V, a.F) for a in A_])))
        loc[q] = ponto(np.vstack([a.loc for a in A_]))
        cav[q], dente[q] = (ponto(np.concatenate([getattr(a, c) for a in A_])) for c in ("cav", "dente"))
        qa = np.searchsorted(np.cumsum([len(a.F) for a in A_]), f, side="right")
        tom[q] = np.array([a.tom for a in A_])[qa]
        for ia, a in enumerate(A_):                          # ao longo do osso, de 0 a 1
            s = q[qa == ia]
            if a.eixo is None or not len(s):
                continue
            e = np.asarray(a.eixo, float)
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(e, axis=0), axis=1))]
            cc = np.linspace(0, L[-1], 200)
            pts = np.stack([np.interp(cc, L, e[:, j]) for j in range(3)], 1)
            ao_longo[s] = cKDTree(pts).query(X[s])[1] / 199
        outras = [Y for a, Y in nuvem if a.nome not in p.alto]
        junta[q] = np.minimum(cKDTree(np.vstack(outras)).query(X[q])[0], .5)
    diz("  pontos achados", n)
    ao = {}
    for nome, d in (("ao1", .07), ("ao2", .30), ("ao3", 1.4)):
        ao[nome] = _oclusao(Q, px, d, 40)[iy, ix]
    _, verde = AS.luzes_do_modelo(Q, info, px, 24)
    diz("  oclusão pronta")
    f32 = lambda x: np.asarray(x, np.float32)  # noqa: E731
    r = dict(iy=iy.astype(np.int16), ix=ix.astype(np.int16), pc=pc.astype(np.int16), nomes=np.array([p.nome for p in unicas]), grupos=np.array([p.grupo for p in unicas]), mats=np.array([p.mat for p in unicas]),
             P=f32(P), X=f32(X), N=f32(N), nh=f32(nh), T=f32(t), S=f32(Sg[k][:, 0]), loc=f32(loc), tela=f32(tela), cav=f32(cav), dente=f32(dente), eixo=f32(ao_longo), junta=f32(junta), tom=f32(tom), verde=f32(verde[iy, ix]),
             olho=f32(info.olho), olhar=f32(info.olhar), chifre=f32(info.chifre), crista=f32(info.crista), vertebras=f32(info.vertebras), aro=f32(info.aro), corrente=f32(info.corrente),
             voltas=f32(info.voltas), pontas=np.array([[len(p)] for p in info.pontas]), ponta_1=f32(info.pontas[0]), ponta_2=f32(info.pontas[1]), px=px)
    return r | {a: f32(x) for a, x in ao.items()}


def _oclusao(Q, px, dist, am):
    """Oclusão do próprio modelo até `dist` metros."""
    import assar as AS
    import bpy
    o, _ = AS._cena_de(Q)
    m = bpy.data.materials.new("_b")
    m.use_nodes = True
    for x in bpy.data.objects:
        x.data.materials.append(m)
    im = bpy.data.images.new("_ao", px, px, alpha=False, float_buffer=True)
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = im
    m.node_tree.nodes.active = t
    s = bpy.context.scene
    s.render.engine, s.cycles.device, s.cycles.samples = "CYCLES", "CPU", am
    s.render.threads_mode, s.render.threads = "FIXED", 3
    s.world = bpy.data.worlds.new("_w")
    s.world.light_settings.distance = dist
    s.render.bake.margin = 0
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type="AO", use_clear=True)
    a = np.empty(px * px * 4, np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(px, px, 4)[..., 0].astype(float)


# ==========================================================================
# 2. Pintura e imagens
# ==========================================================================
def _reduz(X, k, normal=False):
    if k == 1:
        return X
    n = X.shape[0] // k
    Y = X.reshape(n, k, n, k, -1).mean((1, 3))
    if normal:
        v = Y * 2 - 1
        Y = v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5
    return Y


def pintar(versoes):
    """Grava em TRAB/mapas_<versão> as quatro imagens do .glb e as duas só do .fbx (aspereza e metal em cinzento)."""
    from PIL import Image
    for v in versoes:
        assert _servem(v), f"faltam os campos da {v}: corra materiais.py sem argumentos"
        with np.load(TRAB / f"campos_{v}.npz", allow_pickle=False) as z:
            F = {k: z[k] for k in z.files}
        M = dict(zip(("cor", "normal", "orm", "emissao"), pintura.pintar(F, diz)))
        k = PINTA // LADO[v]
        p = TRAB / f"mapas_{v}"
        p.mkdir(parents=True, exist_ok=True)

        def guarda(nome, X, srgb, q):
            X = np.clip(X, 0, 1)
            if srgb:
                X = np.where(X <= .0031308, X * 12.92, 1.055 * X ** (1 / 2.4) - .055)
            Image.fromarray((X[::-1] * 255 + .5).astype(np.uint8)).save(p / f"besta_{nome}.jpg", quality=q, subsampling=0, optimize=True)
        for n, X in M.items():
            X = M[n] = _reduz(X, k, n == "normal")
            guarda(n, X, n in ("cor", "emissao"), QUALI[v][n])
        guarda("fbx_rugosidade", M["orm"][..., 1], False, 80)
        guarda("fbx_metal", M["orm"][..., 2], False, 80)
        diz(v, "mapas:", {f.stem[6:]: f"{f.stat().st_size // 1024} KB" for f in sorted(p.glob("*.jpg"))})


# ==========================================================================
# 3. Trocar as imagens dentro dos ficheiros prontos: malha, ossos e acções ficam como estão
# ==========================================================================
def imagens_do_glb(f):
    """{cor, normal, orm, emissao: bytes} do material do .glb."""
    j, b = _le_glb(f)
    m = j["materials"][0]
    p, out = m["pbrMetallicRoughness"], {}
    for k, t in (("cor", p["baseColorTexture"]), ("orm", p["metallicRoughnessTexture"]), ("normal", m["normalTexture"]), ("emissao", m["emissiveTexture"])):
        v = j["bufferViews"][j["images"][j["textures"][t["index"]]["source"]]["bufferView"]]
        a = v.get("byteOffset", 0)
        out[k] = b[a:a + v["byteLength"]]
    return out


def _trocar_glb(dados, nova):
    n = struct.unpack("<I", dados[12:16])[0]
    j, bin_ = json.loads(dados[20:20 + n]), dados[28 + n:]
    m = j["materials"][0]
    p, papel = m["pbrMetallicRoughness"], {}
    for k, t in (("cor", p.get("baseColorTexture")), ("orm", p.get("metallicRoughnessTexture")), ("normal", m.get("normalTexture")), ("emissao", m.get("emissiveTexture"))):
        im = j["images"][j["textures"][t["index"]]["source"]]
        papel[im["bufferView"]], im["mimeType"] = k, "image/jpeg"
    assert len(j["materials"]) == 1 and sorted(papel.values()) == ["cor", "emissao", "normal", "orm"], f"esperava um material com quatro imagens, achei {papel}"
    m.setdefault("extensions", {})["KHR_materials_emissive_strength"] = {"emissiveStrength": FORCA}
    out, vs = bytearray(), j["bufferViews"]
    for i in sorted(range(len(vs)), key=lambda i: vs[i].get("byteOffset", 0)):
        a = vs[i].get("byteOffset", 0)
        b = nova(papel[i]) if i in papel else bin_[a:a + vs[i]["byteLength"]]
        out += b"\0" * (-len(out) % 4)
        vs[i]["byteOffset"], vs[i]["byteLength"] = len(out), len(b)
        out += b
    j["buffers"][0]["byteLength"] = len(out)
    out += b"\0" * (-len(out) % 4)
    t = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
    t += b" " * (-len(t) % 4)
    return struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(out)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(out), b"BIN\0") + bytes(out)


def _trocar_fbx(dados, nova):
    """FBX binário: muda o Content de cada Video e refaz os endereços dos blocos. `nova` = None devolve o ficheiro igual (prova da leitura)."""
    versao = struct.unpack("<I", dados[23:27])[0]
    fmt, tam = ("<QQQB", 25) if versao >= 7500 else ("<IIIB", 13)
    achadas = []

    def no(pos, base, dono):
        fim, nprop, lprop, ln = struct.unpack(fmt, dados[pos:pos + tam])
        if fim == 0:
            return dados[pos:pos + tam], pos + tam
        nome = dados[pos + tam:pos + tam + ln]
        p0 = pos + tam + ln
        prop, q = dados[p0:p0 + lprop], p0 + lprop
        if nome == b"Video":
            dono, k = [""], q                                 # o nome da imagem está num nó irmão do Content
            while k < fim:
                f2, _, _, l2 = struct.unpack(fmt, dados[k:k + tam])
                if f2 == 0:
                    break
                if dados[k + tam:k + tam + l2] in (b"RelativeFilename", b"Filename"):
                    r = k + tam + l2
                    dono[0] = dados[r + 5:r + 5 + struct.unpack("<I", dados[r + 1:r + 5])[0]].decode("utf-8", "replace").replace("\\", "/").split("/")[-1] or dono[0]
                k = f2
        elif nome == b"Content" and dono and prop[:1] == b"R" and lprop > 5:
            papel = dono[0].rsplit(".", 1)[0].removeprefix("besta_")
            achadas.append(papel)
            if nova:
                b = nova(papel)
                prop = b"R" + struct.pack("<I", len(b)) + b
        corpo, ini = bytearray(), base + tam + ln + len(prop)
        while q < fim:
            b, q = no(q, ini + len(corpo), dono)
            corpo += b
        return struct.pack(fmt, ini + len(corpo), nprop, len(prop), ln) + nome + prop + bytes(corpo), fim

    out, pos = bytearray(dados[:27]), 27
    while True:
        nulo = struct.unpack(fmt, dados[pos:pos + tam])[0] == 0
        b, pos = no(pos, len(out), None)
        out += b
        if nulo:
            break
    out += dados[pos:pos + 20]                               # rodapé: marca, zeros até múltiplo de 16, versão, 120 zeros e marca final
    out += b"\0" * (16 - len(out) % 16) + dados[-140:]
    return bytes(out), sorted(achadas)


FBX_TEM = ["cor", "emissao", "fbx_metal", "fbx_rugosidade", "normal"]


def trocar(versoes):
    for v in versoes:
        pasta = TRAB / f"mapas_{v}"
        nova = lambda papel: (pasta / f"besta_{papel}.jpg").read_bytes()  # noqa: E731, B023
        for f in (_ficheiro(v), _ficheiro(v).with_suffix(".fbx")):
            dados = f.read_bytes()
            if f.suffix == ".glb":
                novo = _trocar_glb(dados, nova)
            else:
                igual, tem = _trocar_fbx(dados, None)
                if tem != FBX_TEM:
                    _fbx_de_raiz(v, f, dados)
                    dados = f.read_bytes()
                    igual, tem = _trocar_fbx(dados, None)
                assert igual == dados and tem == FBX_TEM, f"{f.name}: FBX com formato inesperado {tem}; nada foi mudado"
                novo = _trocar_fbx(dados, nova)[0]
            tmp = f.with_name(f.name + ".tmp")
            tmp.write_bytes(novo)
            tmp.replace(f)
            sujo = [x.decode() for x in (b"/%s/" % p for p in (b"home", b"tmp", b"root")) if x in novo]
            diz(f"{f.name}: {len(dados) // 1024} -> {len(novo) // 1024} KB", f"CAMINHO DE MÁQUINA {sujo}" if sujo else "")


def _fbx_de_raiz(v, f, dados):
    """Só na primeira vez: o .fbx antigo não tinha lugar para a aspereza nem para o metal. Volta a exportá-lo da mesma malha."""
    assert b"AnimationStack" not in dados or b"AnimCurve" not in dados, f"{f.name} já tem acções e não tem as cinco imagens: exporte-o com modelo.exportar_fbx(nome, animacoes=True)"
    import modelo
    import forma
    import limpa
    pecas, info = forma.montar()
    modelo.limpar()
    Q = limpa.montar(pecas, info, v)
    _uv_do_glb(_ficheiro(v), Q)
    ob = modelo.corpo(Q, modelo.armadura())
    ob.data.materials.append(modelo.material_de(TRAB / f"mapas_{v}", True))
    modelo.exportar_fbx(f.stem)
    diz(f.name, "refeito da mesma malha")


def tudo(versoes=("cheia", "leve"), pecas=None, info=None):
    falta = [v for v in versoes if pecas is not None or not _servem(v)]
    if falta:
        campos(falta, pecas, info)
    pintar(versoes)
    trocar(versoes)


if __name__ == "__main__":
    a = sys.argv[1:]
    vs = [v for v in ("cheia", "leve") if v in a] or ["cheia", "leve"]
    passos = [p for p in a if p in ("campos", "pintar", "trocar")]
    if set(a) - set(vs) - set(passos):
        raise SystemExit(__doc__)
    for p in passos or ["tudo"]:
        globals()[p](vs)
