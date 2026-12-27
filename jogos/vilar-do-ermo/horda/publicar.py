"""
Monta a página da prova para tocar no celular, nos mesmos pedaços .json que `estudio-jogos/exportar.py` faz para o jogo
(o host de páginas não serve .wasm nem .pck). `painel.py` só copia a pasta pronta: esta serve-lhe igual.

    python3 jogos/vilar-do-ermo/horda/publicar.py      # sai em horda/web/ (fora do git)

Só entra o que a prova usa: a pasta `assado/` tem as três reduções e a prova só carrega a de 1.500.
"""

import gzip
import json
import pathlib
import re
import shutil
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[2] / "estudio-jogos"))
import comum  # noqa: E402
from exportar import PEDACO, em_texto  # noqa: E402

BRUTO, WEB = AQUI / "web-bruto", AQUI / "web"
for p in (BRUTO, WEB):
    shutil.rmtree(p, ignore_errors=True)
    p.mkdir()
codigo, texto = comum.rodar_godot(["--headless", "--path", AQUI / "projeto", "--export-release", "Web", BRUTO / "index.html"], AQUI / "medidas/exportar.log", 500)
erros = comum.erros_de(texto)
if codigo or erros:
    raise SystemExit("EXPORTAÇÃO FALHOU\n  " + "\n  ".join([str(codigo), *erros[:10]]))
partes = {}
for nome in ("index.wasm", "index.pck"):
    dados = gzip.compress((BRUTO / nome).read_bytes(), 6, mtime=0)
    partes[nome] = []
    for i in range(0, len(dados), PEDACO):
        arq = f"{nome.split('.')[-1]}-{i // PEDACO:02d}.json"
        (WEB / arq).write_text(json.dumps({"n": len(dados[i:i + PEDACO]), "d": em_texto(dados[i:i + PEDACO])}))
        partes[nome].append(arq)
for js in BRUTO.glob("*.js"):
    shutil.copyfile(js, WEB / js.name)
config = re.search(r"GODOT_CONFIG\s*=\s*(\{.*?\});", (BRUTO / "index.html").read_text(encoding="utf-8"), re.S).group(1)
pagina = (comum.ESTUDIO / "web/index.html").read_text(encoding="utf-8")
(WEB / "index.html").write_text(pagina.replace("__TITULO__", "Prova da horda").replace("__PARTES__", json.dumps(partes)).replace("__CONFIG__", config), encoding="utf-8")
mb = sum(f.stat().st_size for f in WEB.iterdir()) / 1e6
print(f"{WEB}: {mb:.1f} MB em {len(list(WEB.iterdir()))} ficheiros; pck {(BRUTO / 'index.pck').stat().st_size / 1e6:.1f} MB")
sys.exit(int(mb > 50))
