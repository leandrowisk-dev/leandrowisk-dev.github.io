#!/usr/bin/env python3
"""Monta livro.html, a página de leitura das classes, a partir de livro/dados. Nada se escreve aqui: mude o catálogo.
Uso: python3 jogos/vilar-do-ermo/esquema/montar_livro.py (depois de montar.py, que recorta a figura)"""
import json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "livro"))
import ler
ATR = {"forca": "Força", "saber": "Saber", "comando": "Comando", "vigor": "Vigor"}
ENC = {"cabeca": "Cabeça", "peito": "Peito", "bracos": "Braços", "pernas": "Pernas", "pes": "Pés", "arma": "Arma", "mao_esquerda": "Mão esquerda"}
def lista(c, n): return list(ler.catalogo(c, n).values())
def hab(h): return dict(n=h["nome"], e=h["elemento"], t=h["texto"], v=h.get("ve_e_ouve", ""), m=h.get("momento", ""), l=[[x["nome"], x["texto"]] for x in h.get("letras", {}).values()])
C = []
for c in ler.classes():
    f, H, A, P = ler.ficha(c), lista(c, "habilidades"), lista(c, "armas"), lista(c, "armaduras")
    d = dict(id=c, nome=f["nome"], frase=f["frase"], quem=ler.quem(c) + (". História por confirmar" if f.get("historia") else ""), rec=[f["recurso"][k] for k in ("nome", "ganha", "gasta")], toma=f["conquista"], ergue=f["como_ergue"], atr=ATR[f["atributo"]], els=f["elementos"], coop=f["coop"], quer=f["quer"], prof=f["profundidade"],
        escolas=[dict(nome=n, h=[hab(h) for h in H if h["escola"] == k and not h.get("ultimate")]) for k, n in f["escolas"].items()],
        ult=[hab(h) for h in H if h.get("ultimate")],
        armas=[dict(n=y["nome"], p=y["para"], c=y["cresce"], a=[dict(n=a["nome"], t=a["efeito"], m=a["na_mao"], s=bool(a.get("assinatura"))) for a in ler.tipos_da(c, k)]) for k, y in ler.classes_de_arma(c).items()],
        mao=[dict(n=a["nome"], t=a["efeito"]) for a in A if a["o_que"] == "mao_esquerda"],
        linhas=[dict(n=a["nome"], p=a["peso"], t=a["com_3"], f=[[x["nome"], ENC[x["encaixe"]]] for x in P if x["o_que"] == "familia" and ler.catalogo(c, "armaduras").get(x["linha"], {}).get("nome") == a["nome"]]) for a in P if a["o_que"] == "linha"],
        caminhos=[[v["nome"], v["texto"].rstrip(".") + ". Custa: " + v["custa"][0].lower() + v["custa"][1:]] for k, v in ler.catalogo(c, "arvore").items() if k.startswith("voto_")] or [s.split(": ", 1) for s in f["caminhos"]],
        unicos=[dict(n=u["nome"], e=ENC.get(u["encaixe"], u["encaixe"]), t=u["texto"], h=u["historia"]) for u in lista(c, "unicos")],
        conj=[dict(n=u["nome"], a=u["com_2"], b=u["com_4"]) for u in lista(c, "conjuntos")],
        builds=[[b["nome"], b["resumo"]] for b in lista(c, "builds")])
    C.append(d)
E = [dict(n=e["nome"], t=e["faz"], g=e["grupo"]) for e in ler.comum("estados")["itens"].values()]
fig = re.search(r'id="fig" src="([^"]+)"', (AQUI / "index.html").read_text()).group(1)
s = (AQUI / "modelo-livro.html").read_text()
s = s.replace("/*DADOS*/", "const C=%s,E=%s;" % tuple(json.dumps(x, ensure_ascii=False).replace("</", "<\\/") for x in (C, E))).replace("FIGURA", fig)
(AQUI / "livro.html").write_text(s)
print(len(C), "classes,", len(E), "estados,", len(s) // 1024, "KB")
