"""
Mede as conquistas no mundo aberto com o piloto (sem desenho): tentativas por quarteirão, tempo e nível por cidade.

Uso:
    python3 jogos/vilar-do-ermo/medir_jornada.py [--jornadas 8] [--ordens CVP,CPV,VCP] [--estrategia misturar]
        [--esquiva 0.65] [--vagar 1] [--ossario 1] [--limite 2400] [--ajuste lacaio/dano:6]

Ordens: C = Casal do Souto, V = Vilar do Ermo, P = Pedralva. Uma tentativa acaba quando o quarteirão cai (venceu) ou ele morre.
"""

import argparse
import collections
import json
import pathlib
import re
import statistics as st
import sys
from concurrent.futures import ThreadPoolExecutor

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio-jogos"))
from comum import SAIDA, erros_de, rodar_godot  # noqa: E402

NOMES = {"C": "casal_do_souto", "V": "vilar_do_ermo", "P": "pedralva"}
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--jornadas", type=int, default=8)
p.add_argument("--ordens", default="CVP,CPV,VCP")
p.add_argument("--estrategia", default="misturar")
p.add_argument("--esquiva", default="0.65")
p.add_argument("--vagar", default="1", help="1 = mediano, 0 = máquina, 2 = aprendendo")
p.add_argument("--ossario", default="1", help="0 = não usa os lacaios de graça do marco")
p.add_argument("--build", default="", help="árvore do piloto: manda, estoura, queima ou aguenta (testes/arvores_de_piloto.json), s7 = sorteada com a semente 7; vazio = o básico, sem Especialização")
p.add_argument("--dificuldade", default="normal", help="facil, normal ou dificil (dados/dificuldade.json)")
p.add_argument("--limite", default="2400", help="segundos de jogo por jornada")
p.add_argument("--ajuste", default="", help="experimento: lacaio/dano:6,rpg:mundo:dificuldade/dano_por_forca:0.1,defesas:casal/ligada:false")
p.add_argument("--arma", default="", help="família de arma (varinha_de_osso, baculo...): toda a que ele vestir passa a ser desta")
p.add_argument("--conjunto", default="", help="família de armadura: três peças dela, à força, para medir o efeito do conjunto")
p.add_argument("--lugares", default="0", help="0 = passa reto; 1 = faz as sete atividades; ou ids separados por vírgula")
p.add_argument("--gasta", default="1", help="0 = o piloto nunca vai ao mosteiro gastar")
p.add_argument("--processos", type=int, default=2, help="jogos ao mesmo tempo")
p.add_argument("--lote", type=int, default=2)
p.add_argument("--guarda", default="", help="arquivo para guardar as jornadas cruas")
p.add_argument("--detalhe", action="store_true")
a = p.parse_args()
saida = SAIDA / AQUI.name / "jornada"


def lote(tarefa):
    ordem, ini, fim = tarefa
    nome = f"{a.dificuldade}{a.build}{a.conjunto}{a.arma}{ordem}-{a.estrategia}-{ini}"
    codigo, texto = rodar_godot(["--headless", "--path", AQUI / "projeto", "--fixed-fps", 60, "res://testes/medir_jornada.tscn", "--",
                                 f"--ordem={','.join(NOMES[c] for c in ordem)}", f"--sementes={ini}-{fim}", f"--estrategia={a.estrategia}", f"--esquiva={a.esquiva}",
                                 f"--vagar={a.vagar}", "--rasto=1", f"--ossario={a.ossario}", f"--limite={a.limite}", f"--build={a.build}", f"--dificuldade={a.dificuldade}", f"--ajuste={a.ajuste}", f"--lugares={a.lugares}", f"--conjunto={a.conjunto}", f"--arma={a.arma}", f"--gasta={a.gasta}"], saida / f"{nome}.log", 1800, usuario=saida / nome)
    for erro in sorted(set(erros_de(texto)))[:6] + ([f"{nome} saiu com código {codigo}"] if codigo else []):
        print("ERRO", erro)
    return [json.loads(l[8:]) | {"o": ordem} for l in texto.splitlines() if l.startswith("JORNADA ")]


