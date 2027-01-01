"""
Põe a Foice numa CÓPIA do jogo, para fotografar o golpe dela antes de a arma entrar no jogo.

Uso (de dentro da cópia, um clone com estudio-jogos/ e jogos/vilar-do-ermo/):
    python3 jogos/vilar-do-ermo/projeto/testes/golpe_forte/preparar.py

O modelo, a pintura de aço e a ação `scythe_spin` vêm do ramo do Estúdio de Personagens que `elenco.json` já diz. Recusa-se a correr
num `worktree`, que é onde se trabalha: ali mudaria elenco.json, armas.json e familias.json a sério.
"""

import json
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
PROJETO = AQUI.parents[1]
RAIZ = PROJETO.parents[2]
if not (RAIZ / ".git").is_dir() or ".claude" in RAIZ.parts or not (RAIZ / ".git/objects/info/alternates").exists():
    raise SystemExit("isto só corre num clone à parte (git clone --shared): muda os dados do jogo")
sys.path.insert(0, str(RAIZ / "estudio-jogos"))
import importar_personagem as imp  # noqa: E402

DONO = "venancio-cardo"


def juntar(nome, onde, novo):
    arq = PROJETO / f"dados/{nome}.json"
    d = json.loads(arq.read_text(encoding="utf-8"))
    (d[onde] if onde else d).update(novo)
    arq.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


foice = json.loads((AQUI / "foice.json").read_text(encoding="utf-8"))
juntar("armas", "", foice["tipo"])
juntar("familias", "arma", foice["familia"])
arq = PROJETO / "dados/elenco.json"
elenco = json.loads(arq.read_text(encoding="utf-8"))
op = elenco[DONO]["opcoes"]
op["acoes"] += [a for a in ["scythe_spin"] if a not in op["acoes"]]
op["pecas"] += [p for p in ["gadanha"] if p not in op["pecas"]]
arq.write_text(json.dumps(elenco, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
imp.sincronizar("vilar-do-ermo")
# a pintura escolhida: aço, a 3. Por cima da cópia já importada, com o selo de antes: o importador não lhe volta a mexer
fonte = imp.Fonte(DONO, op)
dentro = PROJETO / f"elenco/{DONO}/arma_gadanha_t1.glb"
nivel = "kits/glb_leve/niveis/arma_gadanha_t3_%s.jpg"
dentro.write_bytes(imp.encolher(imp.pintar(fonte.ler("kits/glb_leve/arma_gadanha_t1.glb"), fonte.ler(nivel % "cor"), fonte.ler(nivel % "orm")), 512, 0.6))
print("foice pronta em", PROJETO)
