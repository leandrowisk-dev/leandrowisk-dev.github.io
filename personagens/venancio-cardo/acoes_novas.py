"""
Ações novas do Venâncio, em lote, sem tocar nas 10 aprovadas nem nos .glb/.fbx atuais.

    VENANCIO_GLB=/caminho/rascunho.glb VENANCIO_BLEND=/caminho/cena.blend python3 modelo.py   # uma vez: a cena pronta (~14 min)
        (com VENANCIO_GLB nada do personagem é regravado; sem ele o modelo.py refaz os .glb/.fbx aprovados)
    python3 acoes_novas.py <cena.blend> [ação ...] [--medir] [--saida acoes/venancio_acoes.glb]
    python3 acoes_novas.py anexar <base.glb> <acoes.glb> <saida.glb> [ação ...]   # sem Blender: cola as ações num .glb
    python3 acoes_novas.py medir-kits <acoes.glb> [ação ...] [--niveis 0,1,3,6] [--passo 1]

A saída tem o esqueleto do kits/glb/corpo.glb (mesmos nós, mesma pele, mesmos números) e as ações, sem malha.
Pedir só uma ação troca essa e conserva as outras que já estão no arquivo de saída.

ESCREVER UMA AÇÃO
1. Uma função `def nome(ator)` devolve `montar(ator, N, canal=[(quadro, valor), ...])`. Quadro = segundo × 30 + 1 e pode ser
   quebrado. Os canais são os de `animacao.canais` (q, qr, Spine.., E, D, T/G/a/modo, mE/mEy/mEx, dE...) e mais estes:
     punho   0..1  mão esquerda fechada de verdade (dE sozinho só segura o terço)
     segue   0..1  mão esquerda presa ao tronco: acompanha o peito em vez de ficar parada no mundo
     manga   0..1  antebraço esquerdo girado por dentro da manga para a boca dela cair para baixo quando a palma vira para cima
     haste   0..1  mão esquerda fechada no cajado, 17 cm abaixo da direita
     vao           metros entre as duas mãos na haste (0,17)
     chapa   0..1  a mão gira a haste até a lâmina larga (pá, gadanha) olhar para onde a cabeça da arma vai: bate de chapa
     giro, anda    o corpo inteiro (menos os pés) gira em graus e se desloca (dx, dy); para a volta do attack_3
     fio     0..1  o fio do terço fica no pulso mesmo com a mão fechada (o punho erguido não o segura por dentro)
   A mão direita não pede pulso nem cotovelo: `braco_do_cajado` escolhe, para a ação inteira, como a mão gira em volta da
   haste e para onde o cotovelo aponta, de modo que o punho dobre o mínimo.
2. Uma linha em NOVAS: função, segundo do efeito, de onde ele sai, segundo em que dá para cancelar, emenda e pano. Opcionais:
   `vem` (ação, quadro) começa na pose de outra, para encadear; `cabeca` alivia o giro da cabeça; `giro` é a parte da volta do
   corpo que a saia sente; `terco` muda a mola do fio.

CICLO DE ARMA CURTA (os *_light-loop): a mão direita não segue o cajado. `guarda_curta` diz onde está a pega (`P`), para onde a arma
aponta (`vara`: azimute para a direita dele e altura, em graus) e o giro do cotovelo (`sw`); `_curto_do_ciclo` troca o tronco e os braços de
um ciclo do animacao.py, deixa pés e quadril, e `braco_da_vara` põe o braço. Nos tiros da varinha o braço diz-se pela anatomia: `braco` =
(azimute e altura da linha ombro-punho, dobra do cotovelo, giro do cotovelo para fora). Na NOVAS: `curta`, `ciclo`, `vel` (m/s) e `como`
(o ciclo de onde vem o ajuste do pano).

AÇÃO PARCIAL (`mascara` na NOVAS = raízes dos ossos que entram): toca por cima de um ciclo. O que não é da máscara fica no parado, ou no
ciclo `sobre`; `de` copia ossos de outra parcial. Tudo o que ela mexe tem de pender do Spine2, para valer em qualquer fase do passo.
Com `sobre` e sem `de`, começa e acaba no quadro 1 desse ciclo. `fim`: duração em segundos quando ela não cai num quadro.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import struct
import sys
import tempfile
import time

AQUI = pathlib.Path(__file__).resolve().parent
SAIDA = AQUI / "acoes" / "venancio_acoes.glb"
P = "mixamorig:"
FPS = 30


# ==========================================================================
# 1. .glb sem Blender: ler, enxertar ações, gravar
# ==========================================================================
TAM = {5121: 1, 5123: 2, 5125: 4, 5126: 4, 5120: 1, 5122: 2}
NUM = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def ler_glb(caminho):
    b = pathlib.Path(caminho).read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[20 + n + 8:]


def gravar_glb(caminho, j, blob):
    blob += b"\0" * (-len(blob) % 4)
    j["buffers"] = [{"byteLength": len(blob)}]
    t = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
    t += b" " * (-len(t) % 4)
    caminho = pathlib.Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(blob)) + struct.pack("<II", len(t), 0x4E4F534A) + t
                        + struct.pack("<II", len(blob), 0x004E4942) + blob)


def bytes_do_acessor(j, blob, i):
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    t = TAM[a["componentType"]] * NUM[a["type"]]
    ini, passo = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", t)
    if passo == t:
        return blob[ini:ini + t * a["count"]]
    return b"".join(blob[ini + k * passo:ini + k * passo + t] for k in range(a["count"]))


def matriz(j, blob, i):
    """Acessor como numpy (n, componentes)."""
    import numpy as np
    a = j["accessors"][i]
    dt = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32, 5120: np.int8, 5122: np.int16}[a["componentType"]]
    m = np.frombuffer(bytes_do_acessor(j, blob, i), dt).reshape(a["count"], NUM[a["type"]])
    return m / np.iinfo(dt).max if a.get("normalized") else m


class Bloco:
    """Junta acessores num buffer novo, sem repetir listas iguais."""

    def __init__(self, j, blob=b""):
        self.j, self.blob, self.feitos = j, bytearray(blob), {}

    def por(self, origem, blob, i):
        a = {k: v for k, v in origem["accessors"][i].items() if k not in ("bufferView", "byteOffset", "name")}
        dados = bytes_do_acessor(origem, blob, i)
        chave = (dados, json.dumps(a, sort_keys=True))
        if chave not in self.feitos:
            self.blob += b"\0" * (-len(self.blob) % 4)
            self.j.setdefault("bufferViews", []).append({"buffer": 0, "byteOffset": len(self.blob), "byteLength": len(dados)})
            self.blob += dados
            a["bufferView"] = len(self.j["bufferViews"]) - 1
            self.j.setdefault("accessors", []).append(a)
            self.feitos[chave] = len(self.j["accessors"]) - 1
        return self.feitos[chave]

    def acao(self, origem, blob, an):
        """Copia a animação `an`, ligando os canais aos nós de mesmo nome."""
        aqui = {n.get("name"): i for i, n in enumerate(self.j["nodes"])}
        canais, samplers = [], []
        for c in an["channels"]:
            nome = origem["nodes"][c["target"]["node"]]["name"]
            if nome not in aqui:
                raise SystemExit(f"o esqueleto de destino não tem o osso {nome}")
            s = origem["animations"][origem["animations"].index(an)]["samplers"][c["sampler"]]
            samplers.append(dict(input=self.por(origem, blob, s["input"]), output=self.por(origem, blob, s["output"]),
                                 interpolation=s.get("interpolation", "LINEAR")))
            canais.append({"sampler": len(samplers) - 1, "target": {"node": aqui[nome], "path": c["target"]["path"]}})
        self.j["animations"] = [a for a in self.j.get("animations", []) if a["name"] != an["name"]]
        self.j["animations"].append({"name": an["name"], "channels": canais, "samplers": samplers})


def anexar(base, acoes, saida, nomes=None):
    """`base` (qualquer .glb com os 91 ossos: cheio, leve, corpo.glb) + as ações de `acoes` -> `saida`. Casa por nome de osso;
    ação de mesmo nome é trocada. Malha, textura e as outras ações passam intactas."""
    j, blob = ler_glb(base)
    o, ob = ler_glb(acoes)
    b = Bloco(j, blob)
    for an in o["animations"]:
        if not nomes or an["name"] in nomes:
            b.acao(o, ob, an)
    gravar_glb(saida, j, bytes(b.blob))
    return [a["name"] for a in j["animations"]]


def so_esqueleto(corpo):
    """(json, Bloco) só com os nós, a pele e a cena de um corpo.glb: sem malha, textura nem ações."""
    o, ob = ler_glb(corpo)
    fora = {i for i, n in enumerate(o["nodes"]) if "mesh" in n}
    novo = {i: k for k, i in enumerate(i for i in range(len(o["nodes"])) if i not in fora)}
    nos = []
    for i, n in enumerate(o["nodes"]):
        if i in fora:
            continue
        n = dict(n)
        if "children" in n:
            n["children"] = [novo[c] for c in n["children"] if c in novo]
        nos.append(n)
    j = {"asset": {"version": "2.0", "generator": "acoes_novas.py"}, "scene": 0, "nodes": nos,
         "scenes": [{"name": "acoes", "nodes": [novo[n] for n in o["scenes"][0]["nodes"] if n in novo]}]}
    b = Bloco(j)
    pele = dict(o["skins"][0])
    pele["joints"] = [novo[n] for n in pele["joints"]]
    if "skeleton" in pele:
        pele["skeleton"] = novo[pele["skeleton"]]
    pele["inverseBindMatrices"] = b.por(o, ob, pele["inverseBindMatrices"])
    j["skins"] = [pele]
    return j, b


# ==========================================================================
# 2. O que falta ao animacao.py: punho fechado, mão presa ao tronco e o braço do cajado
# ==========================================================================
anim = arm = None          # animacao.py e o armature, depois de abrir()

# punho de verdade: graus somados ao descanso, por falange (Z negativo fecha)
PUNHO = {"Index": ((0, 4, -62), (0, 0, -84), (0, 0, -46)), "Middle": ((0, 0, -66), (0, 0, -84), (0, 0, -44)),
         "Ring": ((0, -2, -68), (0, 0, -82), (0, 0, -44)), "Pinky": ((0, -6, -68), (0, 0, -76), (0, 0, -42)),
         "Thumb": ((8, -30, 5), (-5, -5, 32), (-5, 0, 48))}


PUNHO_MAX = 28             # a mão esquerda não dobra mais que isto contra o antebraço (graus)


def braco_do_livro(ator, c, manga):
    """Mão esquerda: endireita o punho que passaria de PUNHO_MAX e acha o giro do antebraço (c.manga) que deixa a boca da
    manga para baixo. O giro some no pulso, coberto pela manga e pelo terço."""
    from mathutils import Matrix, Vector
    esq = ator.esq
    d = anim.Quadro()
    d.fk, d.quadril = c.fk, c.quadril
    W = esq.mundo(ator.resolver(d))
    K, A_ = esq.ik2(P + "LeftArm", P + "LeftForeArm", W, {}, c.mao_e.translation, c.polo_e, ponta_rot=c.mao_e.to_3x3(), torcao_inf=0.5)
    f, y = (A_ - K).normalized(), c.mao_e.to_3x3().col[1].copy()
    ang = math.degrees(y.angle(f))
    if ang > PUNHO_MAX:
        R = Matrix.Rotation(math.radians(ang - PUNHO_MAX), 3, y.cross(f).normalized()) @ c.mao_e.to_3x3()
        M = R.to_4x4()
        M.translation = c.mao_e.translation
        c.mao_e = M
        W = esq.mundo(ator.resolver(d))
        esq.ik2(P + "LeftArm", P + "LeftForeArm", W, {}, c.mao_e.translation, c.polo_e, ponta_rot=c.mao_e.to_3x3(), torcao_inf=0.5)
    x = W[P + "LeftForeArm"].to_3x3().col[0]                # para onde a manga cai (descanso: para baixo)
    baixo = Vector((0, 0, -1))
    baixo = baixo - f * baixo.dot(f)
    forca = min(1.0, baixo.length / 0.6)
    g = math.degrees(math.atan2(x.cross(baixo.normalized()).dot(f), x.dot(baixo.normalized()))) if baixo.length > 1e-4 else 0.0
    c.manga = max(-75.0, min(75.0, g)) * manga * forca


def resolver_com_manga(ator):
    """ator.resolver + o giro do antebraço dentro da manga (a mão não sai do lugar)."""
    from mathutils import Matrix
    antes = ator.resolver

    def resolver(c):
        b = antes(c)
        g = getattr(c, "manga", 0.0)
        if g:
            R = Matrix.Rotation(math.radians(g), 4, "Y")
            f, h = P + "LeftForeArm", P + "LeftHand"
            rel = ator.esq.rel[h]
            b[f] = b[f] @ R
            b[h] = rel.inverted() @ R.inverted() @ rel @ b[h]
        return b
    ator.resolver = resolver


def amaciar_capa(basis_q, passadas=3):
    """A mozeta é curta e bate na trava da mola quando o tronco estala: tira o tremor de um quadro (média 1-2-1)."""
    from mathutils import Quaternion
    for o in [o for o in basis_q[0] if o.startswith("sec_capa")]:
        qs = [b[o].to_quaternion() for b in basis_q]
        for i in range(1, len(qs)):
            qs[i].make_compatible(qs[i - 1])
        for _ in range(passadas):
            qs = [qs[0]] + [Quaternion([(a + 2 * b + c) / 4 for a, b, c in zip(*tr)]).normalized() for tr in zip(qs, qs[1:], qs[2:])] + [qs[-1]]
        for b, q in zip(basis_q, qs):
            b[o] = q.to_matrix().to_4x4()
    return basis_q


FEITAS, CURVAS, PRONTAS = {}, {}, {}      # nome -> quadros resolvidos, curvas de cada canal e poses finais (para emendar golpes)
EXTRAS = {"haste": 0.0, "vao": 0.17, "chapa": 0.0, "punho": 0.0, "segue": 0.0, "manga": 0.0, "fio": 0.0, "giro": 0.0, "anda": (0.0, 0.0)}


def bola(x, y, yaw):
    """Ponto do chão sob a bola do pé, para o tornozelo em (x, y) com a ponta virada `yaw` graus."""
    a = math.radians(yaw)
    return x + 0.144 * math.sin(a), y - 0.144 * math.cos(a)


def na_bola(b, yaw, lift=0.0, pitch=0.0):
    """Canal E/D de um pé que gira (pivô) sobre a bola `b`, sem ela sair do lugar."""
    a = math.radians(yaw)
    return b[0] - 0.144 * math.sin(a), b[1] + 0.144 * math.cos(a), lift, pitch, yaw


def montar(ator, N, nome=None, **canais):
    """Quadros de uma ação. `nome` com `vem` em NOVAS: o quadro 1 é a pose da ação anterior no quadro de emenda, em todos os
    canais. `giro` roda o corpo inteiro (tronco, braços e cajado; os pés não) em volta do eixo do corpo e `anda` o leva (dx, dy)."""
    from mathutils import Matrix, Vector
    C = anim.Curva
    fim = dict(anim.estado_guarda(ator), **EXTRAS)
    vem = NOVAS.get(nome, {}).get("vem")
    ini = {k: c(vem[1]) for k, c in curvas_de(ator, vem[0]).items()} if vem else fim
    chaves, alivio = {}, NOVAS.get(nome, {}).get("cabeca", 1.0)
    for k, v1 in fim.items():
        ks = list(canais.pop(k, None) or [])
        if k in ("Neck", "Head"):        # `cabeca` < 1: giro grande da cabeça faz a gola do escapulário furar a mozeta na nuca
            ks = [(q, tuple(b + (a - b) * alivio for a, b in zip(v, v1))) for q, v in ks]
        if not ks or ks[0][0] > 1:
            ks = [(1, ini[k])] + ks
        if ks[-1][0] < N + 1:
            ks.append((N + 1, v1))
        chaves[k] = [(q, tuple(v) if isinstance(v, (tuple, list, Vector)) else v) for q, v in ks]
    assert not canais or set(canais) <= {"alt"}, canais
    CURVAS[nome] = f = {k: C(ks) for k, ks in chaves.items()}
    quadros = anim.canais(ator, N, **{k: v for k, v in chaves.items() if k not in EXTRAS}, **canais)
    peito = P + "Spine1"

    def do_peito(c):
        d = anim.Quadro()
        d.fk, d.quadril = c.fk, c.quadril
        return ator.esq.mundo(ator.resolver(d), so=None)[peito]
    g0 = anim.quadro_guarda(ator)
    base = do_peito(g0).inverted()
    eixo = Vector((anim.QUADRIL_G.x, anim.QUADRIL_G.y, 0))
    for i, c in enumerate(quadros):
        q = i + 1
        k = f["punho"](q)
        if k > 0:
            for d, graus in PUNHO.items():
                for n, alvo in enumerate(graus, 1):
                    o = P + f"LeftHand{d}{n}"
                    c.fk[o] = tuple(A_ + (B_ - A_) * k for A_, B_ in zip(c.fk.get(o, (0, 0, 0)), alvo))
        k = f["segue"](q)
        if k > 0:
            D = do_peito(c) @ base
            R = Matrix.Identity(3).to_quaternion().slerp(D.to_quaternion(), k).to_matrix()
            M = (R @ c.mao_e.to_3x3()).to_4x4()
            M.translation = c.mao_e.translation.lerp(D @ c.mao_e.translation, k)
            c.mao_e = M
            c.polo_e = Vector(c.polo_e).lerp(R @ Vector(c.polo_e), k)
        k = f["haste"](q)
        if k > 0:
            _, pega, topo = ator.cajado_pontas(c.mao_d)
            M = anim.mao_na_haste(pega, topo - pega, -f["vao"](q), (-0.60, -0.80, 0.0))
            R = c.mao_e.to_quaternion().slerp(M.to_quaternion(), k).to_matrix().to_4x4()
            R.translation = c.mao_e.translation.lerp(M.translation, k)
            c.mao_e = R
        g, (dx, dy) = f["giro"](q), f["anda"](q)
        if g or dx or dy:
            R = Matrix.Rotation(math.radians(g), 3, "Z")
            M = Matrix.Translation(eixo + Vector((dx, dy, 0))) @ R.to_4x4() @ Matrix.Translation(-eixo)
            c.quadril = (M @ c.quadril[0], R @ c.quadril[1])
            c.mao_d, c.mao_e, c.polo_e = M @ c.mao_d, M @ c.mao_e, R @ Vector(c.polo_e)
        c.terco = (c.terco[0] * (1 - f["fio"](q)), c.terco[1])
        c.manga_k = f["manga"](q)
        braco_do_livro(ator, c, c.manga_k)
    if NOVAS[nome].get("mascara"):                         # parcial: o que não é da máscara vem do parado, e a arma com ele
        for c in quadros:
            c.volta = (0.0, 0.0)
        return quadros
    if chaves["chapa"] != [(1, 0.0), (N + 1, 0.0)]:        # para onde a cabeça da arma vai, quadro a quadro
        topos = [ator.cajado_pontas(c.mao_d)[2] for c in quadros]
        for i, c in enumerate(quadros):
            c.chapa = (f["chapa"](i + 1), topos[min(i + 1, N)] - topos[max(i - 1, 0)], NOVAS[nome].get("gume"))
    comeca = feita(ator, vem[0])[vem[1] - 1].volta if vem else (0.0, 0.0)
    return braco_do_cajado(ator, quadros, comeca=comeca)


def feita(ator, nome):
    if nome not in FEITAS:
        FEITAS[nome] = NOVAS[nome]["fn"](ator)
    return FEITAS[nome]


def curvas_de(ator, nome):
    feita(ator, nome)
    return CURVAS[nome]


def punho_graus(esq, W, lado):
    """(desvio para o lado do polegar/mínimo, flexão, torção) da mão contra o antebraço, em graus."""
    from mathutils import Vector
    f, h = P + lado + "ForeArm", P + lado + "Hand"
    r0 = esq.rel[h].to_3x3()
    d = r0.inverted() @ (W[f].inverted() @ W[h]).to_3x3()
    y = d @ Vector((0, 1, 0))
    q = d.to_quaternion()
    t = math.degrees(2 * math.atan2(q.y, q.w))
    return math.degrees(math.atan2(y.z, y.y)), math.degrees(math.atan2(y.x, math.hypot(y.y, y.z))), (t + 180) % 360 - 180


def braco_do_cajado(ator, quadros, giros=range(-120, 121, 10), polos=range(-60, 61, 12), comeca=(0.0, 0.0)):
    """Escolhe, para a ação inteira, o giro da mão em volta da haste e o do cotovelo em volta do eixo ombro-punho. A pega é um
    cilindro: girar a mão nela não mexe na mira do cajado. Programação dinâmica: custo do punho dobrado, do cotovelo alto ou
    colado no corpo, e da mudança brusca de um quadro ao outro. Acaba em zero (a guarda) e parte de `comeca`: zero, ou o giro em
    que o golpe anterior estava."""
    import numpy as np
    from mathutils import Matrix, Vector
    esq = ator.esq
    giros, polos = list(giros), list(polos)
    n, G, S = len(quadros), len(giros), len(polos)
    custo = np.zeros((n, G, S))
    guardas = []
    face0 = ator.H0.to_3x3().inverted() @ Vector((0, -1, 0))

    def fio0(graus):                 # para onde a lâmina da gadanha se estende na guarda: 0 = para a frente dele, 90 = para a direita
        return ator.H0.to_3x3().inverted() @ Vector((-math.sin(math.radians(graus)), -math.cos(math.radians(graus)), 0))
    for i, c in enumerate(quadros):
        d = anim.Quadro()
        d.fk, d.quadril = c.fk, c.quadril
        b0 = ator.resolver(d)
        W0 = esq.mundo(b0)
        pt, pega, tp = ator.cajado_pontas(c.mao_d)
        eixo = (tp - pt).normalized()
        ombro = W0[P + "RightArm"].translation
        polo0 = c.polo_d or (W0[P + "Spine2"].to_3x3() @ ator.polo_d_local)
        coluna = [W0[P + o].translation for o in ("Hips", "Spine1", "Spine2")]
        guardas.append((pega, eixo, ombro, Vector(polo0)))
        kc, rumo, gume = getattr(c, "chapa", (0.0, None, None))
        for g, gr in enumerate(giros):
            H = Matrix.Translation(pega) @ Matrix.Rotation(math.radians(gr), 4, eixo) @ Matrix.Translation(-pega) @ c.mao_d
            u = (H.translation - ombro).normalized()
            longe = max(0.0, (H.translation - ombro).length / 0.492 - 0.985)
            torta = 0.0
            if kc > 0:                    # graus entre a face da lâmina (à frente, na guarda) e o sentido da pancada
                face, r_ = H.to_3x3() @ (face0 if gume is None else fio0(gume)), rumo - eixo * rumo.dot(eixo)
                c_ = face.dot(r_.normalized()) if r_.length > 1e-4 else 1.0
                torta = kc * (math.degrees(math.acos(max(-1.0, min(1.0, abs(c_) if gume is None else c_)))) / 10) ** 2
            for s, sw in enumerate(polos):
                W, b = dict(W0), {}
                K, _ = esq.ik2(P + "RightArm", P + "RightForeArm", W, b, H.translation, Matrix.Rotation(math.radians(sw), 3, u) @ polo0,
                               ponta_rot=H.to_3x3(), torcao_inf=0.5)
                dv, fl, tr = punho_graus(esq, W, "Right")
                perto = min((K - (a + (b_ - a) * max(0.0, min(1.0, (K - a).dot(b_ - a) / (b_ - a).length_squared)))).length
                            for a, b_ in zip(coluna, coluna[1:]))
                custo[i, g, s] = ((max(0.0, abs(dv) - 15) / 14) ** 2 + (max(0.0, abs(fl) - 15) / 32) ** 2 + (max(0.0, abs(tr) - 22) / 15) ** 2
                                  + (max(0.0, abs(fl) - 52) / 5) ** 2 + (max(0.0, K.z - ombro.z + 0.06) / 0.05) ** 2 + (max(0.0, 0.24 - perto) / 0.04) ** 2 + (longe / 0.03) ** 2
                                  + (gr / 200) ** 2 + (sw / 110) ** 2 + torta)
    gi, po = np.array(giros, float), np.array(polos, float)
    passa = ((gi[:, None] - gi[None]) / 16) ** 2
    passo = ((po[:, None] - po[None]) / 13) ** 2
    zero = np.full((G, S), 1e9)
    zero[giros.index(0), polos.index(0)] = 0
    acum, volta = np.full((G, S), 1e9), []
    acum[int(abs(np.array(giros) - comeca[0]).argmin()), int(abs(np.array(polos) - comeca[1]).argmin())] = 0
    for i in range(1, n):
        t = acum[:, None, :, None] + passa[:, :, None, None] + passo[None, None]          # (g', g, s', s)
        t = t.transpose(1, 3, 0, 2).reshape(G, S, -1)
        k = t.argmin(2)
        volta.append(k)
        acum = np.take_along_axis(t, k[..., None], 2)[..., 0] + custo[i]
        if i == n - 1:
            acum = acum + zero
    g, s = np.unravel_index(int(acum.argmin()), acum.shape)
    trilha = [(g, s)]
    for k in reversed(volta):
        g, s = np.unravel_index(int(k[g, s]), (G, S))
        trilha.append((g, s))
    trilha.reverse()
    x = np.array([(gi[g], po[s]) for g, s in trilha])
    x[0] = comeca
    for _ in range(3):                                          # tira os degraus da grade
        y = x.copy()
        y[1:-1] = (x[:-2] + 2 * x[1:-1] + x[2:]) / 4
        x = y
    for (gr, sw), c, (pega, eixo, ombro, polo0) in zip(x, quadros, guardas):
        c.mao_d = Matrix.Translation(pega) @ Matrix.Rotation(math.radians(gr), 4, eixo) @ Matrix.Translation(-pega) @ c.mao_d
        c.polo_d = Matrix.Rotation(math.radians(sw), 3, (c.mao_d.translation - ombro).normalized()) @ polo0
        c.volta = (float(gr), float(sw))
    return quadros


# ==========================================================================
# 3. As ações
# ==========================================================================
def seg(s):
    """Quadro (pode ser quebrado) do segundo `s`."""
    return s * FPS + 1


def _bases(ator):
    from mathutils import Vector
    g = anim.estado_guarda(ator)
    Q = anim.QUADRIL_G
    return (lambda x, y, z: tuple(Q + Vector((x, y, z)))), Vector(g["G"]), Vector(g["a"]), anim.PE_G["Left"], anim.PE_G["Right"], \
        (lambda x, y, z: Vector(g["G"]) + Vector((x, y, z)))


def lamina(ator, N=30):
    """attack_blade (0,30 s): risca um nome no ar. O cajado recolhe atravessado diante do peito, com a cabeça para o ombro
    esquerdo, e abre de uma vez para a frente e para a direita, na horizontal, com um passo curto do pé direito. É um traço,
    não uma pancada: a haste não cai. A mão esquerda avança aberta diante do peito, de palma para
    baixo, a equilibrar o traço."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.30)
    passo = (-0.165, -0.190)
    return montar(
        ator, N, nome="attack_blade",
        q=[(3, d(0.014, 0.014, -0.012)), (6.5, d(0.034, 0.046, -0.030)), (ef, d(-0.014, -0.095, -0.050)), (12.5, d(-0.026, -0.128, -0.066)),
           (16.5, d(-0.024, -0.122, -0.060)), (22, d(-0.010, -0.048, -0.024)), (26, d(-0.002, -0.006, -0.008)), (29, d(0, 0, 0))],
        qr=[(3, (1, 0, 5)), (6.5, (0, -2, 15)), (7.2, (0, -2, 15)), (ef, (3, 1, -2)), (12.5, (4, 2, -9)), (17, (4, 2, -8)), (24, (1, 0, -1)), (28, (0, 0, 0))],
        Spine=[(3, (2, 3, 0)), (6.8, (3, 9, 0)), (ef + 0.2, (7, -4, 0)), (12.8, (8, -8, 0)), (17, (7, -7, 0)), (24, (2, -1, 0)), (28, (0, 0, 0))],
        Spine1=[(3.4, (1, 3, 0)), (7.2, (3, 9, 0)), (ef + 0.6, (6, -5, 0)), (13.2, (7, -9, 0)), (17.5, (6, -8, 0)), (25, (2, -1, 0)), (29, (0, 0, 0))],
        Spine2=[(3.8, (0, 2, 0)), (7.6, (1, 6, 0)), (ef + 0.9, (3, -4, 0)), (13.6, (4, -7, 0)), (18, (3, -6, 0)), (26, (1, 0, 0)), (29, (0, 0, 0))],
        Neck=[(7, (0, -9, 0)), (11, (-3, 3, 0)), (14, (-3, 6, 0)), (18, (-3, 5, 0)), (26, (0, 0, 0))],
        Head=[(4, (0, -7, 0)), (7, (-3, -24, 0)), (11, (-12, 6, 0)), (14, (-13, 17, 0)), (18, (-13, 15, 0)), (25, (-2, 2, 0)), (29, (0, 0, 0))],
        RightShoulder=[(6.8, (12, 0, 0)), (ef, (8, 0, 0)), (13, (-3, 0, -2)), (18, (-3, 0, -2)), (26, (0, 0, 0))],
        LeftShoulder=[(7, (2, 0, 1)), (ef + 1, (7, 0, 2)), (14, (8, 0, 3)), (18, (8, 0, 3)), (26, (0, 0, 0))],
        D=[(6, D0), (8.2, (-0.158, -0.090, 0.040, -8, -9)), (ef + 0.2, (*passo, 0.0, -6, -10)), (11.4, (*passo, 0.0, 0, -10)), (18, (*passo, 0.0, 0, -10)),
           (20.5, (-0.158, -0.110, 0.034, 8, -9)), (23.5, D0)],
        E=[(8, E0), (11, (*E0[:2], 0.005, 14, E0[4])), (13, (*E0[:2], 0.007, 18, E0[4])), (18, (*E0[:2], 0.006, 16, E0[4])), (23, E0)],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(1, G0), (3, g(0.045, -0.060, 0.050)), (5, (-0.270, -0.440, 1.185)), (6.5, (-0.180, -0.475, 1.180)), (7.3, (-0.180, -0.485, 1.175)), (8.8, (-0.310, -0.560, 1.145)),
           (ef, (-0.460, -0.555, 1.115)), (11.3, (-0.585, -0.440, 1.085)), (13, (-0.625, -0.365, 1.075)), (17, (-0.620, -0.370, 1.075)),
           (21, (-0.545, -0.350, 1.130)), (24, g(-0.01, -0.03, 0.040)), (26.5, G0), (N + 1, G0)],
        a=[(1, a0), (3, (0.28, -0.05, 0.95)), (6.5, (0.74, 0.02, 0.62)), (7.3, (0.76, -0.04, 0.60)), (8.8, (0.64, -0.68, 0.34)), (ef, (0.20, -0.96, 0.17)),
           (11.3, (-0.14, -0.98, 0.10)), (13, (-0.32, -0.94, 0.07)), (17, (-0.30, -0.95, 0.09)), (20, (-0.20, -0.80, 0.56)), (23, (-0.06, -0.22, 0.97)),
           (26.5, a0), (N + 1, a0)],
        # braço esquerdo preso ao peito (`segue`), em medidas da guarda: à frente do manto e da mozeta em todos os quadros
        segue=[(1, 1.0), (N + 1, 1.0)],
        mE=[(3.5, (0.170, -0.335, 1.085)), (7, (0.165, -0.350, 1.090)), (8.2, (0.140, -0.415, 1.120)), (ef + 0.6, (0.070, -0.490, 1.230)), (13.4, (0.010, -0.525, 1.330)), (17.5, (0.012, -0.520, 1.325)), (22.5, (0.110, -0.420, 1.160)), (28, anim.MAO_E_G[0])],
        mEy=[(7, (-0.75, -0.62, 0.05)), (ef + 0.6, (-0.30, -0.93, 0.25)), (13.4, (-0.15, -0.96, 0.20)), (17.5, (-0.15, -0.96, 0.16)), (23, (-0.60, -0.75, 0.0)), (28, anim.MAO_E_G[1])],
        mEx=[(7, (-0.50, 0.70, -0.10)), (ef + 0.6, (-0.30, -0.10, -0.93)), (13.4, (-0.15, -0.15, -0.96)), (17.5, (-0.15, -0.15, -0.96)), (23, (-0.55, 0.45, -0.50)), (28, anim.MAO_E_G[2])],
        dE=[(6, (1.8, 0, 0, 0)), (ef + 0.6, (0.60, 0.3, 0, 0)), (13.4, (0.35, 0.5, 0, 0)), (18, (0.50, 0.3, 0, 0)), (26, (anim.DEDOS_G, 0, 0, 0))],
        pE=[(6, (0.85, 0.05, -0.20)), (8, (0.65, 0.05, -0.70)), (ef + 0.6, (0.60, 0.0, -0.80)), (13.4, (0.55, 0.0, -0.85)), (17.5, (0.55, 0.0, -0.85)), (26, anim.POLO_E_G)],
    )


