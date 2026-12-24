"""Os três ladrilhos novos do atlas do Lacaio, para as variantes: beira do remendo com a costura, miolo do remendo e o corte da asa.

Moram em blocos vazios do atlas, iguais nas duas versões. O JPEG guarda blocos de 8 x 8 px: aqui só os blocos novos são trocados,
e os outros são copiados sem abrir (nada é recomprimido). Por isso nenhum pixel que o lacaio aprovado usa muda, nem por arredondamento.

    novos = atlas_variantes.por(imagens, lado)      # {papel: bytes} -> {papel: bytes}
"""
import io
import math
import struct

import numpy as np
from PIL import Image

import pintura as PT
import texturas as T
from pintura import C, RG, gauss, lin, liso, mist, r3

# (x, y, largura, altura) em px de 1024, origem no ALTO à esquerda. Múltiplos de 16: na leve viram blocos inteiros de 8.
BEIRA = (768, 528, 160, 32)                       # 270 x 54 mm: beira virada, costura e pano
MIOLO = (768, 560, 160, 32)                       # 270 x 54 mm: pano liso, espelhado a cada fiada
ASA = (976, 752, 48, 176)                         # 40 x 147 mm: a palha cortada, vista de topo
TILES = {"beira": BEIRA, "miolo": MIOLO, "asa": ASA}
MM = 270 / 160


def px(nome, u, v):
    """Canto do ladrilho em UV 0..1 (origem embaixo, como no Blender). u = comprido, v = da beira para dentro."""
    x, y, w, h = TILES[nome]
    if nome == "asa":                              # deitada: u corre na altura da imagem, v na largura
        return (x + 2 + (w - 4) * v) / 1024, 1 - (y + 2 + (h - 4) * u) / 1024
    return (x + 2 + (w - 4) * u) / 1024, 1 - (y + (1.5 if nome == "beira" else 1) + (h - (3 if nome == "beira" else 2)) * v) / 1024


# ==========================================================================
# Desenho (cor linear, relevo em mm)
# ==========================================================================
def _pano(X, Y, semente):
    p = np.stack([X, Y, np.full_like(X, semente * 40.0)], -1).reshape(-1, 3)
    f = lambda e, c, s, o=2: r3(p * e, c, s, o).reshape(X.shape)  # noqa: E731
    urd, tra, larga = f([1 / 9, 1, 1], 3.2, 61), f([1, 1 / 9, 1], 3.2, 62), f([1, 1, 1], 60, 63, 3)
    dob = f([.35, 1, 1], 26, 66, 2)                                       # vinco mole, ao comprido
    cor = C["linho"][None, None] * (1 + .30 * (.5 * urd + .5 * tra - .5) + .24 * (larga - .5))[..., None]
    cor = mist(cor, C["borda"], .45 * liso(.62, .85, dob))
    cor = mist(cor, C["dobra"], .60 * liso(.42, .18, dob)) * .50        # molhado e velho: de cima tem de ler escuro contra o junco
    return cor, .16 * urd + .16 * tra + 1.6 * dob


def beira(k):
    """Pano com a beira virada (10 mm) e o ponto grande de linha preta: 16 a cada 22."""
    x, y, w, h = BEIRA
    X, Y = np.meshgrid((np.arange(w * k) + .5) / k * MM, (np.arange(h * k) + .5) / k * MM)
    cor, H = _pano(X, Y, 1)
    j = 1.2 * (r3(np.c_[X.ravel(), 0 * X.ravel(), 0 * X.ravel()], 30, 67, 2).reshape(X.shape) - .5) * 2
    v = Y + j
    cor = mist(cor, C["borda"] * 1.06, .75 * liso(13.5, 11.5, v))         # a virada é mais clara
    cor = mist(cor, C["linho_breu"], .75 * gauss(v - 13.8, 1.3))          # a sombra dela
    cor = mist(cor, C["linho_breu"], .55 * liso(2.6, 0, v))
    H = H + 1.4 * liso(13.8, 12.2, v)
    # ponto: corre ao longo da beira, um pouco inclinado, e afunda o pano nas duas pontas
    rg = RG(12)
    n = int(round(270 / 22.5))
    for i in range(n):
        c, t = (i + .5) * 270 / n + rg.uniform(-1, 1), math.radians(rg.uniform(14, 24))
        dx, dy = X - c, Y - 9.0 - rg.uniform(-1, 1)
        a, b = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)
        L, r = 8.6, 2.3
        d = np.hypot(np.maximum(np.abs(a) - L + r, 0), b)
        H = H - 2.2 * gauss(np.hypot((np.abs(a) - L), b), 3.0) - .7 * gauss(b, 4.5) * (np.abs(a) < L)
        cor = mist(cor, C["linho_breu"] * .8, .55 * liso(r + 2.4, r, d))
        cor = mist(cor, lin("#141216") * (1 + .9 * np.clip(1 - (b / r) ** 2, 0, 1)[..., None]), liso(r + .35, r - .35, d))
        H = np.where(d < r, H + 1.6 * np.sqrt(np.clip(1 - (d / r) ** 2, 0, 1)), H)
    return dict(cor=cor, H=H, rug=np.full(X.shape, .93), oc=.75 + .25 * liso(0, 6, v))


