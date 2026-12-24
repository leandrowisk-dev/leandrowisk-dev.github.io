"""Ações novas do Lacaio do Ermo: `attack_2`, `attack_wide`, `carry-loop` e `death_elite`, sem tocar nas 7 aprovadas nem nos .glb/.fbx.

    python3 acoes_novas.py resolver TRAB [ação ...]     # calcula as poses (TRAB/<ação>.npz)
    python3 acoes_novas.py medir TRAB [ação ...]        # régua em todos os quadros: cheia, leve e lâmina do elite
    python3 acoes_novas.py tabela TRAB ação [elite]     # onde estão o fio, o topo, o bico e o pé do cabo em cada quadro (mm)
    python3 acoes_novas.py exportar TRAB                # acoes/lacaio_acoes.glb: esqueleto e ações, sem malha
    python3 acoes_novas.py anexar BASE.glb SAIDA.glb    # cola as ações num .glb com o mesmo esqueleto (não muda o resto)

TRAB é uma pasta de trabalho fora do repositório. Tudo parte dos .glb aprovados: esqueleto, malha, pesos e a pose do quadro 1
do `idle-loop` são lidos deles, sem abrir o Blender. O motor (canais, IK, capa, dedos, régua) é o de `animacao.py`.

As poses são matrizes "descanso -> pose" no mundo do Blender (metros, frente -Y, esquerda dele +X), uma por osso e quadro.
"""
import json
import pathlib
import struct
import sys

import numpy as np
from scipy.spatial import cKDTree

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import animacao as A  # noqa: E402
from animacao import FPS, LADOS, P, PARADO, Canais, afim, apl, base, de_quat, eixo_ang, em_volta, gauss, nrm, onda, quat, rad, suave  # noqa: E402

PR = A.PR
SAIDA = AQUI / "acoes" / "lacaio_acoes.glb"
A.PLANTA += ("attack_2", "attack_wide", "carry-loop")
A.LOOPS += ("carry-loop",)
A.Regua.PARES = A.Regua.PARES + [("arma", "Head"), ("arma", "linho")]
GLB = {"cheia": AQUI / "lacaio-do-ermo.glb", "leve": AQUI / "lacaio-do-ermo_leve.glb"}
NOVAS = {"attack_2": "attack_2", "attack_wide": "attack_wide", "carry-loop": "carry_loop", "death_elite": "death_elite"}
G2B = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.]])              # mundo do glTF (Y para cima) -> Blender


# ==========================================================================
# 1. .glb em numpy
# ==========================================================================
TIPO = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NUM = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def ler_glb(arq):
    b = pathlib.Path(arq).read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def gravar_glb(arq, j, blob):
    blob = bytes(blob) + b"\0" * (-len(blob) % 4)
    j["buffers"] = [{"byteLength": len(blob)}]
    t = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode()
    t += b" " * (-len(t) % 4)
    arq = pathlib.Path(arq)
    arq.parent.mkdir(parents=True, exist_ok=True)
    arq.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(t) + len(blob)) + struct.pack("<I4s", len(t), b"JSON") + t + struct.pack("<I4s", len(blob), b"BIN\0") + blob)


def vetor(j, blob, i):
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    dt, n = TIPO[a["componentType"]], NUM[a["type"]]
    ini, t = v.get("byteOffset", 0) + a.get("byteOffset", 0), dt().itemsize * n
    p = v.get("byteStride", t)
    x = np.stack([np.frombuffer(blob, dt, n, ini + k * p) for k in range(a["count"])]) if p != t else np.frombuffer(blob, dt, a["count"] * n, ini).reshape(-1, n)
    return x / np.iinfo(dt).max if a.get("normalized") else x


def trs(no):
    M = np.eye(4)
    x, y, z, w = no.get("rotation", (0, 0, 0, 1))
    M[:3, :3] = de_quat(np.array([w, x, y, z], float)) @ np.diag(no.get("scale", (1, 1, 1)))
    M[:3, 3] = no.get("translation", (0, 0, 0))
    return M


