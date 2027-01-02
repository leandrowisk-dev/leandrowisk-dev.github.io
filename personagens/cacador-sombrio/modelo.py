"""Caçador Sombrio: o modelo do jogo, em duas versões, com esqueleto.

    python3 modelo.py                          tudo: versão cheia e leve, `.glb` e `.fbx`
    python3 modelo.py --so peito --versao leve só refaz esse encaixe (os outros vêm da pasta de trabalho)
    python3 modelo.py --assa --pinta --exporta refaz UV e relevo, dá as cores simples e grava os ficheiros
    python3 modelo.py --pinta peito --exporta  só dá cor a esse encaixe, e grava

A pasta de trabalho fica fora do repositório: variável CACADOR_TRAB, ou a pasta temporária do sistema.
"""
import argparse
import pickle
import time

import esqueleto as E
import montar
import parte
from esqueleto import TRAB

ENCAIXES = ("corpo", "peito", "capa", "bracos", "pernas", "pes")
NOME = {"cheia": "cacador-sombrio", "leve": "cacador-sombrio_leve"}
VISTAS = ("descanso", "desenho", "corrida_e", "corrida_d", "agachado", "braco_0", "braco_140", "braco_d_0", "braco_d_140", "arco", "vira_e", "vira_d")


def faz(q, e, versao):
    import bpy
    import pecas_cacador
    parte.LEVE[0] = versao == "leve"
    bpy.ops.wm.read_factory_settings(use_empty=True)
    e.roupa = None
    ps = pecas_cacador.TODAS[q](e)
    n = montar.limpa_escondidos(ps, e, q, VISTAS)
    ps = [p for p in ps if len(p.F)]
    for p in ps:
        p.fina = p.fina and tuple(x.astype("f4") for x in p.fina)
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
    """Com `pintura.py` na pasta, pinta o setor de materiais; sem ela, ficam as cores simples por peça. A mesma função: pinta(partes, mapas, todas)."""
    import importlib.util
    f = E.AQUI / ("pintura.py" if (E.AQUI / "pintura.py").exists() else "cores_simples.py")
    espec = importlib.util.spec_from_file_location("tinta_do_cacador", f)   # pelo caminho: há outro `pintura` nas ferramentas do estúdio
    tinta = importlib.util.module_from_spec(espec)
    espec.loader.exec_module(tinta)
    for q in quais:
        ps, m, _ = ler(q + "_assada", versao)
        guarda(q + "_pintada", versao, tinta.pinta(ps, m, tudo(versao)))
        print(f"[{versao}/{q}] com cor", flush=True)


def zonas(versao):
    """O mapa de zonas do atlas: uma cor chapada por peça, com os nomes num `.json`. É a planta para quem pinta."""
    import colorsys
    import json
    import numpy as np
    import planta
    from PIL import Image
    k = 1 if versao == "cheia" else 2
    X = np.zeros((2048 // k, 2048 // k, 3), np.uint8)
    lista, n = {}, 0
    for q in ENCAIXES:
        ps, m, med = ler(q + "_assada", versao)
        x0, y0 = (c // k for c in planta.LUGAR[q])
        z = m["zona"][::2, ::2]
        da = {p.nome: p for p in ps}
        for i, nome in enumerate(m["zonas"]):
            c = tuple(int(255 * v + .5) for v in colorsys.hsv_to_rgb(n * .381966 % 1, (.55, .85, .7)[n % 3], (.95, .7, .5)[n // 3 % 3]))
            n += 1
            w = z == i + 1
            X[y0:y0 + z.shape[0], x0:x0 + z.shape[1]][w] = c
            y, x = np.nonzero(w)
            lista[nome] = dict(cor="#%02X%02X%02X" % c, encaixe=q, materia=da[nome].cor, caixa_px=[int(v) for v in (x.min() + x0, y.min() + y0, x.max() + x0 + 1, y.max() + y0 + 1)] if len(x) else None,
                               tambem=[p.nome for p in ps if p.par == nome])
    pasta = E.AQUI / "pintura"
    pasta.mkdir(exist_ok=True)
    f = "" if versao == "cheia" else "_leve"
    Image.fromarray(X).save(pasta / f"zonas{f}.png", optimize=True)
    (pasta / f"zonas{f}.json").write_text("{\n" + ",\n".join(f'  "{a}": {json.dumps(b, ensure_ascii=False)}' for a, b in lista.items()) + "\n}\n")
    print(f"[{versao}] {n} zonas", flush=True)


def exporta(e, versao):
    import exporta as X
    vest = {q: ler(q + "_assada", versao)[0] for q in ENCAIXES}
    pint = {q: ler(q + "_pintada", versao) for q in ENCAIXES}
    n, o = X.grava_vestido(vest, pint, versao, NOME[versao], e)
    print(f"{NOME[versao]}: {n} triângulos, {o} ossos", flush=True)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--so", nargs="*")
    a.add_argument("--versao", nargs="*", default=("cheia", "leve"))
    a.add_argument("--assa", nargs="*")
    a.add_argument("--pinta", nargs="*", help="dá cor (sem nomes: tudo)")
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
        if v.so:
            print(ver, "total", sum(len(p.F) for q in ENCAIXES if (TRAB / ver / f"{q}.pkl").exists() for p in ler(q, ver)), flush=True)
        if v.assa is not None:
            assa(ver, v.assa or ENCAIXES)
            zonas(ver)
        if v.pinta is not None:
            pinta(ver, v.pinta or ENCAIXES)
        if v.exporta:
            exporta(e, ver)


if __name__ == "__main__":
    main()
