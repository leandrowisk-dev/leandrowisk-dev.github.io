"""Quantos cada golpe pega numa horda de 14, 24 e 40. Põe gente nos anéis de horda.json em volta dele, ao acaso, e conta. É conta, e fica um pouco abaixo do que o piloto mediu com 24 de pé: Pá 3,7, Cajado 4,1, Tenebrário 4,5 (d4/mapa.md)."""
import json, math, random
from functools import lru_cache
from ler import AQUI
ANEIS = json.loads((AQUI.parent / "projeto/dados/horda.json").read_text())["cerco"]["aneis"]
VIVOS = .6            # em média, durante a luta, está de pé esta parte dos que entraram
CORPO, MIRA = .35, .95   # raio de uma pessoa; parte do melhor ângulo que o dedo acha
N = 260
AREA = json.loads((AQUI / "dados/necromante/arvore_livre.json").read_text())["regras"]["area"]
def cheio(v, mais=0): v, c = len(v), AREA["cheia_ate"] + mais; return min(v, c) + max(0, v - c) * AREA["resto_vezes"]      # num estouro, só os primeiros levam tudo
ENTRE = .8            # ninguém fica em cima de ninguém
def gente(n, r):
    "perto dele, nos anéis; à volta dos lacaios, à frente; e os que ainda chegam"
    q = max(1, round(n * VIVOS)); o = []; dele = round(q * .4); deles = round(q * .35)
    def por(f):
        for _ in range(60):
            p = f()
            if all(math.dist(p, x) >= ENTRE for x in o): break
        o.append(p)
    def anel():
        k = len(o); i = next(j for j, (_, c) in enumerate(ANEIS) if k < sum(x[1] for x in ANEIS[:j + 1]) * .6 or j == len(ANEIS) - 1)
        a = r.gauss(0, .9) if r.random() < .5 else r.uniform(-math.pi, math.pi); d = ANEIS[i][0] + r.uniform(-.5, .5); return d * math.cos(a), d * math.sin(a)
    for _ in range(dele): por(anel)
    for _ in range(deles): por(lambda: (lambda a, d: (5 + d * math.cos(a), d * math.sin(a)))(r.uniform(-math.pi, math.pi), r.uniform(.6, 1.6 + .12 * n)))
    while len(o) < q: por(lambda: (lambda a, d: (d * math.cos(a), d * math.sin(a)))(r.uniform(-1.6, 1.6), r.uniform(5, 11)))
    return o
def reta(p, a, longe, larga, teto):
    c, s = math.cos(a), math.sin(a); return sorted((x * c + y * s, i) for i, (x, y) in enumerate(p) if 0 < x * c + y * s <= longe + CORPO and abs(-x * s + y * c) <= larga / 2 + CORPO)[:teto]
def cone(p, a, longe, graus): return [i for i, (x, y) in enumerate(p) if math.hypot(x, y) <= longe + CORPO and abs((math.atan2(y, x) - a + math.pi) % (2 * math.pi) - math.pi) <= math.radians(graus) / 2]
def roda(p, o, raio): return [i for i, q in enumerate(p) if math.dist(q, o) <= raio + CORPO]
ANG = [k * math.pi / 18 - math.pi for k in range(36)]
def melhor(f): return max(1, MIRA * max(map(f, ANG)))
def salta(p, a, longe, salto, teto):
    pri = reta(p, a, longe, 1.2, 1)
    if not pri: return 0
    v = [pri[0][1]]
    while len(v) < teto:
        q = [(math.dist(p[v[-1]], x), i) for i, x in enumerate(p) if i not in v and math.dist(p[v[-1]], x) <= salto]
        if not q: break
        v.append(min(q)[1])
    return len(v)
def puxa(p, raio, ate=6.0):
    o = max(p, key=lambda q: len(roda(p, q, raio)) if math.hypot(*q) <= ate else 0); v = set(roda(p, o, raio))
    return [(o[0] + (x - o[0]) * .25, o[1] + (y - o[1]) * .25) if i in v else (x, y) for i, (x, y) in enumerate(p)], len(v)
@lru_cache(None)
def tabela(n):
    r = random.Random(7); s = {}
    def m(k, v): s[k] = s.get(k, 0) + v / N
    for _ in range(N):
        p = gente(n, r); q, pux = puxa(p, 3.5); q5, _ = puxa(p, 5.0); corpo = r.choice(p)
        cor = max((r.choice(p) for _ in range(4)), key=lambda o: len(roda(p, o, 3.0)))      # o jogo escolhe, entre os corpos, o que pega mais gente
        m("estilhaco", melhor(lambda a: len(reta(p, a, 7, .6, 4)))); m("estilhaco_largo", melhor(lambda a: len(reta(p, a, 7, .84, 5))))
        m("estilhaco_fundo", melhor(lambda a: len(reta(p, a, 7, .6, 6)))); m("leque", melhor(lambda a: sum(len(reta(p, a + d, 7, .6, 3)) for d in (-.35, 0, .35))))
        for k, t, sa in (("corrente", 4, 4), ("corrente_mais", 5, 4), ("corrente_osso", 5, 6)): m(k, max(1, .95 * max(salta(p, a, 6, sa, t) for a in ANG[::3])))
        m("estalar", cheio(roda(p, cor, 3.0))); m("estalar_largo", cheio(roda(p, cor, 3.3), 1)); m("estalar_centro", len(roda(p, cor, 1.5)))
        m("sopro", melhor(lambda a: cheio(cone(p, a, 5, 90)))); m("sopro_longe", melhor(lambda a: cheio(cone(p, a, 7, 90)))); m("sopro_faixa", melhor(lambda a: cheio(reta(p, a, 8, 2.6, 99)))); m("sopro_perto", melhor(lambda a: len(cone(p, a, 2.5, 90))))
        m("apagar", len(roda(p, (0, 0), 9))); m("trevas", cheio(roda(p, (0, 0), 3.5))); m("trevas_largas", cheio(roda(p, (0, 0), 5), 1)); m("trevas_fim", cheio(roda(p, (0, 0), 6)))
        m("vela_volta", cheio(roda(p, corpo, 2.5))); m("vela_tomba", cheio(roda(p, corpo, 3)))
        m("puxados", pux); m("estalar_puxado", cheio(roda(q, max(q, key=lambda o: len(roda(q, o, 3))), 3))); m("estalar_puxado5", cheio(roda(q5, max(q5, key=lambda o: len(roda(q5, o, 3))), 3))); m("estilhaco_puxado", melhor(lambda a: len(reta(q, a, 7, .6, 4))))
        for k, l, g, t in (("cajado", 7, 0, 5), ("pa", 2.4, 120, 4), ("tenebrario", 3.5, 70, 4), ("varinha", 7, 0, 3), ("varinha_de_tres_pontas", 5, 50, 3), ("gadanha", 2.6, 220, 5), ("foice_de_corrente", 5, 30, 3), ("grimorio", 5, 60, 3), ("grimorio_dos_gritos", 5, 60, 4)):
            m("arma_" + k, melhor(lambda a: len(reta(p, a, l, 1.0, t)) if not g else min(t, len(cone(p, a, l, g)))))
    return s
if __name__ == "__main__":
    T = {n: tabela(n) for n in (14, 24, 40)}
    for k in T[14]: print(f"{k:26}", *(f"{T[n][k]:6.1f}" for n in T))
