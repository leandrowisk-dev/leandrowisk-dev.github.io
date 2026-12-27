"""
Mede a horda e junta as tabelas.

    python3 jogos/vilar-do-ermo/horda/medir.py regra [--vezes 2]      # sem tela: cabeça, tropa, ossos (CPU desta máquina)
    python3 jogos/vilar-do-ermo/horda/medir.py web [--freio 4]        # Chromium: desenhos, triângulos, programas, linha principal
    python3 jogos/vilar-do-ermo/horda/medir.py tabela

Mesmo número de quadros e mesma semente em todos. Cada número é o quadro do meio (a máquina é partilhada).
"""

import argparse
import json
import os
import pathlib
import statistics
import subprocess
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[2] / "estudio-jogos"))
import comum  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("o_que", choices=["regra", "web", "tabela"])
p.add_argument("--vezes", type=int, default=2)
p.add_argument("--quadros", type=int, default=300)
p.add_argument("--freio", type=int, default=1)
p.add_argument("--casos", default="")
p.add_argument("--nome", default="")
p.add_argument("--pagina", default=str(AQUI / "web"))
a = p.parse_args()
MED = AQUI / "medidas"
MED.mkdir(exist_ok=True)

if a.o_que == "regra":
    casos = a.casos or ",".join(f"{c}:{n}" for c in ("multidao", "esqueletos", "hoje") for n in (10, 14, 20, 24, 40, 60, 100))
    _, texto = comum.rodar_godot(["--headless", "--path", AQUI / "projeto", "--fixed-fps", 30, "--", f"medir={casos}", f"quadros={a.quadros}", f"vezes={a.vezes}"], MED / "regra.log", 560)
    linhas = [json.loads(l[7:]) for l in texto.splitlines() if l.startswith("MEDIDA ")]
    (MED / f"regra{a.nome}.json").write_text(json.dumps(linhas, indent=0))
    print(len(linhas), "medidas", *comum.erros_de(texto)[:5], sep="\n")
elif a.o_que == "web":
    pagina = pathlib.Path(a.pagina)
    if not (pagina / "index.html").exists():
        pagina.mkdir(parents=True, exist_ok=True)
        print(comum.erros_de(comum.rodar_godot(["--headless", "--path", AQUI / "projeto", "--export-release", "Web", pagina / "index.html"], MED / "exportar.log", 500)[1]))
    casos = a.casos or "multidao:14,multidao:24,multidao:40,multidao:60,multidao:100"
    env = {**os.environ, "NODE_PATH": os.environ.get("NODE_PATH") or subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()}
    subprocess.run(["node", str(AQUI / "medir_web.js"), str(pagina), str(MED / f"web{a.nome}.json"), f"medir={casos}&quadros={a.quadros}&vezes={a.vezes}", "320", "148", "", "0", str(a.freio)], env=env, check=True)
else:
    for arq in sorted(MED.glob("*.json")):
        d = json.loads(arq.read_text())
        ms = d["medidas"] if isinstance(d, dict) else d
        print(f"\n{arq.name}  freio {d.get('freio') if isinstance(d, dict) else '-'}")
        print(f"{'caso':<16}{'de pé':>6}{'cabeça':>8}{'escrita':>8}{'ossos':>8}{'tropa':>7}{'quadro':>8}{'gl cpu':>8}{'js meio':>8}{'desenhos':>9}{'mil tri':>8}{'vídeo':>7}{'prog':>5}   (cada rodada do quadro)")
        for caso in dict.fromkeys(m["caso"] for m in ms):
            q = [m for m in ms if m["caso"] == caso]
            f = lambda k: statistics.median(m[k][1] for m in q)
            js = [m["js"] for m in q if "js" in m]
            print(f"{caso:<16}{statistics.mean(m['de_pe'] for m in q):>6.0f}{f('cabeca'):>8.2f}{f('desenho'):>8.2f}{f('ossos'):>8.2f}{f('tropa'):>7.2f}{f('quadro'):>8.2f}{f('render_cpu'):>8.2f}"
                  f"{statistics.median(j['meio'] for j in js) if js else 0:>8.1f}{max(m['desenhos'] for m in q):>9}{max(m['triangulos'] for m in q) / 1000:>8.0f}{max(m['video_mb'] for m in q):>7.0f}{sum(j['programas'] for j in js):>5}   {[m['quadro'][1] for m in q]} {[j['meio'] for j in js]}")