ordens = a.ordens.split(",")
tarefas = [(o, i, min(i + a.lote, a.jornadas) - 1) for i in range(0, a.jornadas, a.lote) for o in ordens]
with ThreadPoolExecutor(a.processos) as fila:
    todas = [j for js in fila.map(lote, tarefas) for j in js]
if a.guarda:
    pathlib.Path(a.guarda).write_text(json.dumps(todas))
print(f"{a.dificuldade}, build {a.build or 'nenhuma'}, {a.estrategia}, esquiva {a.esquiva}, vagar {a.vagar}, ossário {a.ossario} {a.conjunto} {a.arma} {a.ajuste}")
for o in ordens:
    js = [j for j in todas if j["o"] == o]
    if not js:
        continue
    print(f"\n{o}: {len(js)} jornadas, {st.mean(j['tomadas'] for j in js):.1f} lugares, {st.mean(j['mortes'] for j in js):.1f} mortes, "
          f"{st.mean(j['t'] for j in js) / 60:.1f} min, nível {st.mean(j['nivel'] for j in js):.1f}, travou {sum(bool(j['travou']) for j in js)}")
    contas, tempos, niveis, calor = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
    piores = collections.defaultdict(list)
    for j in js:
        antes = 0
        if a.detalhe:
            print("  ", j["s"], j["t"], j["travou"], " ".join(f"{e['o'].split('_')[0][:3]}{e['o'].split()[-1]}{'+' if e['v'] else '-' + e['quem']}@{e['t']:.0f}" for e in j["etapas"]))
        for e in j["etapas"]:
            contas[e["o"]].append(e["v"])
            piores[e["o"]].append(e["min"])
            if e["v"]:
                calor[e["o"].split()[0]].append(e["calor"])
            if e["o"].endswith("dobre") and e["v"]:
                tempos[e["o"].split()[0]].append(e["t"] - antes)
                niveis[e["o"].split()[0]].append(e["nv"])
                antes = e["t"]
    finais = collections.Counter(re.sub(r"^\d+ de \d+ emb", "emb", d.split(". ")[-1]) for j in js for d in j["defesas"] if d.count(". ") > 2)
    costas = [re.search(r"(\d+) de (\d+) emb", d) for j in js for d in j["defesas"]]
    de, tudo = sum(int(m[1]) for m in costas if m), sum(int(m[2]) for m in costas if m)
    print("  defesas:", ", ".join(f"{k} {v}" for k, v in finais.items() if not k.startswith("emb")), f"; emboscadas de costas {de} de {tudo}")
    for c in o:
        n = NOMES[c]
        partes = [f"{k.split()[1]} {100 * sum(v) / len(v):.0f}% ({len(v)}) mín {st.mean(piores[k]):.0f}" for k, v in sorted(((k, v) for k, v in contas.items() if k.startswith(n)), key=lambda x: (x[0].endswith("dobre"), " q" not in x[0], x[0]))]
        t = f"{st.mean(tempos[n]) / 60:.1f} min, nível {st.mean(niveis[n]):.1f}, vida {st.mean(calor[n]):.0f}%" if tempos[n] else "não tomou"
        print(f"  {n:15} {t:36} {'  '.join(partes)}")
    for i in range(len(o)):
        hs = [j["habitos"][i] for j in js if len(j["habitos"]) > i]
        if hs:
            print(f"  hábito depois da {i + 1}ª:", dict(collections.Counter(h[1] or "nenhum" for h in hs)), "dano por estalar/lacaios/golpe:", [round(st.mean(h[k] for h in hs)) for k in (2, 3, 4)])
    lutas = collections.defaultdict(list)
    for j in js:
        for onde, dano, minimo, perdeu, quedas, seg, morreu in j["lutas"]:
            if quedas:
                lutas[onde.split()[0]].append((dano, minimo, perdeu, morreu))
    for onde in [*(NOMES[c] for c in o), "campo"]:
        if l := lutas[onde]:
            print(f"  lutas {onde:15} {len(l) / len(js):4.1f} por jornada: perde {st.mean(x[0] for x in l):3.0f}% da vida (1 em 4 passa de {sorted(x[0] for x in l)[len(l) * 3 // 4]}%), "
                  f"lacaios {st.mean(x[2] for x in l):.1f}, fica abaixo de 35% em {100 * sum(x[1] < 35 for x in l) / len(l):.0f}%, mortes {sum(x[3] for x in l) / len(js):.2f} por jornada")
    diarios = [(k, v) for j in js for k, v in (j.get("lugares") or {}).items()]
    for k in dict.fromkeys(k for k, _ in diarios):
        v = [x for q, x in diarios if q == k]
        print(f"  lugar {k:22} feito {sum(x['feito'] for x in v)} de {len(v)}, {st.mean(x['fim'] - x['comeco'] for x in v if x['fim']) if any(x['fim'] for x in v) else 0:.0f} s, "
              f"vida {st.mean(x['calor'] for x in v):.0f} -> {st.mean(x['depois'] for x in v):.0f}, mortes {sum(x['mortes'] for x in v if x['fim'])}")
    for onde in [*(NOMES[c] for c in o), "campo"]:
        if v := [j["cidades"][onde] for j in js if onde in j.get("cidades", {})]:
            m = {k: st.mean(x[k] for x in v) for k in v[0]}
            print(f"  aperto {onde:15} perde {m['perdeu']:4.0f}% da vida (±{st.stdev([x['perdeu'] for x in v]) if len(v) > 1 else 0:.0f}), poções {m['pocoes']:.1f}, "
                  f"vida mais baixa {m['minima']:3.0f}%, {m['baixa_s']:4.1f} s abaixo de 35%, luta {m['luta_s']:.0f} s, flechas {m['flechas']:.1f}, investidas {m['investidas']:.1f}; aqui {m['tempo_s'] / 60:.1f} min, elites {m['elites']:.1f}, peças no chão {m['pecas']:.1f}")
    print("  poções por cidade:", ", ".join(f"{NOMES[c]} {st.mean(sum(g[1].startswith(NOMES[c]) for g in j['goles']) for j in js):.1f}" for c in o), f"; fora delas {st.mean(sum(g[1].split()[0] == 'campo' for g in j['goles']) for j in js):.1f}; "
          f"ao chegar ao chefe tem 1 ou mais em {sum(n >= 1 for j in js for n in j['no_chefe'].values())} de {sum(len(j['no_chefe']) for j in js)}")
    print(f"  mana: sem para o Estilhaço em {100 * sum(j['em_luta'][1] for j in js) / sum(j['em_luta'][0] for j in js):.0f}% da luta; por jornada:", {k: round(st.mean(j['fez'][k] for j in js)) for k in js[0]['fez']})
    ganhos = sorted(j["ouro"]["ganho"] for j in js)
    print(f"  ouro ganho: mediana {st.median(ganhos):.0f} (de {ganhos[0]} a {ganhos[-1]}); até cada cidade:", {c: round(st.median(j["ouro"]["por_cidade"][NOMES[c]] for j in js if NOMES[c] in j["ouro"]["por_cidade"])) for c in o if any(NOMES[c] in j["ouro"]["por_cidade"] for j in js)},
          "; sobra", round(st.median(j["ouro"]["resta"] for j in js)), "de ouro e", round(st.median(j["ouro"]["ferro"] for j in js)), "de Ferro")
    print("  no pátio, por jornada:", {k: round(st.mean(j["ouro"]["patio"][k] for j in js), 1) for k in js[0]["ouro"]["patio"]})
    visitas = [j.get("gravou_em") or [] for j in js]      # [cidades, gravações até ali, poderes que servem] por visita
    ate = lambda v, n: max([x[1] for x in v if x[0] <= n], default=0)
    print("  gravar:", ", ".join(f"já gravou com {n} {'cidade' if n == 1 else 'cidades'} {100 * sum(ate(v, n) > 0 for v in visitas) / len(js):.0f}%" for n in range(1, len(o) + 1)), f"; média no vale {st.mean(ate(v, len(o)) for v in visitas):.2f};",
          f"foi ao pátio depois da última em {sum(any(x[0] >= len(o) for x in v) for v in visitas)} de {len(js)}; poderes ao tomar a última {st.mean(len(j.get('antes_da_visita') or []) for j in js):.1f}")
    pct = [x for j in js for x in j["poderes"]["no_chefe_pct"]]
    print(f"  poderes: vestidos no fim {st.mean(len(j['poderes']['vestidos']) for j in js):.1f} (de {min(len(j['poderes']['vestidos']) for j in js)} a {max(len(j['poderes']['vestidos']) for j in js)}), no Livro {st.mean(len(j['poderes']['livro']) for j in js):.1f};",
          dict(collections.Counter(q for j in js for q in j["poderes"]["vestidos"]).most_common()))
    alvos = collections.defaultdict(lambda: [0] * 7)
    for j in js:
        for com, c in j.get("alvos", {}).items():
            for i in range(len(c)):
                alvos[com][i] += c[i]
    todos = [sum(c[i] for c in alvos.values()) for i in range(7)]
    conta = lambda c: f"{c[1] / max(c[0], 1):.2f} ({100 * c[2] / max(c[0], 1):.0f}% com 4 ou mais; {c[4] / max(c[0], 1):.1f} a até 8 m; derruba {c[3] / max(c[0], 1):.2f}; com 4 ou mais por perto, {c[6] / max(c[5], 1):.2f} em {100 * c[5] / max(c[0], 1):.0f}% dos golpes)"
    print(f"  alvos por golpe: {conta(todos)};", ", ".join(f"{k} {conta(c)} x{c[0] / len(js):.0f}" for k, c in sorted(alvos.items(), key=lambda x: -x[1][0])))
    print(f"  Ofício: {st.mean(j['poderes']['oficios'] for j in js):.1f} por jornada; de um chefe tira {st.mean(pct) if pct else 0:.1f}% (de {min(pct, default=0)} a {max(pct, default=0)}, {len(pct)} vezes)")
    print(f"  Poder vestido ao fim: {st.mean(st.mean(j['equip']) for j in js if j['equip']):.1f} em {st.mean(len(j['equip']) for j in js):.1f} peças; mortes até tomar:",
          {c: round(st.mean(j["ouro"]["mortes_ate"].get(NOMES[c], j["mortes"]) for j in js), 2) for c in o})
    print("  mortes por jornada, mediana e todas:", st.median(j['mortes'] for j in js), sorted(j['mortes'] for j in js), "; maior espera sem ninguém cair:", sorted((j['espera'] for j in js), key=lambda e: -e[0])[:3])
    for j in js:
        if j["travou"]:
            print("  parou:", "no fim do tempo" if j["t"] >= float(a.limite) else "sem luta há 150 s", j["s"], j["t"], j["tomadas"], str(j["travou"])[:200])
    como = [m | {"s": j["s"]} for j in js for m in j.get("como_morreu", [])]
    if como:
        conta_ = lambda f: collections.Counter(f(m) for m in como).most_common()
        print("  morreu com:", dict(conta_(lambda m: ("campo" if m["onde"] == "campo" else m["onde"].split()[0]) + (", chefe" if m["chefe"] else ", elite" if m["elite"] else ", comuns"))), "; de vida cheia a zero, o mais rápido:", sorted(m["cheia_s"] for m in como)[:4])
        dano = collections.Counter()
        for m in como:
            for k, v in m["por"].items():
                dano[k] += v / max(sum(m["por"].values()), 1) / len(como) * 100
        print("  quem tirou a vida nos últimos 5 s:", ", ".join(f"{k} {v:.0f}%" for k, v in dano.most_common(10)))
        for m in como if a.detalhe else []:
            print("   ", m)
    arvore = sorted({n for j in js for n in j["arvore"]})
    vezes = {n: st.mean(j["valeram"].get(n, j["valeram"].get(n + ".usada", 0)) for j in js) for n in arvore}
    print("  árvore no fim, vezes que cada nó fez efeito por jornada:", ", ".join(f"{n} {v:.0f}" for n, v in vezes.items()))
    if contas["campo"]:
        print(f"  mortes no campo: {len(contas['campo'])}")
