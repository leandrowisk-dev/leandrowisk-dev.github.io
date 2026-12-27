"""Modelo 3D do Cavaleiro da Morte (Mem Cerdeira), nas versões cheia e leve.

    python3 personagens/cavaleiro-da-morte/modelo.py                                  # tudo, do princípio
    python3 personagens/cavaleiro-da-morte/modelo.py --so peito --assa peito --exporta peito
    python3 personagens/cavaleiro-da-morte/modelo.py --exporta                        # só a pintura (tinta.py) e os ficheiros

Três passos, cada um guardado em `$CAVALEIRO_TRAB/<versão>/`: a forma (`--so`), UV e relevo (`--assa`), ficheiros (`--exporta`).
"""
import argparse
import os
import pathlib
import pickle
import sys
import tempfile
import time

AQUI = pathlib.Path(__file__).resolve().parent
TRAB = pathlib.Path(os.environ.get("CAVALEIRO_TRAB", pathlib.Path(tempfile.gettempdir()) / "cavaleiro-da-morte"))
os.environ.setdefault("LACAIO_CACHE", str(TRAB / "cache"))
sys.path.insert(0, str(AQUI))

import esqueleto as E  # noqa: E402  (põe os módulos do conceito no caminho)
import numpy as np  # noqa: E402

ENCAIXES = ("corpo", "cabeca", "peito", "bracos", "pernas", "pes", "manta")
BASES = ("peito_t0", "bracos_t0", "pernas_t0", "pes_t0")
VER = ("descanso", "desenho", "agachar", "ao_alto", "duas_maos", "corrida")


def faz(nome, e, versao):
    import comum
    import montar
    import peca_base
    import peca_bracos
    import peca_corpo
    import peca_peito
    import peca_pernas
    comum.LEVE[0] = versao == "leve"
    if nome == "manta":                                               # cai por cima do que já está vestido
        ps = [p for q in ("corpo", "peito", "pernas") for p in ler(q, "cheia") if p.nome.split("_")[0] not in ("ombreira", "crina", "topete", "crista", "cranio", "queixada", "goela")]
        V = np.vstack([montar.deforma(p, {o: np.eye(4) for o in p.W}) for p in ps] + [p.V[p.F].mean(1) for p in ps] + [(p.V[p.F[:, 0]] + p.V[p.F[:, 1]]) / 2 for p in ps])
        return [peca_peito.manta(e, V[V[:, 1] > -.12], *((66, .095, 8) if versao == "leve" else ()))]
    fn = {"corpo": peca_corpo.corpo, "cabeca": peca_corpo.cabeca, "peito": peca_peito.peito, "bracos": peca_bracos.bracos, "pernas": peca_pernas.pernas, "pes": peca_pernas.pes,
          "peito_t0": peca_base.peito, "bracos_t0": peca_base.bracos, "pernas_t0": peca_base.pernas, "pes_t0": peca_base.pes}[nome]
    ps = fn(e)
    if nome.split("_")[0] in montar.PARTILHA:
        montar.iguala_lados(ps)
    n = montar.limpa_escondidos(ps, e, nome.split("_")[0], VER)
    print(f"[{nome}] {n} triângulos nunca vistos, tirados")
    return ps


def ler(nome, versao="cheia"):
    with open(TRAB / versao / f"{nome}.pkl", "rb") as f:
        return pickle.load(f)


def tudo(versao="cheia", vazios=()):
    """Todas as partes; `vazios` = encaixes que mostram a peça de base (a cabeça vazia não mostra nada)."""
    out = []
    for q in ENCAIXES:
        v = "peito" if q == "manta" else q
        if v not in vazios:
            out += ler(q, versao)
        elif q + "_t0" in BASES:
            out += ler(q + "_t0", versao)
    return out


def conta(partes):
    out = {}
    for p in partes:
        out.setdefault(p.encaixe, {})[p.nome] = len(p.F)
    return out


def encaixe(q, versao):
    """As partes de uma peça que troca. A manta vai com o peito."""
    return ler(q, versao) + (ler("manta", versao) if q == "peito" else [])


PECAS = ("corpo", "cabeca", "peito", "bracos", "pernas", "pes") + BASES