def estouro(ator, N=32):
    """burst (0,45 s): estende a mão esquerda para o morto, de palma para cima, como quem segura uma coisa pequena; começa a
    fechar devagar e, no 0,45 s, arranca: a mão vira punho e volta para junto do ombro, com o quadril e o peito girando para
    trás, e a direita empurra o cajado para a frente: uma puxa, a outra empurra. É o contrário do `cast`: lá a mão empurra e fica aberta, com o cajado a prumo. A ponteira não sai do chão."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.45)
    return montar(
        ator, N,
        q=[(3, d(0.0, 0.010, -0.010)), (8, d(0.018, -0.066, -0.014)), (12, d(0.020, -0.074, -0.017)), (ef, d(-0.020, 0.018, -0.028)), (16.5, d(-0.026, 0.030, -0.034)),
           (20, d(-0.024, 0.027, -0.031)), (26, d(-0.004, 0.004, -0.010)), (31, d(0, 0, 0))],
        qr=[(3, (0, 0, 3)), (8, (2, 0, -9)), (12, (2, 0, -10)), (ef + 0.2, (0, 0, 11)), (16.5, (0, 0, 13)), (20.5, (0, 0, 12)), (27, (0, 0, 1)), (31, (0, 0, 0))],
        Spine=[(3, (2, 1, 0)), (8.2, (0, -5, -1)), (12.2, (1, -5, -1)), (ef + 0.3, (2, 6, 2)), (16.8, (3, 8, 3)), (20.5, (3, 7, 3)), (27, (1, 1, 0)), (31, (0, 0, 0))],
        Spine1=[(3.4, (2, 1, 0)), (8.6, (0, -6, -1)), (12.4, (1, -7, -1)), (ef + 0.5, (3, 6, 2)), (17.1, (5, 8, 3)), (21, (4, 7, 3)), (28, (1, 1, 0)), (31, (0, 0, 0))],
        Spine2=[(3.8, (1, 1, 0)), (9, (0, -4, 0)), (12.6, (0, -5, 0)), (ef + 0.7, (2, 5, 1)), (17.4, (4, 6, 2)), (21.5, (3, 5, 2)), (28, (1, 0, 0)), (31, (0, 0, 0))],
        Neck=[(8, (-2, 4, 0)), (12, (-2, 5, 0)), (ef + 0.8, (2, -8, -2)), (21, (1, -7, -2)), (29, (0, 0, 0))],
        Head=[(8, (-3, 10, 0)), (12.4, (-3, 12, 0)), (ef + 0.8, (-2, -17, -3)), (17.8, (-8, -22, -4)), (21.5, (-6, -19, -3)), (29, (0, 0, 0))],
        LeftShoulder=[(4, (0, 0, 0)), (8.5, (14, 0, 2)), (12, (15, 0, 2)), (ef + 0.3, (-8, 0, 12)), (17, (-9, 0, 9)), (20.5, (-8, 0, 8)), (27, (0, 0, 0))],
        RightShoulder=[(8, (0, 0, 0)), (ef + 0.6, (8, 0, -4)), (20, (7, 0, -4)), (27, (0, 0, 0))],
        E=[(12, E0), (ef, (*E0[:3], 0, E0[4]))],
        G=[(2, G0), (8, g(0.030, 0.085, 0.0)), (12, g(0.030, 0.092, 0.0)), (ef, g(-0.070, -0.160, 0.0)), (16.5, g(-0.085, -0.190, 0.0)), (20.5, g(-0.080, -0.180, 0.0)), (27.5, G0)],
        mE=[(3.5, (0.200, -0.365, 1.098)), (8, (0.415, -0.610, 1.345)), (12, (0.435, -0.640, 1.360)), (13.2, (0.450, -0.500, 1.375)), (ef, (0.455, -0.235, 1.385)),
            (16.5, (0.445, -0.185, 1.335)), (19.5, (0.445, -0.190, 1.325)), (25, (0.300, -0.330, 1.130)), (31, anim.MAO_E_G[0])],
        mEy=[(3.5, (-0.50, -0.82, 0.04)), (8, (0.22, -0.95, 0.14)), (12, (0.22, -0.94, 0.20)), (ef, (0.05, -0.42, 0.90)), (20.5, (0.03, -0.42, 0.90)), (25, (-0.45, -0.80, 0.30)),
             (30, anim.MAO_E_G[1])],
        mEx=[(3.5, (-0.55, 0.65, 0.35)), (8, (-0.72, 0.05, 0.66)), (12, (-0.70, 0.08, 0.68)), (ef, (-0.72, 0.60, 0.32)), (20.5, (-0.72, 0.60, 0.32)), (25, (-0.55, 0.75, 0.25)),
             (30, anim.MAO_E_G[2])],
        dE=[(3, (1.2, 0.0, 0, 0)), (7, (0.10, 1.0, 0, 0)), (9, (0.15, 1.0, 0, 0)), (12.4, (0.80, 0.6, 0.2, 0)), (ef, (anim.DEDOS_G, 0, 0, 0))],
        punho=[(12.4, 0.0), (ef, 1.0), (21, 1.0), (26.5, 0.0)],
        manga=[(1, 0.0), (7, 0.8), (21, 0.8), (28, 0.0)],
        fio=[(5, 0.0), (9, 1.0), (20, 1.0), (24.5, 0.0)],
        trem=[(8, 0.0), (12, 3.0), (13.5, 0.0)],
        pE=[(3, anim.POLO_E_G), (8, (0.75, 0.25, -0.65)), (12, (0.75, 0.25, -0.65)), (ef, (0.65, 0.35, -0.65)), (20.5, (0.65, 0.35, -0.65)), (28, anim.POLO_E_G)],
    )


def ordem(ator, N=34):
    """order (0,35 s): endireita as costas (o único gesto em que ele fica alto), tira o cajado do chão e o deita para a frente,
    de braço estendido, com um aceno curto da cabeça. Segura parado: já foi obedecido. Os pés não saem do lugar e a mão
    esquerda nem larga o terço."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.35)
    return montar(
        ator, N,
        q=[(3, d(0.0, 0.010, -0.008)), (6.5, d(-0.006, 0.030, 0.006)), (ef, d(-0.008, -0.052, -0.008)), (13, d(-0.008, -0.060, -0.012)), (20, d(-0.008, -0.056, -0.010)),
           (27, d(-0.004, -0.012, -0.006)), (32, d(0, 0, 0))],
        qr=[(6.5, (-1, 0, -9)), (ef, (0, 0, 8)), (13, (0, 0, 10)), (20, (0, 0, 9)), (28, (0, 0, 1)), (32, (0, 0, 0))],
        Spine=[(3, (1, 0, 0)), (7, (-8, -3, 0)), (ef + 0.4, (-5, 3, 0)), (13.4, (-4, 4, 0)), (20, (-5, 4, 0)), (28, (-1, 1, 0)), (33, (0, 0, 0))],
        Spine1=[(3.4, (1, 0, 0)), (7.4, (-8, -4, 0)), (ef + 0.7, (-5, 3, 0)), (13.8, (-4, 4, 0)), (20.5, (-5, 4, 0)), (28.5, (-1, 1, 0)), (33, (0, 0, 0))],
        Spine2=[(3.8, (1, 0, 0)), (7.8, (-6, -3, 0)), (ef + 1, (-3, 3, 0)), (14, (-3, 4, 0)), (21, (-3, 4, 0)), (29, (0, 0, 0)), (33, (0, 0, 0))],
        Neck=[(7.6, (-5, 3, 0)), (ef + 1, (-4, -4, 0)), (21, (-5, -4, 0)), (30, (0, 0, 0))],
        Head=[(3, (2, 0, 0)), (7.6, (13, 7, 0)), (ef + 0.6, (19, -10, 0)), (15.5, (12, -12, 0)), (21, (12, -11, 0)), (30, (1, 0, 0)), (33, (0, 0, 0))],
        RightShoulder=[(7, (-6, 0, -8)), (ef, (14, 0, -2)), (21, (13, 0, -2)), (29, (0, 0, 0))],
        LeftShoulder=[(7, (-2, 0, 0)), (ef, (-5, 0, 0)), (21, (-5, 0, 0)), (30, (0, 0, 0))],
        E=[(8, E0), (13, (*E0[:3], 0, E0[4]))],
        D=[(9, D0), (12.5, (*D0[:3], 10, D0[4])), (20.5, (*D0[:3], 9, D0[4])), (26, D0)],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(1, G0), (3, g(0.004, 0.030, 0.030)), (6.5, g(0.0, 0.085, 0.115)), (8.6, (-0.445, -0.360, 1.290)), (ef, (-0.375, -0.620, 1.185)), (13, (-0.372, -0.640, 1.170)),
           (20, (-0.374, -0.632, 1.174)), (24, (-0.415, -0.500, 1.215)), (28, g(-0.004, -0.02, 0.022)), (30, G0), (N + 1, G0)],
        a=[(1, a0), (3, (-0.03, 0.05, 1.0)), (6.5, (-0.06, 0.24, 0.97)), (8.6, (-0.02, -0.28, 0.96)), (ef, (0.05, -0.87, 0.49)), (13, (0.06, -0.90, 0.43)),
           (16, (0.06, -0.885, 0.46)), (20, (0.06, -0.885, 0.46)), (24, (0.02, -0.48, 0.88)), (27.5, (-0.015, -0.05, 1.0)), (30, a0), (N + 1, a0)],
        segue=[(1, 1.0), (22, 1.0), (32, 0.0)],
    )


def rampa(q, a, b):
    t = min(1.0, max(0.0, (q - a) / (b - a)))
    return t * t * (3 - 2 * t)


def golpe_1(ator, N=27):
    """attack_1 (0,20 s): da direita para a esquerda, de cima do ombro direito em diagonal até a altura do peito. O quadril sai
    primeiro, depois o tronco, o braço e por fim o cajado, com um passo curto do pé esquerdo. Para com a cabeça do cajado toda
    à esquerda: é daí que sai o attack_2. A mão esquerda fecha-se no peito e puxa para o cinto, contra o golpe."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.20)
    bD, frente = bola(*D0[:2], D0[4]), (0.160, -0.165)
    return montar(
        ator, N, nome="attack_1",
        q=[(2.6, d(-0.022, 0.026, -0.020)), (4.0, d(-0.034, 0.042, -0.030)), (ef, d(0.012, -0.082, -0.058)), (9, d(0.026, -0.112, -0.078)), (11, d(0.026, -0.110, -0.074)),
           (15, d(0.025, -0.106, -0.070)), (20, d(0.006, -0.046, -0.026)), (24, d(0.0, -0.008, -0.008)), (N, d(0, 0, 0))],
        qr=[(3.6, (-2, 1, -20)), (4.2, (-2, 1, -20)), (6, (2, 0, 6)), (ef, (3, 0, 15)), (9, (3, -1, 23)), (15, (3, -1, 22)), (21, (1, 0, 5)), (26, (0, 0, 0))],
        Spine=[(4.2, (-3, -10, 0)), (ef, (6, 5, 0)), (9.2, (7, 11, 0)), (15, (7, 10, 0)), (22, (2, 2, 0)), (26, (0, 0, 0))],
        Spine1=[(4.6, (-3, -12, 0)), (ef + 0.3, (5, 5, 0)), (9.7, (7, 12, 0)), (15.5, (6, 11, 0)), (23, (2, 2, 0)), (N, (0, 0, 0))],
        Spine2=[(4.9, (-2, -9, 0)), (ef + 0.6, (3, 4, 0)), (10.2, (4, 9, 0)), (16, (3, 8, 0)), (23.5, (1, 1, 0)), (N, (0, 0, 0))],
        Neck=[(4.4, (0, 8, 0)), (ef, (-3, -3, 0)), (10, (-3, -9, 0)), (16, (-3, -8, 0)), (24, (0, 0, 0))],
        Head=[(4.4, (0, 20, 0)), (ef, (-9, -7, 0)), (10.3, (-10, -19, 0)), (16, (-10, -17, 0)), (24, (-1, -1, 0)), (N, (0, 0, 0))],
        RightShoulder=[(4.4, (-8, 0, -12)), (ef, (7, 0, 0)), (10, (8, 0, 0)), (16, (7, 0, 0)), (23, (0, 0, 0))],
        LeftShoulder=[(4.2, (8, 0, 3)), (10, (8, 0, 3)), (16, (7, 0, 3)), (24, (0, 0, 0))],
        E=[(2.8, E0), (5.0, (0.166, -0.110, 0.038, -8, 8)), (6.6, (*frente, 0.0, -5, 8)), (7.4, (*frente, 0.0, 0, 8)), (15.5, (*frente, 0.0, 0, 8)),
           (18, (0.160, -0.110, 0.034, 6, 8)), (20.5, E0)],
        D=[(3.6, D0), (ef, na_bola(bD, 6, 0, 16)), (9.5, na_bola(bD, 14, 0, 18)), (15.5, na_bola(bD, 13, 0, 17)), (22, D0)],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(1, G0), (3.0, (-0.505, -0.060, 1.360)), (4.1, (-0.500, 0.010, 1.430)), (5.2, (-0.530, -0.220, 1.410)), (6.1, (-0.460, -0.510, 1.230)), (ef, (-0.310, -0.630, 1.050)),
           (8, (-0.200, -0.710, 1.020)), (9.6, (-0.145, -0.735, 1.005)), (11, (-0.140, -0.735, 1.010)), (15, (-0.142, -0.730, 1.018)), (19, (-0.350, -0.560, 1.170)),
           (22, g(-0.01, -0.05, 0.050)), (25, G0), (N + 1, G0)],
        a=[(1, a0), (2.6, (-0.20, 0.25, 0.95)), (4.1, (-0.36, 0.50, 0.79)), (5.2, (-0.14, -0.12, 0.98)), (6.1, (-0.03, -0.84, 0.54)), (ef, (0.22, -0.96, 0.18)),
           (8, (0.68, -0.73, 0.04)), (9.6, (0.92, -0.37, 0.00)), (11, (0.95, -0.31, 0.01)), (15, (0.95, -0.31, 0.03)), (18.4, (0.60, -0.50, 0.62)), (21.5, (0.10, -0.20, 0.97)),
           (25, a0), (N + 1, a0)],
        # braço esquerdo preso ao peito (`segue`), em medidas da guarda: à frente do manto e da mozeta em todos os quadros
        segue=[(1, 1.0), (N + 1, 1.0)],
        mE=[(4.2, (0.170, -0.365, 1.140)), (ef, (0.215, -0.350, 1.135)), (9.8, (0.260, -0.335, 1.130)), (15, (0.258, -0.336, 1.128)), (21, (0.190, -0.340, 1.095)), (25.5, anim.MAO_E_G[0])],
        mEy=[(4.2, (-0.60, -0.75, 0.15)), (9.8, (-0.25, -0.95, 0.10)), (15, (-0.25, -0.95, 0.10)), (25.5, anim.MAO_E_G[1])],
        mEx=[(4.2, (-0.60, 0.70, 0.10)), (9.8, (-0.92, 0.28, 0.05)), (15, (-0.92, 0.28, 0.05)), (25.5, anim.MAO_E_G[2])],
        dE=[(24, (anim.DEDOS_G, 0, 0, 0))],
        pE=[(4.2, (0.80, 0.10, -0.40)), (9.8, (0.55, 0.0, -0.85)), (15, (0.55, 0.0, -0.85)), (24, anim.POLO_E_G)],
    )


def golpe_2(ator, N=29):
    """attack_2 (0,20 s): o revés, da esquerda para a direita, quase na horizontal e subindo um pouco. O corpo acaba de enrolar
    para a esquerda, o pé direito entra e o quadril abre para a direita; o pé esquerdo se recolhe para baixo do corpo. Para com
    o cajado aberto à direita e o peso já a caminho da volta do attack_3. A mão esquerda solta-se do cinto e espalma-se em baixo, à frente."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.20)
    frente, eixo_e = (-0.168, -0.185), (0.075, -0.185)
    return montar(
        ator, N, nome="attack_2",
        q=[(3.2, d(0.034, -0.082, -0.090)), (ef, d(-0.004, -0.108, -0.062)), (9.5, d(-0.026, -0.124, -0.070)), (15, d(-0.024, -0.120, -0.066)), (21, d(-0.010, -0.050, -0.026)),
           (26, d(0.0, -0.006, -0.008)), (N, d(0, 0, 0))],
        qr=[(3.2, (3, -1, 31)), (3.8, (3, -1, 31)), (ef, (3, 1, -8)), (9.5, (3, 2, -34)), (15, (3, 2, -33)), (22, (1, 0, -8)), (28, (0, 0, 0))],
        Spine=[(3.8, (6, 14, 0)), (ef + 0.1, (6, -3, 0)), (9.7, (4, -11, 0)), (15, (4, -10, 0)), (23, (2, -2, 0)), (28, (0, 0, 0))],
        Spine1=[(4.2, (6, 15, 0)), (ef + 0.4, (5, -2, 0)), (10.2, (3, -12, 0)), (15.5, (3, -11, 0)), (24, (1, -2, 0)), (N, (0, 0, 0))],
        Spine2=[(4.5, (3, 11, 0)), (ef + 0.7, (3, -1, 0)), (10.7, (1, -9, 0)), (16, (1, -8, 0)), (24.5, (1, -1, 0)), (N, (0, 0, 0))],
        Neck=[(4, (-3, -11, 0)), (ef, (-3, 0, 0)), (10.2, (-3, 9, 0)), (16, (-3, 8, 0)), (25, (0, 0, 0))],
        Head=[(4, (-10, -24, 0)), (ef, (-11, 3, 0)), (10.5, (-9, 24, 0)), (16, (-9, 22, 0)), (25, (-1, 2, 0)), (N, (0, 0, 0))],
        RightShoulder=[(3.8, (9, 0, 0)), (ef, (8, 0, 0)), (10, (4, 0, 3)), (16, (4, 0, 3)), (24, (0, 0, 0))],
        LeftShoulder=[(3.8, (7, 0, 3)), (ef, (2, 0, 1)), (10, (0, 0, 0)), (24, (0, 0, 0))],
        D=[(2.4, na_bola(bola(*D0[:2], D0[4]), 14, 0, 19)), (4.6, (-0.172, -0.080, 0.045, 6, 0)), (6.4, (*frente, 0.0, -6, -10)), (7.2, (*frente, 0.0, 0, -12)), (15, (*frente, 0.0, 0, -12)),
           (18.4, (-0.158, -0.085, 0.022, 2, -9)), (22, D0)],
        E=[(5.8, (0.160, -0.165, 0.0, 0, 8)), (8.2, (*na_bola((0.120, -0.250), -4)[:2], 0.022, 14, -4)), (10.4, na_bola(eixo_e, -14, 0, 12)), (15.5, na_bola(eixo_e, -14, 0, 12)),
           (21, na_bola(eixo_e, -10, 0, 8)), (23.2, (0.125, -0.040, 0.020, 2, 2)), (25.6, E0)],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(3.6, (-0.105, -0.705, 1.030)), (5.0, (-0.165, -0.722, 1.050)), (6.0, (-0.300, -0.695, 1.080)), (ef, (-0.445, -0.585, 1.110)), (8.2, (-0.575, -0.390, 1.140)),
           (9.8, (-0.600, -0.305, 1.165)), (11, (-0.603, -0.292, 1.170)), (15, (-0.601, -0.297, 1.168)), (19, (-0.580, -0.300, 1.200)), (21, (-0.540, -0.270, 1.205)), (23.4, g(-0.02, -0.03, 0.040)), (26.5, G0), (N + 1, G0)],
        a=[(3.6, (0.985, -0.12, 0.10)), (5.0, (0.91, -0.40, 0.08)), (6.0, (0.64, -0.765, 0.07)), (ef, (0.30, -0.95, 0.09)), (8.2, (-0.30, -0.94, 0.13)), (9.8, (-0.62, -0.765, 0.17)),
           (11, (-0.65, -0.74, 0.18)), (15, (-0.64, -0.745, 0.20)), (18.4, (-0.24, -0.80, 0.55)), (20.6, (0.04, -0.52, 0.85)), (23.2, (0.03, -0.15, 0.99)), (26.5, a0), (N + 1, a0)],
        # braço esquerdo preso ao peito (`segue`), em medidas da guarda: à frente do manto e da mozeta em todos os quadros
        segue=[(1, 1.0), (N + 1, 1.0)],
        mE=[(2, (0.240, -0.385, 1.185)), (3.6, (0.195, -0.455, 1.190)), (5, (0.200, -0.480, 1.170)), (6.3, (0.240, -0.475, 1.115)), (7.8, (0.290, -0.445, 1.045)), (9.4, (0.325, -0.425, 1.005)), (11, (0.322, -0.420, 1.010)), (15, (0.320, -0.418, 1.012)), (21.5, (0.225, -0.392, 1.060)), (27, anim.MAO_E_G[0])],
        mEy=[(3.6, (-0.30, -0.93, 0.05)), (9.4, (0.10, -0.95, -0.25)), (15, (0.10, -0.95, -0.25)), (22, (-0.55, -0.80, -0.15)), (27, anim.MAO_E_G[1])],
        mEx=[(3.6, (-0.88, 0.32, -0.15)), (9.4, (-0.15, 0.25, -0.95)), (15, (-0.15, 0.25, -0.95)), (22, (-0.50, 0.65, -0.45)), (27, anim.MAO_E_G[2])],
        dE=[(4, (anim.DEDOS_G, 0, 0, 0)), (9.4, (0.25, 0.7, 0, 0)), (15, (0.35, 0.5, 0, 0)), (25, (anim.DEDOS_G, 0, 0, 0))],
        pE=[(3.6, (0.60, 0.05, -0.75)), (9.4, (0.80, 0.20, -0.50)), (15, (0.80, 0.20, -0.50)), (25, anim.POLO_E_G)],
    )


