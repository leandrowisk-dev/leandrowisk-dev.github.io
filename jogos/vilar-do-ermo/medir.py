"""
Mede o equilíbrio do bairro com o piloto automático (sem desenho, acelerado).

Uso:
    python3 jogos/vilar-do-ermo/medir.py [--partidas 40] [--esquiva 0.65] [--kit 0]

Joga cada estratégia (misturar, colher, erguer) com as mesmas sementes e resume.
"""

import argparse
import json
import pathlib
import statistics as st
import sys
from concurrent.futures import ThreadPoolExecutor

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio-jogos"))
from comum import SAIDA, erros_de, rodar_godot  # noqa: E402

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--partidas", type=int, default=40)
p.add_argument("--esquiva", default="0.65")
p.add_argument("--kit", default="0")
p.add_argument("--vagar", default="1", help="1 = mediano, 0 = máquina, 2 = aprendendo")
p.add_argument("--ajuste", default="", help="experimento: inimigos/cepo/dano:30,erguer/custo_calor:12")
a = p.parse_args()
saida = SAIDA / AQUI.name / "medir"


def lote(tarefa):
    e, ini, fim = tarefa
    nome = f"{e}-{ini}"
    _, texto = rodar_godot(["--headless", "--path", AQUI / "projeto", "--fixed-fps", 60, "res://testes/medir.tscn", "--",
                            f"--estrategia={e}", f"--sementes={ini}-{fim}", f"--esquiva={a.esquiva}", f"--kit={a.kit}", f"--vagar={a.vagar}", f"--ajuste={a.ajuste}"],
                           saida / f"{nome}.log", 60, usuario=saida / nome)
    for erro in erros_de(texto):
        print("ERRO", erro)
    return [json.loads(l[8:]) for l in texto.splitlines() if l.startswith("PARTIDA ")]


tarefas = [(e, i, min(i + 9, a.partidas - 1)) for e in ("misturar", "colher", "erguer") for i in range(0, a.partidas, 10)]
with ThreadPoolExecutor(4) as fila:
    tudo = sum(fila.map(lote, tarefas), [])
print(f"{a.ajuste} esquiva {a.esquiva}, vagar {a.vagar}, kit {a.kit}")
print("estratégia  partidas  vence  duração (vitórias)     calor final  dano  erguidos  colhidos  onde perde")
for e in ("misturar", "colher", "erguer"):
    r = [x for x in tudo if x["e"] == e]
    v = [x for x in r if x["fim"] == "venceu"]
    m = lambda campo, de: st.mean(x[campo] for x in de) if de else 0
    onde = {}
    for x in r:
        if x["fim"] != "venceu":
            chave = x["zona"] if x["fim"] == "perdeu" else "tempo"
            onde[chave] = onde.get(chave, 0) + 1
    tempos = [x["t"] for x in v] or [0]
    print(f"{e:<10}  {len(r):>8}  {100 * len(v) / max(len(r), 1):>4.0f}%  {m('t', v):>4.0f} s ({min(tempos):.0f} a {max(tempos):.0f})"
          f"{m('calor', v):>15.0f}{m('dano', r):>6.0f}{m('erguidos', r):>9.1f}{m('colhidos', r):>10.1f}   {onde}")