def miolo(k):
    x, y, w, h = MIOLO
    X, Y = np.meshgrid((np.arange(w * k) + .5) / k * MM, (np.arange(h * k) + .5) / k * MM)
    cor, H = _pano(X, Y + BEIRA[3] * MM, 1)       # continua o pano da beira
    return dict(cor=cor, H=H, rug=np.full(X.shape, .94), oc=np.ones(X.shape))


def asa(k):
    """Topo dos talos cortados de uma vez, em pé, na chanfradura da beira: claro em cima, sombra só embaixo."""
    x, y, w, h = ASA
    larg, comp = 40.0, 40.0 * h / w
    X, Y = np.meshgrid((np.arange(w * k) + .5) / k * larg / w, (np.arange(h * k) + .5) / k * comp / h)
    cor = np.broadcast_to(C["murcho"] * .95, (*X.shape, 3)).copy()
    H = np.full(X.shape, -1.6)
    rg = RG(21)
    pts, r0 = [], 2.3
    for _ in range(9000):                          # sem sobrepor muito: talos encostados
        q = rg.uniform((-1, -1), (larg + 1, comp + 1))
        if all((q[0] - a) ** 2 + (q[1] - b) ** 2 > (1.72 * r0) ** 2 for a, b in pts):
            pts.append(q)
    tons = [C["corte"], C["palha"], lin("#B8B096"), C["crista"] * 1.1]
    for cx, cy in pts:
        r = r0 * rg.uniform(.92, 1.18)
        d = np.hypot((X - cx) * rg.uniform(.92, 1.08), Y - cy) / r
        m = d < 1
        tom = tons[int(rg.integers(4))] * rg.uniform(.90, 1.12)
        c = tom[None, None] * (1.12 - .26 * liso(.42, .15, d) - .20 * liso(.80, 1.0, d))[..., None]
        cor = np.where(m[..., None], c, cor)
        H = np.where(m, .9 * (1 - d ** 4) - .8 * liso(.4, .2, d) + rg.uniform(-.4, .4), H)
    cor = cor * (1 - .55 * liso(25, 38, X))[..., None]                    # a metade de baixo entra na sombra
    return dict(cor=cor, H=H, rug=np.full(X.shape, .88), oc=1 - .4 * liso(24, 38, X))


def _mapas(lado):
    """{nome: {papel: bloco uint8}} no tamanho do atlas pedido."""
    k = 4
    out = {}
    for nome, f, mm in (("beira", beira, MM), ("miolo", miolo, MM), ("asa", asa, 40 / 48)):
        q = f(k)
        e = k * 1024 // lado
        cx = lambda a: a.reshape(a.shape[0] // e, e, a.shape[1] // e, e, *a.shape[2:]).mean((1, 3))  # noqa: E731
        gy, gx = np.gradient(q["H"], mm / k)
        t = np.minimum(1, 1.2 / np.maximum(np.hypot(gx, gy), 1e-6))
        n = cx(np.stack([-gx * t, gy * t, np.ones_like(gx)], -1))
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)  # noqa: E731
        z = np.zeros_like(q["rug"])
        out[nome] = {"cor": u8(T.srgb(cx(q["cor"]))), "normal": u8(n * .5 + .5), "orm": u8(cx(np.stack([q["oc"], q["rug"], z], -1))), "rugosidade": u8(cx(q["rug"]))}
    return out