def golpe_3(ator, N=36):
    """attack_3 (0,35 s), o mais forte: o embalo do attack_2 leva o corpo numa volta inteira para a direita, sobre a bola do pé
    esquerdo; a cabeça do cajado fica para trás na saída, sobe pelas costas e desce varrendo a frente da esquerda para a direita
    quando o pé direito crava adiante. A pose segura até o pano acabar de dar a volta. O braço
    esquerdo vai recolhido na volta e, no golpe, o cotovelo abre com o punho à ilharga."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.35)
    C = anim.Curva
    giro = [(1, 0.0), (3, -24.0), (5, -84.0), (8, -206.0), (ef, -332.0), (14, -360.0), (N + 1, -360.0)]
    anda = [(1, (0.0, 0.0)), (3.6, (0.045, -0.135)), (8.5, (0.045, -0.140)), (ef, (0.018, -0.190)), (13.5, (0.010, -0.215)), (19, (0.010, -0.205)), (26, (0.0, -0.030)), (31, (0.0, 0.0))]
    fg, fa = C(giro), C(anda)
    eixo_e, crava = (0.075, -0.185), (-0.180, -0.275)
    pe_e = [(1, na_bola(eixo_e, -14, 0, 12))]
    pe_d = [(1, (-0.168, -0.185, 0.0, 0, -12)), (2.6, (-0.168, -0.185, 0.0, 14, -14))]
    for i in range(6, 29):                                   # meio em meio quadro: o pivô e a volta do pé livre
        q = i / 2
        y, (cx, cy) = fg(q), fa(q)
        if q >= 3:
            pe_e.append((q, na_bola(eixo_e, -14 - 338 * y / -360, 0, 12 + 5 * min(1.0, (q - 3) / 2))))
        if 4 <= q <= 10.5:
            a = math.radians(y)
            k = min(1.0, (q - 3) / 2)
            x0, y0 = -0.200, 0.030
            pe_d.append((q, (cx + x0 * math.cos(a) - y0 * math.sin(a), cy + x0 * math.sin(a) + y0 * math.cos(a), 0.055 * k, 12 * k, -12 + 356 * y / 360)))
    pe_e += [(19, na_bola(eixo_e, -352, 0, 17)), (24.5, na_bola(eixo_e, -352, 0, 12)), (27, (0.120, -0.045, 0.026, 4, -352)), (29.5, (*E0[:4], -352)), (N + 1, (*E0[:4], -352))]
    pe_d += [(11.6, (*crava, 0.0, -4, -372)), (12.4, (*crava, 0.0, 0, -372)), (20, (*crava, 0.0, 0, -372)), (22.8, (-0.165, -0.150, 0.036, 6, -369)), (25.5, (*D0[:4], -368)), (N + 1, (*D0[:4], -368))]
    return montar(
        ator, N, nome="attack_3", giro=giro, anda=anda, E=pe_e, D=pe_d,
        q=[(3.4, d(0.0, -0.004, -0.082)), (7.5, d(0.0, 0.0, -0.040)), (ef, d(0.0, -0.010, -0.092)), (13.5, d(0.0, -0.014, -0.118)), (19, d(0.0, -0.012, -0.108)), (26, d(0, 0, -0.030)), (34, d(0, 0, 0))],
        qr=[(4, (4, 0, -16)), (8, (2, 0, -10)), (ef, (5, 1, -8)), (14, (6, 2, -22)), (19.5, (6, 2, -21)), (27, (2, 0, -5)), (34, (0, 0, 0))],
        Spine=[(4, (7, -2, 0)), (8, (4, 5, 0)), (ef + 0.2, (9, -4, 0)), (14, (9, -11, 0)), (19.5, (9, -10, 0)), (28, (3, -2, 0)), (35, (0, 0, 0))],
        Spine1=[(4.4, (6, 0, 0)), (8.4, (3, 6, 0)), (ef + 0.5, (8, -3, 0)), (14.4, (8, -11, 0)), (20, (8, -10, 0)), (29, (3, -2, 0)), (35, (0, 0, 0))],
        Spine2=[(4.8, (3, 2, 0)), (8.8, (1, 6, 0)), (ef + 0.8, (4, -2, 0)), (14.8, (4, -8, 0)), (20.5, (4, -7, 0)), (30, (1, -1, 0)), (36, (0, 0, 0))],
        Neck=[(4, (-2, -8, 0)), (8, (-2, -14, 0)), (ef, (-4, 2, 0)), (15, (-4, 9, 0)), (20.5, (-4, 8, 0)), (30, (0, 0, 0))],
        Head=[(4, (-6, -22, 0)), (8, (-6, -34, 0)), (ef, (-13, 6, 0)), (15, (-14, 22, 0)), (20.5, (-14, 20, 0)), (30, (-2, 2, 0)), (36, (0, 0, 0))],
        RightShoulder=[(4, (4, 0, 0)), (8, (2, 0, -8)), (ef, (8, 0, 0)), (14.5, (4, 0, 2)), (20, (4, 0, 2)), (29, (0, 0, 0))],
        LeftShoulder=[(5, (4, 0, 1)), (10, (4, 0, 1)), (14, (8, 0, 3)), (20, (8, 0, 3)), (29, (0, 0, 0))],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(3.6, (-0.545, -0.205, 1.135)), (6, (-0.490, -0.270, 1.210)), (8.4, (-0.500, -0.270, 1.290)), (10.2, (-0.530, -0.230, 1.230)), (ef, (-0.535, -0.225, 1.120)),
           (13.2, (-0.575, -0.165, 1.050)), (15, (-0.580, -0.150, 1.045)), (19.5, (-0.575, -0.160, 1.055)), (23.5, (-0.580, -0.260, 1.140)), (26, (-0.540, -0.240, 1.190)), (28.8, g(-0.02, -0.02, 0.035)), (32, G0), (N + 1, G0)],
        a=[(3.6, (-0.48, -0.87, 0.05)), (6, (-0.22, -0.97, 0.08)), (8.4, (-0.24, -0.93, 0.28)), (10.2, (-0.36, -0.91, 0.20)), (ef, (-0.47, -0.88, 0.02)),
           (13.2, (-0.68, -0.73, -0.07)), (15, (-0.71, -0.70, -0.07)), (19.5, (-0.70, -0.71, -0.03)), (23, (-0.26, -0.82, 0.50)), (25.4, (0.05, -0.54, 0.84)), (28.4, (0.03, -0.15, 0.99)), (32, a0), (N + 1, a0)],
        # braço esquerdo preso ao peito (`segue`), em medidas da guarda: à frente do manto e da mozeta em todos os quadros
        segue=[(1, 1.0), (N + 1, 1.0)],
        mE=[(4, (0.200, -0.350, 1.090)), (6.5, (0.150, -0.335, 1.110)), (9.8, (0.150, -0.335, 1.110)), (ef + 0.5, (0.285, -0.365, 1.115)), (14, (0.365, -0.300, 1.125)), (19.5, (0.360, -0.302, 1.120)),
            (25, (0.265, -0.350, 1.105)), (33, anim.MAO_E_G[0])],
        mEy=[(4, (-0.60, -0.75, 0.0)), (7, (-0.80, -0.50, 0.05)), (9.8, (-0.80, -0.50, 0.05)), (14, (-0.45, -0.88, 0.05)), (19.5, (-0.45, -0.88, 0.05)), (33, anim.MAO_E_G[1])],
        mEx=[(4, (-0.50, 0.60, -0.40)), (7, (-0.42, 0.85, 0.10)), (9.8, (-0.42, 0.85, 0.10)), (14, (-0.55, 0.35, -0.70)), (19.5, (-0.55, 0.35, -0.70)), (33, anim.MAO_E_G[2])],
        dE=[(5, (anim.DEDOS_G, 0, 0, 0)), (N + 1, (anim.DEDOS_G, 0, 0, 0))],
        pE=[(5, (0.80, 0.10, -0.40)), (9.4, (0.80, 0.10, -0.40)), (ef + 0.3, (0.62, 0.05, -0.72)), (14.2, (0.92, 0.05, 0.05)), (19.5, (0.92, 0.05, 0.05)), (24, (0.60, 0.05, -0.75)), (31, anim.POLO_E_G)],
    )


def sopro(ator, N=36):
    """breath (0,45 s): enche o peito, recuando, com a palma aberta sob a boca, e dobra o corpo inteiro para a frente soprando por
    cima dela, como quem limpa a poeira de uma página. O sopro dura de 0,45 a 0,80 s e varre um pouco, da direita para a
    esquerda. O cajado fica plantado atrás dele."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.45)
    return montar(
        ator, N, nome="breath",
        q=[(9, d(-0.006, 0.036, 0.006)), (11, d(-0.006, 0.038, 0.007)), (ef, d(0.0, -0.090, -0.036)), (17, d(0.0, -0.112, -0.048)), (24.5, d(0.004, -0.112, -0.046)),
           (31, d(0.0, -0.020, -0.012)), (35, d(0, 0, 0))],
        qr=[(9, (-3, 0, 5)), (11, (-3, 0, 5)), (ef, (5, 0, -7)), (24.5, (5, 0, 5)), (32, (0, 0, 1)), (35, (0, 0, 0))],
        Spine=[(8.6, (-8, 2, 0)), (11, (-8, 2, 0)), (ef, (10, -3, 0)), (17, (12, -3, 0)), (24.5, (12, 3, 0)), (31, (3, 0, 0)), (35, (0, 0, 0))],
        Spine1=[(9.2, (-9, 2, 0)), (11.4, (-9, 2, 0)), (ef + 0.3, (10, -3, 0)), (17.4, (12, -3, 0)), (25, (11, 3, 0)), (31.6, (3, 0, 0)), (36, (0, 0, 0))],
        Spine2=[(9.8, (-6, 1, 0)), (11.8, (-6, 1, 0)), (ef + 0.6, (5, -1, 0)), (17.8, (7, -2, 0)), (25.5, (6, 2, 0)), (32, (1, 0, 0)), (36, (0, 0, 0))],
        Neck=[(10, (-5, 0, 0)), (12, (-5, 0, 0)), (ef, (-6, 0, 0)), (25, (-7, 0, 0)), (33, (0, 0, 0))],
        Head=[(10, (-4, -2, 0)), (12, (-5, -2, 0)), (ef, (-20, 1, 0)), (17, (-24, -2, 0)), (25, (-23, 5, 0)), (32, (-3, 1, 0)), (36, (0, 0, 0))],
        LeftShoulder=[(9.5, (0, 0, 8)), (11.5, (0, 0, 8)), (ef + 0.4, (9, 0, 0)), (25, (9, 0, 0)), (33, (0, 0, 0))],
        RightShoulder=[(9.5, (0, 0, -8)), (11.5, (0, 0, -8)), (ef + 0.4, (0, 0, 2)), (25, (0, 0, 2)), (33, (0, 0, 0))],
        E=[(4, E0), (9, (*E0[:3], 0, E0[4])), (N, E0)],
        D=[(11, D0), (15.5, (*D0[:3], 13, D0[4])), (24.5, (*D0[:3], 13, D0[4])), (31, D0)],
        G=[(2, G0), (9.5, g(0.0, 0.030, 0)), (12, g(0.0, 0.030, 0)), (16, g(-0.020, -0.060, 0)), (25, g(-0.020, -0.055, 0)), (33, G0)],
        mE=[(4.5, (0.160, -0.405, 1.225)), (9, (0.120, -0.400, 1.350)), (11.4, (0.120, -0.398, 1.355)), (ef, (0.130, -0.740, 1.235)), (17, (0.130, -0.785, 1.205)),
            (24.5, (0.200, -0.770, 1.195)), (30, (0.215, -0.480, 1.100)), (35, anim.MAO_E_G[0])],
        mEy=[(4.5, (-0.80, -0.55, 0.20)), (9, (-0.80, -0.40, 0.42)), (11.4, (-0.78, -0.45, 0.40)), (ef, (-0.45, -0.86, 0.24)), (17, (-0.40, -0.89, 0.18)), (24.5, (-0.25, -0.95, 0.16)),
             (30, (-0.55, -0.80, 0.05)), (35, anim.MAO_E_G[1])],
        mEx=[(4.5, (-0.45, 0.80, 0.30)), (9, (-0.20, 0.85, 0.50)), (11.4, (-0.20, 0.82, 0.55)), (ef, (-0.30, 0.42, 0.85)), (24.5, (-0.35, 0.38, 0.85)), (30, (-0.45, 0.75, 0.40)),
             (35, anim.MAO_E_G[2])],
        dE=[(4.5, (0.8, 0.2, 0, 0)), (8.5, (0.12, 0.3, 0, 0)), (12, (0.12, 0.3, 0, 0)), (ef, (0.02, 0.7, 0, 0)), (24.5, (0.05, 0.6, 0, 0)), (33, (anim.DEDOS_G, 0, 0, 0))],
        manga=[(2, 0.0), (8, 0.55), (11.5, 0.55), (15, 0.9), (26, 0.9), (33, 0.0)],
        fio=[(3, 0.0), (7, 1.0), (28, 1.0), (32, 0.0)],
        pE=[(5, (0.90, -0.20, -0.35)), (11.5, (0.90, -0.25, -0.35)), (ef, (0.80, 0.10, -0.60)), (25, (0.80, 0.15, -0.60)), (34, anim.POLO_E_G)],
    )


def vala(ator, N=42):
    """pit (0,70 s): pega o cajado com as duas mãos, estica-se inteiro com ele no alto e crava-o a prumo no chão, à sua frente,
    caindo de joelhos dobrados em cima dele. A ponteira toca o chão exatamente no 0,70 s; depois ele se apoia e olha a vala
    abrir. É a única ação de duas mãos (o summon bate de lado, com uma). A haste passa por fora do capuz do Manto de Finados."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.70)
    T, eixo = (-0.145, -0.635, 0.0), (-0.034, -0.128, 0.991)
    pega = tuple(T[i] + ator.Lg * eixo[i] for i in range(3))
    alto = lambda x, y, z: (-0.157 + x, -0.734 + y, ator.Lg + z)
    a_bate = (-0.018, -0.100, 0.995)                     # bate quase a prumo e, ao apoiar-se, deita a haste para longe do capuz
    bate = tuple(T[i] + ator.Lg * a_bate[i] for i in range(3))
    return montar(
        ator, N, nome="pit",
        q=[(4, d(0.004, -0.010, -0.034)), (12, d(0.0, 0.010, 0.012)), (17.5, d(0.0, 0.014, 0.016)), (ef, d(-0.004, -0.050, -0.118)), (24.5, d(-0.004, -0.058, -0.140)), (30, d(-0.004, -0.054, -0.128)),
           (36, d(-0.002, -0.014, -0.030)), (41, d(0, 0, 0))],
        qr=[(5, (3, 0, -8)), (13, (-4, 0, -9)), (17.8, (-5, 0, -9)), (ef, (7, 0, -8)), (24.5, (8, 0, -8)), (30, (8, 0, -7)), (38, (0, 0, 0))],
        Spine=[(4.5, (6, -4, 0)), (13, (-7, -5, 0)), (17.8, (-8, -5, 0)), (ef + 0.2, (9, -3, 0)), (24.8, (11, -3, 0)), (30, (10, -3, 0)), (37, (2, 0, 0)), (41, (0, 0, 0))],
        Spine1=[(5, (6, -4, 0)), (13.5, (-8, -5, 0)), (18.2, (-9, -5, 0)), (ef + 0.4, (8, -3, 0)), (25.2, (10, -3, 0)), (30.5, (9, -3, 0)), (37.6, (2, 0, 0)), (42, (0, 0, 0))],
        Spine2=[(5.5, (3, -2, 0)), (14, (-5, -3, 0)), (18.6, (-6, -3, 0)), (ef + 0.7, (4, -1, 0)), (25.6, (5, -1, 0)), (31, (5, -1, 0)), (38, (1, 0, 0)), (42, (0, 0, 0))],
        Neck=[(6, (0, 3, 0)), (14, (-3, 5, 0)), (18.5, (-3, 5, 0)), (ef + 0.8, (0, 3, 0)), (31, (0, 3, 0)), (39, (0, 0, 0))],
        Head=[(6, (-2, 8, 0)), (14, (2, 12, 0)), (18.5, (3, 12, 0)), (ef + 0.6, (-26, 14, 4)), (25.5, (-24, 13, 5)), (31, (-20, 5, 3)), (38, (-1, 0, 0)), (42, (0, 0, 0))],
        LeftShoulder=[(6, (8, 0, 0)), (14, (8, 0, 8)), (18.5, (8, 0, 9)), (ef, (10, 0, -2)), (31, (10, 0, -2)), (38, (0, 0, 0))],
        RightShoulder=[(6, (4, 0, 0)), (14, (4, 0, -10)), (18.5, (4, 0, -11)), (ef, (8, 0, 2)), (31, (8, 0, 2)), (38, (0, 0, 0))],
        E=[(9, E0), (15, (*E0[:3], 13, E0[4])), (18.4, (*E0[:3], 13, E0[4])), (21, E0)],
        D=[(9, D0), (15, (*D0[:3], 13, D0[4])), (18.4, (*D0[:3], 13, D0[4])), (21, D0), (24, (*D0[:3], 8, D0[4])), (31, (*D0[:3], 8, D0[4])), (36, D0)],
        modo=[(1, 1.0), (21.2, 1.0), (ef - 0.02, 0.0), (30.6, 0.0), (31.4, 1.0), (N + 1, 1.0)],
        T=[(1, T), (N + 1, T)],
        G=[(1, G0), (3, g(-0.020, -0.090, 0.040)), (4.8, (-0.408, -0.535, 1.215)), (6.5, (-0.245, -0.645, 1.250)), (13, alto(-0.010, 0.255, 0.250)), (17.8, alto(-0.010, 0.258, 0.268)), (ef - 1, alto(0.0, 0.040, 0.100)),
           (ef, bate), (24, pega), (31.3, pega), (34.5, alto(-0.130, 0.120, 0.050)), (37.6, g(0.0, -0.030, 0.030)), (40, G0), (N + 1, G0)],
        a=[(1, a0), (6.5, (-0.02, 0.0, 1.0)), (17.8, (-0.01, -0.03, 1.0)), (ef, a_bate), (24, eixo), (31, eixo), (36, (-0.03, -0.05, 1.0)), (40, a0), (N + 1, a0)],
        haste=[(4.5, 0.0), (8.5, 1.0), (30.5, 1.0), (35.5, 0.0)],
        mE=[(5, (0.110, -0.430, 1.120)), (9, (0.030, -0.480, 1.200)), (31, (0.030, -0.560, 1.020)), (36, (0.150, -0.440, 1.080)), (41, anim.MAO_E_G[0])],
        mEy=[(5, (-0.75, -0.65, 0.05)), (31, (-0.60, -0.80, 0.0)), (41, anim.MAO_E_G[1])],
        dE=[(4, (0.6, 0.3, 0, 0)), (6.5, (0.4, 0.4, 0, 0)), (8.8, (1.7, 0, 0, 0)), (31, (1.7, 0, 0, 0)), (33.5, (0.7, 0.2, 0, 0)), (39, (anim.DEDOS_G, 0, 0, 0))],
        fio=[(3, 0.0), (6, 1.0), (34, 1.0), (38, 0.0)],
        pE=[(8, (0.88, -0.32, -0.36)), (32, (0.88, -0.32, -0.36)), (40, anim.POLO_E_G)],
    )


def manto(ator, N=34):
    """shroud (0,40 s): abre o braço esquerdo, apanha o ar com a manga e fecha-a diante do rosto como uma cortina, enquanto se
    encolhe, recua o pé direito e planta o cajado à frente do ombro direito, fora da boca do capuz do Manto de Finados. É a única
    ação que o faz menor."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.40)
    T = (-0.435, -0.487, 0.0)
    return montar(
        ator, N, nome="shroud",
        q=[(5, d(0.010, -0.014, 0.0)), (ef, d(-0.012, 0.045, -0.072)), (15, d(-0.014, 0.052, -0.085)), (22, d(-0.014, 0.050, -0.080)), (28, d(-0.004, 0.010, -0.024)), (33, d(0, 0, 0))],
        qr=[(5, (-1, 0, 14)), (6, (-1, 0, 14)), (ef, (2, 0, -20)), (15, (2, 0, -23)), (22, (2, 0, -22)), (29, (0, 0, -2)), (33, (0, 0, 0))],
        Spine=[(5.4, (-3, 7, 0)), (ef, (3, -5, 0)), (15.2, (4, -6, 0)), (22, (4, -6, 0)), (29, (2, 0, 0)), (33, (0, 0, 0))],
        Spine1=[(5.8, (-3, 7, 0)), (ef + 0.3, (3, -6, 0)), (15.6, (4, -7, 0)), (22.6, (4, -6, 0)), (29.6, (2, 0, 0)), (34, (0, 0, 0))],
        Spine2=[(6.2, (-2, 5, 0)), (ef + 0.6, (2, -4, 0)), (16, (3, -4, 0)), (23, (2, -4, 0)), (30, (1, 0, 0)), (34, (0, 0, 0))],
        Neck=[(6, (0, -6, 0)), (ef + 0.6, (4, 8, 0)), (23, (4, 8, 0)), (31, (0, 0, 0))],
        Head=[(6, (-3, -12, 0)), (ef + 0.8, (-7, 20, 0)), (16.5, (-6, 22, 0)), (24, (-7, 21, 0)), (31, (0, 1, 0)), (34, (0, 0, 0))],
        LeftShoulder=[(5.5, (-8, 0, 4)), (ef, (6, 0, 0)), (23, (6, 0, 0)), (30, (0, 0, 0))],
        RightShoulder=[(5.5, (0, 0, 0)), (ef, (8, 0, 0)), (23, (8, 0, 0)), (30, (0, 0, 0))],
        D=[(6, D0), (8.6, (-0.147, 0.070, 0.036, 4, -12)), (11.6, (-0.150, 0.105, 0.0, 0, -16)), (23, (-0.150, 0.105, 0.0, 0, -16)), (25.4, (-0.147, 0.070, 0.032, 4, -11)), (28, D0)],
        modo=[(1, 1.0), (ef - 0.6, 1.0), (ef, 0.0), (23, 0.0), (23.8, 1.0), (N + 1, 1.0)],
        T=[(1, T), (N + 1, T)],
        G=[(1, G0), (4, g(-0.015, 0.010, 0.050)), (8, (-0.430, -0.290, 1.245)), (ef, (-0.455, -0.451, ator.Lg)), (23.4, (-0.455, -0.451, ator.Lg)), (26.5, (-0.470, -0.310, 1.220)), (30, G0), (N + 1, G0)],
        a=[(1, a0), (5, (-0.10, 0.04, 0.99)), (ef, (-0.017, 0.032, 0.999)), (23.4, (-0.017, 0.032, 0.999)), (27, (0.020, 0.080, 0.997)), (30, a0), (N + 1, a0)],
        mE=[(5.4, (0.580, -0.130, 1.190)), (6.4, (0.585, -0.190, 1.215)), (9.6, (0.325, -0.480, 1.300)), (ef, (-0.055, -0.500, 1.285)), (15, (-0.090, -0.475, 1.265)), (22.4, (-0.085, -0.478, 1.262)),
            (27.5, (0.120, -0.430, 1.160)), (33, anim.MAO_E_G[0])],
        mEy=[(5.4, (0.88, -0.35, -0.30)), (6.4, (0.84, -0.50, -0.20)), (9.6, (-0.20, -0.96, 0.15)), (ef, (-0.93, -0.08, 0.30)), (22.4, (-0.93, -0.04, 0.32)), (27.5, (-0.90, -0.30, 0.10)), (33, anim.MAO_E_G[1])],
        mEx=[(5.4, (-0.40, -0.90, 0.10)), (6.4, (-0.55, -0.80, 0.10)), (9.6, (-0.85, 0.35, 0.20)), (ef, (0.10, 0.98, 0.0)), (22.4, (0.16, 0.97, 0.0)), (27.5, (-0.20, 0.95, 0.10)), (33, anim.MAO_E_G[2])],
        dE=[(5, (0.20, 0.7, 0, 0)), (9, (0.30, 0.4, 0, 0)), (ef, (1.0, 0.0, 0, 0)), (22, (1.0, 0.0, 0, 0)), (31, (anim.DEDOS_G, 0, 0, 0))],
        fio=[(3, 0.0), (6, 1.0), (24, 1.0), (29, 0.0)],
        manga=[(6, 0.0), (11, 0.8), (22, 0.8), (29, 0.0)],
        pE=[(5.4, (0.45, 0.60, -0.65)), (9.6, (0.85, -0.10, -0.55)), (ef, (0.80, -0.25, -0.65)), (22.4, (0.80, -0.25, -0.65)), (32, anim.POLO_E_G)],
    )


