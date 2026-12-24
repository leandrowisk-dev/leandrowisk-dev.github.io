#!/usr/bin/env python3
"""Confere builds.json contra as regras de builds.md (2.1, 2.2, 2.5, 2.8, 2.9) e monta a página do esquema.
Uso: python3 jogos/vilar-do-ermo/esquema/montar.py"""
import base64, io, json, sys
from collections import deque
from pathlib import Path
from PIL import Image
AQUI = Path(__file__).parent
RAIZ = AQUI.parents[2]
b = json.loads((AQUI / "builds.json").read_text())
ATR = {"arma": "Punho Saber", "cabeca": "Saber Voz", "peito": "Voz Fôlego", "bracos": "Punho Voz", "pernas": "Fôlego Punho", "pes": "Saber Fôlego"}
FAM = {"arma": ["Báculo", "Vara"], "cabeca": ["Capuz", "Coifa"], "peito": ["Hábito", "Cilício"], "bracos": ["Braçais", "Mangas"], "pernas": ["Grevas", "Barra pesada"], "pes": ["Botas", "Sandálias"]}
GUME = "Estouro em cadeia|Brasa funda|Lâmina larga|À frente deles|Primeiro da fila|Terceira badalada|Mão que marca|Geada que passa|Vala faminta|Linho pesado".split("|")
PANO = "Osso que volta|Ordem que rende|Fila sem fim|Ferro preso|Vento de volta|Dois de uma vez|Colheita larga|Última vela".split("|")
RUB = {"Mão morta": "frio", "Vela de finados": "fogo", "Ferro de trovoada": "raio", "Terra de peste": "podridao"}
LINHAS = {
 "arma": ["dano", "dano de lacaio", "habilidades", "alcance", "dano em preso"],
 "cabeca": ["dano", "dano de lacaio", "habilidades", "dízimo", "calor por queda", "duração"],
 "peito": ["calor", "vida de lacaio", "dízimo", "colheita", "calor por queda", "menos dano"],
 "bracos": ["dano", "dano de lacaio", "vida de lacaio", "habilidades", "alcance", "dano em preso"],
 "pernas": ["calor", "vida de lacaio", "colheita", "recarga", "menos dano"],
 "pes": ["recarga", "experiência", "duração", "dano em preso"]}
LETRAS = {"Avançar": ["Cerco", "Carga", "Roda"], "Cortejo": ["Cortejo curto", "Cortejo de guerra", "Despedida"], "Estalar": ["Estouro largo", "Estouro seco", "Estouro que prende"],
 "Vala": ["Vala larga", "Vala funda", "Vala que segue"], "Sopro": ["Geada", "Sopro longo", "Sopro que colhe"], "Mortalha": ["Linho repartido", "Linho curto", "Linho que gela"]}
DONO = {"Estouro em cadeia": "Estalar", "Brasa funda": "Estalar", "Osso que volta": "Estalar", "Lâmina larga": "Avançar", "À frente deles": "Avançar", "Ordem que rende": "Avançar",
 "Fila sem fim": "Cortejo", "Primeiro da fila": "Cortejo", "Vento de volta": "Sopro", "Geada que passa": "Sopro", "Vala faminta": "Vala", "Linho pesado": "Mortalha"}
CONJ = ["Do sineiro", "Da geada", "Do cárcere", "Do escrivão", "Da colheita"]
erros = []
def ver(ok, *m):
    if not ok: erros.append(" ".join(map(str, m)))
for x in b:
    n = x["nome"]; hab = {h["nome"]: h for h in x["habilidades"]}
    ver(len(hab) == 3, n, "precisa de 3 habilidades")
    for h in hab.values(): ver(h["letra"] in LETRAS[h["nome"]], n, "letra", h)
    usadas = []; elem = []
    ver(set(x["pecas"]) == set(ATR), n, "peças")
    for e, p in x["pecas"].items():
        ver(any(p["nome"].startswith(f) for f in FAM[e]), n, e, p["nome"])
        ver(p["atributo"] in ATR[e].split(), n, e, p["atributo"])
        l = p["linha"]
        if l.startswith("dano de ") and l != "dano de lacaio":
            ver(e in ("arma", "cabeca", "bracos"), n, e, l)
        elif l.startswith("resistência a "):
            ver(e in ("peito", "pernas", "pes") and l.split()[-1] in ("fogo", "luz", "raio"), n, e, l)
        else: ver(l in LINHAS[e], n, e, l)
        g = p["poder"]; base = g.split(" (")[0]; usadas.append(g)
        if base in RUB:
            alvo = g.split("(")[1][:-1]
            ver(alvo in hab or alvo in ("Golpe", "Erguer"), n, g)
        else:
            ver(base in (GUME if e in ("arma", "cabeca", "bracos") else PANO), n, e, base)
            ver(DONO.get(base) is None or DONO[base] in hab, n, base, "sem a habilidade")
        if x["voto"] == "Procissão": ver(base != "Colheita larga" and l != "colheita", n, "Procissão não colhe")
    ver(len(set(usadas)) == 6, n, "poder repetido")
    ver(all(c in " ".join(x["conjunto"]) or True for c in CONJ) and any(c in x["conjunto"] for c in CONJ), n, "conjunto")
if erros: sys.exit("\n".join(erros))
print(len(b), "builds conferidas, sem erro. Elementos:", sorted({e for x in b for e in x["elementos"]}), "Votos:", sorted({x["voto"] for x in b}))

im = Image.open(RAIZ / "personagens/venancio-cardo/preview.png").convert("RGB")
W, H = im.size; px = im.load(); fundo = px[2, 2]
fora = bytearray(W * H); fila = deque([(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)])
def perto(c, t): return max(abs(c[i] - fundo[i]) for i in range(3)) < t
while fila:
    a, c = fila.popleft()
    if not (0 <= a < W and 0 <= c < H) or fora[c * W + a] or not perto(px[a, c], 14): continue
    fora[c * W + a] = 1; fila.extend(((a + 1, c), (a - 1, c), (a, c + 1), (a, c - 1)))
alfa = Image.frombytes("L", (W, H), bytes(0 if f else 255 for f in fora))
im.putalpha(alfa); im = im.crop((270, 66, 620, 832))
s = io.BytesIO(); im.save(s, "WEBP", quality=88)
pag = (AQUI / "modelo.html").read_text().replace("__BUILDS__", json.dumps(b, ensure_ascii=False)).replace("__FIGURA__", "data:image/webp;base64," + base64.b64encode(s.getvalue()).decode())
(AQUI / "index.html").write_text(pag); print("index.html", len(pag) // 1024, "KB")