# ==========================================================================
# JPEG sequencial, sem perdas: abre só a camada de Huffman
# ==========================================================================
def _seg(b):
    """[(marca, corpo)], início e fim dos dados da imagem."""
    i, out = 2, []
    while True:
        m, n = b[i + 1], struct.unpack(">H", b[i + 2:i + 4])[0]
        out.append((m, b[i + 4:i + 2 + n]))
        i += 2 + n
        if m == 0xDA:
            return out, i, b.rindex(b"\xff\xd9")


def _tabelas(segs):
    tab = {}
    for m, c in segs:
        i = 0
        while m == 0xC4 and i < len(c):
            n, k, cod = c[i + 1:i + 17], i + 17, 0
            d = {}
            for L in range(16):
                for _ in range(n[L]):
                    d[(L + 1, cod)] = c[k]
                    k, cod = k + 1, cod + 1
                cod <<= 1
            tab[c[i]] = d
            i = k
    return tab


def abrir(b):
    """Coeficientes (blocos y, blocos x, componentes, 64) de um JPEG sem subamostragem, na ordem do arquivo."""
    segs, a, z = _seg(b)
    sof = next(c for m, c in segs if m == 0xC0)
    alt, larg, nc = struct.unpack(">HHB", sof[1:6])
    assert all(sof[7 + 3 * k] == 0x11 for k in range(nc)) and larg % 8 == alt % 8 == 0 and not any(m == 0xDD for m, _ in segs), "JPEG de outro tipo"
    sos = segs[-1][1]
    tab = _tabelas(segs)
    dc, ac = [tab[sos[2 + 2 * k] >> 4] for k in range(nc)], [tab[0x10 | sos[2 + 2 * k] & 15] for k in range(nc)]
    bits = "".join(map("{:08b}".format, b[a:z].replace(b"\xff\x00", b"\xff")))
    prox = [{f"{c:0{n}b}": s for (n, c), s in t.items()} for t in (*dc, *ac)]
    p, Q, ant = 0, np.zeros((alt // 8, larg // 8, nc, 64), np.int32), [0] * nc

    def simb(t):
        nonlocal p
        n = 1
        while (s := t.get(bits[p:p + n])) is None:
            n += 1
        p += n
        return s

    def valor(n):
        nonlocal p
        if not n:
            return 0
        v = int(bits[p:p + n], 2)
        p += n
        return v if v >> (n - 1) else v - (1 << n) + 1
    for y in range(Q.shape[0]):
        for x in range(Q.shape[1]):
            for k in range(nc):
                q = Q[y, x, k]
                ant[k] += valor(simb(prox[k]))
                q[0] = ant[k]
                i = 1
                while i < 64:
                    s = simb(prox[nc + k])
                    if s == 0:
                        break
                    i += s >> 4
                    if s & 15:
                        q[i] = valor(s & 15)
                    i += 1
    return Q


def _codigos(freq):
    """Huffman de 16 bits no máximo (anexo K.2 da norma): (contagem por comprimento, símbolos), {símbolo: código em texto}."""
    import heapq
    f = {**{s: n for s, n in freq.items() if n}, 256: .5}
    if len(f) == 1:
        f[0] = 1
    h = [(n, i, (s,)) for i, (s, n) in enumerate(sorted(f.items(), key=lambda x: (x[1], -x[0])))]
    comp = dict.fromkeys(f, 0)
    heapq.heapify(h)
    k = len(h)
    while len(h) > 1:
        a, b = heapq.heappop(h), heapq.heappop(h)
        for s in a[2] + b[2]:
            comp[s] += 1
        heapq.heappush(h, (a[0] + b[0], k, a[2] + b[2]))
        k += 1
    bits = [0] * 64
    for n in comp.values():
        bits[n] += 1
    for i in range(63, 16, -1):
        while bits[i]:
            j = i - 2
            while not bits[j]:
                j -= 1
            bits[i] -= 2
            bits[i - 1] += 1
            bits[j + 1] += 2
            bits[j] -= 1
    i = max(k for k in range(17) if bits[k])
    bits[i] -= 1                                    # o símbolo falso (256) sai: nenhum código só de uns
    ordem = sorted((s for s in comp if s != 256), key=lambda s: (comp[s], s))
    cod, out, k = 0, {}, 0
    for n in range(1, 17):
        for _ in range(bits[n]):
            out[ordem[k]] = f"{cod:0{n}b}"
            cod, k = cod + 1, k + 1
        cod <<= 1
    return bytes(bits[1:17]) + bytes(ordem), out


def fechar(b, Q):
    """O mesmo arquivo `b` com os coeficientes Q."""
    segs, _, _ = _seg(b)
    nc = Q.shape[2]
    fluxo, freq, ant = [], [{} for _ in range(4)], [0] * nc

    def por(t, s, v=0, n=0):
        freq[t][s] = freq[t].get(s, 0) + 1
        fluxo.append((t, s, f"{v if v > 0 else v + (1 << n) - 1:0{n}b}" if n else ""))
    for bl in Q.reshape(-1, nc, 64):
        for k in range(nc):
            q = bl[k].tolist()
            c = int(k > 0)
            d, ant[k] = q[0] - ant[k], q[0]
            por(c, abs(d).bit_length(), d, abs(d).bit_length())
            z = 0
            ult = max((i for i in range(1, 64) if q[i]), default=0)
            for v in q[1:ult + 1]:
                if not v:
                    z += 1
                    continue
                while z > 15:
                    por(2 + c, 0xF0)
                    z -= 16
                n = abs(v).bit_length()
                por(2 + c, z << 4 | n, v, n)
                z = 0
            if ult < 63:
                por(2 + c, 0)
    t = [_codigos(f) for f in freq[:2 if nc == 1 else 4]] if nc > 1 else [_codigos(freq[0]), None, _codigos(freq[2])]
    s = "".join(t[a][1][x] + e for a, x, e in fluxo)
    s += "1" * (-len(s) % 8)
    dados = int(s, 2).to_bytes(len(s) // 8, "big").replace(b"\xff", b"\xff\x00")
    out = b"\xff\xd8"
    seg = lambda m, c: bytes((0xFF, m)) + struct.pack(">H", len(c) + 2) + c  # noqa: E731
    for m, c in segs:
        if m == 0xC4:
            continue
        if m == 0xDA:
            for i, cl in ((0, 0), (2, 0x10), (1, 1), (3, 0x11)):
                if i < len(t) and t[i]:
                    out += seg(0xC4, bytes((cl,)) + t[i][0])
            c = bytes((nc,)) + b"".join(bytes((c[1 + 2 * k], 0x11 if k else 0)) for k in range(nc)) + c[1 + 2 * nc:]
        out += seg(m, c)
    return out + dados + b"\xff\xd9"


def por(imagens, lado):
    """Põe os ladrilhos em cada imagem: `imagens` = {papel: bytes}, papel cor, normal, orm ou rugosidade (as outras passam intactas)."""
    M, k, out = _mapas(lado), 1024 // lado, dict(imagens)
    for papel in ("cor", "normal", "orm", "rugosidade"):
        if papel not in imagens:
            continue
        b = imagens[papel]
        im = Image.open(io.BytesIO(b))
        a = np.asarray(im).copy()
        for nome, (x, y, w, h) in TILES.items():
            a[y // k:(y + h) // k, x // k:(x + w) // k] = M[nome][papel]
        g = io.BytesIO()
        Image.fromarray(a).save(g, "JPEG", qtables=im.quantization, subsampling=0, optimize=True)
        Q, N = abrir(b), abrir(g.getvalue())
        for x, y, w, h in TILES.values():
            s = (slice(y // k // 8, (y + h) // k // 8), slice(x // k // 8, (x + w) // k // 8))
            Q[s] = N[s]
        out[papel] = fechar(b, Q)
    return out


def conferir(antes, depois, lado, usados):
    """Maior diferença nos pixels fora dos ladrilhos (tem de ser 0) e quantos pixels usados (máscara) caem nos ladrilhos (0)."""
    k, t = 1024 // lado, np.zeros((lado, lado), bool)
    for x, y, w, h in TILES.values():
        t[y // k:(y + h) // k, x // k:(x + w) // k] = True
    d = 0
    for p in antes:
        A, B = (np.asarray(Image.open(io.BytesIO(q[p]))).astype(int) for q in (antes, depois))
        d = max(d, int(np.abs(A - B)[~t].max()))
    return d, int((t & usados).sum())