def colheita(ator, N=42):
    """harvest (0,40 s): entra com o pé esquerdo e estende a mão baixa e aberta, palma para o chão; no 0,40 s o calor começa a vir,
    e ele o puxa devagar, sem fechar o punho, até ao meio do peito, recuando o peso para a perna de trás e baixando a cabeça para
    ver o que apanhou. O burst arranca com um tranco para o ombro; aqui nada estala."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.40)
    passo = (0.160, -0.255)
    return montar(
        ator, N, nome="harvest",
        q=[(3, d(-0.006, 0.014, -0.008)), (10.5, d(0.036, -0.138, -0.076)), (ef + 1, d(0.036, -0.145, -0.082)), (21, d(0.004, -0.070, -0.048)), (29, d(-0.014, 0.034, -0.020)),
           (33, d(-0.014, 0.036, -0.018)), (41, d(0, 0, 0))],
        qr=[(3, (0, 0, 3)), (10.5, (5, 0, -13)), (ef + 1, (5, 0, -14)), (21, (2, 0, -3)), (29, (-2, 0, 6)), (33, (-2, 0, 6)), (41, (0, 0, 0))],
        Spine=[(3, (-1, 1, 0)), (10.6, (9, -5, 0)), (ef + 1, (10, -5, 0)), (21.5, (4, -1, 0)), (29.5, (-3, 2, 0)), (33.5, (-3, 2, 0)), (41, (0, 0, 0))],
        Spine1=[(3.4, (-1, 1, 0)), (11, (9, -5, 0)), (ef + 1.4, (10, -6, 0)), (22, (4, -1, 0)), (30, (-3, 3, 0)), (34, (-3, 3, 0)), (42, (0, 0, 0))],
        Spine2=[(3.8, (0, 0, 0)), (11.4, (5, -4, 0)), (ef + 1.8, (6, -4, 0)), (22.5, (3, -1, 0)), (30.5, (0, 2, 0)), (34.5, (0, 2, 0)), (42, (0, 0, 0))],
        Neck=[(10.5, (-4, 5, 0)), (15, (-4, 5, 0)), (24, (3, 0, 0)), (31, (6, -3, 0)), (35, (6, -3, 0)), (42, (0, 0, 0))],
        Head=[(10.5, (-19, 8, 0)), (15, (-19, 9, 0)), (24, (-2, 2, 0)), (31, (11, -6, 0)), (35, (11, -6, 0)), (42, (0, 0, 0))],
        LeftShoulder=[(10.5, (7, 0, -2)), (15, (8, 0, -2)), (24, (4, 0, 2)), (31, (0, 0, 3)), (39, (0, 0, 0))],
        E=[(3.4, E0), (6, (0.156, -0.160, 0.038, -8, 8)), (8.6, (*passo, 0.0, -7, 7)), (9.8, (*passo, 0.0, 0, 7)), (24, (*passo, 0.0, 0, 7)), (30, (*passo, 0.0, -9, 7)),
           (32, (0.156, -0.200, 0.026, -6, 7)), (35.5, E0)],
        D=[(5, D0), (10.5, (*D0[:3], 15, D0[4])), (15, (*D0[:3], 15, D0[4])), (24, D0)],
        G=[(3, G0), (10.5, g(0.010, -0.050, 0)), (15, g(0.010, -0.050, 0)), (29, g(-0.010, 0.040, 0)), (34, g(-0.010, 0.040, 0)), (41, G0)],
        mE=[(3.5, (0.200, -0.350, 1.060)), (7, (0.300, -0.560, 1.010)), (10.5, (0.330, -0.785, 1.025)), (ef + 1, (0.332, -0.792, 1.030)), (17, (0.318, -0.745, 1.060)), (22.5, (0.250, -0.560, 1.155)),
            (28.5, (0.125, -0.395, 1.235)), (30, (0.118, -0.385, 1.238)), (34, (0.120, -0.380, 1.230)), (41, anim.MAO_E_G[0])],
        mEy=[(3.5, (-0.45, -0.85, 0.0)), (7, (0.05, -0.98, -0.10)), (10.5, (0.05, -0.98, 0.14)), (17, (0.02, -0.98, 0.10)), (22.5, (-0.35, -0.90, 0.22)), (28.5, (-0.80, -0.48, 0.32)), (34, (-0.80, -0.48, 0.32)),
             (41, anim.MAO_E_G[1])],
        mEx=[(3.5, (-0.45, 0.35, -0.75)), (7, (-0.15, 0.10, -0.98)), (10.5, (-0.10, -0.14, -0.98)), (17, (-0.25, -0.10, -0.95)), (22.5, (-0.75, 0.40, -0.45)), (28.5, (-0.48, 0.85, 0.15)), (34, (-0.48, 0.85, 0.15)),
             (41, anim.MAO_E_G[2])],
        dE=[(4, (0.8, 0.2, 0, 0)), (9, (0.03, 1.0, 0, 0)), (ef, (0.03, 1.0, 0, 0)), (18, (0.35, 0.7, 0, 0)), (24, (0.70, 0.3, 0, 0)), (30, (0.95, 0.0, 0.1, 0)), (34, (1.0, 0.0, 0.1, 0)), (41, (anim.DEDOS_G, 0, 0, 0))],
        trem=[(ef, 0.0), (17, 2.5), (24, 2.0), (29, 0.0)],
        fio=[(4, 0.0), (8, 1.0), (33, 1.0), (38, 0.0)],
        pE=[(10.5, (0.85, 0.20, -0.50)), (17, (0.85, 0.20, -0.50)), (28.5, (0.90, 0.10, -0.40)), (40, anim.POLO_E_G)],
    )


def pancada(ator, N=38):
    """shovel_smash (0,45 s): a pá de coveiro sobe devagar por trás do ombro direito, a duas mãos, com o peso na perna de trás;
    fica lá um instante e cai inteira, de chapa, com o passo do pé esquerdo e o corpo atrás dela. A lâmina bate à altura do peito de
    quem está à frente e segue até à cintura dele. Levanta-a como quem levanta terra."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.45)
    passo = (0.165, -0.325)
    return montar(
        ator, N, nome="shovel_smash",
        q=[(3, d(0.0, 0.008, -0.030)), (8.5, d(-0.022, 0.055, 0.006)), (11, d(-0.024, 0.062, 0.010)), (ef, d(0.010, -0.170, -0.075)), (16.4, d(0.014, -0.190, -0.096)), (19.5, d(0.013, -0.186, -0.092)),
           (25.5, d(0.0, -0.060, -0.040)), (30, d(0.0, -0.010, -0.010)), (36, d(0, 0, 0))],
        qr=[(4, (2, 0, -8)), (9, (-3, 0, -18)), (11.2, (-3, 0, -19)), (ef, (6, 0, -2)), (16.4, (8, 0, 0)), (19.5, (8, 0, 0)), (26, (2, 0, 0)), (32, (0, 0, 0))],
        Spine=[(3.5, (5, -2, 0)), (9, (-6, -5, 0)), (11.4, (-7, -5, 0)), (ef + 0.1, (7, -3, 0)), (16.6, (9, -3, 0)), (19.8, (8, -3, 0)), (27, (3, 0, 0)), (34, (0, 0, 0))],
        Spine1=[(4, (4, -2, 0)), (9.4, (-7, -6, 0)), (11.7, (-8, -6, 0)), (ef + 0.4, (6, -4, 0)), (17, (8, -4, 0)), (20.3, (7, -4, 0)), (27.8, (3, 0, 0)), (35, (0, 0, 0))],
        Spine2=[(4.4, (2, -1, 0)), (9.8, (-4, -4, 0)), (12, (-5, -4, 0)), (ef + 0.7, (3, -3, 0)), (17.4, (5, -3, 0)), (20.8, (4, -3, 0)), (28.6, (1, 0, 0)), (36, (0, 0, 0))],
        Neck=[(9, (2, 6, 0)), (12, (2, 6, 0)), (ef + 0.6, (-4, 0, 0)), (20, (-4, 0, 0)), (29, (0, 0, 0))],
        Head=[(9, (4, 18, 0)), (12, (4, 19, 0)), (ef + 0.8, (-10, 6, 0)), (20.5, (-9, 6, 0)), (30, (-1, 0, 0)), (36, (0, 0, 0))],
        RightShoulder=[(4, (0, 0, -3)), (9, (-6, 0, -12)), (11.5, (-6, 0, -13)), (ef, (10, 0, 0)), (20, (9, 0, 2)), (28, (0, 0, 0))],
        LeftShoulder=[(5, (6, 0, 0)), (9, (14, 0, 2)), (11.5, (14, 0, 2)), (ef, (17, 0, 0)), (20, (16, 0, 0)), (28, (0, 0, 0))],
        E=[(9, E0), (11.4, (0.158, -0.170, 0.050, -8, 8)), (13.6, (*passo, 0.004, -9, 7)), (ef, (*passo, 0.0, 0, 7)), (20.5, (*passo, 0.0, 0, 7)), (23.5, (0.156, -0.200, 0.032, 6, 7)), (26.5, E0)],
        D=[(11.5, D0), (ef, (*D0[:3], 12, D0[4])), (16.4, (*D0[:3], 15, D0[4])), (20, (*D0[:3], 14, D0[4])), (26, D0)],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(1, G0), (4, (-0.440, -0.215, 1.210)), (8, (-0.390, -0.130, 1.480)), (9.8, (-0.370, -0.090, 1.530)), (11.2, (-0.370, -0.080, 1.535)), (12.5, (-0.380, -0.290, 1.500)), (13.5, (-0.380, -0.560, 1.260)),
           (ef, (-0.345, -0.800, 1.020)), (16.2, (-0.330, -0.810, 0.890)), (19.5, (-0.330, -0.800, 0.900)), (23.5, (-0.440, -0.560, 1.130)), (27.5, g(-0.01, -0.045, 0.045)), (32, G0), (N + 1, G0)],
        a=[(1, a0), (4, (-0.10, 0.06, 0.99)), (8, (-0.12, 0.48, 0.87)), (9.8, (-0.12, 0.66, 0.74)), (11.2, (-0.12, 0.70, 0.70)), (12.5, (-0.10, 0.48, 0.87)), (13.5, (0.03, -0.42, 0.90)),
           (ef, (0.13, -0.98, 0.10)), (16.2, (0.16, -0.95, -0.27)), (19.5, (0.16, -0.955, -0.25)), (23.5, (0.04, -0.62, 0.78)), (27.5, (-0.05, -0.16, 0.99)), (32, a0), (N + 1, a0)],
        haste=[(4.5, 0.0), (8.5, 1.0), (19.3, 1.0), (22.3, 0.0)],
        vao=[(1, 0.36), (11.8, 0.36), (ef, 0.16), (20, 0.16), (25, 0.30), (N + 1, 0.30)],
        chapa=[(12, 0.0), (14, 0.8), (15.5, 0.8), (18, 0.0)],
        mE=[(4, (0.110, -0.460, 1.130)), (6, (-0.030, -0.500, 1.200)), (8, (-0.150, -0.450, 1.250)), (19.3, (-0.250, -0.640, 0.960)), (22.3, (-0.060, -0.620, 1.020)), (26, (0.100, -0.470, 1.070)), (32, anim.MAO_E_G[0])],
        mEy=[(4.5, (-0.80, -0.55, 0.05)), (20.5, (-0.70, -0.70, 0.0)), (32, anim.MAO_E_G[1])],
        dE=[(4, (0.5, 0.4, 0, 0)), (7.6, (1.7, 0, 0, 0)), (20.5, (1.7, 0, 0, 0)), (23, (0.7, 0.2, 0, 0)), (30, (anim.DEDOS_G, 0, 0, 0))],
        fio=[(3, 0.0), (6, 1.0), (24, 1.0), (29, 0.0)],
        pE=[(8, (0.85, -0.10, -0.50)), (12, (0.85, -0.20, -0.50)), (ef, (0.55, -0.75, -0.40)), (20, (0.55, -0.75, -0.40)), (24, (0.80, -0.30, -0.50)), (31, anim.POLO_E_G)],
    )


def apagar(ator, N=32):
    """snuff (0,35 s): inclina o tenebrário para a frente, com as velas diante do rosto, e varre-as com a manga esquerda, da direita para a
    esquerda, todas de uma vez; a manga passa entre as chamas e o rosto. O cajado volta ao lado e ele fica curvado de braços abertos, como numa vénia, a ver o fogo sair."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.35)
    return montar(
        ator, N, nome="snuff",
        q=[(3, d(-0.004, 0.010, -0.010)), (7, d(-0.012, 0.022, -0.055)), (ef, d(0.012, -0.040, -0.050)), (14, d(0.018, -0.058, -0.072)), (18.5, d(0.016, -0.054, -0.066)), (26, d(0.002, -0.008, -0.010)), (31, d(0, 0, 0))],
        qr=[(6.6, (-1, 0, -16)), (8, (-1, 0, -16)), (ef, (3, 0, 6)), (14, (4, 0, 15)), (18.5, (4, 0, 14)), (26, (1, 0, 2)), (31, (0, 0, 0))],
        Spine=[(7, (1, -6, 0)), (8.2, (1, -6, 0)), (ef + 0.4, (3, 3, 0)), (14.8, (10, 5, 0)), (18.8, (9, 5, 0)), (27, (1, 1, 0)), (31, (0, 0, 0))],
        Spine1=[(7.2, (1, -7, 0)), (8.4, (1, -7, 0)), (ef + 0.6, (3, 3, 0)), (15.2, (10, 6, 0)), (19.3, (9, 5, 0)), (27.6, (1, 1, 0)), (32, (0, 0, 0))],
        Spine2=[(7.4, (0, -5, 0)), (8.6, (0, -5, 0)), (ef + 0.6, (3, 3, 0)), (15.2, (6, 4, 0)), (19.8, (5, 4, 0)), (28.2, (1, 0, 0)), (32, (0, 0, 0))],
        Neck=[(7, (4, 4, 0)), (ef, (2, -2, 0)), (15, (0, -6, 0)), (20, (0, -6, 0)), (28, (0, 0, 0))],
        Head=[(7, (4, 14, 0)), (ef, (-2, -4, 0)), (15, (-8, -12, 0)), (20, (-8, -11, 0)), (29, (0, 0, 0))],
        LeftShoulder=[(7, (16, 0, 6)), (8.6, (16, 0, 6)), (ef, (4, 0, 4)), (14.5, (-8, 0, 0)), (19, (-7, 0, 0)), (27, (0, 0, 0))],
        RightShoulder=[(7, (8, 0, 0)), (ef, (4, 0, 0)), (14.5, (0, 0, 2)), (19, (0, 0, 2)), (27, (0, 0, 0))],
        D=[(8, D0), (ef, (*D0[:3], 8, D0[4])), (19, (*D0[:3], 8, D0[4])), (25, D0)],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(1, G0), (3.4, (-0.400, -0.290, 1.130)), (6.8, (-0.385, -0.420, 1.000)), (10, (-0.390, -0.430, 1.000)), (ef, (-0.440, -0.450, 1.040)), (14.2, (-0.570, -0.370, 1.125)), (18.6, (-0.570, -0.360, 1.120)),
           (24, g(-0.05, -0.05, 0.02)), (28, G0), (N + 1, G0)],
        a=[(1, a0), (3.4, (0.10, -0.16, 0.98)), (6.8, (0.35, -0.56, 0.75)), (10, (0.34, -0.57, 0.75)), (ef, (0.20, -0.52, 0.83)), (14.2, (-0.11, -0.28, 0.95)), (18.6, (-0.11, -0.27, 0.95)), (24, (-0.07, -0.13, 0.99)),
           (28, a0), (N + 1, a0)],
        mE=[(3, (0.180, -0.440, 1.240)), (5.4, (0.090, -0.480, 1.420)), (7.6, (-0.060, -0.525, 1.530)), (8.4, (-0.060, -0.528, 1.535)), (10, (0.150, -0.590, 1.550)), (ef, (0.400, -0.530, 1.460)), (14, (0.585, -0.280, 1.200)),
            (18.5, (0.580, -0.275, 1.180)), (24, (0.360, -0.370, 1.090)), (29.5, anim.MAO_E_G[0])],
        mEy=[(3, (-0.50, -0.80, 0.30)), (7.6, (-0.62, -0.28, 0.73)), (10, (-0.15, -0.62, 0.77)), (ef, (0.45, -0.75, 0.48)), (14, (0.88, -0.40, -0.22)), (18.5, (0.88, -0.38, -0.26)), (24, (0.05, -0.95, -0.15)), (29.5, anim.MAO_E_G[1])],
        mEx=[(3, (-0.60, 0.50, 0.20)), (7.6, (-0.30, -0.90, -0.40)), (10, (-0.10, -0.90, -0.50)), (ef, (-0.20, -0.60, -0.75)), (14, (-0.20, 0.10, -0.97)), (18.5, (-0.22, 0.10, -0.97)), (24, (-0.65, 0.20, -0.70)), (29.5, anim.MAO_E_G[2])],
        dE=[(4, (0.6, 0.3, 0, 0)), (7, (0.15, 0.2, 0, 0)), (ef, (0.10, 0.5, 0, 0)), (14, (0.10, 0.9, 0, 0)), (19, (0.25, 0.7, 0, 0)), (28, (anim.DEDOS_G, 0, 0, 0))],
        manga=[(3, 0.0), (7, 0.9), (13, 0.9), (17, 0.5), (24, 0.0)],
        fio=[(3, 0.0), (6, 1.0), (23, 1.0), (27.5, 0.0)],
        pE=[(7, (0.55, 0.05, -0.85)), (ef, (0.50, 0.40, -0.80)), (14, (0.45, 0.75, -0.50)), (19, (0.45, 0.75, -0.50)), (29, anim.POLO_E_G)],
    )


def oficio(ator, N=44):
    """ult_tenebrae (0,60 s): recolhe-se, curvado, com a mão e o cajado juntos diante do ventre, e ergue-se abrindo os dois braços até à
    cruz, cajado levantado do chão de um lado, palma para cima do outro, rosto para o alto. No 0,60 s as sete velas estão acesas.
    Segura, e baixa os braços sem pressa. É a única ação simétrica e a mais alta e larga de todas."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.60)
    return montar(
        ator, N, nome="ult_tenebrae",
        q=[(6.5, d(0.0, -0.012, -0.070)), (8.5, d(0.0, -0.012, -0.074)), (17, d(0.0, 0.0, 0.012)), (ef, d(0.0, 0.0, 0.015)), (25.5, d(0.0, 0.0, 0.013)), (36, d(0.0, 0.0, -0.012)), (43, d(0, 0, 0))],
        qr=[(6.5, (4, 0, 0)), (8.5, (4, 0, 0)), (17.5, (-4, 0, 0)), (25.5, (-4, 0, 0)), (36, (0, 0, 0))],
        Spine=[(6.6, (11, 0, 0)), (8.6, (12, 0, 0)), (17.6, (-5, 0, 0)), (25.8, (-5, 0, 0)), (37, (1, 0, 0)), (43, (0, 0, 0))],
        Spine1=[(7, (11, 0, 0)), (9, (12, 0, 0)), (18, (-6, 0, 0)), (26.2, (-6, 0, 0)), (38, (1, 0, 0)), (44, (0, 0, 0))],
        Spine2=[(7.4, (6, 0, 0)), (9.4, (7, 0, 0)), (18.4, (-5, 0, 0)), (26.6, (-5, 0, 0)), (38, (0, 0, 0))],
        Neck=[(7, (6, 0, 0)), (9, (6, 0, 0)), (19, (-6, 0, 0)), (26, (-6, 0, 0)), (38, (0, 0, 0))],
        Head=[(7.4, (10, 0, 0)), (9.4, (10, 0, 0)), (19.6, (-14, 0, 0)), (26, (-14, 0, 0)), (37, (2, 0, 0)), (43, (0, 0, 0))],
        LeftShoulder=[(7.5, (12, 0, -3)), (18.5, (-6, 0, 11)), (26, (-6, 0, 10)), (37, (0, 0, 0))],
        RightShoulder=[(7.5, (12, 0, 3)), (18.5, (-5, 0, -9)), (26, (-5, 0, -8)), (37, (0, 0, 0))],
        E=[(11, E0), (18, (*E0[:3], 13, E0[4])), (25.5, (*E0[:3], 12, E0[4])), (32, E0)],
        D=[(11, D0), (18, (*D0[:3], 13, D0[4])), (25.5, (*D0[:3], 12, D0[4])), (32, D0)],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(1, G0), (6.6, (-0.270, -0.460, 1.170)), (8.8, (-0.265, -0.465, 1.170)), (13, (-0.430, -0.400, 1.320)), (18, (-0.600, -0.180, 1.535)), (ef + 1, (-0.605, -0.170, 1.545)), (25.5, (-0.603, -0.170, 1.535)),
           (33, (-0.500, -0.190, 1.250)), (39, G0), (N + 1, G0)],
        a=[(1, a0), (6.6, (0.05, -0.05, 1.0)), (8.8, (0.05, -0.05, 1.0)), (18, (-0.15, -0.04, 0.99)), (25.5, (-0.15, -0.04, 0.99)), (33, (-0.10, -0.10, 0.99)), (39, a0), (N + 1, a0)],
        mE=[(6.6, (0.060, -0.500, 1.030)), (8.8, (0.055, -0.505, 1.025)), (13, (0.340, -0.500, 1.230)), (18, (0.548, -0.200, 1.635)), (ef + 1, (0.553, -0.185, 1.655)), (25.5, (0.550, -0.185, 1.640)), (33, (0.420, -0.300, 1.220)),
            (41, anim.MAO_E_G[0])],
        mEy=[(6.6, (-0.70, -0.70, 0.0)), (8.8, (-0.70, -0.70, 0.0)), (13, (0.35, -0.92, 0.15)), (18, (0.78, -0.30, 0.55)), (25.5, (0.78, -0.28, 0.56)), (33, (0.30, -0.90, 0.0)), (41, anim.MAO_E_G[1])],
        mEx=[(6.6, (-0.45, 0.45, 0.77)), (8.8, (-0.45, 0.45, 0.77)), (13, (-0.55, -0.10, 0.83)), (18, (-0.56, 0.0, 0.83)), (25.5, (-0.56, 0.0, 0.83)), (33, (-0.65, 0.10, 0.60)), (41, anim.MAO_E_G[2])],
        dE=[(6.6, (0.6, 0.2, 0, 0)), (9, (0.6, 0.2, 0, 0)), (18, (0.12, 0.9, 0, 0)), (25.5, (0.15, 0.9, 0, 0)), (35, (1.0, 0.2, 0, 0)), (42, (anim.DEDOS_G, 0, 0, 0))],
        manga=[(3, 0.0), (8, 0.7), (18, 0.9), (26, 0.9), (36, 0.0)],
        fio=[(3, 0.0), (7, 1.0), (32, 1.0), (38, 0.0)],
        pE=[(8, (0.85, 0.10, -0.50)), (18, (0.20, 0.45, -0.85)), (26, (0.20, 0.45, -0.85)), (40, anim.POLO_E_G)],
    )


