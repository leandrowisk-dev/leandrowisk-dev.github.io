"""A luta da Bruxa do Fogo pessoa a pessoa, para saber quanto a conta de livre_fogo.py erra. Só o grau 1, sem escolhas nem peças. Quem cai dá lugar a outro.
As pessoas estão onde horda_no_papel.py as põe, e a cada 2 s um terço muda de lugar. Não vê o caminho que fazem, nem quem tapa quem. Continua a ser papel, e não jogo."""
import math, random, statistics as st
from multiprocessing import Pool
import livre_fogo as L, horda_no_papel as H
DT = .05; AN = [k * math.pi / 12 for k in range(24)]; G0 = 15.0
def luta(b, n, semente, dura=75):
    L.liga(); c = L.conta(b, str(n)); bg, bh, bh0, bl = c["mult"]; r = random.Random(semente); V = L.VIVOS[n]; so = n == 1; por = L.Q["por_s_vezes"] * G0 * bh0; W = L.ARMAS[b["arma"]]; gp = W["golpe"]
    def gente():
        if so: return (3.0, 0.0)
        p = H.gente(n, r); return r.choice(p)
    pos = [gente() for _ in range(V)] if so else (H.gente(n, r) + [gente() for _ in range(V)])[:V]; vida = [c["vida"]] * V; q = [0] * V; ate = [0.0] * V
    lumes, nuvens, fechados = [], [], []; dano = {}; ardeu = juntas = quedas = 0; prox_fatuo = 0; fuligem = [0.0] * V; t = 0; espera = {h: r.uniform(0, 1 / x) for h, x in c["ritmo"].items() if x}; ocupado = 0; fuma = 0; tick = 0; cai = 0
    P = {h: L.campos(h, b["g"][h], []) for h in b["g"]}; fe = P["fechados"]; bate = c["tg"] * gp["ciclo_s"]
    def tira(i, v, de):
        nonlocal quedas, fuma
        if q[i] >= L.Q["junta_ate"]: v *= 1 + L.Q["nas_cinco_leva_mais_pct"] / 100 / c["pool"]
        dano[de] = dano.get(de, 0) + v; vida[i] -= v
        if vida[i] <= 0 and not so:
            quedas += 1
            if q[i] and t >= fuma: nuvens.append((pos[i], L.FU["fumo_pequeno_raio_m"], t + fe["dura_s"])); fuma = t + fe["nasce_a_cada_s"]; len(fechados) < fe["limite"] and fechados.append([pos[i], t + fe["dura_s"], t + 1.0])
            if q[i] or True: pos[i] = gente(); vida[i] = c["vida"]; q[i] = 0; ate[i] = 0; fuligem[i] = 0
    def acende(i, k):
        if not q[i] and sum(x > 0 for x in q) >= L.Q["lumes"]:
            j = min((j for j in range(V) if q[j]), key=lambda j: q[j])
            if q[j] > k: return
            q[j] = 0
        q[i] = min(L.Q["junta_ate"], q[i] + k); ate[i] = t + L.Q["dura_s"]
    def fere(alvos, v, k, de, fogo=True, area=False):
        nonlocal prox_fatuo
        alvos = list(alvos)
        for j, i in enumerate(alvos):
            z = v * (1 if not area or j < 4 else L.AREA["resto_vezes"])
            if fogo and fuligem[i] > 0 and t >= prox_fatuo and z:
                prox_fatuo = t + 1 / L.FU["fogo_fatuo_por_s"]; fuligem[i] = -1; w = H.roda(pos, pos[i], 2.5)
                for m, a in enumerate(w): tira(a, G0 * L.FU["fogo_fatuo_vezes"] * bh * (1 if m < 5 else .1), "fatuo")
            if z: tira(i, z, de)
            if k: acende(i, k)
    melhor = lambda f: max((f(a + r.uniform(-.1, .1)) for a in AN), key=len)
    def bola(longe, raio): o = max([p for p in pos if math.hypot(*p) <= longe] or pos, key=lambda o: len(H.roda(pos, o, raio))); return o, sorted(H.roda(pos, o, raio), key=lambda i: math.dist(pos[i], o))
    while t < dura:
        t += DT; tick += 1
        for i in range(V):
            if q[i] and t > ate[i]: q[i] = 0
        if tick % 5 == 0:
            for i in range(V):
                if q[i]: tira(i, q[i] * por * .25, "queima")
        if not so and tick % 40 == 0:      # a cada 2 s, um terço muda de lugar: chega-se, dá a volta, recua
            novo = H.gente(n, r)
            for i in r.sample(range(V), V // 3): pos[i] = r.choice(novo)
        ardeu += sum(x > 0 for x in q); juntas += sum(q)
        nuvens = [x for x in nuvens if x[2] > t]; lumes = [x for x in lumes if x[2] > t][-L.L_["ao_todo"]:]; fechados = [x for x in fechados if x[1] > t]
        if tick % 20 == 0:
            dentro = {i for o, rr, _ in nuvens for i in H.roda(pos, o, rr)}
            for i in range(V): fuligem[i] = 1 if i in dentro else 0
            for i in dentro: tira(i, L.FU["fuligem_por_s_vezes"] * G0 * bh0, "fatuo")
            for o, rr, _, v, de in lumes: fere([i for i in H.roda(pos, o, rr) if r.random() < .75], v * bh, 1, de, area=True)
        for x in fechados:
            if t >= x[2]:
                w = [i for i in H.roda(pos, x[0], 2.0)]
                if w and r.random() < .75: tira(r.choice(w), fe["golpe_dano"] * bl, "lac")
                x[2] = t + 1.5
        if t < ocupado: continue
        for h in list(espera):
            if t >= espera[h]:
                x = P[h]; espera[h] = t + 1 / c["ritmo"][h]; ocupado = t + x["gesto_s"]
                if h == "def_lingua": fere(melhor(lambda a: H.cone(pos, a, x["longe_m"], x["graus_abre"]))[:x["alvos"]], G0 * x["dano_vezes"] * bh, x["brasas"], h)
                elif h == "def_punhado": o, w = bola(7, x["raio_m"]); fere(w, G0 * x["dano_vezes"] * bh, 1, h, area=True); lumes.append((o, x["raio_m"], t + x["lume_s"], x["lume_vezes"] * G0, h))
                elif h == "def_fole": fere(melhor(lambda a: H.cone(pos, a, 6, 60)), x["dano"] * bh, x["brasas"], h, area=True)
                elif h == "def_nuvem":
                    o, w = bola(7, x["raio_m"]); nuvens.append((o, x["raio_m"], t + x["dura_s"]))
                    for _ in range(x["saem"]): p = pos[r.choice(w)] if w else o; fechados.append([p, t + x["dura_s"], t + 1])
                elif h == "def_pegar_fogo":
                    g = [y for y in nuvens if y[1] > 2.5]
                    if g: fere(H.roda(pos, g[0][0], g[0][1]), x["dano"] * bh, x["brasas"], h, area=True); nuvens.remove(g[0])
                    else: fere(H.roda(pos, (0, 0) if not so else pos[0], 3), x["dano"] * x["sem_nuvem_vezes"] * bh, x["brasas"], h, area=True)
                break
        if t < ocupado or t < cai: continue
        cai = t + gp["ciclo_s"]
        if r.random() > bate: continue
        a = b["arma"]; cb = gp["combo"]
        if a == "varinha_de_lume":
            i = max(range(V), key=lambda i: (q[i] < 5, q[i], -vida[i])) if not so else 0; era = q[i]; fere([i], G0 * cb[0] * bg, 1, "golpe")
            if era >= 5:
                for j in sorted((j for j in range(V) if j != i), key=lambda j: math.dist(pos[j], pos[i]))[:2]:
                    if math.dist(pos[j], pos[i]) <= 2.5: fere([j], G0 * W["faisca"]["dano_vezes"] * bg, 1, "golpe")
        elif a == "orbe_de_brasa":
            for _ in range(2): fere([i for _, i in melhor(lambda a: H.reta(pos, a, 5, .8, 4))], G0 * cb[0] / 2 * bg, 1, "golpe")
        elif a == "livro_de_lume": o, w = bola(5, 1.2); fere(w[:4], G0 * cb[0] * bg, 1, "golpe"); lumes = [x for x in lumes if x[4] != "golpe"] + [x for x in lumes if x[4] == "golpe"][-1:] + [(o, 1.2, t + 3, W["coluna"]["lume_vezes"] * G0, "golpe")]
        else:
            if not so: fere([i for _, i in melhor(lambda a: H.reta(pos, a, 7, .9, 5))], G0 * cb[0] * bg, 1, "golpe")
            o, w = bola(7, W["bola"]["fim_raio_m"]); fere(w, G0 * cb[1] * bg, 1, "golpe", area=True)
    s = {k: v / dura for k, v in dano.items()}; return sum(s.values()), s.get("queima", 0), ardeu / tick, juntas / max(1, ardeu), c
CASOS = [("Língua, Fole, Pegar, Nuvem", ["def_lingua", "def_fole", "def_pegar_fogo", "def_nuvem"]), ("Punhado, Nuvem, Cheiro, Capa", ["def_punhado", "def_nuvem", "def_cheiro_de_casa", "def_capa_de_cinza"])]
def _um(a):
    arma, bar, n = a; L.liga(); r = random.Random(1); b = L.nova(r, 10, list(bar), arma, ()); b["ordem"] = []
    for c in L.ENC: b["pecas"][c]["linha"] = "cura_da_pocao_pct"
    b["suprema"] = "def_dia_sem_sol"; b["nv"] = 10; L.prepara(b); b["e"].pop("def_dia_sem_sol", 0); b["g"].pop("def_dia_sem_sol", 0)
    v = [luta(b, n, k) for k in range(6 if n > 1 else 4)]; c = v[0][4]; m = [st.mean(x[i] for x in v) for i in range(4)]
    return a, m, (c["total"], c["queima"], c["ardem"], c["mq"])
def tabela():
    with Pool(2) as p: R = p.map(_um, [(a, tuple(b), n) for a in L.ARMAS for _, b in CASOS for n in (1, 14, 24, 40)], 1)
    o = ["| Arma | Barra | Contra | Dano por segundo: conta, luta | Erro | Da Queimadura: conta, luta | Pessoas a arder: conta, luta | Queimaduras em cada: conta, luta |", "|---|---|---|---|---|---|---|---|"]; e = []; f = lambda x: f"{x:.1f}".replace(".", ",")
    for (a, b, n), m, c in R: d = (c[0] / m[0] - 1) * 100; e.append(d); o.append(f"| {L.ARMAS[a]['nome']} | {next(k for k, v in CASOS if tuple(v) == b)} | {n} | {c[0]:.0f}, {m[0]:.0f} | {d:+.0f}% | {c[1]:.0f}, {m[1]:.0f} | {f(c[2])}, {f(m[2])} | {f(c[3])}, {f(m[3])} |")
    return "\n".join(o) + f"\n\nErro do meio: {st.median(e):+.0f}%; de {min(e):+.0f} a {max(e):+.0f}%.", [f"a conta erra {x:+.0f}%" for x in e if abs(x) > 30]
