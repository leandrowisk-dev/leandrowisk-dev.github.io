"""Bruxa do Fogo: o modelo do jogo, em duas versões, por peças que trocam.

    python3 modelo.py                          tudo: versão cheia e leve, `.glb` e `.fbx`, vestidas e em peças
    python3 modelo.py --so peito --versao leve só refaz essa peça (as outras vêm da pasta de trabalho)
    python3 modelo.py --assa --pinta --exporta refaz UV e relevo, pinta e grava os ficheiros
    python3 modelo.py --pinta peito --exporta  só pinta essa peça, e grava

A pasta de trabalho fica fora do repositório: variável BRUXA_TRAB, ou a pasta temporária do sistema.
"""
import argparse
import os
import pathlib
import pickle
import sys
import tempfile
import time

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import esqueleto as E  # noqa: E402
import montar  # noqa: E402
import parte  # noqa: E402

ENCAIXES = ("corpo", "peito", "bracos", "pernas", "pes")
NOME = {"cheia": "bruxa-do-fogo", "leve": "bruxa-do-fogo_leve"}
TRAB = pathlib.Path(os.environ.get("BRUXA_TRAB") or pathlib.Path(tempfile.gettempdir()) / "bruxa_trab")
VISTAS = ("descanso", "desenho", "passada", "passada_e", "vira_baixa_e", "vira_baixa_d", "braco_0", "braco_140")


def faz(q, e, versao):
    import bpy
    import pecas_bruxa
    parte.LEVE[0] = versao == "leve"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ps = pecas_bruxa.TODAS[q](e)
    n = montar.limpa_escondidos(ps, e, q, VISTAS)
    ps = [p for p in ps if len(p.F)]
    for p in ps:                                                      # a forma fina volta a pedir-se pelo nome: não se guarda
        p.fina = p.fina and (p.fina[0].astype("f4"), p.fina[1].astype("f4"))
    print(f"[{versao}/{q}] {n} faces que nunca se veem", flush=True)
    return ps


def guarda(nome, versao, x):
    (TRAB / versao).mkdir(parents=True, exist_ok=True)
    with open(TRAB / versao / f"{nome}.pkl", "wb") as f:
        pickle.dump(x, f)


def ler(nome, versao):
    with open(TRAB / versao / f"{nome}.pkl", "rb") as f:
        return pickle.load(f)


def tudo(versao):
    return [p for q in ENCAIXES for p in ler(q, versao)]


def assa(versao, quais):
    import bpy
    import planta
    import relevo
    for q in quais:
        t = time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        ps = ler(q, versao)
        med = planta.arruma(ps, q, versao)
        m = relevo.assa(ps, q, versao)
        guarda(q + "_assada", versao, (ps, m, med))
        print(f"[{versao}/{q}] UV cheio {med['cheio']:.2f}, {med['ilhas']} ilhas, px/m {med['px_por_metro']}, {time.time() - t:.0f} s", flush=True)


def pinta(versao, quais):
    """Pinta os encaixes pedidos e guarda as imagens na pasta de trabalho."""
    import superficie
    import tinta
    for q in quais:
        t = time.time()
        ps, m, _ = ler(q + "_assada", versao)
        guarda(q + "_pintada", versao, tinta.pinta(m, superficie.mapas(ps, m, q, versao, tudo(versao), TRAB), q, versao))
        print(f"[{versao}/{q}] pintada, {time.time() - t:.0f} s", flush=True)


def exporta(e, versao, pecas=True):
    import exporta as X
    pasta = AQUI / ("pecas" if versao == "cheia" else "pecas_leve")
    vest, pint = {}, {}
    for q in ENCAIXES:
        vest[q], pint[q] = ler(q + "_assada", versao)[0], ler(q + "_pintada", versao)
        nome = q if q == "corpo" else q + "_t1"
        if pecas:
            X.grava_peca(vest[q], pint[q], nome, pasta / f"{nome}.glb", e)
    n, o = X.grava_vestido(vest, pint, versao, NOME[versao], e)
    print(f"{NOME[versao]}: {n} triângulos, {o} ossos", flush=True)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--so", nargs="*")
    a.add_argument("--versao", nargs="*", default=("cheia", "leve"))
    a.add_argument("--assa", nargs="*")
    a.add_argument("--pinta", nargs="*", help="pinta (sem nomes: tudo)")
    a.add_argument("--exporta", action="store_true")
    v = a.parse_args()
    if v.so is None and v.assa is None and v.pinta is None and not v.exporta:
        v.so, v.assa, v.pinta, v.exporta = ENCAIXES, [], [], True
    e = E.Esqueleto()
    for ver in v.versao:
        for q in v.so if v.so else ():
            t = time.time()
            ps = faz(q, e, ver)
            guarda(q, ver, ps)
            c = {}
            for p in ps:
                k = p.nome.rstrip("_ED0123456789")
                c[k] = c.get(k, 0) + len(p.F)
            print(f"[{ver}/{q}] {sum(c.values())} triângulos {c}, {time.time() - t:.0f} s", flush=True)
        print(ver, "total", sum(len(p.F) for q in ENCAIXES if (TRAB / ver / f"{q}.pkl").exists() for p in ler(q, ver)), flush=True)
        if v.assa is not None:
            assa(ver, v.assa or ENCAIXES)
        if v.pinta is not None:
            pinta(ver, v.pinta or ENCAIXES)
        if v.exporta:
            exporta(e, ver)


if __name__ == "__main__":
    main()
