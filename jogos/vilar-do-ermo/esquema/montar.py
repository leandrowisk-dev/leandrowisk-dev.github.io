#!/usr/bin/env python3
"""Monta a página do esquema a partir do livro (livro/dados). Nada se escreve aqui: mude o catálogo.
Uso: python3 jogos/vilar-do-ermo/esquema/montar.py"""
import base64, io, json, subprocess, sys
from collections import deque
from pathlib import Path
from PIL import Image
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]
LIVRO = AQUI.parent / "livro"
sys.dont_write_bytecode = True
sys.path.insert(0, str(LIVRO))
if subprocess.run([sys.executable, "-B", str(LIVRO / "conferir.py")], capture_output=True).returncode: sys.exit("O livro tem erro: rode livro/conferir.py")
import ler
N = "necromante"
HAB, ARV, ARMA, PECA, POD, UNI, BUI = (ler.catalogo(N, n) for n in ler.CATALOGOS)
ATR = {"forca": "Força", "saber": "Inteligência", "comando": "Comando", "vigor": "Vitalidade"}
DE = {"frio": "de frio", "fogo": "de fogo", "raio": "de raio", "podridao": "de podridão"}
LINHA = {"dano_pct": "Mais dano", "lacaio_dano_pct": "Mais dano de lacaio", "lacaio_vida_pct": "Mais vida de lacaio", "habilidade_pct": "Habilidades mais fortes", "vida_maxima": "Mais vida", "armadura": "Mais armadura", "mana_maxima": "Mais mana", "regeneracao": "Vida que volta sozinha", "cura_da_pocao_pct": "Poção cura mais", "recarga_pct": "Recarga menor", "duracao_pct": "Efeitos duram mais", "area_pct": "Área maior", "critico_chance_pct": "Mais chance de crítico", "critico_dano_pct": "Crítico mais forte", "em_vulneravel_pct": "Mais dano em quem está vulnerável", "reducao_dano_pct": "Menos dano recebido", "estado_menos_pct": "Estados duram menos nele"}
falta = set()
def linha(l):
    for a, b in (("dano_de_", "Dano de "), ("resiste_a_", "Resistência a ")):
        if l.startswith(a): return b + {"podridao": "podridão"}.get(l[len(a):], l[len(a):])
    if l not in LINHA: falta.add(l)
    return LINHA.get(l, l)
def ponto(s): return s if s.endswith(".") else s + "."
def peca(e, p):
    u = UNI.get(p.get("unico")); fam = p.get("familia") or u["familia"]; f = (ARMA if e == "arma" else PECA)[fam]
    el = [x for x in [p.get("elemento")] if x and x != "osso"]
    q = u or POD[p["poder"]]
    if q.get("elemento"): el.append(q["elemento"])
    l = p["linha"]
    if l.startswith("dano_de_"): el.append(l[8:])
    n = u["nome"] if u else f["nome"] + (" " + DE[p["elemento"]] if p.get("elemento") in DE else "")
    onde = p.get("na_habilidade"); arm = PECA[p["armadura"]]["nome"] if p.get("armadura") else ""
    return dict(nome=n, armadura=arm, el=list(dict.fromkeys(el)), atributo=ATR[p["atributo"]], linha=linha(l), poder="Peça única" if u else q["nome"] + (f" ({HAB[onde]['nome'] if onde in HAB else 'nos que ele ergue'})" if onde else ""), faz=ponto(q["texto"]))
def tres(b):
    v = [p.get("armadura") for p in b["pecas"].values()]
    return [dict(nome=PECA[a]["nome"], da=ponto(PECA[a]["com_3"])) for a in dict.fromkeys(v) if a and v.count(a) >= 3]
def build(b):
    pecas = {e: peca(e, p) for e, p in b["pecas"].items() if e != "mao_esquerda"}
    if "mao_esquerda" in b["pecas"]:
        q = b["pecas"]["mao_esquerda"]; m = UNI.get(q.get("unico")) or ARMA[q["familia"]]; ef = m["texto"] if "texto" in m else ARMA[m["tipo"]]["efeito"]; pecas["arma"]["nome"] += " e " + m["nome"]; pecas["arma"]["faz"] += f" {m['nome']}, na mão esquerda: " + ponto(ef[0].lower() + ef[1:])
    def el(h):
        for p in b["pecas"].values():
            if p.get("na_habilidade") == h: return POD[p["poder"]]["elemento"]
        return "fogo" if h == "estalar" and b["caminho"] == "voto_pira" else HAB[h]["elemento"]
    def hab(h, v): return dict(nome=HAB[h]["nome"], elemento=el(h), faz=ponto(HAB[h]["texto"]), letra=HAB[h]["letras"][v]["nome"], letra_faz=ponto(HAB[h]["letras"][v]["texto"]))
    (u, v), = b["ultimate"].items(); habs = [hab(h, x) for h, x in b["habilidades"].items()]
    conta = {}
    for p in pecas.values():
        for x in p["el"]: conta[x] = conta.get(x, 0) + 1
    for h in habs: conta[h["elemento"]] = conta.get(h["elemento"], 0) + 1
    els = sorted([x for x in conta if x != "osso"], key=lambda x: -conta[x])[:2] or ["osso"]
    return dict(nome=b["nome"], leva=b["leva"], elementos=els, resumo=b["resumo"], voto=ARV[b["caminho"]]["nome"], voto_da=ponto(ARV[b["caminho"]]["texto"]), habilidades=habs, ultimate={**hab(u, v), "ve": ponto(HAB[u]["ve_e_ouve"])}, pecas=pecas,
        mana=[[HAB[h]["nome"], HAB[h]["mana"]] for h in b["habilidades"]], armaduras=tres(b), rever=b.get("rever"), passos=[ponto(p) for p in b["passos"]], forte=b["forte"], fraco=b["fraco"], chega=ponto(b["chega"]))
B = [build(b) for b in sorted(BUI.values(), key=lambda b: b["leva"])]
if falta: sys.exit("linha sem nome: " + ", ".join(sorted(falta)))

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
pag = (AQUI / "modelo.html").read_text().replace("__BUILDS__", json.dumps(B, ensure_ascii=False)).replace("__FIGURA__", "data:image/webp;base64," + base64.b64encode(s.getvalue()).decode())
(AQUI / "index.html").write_text(pag); print(len(B), "builds. index.html", len(pag) // 1024, "KB")