def deslize(ator, N=26):
    """dash (0,10 s, desliza até 0,45 s): não corre, escorre. Cai para a frente de uma vez, baixo e comprido, com um pé adiante e o
    outro de rasto, o cajado deitado ao longo do corpo e a mão esquerda fechada na beira da roupa, junto ao peito; ninguém o vê dar um passo.
    Trava no pé esquerdo, endireita-se e o pano ainda chega depois. O jogo leva o corpo 5 m."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef, para = seg(0.10), seg(0.45)
    frente, rasto = (0.110, -0.250), (-0.120, 0.290)
    return montar(
        ator, N, nome="dash",
        q=[(2.2, d(0.0, 0.012, -0.045)), (ef, d(0.0, -0.080, -0.095)), (7, d(0.0, -0.130, -0.120)), (11.5, d(0.0, -0.130, -0.118)), (para, d(0.0, -0.060, -0.085)), (18, d(0.0, -0.006, -0.045)), (22, d(0, 0, -0.012)), (25.5, d(0, 0, 0))],
        qr=[(ef, (1, 0, -6)), (7, (1, 0, -7)), (11.5, (1, 0, -7)), (para, (0, 0, -4)), (17.5, (-2, 0, -1)), (24, (0, 0, 0))],
        Spine=[(2, (4, 0, 0)), (ef + 0.4, (17, 0, 0)), (7.4, (21, 0, 0)), (11.8, (21, 0, 0)), (15, (3, 0, 0)), (18, (-2, 0, 0)), (25, (0, 0, 0))],
        Spine1=[(2.2, (4, 0, 0)), (ef + 0.7, (15, 0, 0)), (7.8, (18, 0, 0)), (12.2, (18, 0, 0)), (15.5, (3, 0, 0)), (18.6, (-2, 0, 0)), (25.5, (0, 0, 0))],
        Spine2=[(2.4, (2, 0, 0)), (ef + 1, (9, 0, 0)), (8.2, (11, 0, 0)), (12.6, (11, 0, 0)), (16, (2, 0, 0)), (19.2, (-1, 0, 0)), (26, (0, 0, 0))],
        Neck=[(ef + 0.6, (-6, 0, 0)), (8, (-8, 0, 0)), (12.4, (-8, 0, 0)), (16.4, (3, 0, 0)), (24, (0, 0, 0))],
        Head=[(ef + 0.8, (-14, 0, 0)), (8.4, (-20, 0, 0)), (12.4, (-19, 0, 0)), (16.6, (5, 0, 0)), (20, (3, 0, 0)), (25.5, (0, 0, 0))],
        LeftShoulder=[(ef, (3, 0, 1)), (7, (7, 0, 1)), (12.4, (10, 0, 3)), (15.5, (3, 0, 0)), (20, (0, 0, 0))],
        RightShoulder=[(ef, (-4, 0, 0)), (8, (-8, 0, 0)), (12, (-8, 0, 0)), (17, (0, 0, 0))],
        E=[(1.6, E0), (2.8, (0.120, -0.200, 0.030, -4, 6)), (ef + 0.4, (*frente, 0.0, 0, 5)), (16.5, (*frente, 0.0, 0, 5)), (19, (0.130, -0.180, 0.028, 5, 6)), (21.5, E0)],
        D=[(1.4, D0), (3, (-0.135, 0.180, 0.022, 26, -8)), (ef + 0.8, (*rasto, 0.0, 42, -8)), (12, (*rasto, 0.0, 42, -8)), (14.2, (-0.135, 0.170, 0.036, 22, -8)), (16.5, D0)],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(1, G0), (2, (-0.455, -0.160, 1.125)), (ef, (-0.450, -0.110, 0.950)), (7, (-0.450, -0.080, 0.900)), (11.5, (-0.450, -0.085, 0.905)), (para, (-0.490, -0.235, 1.100)), (17.5, g(-0.070, -0.050, 0.035)), (20.5, G0), (N + 1, G0)],
        a=[(1, a0), (2, (0.04, -0.28, 0.96)), (ef, (0.06, -0.74, 0.67)), (7, (0.06, -0.83, 0.555)), (11.5, (0.06, -0.82, 0.57)), (para, (0.09, -0.35, 0.93)), (17.5, (0.06, -0.10, 0.99)), (20.5, a0), (N + 1, a0)],
        # braço esquerdo: preso ao peito (`segue`), em medidas da guarda. A mão atrasa-se na queda, aperta-se contra o peito no
        # deslize e, na travagem, o embalo afasta-a do peito antes de voltar ao terço
        segue=[(1, 1.0), (N + 1, 1.0)],
        mE=[(1, anim.MAO_E_G[0]), (2.8, (0.150, -0.322, 1.105)), (5.5, (0.110, -0.340, 1.118)), (7.5, (0.104, -0.352, 1.102)), (12.4, (0.090, -0.354, 1.115)), (15.5, (0.128, -0.375, 1.085)), (19, (0.160, -0.350, 1.065)), (24, anim.MAO_E_G[0])],
        mEy=[(1, anim.MAO_E_G[1]), (6, (-0.90, -0.30, 0.25)), (12, (-0.90, -0.30, 0.25)), (16, (-0.75, -0.62, 0.0)), (23, anim.MAO_E_G[1])],
        mEx=[(1, anim.MAO_E_G[2]), (6, (-0.28, 0.95, 0.05)), (12, (-0.28, 0.95, 0.05)), (23, anim.MAO_E_G[2])],
        pE=[(1, anim.POLO_E_G), (6, (0.90, 0.05, -0.12)), (12, (0.90, 0.05, -0.12)), (23, anim.POLO_E_G)],
    )


def ceifa(ator, N=34):
    """scythe_spin (0,45 s): ceifa. Abre as pernas e agacha-se torcido para a direita, com a gadanha deitada atrás do ombro; as ancas
    puxam, depois os ombros, depois a lâmina, que corre rente às coxas de um lado ao outro da frente e acaba atrás do lado esquerdo.
    O braço esquerdo aponta à frente enquanto ele se arma e recolhe-se ao peito para a lâmina passar por baixo. Os pés não saem do chão durante o corte."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.45)
    pe_d, pe_e = (-0.275, 0.075), (0.255, -0.170)
    return montar(
        ator, N, nome="scythe_spin",
        q=[(4, d(-0.030, -0.005, -0.060)), (8.4, d(-0.055, -0.035, -0.120)), (9.6, d(-0.055, -0.040, -0.125)), (ef, d(0.030, -0.090, -0.155)), (17.8, d(0.060, -0.085, -0.150)), (20.2, d(0.058, -0.083, -0.146)), (27, d(0.0, -0.010, -0.035)), (33, d(0, 0, 0))],
        qr=[(4, (0, 0, -9)), (8.4, (0, 0, -18)), (9.4, (0, 0, -18)), (13, (0, 0, 2)), (17.4, (0, 0, 17)), (20, (0, 0, 17)), (27, (0, 0, 3)), (32, (0, 0, 0))],
        Spine=[(4.4, (8, -6, 0)), (8.8, (12, -15, 0)), (10, (12, -15, 0)), (ef, (15, 6, 0)), (17.8, (13, 17, 0)), (20.4, (13, 17, 0)), (28, (2, 1, 0)), (33, (0, 0, 0))],
        Spine1=[(4.8, (5, -5, 0)), (9, (9, -15, 0)), (10.3, (9, -15, 0)), (ef + 0.3, (12, 5, 0)), (18.2, (9, 17, 0)), (20.8, (9, 17, 0)), (28.6, (2, 1, 0)), (33.5, (0, 0, 0))],
        Spine2=[(5.2, (2, -3, 0)), (9.2, (3, -9, 0)), (10.6, (3, -9, 0)), (ef + 0.6, (5, 4, 0)), (18.6, (4, 10, 0)), (21.2, (4, 10, 0)), (29.2, (1, 0, 0)), (34, (0, 0, 0))],
        Neck=[(9, (-4, 12, 0)), (10.6, (-4, 12, 0)), (ef, (-6, 0, 0)), (18, (-5, -8, 0)), (21, (-5, -8, 0)), (30, (0, 0, 0))],
        Head=[(9, (-8, 26, 0)), (10.6, (-8, 26, 0)), (ef, (-12, 0, 0)), (18.4, (-10, -16, 0)), (21.4, (-10, -15, 0)), (30, (0, 0, 0))],
        RightShoulder=[(8.8, (-10, 0, 0)), (10.2, (-10, 0, 0)), (ef, (10, 0, 0)), (17.8, (16, 0, 0)), (20.6, (15, 0, 0)), (28, (0, 0, 0))],
        LeftShoulder=[(8.8, (4, 0, 1)), (ef, (6, 0, 2)), (18, (8, 0, 3)), (21, (8, 0, 3)), (29, (0, 0, 0))],
        D=[(2, D0), (4, (-0.230, 0.070, 0.034, 6, -16)), (6.2, (*pe_d, 0.0, 0, -24)), (11, (*pe_d, 0.0, 0, -24)), (ef, (*pe_d, 0.0, 16, -20)), (21.5, (*pe_d, 0.0, 16, -20)), (24.5, (-0.220, 0.055, 0.034, 8, -14)), (27.5, D0)],
        E=[(8.6, E0), (10.4, (0.220, -0.130, 0.034, -4, 8)), (12.4, (*pe_e, 0.0, 0, 10)), (18.6, (*pe_e, 0.0, 0, 10)), (21, (0.215, -0.120, 0.032, 5, 9)), (23.5, E0)],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(1, G0), (3.6, (-0.470, -0.170, 1.060)), (6.4, (-0.510, 0.030, 0.960)), (8.6, (-0.440, 0.250, 0.930)), (9.6, (-0.430, 0.270, 0.925)), (11.5, (-0.560, 0.010, 0.870)), (13, (-0.510, -0.430, 0.800)), (ef, (-0.350, -0.640, 0.790)),
           (16, (-0.030, -0.740, 0.810)), (17.6, (0.240, -0.680, 0.845)), (19, (0.340, -0.600, 0.860)), (20.6, (0.340, -0.590, 0.865)), (23.8, (-0.120, -0.620, 1.080)), (27, (-0.370, -0.340, 1.180)), (30.5, G0), (N + 1, G0)],
        a=[(1, a0), (3.6, (-0.08, -0.74, 0.67)), (6.4, (-0.66, -0.72, 0.22)), (8.6, (-0.985, -0.16, 0.06)), (9.6, (-0.99, -0.12, 0.05)), (11.5, (-0.78, -0.62, 0.0)), (13, (-0.28, -0.96, -0.03)), (ef, (0.33, -0.94, -0.04)),
           (16, (0.90, -0.44, -0.02)), (17.6, (0.97, 0.22, 0.02)), (19, (0.76, 0.65, 0.06)), (20.6, (0.74, 0.67, 0.08)), (23.8, (0.44, -0.34, 0.83)), (27, (0.08, -0.17, 0.98)), (30.5, a0), (N + 1, a0)],
        chapa=[(8.6, 0.0), (10, 0.8), (19, 0.8), (22, 0.0)],
        # braço esquerdo preso ao peito (`segue`), em medidas da guarda: à frente do manto e da mozeta em todos os quadros
        segue=[(1, 1.0), (N + 1, 1.0)],
        mE=[(4, (0.110, -0.410, 1.130)), (8.6, (-0.035, -0.550, 1.215)), (10.2, (-0.035, -0.550, 1.215)), (12.6, (-0.035, -0.545, 1.240)), (ef + 0.3, (-0.010, -0.450, 1.290)), (17.4, (0.112, -0.355, 1.285)), (19, (0.120, -0.332, 1.280)), (21.4, (0.120, -0.332, 1.280)),
            (26, (0.135, -0.385, 1.170)), (32, anim.MAO_E_G[0])],
        mEy=[(4, (-0.55, -0.80, 0.05)), (8.6, (-0.30, -0.95, 0.05)), (12.6, (-0.30, -0.95, 0.10)), (17.2, (-0.65, -0.60, 0.45)), (21.4, (-0.65, -0.60, 0.45)), (32, anim.MAO_E_G[1])],
        mEx=[(4, (-0.50, 0.30, -0.70)), (8.6, (-0.20, 0.0, -0.97)), (12.6, (-0.20, 0.05, -0.97)), (17.2, (-0.45, 0.80, 0.30)), (21.4, (-0.45, 0.80, 0.30)), (32, anim.MAO_E_G[2])],
        dE=[(8, (0.35, 0.4, 0, 0)), (13, (0.30, 0.6, 0, 0)), (17.2, (1.4, 0.1, 0, 0)), (22, (1.6, 0, 0, 0)), (30, (anim.DEDOS_G, 0, 0, 0))],
        fio=[(3, 0.0), (6, 1.0), (13, 1.0), (17, 0.0)],
        pE=[(8.6, (0.55, 0.0, -0.85)), (21.5, (0.55, 0.0, -0.85)), (26, (0.88, 0.05, -0.20)), (31, anim.POLO_E_G)],
    )


def noite(ator, N=42):
    """ult_white_night (0,45 s): encolhe-se um instante, com a mão a caminho do peito (o corpo de quem leva um golpe), endireita-se e deita
    o cajado de través diante de si, nas duas mãos. Baixa-o um palmo, como quem fecha uma tampa, e pára seco no 0,45 s. A partir daí não
    mexe nada, nem ele: só o pano acaba de cair. Única silhueta com uma barra a toda a largura, corpo estreito e a prumo atrás dela."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.45)
    return montar(
        ator, N, nome="ult_white_night",
        q=[(4.5, d(0.0, 0.004, -0.050)), (5.5, d(0.0, 0.004, -0.050)), (11.6, d(0.0, 0.010, 0.012)), (12.4, d(0.0, 0.010, 0.012)), (ef, d(0.0, 0.004, -0.018)), (26, d(0.0, 0.004, -0.018)), (35, d(0.0, 0.0, -0.012)), (41, d(0, 0, 0))],
        qr=[(4.6, (4, 0, 0)), (11.6, (-3, 0, 0)), (26, (-3, 0, 0)), (36, (0, 0, 0))],
        Spine=[(4.8, (9, 0, 0)), (5.6, (9, 0, 0)), (11.8, (-5, 0, 0)), (ef, (-4, 0, 0)), (26.2, (-4, 0, 0)), (37, (0, 0, 0))],
        Spine1=[(5, (9, 0, 0)), (6, (9, 0, 0)), (12, (-7, 0, 0)), (ef, (-6, 0, 0)), (26.6, (-6, 0, 0)), (38, (0, 0, 0))],
        Spine2=[(5.2, (5, 0, 0)), (6.2, (5, 0, 0)), (12.2, (-5, 0, 0)), (ef, (-4, 0, 0)), (27, (-4, 0, 0)), (39, (0, 0, 0))],
        Neck=[(5.4, (6, 0, 0)), (12.4, (-6, 0, 0)), (ef, (-3, 0, 0)), (27, (-3, 0, 0)), (39, (0, 0, 0))],
        Head=[(5.6, (10, 0, 0)), (12.4, (-6, 0, 0)), (ef, (2, 0, 0)), (27, (2, 0, 0)), (34, (4, 0, 0)), (41, (0, 0, 0))],
        LeftShoulder=[(5, (12, 0, 0)), (12, (8, 0, 5)), (ef, (8, 0, 0)), (26, (8, 0, 0)), (35, (0, 0, 0))],
        RightShoulder=[(5, (8, 0, 0)), (12, (6, 0, -5)), (ef, (6, 0, 0)), (26, (6, 0, 0)), (35, (0, 0, 0))],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(1, G0), (5, (-0.375, -0.355, 1.190)), (8, (-0.335, -0.470, 1.290)), (11.6, (-0.310, -0.480, 1.365)), (12.4, (-0.310, -0.480, 1.365)), (ef, (-0.310, -0.480, 1.190)), (26.5, (-0.310, -0.480, 1.190)), (30, (-0.350, -0.460, 1.250)),
           (34, (-0.410, -0.310, 1.210)), (38, G0), (N + 1, G0)],
        a=[(1, a0), (5, (-0.06, 0.0, 1.0)), (8, (-0.60, 0.03, 0.80)), (11.4, (-1.0, 0.0, 0.0)), (26.5, (-1.0, 0.0, 0.0)), (30, (-0.60, 0.04, 0.80)), (34, (-0.05, 0.0, 1.0)), (38, a0), (N + 1, a0)],
        haste=[(9.8, 0.0), (11.8, 1.0), (26.5, 1.0), (30, 0.0)],
        vao=[(1, 0.50), (N + 1, 0.50)],
        mE=[(4.6, (0.130, -0.400, 1.120)), (5.4, (0.130, -0.400, 1.120)), (7, (0.180, -0.375, 1.270)), (8.6, (0.200, -0.335, 1.370)), (10, (0.200, -0.300, 1.395)), (11.8, (0.190, -0.430, 1.400)), (26.5, (0.190, -0.430, 1.220)), (30, (0.190, -0.430, 1.130)), (38, anim.MAO_E_G[0])],
        mEy=[(4.6, (-0.80, -0.40, 0.30)), (8, (-0.75, -0.60, 0.20)), (10, (-0.75, -0.62, 0.15)), (11.8, (0.0, -1.0, 0.0)), (26.5, (0.0, -1.0, 0.0)), (30, (-0.40, -0.90, 0.0)), (38, anim.MAO_E_G[1])],
        mEx=[(4.6, (-0.40, 0.75, -0.30)), (8, (-0.40, 0.30, -0.80)), (11, (0.0, 0.0, -1.0)), (26.5, (0.0, 0.0, -1.0)), (38, anim.MAO_E_G[2])],
        dE=[(5, (0.6, 0.2, 0, 0)), (8, (0.3, 0.5, 0, 0)), (11, (1.7, 0, 0, 0)), (27, (1.7, 0, 0, 0)), (30, (0.6, 0.3, 0, 0)), (39, (anim.DEDOS_G, 0, 0, 0))],
        manga=[(8.5, 0.0), (12, 0.7), (27, 0.7), (32, 0.0)],
        fio=[(3, 0.0), (6, 1.0), (31, 1.0), (37, 0.0)],
        pE=[(5, (0.80, -0.10, -0.60)), (12, (0.75, 0.20, -0.65)), (27, (0.75, 0.20, -0.65)), (39, anim.POLO_E_G)],
    )


def arrancar(ator, N=56):
    """ult_ossuary (0,90 s): não faz um feitiço, arranca a Besta da terra. Entra com o pé D e crava o cajado à frente num só tranco
    (0,40 s); de escora nele, desce de pernas abertas e mete a mão esquerda em garra no ar baixo; prende, o corpo puxa e nada sobe
    (0,60 a 0,80 s); de rompante, as pernas, o quadril e só depois o ombro levam a garra para cima e para trás, por fora do capuz.
    A mão passa o peito no 0,90 s. Fica inclinado para trás, escorado na haste, a olhar para uma coisa muito maior do que ele."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef, crava = seg(0.90), seg(0.40)
    T = (-0.450, -0.600, 0.0)
    E1, D1 = (0.235, 0.115, 0.0, 0.0, 24.0), (-0.210, -0.190, 0.0, 0.0, -16.0)
    def treme(v, a, b, k):                               # o esforço: a pose `v` a vibrar, de menos para mais, até rebentar
        return [(q, tuple(x + k * (q - a + 1) / (b - a + 1) * (1 if (q - a) % 3 == 0 else -0.5) * s for x, s in zip(v, (1, 0.6, 0.6)))) for q in range(a, b + 1)]
    pega = lambda x, y: (x, y, ator.Lg)                  # com a ponteira cravada só contam x e y: a mão corre na esfera em volta dela
    return montar(
        ator, N, nome="ult_ossuary",
        q=[(5, d(0.006, 0.030, 0.000)), (9, d(0.010, 0.030, 0.006)), (crava, d(0.004, -0.050, -0.105)), (18.6, d(0.012, -0.078, -0.170)), (25.4, d(0.012, -0.022, -0.150)),
           (ef, d(0.012, 0.020, -0.085)), (30.5, d(0.046, 0.070, -0.050)), (33, d(0.044, 0.062, -0.060)), (40.5, d(0.044, 0.060, -0.060)), (47, d(0.006, 0.012, -0.040)), (52, d(0, 0, -0.008)), (55, d(0, 0, 0))],
        qr=[(5, (-2, 0, 8)), (9, (-4, 0, 10)), (crava, (2, 2, 0)), (18.6, (-1, 6, -8)), (25.2, (-2, 6, -7)), (ef, (1, 2, 4)), (31, (-6, -4, 11)), (40.5, (-5, -4, 10)), (48, (0, 0, 3)), (53, (0, 0, 0))],
        Spine=[(5, (-2, 3, 0)), (9, (-5, 5, 0)), (crava, (7, -3, 0)), (18.8, (12, -8, -5)), *treme((12, -7, -5), 20, 26, 1.7), (ef + 0.3, (1, 0, 0)), (31.4, (-9, 4, 3)), (41, (-8, 4, 3)), (49, (1, 0, 0)), (54, (0, 0, 0))],
        Spine1=[(5.4, (-2, 3, 0)), (9.4, (-6, 5, 0)), (crava + 0.4, (6, -4, 0)), (19.2, (12, -8, -5)), *treme((12, -7, -5), 20, 26, 1.7), (ef + 0.8, (1, 0, 0)), (32, (-10, 5, 3)), (41.5, (-9, 4, 3)), (49.6, (1, 0, 0)), (55, (0, 0, 0))],
        Spine2=[(5.8, (-1, 2, 0)), (9.8, (-4, 3, 0)), (crava + 0.8, (3, -2, 0)), (19.6, (5, -5, -4)), (26.4, (6, -5, -4)), (ef + 1.4, (0, 0, 0)), (32.6, (-8, 3, 2)), (42, (-7, 3, 2)), (50, (1, 0, 0)), (55, (0, 0, 0))],
        Neck=[(9, (-2, -4, 0)), (crava + 1, (0, 2, 0)), (19, (-6, 7, 0)), (26, (-4, 7, 0)), (33.5, (-10, -7, -4)), (42.5, (-10, -6, -4)), (51, (0, 0, 0))],
        Head=[(9, (-4, -10, 0)), (crava + 1.2, (-8, 5, 0)), (19.4, (-24, 14, 0)), (24, (-22, 14, 0)), (26.6, (-10, 12, 0)), (30, (-6, -4, 0)), (34, (-14, -13, -5)), (42.5, (-20, -11, -5)), (51.5, (1, 0, 0)), (55, (0, 0, 0))],
        LeftShoulder=[(6, (0, 0, 2)), (11.5, (-4, 0, 6)), (18.4, (14, 0, -4)), *treme((17, 0, -6), 20, 25, 2.0), (ef, (6, 0, 2)), (31.5, (-7, 0, 10)), (41, (-6, 0, 9)), (50, (0, 0, 0))],
        RightShoulder=[(6, (2, 0, -4)), (9, (2, 0, -7)), (crava, (12, 0, 2)), (25, (12, 0, 2)), (31, (12, 0, 0)), (41, (12, 0, 0)), (49, (0, 0, 0))],
        E=[(1.5, E0), (4, (0.182, 0.045, 0.032, 4, 15)), (6.5, E1), (47, E1), (49.5, (0.180, 0.045, 0.030, 5, 15)), (52.5, E0)],
        D=[(6.5, D0), (9.5, (-0.170, -0.110, 0.080, -10, -10)), (crava - 0.4, D1), (26, D1), (31, (*D1[:3], -8, D1[4])), (41, (*D1[:3], -6, D1[4])), (43.5, D1), (46.5, (-0.168, -0.105, 0.040, 6, -10)), (50, D0)],
        modo=[(1, 1.0), (crava - 0.6, 1.0), (crava, 0.0), (43, 0.0), (43.8, 1.0), (N + 1, 1.0)],
        T=[(1, T), (N + 1, T)],
        G=[(1, G0), (4.5, g(0.010, 0.000, 0.090)), (8.6, (-0.440, -0.330, 1.390)), (10, (-0.445, -0.380, 1.385)), (crava, pega(-0.465, -0.500)), (18, pega(-0.465, -0.530)), *[(q, pega(-0.465 + 0.004 * (-1) ** q, -0.523 + 0.002 * (q - 20))) for q in range(20, 26)], (31.5, pega(-0.500, -0.375)), (43, pega(-0.500, -0.380)),
           (46.5, (-0.510, -0.370, 1.235)), (50.5, (-0.500, -0.265, 1.175)), (54.5, G0), (N + 1, G0)],
        a=[(1, a0), (5, (-0.04, 0.06, 1.0)), (9, (-0.03, 0.17, 0.99)), (crava, (-0.013, 0.087, 0.996)), (43, (-0.022, 0.17, 0.985)), (46.5, (-0.010, 0.09, 1.0)), (50.5, (-0.005, 0.02, 1.0)), (54.5, a0), (N + 1, a0)],
        mE=[(5, (0.200, -0.330, 1.120)), (9, (0.380, -0.230, 1.300)), (12, (0.450, -0.270, 1.390)), (15, (0.380, -0.560, 1.080)), (18.4, (0.250, -0.675, 0.750)), (20, (0.248, -0.665, 0.740)), (25.4, (0.250, -0.625, 0.805)),
            (ef, (0.350, -0.440, 1.220)), (30.6, (0.395, 0.000, 1.735)), (33.4, (0.375, 0.050, 1.705)), (41, (0.373, 0.050, 1.715)), (44.5, (0.440, -0.180, 1.490)), (48, (0.360, -0.400, 1.235)), (53, anim.MAO_E_G[0])],
        mEy=[(9, (0.10, -0.80, 0.60)), (12, (0.25, -0.60, 0.75)), (15, (-0.05, -0.90, -0.30)), (18.2, (-0.05, -0.55, -0.83)), (25.4, (-0.05, -0.62, -0.78)), (ef, (0.05, -0.90, 0.40)), (30.8, (0.25, -0.30, 0.92)), (41, (0.22, -0.34, 0.91)),
             (46.5, (-0.10, -0.95, 0.20)), (52, anim.MAO_E_G[1])],
        mEx=[(9, (-0.60, -0.40, -0.60)), (12, (-0.50, -0.60, -0.40)), (15, (-0.70, 0.30, -0.60)), (18.2, (-0.55, 0.75, -0.35)), (25.4, (-0.55, 0.75, -0.35)), (ef, (-0.75, 0.25, 0.55)), (30.8, (-0.70, -0.60, 0.20)), (41, (-0.70, -0.60, 0.20)),
             (46.5, (-0.70, 0.30, 0.30)), (52, anim.MAO_E_G[2])],
        dE=[(5, (1.0, 0.2, 0, 0)), (11, (0.25, 1.0, 0.4, 0)), (17, (0.30, 1.0, 0.4, 0)), (19.5, (1.45, 0.5, 0.4, 0)), (26, (1.60, 0.4, 0.4, 0)), (31, (1.10, 0.9, 0.7, 0)), (41, (1.0, 0.9, 0.6, 0)), (47, (0.7, 0.4, 0.2, 0)), (53, (anim.DEDOS_G, 0, 0, 0))],
        garra=[(16, 0.0), (19.5, 0.45), (26, 0.40), (30.5, 1.0), (42, 1.0), (48, 0.0)],
        trem=[(19, 0.0), (22, 3.0), (25.4, 5.0), (30, 1.0), (36, 2.0), (42, 0.0)],
        manga=[(5, 0.0), (12, 0.6), (18, 0.5), (26, 0.5), (31, 0.9), (41, 0.9), (50, 0.0)],
        fio=[(3, 0.0), (6, 1.0), (44, 1.0), (50, 0.0)],
        pE=[(9, (0.80, 0.30, -0.50)), (18, (0.85, 0.10, -0.40)), (25.4, (0.85, 0.15, -0.40)), (ef, (0.80, 0.30, -0.55)), (31, (0.75, 0.40, -0.45)), (41, (0.75, 0.40, -0.45)), (46, (0.70, 0.25, -0.60)), (52, anim.POLO_E_G)],
    )