def assa(e, versao, quais):
    """UV e relevo de cada peça -> `<peça>_assada.pkl` (partes com UV, mapas)."""
    import bpy
    import planta
    import peca_corpo
    import relevo
    eixo = peca_corpo.Cranio(e).M.T
    for q in quais:
        t = time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        ps = encaixe(q, versao)
        for p in ps:
            p.eixo = eixo / np.linalg.norm(eixo, axis=1, keepdims=True)
        med = planta.arruma(ps, q.split("_")[0], versao)
        m = relevo.assa(ps, [] if q == "corpo" else ler("corpo", versao), q, versao)
        with open(TRAB / versao / f"{q}_assada.pkl", "wb") as f:
            pickle.dump((ps, m, med), f)
        print(f"[{versao}/{q}] UV cheio {med['cheio']:.2f}, {med['ilhas']} ilhas, {time.time() - t:.0f} s", flush=True)


def assada(q, versao):
    with open(TRAB / versao / f"{q}_assada.pkl", "rb") as f:
        return pickle.load(f)


NOME = {"cheia": "cavaleiro-da-morte", "leve": "cavaleiro-da-morte_leve"}


def exporta(e, versao, quais=PECAS):
    """Peças soltas (`pecas/`, `pecas_leve/`), máscaras e o ficheiro vestido (`.glb` e `.fbx`)."""
    import exporta as X
    import tinta
    from PIL import Image
    pasta, masc = AQUI / ("pecas" if versao == "cheia" else "pecas_leve"), AQUI / "mascaras" / versao
    masc.mkdir(parents=True, exist_ok=True)
    vest, pint = {}, {}
    for q in PECAS:
        ps, m, _ = assada(q, versao)
        b = q.split("_")[0]
        nome = q if q == "corpo" or q.endswith("_t0") else q + "_t1"
        im = tinta.pinta(m, b, versao)
        if q in quais:
            X.grava_peca(ps, im, nome, pasta / f"{nome}.glb", e)
            pal = np.vstack([(20, 20, 20)] + [(tinta.rgb(tinta.COR[n]) * 255).astype(int) for n in X.IDS[1:]]).astype(np.uint8)
            x = Image.fromarray(m["id"], "P")
            x.putpalette(pal.ravel().tolist())
            x.save(masc / f"{nome}_ids.png", optimize=True)
        if q not in BASES:
            vest[b], pint[b] = ps, im
    n, o = X.grava_vestido(vest, pint, versao, NOME[versao], e)
    print(f"{NOME[versao]}: {n} triângulos, {o} ossos", flush=True)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--so", nargs="*", default=ENCAIXES + BASES)
    a.add_argument("--versao", nargs="*", default=("cheia", "leve"))
    a.add_argument("--assa", nargs="*", help="refaz UV e relevo (sem nomes: tudo)")
    a.add_argument("--exporta", nargs="*", help="grava os ficheiros (com nomes: só essas peças soltas, e os vestidos)")
    a = a.parse_args()
    if len(sys.argv) == 1:                                            # sem argumentos: tudo
        a.assa, a.exporta = [], []
    elif "--so" not in sys.argv:
        a.so = ()
    TRAB.mkdir(parents=True, exist_ok=True)
    e = E.Esqueleto()
    for v in a.versao:
        (TRAB / v).mkdir(exist_ok=True)
        for q in ENCAIXES + BASES:
            if q in a.so or not (TRAB / v / f"{q}.pkl").exists():
                t = time.time()
                ps = faz(q, e, v)
                with open(TRAB / v / f"{q}.pkl", "wb") as f:
                    pickle.dump(ps, f)
                print(f"[{v}/{q}] {sum(len(p.F) for p in ps)} triângulos em {time.time() - t:.0f} s", flush=True)
        t = conta(tudo(v))
        for q, d in t.items():
            print(v, q, sum(d.values()), d)
        print(v, "total", sum(sum(d.values()) for d in t.values()), "| bases", {q: sum(len(p.F) for p in ler(q, v)) for q in BASES})
        if a.assa is not None:
            assa(e, v, a.assa or PECAS)
        if a.exporta is not None:
            exporta(e, v, a.exporta or PECAS)


if __name__ == "__main__":
    main()
