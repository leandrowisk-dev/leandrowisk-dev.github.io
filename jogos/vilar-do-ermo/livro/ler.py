"""Lê livro/dados/: o comum e uma pasta por classe. Classe nova = pasta nova; nada aqui muda."""
import json
from pathlib import Path
AQUI = Path(__file__).resolve().parent
D = AQUI / "dados"
CATALOGOS = ("habilidades", "arvore", "armas", "armaduras", "poderes", "conjuntos", "unicos", "builds")
def le(p): return json.loads(p.read_text())
def comum(n): return le(D / "comum" / (n + ".json"))
def jogo(n): return le(D / "comum/jogo" / (n + ".json"))
def classes(): return sorted((p.parent.name for p in D.glob("*/classe.json")), key=lambda c: (c != "necromante", c != "capitao", c))
def ficha(c): return le(D / c / "classe.json")
def bruto(c, n):
    p = D / c / (n + ".json")
    return le(p) if p.exists() else {"itens": {}}
def catalogo(c, n):
    "os itens da classe; nos poderes, também os comuns"
    x = dict(bruto(c, n)["itens"])
    return {**comum("poderes")["itens"], **x} if n == "poderes" else x
def quem(c):
    "nome da pessoa, idade e a história em uma linha"
    f = ficha(c); return f"{f['pessoa']}, {f['idade']} anos. {f['quem']}" if f.get("idade") else f"{f['pessoa']}. {f['quem']}"