# --------------------------------------------------------------------------
# Arma curta (espada, faca, maça): só parado, andar e correr. Sem haste até ao chão, a mão direita tem lugar e mira próprios:
#     P     meio da pega, no mundo          A     para onde a arma aponta
# --------------------------------------------------------------------------
FK_SOMA = ("Spine", "Spine1", "Spine2", "Neck", "Head", "LeftShoulder", "RightShoulder")


def guarda_curta(ator):
    """Parado com arma curta: cotovelo direito em baixo e junto do corpo, antebraço a subir para a frente e a varinha a continuá-lo para
    cima (a câmera do jogo está a 42 graus: mais deitada, vista de frente vira um ponto). O braço esquerdo cai: cotovelo para baixo
    e para trás, para a manga pousar ao longo da anca."""
    return dict(anim.estado_guarda(ator), **{
        "Spine": (-1.0, 2.0, 0.0), "Spine1": (-1.0, 2.0, 0.0), "Spine2": (-1.0, 1.5, 0.0), "Neck": (0.0, -2.0, 0.0), "Head": (1.0, -3.0, 0.0),
        "RightShoulder": (2.0, 0.0, 0.0), "mE": (0.350, -0.335, 1.065), "mEy": (0.05, -0.86, -0.50), "mEx": (-0.93, 0.10, -0.30), "pE": (0.30, 0.55, -1.00),
        "dE": (1.75, 0.0, 0.0, 0.0), "P": (-0.440, -0.420, 1.225), "vara": (26.0, 62.0), "sw": 16.0})


