"""
Mede as travadas de primeira vez na página exportada: cada coisa do jogo é feita duas vezes no Chromium
e comparamos o quadro mais demorado da primeira com o da segunda.

Uso:
    python3 jogos/vilar-do-ermo/medir_primeiro_uso.py [--nome depois] [--projeto outra/copia] [--so vila,venancio]
    python3 jogos/vilar-do-ermo/medir_primeiro_uso.py --comparar antes,depois

Trabalha numa cópia (saida/<jogo>/primeiro-uso/<nome>/), com testes/primeiros_usos.gd como autoload: o jogo publicado
não leva nada disto. O desenho aqui é feito pelo processador: valem a comparação e a conta de programas
(sombreadores) montados durante o jogo, que é a mesma em qualquer aparelho; os milissegundos do celular são outros.
"""

import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio-jogos"))
import comum  # noqa: E402
import exportar  # noqa: E402
import testar  # noqa: E402

PASTA = comum.SAIDA / AQUI.name / "primeiro-uso"
p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--nome", default="agora")
p.add_argument("--projeto", type=pathlib.Path, default=AQUI / "projeto")
p.add_argument("--so", default="", help="partes: golpe_no_ar,varre (as armas que varrem),vila,venancio,exercito,builds,novas,oficio,pecas,telas,defesas,cidades,paisagens,lugares,avisos,eventos,elites,sons,memoria; placa (quantos desenhos chegam à placa); covas (o lugar mais cheio); vale (cada lugar e povoação com 40 vivos); retratos (fotos de perto e com cada nitidez, para comparar duas páginas); ou jogando (o piloto numa partida de verdade); nos_lugares (o mesmo, fazendo as atividades do campo); ou nada (só a abertura)")
p.add_argument("--uma-vez", action="store_true", help="mostra também o que só se mede uma vez (eventos)")
p.add_argument("--limite", type=int, default=560)
p.add_argument("--sem-exportar", action="store_true", help="usa a página já exportada com este nome")
p.add_argument("--rodada", default="", help="-2, -3: guarda à parte, para medir as partes em vezes separadas")
p.add_argument("--comparar", default="")
a = p.parse_args()


def exportar_copia(nome):
    copia = PASTA / nome / "projeto"
    shutil.rmtree(PASTA / nome, ignore_errors=True)
    shutil.copytree(a.projeto, copia)
    shutil.copyfile(AQUI / "projeto/testes/primeiros_usos.gd", copia / "testes/primeiros_usos.gd")
    for arq, de, para in [("project.godot", "\n[debug]", 'Medida="*res://testes/primeiros_usos.gd"\n\n[debug]'),
                          ("export_presets.cfg", 'exclude_filter="testes/*,', 'exclude_filter="')]:
        texto = (copia / arq).read_text(encoding="utf-8")
        assert de in texto, f"{arq}: não achei {de!r}"
        (copia / arq).write_text(texto.replace(de, para, 1), encoding="utf-8")
    # o exportador do estúdio trabalha por nome de jogo: aqui ele recebe esta cópia
    exportar.projeto = testar.projeto = lambda _jogo: copia
    exportar.SAIDA = testar.SAIDA = PASTA
    exportar.importar = lambda _jogo: comum.erros_de(comum.rodar_godot(["--headless", "--path", copia, "--import"], PASTA / nome / "importar.log", 600)[1])
    exportar.exportar(nome)


def escolher_partes(nome):
    pagina = PASTA / nome / "web/index.html"
    novos = json.dumps(["--", f"--so={a.so}"] if a.so else [])
    pagina.write_text(re.sub(r'"args":\s*\[[^\]]*\]', f'"args":{novos}', pagina.read_text(encoding="utf-8")), encoding="utf-8")


def ler(nome):
    """Junta as rodadas deste nome: `antes`, e também `antes-2`, se as partes foram medidas em vezes separadas."""
    tudo = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(PASTA.glob(f"{nome}*.json"), key=lambda f: len(f.stem)) if re.fullmatch(rf"{re.escape(nome)}(-\d+)?", f.stem)]
    return {**tudo[0], "medidas": sum((r["medidas"] for r in tudo), []), "erros": sum((r["erros"] for r in tudo), [])}


def por_nome(r):
    d = {}
    for m in r["medidas"]:
        d.setdefault(m["o_que"], {}).setdefault(m["vez"], {**m["js"], "quadro": m["pior_ms"]})
    return d


def tabela(nome):
    r = ler(nome)
    print(f"{nome}: abertura pronta em {r['abriu_s']:.1f} s, com {r['programas_ao_abrir']} programas montados  {r.get('aqueceu', '')}")
    print(f"{'pior quadro, em ms':<36}  1ª vez  2ª vez  programas na 1ª e na 2ª")
    for o_que, v in por_nome(r).items():
        if 1 in v and 2 in v:
            print(f"{o_que:<36} {v[1]['quadro']:>7.0f} {v[2]['quadro']:>7.0f}  {v[1]['soma']['programas']:>4} {v[2]['soma']['programas']:>4}")
        elif 1 in v and (v[1]["soma"]["programas"] or a.uma_vez):
            print(f"{o_que:<36} {v[1]['quadro']:>7.0f}       -  {v[1]['soma']['programas']:>4}")
    if {"placa", "covas", "vale"} & set(a.so.split(",")):
        for m in r["medidas"]:
            print(f"{m['o_que']:<40} {m['js']['desenhos']:>4} desenhos na placa, {m['js']['triangulos']:>7} triângulos, mais {m['js']['ossos']} malhas com ossos dobradas")
    print(f"programas montados durante o jogo: {sum(m['js']['soma']['programas'] for m in r['medidas'])}")


if a.comparar:
    antes, depois = (por_nome(ler(n)) for n in a.comparar.split(","))
    print(f"{'pior quadro, em ms':<36} antes: 1ª    2ª   depois: 1ª    2ª   programas antes/depois")
    for o_que, x in antes.items():
        y = depois.get(o_que, {})
        if {1, 2} <= x.keys() and {1, 2} <= y.keys():
            print(f"{o_que:<36} {x[1]['quadro']:>9.0f} {x[2]['quadro']:>5.0f} {y[1]['quadro']:>12.0f} {y[2]['quadro']:>5.0f}   {x[1]['soma']['programas'] + x[2]['soma']['programas']:>4} / {y[1]['soma']['programas'] + y[2]['soma']['programas']}")
    sys.exit()

if not a.sem_exportar:
    exportar_copia(a.nome)
escolher_partes(a.nome)
subprocess.run(["node", str(AQUI / "medir_primeiro_uso.js"), str(PASTA / a.nome / "web"), str(PASTA / f"{a.nome}{a.rodada}.json"), str(a.limite), *([str(PASTA / f"{a.nome}{a.rodada}-foto")] if {"placa", "retratos"} & set(a.so.split(",")) else [])], check=True, cwd=AQUI)
tabela(a.nome)
erros = [e for e in dict.fromkeys(ler(a.nome)["erros"]) if "GL Driver Message" not in e]
print(*[f"ERRO {e[:300]}" for e in erros], sep="\n")
sys.exit(bool(erros))
