"""Modelo 3D do lobo ibérico. Rodar: python3 personagens/lobo/modelo.py [cheia] [leve] [imagens]

A malha sai de `forma.py` (o corpo como campo), `malha.py` (anéis, pesos, peças) e do que serve a todos os caninos em `personagens/animais/`.
Sem argumentos faz tudo: exporta as duas versões, mede e tira as imagens."""
import json
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path[:0] = [str(RAIZ / "estudio"), str(RAIZ / "personagens"), str(RAIZ / "personagens" / "camponeses")]

import numpy as np  # noqa: E402

import blender_lib as bl  # noqa: E402
from animais import pelo as PL, saida  # noqa: E402
from lobo import malha, pintura  # noqa: E402


def normais(M):
    """Normal por canto: na pele, a da forma lisa; nas mechas, a da pele onde nascem; no resto, a da peça."""
    V, F, par = M["V"], M["F"], M["parte"]
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    Nv = np.zeros_like(V)
    for k in range(3):
        np.add.at(Nv, F[:, k], fn)
    Nv = PL.un(Nv)
    N = Nv[F]
    pele = np.isin(par, ["tronco", "cabeca", "queixo", "cauda"]) | np.char.startswith(par.astype(str), "braco_") | np.char.startswith(par.astype(str), "perna_")
    G = Nv.copy()
    q = np.unique(F[pele])
    G[q] = M["forma"].grad(V[q], 5.)
    G[q] = PL.un(np.where((G[q] * Nv[q]).sum(1, keepdims=True) > .25, G[q], Nv[q]))
    N[pele] = G[F[pele]]
    # rente ao chão a pata não vira para baixo, senão a frente dos dedos fica preta como um casco
    q = pele[:, None] & (V[F][:, :, 2] < 22) & (PL.un(fn)[:, 2] > -.8)[:, None]
    N[q] = PL.un(N[q] * [1, 1, 0] + [0, 0, .12])
    q = par == "ponta"
    P = M["forma"].encostar(V[F[q]].reshape(-1, 3), 4)
    N[q] = PL.un(M["forma"].grad(P, 6.).reshape(-1, 3, 3) * .92 + N[q] * .08)
    return N


def gerar(versao, design):
    """Constrói uma versão na cena. Devolve (objeto, esqueleto, M, medidas)."""
    d = design["versoes"][versao]
    cheia = versao == "cheia"
    M = malha.montar(cheia)
    px = d["atlas_px"]
    UV = saida.desdobrar(M, malha.DENS, malha.JUNTAS, 2.6 / px)
    N = normais(M)
    arm = saida.esqueleto(M["oss"], "lobo")
    ob = saida.malha(M, UV, N, arm, "corpo")
    TSN = saida.tangentes(ob)
    k = 1 if cheia else 2                                     # a leve pinta-se ao dobro e reduz-se
    cor, nr, orm, med = pintura.pintar(M, UV, TSN, N, px * k, design["cores_pintadas"], list(malha.JUNTAS))
    saida.vestir(ob, "lobo", PL.reduzir(cor, k), PL.reduzir(nr, k, True), PL.reduzir(orm, k))
    med |= dict(triangulos=len(M["F"]), vertices=len(M["V"]), ossos=len(arm.data.bones), influencias=int((M["W"] > 0).sum(1).max()), por_parte={str(a): int(b) for a, b in zip(*np.unique(M["parte"], return_counts=True))})
    return ob, arm, M, med


def principal(argv):
    design = json.loads((AQUI / "design.json").read_text(encoding="utf-8"))
    vs = [v for v in ("cheia", "leve") if v in argv] or ["cheia", "leve"]
    for v in vs:
        bl.preparar_cena()
        ob, arm, M, med = gerar(v, design)
        print(v, json.dumps(med, ensure_ascii=False))
        if "imagens" not in argv:
            saida.exportar(ob, arm, AQUI, "lobo" if v == "cheia" else "lobo_leve")
        from lobo import fotos
        fotos.tirar(ob, arm, M, v, AQUI)


if __name__ == "__main__":
    principal(sys.argv[1:])
