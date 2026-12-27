"""
Refaz o que a prova da horda usa do jogo e não guarda no git.

Uso:
    python3 jogos/vilar-do-ermo/horda/trazer.py            # copia, importa e assa
    python3 jogos/vilar-do-ermo/horda/trazer.py --so-assar

Os scripts, dados e texturas vêm de um commit fixo (a obra ao lado não estraga a medida); os modelos leves vêm de
`projeto/elenco/`, que também não está no git (refaz-se com `estudio-jogos/importar_personagem.py`).
Só lê o jogo: nunca escreve fora de `horda/`.
"""

import argparse
import io
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile

AQUI = pathlib.Path(__file__).resolve().parent
JOGO = AQUI.parent
RAIZ = JOGO.parents[1]
PROJETO = AQUI / "projeto"
sys.path.insert(0, str(RAIZ / "estudio-jogos"))
import comum  # noqa: E402

COMMIT = "763c3f3"
PASTAS = ["nucleo", "jogo", "mundo", "arte", "dados", "interface", "sons"]
GENTE = ["estevao-gil", "constanca-gil", "martim-peres", "maria-afonso", "sancha-rodrigues", "domingos-vasques", "lacaio-do-ermo"]
# Aprovados que o jogo ainda não usa: lidos do ramo do Estúdio de Personagens, sem trocar de ramo.
RAMO_COMMIT = "34dd7de"
# Malhas de horda feitas à mão (personagens/camponeses/horda.md): entram como vieram, sem redução.
HORDA_COMMIT = "3d9eff7"
A_MAO = ["sancha-rodrigues", "pero-anes", "afonso-pires", "martim-peres"]
DO_RAMO = ["afonso-pires", "catarina-esteves", "guiomar-nunes", "pero-anes", "lobo"]


def trazer() -> None:
    for p in PASTAS + ["elenco"]:
        shutil.rmtree(PROJETO / p, ignore_errors=True)
    de = f"jogos/{JOGO.name}/projeto"
    tar = subprocess.run(["git", "-C", str(RAIZ), "archive", COMMIT, *[f"{de}/{p}" for p in PASTAS]], check=True, stdout=subprocess.PIPE).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        for m in t.getmembers():
            if m.isfile() and not m.name.endswith(".uid"):
                para = PROJETO / pathlib.Path(m.name).relative_to(de)
                para.parent.mkdir(parents=True, exist_ok=True)
                para.write_bytes(t.extractfile(m).read())
    elenco = JOGO / "projeto/elenco"
    querem = [f for s in GENTE for f in (elenco / s).glob("*_leve.glb")]
    querem += [elenco / "venancio-cardo/corpo.glb", *(elenco / "venancio-cardo").glob("*_t0.glb"), *(elenco / "venancio-cardo").glob("*_t1.glb"),
              *(elenco / "venancio-cardo").glob("frasco_vida*.glb")]
    for f in querem:
        para = PROJETO / "elenco" / f.relative_to(elenco)
        para.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, para)
        shutil.copyfile(f"{f}.import", f"{para}.import")
    modelo = (elenco / "estevao-gil/estevao-gil_leve.glb.import").read_text(encoding="utf-8")
    for s in DO_RAMO:
        para = PROJETO / f"elenco/{s}/{s}_leve.glb"
        para.parent.mkdir(parents=True, exist_ok=True)
        para.write_bytes(subprocess.run(["git", "-C", str(RAIZ), "show", f"{RAMO_COMMIT}:personagens/{s}/{s}_leve.glb"], check=True, stdout=subprocess.PIPE).stdout)
        texto = re.sub(r'^(uid|path)=.*\n', "", modelo, flags=re.M).split("[deps]")
        para.with_name(para.name + ".import").write_text(texto[0] + "[params]" + texto[1].split("[params]")[1], encoding="utf-8")
    trazer_a_mao()
    print(f"trazido do commit {COMMIT}: {len(querem)} modelos")


def trazer_a_mao() -> None:
    """Fora de `elenco/`: só `cozer.py` as lê, a Godot não precisa de as importar."""
    for s in A_MAO:
        para = PROJETO / f"assado/bruto/{s}_horda.glb"
        para.parent.mkdir(parents=True, exist_ok=True)
        para.write_bytes(subprocess.run(["git", "-C", str(RAIZ), "show", f"{HORDA_COMMIT}:personagens/{s}/{s}_horda.glb"], check=True, stdout=subprocess.PIPE).stdout)
    (PROJETO / "assado/bruto/.gdignore").touch()


def godot(nome: str, *args: str, limite: int = 900, tela: bool = False) -> None:
    codigo, texto = comum.rodar_godot(["--path", PROJETO, *args], AQUI / f"medidas/{nome}.log", limite, tela=tela)
    erros = comum.erros_de(texto)
    print(f"{nome}: código {codigo}", *[l for l in texto.splitlines() if l.startswith("ASSADO")], *erros[:20], sep="\n  ")
    if codigo or erros:
        sys.exit(1)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--so-assar", action="store_true")
    p.add_argument("--so-a-mao", action="store_true", help="só volta a trazer e gravar as malhas de horda feitas à mão")
    a = p.parse_args()
    if a.so_a_mao:
        trazer_a_mao()
        subprocess.run([sys.executable, str(AQUI / "cozer.py"), "--a-mao"], check=True)
        godot("assar", "--headless", "--script", "res://horda/assar.gd")
        sys.exit(0)
    if not a.so_assar:
        trazer()
        comum.rodar_godot(["--headless", "--path", PROJETO, "--import"], AQUI / "medidas/importar-1.log", 900)
        godot("importar", "--headless", "--import")
    godot("reduzir", "--headless", "--script", "res://horda/assar.gd", "--", "--malhas")
    subprocess.run([sys.executable, str(AQUI / "cozer.py")], check=True)
    godot("assar", "--headless", "--script", "res://horda/assar.gd")