def rumo(az, el):
    """Direção no mundo: `az` 0 = para a frente dele, positivo = para a direita dele; `el` positivo = para cima (graus)."""
    from mathutils import Vector
    a, e = math.radians(az), math.radians(el)
    return Vector((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def polo_do_braco(u, sw):
    """Para onde aponta o cotovelo de um braço cuja linha ombro-punho é `u`: 0 = para baixo, 90 = para fora (graus)."""
    from mathutils import Vector
    baixo = Vector((0, 0, -1))
    fora = baixo.cross(u).normalized()
    return (baixo - u * baixo.dot(u)).normalized() * math.cos(math.radians(sw)) + fora * math.sin(math.radians(sw))


def ombro_d(ator, c):
    d = anim.Quadro()
    d.fk, d.quadril = c.fk, c.quadril
    return ator.esq.mundo(ator.resolver(d))[P + "RightArm"].translation.copy()


def ossos_do_braco(ator):
    r = ator.esq.rest
    a, b, c = (r[P + "Right" + o].translation for o in ("Arm", "ForeArm", "Hand"))
    return (b - a).length, (c - b).length


def mao_no_braco(ator, S, H, polo, v, solta=None, encaixe=None):
    """Mão direita no punho `H`, com a varinha a apontar para `v` e a palma no plano do antebraço: o punho só dobra para o lado do mínimo
    ou do polegar, nunca de costas nem de palma. `solta` = o mais que a varinha se afasta do antebraço (graus): DESVIO em guarda e no
    tiro; mais do que isso arma o pulso para trás, para o lado do polegar."""
    from mathutils import Matrix, Vector
    _, d, desvio = encaixe or VARA
    L1, L2 = ossos_do_braco(ator)
    D = H - S
    n = min(D.length, (L1 + L2) * 0.9999)
    u = D.normalized()
    a = (L1 * L1 - L2 * L2 + n * n) / (2 * n)
    pp = (polo - u * polo.dot(u)).normalized()
    K = S + u * a + pp * math.sqrt(max(L1 * L1 - a * a, 0.0))
    f, v = (S + u * n - K).normalized(), v.normalized()
    r = math.hypot(d[1], d[2])                           # a varinha entra na palma: nunca fica mais em linha com o antebraço do que isso
    g = min(max(f.angle(v), math.acos(min(r, 1.0)) + 1e-4), math.radians(desvio if solta is None else solta))
    w = math.atan2(d[2], d[1]) - math.acos(min(math.cos(g) / r, 1.0))        # o que o punho dobra para o mínimo
    lado = (v - f * f.dot(v)).normalized()
    v = f * math.cos(g) + lado * math.sin(g)

    def base(x, y):
        y = (y - x * x.dot(y)).normalized()
        return Matrix((x, y, x.cross(y))).transposed()
    M = (base(f, v) @ base(Vector((0, math.cos(w), math.sin(w))), Vector(d).normalized()).transposed()).to_4x4()
    M.translation = S + u * n
    return M


NA_PALMA = 57.0                                  # graus que a varinha está rodada na palma, do polegar para os dedos (igual ao de kits/varinha.py)
PARA_DENTRO = 5.6                                # e o que entra na palma
PEGA = (-0.0322, 0.1045, 0.0097)                 # meio do punho da varinha, no osso da mão direita
DESVIO = 12.0                                    # o mais que a varinha se afasta do antebraço (graus) fora da chicotada; o punho dobra 22


def rumo_na_mao(na_palma, dentro=0.0):
    """Para onde a arma aponta, no osso da mão direita."""
    t, d = math.radians(na_palma), math.radians(dentro)
    return (-math.sin(d), math.sin(t) * math.cos(d), math.cos(t) * math.cos(d))


# encaixe = (meio da pega, rumo no osso da mão, desvio máximo)
VARA = (PEGA, rumo_na_mao(NA_PALMA, PARA_DENTRO), DESVIO)
LANCA_NA_MAO = ((-0.034, 0.089, 0.012), rumo_na_mao(0.0), 180.0)      # o cajado deitado da drink_run: atravessado na mão, como sempre


# Dedos da direita na varinha (graus): indicador quase esticado e polegar deitado, os dois ao comprido dela; o médio apoia; o anular e o
# mindinho dobram à volta do punho. Vêm de PEGA em conceitos/varinha_3.py, achados por contacto com a malha da mão.
DEDOS_VARA = {P + "RightHand" + k: v for k, v in {
    "Index1": (0.1, 1.3, 4.8), "Index2": (0, 1.0, 4.9), "Index3": (0, 1.0, 4.9), "Middle1": (-0.1, -0.4, 20.0), "Middle2": (0.3, 1.2, 30.0), "Middle3": (0.3, 0.7, 48.3),
    "Ring1": (-9.4, -10.8, 81.5), "Ring2": (-5.6, -5.9, 86.7), "Ring3": (-1.8, -5.4, 35.9), "Pinky1": (-16.2, -16.8, 87.9), "Pinky2": (-3.6, -8.8, 44.1), "Pinky3": (-0.5, -3.6, 14.6),
    "Thumb1": (-2.7, 14.9, -34.1), "Thumb2": (0, 0, 0), "Thumb3": (0, 0, 0)}.items()}


def braco_da_vara(ator, c, P_, v, sw, encaixe=None):
    """Põe o meio da pega em `P_` (mundo) com a arma a apontar para `v`; `sw` é o giro do cotovelo."""
    from mathutils import Vector
    S, P_, v = ombro_d(ator, c), Vector(P_), Vector(v).normalized()
    H = P_ - (P_ - S).normalized() * 0.09
    for _ in range(12):
        c.polo_d = polo_do_braco((H - S).normalized(), sw)
        c.mao_d = mao_no_braco(ator, S, H, c.polo_d, v, encaixe=encaixe)
        H = P_ - c.mao_d.to_3x3() @ Vector((encaixe or VARA)[0])
    return c


def montar_curta(ator, N, nome=None, **canais):
    """Como `montar`, para a arma curta; sai da guarda_curta e volta a ela. O braço direito é dito como se fala dele:
    `braco` = (rumo e altura da linha ombro-punho, dobra do cotovelo, giro do cotovelo para fora) e `vara` = (rumo, altura), em graus. `solta` = quanto a varinha
    se pode afastar do antebraço (DESVIO, se não se disser): mais, o pulso está armado; de volta a DESVIO de repente, é a chicotada."""
    from mathutils import Vector
    g = guarda_curta(ator)
    c0 = anim.canais(ator, 1, **{k: [(1, v), (2, v)] for k, v in g.items() if k not in ("P", "vara", "sw")})[0]
    braco_da_vara(ator, c0, g["P"], rumo(*g["vara"]), g["sw"])
    d = c0.mao_d.translation - ombro_d(ator, c0)
    L1, L2 = ossos_do_braco(ator)
    dobra = 180 - math.degrees(math.acos((L1 * L1 + L2 * L2 - d.length_squared) / (2 * L1 * L2)))
    g["braco"] = (math.degrees(math.atan2(-d.x, -d.y)), math.degrees(math.asin(d.z / d.length)), dobra, g.pop("sw"))
    del g["P"]
    fim, chaves = dict(g, manga=MANGA_CURTA, solta=DESVIO), {}
    for k, v1 in fim.items():
        ks = list(canais.pop(k, None) or [])
        if k in FK_SOMA:                         # estes somam-se à guarda, como no `montar`
            ks = [(q, tuple(a + b for a, b in zip(v, v1))) for q, v in ks]
        if not ks or ks[0][0] > 1:
            ks = [(1, v1)] + ks
        if ks[-1][0] < N + 1:
            ks.append((N + 1, v1))
        chaves[k] = [(q, tuple(v) if isinstance(v, (tuple, list, Vector)) else v) for q, v in ks]
    assert not canais, canais
    CURVAS[nome] = f = {k: anim.Curva(ks) for k, ks in chaves.items()}
    quadros = anim.canais(ator, N, **{k: v for k, v in chaves.items() if k not in ("braco", "vara", "manga", "solta")})
    for i, c in enumerate(quadros):
        az, el, dobra, sw = f["braco"](i + 1)
        u, S = rumo(az, el), ombro_d(ator, c)
        c.polo_d = polo_do_braco(u, sw)
        n = math.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * math.cos(math.radians(max(dobra, 1.0))))
        c.mao_d = mao_no_braco(ator, S, S + u * n, c.polo_d, rumo(*f["vara"](i + 1)), max(DESVIO * 0.6, f["solta"](i + 1)))
        braco_do_livro(ator, c, f["manga"](i + 1))
        c.fk.update(DEDOS_VARA)
    return quadros


MANGA_CURTA = 0.25                               # quanto o antebraço esquerdo roda para a boca da manga ficar para baixo


def _curto_do_ciclo(ator, c, f, tronco, dP=(0, 0, 0), dA=(0, 0, 0), dE=(0, 0, 0), dEy=(0, 0, 0)):
    """Troca o tronco e os braços de um quadro pelos da arma curta; quadril e pés ficam."""
    from mathutils import Vector
    g = guarda_curta(ator)
    c.fk = anim._fk(anim.GUARDA, {k: tuple(a + b for a, b in zip(g[k], tronco.get(k, (0, 0, 0)))) for k in FK_SOMA}, ator)
    c.fk.update(anim.dedos_esq(g["dE"][0], q=0))
    c.fk.update(DEDOS_VARA)
    c.terco = (anim.terco_na_mao(g["dE"][0]), 0.0)
    braco_da_vara(ator, c, Vector(g["P"]) + Vector(dP), rumo(*g["vara"]) + Vector(dA), g["sw"])
    c.mao_e = anim.mao_esq(Vector(g["mE"]) + Vector(dE), Vector(g["mEy"]) + Vector(dEy), g["mEx"])
    c.polo_e = Vector(g["pE"])
    braco_do_livro(ator, c, MANGA_CURTA)
    return c


def parado_curto(ator, N=96):
    """idle_light-loop: o peso está todo nas pernas, passa devagar de uma para a outra; a arma vai atrás da respiração,
    e a cabeça percorre quem está à frente, sem pressa."""
    from mathutils import Vector
    out, o = [], anim._onda
    for q in range(N + 1):
        f = q / N
        resp, peso = o(f, (1.0, 1, 0.26), (0.18, 2, 0.20)), o(f, (1.0, 1, 0.55))
        c = anim.quadro_guarda(ator, q)
        c.quadril = (anim.QUADRIL_G + Vector((0.014 * peso, 0, 0.002 * resp)), anim.rot_mundo(0, 1.4 * peso, 0.8 * peso))
        _curto_do_ciclo(ator, c, f, {
            "Spine": (0.5 * resp, -0.7 * peso, -0.9 * peso), "Spine1": (-1.4 * resp, 0, -0.4 * peso), "Spine2": (-1.1 * resp, 0, 0),
            "Neck": (0.7 * resp, 0, 0), "Head": (o(f, (1.6, 1, 0.42)), o(f, (3.4, 1, 0.74), (1.3, 2, 0.12)), 0),
            "LeftShoulder": (0, 0, 1.1 * resp), "RightShoulder": (0, 0, -1.1 * resp)},
            dP=(0.007 * peso, -0.003 * resp, 0.008 * o(f, (1.0, 1, 0.33))), dA=(0.022 * o(f, (1.0, 1, 0.62)), 0.018 * o(f, (1.0, 1, 0.38)), 0),
            dE=(0.008 * peso, -0.003 * resp, 0.007 * o(f, (1.0, 1, 0.31))))
        out.append(c)
    return anim.solas_no_chao(ator, out)


def andar_curto(ator, N=36):
    """walk_light-loop: os pés e o quadril são os do walk-loop. Sem cajado, o tronco não pende para a direita: vai direito e
    trava o ombro da arma; o braço esquerdo, livre, é que balança."""
    out, o = anim.andar(ator, N), anim._onda
    for q, c in enumerate(out):
        f = (q + 25) / N % 1.0
        yaw_q, roll_q, omb = o(f, (5.0, 1, 0.0)), o(f, (3.6, 1, 0.22), (0.8, 2, 0.12)), o(f, (-5.0, 1, 0.05))
        x, _, z = c.quadril[0]
        tw, bob = omb - yaw_q, z - 0.957
        frente = o(f, (1.0, 1, 0.56))            # o braço direito vai à frente com o pé esquerdo
        _curto_do_ciclo(ator, c, f, {
            "Spine": (2.6 + o(f, (1.2, 2, 0.12)), tw * 0.3, -roll_q * 0.38), "Spine1": (2.4 + o(f, (1.2, 2, 0.15)), tw * 0.35, -roll_q * 0.36),
            "Spine2": (0.8 + o(f, (0.9, 2, 0.18)), tw * 0.35, -roll_q * 0.24), "Neck": (0.6 + o(f, (1.6, 2, 0.21)), -omb * 0.5, 0),
            "Head": (-4.6 + o(f, (2.2, 2, 0.26), (0.8, 1, 0.25)), -omb * 0.5 + o(f, (1.2, 1, 0.40)), roll_q * 0.3),
            "RightShoulder": (o(f, (2.0, 1, 0.58)), 0, -o(f, (1.5, 2, 0.12))), "LeftShoulder": (o(f, (3.0, 1, 0.08)), 0, o(f, (1.5, 2, 0.12)))},
            dP=(x * 0.7 + 0.012 * frente, -0.030 - 0.042 * frente, bob * 1.0 - 0.020 + 0.014 * frente + o(f, (0.007, 2, 0.19))),
            dA=(0.03 * frente, -0.02 + o(f, (0.05, 1, 0.64), (0.025, 2, 0.24)), 0),
            dE=(x * 0.7 + 0.014 - 0.014 * o(f, (1.0, 1, 0.10)), -0.058 - 0.060 * o(f, (1.0, 1, 0.07)), bob + 0.014 + 0.022 * o(f, (1.0, 1, 0.07)) + o(f, (0.006, 2, 0.20))),
            dEy=(0, -0.10 * o(f, (1.0, 1, 0.12)), 0.16 * o(f, (1.0, 1, 0.12))))
    return out


def correr_curto(ator, N=20):
    """run_light-loop: os pés e o quadril são os do run-loop. A arma vai à frente do ombro direito e afastada dele; os dois
    braços bombeiam curto, de cotovelo dobrado."""
    out, o = anim.correr(ator, N), anim._onda
    for q, c in enumerate(out):
        f = (q + 13) / N % 1.0
        yaw_q, roll_q, omb = o(f, (7.0, 1, 0.0)), o(f, (3.2, 1, 0.20)), o(f, (-8.0, 1, 0.05))
        x, _, z = c.quadril[0]
        tw, bob, frente, fe = omb - yaw_q, z - 0.957, o(f, (1.0, 1, 0.54)), o(f, (1.0, 1, 0.05))
        _curto_do_ciclo(ator, c, f, {
            "Spine": (4 + o(f, (2.0, 2, 0.18)), tw * 0.3, -roll_q * 0.35), "Spine1": (4 + o(f, (1.8, 2, 0.21)), tw * 0.35, -roll_q * 0.3),
            "Spine2": (2 + o(f, (1.2, 2, 0.24)), tw * 0.35, -roll_q * 0.1), "Neck": (-4 + o(f, (1.5, 2, 0.27)), -omb * 0.5, 0),
            "Head": (-12 + o(f, (2.5, 2, 0.32)), -omb * 0.45, roll_q * 0.3),
            "RightShoulder": (o(f, (3.0, 1, 0.56)), 0, -2 - o(f, (2.0, 2, 0.18))), "LeftShoulder": (o(f, (3.0, 1, 0.07)), 0, 2 + o(f, (2.0, 2, 0.18)))},
            dP=(-0.020 + x * 0.7 + 0.030 * frente, -0.105 - 0.075 * frente, bob * 1.0 + 0.010 + 0.035 * frente + o(f, (-0.014, 2, 0.20))),
            dA=(0.05 * frente, -0.05 + o(f, (0.08, 1, 0.64), (0.04, 2, 0.28)), 0),
            dE=(-0.030 + x * 0.7 - 0.030 * fe, -0.100 - 0.080 * fe, bob + 0.085 + 0.060 * fe + o(f, (-0.012, 2, 0.20))),
            dEy=(-0.35 - 0.12 * fe, 0, 0.62 + 0.18 * fe))
    return out


def raio(ator, N=30):
    """staff_bolt (0,30 s): estocada curta. O cajado sai do chão e deita para a frente enquanto o ombro direito e a mão recuam; o pé
    esquerdo entra e o quadril empurra a cabeça do cajado em linha reta para a frente, à altura do peito. A bola sai dela, a haste
    dá um coice curto e ele segura. A esquerda aponta o alvo na armação e recolhe para a anca no golpe, de contrapeso."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.30)
    passo = (0.140, -0.265)
    return montar(
        ator, N, nome="staff_bolt",
        q=[(3, d(-0.010, 0.022, -0.012)), (6.2, d(-0.022, 0.048, -0.030)), (ef, d(0.006, -0.120, -0.052)), (11.6, d(0.010, -0.138, -0.060)), (16, d(0.008, -0.128, -0.054)),
           (22, d(0.002, -0.050, -0.022)), (26, d(0, -0.008, -0.006)), (29, d(0, 0, 0))],
        qr=[(3, (0, 0, -6)), (6.2, (-2, 1, -17)), (ef, (4, -1, 13)), (11.8, (4, -1, 15)), (16.5, (3, -1, 13)), (24, (1, 0, 2)), (28, (0, 0, 0))],
        Spine=[(3.2, (-1, -2, 0)), (6.6, (-5, -7, 0)), (ef + 0.2, (8, 6, 0)), (12, (9, 8, 0)), (17, (7, 7, 0)), (24, (2, 1, 0)), (28, (0, 0, 0))],
        Spine1=[(3.6, (-1, -2, 0)), (7, (-5, -7, 0)), (ef + 0.4, (7, 6, 0)), (12.4, (8, 8, 0)), (17.5, (6, 7, 0)), (25, (1, 1, 0)), (29, (0, 0, 0))],
        Spine2=[(4, (0, -1, 0)), (7.2, (-3, -4, 0)), (ef + 0.6, (3, 5, 0)), (12.8, (4, 6, 0)), (18, (3, 5, 0)), (26, (0, 1, 0)), (29, (0, 0, 0))],
        Neck=[(6.8, (3, 9, 0)), (ef, (-6, -8, 0)), (13, (-7, -11, 0)), (18, (-6, -10, 0)), (26, (0, 0, 0))],
        Head=[(4, (0, 7, 0)), (6.8, (2, 20, 0)), (ef, (-13, -14, 0)), (13, (-15, -20, 0)), (18, (-13, -18, 0)), (25, (-2, -2, 0)), (29, (0, 0, 0))],
        RightShoulder=[(6.4, (-8, 0, -4)), (ef, (10, 0, -1)), (13, (5, 0, 0)), (18, (4, 0, 0)), (26, (0, 0, 0))],
        LeftShoulder=[(6.4, (9, 0, 0)), (ef, (-9, 0, 2)), (17, (-8, 0, 1)), (26, (0, 0, 0))],
        E=[(4.6, E0), (6.8, (0.142, -0.150, 0.045, -8, 7)), (ef - 1.2, (*passo, 0.0, -5, 6)), (ef + 0.4, (*passo, 0.0, 0, 6)), (17.5, (*passo, 0.0, 0, 6)),
           (20, (0.142, -0.155, 0.034, 8, 7)), (23, E0)],
        D=[(7, D0), (ef + 0.5, (*D0[:2], 0.007, 18, D0[4])), (17, (*D0[:2], 0.006, 16, D0[4])), (22, D0)],
        modo=[(1, 1.0), (N + 1, 1.0)],
        G=[(1, G0), (2.6, g(-0.015, 0.030, 0.045)), (4.6, (-0.475, -0.170, 1.215)), (6.4, (-0.470, -0.095, 1.195)), (7.2, (-0.462, -0.120, 1.190)), (8.6, (-0.400, -0.420, 1.205)),
           (ef, (-0.322, -0.745, 1.205)), (11, (-0.322, -0.748, 1.205)), (12.4, (-0.332, -0.690, 1.222)), (16.5, (-0.334, -0.695, 1.214)), (20.5, (-0.400, -0.420, 1.225)),
           (24, g(-0.004, -0.03, 0.040)), (26.5, G0), (N + 1, G0)],
        a=[(1, a0), (2.6, (-0.03, -0.10, 0.99)), (4.6, (0.06, -0.62, 0.78)), (6.4, (0.13, -0.88, 0.45)), (7.2, (0.13, -0.90, 0.41)), (8.6, (0.10, -0.965, 0.24)),
           (ef, (0.07, -0.985, 0.16)), (11, (0.07, -0.985, 0.16)), (12.4, (0.07, -0.965, 0.25)), (16.5, (0.07, -0.97, 0.22)), (20.5, (0.03, -0.72, 0.69)),
           (24, (-0.02, -0.16, 0.98)), (26.5, a0), (N + 1, a0)],
        mE=[(3, (0.190, -0.400, 1.120)), (6.4, (0.205, -0.520, 1.185)), (7.2, (0.210, -0.520, 1.185)), (ef, (0.370, -0.260, 1.095)), (12, (0.395, -0.205, 1.085)), (17.5, (0.385, -0.215, 1.085)),
            (23, (0.265, -0.320, 1.095)), (28, anim.MAO_E_G[0])],
        mEy=[(6.4, (-0.15, -0.97, 0.15)), (7.2, (-0.15, -0.97, 0.15)), (ef, (-0.10, -0.90, -0.42)), (12, (-0.05, -0.88, -0.46)), (17.5, (-0.10, -0.88, -0.44)), (23, (-0.55, -0.75, -0.20)), (28, anim.MAO_E_G[1])],
        mEx=[(6.4, (-0.75, 0.10, -0.65)), (7.2, (-0.75, 0.10, -0.65)), (ef, (-0.95, 0.12, -0.10)), (17.5, (-0.95, 0.12, -0.10)), (23, (-0.65, 0.60, 0.0)), (28, anim.MAO_E_G[2])],
        dE=[(5, (0.35, 0.4, 0, 0)), (7.4, (0.25, 0.5, 0, 0)), (ef, (1.5, 0, 0, 0)), (18, (1.6, 0, 0, 0)), (25, (anim.DEDOS_G, 0, 0, 0))],
        manga=[(3, 0.0), (6, 0.5), (8, 0.5), (11, 0.0)],
        pE=[(6.4, (0.90, 0.10, -0.25)), (ef, (0.72, 0.60, -0.10)), (17.5, (0.72, 0.60, -0.10)), (26, anim.POLO_E_G)],
    )


# --------------------------------------------------------------------------
# Ações parciais: tocam por cima de outra, só nos ossos da máscara (os filhos vão com eles). O resto do arquivo é o parado, imóvel.
# --------------------------------------------------------------------------
BEBE = ("LeftShoulder", "Neck")
FRASCO = (0.066, 0.085, 0.0)          # meio do bojo do frasco na mão esquerda (m); a boca dele aponta para +Z da mão, o lado do polegar
FRASCO_BOCA = 0.077                   # do meio do bojo à boca (forma A de conceitos/frasco.py: bojo de 96 mm, vidro de 125 mm)


def na_mascara(nome, raizes=None):
    """Todos os ossos que a ação parcial `nome` mexe (ou só os que descendem de `raizes`)."""
    return [b.name for b in arm.data.bones if any(P + r in [b.name] + [p.name for p in b.parent_recursive] for r in raizes or NOVAS[nome]["mascara"])]


def frasco_na_boca(W, vira=0.0):
    """Mão esquerda com a boca do frasco nos lábios, no referencial da cabeça: `vira` = graus que o fundo sobe."""
    from mathutils import Vector
    H = W[P + "Head"]
    R = H.to_3x3()
    t = math.radians(8 + vira)
    fundo = Vector((0, math.sin(t), math.cos(t)))            # da boca do frasco para o fundo: para a frente do rosto e para cima
    a = -fundo
    y = Vector((-0.42, 0.90, 0.0))                          # dedos para cima e por cima do frasco; o antebraço vem de baixo e da esquerda
    y = (y - a * y.dot(a)).normalized()
    x = y.cross(a)
    meio = Vector((0.0, 0.012, 0.142)) + fundo * FRASCO_BOCA
    pulso = meio - x * FRASCO[0] - y * FRASCO[1]
    return anim.mao_esq(H @ pulso, R @ y, R @ x)


VARINHA = ("Spine",)


def varinha_1(ator, N=21):
    """wand_1 (0,12 s): seco e direto. A mão recolhe curto para junto do ombro e o pulso arma a ponta para cima; o braço vai em frente e
    o pulso só estala no fim, de cima para baixo, com a ponta no alvo. Segura um instante, a ponta sobe e ele recolhe."""
    ef = seg(0.12)
    return montar_curta(
        ator, N, nome="wand_1",
        Spine=[(2.6, (-1, -2, 0)), (ef, (2, 2, 0)), (6.2, (2, 3, 0)), (9, (2, 3, 0)), (15, (0, 1, 0)), (20, (0, 0, 0))],
        Spine1=[(2.7, (-1, -2, 0)), (ef, (1, 2, 0)), (6.4, (2, 3, 0)), (9.2, (1, 3, 0)), (15.5, (0, 1, 0)), (20, (0, 0, 0))],
        Spine2=[(2.8, (0, -2, 0)), (ef, (0, 2, 0)), (6.6, (0, 2, 0)), (9.4, (0, 2, 0)), (16, (0, 0, 0)), (21, (0, 0, 0))],
        Neck=[(3, (0, 3, 0)), (ef, (-1, -3, 0)), (6.6, (-1, -4, 0)), (10, (-1, -3, 0)), (17, (0, 0, 0))],
        Head=[(3, (0, 3, 0)), (ef, (-2, -3, 0)), (6.8, (-3, -4, 0)), (10, (-2, -4, 0)), (17, (0, 0, 0))],
        RightShoulder=[(2.7, (-2, 0, 0)), (ef, (4, 0, -7)), (6.5, (4, 0, -8)), (10, (3, 0, -7)), (17, (0, 0, 0))],
        braco=[(2.7, (30, -26, 112, 20)), (3.6, (22, -18, 74, 18)), (ef, (13, -12, 30, 14)), (5.8, (12, -12, 24, 14)), (8.6, (12, -12, 27, 14)), (12, (16, -17, 48, 14))],
        mE=[(8, (0.352, -0.385, 1.115)), (18, (0.350, -0.388, 1.120))],
        vara=[(2.7, (20, 95)), (3.6, (10, 55)), (4.4, (3, 9)), (5.6, (2, 3)), (8.6, (3, 7)), (12, (8, 22))],
        solta=[(2.7, 38.0), (3.6, 36.0), (4.4, 14.0), (5.6, 12.0), (N + 1, 12.0)],
    )


def varinha_2(ator, N=23):
    """wand_2 (0,12 s): vem do outro lado. A mão cruza baixo para diante do peito com a ponta armada para a esquerda dele, palma para baixo,
    e abre de revés para a direita; o pulso estala quando a ponta passa pelo alvo e o braço acaba um pouco aberto."""
    ef = seg(0.12)
    return montar_curta(
        ator, N, nome="wand_2",
        Spine=[(2.6, (0, 4, 0)), (ef, (2, -1, 0)), (6.2, (2, -3, 0)), (9.5, (2, -3, 0)), (16, (0, -1, 0)), (22, (0, 0, 0))],
        Spine1=[(2.7, (0, 4, 0)), (ef, (1, -1, 0)), (6.4, (1, -3, 0)), (9.7, (1, -3, 0)), (16.5, (0, -1, 0)), (22, (0, 0, 0))],
        Spine2=[(2.8, (0, 3, 0)), (ef, (0, -1, 0)), (6.6, (0, -2, 0)), (9.9, (0, -2, 0)), (17, (0, 0, 0)), (23, (0, 0, 0))],
        Neck=[(3, (0, -4, 0)), (ef, (-1, 1, 0)), (6.6, (-1, 3, 0)), (10.5, (-1, 3, 0)), (18, (0, 0, 0))],
        Head=[(3, (0, -5, 0)), (ef, (-3, 1, 0)), (6.8, (-3, 3, 0)), (10.5, (-2, 3, 0)), (18, (0, 0, 0))],
        RightShoulder=[(2.7, (6, 0, 0)), (ef, (2, 0, -7)), (7, (0, 0, -8)), (10, (0, 0, -7)), (18, (0, 0, 0))],
        braco=[(2.7, (-14, -28, 92, 24)), (3.6, (4, -21, 66, 22)), (ef, (18, -13, 32, 18)), (6.0, (26, -12, 25, 16)), (9.5, (26, -13, 28, 16)), (12.5, (26, -17, 48, 15))],
        mE=[(8, (0.352, -0.385, 1.115)), (19.5, (0.350, -0.388, 1.120))],
        vara=[(2.7, (-88, 26)), (3.6, (-45, 16)), (4.4, (0, 5)), (6.0, (13, 5)), (9.5, (13, 9)), (12.5, (17, 24))],
        solta=[(2.7, 38.0), (3.6, 36.0), (4.4, 14.0), (5.8, 12.0), (N + 1, 12.0)],
    )


def beber(ator, N=18):
    """drink (0,25 s): a esquerda sai do cinto com o frasco, sobe por fora, à frente do peito, e vira-o na boca enquanto a cabeça
    cai para trás e o cotovelo abre para o lado; segura um instante e volta. O tronco não entra: a arma fica onde estava."""
    d, G0, a0, E0, D0, g = _bases(ator)
    ef = seg(0.25)
    quadros = montar(
        ator, N, nome="drink",
        Neck=[(3, (3, 0, 0)), (ef, (-16, 0, 0)), (11, (-20, 0, 0)), (12.6, (-20, 0, 0)), (17, (1, 0, 0))],
        Head=[(3.4, (6, 2, 0)), (ef, (-30, 0, 0)), (11, (-42, 0, 0)), (12.8, (-41, 0, 0)), (17.4, (2, 0, 0))],
        LeftShoulder=[(3, (0, 0, -2)), (ef, (4, 0, 8)), (12.6, (4, 0, 9)), (17, (0, 0, 0))],
        mE=[(2.4, (0.225, -0.400, 1.165)), (4.6, (0.255, -0.455, 1.262)), (ef, (0.090, -0.360, 1.480)), (13, (0.090, -0.360, 1.480)),
            (15.6, (0.250, -0.450, 1.235)), (17.2, (0.215, -0.400, 1.165))],
        mEy=[(3, (-0.62, -0.78, 0.05)), (5.4, (-0.55, -0.60, 0.58)), (ef, (-0.40, 0.0, 0.90)), (13, (-0.40, 0.0, 0.90)), (15.2, (-0.55, -0.60, 0.58)), (17, (-0.66, -0.74, -0.02))],
        mEx=[(3, (-0.78, 0.62, 0.05)), (5.4, (-0.80, 0.55, -0.15)), (ef, (-0.90, 0.0, -0.40)), (13, (-0.90, 0.0, -0.40)), (15.2, (-0.80, 0.55, -0.15)), (17, (-0.70, 0.70, 0.05))],
        dE=[(1.2, (2.0, 0, 0, 0)), (2.4, (0.7, 0.8, -1.2, 0)), (3.4, (1.05, 0.7, -0.6, 0)), (15.4, (1.05, 0.7, -0.6, 0)), (17, (1.4, 0, 0, 0))],
        fio=[(1, 0.0), (3.5, 1.0), (15.5, 1.0), (18, 0.0)],
        manga=[(2, 0.0), (6, 0.8), (14, 0.8), (17, 0.0)],
        pE=[(2.0, (0.92, -0.20, 0.50)), (3.0, (0.92, -0.20, 0.50)), (5.4, (0.95, -0.05, 0.00)), (ef, (0.95, -0.15, -0.12)), (13, (0.95, -0.15, -0.12)), (17.2, (0.92, -0.20, 0.48))],
    )
    k = anim.Curva([(1, 0.0), (3.2, 0.0), (8.2, 1.0), (12.4, 1.0), (16.6, 0.0), (N + 1, 0.0)])
    vira = anim.Curva([(1, 0.0), (7.5, 0.0), (11, 22.0), (12.6, 22.0), (15, 0.0), (N + 1, 0.0)])
    for i, c in enumerate(quadros):
        w = max(0.0, min(1.0, k(i + 1)))
        if w > 0:
            q = anim.Quadro()
            q.fk, q.quadril = c.fk, c.quadril
            M = frasco_na_boca(ator.esq.mundo(ator.resolver(q)), vira(i + 1))
            R = c.mao_e.to_quaternion().slerp(M.to_quaternion(), w).to_matrix().to_4x4()
            R.translation = c.mao_e.translation.lerp(M.translation, w)
            c.mao_e = R
            braco_do_livro(ator, c, max(0.0, c.manga_k))
    return quadros


LANCA = dict(P=(-0.400, -0.460, 0.965), vara=(-9.0, 24.0), sw=20.0)      # a direita na drink_run: pega, rumo e altura do cajado, giro do cotovelo


def beber_a_correr(ator, N=18):
    """drink_run: no run-loop as duas mãos levam o cajado atravessado à frente do peito, por onde o frasco tem de passar. Aqui a direita
    baixa a cabeça do cajado para a frente, como uma lança, segura-o sozinha enquanto a esquerda bebe e volta a cruzá-lo. O braço cai do
    ombro, cotovelo em baixo e junto do corpo, e o antebraço vai em frente."""
    from mathutils import Matrix
    w = anim.Curva([(1, 0.0), (4.6, 1.0), (14.8, 1.0), (N + 1, 0.0)])
    ossos = [P + "Right" + o for o in ("Arm", "ForeArm", "Hand")]
    c0, c1 = anim.correr(ator)[0], anim.correr(ator)[0]              # sempre o mesmo quadro: o braço não pode depender da fase do passo
    braco_do_cajado(ator, [c0, c0])
    braco_da_vara(ator, c1, LANCA["P"], rumo(*LANCA["vara"]), LANCA["sw"], LANCA_NA_MAO)
    b0, b1, out = ator.resolver(c0), ator.resolver(c1), []
    for q in range(1, N + 2):
        c, k = anim.correr(ator)[0], max(0.0, min(1.0, w(q)))
        b = dict(b0)
        for o in ossos:
            b[o] = Matrix.Translation(b0[o].translation) @ b0[o].to_quaternion().slerp(b1[o].to_quaternion(), k).to_matrix().to_4x4()
        W = ator.esq.mundo(b)
        S, K, H = (W[o].translation for o in ossos)
        u = (H - S).normalized()
        c.mao_d, c.polo_d = W[ossos[2]].copy(), ((K - S) - u * (K - S).dot(u)).normalized()
        out.append(c)
    return out


# nome: função, segundo do efeito, de onde ele sai, a partir de que segundo cancela, emenda (quadros para sair e para
# voltar ao idle-loop) e ajuste do pano (soma ao PANO_PADRAO do animacao.py)
# `giro` = fração da volta do corpo que a saia sente na simulação
# `vem` = (golpe anterior, quadro em que ele é cortado): o quadro 1 é essa pose, com o pano e as correntes no estado em que estavam
LARGO = dict(coxa=(0.90, 0.80), dobra=(70, 65, 60), lados=dict(E=30, D=30, FE=66, FD=66, TE=30, TD=30, T=40))    # passos largos: a saia abre mais
NOVAS = {
    "attack_1": dict(fn=golpe_1, cabeca=0.6, efeito=0.20, ponto="cabeca_do_cajado", cancela=11 / 30, emenda=(2, 9), pano=dict(coxa=(0.90, 0.80))),
    "attack_2": dict(fn=golpe_2, cabeca=0.6, efeito=0.20, ponto="cabeca_do_cajado", cancela=11 / 30, emenda=(0, 9), pano=dict(coxa=(0.90, 0.80)), vem=("attack_1", 12)),
    "attack_3": dict(fn=golpe_3, cabeca=0.6, efeito=0.35, ponto="cabeca_do_cajado", cancela=0.60, emenda=(0, 10), vem=("attack_2", 12), giro=0.35,
                     pano=dict(coxa=(0.90, 0.80), vmax=9.0, arrasto=lambda q: 5.0 - 2.5 * rampa(q, 3, 6) + 2.5 * rampa(q, 13, 18),
                               gravidade=lambda q: -30.0 * rampa(q, 3, 7) + 30.0 * rampa(q, 12, 18))),    # negativa: a roda da saia abrindo no giro
    "attack_blade": dict(fn=lamina, efeito=0.30, ponto="cabeca_do_cajado", cancela=0.50, emenda=(3, 9), pano=dict(coxa=(0.90, 0.80))),
    "breath": dict(fn=sopro, cabeca=0.7, efeito=0.45, ponto="boca", cancela=0.80, emenda=(3, 9), pano={}),
    "pit": dict(fn=vala, cabeca=0.6, efeito=0.70, ponto="ponteira", cancela=0.93, emenda=(3, 8), pano=dict(coxa=(0.90, 0.80))),
    "shroud": dict(fn=manto, cabeca=0.8, efeito=0.40, ponto="peito", cancela=0.67, emenda=(3, 9), pano=dict(coxa=(0.90, 0.80)), terco=dict(k=260.0, c=30.0)),
    "harvest": dict(fn=colheita, cabeca=0.6, efeito=0.40, ponto="mao_esquerda", cancela=0.93, emenda=(3, 9), pano=dict(coxa=(0.90, 0.80))),
    "shovel_smash": dict(fn=pancada, cabeca=0.7, efeito=0.45, ponto="cabeca_do_cajado", cancela=0.85, emenda=(3, 9), pano=dict(coxa=(0.90, 0.80)), terco=dict(k=260.0, c=30.0)),
    "snuff": dict(fn=apagar, cabeca=0.7, efeito=0.35, ponto="cabeca_do_cajado", cancela=0.60, emenda=(3, 9), pano=dict(coxa=(0.90, 0.80))),
    "ult_tenebrae": dict(fn=oficio, cabeca=0.8, efeito=0.60, ponto="em_volta", cancela=0.83, emenda=(3, 9), pano=dict(coxa=(0.90, 0.80)), terco=dict(k=260.0, c=30.0)),
    "dash": dict(fn=deslize, cabeca=0.8, efeito=0.10, ponto="corpo", cancela=0.45, emenda=(2, 7), pano=dict(LARGO, vmax=12.0), terco=dict(k=260.0, c=30.0, raio=0.105),
                 desliza=lambda q: 5.0 / FPS * (max(0.0, min(q, 13.0) - 3.0) + (0.5 if q > 3 else 0.0) + (0.5 if q >= 14 else 0.0)),   # 5 m/s sentidos pelo pano
                 vento=lambda q: 25.0 * rampa(q, 2, 4) - 25.0 * rampa(q, 12, 14.5)),
    "scythe_spin": dict(fn=ceifa, cabeca=0.45, gume=-55.0, efeito=0.45, ponto="cabeca_do_cajado", cancela=0.95, emenda=(3, 7), pano=LARGO, terco=dict(k=260.0, c=30.0)),
    "ult_white_night": dict(fn=noite, cabeca=0.8, efeito=0.45, ponto="em_volta", cancela=0.87, emenda=(3, 9), pano=dict(coxa=(0.90, 0.80)), terco=dict(k=260.0, c=30.0)),
    "ult_ossuary": dict(fn=arrancar, cabeca=0.8, efeito=0.90, ponto="ponteira", cancela=1.10, emenda=(3, 8), pano=LARGO, terco=dict(k=260.0, c=30.0)),
    "burst": dict(fn=estouro, efeito=0.45, ponto="mao_esquerda", cancela=0.67, emenda=(3, 9), pano={}),
    "order": dict(fn=ordem, efeito=0.35, ponto="cabeca_do_cajado", cancela=0.60, emenda=(3, 9), pano={}),
    # ciclos de arma curta: `curta` = sem cajado a empurrar a saia; `como` = o ajuste de pano de um ciclo do animacao.py
    "idle_light-loop": dict(fn=parado_curto, curta=True, ciclo=True, vel=0.0, como="idle-loop", pano={}),
    "walk_light-loop": dict(fn=andar_curto, curta=True, ciclo=True, vel=0.60, como="walk-loop", pano={}),
    "run_light-loop": dict(fn=correr_curto, curta=True, ciclo=True, vel=2.40, como="run-loop", pano={}),
    # parciais: `mascara` = raízes dos ossos que entram
    "drink": dict(fn=beber, mascara=BEBE, efeito=0.25, ponto="boca", cancela=0.40, emenda=(1, 3), pano={}, terco=dict(k=260.0, c=30.0)),
    # `de` = (ação, raízes): estes ossos são os dela, iguais; `sobre` = o ciclo que vai nos ossos fora da máscara
    "drink_run": dict(fn=beber_a_correr, mascara=BEBE + ("RightShoulder",), de=("drink", BEBE), sobre="run-loop", efeito=0.25, ponto="boca", cancela=0.40, pano={}),
    "staff_bolt": dict(fn=raio, cabeca=0.6, efeito=0.30, ponto="cabeca_do_cajado", cancela=0.50, emenda=(3, 9), pano=dict(coxa=(0.90, 0.80)), terco=dict(k=260.0, c=30.0)),
    "wand_1": dict(fn=varinha_1, mascara=VARINHA, sobre="idle_light-loop", efeito=0.16, ponto="ponta_da_varinha", cancela=0.35, pano={}, terco=dict(k=260.0, c=30.0)),
    "wand_2": dict(fn=varinha_2, mascara=VARINHA, sobre="idle_light-loop", efeito=0.14, ponto="ponta_da_varinha", cancela=0.35, fim=0.75, pano={}, terco=dict(k=260.0, c=30.0)),
}


# ==========================================================================
# 4. Kits: a arma e as peças de cada nível contra o corpo, na malha, direto dos .glb
# ==========================================================================
class Vestido:
    """Corpo + peças de kits/glb (ou kits/glb_leve) posados por uma ação de qualquer .glb com os mesmos ossos."""

    def __init__(self, pasta=None):
        self.pasta, self.malhas = pathlib.Path(pasta or AQUI / "kits" / "glb"), {}

    def malha(self, nome):
        """{v, junta, peso, tri, osso} com os vértices em T-pose e as juntas pelo nome."""
        import numpy as np
        if nome not in self.malhas:
            f = self.pasta / f"{nome}.glb"
            if not f.exists():
                self.malhas[nome] = None
                return None
            j, b = ler_glb(f)
            nomes = [j["nodes"][n]["name"] for n in j["skins"][0]["joints"]]
            ibm = matriz(j, b, j["skins"][0]["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
            V, J, W_, T, M, n = [], [], [], [], [], 0
            for m in j["meshes"]:
                for p in m["primitives"]:
                    at = p["attributes"]
                    v = matriz(j, b, at["POSITION"])
                    V.append(v), J.append(matriz(j, b, at["JOINTS_0"]).astype(int)), W_.append(matriz(j, b, at["WEIGHTS_0"]))
                    T.append(matriz(j, b, p["indices"]).reshape(-1, 3).astype(int) + n)
                    M += [j["materials"][p["material"]]["name"]] * (len(T[-1]))
                    n += len(v)
            self.malhas[nome] = dict(v=np.concatenate(V).astype(float), j=np.concatenate(J), w=np.concatenate(W_).astype(float), t=np.concatenate(T),
                                     mat=np.array(M), nomes=nomes, ibm=ibm)
        return self.malhas[nome]

    def pose(self, nome, W):
        import numpy as np
        m = self.malha(nome)
        S = np.stack([W[n] for n in m["nomes"]]) @ m["ibm"]
        v = np.c_[m["v"], np.ones(len(m["v"]))]
        return np.einsum("vk,vkij,vj->vi", m["w"], S[m["j"]], v)[:, :3] / m["w"].sum(1, keepdims=True)


def poses_do_glb(caminho, acao):
    """f(segundos) -> {osso: matriz 4x4 no mundo do glTF}, e a duração."""
    import numpy as np
    j, b = ler_glb(caminho)
    an = next(a for a in j["animations"] if a["name"] == acao)
    pai = {c: i for i, n in enumerate(j["nodes"]) for c in n.get("children", [])}
    canais, dur = {}, 0.0
    for c in an["channels"]:
        s = an["samplers"][c["sampler"]]
        x = matriz(j, b, s["input"])[:, 0]
        dur = max(dur, float(x[-1]))
        canais[c["target"]["node"], c["target"]["path"]] = (x, matriz(j, b, s["output"]))

    def trs(i, t):
        n, r = j["nodes"][i], {}
        for k, pad in (("translation", (0, 0, 0)), ("rotation", (0, 0, 0, 1)), ("scale", (1, 1, 1))):
            v = np.array(n.get(k, pad), float)
            if (i, k) in canais:
                x, y = canais[i, k]
                p = int(np.clip(np.searchsorted(x, t) - 1, 0, max(len(x) - 2, 0)))
                f = 0.0 if len(x) < 2 else float(np.clip((t - x[p]) / (x[p + 1] - x[p]), 0, 1))
                a, d = y[p].astype(float), y[min(p + 1, len(y) - 1)].astype(float)
                if k == "rotation" and a @ d < 0:
                    d = -d
                v = a * (1 - f) + d * f
            r[k] = v
        x, y, z, w = r["rotation"] / np.linalg.norm(r["rotation"])
        M = np.eye(4)
        M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                              [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                              [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * r["scale"]
        M[:3, 3] = r["translation"]
        return M

    def mundo(t):
        W = {}

        def de(i):
            if i not in W:
                W[i] = (de(pai[i]) if i in pai else np.eye(4)) @ trs(i, t)
            return W[i]
        return {n["name"]: de(i) for i, n in enumerate(j["nodes"])}
    return mundo, dur


def medir_kits(acoes, nomes=None, niveis=(0, 1, 3, 6), passo=1.0, pasta=None):
    """Por ação e nível: triângulos da ARMA que cortam o corpo ou outra peça (fora a mão que a segura), a menor folga dela, o
    ponto mais baixo, e quanto cada peça do kit corta o corpo A MAIS que no idle-loop (o encaixe normal já se toca)."""
    import numpy as np
    import bpy  # noqa: F401  (traz o mathutils)
    from mathutils.bvhtree import BVHTree
    v = Vestido(pasta)
    corpo = v.malha("corpo")
    def sem_maos(*prefixos):         # triângulos do corpo que não são da mão (ou mãos) que segura a haste
        mao = [i for i, n in enumerate(corpo["nomes"]) if n.startswith((P + "RightHand", "sec_campainha") + prefixos)]
        return ~(np.where(np.isin(corpo["j"], mao), corpo["w"], 0).sum(1) > 0.02)[corpo["t"]].any(1)
    uma_mao, duas_maos = sem_maos(), sem_maos(P + "LeftHand")
    PECAS = ("cabeca", "peito", "bracos", "pernas", "pes")

    def quadro(W, n, folga=True, duas=False):
        fora_mao = duas_maos if duas else uma_mao
        pc = v.pose("corpo", W)
        t_corpo = BVHTree.FromPolygons(pc.tolist(), corpo["t"][fora_mao].tolist())
        arma = v.malha(f"arma_t{n}")
        pa = v.pose(f"arma_t{n}", W)
        t_arma = BVHTree.FromPolygons(pa.tolist(), arma["t"].tolist())
        r = {"arma/corpo": len(t_corpo.overlap(t_arma)), "arma_min_y_mm": round(float(pa[:, 1].min()) * 1000)}
        pk = [pc[np.unique(corpo["t"][fora_mao])]]
        for p in PECAS:
            m = v.malha(f"{p}_t{n}")
            if m is None:
                continue
            q = v.pose(f"{p}_t{n}", W)
            t = BVHTree.FromPolygons(q.tolist(), m["t"].tolist())
            r[f"arma/{p}"] = len(t.overlap(t_arma))
            r[f"{p}/corpo"] = len(t.overlap(t_corpo))
            pk.append(q)
        if folga:                    # sem o antebraço direito, que mora ao lado da haste
            cot = W[P + "RightHand"][:3, 3]
            Q = np.concatenate(pk)[::3]
            Q = Q[np.linalg.norm(Q - cot, axis=1) > 0.20]
            if duas:
                Q = Q[np.linalg.norm(Q - W[P + "LeftHand"][:3, 3], axis=1) > 0.20]
            r["folga_arma_mm"] = round(min(t_arma.find_nearest(x.tolist())[3] for x in Q[::2]) * 1000)
        return r
    todas = [a["name"] for a in ler_glb(acoes)[0]["animations"]]
    base, _ = poses_do_glb(AQUI / "kits" / "glb" / "corpo.glb", "idle-loop")
    res = {}
    for n in niveis:
        ref = quadro(base(0.0), n)
        for nome in nomes or todas:
            f, dur = poses_do_glb(acoes, nome)
            pior = {}
            for q in np.arange(1, dur * FPS + 1.01, passo):
                for k, x in quadro(f((q - 1) / FPS), n, duas=nome in ("pit", "shovel_smash", "ult_white_night")).items():
                    x = x - ref[k] if k.endswith("/corpo") and not k.startswith("arma") else x
                    menor = k in ("arma_min_y_mm", "folga_arma_mm")
                    if k not in pior or (x < pior[k][0] if menor else x > pior[k][0]):
                        pior[k] = (x, round(float(q), 1))
            res[nome, n] = pior
            print("[kits]", nome, "nível", n, json.dumps(pior), flush=True)
    return res


TERCO = dict(k=80.0, c=14.0)                         # mola do fio do terço nas ações novas


# ==========================================================================
# 5. Gerar, medir e exportar
# ==========================================================================
def abrir(cena):
    global anim, arm
    sys.path[:0] = [str(AQUI)]
    import refazer_acoes
    anim, arm, ator = refazer_acoes.abrir(cena)
    for n, v in NOVAS.items():                       # o animacao.py resolve pelo nome: entram só na memória
        anim.ACOES[n] = (lambda at, n=n: antecedentes(at, n)[0] + feita(at, n), v.get("ciclo", False), v.get("vel", 0.0))
        if "emenda" in v:                            # os ciclos não se emendam com o idle-loop
            anim.COSTURA[n] = (*v["emenda"], 0)
        anim.PANO_ACAO[n] = dict(anim.PANO_ACAO[v["como"]] if "como" in v else anim.PANO_PADRAO, **v["pano"])
        antes_ = antes_do(n)                         # com `vem`, a simulação começa no golpe anterior: as curvas do pano atrasam
        for k, fq in v["pano"].items():
            if callable(fq) and antes_:
                anim.PANO_ACAO[n][k] = lambda q, fq=fq, a=antes_: fq(q - a)
    resolver_com_manga(ator)
    fio = anim.terco_pendente                        # gesto rápido: fio mais pesado e amortecido, senão gira em cone no ar
    anim.terco_pendente = lambda at, b, ciclo, **kw: fio(at, b, ciclo, **(kw if ciclo else dict(TERCO, **NOVAS.get(AGORA[0], {}).get("terco", {}), **kw)))
    antes = anim.resolver_acao

    molas = anim.A.simular_molas                     # `vento` (m/s² para trás, por quadro): mozeta, livro, crânio, campainha e terço

    def com_vento(fn):
        def f(*a, **kw):
            v = NOVAS.get(AGORA[0], {}).get("vento")
            return fn(*a, **dict(kw, **({"vento": lambda i: anim.Vector((0, v(i + 1), 0))} if v else {})))
        return f
    anim.A.simular_molas, anim.terco_pendente = com_vento(molas), com_vento(anim.terco_pendente)
    vara = anim.cajado_no_pano
    anim.cajado_no_pano = lambda at, caido=None: None if NOVAS.get(AGORA[0], {}).get("curta") else vara(at, caido)
    simular = anim.PanoSaia.simular
    anim.PanoSaia.simular = lambda self, W_q, **kw: simular(self, desgirar(W_q), **kw)

    def resolver_acao(at, nome):
        AGORA[0], DESGIRA[:], DESLIZA[:] = nome, [], []
        if nome not in NOVAS:
            return antes(at, nome)
        if "mascara" in NOVAS[nome]:                 # sem pano: só a máscara se mexe, e o fio do terço
            osso, sobre = set(na_mascara(nome)), NOVAS[nome].get("sobre")
            parado = anim.idle_pronto(at)[0]
            AGORA[0] = nome                          # idle_pronto pode ter resolvido o parado agora
            if sobre and "de" not in NOVAS[nome]:    # começa e acaba no ciclo `sobre`, parado no quadro 1
                base = pronta(at, sobre)
                AGORA[0] = nome
                b = [dict(base[0], **{o: m for o, m in at.resolver(c).items() if o in osso}) for c in feita(at, nome)]
                anim.A.simular_molas(at.esq, b, [m for m in at.molas if m.ossos[0] in osso and m.ossos[0][:11] not in ("sec_rosario", "sec_campain")], ciclo=False, vento=None)
                anim.terco_pendente(at, b, False)
                amaciar_capa(b)
                for bq in b:
                    bq.update({o: m for o, m in base[0].items() if o not in osso or o.startswith("sec_campainha")})
                anim.costurar(at, b, base, 1, 3)
                PRONTAS[nome] = b
                return b
            if sobre:
                ciclo = antes(at, sobre)[:-1]
                de, copia = pronta(at, NOVAS[nome]["de"][0]), set(na_mascara(nome, NOVAS[nome]["de"][1]))
                AGORA[0] = nome
                b = [{o: (de[i] if o in copia else r_ if o in osso else ciclo[i % len(ciclo)]).get(o) for o in parado}
                     for i, r_ in enumerate(at.resolver(c) for c in feita(at, nome))]
                b = [{o: m for o, m in bq.items() if m is not None} for bq in b]
                PRONTAS[nome] = b
                return b
            b = [dict(parado, **{o: m for o, m in at.resolver(c).items() if o in osso}) for c in feita(at, nome)]
            anim.terco_pendente(at, b, False)
            for bq in b:
                bq.update({o: m for o, m in parado.items() if o not in osso})
            PRONTAS[nome] = b
            return b
        if "desliza" in NOVAS[nome]:
            DESLIZA[:] = [NOVAS[nome]["desliza"](i + 1) for i in range(len(feita(at, nome)))]
        if "giro" in NOVAS[nome]:
            f, n0 = curvas_de(at, nome)["giro"], antes_do(nome)
            DESGIRA[:] = [(NOVAS[nome]["giro"] - 1) * f(i - n0 + 1) for i in range(n0 + len(feita(at, nome)))]
        b = antes(at, nome)
        b = b if NOVAS[nome].get("ciclo") else amaciar_capa(b)[len(antecedentes(at, nome)[0]):]
        if NOVAS[nome].get("curta"):                 # não há sino nas armas curtas: o osso dele não balança
            for bq in b:
                bq["sec_campainha_1"] = b[0]["sec_campainha_1"].copy()
        vem = NOVAS[nome].get("vem")
        if vem:                                      # os primeiros quadros saem dos do golpe anterior, já gravados
            ant = pronta(at, vem[0])
            for i, k in enumerate((1.0, 0.75, 0.35)):
                misturar(b[i], ant[vem[1] - 1 + i], k)
        PRONTAS[nome] = b                            # costurar() acaba esta mesma lista
        return b
    anim.resolver_acao = resolver_acao
    return ator


DESGIRA, DESLIZA, AGORA = [], [], [None]


def desgirar(W_q):
    """Numa volta inteira o pano torce até estreitar e a perna sai por ele. Aqui a saia sente só a fração `giro` da volta: ainda
    atrasa e abre, e as pernas continuam iguais em relação ao quadril (a saída da simulação é relativa a ele)."""
    from mathutils import Matrix
    if not DESGIRA and not DESLIZA:
        return W_q
    out = []
    for i, W in enumerate(W_q):
        h, g = W[P + "Hips"].translation, DESGIRA[i] if DESGIRA else 0.0
        M = Matrix.Translation(h) @ Matrix.Rotation(math.radians(g), 4, "Z") @ Matrix.Translation(-h)
        if DESLIZA:                                  # `desliza`: a saia sente o corpo a correr para a frente, que na ação fica no lugar
            M = Matrix.Translation((0, -DESLIZA[i], 0)) @ M
        out.append({o: M @ m for o, m in W.items()})
    return out


def antes_do(nome):
    vem = NOVAS[nome].get("vem")
    return antes_do(vem[0]) + vem[1] - 1 if vem else 0


def antecedentes(ator, nome):
    """Quadros dos golpes anteriores até à emenda: entram só na simulação, para o pano chegar com o embalo que trazia."""
    vem = NOVAS[nome].get("vem")
    return ((antecedentes(ator, vem[0])[0] + feita(ator, vem[0])[:vem[1] - 1]),) if vem else ([],)


def pronta(ator, nome):
    if nome not in PRONTAS:
        b = anim.resolver_acao(ator, nome)
        if NOVAS[nome].get("ciclo"):
            return b
        anim.costurar(ator, b, anim.idle_pronto(ator), *anim.COSTURA[nome])
    return PRONTAS[nome]


def misturar(b, alvo, k):
    from mathutils import Matrix
    I = Matrix.Identity(4)
    for o in set(b) | set(alvo):
        A_, B_ = b.get(o, I), alvo.get(o, I)
        R = A_.to_quaternion().slerp(B_.to_quaternion(), k).to_matrix().to_4x4()
        R.translation = A_.translation.lerp(B_.translation, k)
        b[o] = R


def gerar(ator, nomes):
    import armadura
    acoes = anim.gerar_acoes(ator, nomes)
    armadura.animar_telhas(arm, nomes)
    return acoes


def medir_juntas(ator, act, efeito=None):
    """Todas as juntas, em todos os quadros: punho, cotovelo, ombro, pés de apoio e a mão na haste."""
    import bpy
    from mathutils import Vector
    esq, ad, sc = ator.esq, arm.animation_data, bpy.context.scene
    ad.action, ad.action_slot = act, act.slots[0]
    n = int(act.frame_range[1])
    lin, ant, gmax, ant0 = {}, None, (0, "", 0), None
    haste = None
    for q in range(1, n + 1):
        sc.frame_set(q)
        W = {b.name: b.matrix.copy() for b in arm.pose.bones}
        L = {}
        for l in ("Left", "Right"):
            dv, fl, tr = punho_graus(esq, W, l)
            o, k, h = (W[P + l + s].translation for s in ("Arm", "ForeArm", "Hand"))
            L[l] = dict(desvio=round(dv), flexao=round(fl), torcao=round(tr), cotovelo=round(180 - math.degrees((k - o).angle(h - k))),
                        cot_ombro_mm=round((k.z - o.z) * 1000), estica=round((h - o).length / 0.492, 3))
        H = W[P + "RightHand"]
        eixo = (H.to_3x3() @ (ator.H0.to_3x3().inverted() @ ator.a0)).normalized()
        L["haste"] = [round(x, 2) for x in eixo]
        L["ponta_mm"] = round((H @ (ator.H0.inverted() @ ator.T0)).z * 1000)
        L["pes"] = [[round(x * 1000) for x in W[P + l + "ToeBase"].translation] for l in ("Left", "Right")]
        if ant:
            for o in W:
                if o == P + "Hips" or not arm.data.bones[o].parent:
                    continue
                p = arm.data.bones[o].parent.name
                r = (W[p].inverted() @ W[o]).to_quaternion().rotation_difference((ant[p].inverted() @ ant[o]).to_quaternion())
                g = math.degrees(r.angle)
                g = min(g, 360 - g)
                if g > gmax[0]:
                    gmax = (round(g), o, q)
        ant = W
        lin[q] = L
    ad.action = None
    pior = lambda l, c, f=max: f((abs(v[l][c]) if f is max else v[l][c], q) for q, v in lin.items())
    res = {l: {c: pior(l, c) for c in ("desvio", "flexao", "torcao")} | {"cotovelo_min": pior(l, "cotovelo", min), "estica": pior(l, "estica"),
               "cotovelo_acima_do_ombro_mm": max((v[l]["cot_ombro_mm"], q) for q, v in lin.items())} for l in ("Left", "Right")}
    res["maior_giro_por_quadro"] = gmax
    res["ponta_min_mm"] = min((v["ponta_mm"], q) for q, v in lin.items())
    return res, lin


VARINHA_V2 = {"idle_light-loop", "walk_light-loop", "run_light-loop", "wand_1", "wand_2"}      # quem as acaba é golpes_varinha.py


def exportar(nomes, saida):
    """Grava as ações em `saida`, sobre o esqueleto do kits/glb/corpo.glb. As outras ações novas do arquivo continuam lá."""
    import bpy
    import humano
    humano.pose_descanso(arm)
    anim.A.preparar_nla(arm, [bpy.data.actions[n] for n in nomes])
    for o in list(bpy.data.objects):
        o.select_set(o == arm)
    with tempfile.TemporaryDirectory() as t:
        tmp = pathlib.Path(t) / "a.glb"
        for a in list(bpy.data.actions):
            if a.name not in nomes:
                bpy.data.actions.remove(a)
        bpy.ops.export_scene.gltf(filepath=str(tmp), export_format="GLB", use_selection=True, export_yup=True, export_animations=True,
                                  export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_step=1,
                                  export_anim_slide_to_zero=True, export_reset_pose_bones=True, export_optimize_animation_size=False)
        j, b = so_esqueleto(AQUI / "kits" / "glb" / "corpo.glb")
        o, ob = ler_glb(tmp)
        velho = ler_glb(saida) if pathlib.Path(saida).exists() else ({"animations": []}, b"")
        feitas = {a["name"]: (a, o, ob) for a in o["animations"]}
        todas = {a["name"]: (a, *velho) for a in velho[0]["animations"]} | feitas
        for n in [n for n in NOVAS if n in todas]:
            a, oj, obl = todas[n]
            if "fim" in NOVAS[n]:                    # os tempos dela não se partilham com outra ação
                b.feitos = {}
            b.acao(oj, obl, a)
            if n in feitas and "fim" in NOVAS[n]:    # duração que não cai num quadro: a última chave vai para esse segundo
                for i in {s_["input"] for s_ in j["animations"][-1]["samplers"]}:
                    ac = j["accessors"][i]
                    onde = j["bufferViews"][ac["bufferView"]].get("byteOffset", 0) + ac.get("byteOffset", 0) + 4 * (ac["count"] - 1)
                    b.blob[onde:onde + 4] = struct.pack("<f", NOVAS[n]["fim"])
                    ac["max"] = [NOVAS[n]["fim"]]
                b.feitos = {}
        gravar_glb(saida, j, bytes(b.blob))
    return [a["name"] for a in j["animations"]]


sys.path[:0] = [str(AQUI)]
import acoes_livro  # noqa: E402

acoes_livro.registar(sys.modules[__name__])      # as ações do Livro proibido (*_book)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "anexar":
        print(anexar(*sys.argv[2:5], sys.argv[5:] or None))
        return
    if len(sys.argv) > 1 and sys.argv[1] == "medir-kits":
        ap = argparse.ArgumentParser()
        ap.add_argument("acoes_glb")
        ap.add_argument("nomes", nargs="*")
        ap.add_argument("--niveis", default="0,1,3,6")
        ap.add_argument("--passo", type=float, default=1.0)
        ap.add_argument("--pasta")
        a = ap.parse_args(sys.argv[2:])
        medir_kits(a.acoes_glb, a.nomes, [int(x) for x in a.niveis.split(",")], a.passo, a.pasta)
        return
    ap = argparse.ArgumentParser()
    ap.add_argument("cena")
    ap.add_argument("acoes", nargs="*")
    ap.add_argument("--saida", default=str(SAIDA))
    ap.add_argument("--medir", action="store_true")
    ap.add_argument("--juntas", action="store_true", help="tabela das juntas quadro a quadro")
    a = ap.parse_args()
    nomes = a.acoes or list(NOVAS)
    t0 = time.time()
    ator = abrir(a.cena)
    acoes = gerar(ator, nomes)
    for ac in acoes:
        r, lin = medir_juntas(ator, ac)
        print("[juntas]", ac.name, json.dumps(r, ensure_ascii=False))
        if a.juntas:
            for q, L in lin.items():
                print(q, json.dumps(L, ensure_ascii=False))
    if a.medir:
        for ac in acoes:
            print("[medida]", json.dumps({ac.name: anim.medir_acao(arm, ator.esq, ac, vistas=False)}, ensure_ascii=False))
    print("[acoes]", exportar(nomes, a.saida), a.saida, f"{time.time() - t0:.0f} s")
    if any(n in VARINHA_V2 for n in nomes):          # a pega de punho fechado e os golpes: o braço direito dos ciclos e as duas ações inteiras
        import golpes_varinha
        if VARINHA_V2 <= {x["name"] for x in ler_glb(a.saida)[0]["animations"]}:
            golpes_varinha.grava(golpes_varinha.acoes(a.saida, "run_light-loop" in nomes), a.saida, a.saida)


if __name__ == "__main__":
    main()