def poses_do_glb(arq, nome):
    """Ação do .glb -> {osso: (T, 4, 4)} descanso -> pose, no mundo do Blender, quadro a quadro."""
    j, b = ler_glb(arq)
    an = next(a for a in j["animations"] if a["name"] == nome)
    pele = j["skins"][0]
    ibm = vetor(j, b, pele["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
    T = int(round(max(vetor(j, b, s["input"])[-1, 0] for s in an["samplers"]) * FPS)) + 1
    loc = {i: np.tile(trs(n), (T, 1, 1)) for i, n in enumerate(j["nodes"])}
    t = np.arange(T) / FPS
    for c in an["channels"]:
        s = an["samplers"][c["sampler"]]
        x, y = vetor(j, b, s["input"])[:, 0].astype(float), vetor(j, b, s["output"]).astype(float)
        i = c["target"]["node"]
        if c["target"]["path"] == "translation":
            loc[i][:, :3, 3] = np.stack([np.interp(t, x, y[:, k]) for k in range(3)], -1)
        elif c["target"]["path"] == "rotation":
            for k in range(1, len(y)):
                y[k] *= np.sign(y[k] @ y[k - 1]) or 1
            q = np.stack([np.interp(t, x, y[:, k]) for k in (3, 0, 1, 2)], -1)
            loc[i][:, :3, :3] = de_quat(q)
    pai = {f: i for i, n in enumerate(j["nodes"]) for f in n.get("children", ())}
    glo = {}

    def g(i):
        if i not in glo:
            glo[i] = g(pai[i]) @ loc[i] if i in pai else loc[i]
        return glo[i]
    return {j["nodes"][i]["name"]: G2B @ g(i) @ ibm[k] @ np.linalg.inv(G2B) for k, i in enumerate(pele["joints"])}


class Modelo(A.Modelo):
    """Esqueleto e malha lidos do .glb aprovado, com a mesma interface do Modelo de `animacao.py`."""

    def __init__(self, _=None, versao="cheia", lamina="comum"):
        j, b = ler_glb(GLB[versao])
        self.versao, pele = versao, j["skins"][0]
        ibm = vetor(j, b, pele["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
        nome = [j["nodes"][i]["name"] for i in pele["joints"]]
        paid = {j["nodes"][f]["name"]: n["name"] for n in j["nodes"] for f in n.get("children", ()) if n["name"] in nome}
        self.ossos = []

        def poe(n):
            if n not in self.ossos:
                if paid.get(n):
                    poe(paid[n])
                self.ossos.append(n)
        for n in nome:
            poe(n)
        self.pai = {n: paid.get(n) for n in self.ossos}
        self.rest = {n: G2B @ np.linalg.inv(ibm[nome.index(n)]) for n in self.ossos}
        for M in self.rest.values():
            M[:3, :3] = np.stack(list(nrm(M[:3, :3].T)), 1)
        self.cab = {n: M[:3, 3].copy() for n, M in self.rest.items()}
        pr = j["meshes"][next(n["mesh"] for n in j["nodes"] if "mesh" in n)]["primitives"][0]
        X = vetor(j, b, pr["attributes"]["POSITION"]).astype(float) @ G2B[:3, :3].T
        uv = vetor(j, b, pr["attributes"]["TEXCOORD_0"]).astype(float) * 1024
        J, W = vetor(j, b, pr["attributes"]["JOINTS_0"]).astype(int), vetor(j, b, pr["attributes"]["WEIGHTS_0"]).astype(float)
        F = vetor(j, b, pr["indices"]).reshape(-1, 3).astype(int)
        col = np.zeros((len(X), len(self.ossos)))
        ondeja = np.array([self.ossos.index(n) for n in nome])
        for k in range(4):
            np.add.at(col, (np.arange(len(X)), ondeja[J[:, k]]), W[:, k])
        # o .glb repete vértices nas costuras de UV: solda os que têm a mesma posição e o mesmo peso
        ch = np.c_[(X * 1e6).round(), col.argmax(1)]
        _, um, inv = np.unique(ch, axis=0, return_index=True, return_inverse=True)
        inv = inv.ravel()
        self.V, self.W, self.F = X[um], col[um] / col[um].sum(1, keepdims=True), inv[F]
        ok = (self.F[:, 0] != self.F[:, 1]) & (self.F[:, 1] != self.F[:, 2]) & (self.F[:, 0] != self.F[:, 2])
        self.F, F = self.F[ok], F[ok]
        self.dono = self.W.argmax(1)
        self._pecas(uv[F].mean(1))
        if lamina == "elite":
            self._lamina_do_elite()

    def _pecas(self, uvf):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        a = self.F[:, [0, 1]].ravel(), self.F[:, [1, 2]].ravel()
        self.ilha = connected_components(coo_matrix((np.ones(len(a[0])), a), shape=(len(self.V),) * 2), False)[1]
        self.peca = {}
        for i in np.unique(self.ilha[self.F[:, 0]]):
            f = np.nonzero(self.ilha[self.F[:, 0]] == i)[0]
            osso = self.ossos[np.bincount(self.dono[self.F[f]].ravel()).argmax()]
            if osso.startswith("sec_capa") or osso == "sec_linho":
                n = "pontas" if osso == "sec_linho" else "linho" if uvf[f][:, 0].mean() > 466 else "capa"
            else:
                n = osso.replace(P, "")
            self.peca.setdefault(n, []).append(f)
        self.peca = {k: np.concatenate(v) for k, v in self.peca.items()}

    def _lamina_do_elite(self):
        """A roçadoura do elite (`props/rocadoura_elite*.glb`): mesmos vértices da comum, com a lâmina levada para o contorno novo.
        Sem o arquivo, ou se ele não casar vértice a vértice, vale a provisória: a comum esticada a partir de s 1300."""
        k = np.unique(self.F[self.peca["sec_arma"]])
        x = apl(np.linalg.inv(self.rest["sec_arma"])[None], self.V[k])[0]
        fim = "" if self.versao == "cheia" else "_leve"
        novo = estica_lamina(x)
        a, b = (AQUI / "props" / f"{n}{fim}.glb" for n in ("rocadoura", "rocadoura_elite"))
        if a.exists() and b.exists():
            va, vb = pontos_da_malha(a), pontos_da_malha(b)
            d, i = cKDTree(va).query(x)
            if len(va) == len(vb) and d.max() < 1e-5 and np.abs(vb[i] - novo).max() < .03:
                novo = vb[i]
            else:
                print("  aviso: a roçadoura do elite não casa com a comum; usei a lâmina provisória")
        self.V[k] = apl(self.rest["sec_arma"][None], novo)[0]


def pontos_da_malha(arq):
    """Vértices de um .glb de objeto (m), nos eixos do Blender."""
    j, b = ler_glb(arq)
    out = []
    for n in j["nodes"]:
        for p in j["meshes"][n["mesh"]]["primitives"] if "mesh" in n else ():
            x = vetor(j, b, p["attributes"]["POSITION"]).astype(float)
            out.append((x @ trs(n)[:3, :3].T + trs(n)[:3, 3]) @ G2B[:3, :3].T)
    return np.concatenate(out)


def estica_lamina(x):
    """Pontos no referencial da ferramenta (m) -> a lâmina do elite."""
    x = x.copy()
    s, u = x[:, 2] * 1000 + PR.ORIGEM_S, -x[:, 1] * 1000
    d = np.maximum(s - 1300, 0)
    w = suave(0, 110, d)
    uf = np.where(u > 37, 37 * 1.4 + (u - 37) * 1.64, u * 1.4)
    x[:, 1] = -(np.where(d > 0, u * 1.06 * (1 - w) + uf * w, u)) / 1000
    x[:, 2] = (np.where(d > 0, 1300 + d * 1.5, s) - PR.ORIGEM_S) / 1000
    return x


# ==========================================================================
# 2. O que falta ao motor: ferramenta por quaternion, mão que muda de lado no cabo, fim com o cabo virado
# ==========================================================================
A.Modelo = Modelo                                                                       # Cena, Régua e medidas passam a ler o .glb


def mira(d, b):
    """Direção do cabo e do bico (vetores no mundo) -> (az, el, giro)."""
    d = nrm(np.array(d, float))
    b = nrm(np.array(b, float) - d * (np.array(b, float) @ d))
    az, el = np.degrees(np.arctan2(d[0], -d[1])), np.degrees(np.arcsin(d[2]))
    x = A.ferramenta(np.array([az]), np.array([el]), np.zeros(1), np.zeros((1, 3)))[0, :3, :3].T @ b
    return az, el, np.degrees(np.arctan2(x[0], -x[1]))


def rumo(C, chaves):
    """Chaves (quadro, az, el, giro) -> canais az, el e giro, com o caminho feito em quaternion: passar pela vertical não
    dá salto. Duas chaves iguais seguidas seguram a pose."""
    q = np.array([k[0] for k in chaves], float)
    R = np.concatenate([A.ferramenta(np.array([a]), np.array([e]), np.array([g]), np.zeros((1, 3)))[:, :3, :3] for _, a, e, g in chaves])
    y = quat(R)
    m = np.zeros_like(y)
    for i in range(1, len(q) - 1):
        d0, d1 = (y[i] - y[i - 1]) / (q[i] - q[i - 1]), (y[i + 1] - y[i]) / (q[i + 1] - q[i])
        if np.linalg.norm(d0) > 1e-6 and np.linalg.norm(d1) > 1e-6:
            h0, h1 = q[i] - q[i - 1], q[i + 1] - q[i]
            m[i] = (d0 * h1 + d1 * h0) / (h0 + h1)
            m[i] *= max(0.0, min(1.0, 2.5 * min(np.linalg.norm(d0), np.linalg.norm(d1)) / max(np.linalg.norm(m[i]), 1e-9)))
    x = np.arange(1, C.T + 1.0)
    i = np.clip(np.searchsorted(q, x, "right") - 1, 0, len(q) - 2)
    h = q[i + 1] - q[i]
    s = ((x - q[i]) / h)[:, None]
    h = h[:, None]
    z = (2 * s ** 3 - 3 * s ** 2 + 1) * y[i] + (s ** 3 - 2 * s ** 2 + s) * h * m[i] + (3 * s ** 2 - 2 * s ** 3) * y[i + 1] + (s ** 3 - s ** 2) * h * m[i + 1]
    R = de_quat(z)
    d = R[:, :, 2]
    az, el = np.degrees(np.unwrap(np.arctan2(d[:, 0], -d[:, 1]))), np.degrees(np.arcsin(np.clip(d[:, 2], -1, 1)))
    az += 360 * round((chaves[0][1] - az[0]) / 360)
    R0 = A.ferramenta(az, el, np.zeros(C.T), np.zeros((C.T, 3)))[:, :3, :3]
    g = np.swapaxes(R0, 1, 2) @ R
    gi = np.degrees(np.unwrap(np.arctan2(g[:, 1, 0], g[:, 0, 0])))
    C["az"], C["el"], C["giro"] = az[:, None], el[:, None], (gi + 360 * round((chaves[0][3] - gi[0]) / 360))[:, None]


A_painel = A.Corpo.painel_do_braco


class Corpo(A.Corpo):
    """O mesmo corpo, com mais peso na folga entre antebraço e painel, no punho reto e no cotovelo dobrado (`reto`)."""
    reto = 0.0
    alto = None                                                                         # (T,) 0..1: quadros em que o braço pode ir acima do ombro
    _aperta = False

    def dados_braco(self, l, M, Ma, s):
        D = super().dados_braco(l, M, Ma, s)
        if self.alto is not None and len(self.alto) == len(Ma):
            D |= dict(alto=self.alto, iCr=np.linalg.inv(M[P + "Head"]))
        return D

    def braco(self, D, p):
        r = super().braco(D, p)
        if "alto" in D:                                                                 # lado e frente que continuam a valer com o braço erguido
            U = r["Up"]
            h = np.maximum(np.hypot(U[..., 0], U[..., 1]), 1e-6)
            e = np.degrees(np.arccos(np.clip(-U[..., 2], -1, 1)))
            r["lat"], r["fr"] = e * LADOS[D["l"]] * U[..., 0] / h, -e * U[..., 1] / h
            if self._aperta:                                                            # os limites do motor sobem junto com `alto`
                for k, lim, mais in (("fr", 55, 43 if D["l"] == "Right" else 16), ("lat", 46, 46), ("cot", 100, 18)):
                    r[k] = np.minimum(r[k], np.maximum(lim, r[k] - mais * D["alto"]))
                r["sobe"] = np.maximum(e - 98, 0)
        return r

    @staticmethod
    def painel_do_braco(Up, s):
        """O painel copia o braço, mas não passa da horizontal."""
        U = Up.copy()
        U[..., 2] = np.minimum(U[..., 2], -.03)
        return A_painel(U, s)

    def custo_braco(self, D, p, ref, nucleo):
        self._aperta = True
        c, r = super().custo_braco(D, p, ref, nucleo)
        self._aperta = False
        if "alto" in D:
            c = c + 4 * (r["sobe"] / 5) ** 2 + 2 * (np.maximum((6 if D["l"] == "Left" else 14) - r["lat"], 0) / 8) ** 2 * D["alto"]
            q = np.stack([r["E"] + (r["W"] - r["E"]) * w for w in (.3, .6, .9, 1.2)], -2)
            c = c + self.longe(self.obstaculo("Head"), D["iCr"], q, .045, .006)          # antebraço e cabo longe do crânio
            if D["l"] == "Right":
                h = D["alvo"][..., None, :] + D["Ra"][..., None, :, 2] * np.arange(-.6, .75, .09)[:, None]
                c = c + self.longe(self.obstaculo("Head"), D["iCr"], h, .055, .006)
        c = c + 6 * (np.maximum(r["dobra"] - 25, 0) / 4) ** 2 + self.reto * (np.maximum(24 - r["sobra"], 0) / 6) ** 2
        if nucleo.get("capa") is not None:
            s = LADOS[D["l"]]
            R = np.swapaxes(self.painel_do_braco(r["Up"], s), -1, -2) @ np.swapaxes(D["peito"], -1, -2)
            piv = self.m.cab["sec_capa_E" if s > 0 else "sec_capa_D"]
            for w in (.2, .4, .6, .8, 1.0, 1.2, 1.4):
                q = (R @ (r["E"] + (r["W"] - r["E"]) * w - D["S"])[..., None])[..., 0] + piv
                d = nucleo["capa"][D["l"]].query(q.reshape(-1, 3), distance_upper_bound=.06)[0].reshape(q.shape[:-1])
                c = c + 3 * (np.maximum(.036 - np.minimum(d, .06), 0) / .008) ** 2
            Mi = np.linalg.inv(D["Mc"])                                                         # e longe das pontas do linho, que pendem na frente do peito
            for w in (.3, .6, .9, 1.2, 1.4):
                q = r["E"] + (r["W"] - r["E"]) * w
                q = (Mi[..., :3, :3] @ q[..., None])[..., 0] + Mi[..., :3, 3]
                d = self.nuvem_linho().query(q.reshape(-1, 3), distance_upper_bound=.09)[0].reshape(q.shape[:-1])
                c = c + 1.5 * (np.maximum(.062 - np.minimum(d, .09), 0) / .012) ** 2
        return c, r

    def nuvem_linho(self):
        """Pontas do linho penduradas (15 graus à frente do descanso), no referencial da capa."""
        if not hasattr(self, "_linho"):
            m = self.m
            f = m.F[m.peca["pontas"]]
            w = np.array([(a, b, 3 - a - b) for a in range(4) for b in range(4 - a)]) / 3
            p = np.einsum("kq,fqi->fki", w, m.V[f]).reshape(-1, 3)
            c = m.cab["sec_linho"]
            self._linho = cKDTree((p - c) @ eixo_ang((1, 0, 0), np.array(-15.0)).T + c)
        return self._linho


A.Corpo = Corpo


BACIA_CARGA, APOIO_NA_CAPA = (0, .050, -.085), (0, .10, 1.39)                           # bacia (m) e o ponto da capa que a pedra toca, no descanso
MAO_ALTA = {"Left": .012, "Right": .015}


def onda_lenta(T):
    """1 no quadro 1, -1 no meio, com parada nas duas pontas: o peso fica num pé e depois passa para o outro."""
    f = np.arange(T) / (T - 1)
    x = np.cos(2 * np.pi * f)
    return np.sin(np.pi / 2 * x)


class Acoes(A.Acoes):
    def __init__(self, trab):
        super().__init__(trab)
        arq = self.trab / "bracos_idle.npz"
        if arq.exists():
            z = np.load(arq)
            self._bracos_idle = {l: z[l] for l in LADOS}
            self._molas_idle = {k: z["m" + k] for k in "TL"}
            self._idle()
        else:
            self.idle_loop()
            np.savez(arq, **self._bracos_idle, **{"m" + k: v for k, v in self._molas_idle.items()})
        arq = self.trab / "idle-loop.npz"
        if not arq.exists():
            np.savez(arq, **poses_do_glb(GLB["cheia"], "idle-loop"))
        self.I = A.ler(self.trab, "idle-loop")

    def _costura(self, C, entra, sai, virado):
        """Como `costura`, mas a ferramenta pode terminar virada: az + 180, el 180 - el e giro 180 são a mesma pose."""
        I = self._idle()
        g, az, el = C["giro"].copy(), C["az"].copy(), C["el"].copy()
        A.costura(C, I, entra, sai)
        C["giro"] = g
        if virado:
            T, q, n = C.T, np.arange(C.T), I.T - 1
            w1, w2 = 1 - suave(0, entra, q)[:, None], suave(T - 1 - sai, T - 1, q)[:, None]
            k = 180 * round((az[-1, 0] - PARADO["az"]) / 180)
            e = (q - (T - 1)) % n
            C["az"] = (az + w1 * (I["az"][q % n] - PARADO["az"])) * (1 - w2) + w2 * (I["az"][e] + k)
            C["el"] = (el + w1 * (I["el"][q % n] - PARADO["el"])) * (1 - w2) + w2 * (180 - I["el"][e])

    def _golpe(self, C, entra, sai, giro_mao=None, virado=False, cede=None, **kw):
        """Canais -> poses: costura com o parado, alcance, braços e ferramenta juntos, molas e emenda exata.
        `giro_mao` = {lado: [(quadro, graus)]}: quanto a mão roda em volta do cabo, a mais do que no parado.
        `cede` = {painel: [(quadro, (x, y, z))]}: graus que o painel de junco cede ao antebraço, no referencial da capa."""
        self._costura(C, entra, sai, virado)
        print("  ferramenta trazida para perto (mm):", A.alcance(self.c, C).round(0))
        ref0 = self.c.ref
        ref = {}
        for l in LADOS:
            ref[l] = np.tile(ref0[l], (C.T, 1))
            for k, ch in (giro_mao or {}).get(l, {}).items():                           # 0 = giro no cabo, 1 = obliquidade, 2 = cotovelo
                ref[l][:, k] += np.array([A.AB.Curva([(q, [float(v)]) for q, v in ch])(q)[0] for q in range(1, C.T + 1)])
        self.c.ref = ref
        antes = {k: C[k].copy() for k in ("p600", "az", "el")}
        try:
            b = self._tudo(C, sai, entra, **kw)
        finally:
            self.c.ref, self.c.K.reto, self.c.K.alto = ref0, 0.0, None
        d = np.linalg.norm(C["p600"] - antes["p600"], axis=1) * 1000
        print("  desvio da ferramenta por quadro (mm):", d.round().astype(int).tolist())
        print("  p600 a cada 3 quadros:", [(int(q + 1), C["p600"][q].round(2).tolist(), round(float(C["az"][q, 0])), round(float(C["el"][q, 0]))) for q in range(0, C.T, 3)])
        M, rel, _ = self._molas_fundidas(C, b, 6, sai)
        for n, ch in (cede or {}).items():
            R = A.rot(Canais(C.T, {"a": (0, 0, 0)}).chaves("a", ch)["a"])
            M[n] = M["sec_capa"] @ em_volta(R, self.c.m.cab[n]) @ np.linalg.inv(M["sec_capa"]) @ M[n]
        # o painel é resolvido quadro a quadro; aqui a virada dele perde o soco (média 1-2-1, duas vezes, pontas fixas)
        for n in ("sec_capa_E", "sec_capa_D"):
            piv, G = self.c.m.cab[n], M["sec_capa"]
            L = (np.linalg.inv(G) @ M[n])[:, :3, :3]
            for _ in range(2):
                X = L.copy()
                X[1:-1] = L[:-2] + 2 * L[1:-1] + L[2:]
                U, _s, Vt = np.linalg.svd(X)
                L = U @ Vt
            M[n] = G @ em_volta(L, piv)
        return self._emenda_exata(M), rel

    def _emenda_exata(self, M, n=6):
        """O quadro 1 e o último ficam iguais aos do .glb aprovado (a diferença, de centésimos de mm, some em n quadros)."""
        m = self.c.m
        B, I = m.basis(M), m.basis({k: v[:1] for k, v in self.I.items()})
        T = len(B["sec_arma"])
        q = np.arange(T)
        pior = 0.0
        out = {}
        for o in m.ossos:
            for t0, w in ((0, 1 - suave(0, n, q)), (T - 1, suave(T - 1 - n, T - 1, q))):
                D = I[o][0] @ np.linalg.inv(B[o][t0])
                pior = max(pior, np.linalg.norm(D[:3, 3]) * 1000)
                R = A.slerp(np.tile(np.eye(3), (T, 1, 1)), np.tile(D[:3, :3], (T, 1, 1)), w)
                X = B[o].copy()
                X[:, :3, :3] = R @ B[o][:, :3, :3]
                X[:, :3, 3] = B[o][:, :3, 3] + w[:, None] * (I[o][0][:3, 3] - B[o][t0][:3, 3])
                B[o] = X
            rel = m.rest[o] if not m.pai[o] else np.linalg.inv(m.rest[m.pai[o]]) @ m.rest[o]
            W = rel @ B[o] if not m.pai[o] else out[m.pai[o]] @ m.rest[m.pai[o]] @ rel @ B[o]
            out[o] = W @ np.linalg.inv(m.rest[o])
        print(f"  emenda acertada: {pior:.3f} mm")
        return out

    # ---- pancada de cima ------------------------------------------------------
    def attack_2(self):
        """Puxa a roçadoura para cima e para trás do ombro direito e corta em diagonal até a cintura do outro lado, com o peso no pé da frente."""
        T = 37
        C = Canais(T, PARADO)
        # pernas e bacia empurram primeiro; o tronco destorce um quadro depois, a cabeça não sai do alvo
        C.chaves("quadril_r", [(1, None), (6.3, (-4, 1, -18)), (7.8, (-4, 1, -19)), (12.4, (10, 0, 2)), (15, (15, 0, 6)), (18, (14, 0, 6)), (23, (8, 0, -5)), (28, (3, 0, -2)), (34, None), (37, None)])
        C.chaves("quadril", [(1, None), (4, (-.010, .015, -.040)), (6.5, (-.022, .050, -.036)), (7.8, (-.022, .048, -.036)), (12.4, (.030, -.095, -.080)), (15, (.036, -.112, -.105)), (18, (.034, -.108, -.100)), (22, (.022, -.08, -.075)), (28, (0, .0, -.048)), (34, None), (37, None)])
        C.chaves("sp0", [(1, None), (6.8, (0, 0, -6)), (8.2, (0, 0, -6)), (13, (8, 0, 2)), (15.5, (11, 0, 3)), (18.5, (10, 0, 3)), (23.5, (7, 0, -2)), (30, (5, 0, 0)), (35, None), (37, None)])
        C.chaves("sp1", [(1, None), (6.8, (-1, 0, -9)), (8.4, (-1, 0, -9)), (13, (7, 0, 2)), (15.5, (10, 0, 4)), (19, (9, 0, 4)), (24, (6, 0, -4)), (31, (5, 0, -3)), (35, None), (37, None)])
        C.chaves("sp2", [(1, None), (6.8, (-4, 0, -12)), (8.6, (-4, 0, -12)), (13, (6, 0, 2)), (15.5, (10, 0, 5)), (19.5, (9, 0, 5)), (24.5, (6, 0, -5)), (31, (4, 0, -3)), (36, None), (37, None)])
        C.chaves("pesc", [(1, None), (6.5, (4, 0, 18)), (8.5, (4, 0, 18)), (13, (-6, 0, 0)), (19, (-9, 0, -4)), (31, (5, 0, 5)), (36, None), (37, None)])
        C.chaves("cabeca", [(1, None), (6.5, (0, 0, 20)), (8.5, (0, 0, 20)), (13, (-14, 0, -3)), (19, (-12, 0, -6)), (31, (-8, 0, 0)), (36, None), (37, None)])
        C.chaves("ombR", [(1, None), (6.5, (0, 0, 4)), (8.5, (0, 0, 4)), (13, (0, 0, 12)), (18, (0, 0, 12)), (30, None), (37, None)])
        C.chaves("ombL", [(1, None), (6.5, (0, 3, -16)), (8.5, (0, 3, -16)), (13, (0, 2, -8)), (18, (0, 2, -4)), (30, None), (37, None)])
        C.chaves("capa_p", [(1, None), (4, (0, 0, .005)), (6.5, (0, 0, .006)), (10.5, (0, 0, .006)), (14, None), (37, None)])         # os ombros erguidos levantam a gola de junco
        # passo do pé esquerdo, que planta junto com o ferro; volta arrastando o peso
        x, y = PARADO["peL"]
        C.chaves("peL", [(1, None), (8, None), (12.4, (x - .01, y - .20)), (20, (x - .01, y - .20)), (28, None), (37, None)])
        C.chaves("altL", [(1, 0), (7.6, 0), (10.2, .055), (12.4, 0), (20, 0), (24, .035), (28, 0), (37, 0)])
        C.chaves("incL", [(1, 0), (7, 0), (8.8, -14), (11.4, 9), (13, 0), (19, 0), (22, -12), (26, 5), (28, 0), (37, 0)])
        C.chaves("incR", [(1, 0), (9, 0), (13.5, -20), (19, -18), (26, 0), (37, 0)])
        i = (1, -85, PARADO["el"], 0)
        alto, bate = mira((-.43, .80, .38), (-.24, -.53, .59)), mira((.10, -.98, -.05), (.43, -.22, -.67))
        fundo = mira((.42, -.90, .0), (.25, 0, -1))
        rumo(C, [i, (2, -85.5, PARADO["el"] + 2, -.6), (4.2, *mira((-.74, .08, .86), (-.5, -.8, .1))), (7.1, *alto), (8.1, *alto), (12.45, *bate), (15.4, *fundo), (17.6, *fundo),
                 (21.4, *mira((.02, -.76, .65), (.6, -.5, -.6))), (24.7, *mira((-.36, -.12, .92), (0, -.9, -.4))), (30, -80, 58, -4), (33.5, -85, PARADO["el"], 0), (37, -85, PARADO["el"], 0)])
        # o ponto do cabo sai de onde está a mão direita (m) e de quanto ela já correu
        pL = [(1, 1050), (2, 1035), (7, 465), (8, 455), (12.3, 130), (13.5, 130), (16, 180), (18, 230), (21.6, 390), (24.7, 660), (32, 1050), (37, 1050)]
        pR = [(1, 1150), (2, 1140), (7, 760), (8, 750), (12.3, 560), (13.5, 560), (16, 600), (18, 610), (21.6, 740), (24.7, 900), (32, 1150), (37, 1150)]
        C.chaves("pegaL", pL)
        C.chaves("pegaR", pR)
        d = A.ferramenta(C["az"][:, 0], C["el"][:, 0], C["giro"][:, 0], np.zeros((T, 3)))[:, :3, 2]
        m0 = np.array(PARADO["p600"]) + d[0] * (PARADO["pegaR"] - 600) / 1000
        mao = Canais(T, dict(a=m0))
        mao.chaves("a", [(1, m0), (2.2, m0 + (-.035, -.045, .08)), (4.2, (-.29, -.29, 1.17)), (7.1, (-.36, .03, 1.59)), (8.1, (-.36, .03, 1.59)), (10.4, (-.26, -.37, 1.42)), (12.7, (-.03, -.62, 1.19)), (15.6, (.07, -.69, .92)), (17.8, (.06, -.70, .93)),
                         (21.4, (-.09, -.62, .90)), (24.7, (-.21, -.55, .96)), (30, (-.12, -.38, .92)), (34, m0), (37, m0)])
        p = mao["a"] - d * (C["pegaR"] - 600) / 1000
        C["p600"] = p
        a = Canais(T, dict(a=0)).chaves("a", [(1, 0), (4, 9), (6.5, 0), (18, 0), (25, 9), (31, 0), (37, 0)])["a"]
        C["solta"] = np.c_[a, a * .5]
        self.c.K.alto = Canais(T, dict(a=0)).chaves("a", [(1, 0), (3, .3), (5, 1), (10.5, 1), (13, .4), (15, 0), (37, 0)])["a"][:, 0]
        firme = Canais(T, dict(a=0)).chaves("a", [(1, .10), (5, .10), (7, .04), (8, .04), (10.5, .08), (12.5, .03), (13.5, .03), (17, .06), (20, .10), (37, .10)])["a"]     # nas poses fortes a ferramenta fica onde foi pedida
        self.c.K.reto = 5.0
        return self._golpe(C, 6, 8, folga_p=firme, folga_ang=7, liso=.03,
                           cede={"sec_capa_E": [(1, (0, 0, 0)), (5, (0, 0, 0)), (6.7, (11, 0, 0)), (8.2, (11, 0, 0)), (10, (0, 0, 0)), (37, (0, 0, 0))],
                                 "sec_capa_D": [(1, (0, 0, 0)), (5, (0, 0, 0)), (6.8, (-7, 0, -3)), (8.2, (-7, 0, -3)), (9.7, (0, 0, 0)), (12, (-9, 0, -4)), (14.5, (0, 0, 0)), (18, (0, 0, 0)), (25, (0, 0, 0)), (29.5, (-6, 0, -3)), (34, (0, 0, 0)), (37, (0, 0, 0))]})

    # ---- arco largo ------------------------------------------------------------
    def attack_wide(self):
        """A vara sobe a prumo, tomba para a esquerda e varre o alto até a direita: quem gira é a bacia e o tronco."""
        T = 43
        C = Canais(T, PARADO)
        C.chaves("quadril_r", [(1, None), (4, (0, 0, 4)), (10, (2, 1, 29)), (11, (2, 1, 30)), (17.5, (8, 0, -1)), (20.5, (7, 0, -13)), (24, (6, -1, -21)), (27, (6, -1, -25)), (36, (1, 0, -5)), (41, None), (43, None)])
        C.chaves("quadril", [(1, None), (5, (.010, .010, -.040)), (10.5, (.030, .015, -.062)), (17.5, (-.005, -.050, -.070)), (23, (-.035, -.010, -.066)), (26.5, (-.040, 0, -.064)), (36, (-.008, 0, -.042)), (41, None), (43, None)])
        C.chaves("sp0", [(1, None), (11, (4, 0, 5)), (12.5, (5, 0, 5)), (18.5, (7, 0, -1)), (22.5, (6, 0, -5)), (27, (6, 0, -6)), (37, (5, 0, -1)), (42, None), (43, None)])
        C.chaves("sp1", [(1, None), (11, (4, 0, 9)), (13, (5, 0, 9)), (19, (7, 0, -3)), (23.7, (6, 0, -10)), (27.5, (6, 0, -11)), (37, (5, 0, -4)), (42, None), (43, None)])
        C.chaves("sp2", [(1, None), (11, (2, 0, 13)), (13, (4, 0, 13)), (19, (7, 0, -4)), (24.5, (5, 0, -12)), (28, (5, 0, -14)), (38, (4, 0, -5)), (42, None), (43, None)])
        C.chaves("pesc", [(1, None), (10, (2, 0, -24)), (13, (2, 0, -24)), (18, (-4, 0, 3)), (25, (-2, 0, 27)), (28, (-2, 0, 27)), (38, (5, 0, 9)), (42, None), (43, None)])
        C.chaves("cabeca", [(1, None), (10, (-6, 0, -20)), (13, (-8, 0, -20)), (18, (-14, 0, 2)), (25, (-12, 0, 22)), (28, (-12, 0, 22)), (38, (-8, 0, 3)), (42, None), (43, None)])
        C.chaves("ombL", [(1, None), (11, (0, 2, -4)), (18, (0, 2, -18)), (25, (0, 2, -20)), (36, None), (43, None)])
        C.chaves("ombR", [(1, None), (11, (0, 0, 18)), (18, (0, 0, 14)), (25, (0, 0, -4)), (36, None), (43, None)])
        # os pés ficam: o calcanhar do lado que sobra levanta, e o esquerdo roda na bola do pé para aparar o peso
        C.chaves("incR", [(1, 0), (6, 0), (11, -12), (15, -8), (18, 0), (43, 0)])
        C.chaves("incL", [(1, 0), (17, 0), (23, -16), (28, -16), (36, 0), (43, 0)])
        # az segue contínuo por cima (el passa de 90): a vara tomba no plano da frente, sem rodar na mão
        el = PARADO["el"]
        C.chaves("az", [(1, -85), (10, -83), (12, -86), (14, -116), (17.5, -181.5), (21, -243), (24, -280), (27, -292), (33, -280), (39, -265), (43, -265)])
        C.chaves("el", [(1, None), (2, el + 3), (4.3, 66), (6.5, 96), (9.3, 135), (10.5, 137), (13.5, 139), (17.5, 150), (21, 145), (25, 135), (28, 128), (34, 105), (39, 180 - el), (43, 180 - el)])
        C.chaves("giro", [(1, 0), (26, 0), (37, 180), (43, 180)])
        C.chaves("p600", [(1, None), (2, np.array(PARADO["p600"]) + (-.004, -.030, .034)), (4, (.22, -.34, .67)), (6.5, (.19, -.27, 1.04)), (9.5, (.40, -.16, 1.10)), (11, (.41, -.16, 1.10)), (14, (.33, -.36, 1.05)), (17.5, (.02, -.60, .965)), (21, (-.30, -.48, 1.00)), (24, (-.37, -.31, 1.03)), (27, (-.35, -.31, 1.03)), (30.5, (-.15, -.40, .86)), (34.5, (.08, -.43, .65)), (39, np.array(PARADO["p600"]) + (0, -.03, .02)), (42, None), (43, None)])
        C.chaves("pegaL", [(1, None), (2, None), (9, 200), (12, 200), (17, 130), (26, 130), (34, 780), (39, 1050), (43, None)])
        C.chaves("pegaR", [(1, None), (2, None), (9, 540), (12, 540), (17, 470), (26, 470), (34, 940), (39, 1150), (43, None)])
        a = Canais(T, dict(a=0)).chaves("a", [(1, 0), (5, 9), (9, 1), (11, 0), (25, 0), (32, 8), (37, 2), (40, 0), (43, 0)])["a"]
        C["solta"] = np.c_[a, a * .3]
        self.c.K.reto = 5.0
        gm = {"Left": {0: [(1, 0), (4, 20), (10, 125), (17.5, 145), (24, 170), (27, 172), (37, 0), (43, 0)]}, "Right": {0: [(1, 0), (4, 10), (10, 75), (17.5, 105), (24, 135), (27, 138), (37, 0), (43, 0)]}}
        firme = Canais(T, dict(a=0)).chaves("a", [(1, .10), (15, .10), (17.5, .06), (21, .07), (24, .05), (27, .05), (34, .07), (43, .10)])["a"]
        return self._golpe(C, 6, 5, gm, virado=True, folga_p=firme, folga_ang=7, liso=.03,
                           cede={"sec_capa_D": [(1, (0, 0, 0)), (2, (0, 0, 0)), (5, (-3, 0, -3)), (8, (-2, 0, -2)), (12, (0, 0, 0)), (43, (0, 0, 0))]})

    # ---- sustentar a laje --------------------------------------------------------
    def carry_loop(self):
        """Dobrado para a frente, mãos nas coxas; o peso passa de um pé para o outro por baixo da pedra, que não sai do lugar.
        A roçadoura fica deitada no chão, entre os pés."""
        T, m, K = 91, self.c.m, self.c.K
        C = Canais(T, PARADO)
        z = np.zeros(T)
        lado = -onda_lenta(T)                                                                   # -1 no quadro 1..: pé direito no meio do ciclo
        C["quadril_r"] = np.c_[z + 17, .9 * lado, z]
        C["sp0"] = np.c_[z + 6, -.45 * lado, z]
        C["sp1"] = np.c_[z + 6, -.45 * lado, z]
        C["sp2"] = np.c_[z + 6, z, z]
        C["pesc"] = np.c_[z + 4, z, .8 * lado]
        C["cabeca"] = np.c_[z + 11, z, .8 * lado]
        C["ombL"], C["ombR"] = np.tile((0, 5.8, -9.7), (T, 1)), np.zeros((T, 3))
        for k, s in (("L", 1), ("R", -1)):
            C["pe" + k] = np.tile((s * .230, -.0146), (T, 1))
            C["gir" + k] = np.full((T, 1), s * 5.0)
            C["joe" + k] = np.full((T, 1), s * 4.0)
        C["painel"] = np.c_[1 + onda(T, (1, 1.0, .2)), 1 + onda(T, (1, 1.0, .7))]
        C["az"], C["el"], C["giro"] = np.zeros((T, 1)), np.full((T, 1), .28), np.zeros((T, 1))
        C["p600"] = np.tile((0, .24, .0), (T, 1))
        C["quadril"] = np.tile(BACIA_CARGA, (T, 1)) + np.c_[-.012 * lado, z, z]
        # o apoio (ponto da capa debaixo da pedra) fica parado no mundo: a bacia compensa o que o tronco inclina
        ap = np.array(APOIO_NA_CAPA)
        for _ in range(8):
            M, Ma = self.c.corpo(C)
            x = apl(M["sec_capa"], ap)[:, 0]
            dy = x - x.mean(0) * (0, 1, 1)                                                      # de lado, quem compensa é a cintura
            C["sp0"][:, 1] -= np.degrees(dy[:, 0] / .42) * .5
            C["sp1"][:, 1] -= np.degrees(dy[:, 0] / .42) * .5
            C["quadril"] = C["quadril"] - dy * (0, 1, 1)
        rel = {}
        for l in LADOS:
            rel[l] = self._mao_na_coxa(l, M, C)
        mc = M["sec_capa"]
        br = self._brisa(T, .5)
        mo = {"T": A.mola(mc, m.cab["sec_capa_T"], (0, .08, -.2), 85, 6.5, 0, ((-1, 34), (-7, 7)), True, br[0]),
              "L": A.mola(mc, m.cab["sec_linho"], (0, -.05, -.265), 48, 4.0, .85, ((-60, -2), (-12, 12)), True, br[1])}
        self.c.pendurar(M, mo)
        for k in M:
            M[k][-1] = M[k][0]
        return M, rel

    @staticmethod
    def death_elite():
        """Só para a malha `elite`: a `death` aprovada com a capa tombada para um lado e a lâmina larga deitada."""
        e = QuedaDoElite()
        e.arma()
        e.capa()
        e.relatorio()
        return e.M, None

    def _mao_na_coxa(self, l, M, C, onde=.36, abre=-25, por_fora=88):
        """Palma aberta por cima da coxa: o centro dela fica no eixo do fêmur e os dedos descem para o joelho, por fora."""
        m, K, s = self.c.m, self.c.K, LADOS[l]
        a, b = m.cab[P + l + "UpLeg"], m.cab[P + l + "Leg"]
        H, J = apl(M[P + l + "UpLeg"], a)[:, 0], apl(M[P + l + "UpLeg"], b)[:, 0]
        d = nrm(J - H)
        V = m.pts(l + "UpLeg")                                                                  # o osso passa por fora da linha das juntas: vale o centro da haste
        k = (V - a) @ (b - a) / ((b - a) @ (b - a))
        anel = V[np.abs(k - onde) < .10] - a - k[np.abs(k - onde) < .10, None] * (b - a)
        centro = (anel.max(0) + anel.min(0)) / 2
        raio = np.linalg.norm(anel - centro, axis=1).mean()
        fr = np.array([0, -1, 0.]) - d * (d @ np.array([0, -1, 0.]))[:, None]
        fr = nrm(fr)                                                                            # frente da coxa: de lá vem a palma
        fr = (eixo_ang(d, np.full(len(d), -s * float(por_fora))) @ fr[..., None])[..., 0]                    # um pouco por fora
        alvo = H + (J - H) * onde + (M[P + l + "UpLeg"][:, :3, :3] @ centro) + fr * (raio - .015 + MAO_ALTA[l])
        lat = np.cross(d, fr) * s
        f = nrm(d * np.cos(rad(abre)) + lat * np.sin(rad(abre)))
        t = np.cross(-fr, f) * s                                                                # polegar
        Ra = np.stack([np.cross(-f, t), -f, t], -1)
        D = dict(l=l, S=apl(M[P + l + "Shoulder"], m.cab[P + l + "Arm"])[:, 0], peito=M["sec_capa"][:, :3, :3], Mc=M["sec_capa"], alvo=alvo, Ra=Ra)
        nuc = dict(solto=np.array([1e3, 1e3, 1e3]), capa=K.nuvem_capa())
        g = np.array([(0, 0, c) for c in range(-90, 91, 5)], float)
        c0 = np.array([K.custo_braco(D, np.tile(x, (len(d), 1)), np.zeros(3), nuc)[0].sum() for x in g])
        p = np.tile(g[c0.argmin()], (len(d), 1))
        r = K.por_braco(l, M, D, p)
        v = np.tile(np.r_[np.array([4, 3, 0, 8, 9, 4, 18, 24, 16, 22, 28, 20]), self.c.D.valores(l, np.zeros(1))[0, 12:] * .35], (len(d), 1)).astype(float)
        self.c.D.por(l, M, v)
        self.c.painel(l, M, r["Up"], C["painel"][:, 0 if s > 0 else 1])
        return {k: r[k] for k in ("torce", "dobra", "lat", "fr", "cot", "sobra", "falta")} | {"joelho": K.joelho[l], "perna": K.alcance[l], "custo": c0.min(), "p": p[0]}


# ==========================================================================
# 3. A queda do elite: os ossos são os da `death` aprovada, quadro a quadro; só a capa, o linho e a ferramenta caem de outro jeito
# ==========================================================================
class QuedaDoElite:
    """A asa e a camada de baixo obedecem aos mesmos ossos, com 27 graus entre as duas beiras. Deitar a capa por igual deixa a asa
    no ar; por isso ela tomba para a esquerda dele: essa ponta bate no chão, a outra vem depois e dobra por cima do monte.
    A palha de baixo, coberta pela asa, cede onde encosta (como na `comum`); a asa não entra em nada.

    q (T, 13) = gola (3, m), giro (3), painel E (lado, frente), painel D (lado, frente), costas, linho (2), em graus."""
    SOLTA, FIM = 23, 66                                      # a capa sai das costelas; tudo parado bem antes do 73
    ESC = np.array([.03, .03, .02, 5, 5, 4, 9, 6, 9, 6, 7])  # quanto cada número cede ao contato

    # repouso: beira esquerda no chão, atrás da perna caída; a direita dobrada, encostada no monte. Achada por busca com a régua de `encosta`
    REPOUSO = np.array([0.1217, 0.0186, 0.3645, -12.1, 20.5, 5.7, -11.1, -3.0, -63.7, -5.7, 22.8])

    def __init__(self):
        import capa_variantes as CV
        import variantes as VR
        self.m = {v: VR.Modelo(v, "elite") for v in GLB}
        self.M = poses_do_glb(GLB["cheia"], "death")
        self.T = len(self.M["sec_arma"])
        m = self.m["cheia"]
        self.K = K = A.CapaSolta(m)
        pc = CV.capa("elite", "cheia")
        kd = cKDTree(np.concatenate([np.array(p[1]) / 1000 for p in pc]))
        cam = np.concatenate([[c for c, _, _, _ in p[5]] for p in pc])
        F = m.F[np.concatenate([m.peca["capa"], m.peca["pontas"]])]
        d, i = kd.query(m.V[F[:, 0]])
        c = np.where(d < 2e-4, cam[i], "gola")
        self.camada = np.repeat(c, 10)[::3]                   # a mesma amostra de CapaSolta
        self.peso = np.select([self.camada == "asa", self.camada == "cima", self.camada == "gola"], [9.0, .6, 3.0], .06)
        self.peso[(self.camada == "baixo") & (K.V[:, 1] > .16)] = .15

    # --- ferramenta -------------------------------------------------------------
    def arma(self):
        """A mesma queda; do 17 em diante o cabo rola um pouco e a lâmina, mais larga, deita em vez de entrar no chão."""
        from scipy.optimize import minimize
        m = self.m["cheia"]
        L = np.concatenate([apl(np.linalg.inv(x.rest["sec_arma"])[None], x.V[np.unique(x.F[x.peca["sec_arma"]])])[0] for x in self.m.values()])
        X = self.M["sec_arma"] @ m.rest["sec_arma"]
        cm = np.array([0, -.005, .05])

        def gira(R, rola, inclina):
            e = nrm(R[:, 2] * (1, 1, 0))
            return eixo_ang(e, rola) @ eixo_ang(np.array([e[1], -e[0], 0]), inclina) @ R
        fundo = lambda R: (L @ R.T)[:, 2].min()  # noqa: E731
        R0 = X[-1, :3, :3]
        alt = lambda p: ((gira(R0, *p) @ cm)[2] - fundo(gira(R0, *p))) * 1000 + .002 * p[0] ** 2  # noqa: E731
        fim = min((minimize(alt, (a, 0), method="Nelder-Mead") for a in (-10, 0, 10, 20)), key=lambda r: r.fun).x
        q = np.arange(1, self.T + 1)
        w = suave(16, 28, q)
        # balança uma vez em volta do repouso
        rola = fim[0] * w + 5 * np.exp(-np.maximum(q - 26, 0) / 5) * np.sin(np.maximum(q - 26, 0) * .75) * (q > 26) * suave(60, 48, q)
        Y = X.copy()
        cX = apl(X, cm)[:, 0]
        for t in range(self.T):
            Y[t, :3, :3] = gira(X[t, :3, :3], rola[t], fim[1] * w[t])
            Y[t, :3, 3] = cX[t] - Y[t, :3, :3] @ cm
        z = np.array([fundo(Y[t, :3, :3]) + Y[t, 2, 3] for t in range(self.T)])
        antes = np.array([fundo(X[t, :3, :3]) + X[t, 2, 3] for t in range(self.T)])
        falta = np.maximum(-z, 0) * (q > 8)
        sobe = np.maximum(falta, gauss(falta[:, None], .8)[:, 0]) - np.maximum(z, 0) * suave(24, 34, q)
        Y[:, 2, 3] += sobe
        print(f"   ferramenta: rola {fim[0]:.1f}, inclina {fim[1]:.1f}; no chão antes {antes.min() * 1000:.1f}, agora {(z + sobe).min() * 1000:.1f} mm; parada a {(z + sobe)[-1] * 1000:.1f}")
        self.M["sec_arma"] = np.concatenate([self.M["sec_arma"][:8], (Y @ np.linalg.inv(m.rest["sec_arma"]))[8:]])

    # --- capa --------------------------------------------------------------------
    def aprovada(self):
        """Os 13 números da `death` aprovada, lidos das matrizes."""
        from mathutils import Matrix
        from scipy.optimize import least_squares
        M, c, q = self.M, self.m["cheia"].cab, np.zeros((self.T, 13))
        q[:, :3] = apl(M["sec_capa"], c["sec_capa"])[:, 0]
        q[:, 3:6] = np.unwrap([np.array(Matrix(R[:3, :3].tolist()).to_euler("XYZ")) for R in M["sec_capa"]], axis=0) * 180 / np.pi
        rel = {n: np.linalg.inv(M["sec_capa"]) @ M[n] for n in self.K.os}
        painel = lambda a, s: eixo_ang((-1, 0, 0), np.array([a[1]]))[0] @ eixo_ang((0, -1, 0), np.array([s * a[0]]))[0]  # noqa: E731
        lin = lambda a: eixo_ang((0, 1, 0), np.array([a[1]]))[0] @ eixo_ang((1, 0, 0), np.array([a[0]]))[0]  # noqa: E731
        for i, n, f in ((6, "sec_capa_E", lambda a: painel(a, 1)), (8, "sec_capa_D", lambda a: painel(a, -1)), (11, "sec_linho", lin)):
            x = np.zeros(2)
            for t in range(self.T):
                x = least_squares(lambda a: (f(a) - rel[n][t, :3, :3]).ravel(), x, diff_step=1e-4, x_scale=10).x
                q[t, i:i + 2] = x
        q[:, 10] = np.degrees(np.arctan2(rel["sec_capa_T"][:, 2, 1], rel["sec_capa_T"][:, 1, 1]))
        return q

    def tombo(self, a):
        """A queda desenhada. a = os números da aprovada."""
        T = self.T
        k = lambda *p: Canais(T, dict(a=0.0)).chaves("a", [*p, (T, p[-1][1])])["a"][:, 0]  # noqa: E731
        t, r = self.SOLTA - 1, self.REPOUSO
        q = np.stack([
            k((1, a[t, 0]), (31.5, .010), (37, .132), (43, .136), (50, r[0])),
            k((1, a[t, 1]), (31, -.080), (37, .020), (44, r[1])),
            k((1, a[t, 2]), (23, a[t, 2]), (30, .468), (38, .378), (41.5, .392), (47.5, r[2] - .004), (52, r[2] + .004), (57, r[2])),
            k((1, 0), (28, 0), (37, -16), (43, -11), (49, -13.5), (55, r[3])),
            k((1, 0), (27, 0), (34, 15), (38, 27), (42.5, 18.5), (47.5, 23.5), (53, 19.5), (59, r[4])),
            k((1, 4), (30, 4), (40, 8), (50, r[5])),
            k((1, 24), (30, 25), (35, 10), (38.5, -12), (42.5, -3), (47, r[6]), (53, r[6])),
            k((1, 4), (30, 3), (36, -7), (44, -4), (50, r[7])),
            k((1, 24), (30, 27), (37, 33), (42, 14), (47.5, r[8] - 1), (52, r[8] + 16), (57, r[8] - 2), (62, r[8])),
            k((1, 4), (30, 5), (40, 0), (47, r[9]), (56, r[9])),
            k((1, 22), (30, 26), (36, 33), (42, 15), (47, r[10] + 4), (53, r[10] - 2), (58, r[10])),
        ], 1)
        w = suave(self.SOLTA + 1, 33, np.arange(1, T + 1))[:, None]
        return a[:, :11] * (1 - w) + q * w

    def topo(self, t):
        """Mapa de alturas do monte nas duas malhas."""
        corpo = t < self.SOLTA + 8                             # no começo os braços ainda saem de baixo da capa
        fora = lambda o: o in ("capa", "linho", "pontas", "sec_arma", "Head", "Neck") or "sec_" in o or (corpo and ("Arm" in o or "Hand" in o))  # noqa: E731
        return np.maximum(*[A.mapa_topo(m, self.M, t, [o for o in m.peca if not fora(o)]) for m in self.m.values()])

    def encosta(self, x0, topo, folga=.003):
        """Menor desvio que tira a asa e a gola de dentro do chão e dos ossos, com a palha de baixo cedendo."""
        x, cauda = x0.copy(), np.array([-58, 3.0])
        res = lambda u: self.K.viola(np.r_[x0 + u * self.ESC, cauda], topo, False, folga) * self.peso * 1000  # noqa: E731
        u = np.zeros(11)
        for _ in range(9):
            r = res(u)
            on = r > 0
            if not on.any():
                break
            J = np.stack([(res(u + .05 * e)[on] - r[on]) / .05 for e in np.eye(11)], 1)
            g = .5 / max(len(r), 1)
            du = np.linalg.solve(J.T @ J * g + np.eye(11) * 1.05, -(J.T @ r[on] * g + u))
            u = u + np.clip(du, -.5, .5)
        return x0 + u * self.ESC

    def capa(self):
        T, i0 = self.T, self.SOLTA - 1
        a = self.aprovada()
        q = self.tombo(a)
        topos = [self.topo(t) if t > i0 else None for t in range(T)]
        d = np.zeros_like(q)
        for t in range(i0 + 1, T):
            d[t] = self.encosta(q[t], topos[t]) - q[t]
        d = gauss(d, 1.3) * suave(i0, i0 + 5, np.arange(T))[:, None]
        q = q + d
        w = suave(self.FIM - 14, self.FIM, np.arange(1, T + 1))[:, None]    # assenta e para de vez
        q = q * (1 - w) + self.encosta(q[-1], topos[-1]) * w
        q = np.c_[q, a[:, 11:]]
        self.beira_no_chao(q)
        self.linho(q)
        self.q, self.topos = q, topos
        X = self.K.matrizes(q)
        w = suave(i0 - 3, i0 + 1, np.arange(T))                   # até o 20, as matrizes aprovadas, sem tocar
        for n in self.K.os:
            Y = X[n]
            piv = apl(self.M[n], self.m["cheia"].cab[n])[:, 0] * (1 - w[:, None]) + apl(Y, self.m["cheia"].cab[n])[:, 0] * w[:, None]
            R = A.slerp(self.M[n][:, :3, :3], Y[:, :3, :3], w)
            self.M[n] = afim(R, piv - np.einsum("tij,j->ti", R, self.m["cheia"].cab[n]))

    def beira_no_chao(self, q, bate=38):
        """Do baque em diante o painel E gira o que faltar para a beira da asa encostar no chão (2 mm) e ficar."""
        K, k = self.K, (self.camada == "asa") & (self.K.V[:, 0] > .33)
        w = np.maximum(suave(bate - 4, bate, np.arange(1, self.T + 1)) * suave(bate + 5, bate, np.arange(1, self.T + 1)), suave(bate + 5, bate + 11, np.arange(1, self.T + 1)))
        d = np.zeros(self.T)
        for t in np.nonzero(w > 0)[0]:
            lat = q[t, 6] + np.arange(-26, 14.1, 1.0)
            z = [K.pontos(np.r_[q[t, :6], x, q[t, 7:]])[k, 2].min() for x in lat]
            d[t] = np.interp(.002, z, lat) - q[t, 6]
        q[:, 6] += gauss((d * w)[:, None], .8)[:, 0]
        q[self.FIM - 1:, 6] = q[-1, 6]

    def linho(self, q):
        """As pontas pousam no que houver embaixo: chão, ossos ou o cabo caído."""
        m = self.m["cheia"]
        P0 = np.concatenate([m.V[np.unique(m.F[f])] for f in ([m.peca["pontas"]])])
        e = m.rest["sec_arma"]
        ld = np.zeros((self.T, 2))
        for t in range(self.SOLTA, self.T):
            topo = self.topo(t).copy()
            cabo = apl(self.M["sec_arma"][t:t + 1] @ e, np.c_[np.zeros(200), np.zeros(200), np.linspace(-1.16, .2, 200)])[0]
            i = np.clip(((cabo[:, :2] + 1) / A.CEL).astype(int), 1, topo.shape[0] - 2)
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    np.maximum.at(topo, (i[:, 0] + dx, i[:, 1] + dy), cabo[:, 2] + .018)
            melhor = None
            lat0 = 3 - 1.35 * q[t, 4]                              # pende para o lado que desceu e deixa o crânio à vista
            for fr in np.arange(-86, -9, 3.0):
                for la in (lat0 - 14, lat0 - 7, lat0, lat0 + 7):
                    qq = np.r_[q[t, :11], fr, la][None]
                    G = self.K.matrizes(qq)["sec_linho"][0]
                    p = P0 @ G[:3, :3].T + G[:3, 3]
                    j = np.clip(((p[:, :2] + 1) / A.CEL).astype(int), 0, topo.shape[0] - 1)
                    v = np.maximum(topo[j[:, 0], j[:, 1]] + .004 - p[:, 2], 0)
                    n = (v.max() * 1000) ** 2 * .5 + p[:, 2].mean() * 1000 * .25 + .02 * (la - lat0) ** 2
                    if melhor is None or n < melhor[0]:
                        melhor = (n, fr, la)
            ld[t] = melhor[1:]
        ld[:self.SOLTA] = q[:self.SOLTA, 11:]
        w = suave(self.SOLTA - 1, self.SOLTA + 9, np.arange(self.T))[:, None]
        ld = gauss(ld, 2.2)
        s = suave(self.FIM - 14, self.FIM, np.arange(1, self.T + 1))[:, None]
        ld = ld * (1 - s) + ld[-1] * s
        q[:, 11:] = q[:, 11:] * (1 - w) + ld * w

    def relatorio(self):
        K, q = self.K, self.q
        lados = {l: (self.camada == "asa") & (K.V[:, 0] * s > .36) for l, s in (("E", 1), ("D", -1))}
        print("   quadro | gola z | giro | painéis E D costas | beira da asa: E D (mm) | entra: asa cima baixo gola")
        for t in range(self.SOLTA - 1, self.T):
            p = K.pontos(q[t]) * 1000
            v = K.viola(q[t], self.topos[t], False, 0) * 1000 if self.topos[t] is not None else np.zeros(len(p))
            print(f"   {t + 1:3d} | {q[t, 2] * 1000:4.0f} | {q[t, 4]:5.1f} | {q[t, 6]:4.0f} {q[t, 8]:4.0f} {q[t, 10]:4.0f} | " + " ".join(f"{p[k, 2].min():4.0f}" for k in lados.values())
                  + " | " + " ".join(f"{v[self.camada == c].max():4.0f}" for c in ("asa", "cima", "baixo", "gola")))


# ==========================================================================
# 4. Exportar: o esqueleto do .glb aprovado (mesmos nós, mesma pele) e as ações novas, sem malha
# ==========================================================================
class Balde:
    """Acessores de um .glb novo, sem repetir listas iguais."""

    def __init__(self, j, blob=b""):
        self.j, self.blob, self.feito = j, bytearray(blob), {}

    def por(self, x, tipo, limites=False):
        x = np.asarray(x, "<f4")
        ch = (x.tobytes(), tipo)
        if ch not in self.feito:
            self.blob += b"\0" * (-len(self.blob) % 4)
            self.j.setdefault("bufferViews", []).append({"buffer": 0, "byteOffset": len(self.blob), "byteLength": x.nbytes})
            self.blob += ch[0]
            a = {"bufferView": len(self.j["bufferViews"]) - 1, "componentType": 5126, "count": len(x), "type": tipo}
            if limites:
                a |= {"min": [float(x.min())], "max": [float(x.max())]}
            self.j.setdefault("accessors", []).append(a)
            self.feito[ch] = len(self.j["accessors"]) - 1
        return self.feito[ch]

    def acao(self, nome, canais):
        """canais = [(osso, 'rotation' | 'translation', tempos, valores)], ligados aos nós pelo nome."""
        aqui = {n.get("name"): i for i, n in enumerate(self.j["nodes"])}
        ch, sm = [], []
        for osso, via, t, v in canais:
            sm.append({"input": self.por(t, "SCALAR", True), "output": self.por(v, "VEC4" if via == "rotation" else "VEC3"), "interpolation": "LINEAR"})
            ch.append({"sampler": len(sm) - 1, "target": {"node": aqui[osso], "path": via}})
        self.j["animations"] = [a for a in self.j.get("animations", []) if a["name"] != nome] + [{"name": nome, "channels": ch, "samplers": sm}]


def canais_da_acao(m, M):
    """M (mundo do Blender) -> rotação e translação locais de cada nó, como o glTF grava."""
    B2G = np.linalg.inv(G2B)
    G = {o: B2G @ M[o] @ m.rest[o] for o in m.ossos}
    T = len(G["sec_arma"])
    out = []
    for o in m.ossos:
        L = G[o] if not m.pai[o] else np.linalg.inv(G[m.pai[o]]) @ G[o]
        q = quat(L[:, :3, :3])[:, [1, 2, 3, 0]]
        for via, v, tol in (("translation", L[:, :3, 3], 2e-6), ("rotation", q, 1e-6)):
            if np.abs(v - v[:1]).max() < tol:
                out.append((o, via, np.array([0, (T - 1) / FPS]), v[[0, 0]]))
            else:
                out.append((o, via, np.arange(T) / FPS, v))
    return out


def exportar(trab, saida=SAIDA):
    o, ob = ler_glb(GLB["cheia"])
    fora = {i for i, n in enumerate(o["nodes"]) if "mesh" in n}
    novo = {i: k for k, i in enumerate(i for i in range(len(o["nodes"])) if i not in fora)}
    nos = [dict(n) for i, n in enumerate(o["nodes"]) if i not in fora]
    for n in nos:
        if "children" in n:
            n["children"] = [novo[c] for c in n["children"] if c in novo]
    j = {"asset": {"version": "2.0", "generator": "acoes_novas.py"}, "scene": 0, "nodes": nos, "scenes": [{"name": "acoes", "nodes": [novo[n] for n in o["scenes"][0]["nodes"] if n in novo]}]}
    b = Balde(j)
    pele = dict(o["skins"][0])
    ibm = vetor(o, ob, pele["inverseBindMatrices"])
    pele["joints"] = [novo[n] for n in pele["joints"]]
    if "skeleton" in pele:
        pele["skeleton"] = novo[pele["skeleton"]]
    pele["inverseBindMatrices"] = b.por(ibm, "MAT4")
    j["skins"] = [pele]
    m = Modelo()
    for n in NOVAS:
        if (pathlib.Path(trab) / f"{n}.npz").exists():
            b.acao(n, canais_da_acao(m, A.ler(trab, n)))
    gravar_glb(saida, j, b.blob)
    print(f"  {pathlib.Path(saida).name}: {pathlib.Path(saida).stat().st_size / 1024:.0f} KB, ações {[a['name'] for a in j['animations']]}")


def anexar(base_, saida, acoes=SAIDA):
    """`base_` com o mesmo esqueleto + as ações de `acoes` -> `saida`. Malha, textura e as outras ações passam intactas."""
    j, blob = ler_glb(base_)
    o, ob = ler_glb(acoes)
    b = Balde(j, blob)
    for a in o["animations"]:
        b.acao(a["name"], [(o["nodes"][c["target"]["node"]]["name"], c["target"]["path"], vetor(o, ob, a["samplers"][c["sampler"]]["input"])[:, 0],
                            vetor(o, ob, a["samplers"][c["sampler"]]["output"])) for c in a["channels"]])
    gravar_glb(saida, j, b.blob)
    print(f"  {pathlib.Path(saida).name}: ações {[a['name'] for a in j['animations']]}")


# ==========================================================================
# 5. Medidas
# ==========================================================================
def pontos_da_lamina(m, M):
    """Trajeto (T, 3) em mm: meio do ferro no fio, ponta do bico, extremo da lâmina e a ponta de baixo do cabo."""
    k = np.unique(m.F[m.peca["sec_arma"]])
    x = apl(np.linalg.inv(m.rest["sec_arma"])[None], m.V[k])[0]
    s, u = x[:, 2] * 1000 + PR.ORIGEM_S, -x[:, 1] * 1000
    meio = 1300 + (s.max() - 1300) * .59                                              # s 1500 na comum
    fio = np.abs(s - meio) < 45
    alvo = {"fio": x[fio][u[fio].argmax()], "bico": x[u.argmax()], "topo": x[s.argmax()], "pe_do_cabo": np.array(PR.ponto(0, 0)), "encaixe": np.array(PR.ponto(1245, 0))}
    Ma = M["sec_arma"] @ m.rest["sec_arma"]
    return {n: apl(Ma, p)[:, 0] * 1000 for n, p in alvo.items()}


PEDRA = dict(borda_y=-.170, meia_largura=.70, fundo_y=.60)


def apoio_da_pedra(m, M, borda=PEDRA["borda_y"]):
    """Ponto mais alto (T, 3) de tudo que fica debaixo da pedra (y >= borda), quadro a quadro, em m."""
    k = np.setdiff1d(np.arange(len(m.V)), np.unique(m.F[m.peca["sec_arma"]]))
    out = []
    for t in range(len(M["sec_arma"])):
        V = m.pele(M, t)[k]
        V = V[(V[:, 1] >= borda) & (V[:, 1] < PEDRA["fundo_y"])]
        out.append(V[V[:, 2].argmax()])
    return np.array(out)


def tabela(trab, nome, lamina="comum", de=1, ate=99):
    m = Modelo(None, "cheia", lamina)
    M = A.ler(trab, nome)
    p = pontos_da_lamina(m, M)
    fio = p["fio"]
    v = np.r_[0, np.linalg.norm(np.diff(fio, axis=0), axis=1)] * FPS / 1000
    H = apl(M[P + "Hips"], m.cab[P + "Hips"])[:, 0] * 1000
    mao = {l: apl(M[P + l + "Hand"], np.array(A.PO.PALMA[l]))[:, 0] * 1000 for l in LADOS}
    print(f"{nome} ({lamina}): quadro | fio x y z | topo | bico | pé do cabo | m/s | palma D | palma E | bacia")
    for t in range(de - 1, min(len(fio), ate)):
        print(f"{t + 1:3d} | " + " | ".join("%5.0f %5.0f %5.0f" % tuple(x) for x in (fio[t], p["topo"][t], p["bico"][t], p["pe_do_cabo"][t])) + f" | {v[t]:4.1f} | " + " | ".join("%5.0f %5.0f %5.0f" % tuple(x) for x in (mao["Right"][t], mao["Left"][t], H[t])))


def medir_uma(trab, versao, nome, lamina="comum"):
    """A régua de `animacao.py`, na malha pedida."""
    antes = A.Modelo
    A.Modelo = lambda t, v: Modelo(t, v, lamina)
    try:
        r = A.medir_uma(trab, versao, nome)
    finally:
        A.Modelo = antes
    return r | {"lamina": lamina}


COLUNAS = ["umeros x capa", "antebracos x capa", "maos x capa", "Spine2 x capa", "pontas_livres x capa", "Head x capa", "Head x linho", "pontas_livres x arma", "arma x capa", "arma x femures", "arma x canelas", "arma x Hips", "arma x Spine2",
           "arma x antebracos", "arma x Head", "arma x linho", "antebracos x Hips", "antebracos x femures", "antebracos x Spine2", "maos x Hips", "maos x femures", "Hips x capa", "chao_ossos", "chao_arma", "chao_capa"]


def medir(trab, nomes=None, casos=(("cheia", "comum"), ("leve", "comum"), ("cheia", "elite"), ("leve", "elite"))):
    for n in nomes or NOVAS:
        for v, lam in casos:
            t = medir_uma(trab, v, n, lam)
            (pathlib.Path(trab) / f"medida_{n}_{v}_{lam}.json").write_text(json.dumps(t, default=float, ensure_ascii=False))
            print(f"== {n} ({v}, lâmina {lam}) {t['quadros']} q; patina {t.get('patina')}; mão-cabo {t['mao']}; vão {t['vao']}\n   emenda {json.dumps({k: [round(float(y), 3) for y in x] for k, x in t['emenda'].items()})}")
            print("   " + "; ".join(f"{c} {t['min'][c][0]}@{t['min'][c][1]}" + (f" ({t['min'][c][2]} q dentro)" if t["min"][c][2] and "chao" not in c else "") for c in COLUNAS if c in t["min"] and t["min"][c][0] < 900), flush=True)


# ==========================================================================
# 6. Comandos
# ==========================================================================
def resolver(trab, nomes=None):
    a = Acoes(trab)
    for n in nomes or NOVAS:
        print(f"[{n}]")
        M, rel = getattr(a, NOVAS[n])()
        np.savez(a.trab / f"{n}.npz", **M)
        if rel is None:
            continue
        for l in LADOS:
            r = rel[l]
            faixa = lambda k: f"{r[k].min():.0f}..{r[k].max():.0f}@{int(np.abs(r[k]).argmax()) + 1}"  # noqa: E731
            print(f"   {l:5s} " + "  ".join(f"{d} {faixa(k)}" for d, k in (("torção", "torce"), ("dobra", "dobra"), ("lado", "lat"), ("frente", "fr"), ("cotovelo", "cot"), ("sobra", "sobra"), ("joelho", "joelho"))) + f"  perna {r['perna'].max():.3f}")
            if n != "carry-loop":
                print("         cotovelo por quadro:", r["cot"].round().astype(int).tolist())


def principal(a):
    if not a:
        raise SystemExit(__doc__)
    cmd, a = a[0], a[1:]
    if cmd == "resolver":
        return resolver(a[0], a[1:])
    if cmd == "medir":
        return medir(a[0], a[1:])
    if cmd == "tabela":
        return tabela(a[0], a[1], *a[2:3])
    if cmd == "exportar":
        return exportar(*a)
    if cmd == "anexar":
        return anexar(*a)
    raise SystemExit(__doc__)


if __name__ == "__main__":
    principal(sys.argv[1:])
