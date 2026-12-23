"""
Mede o equilíbrio e o ritmo da luta com o piloto automático (sem desenho, acelerado).

Uso:
    python3 jogos/vilar-do-ermo/medir.py [--partidas 40] [--esquiva 0.65] [--kit 0] [--vagar 1]
    python3 jogos/vilar-do-ermo/medir.py --bancada        # só o golpe, em bonecos parados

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
p.add_argument("--ajuste", default="", help="experimento: inimigos/cepo/dano:30,rpg:habilidades/estalar/recarga_s:6")
p.add_argument("--so", default="misturar,colher,erguer")
p.add_argument("--processos", type=int, default=3)
p.add_argument("--projeto", type=pathlib.Path, default=AQUI / "projeto", help="outra cópia do projeto, para comparar")
p.add_argument("--bancada", action="store_true")
a = p.parse_args()
saida = SAIDA / AQUI.name / "medir"


def rodar(nome, *extra):
    codigo, texto = rodar_godot(["--headless", "--path", a.projeto, "--fixed-fps", 60, "res://testes/medir.tscn", "--",
                                 *extra, f"--ajuste={a.ajuste}"], saida / f"{nome}.log", 110, usuario=saida / nome)
    for erro in erros_de(texto) + ([f"{nome} saiu com código {codigo}"] if codigo else []):
        print("ERRO", erro)
    return texto.splitlines()


def lote(tarefa):
    e, ini, fim = tarefa
    linhas = rodar(f"{e}-{ini}", f"--estrategia={e}", f"--sementes={ini}-{fim}", f"--esquiva={a.esquiva}", f"--kit={a.kit}", f"--vagar={a.vagar}")
    return [json.loads(l[8:]) for l in linhas if l.startswith("PARTIDA ")]


if a.bancada:
    print(*[l for l in rodar("bancada", "--estrategia=bancada") if l.startswith("BANCADA")], sep="\n")
    sys.exit()

estrategias = a.so.split(",")
tarefas = [(e, i, min(i + 9, a.partidas - 1)) for e in estrategias for i in range(0, a.partidas, 10)]
with ThreadPoolExecutor(a.processos) as fila:
    tudo = sum(fila.map(lote, tarefas), [])
print(f"{a.ajuste} esquiva {a.esquiva}, vagar {a.vagar}, kit {a.kit}")
print("estratégia  partidas  vence  duração (vitórias)  calor final  dano  erguidos  colhidos  habilid.  onde perde")
for e in estrategias:
    r = [x for x in tudo if x["e"] == e]
    v = [x for x in r if x["fim"] == "venceu"]
    m = lambda campo, de: st.mean(x[campo] for x in de) if de else 0
    onde = {}
    for x in r:
        if x["fim"] != "venceu":
            chave = f"{x['zona']}/{x['quem']}" if x["fim"] == "perdeu" else "tempo"
            onde[chave] = onde.get(chave, 0) + 1
    tempos = [x["t"] for x in v] or [0]
    print(f"{e:<10}  {len(r):>8}  {100 * len(v) / max(len(r), 1):>4.0f}%  {m('t', v):>4.0f} s ({min(tempos):.0f} a {max(tempos):.0f})"
          f"{m('calor', v):>12.0f}{m('dano', r):>6.0f}{m('erguidos', r):>9.1f}{m('colhidos', r):>10.1f}{m('habilidades', r):>10.1f}   {onde}")
print("\nestratégia  s de luta por morte  golpes/s  alvos por acerto  tempo sem inimigo  dano dele / estalar / lacaios  lacaios de pé  lacaios caídos")
todo = lambda t: t("dano_dele") + t("dano_das_ordens") + t("dano_dos_lacaios")
for e in estrategias:
    r = [x for x in tudo if x["e"] == e]
    t = lambda campo: sum(x[campo] for x in r) or 1e-9
    print(f"{e:<10}  {t('luta') / t('quedas'):>19.2f}  {t('golpes') / t('luta'):>8.2f}  {t('acertos') / t('golpes'):>16.2f}  {100 * (1 - t('luta') / t('t')):>16.0f}%"
          f"  {100 * t('dano_dele') / todo(t):>14.0f}% {100 * t('dano_das_ordens') / todo(t):>5.0f}% {100 * t('dano_dos_lacaios') / todo(t):>6.0f}%  {t('lacaios_x_s') / t('luta'):>13.1f}  {t('lacaios_caidos') / max(len(r), 1):>14.1f}")
print("\nsegundos do primeiro golpe à queda (mediana):", end=" ")
juntos = {}
for x in tudo:
    if x["e"] == estrategias[0]:
        for tipo, tempos in x["derrubar"].items():
            juntos.setdefault(tipo, []).extend(tempos)
print(", ".join(f"{k} {st.median(v):.1f}" for k, v in sorted(juntos.items())))

print("do tempo de luta dele:", end=" ")
r = [x for x in tudo if x["e"] == estrategias[0]]
faz = {}
for x in r:
    for k, v in x["faz"].items():
        faz[k] = faz.get(k, 0) + v
print(", ".join(f"{k} {100 * v / sum(faz.values()):.0f}%" for k, v in sorted(faz.items(), key=lambda p: -p[1])))
