"""Varinha do Venâncio: guarda, andar e correr com a pega de punho fechado, e os golpes wand_1 (estocada) e wand_2 (revés). Não abre o Blender.

    python3 golpes_varinha.py [--de acoes/venancio_acoes.glb] [--saida acoes/venancio_acoes.glb] [--terco]

Dos ciclos `*_light-loop` troca só o braço direito, do ombro à mão, e os dedos: o resto do corpo é o de `acoes_novas.py`, que chama isto no fim quando os refaz.
As outras ações passam intactas. O motor é `estudio/varinha.py`; a pega está em `varinha_pega.json` (de `estudio/pega_varinha.py`) e tem de ser a do kits/varinha.py."""
import argparse
import json
import math
import pathlib
import sys

import numpy as np

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
import varinha as V  # noqa: E402
from varinha import A  # noqa: E402

CORPO, ACOES = AQUI / "kits" / "glb" / "corpo.glb", AQUI / "acoes" / "venancio_acoes.glb"
GUARDA = dict(punho=(-.335, -.445, 1.235), polo=(-.55, .45, -.70), vara=(.02, -.82, .56), dorso=(-.80, .12, .58))
ARMAR, CRUZA, RODA = (-.405, -.13, 1.535), (.0, -.405, 1.235), .85
MANGA = 20.                                                            # graus; 12 chegam na saia, 20 na capa do Manto de Finados a correr
#                pende  rigidez  ar  comprimento  máximo
SOLTOS = {"sec_rosario": (True, 70, 7, .22, 32), "sec_cranio": (True, 70, 6, .15, 26), "sec_corrente": (True, 90, 8, .20, 14), "sec_livro": (True, 90, 9, .25, 12), "sec_fita": (True, 60, 5, .25, 30),
          "sec_campainha": (True, 80, 6, .15, 26), "sec_matraca": (True, 80, 6, .15, 26), "sec_capa": (False, 150, 13, .30, 14), "sec_ombro": (False, 260, 20, .20, 7), "sec_barra": (False, 95, 11, .45, 8)}


def pega():
    return V.Pega(json.loads((AQUI / "varinha_pega.json").read_text()))


def afasta(p, q):
    """O braço esquerdo um pouco para fora durante os golpes: a manga pendente roçava a saia e, atrás, a capa do Manto de Finados. Nas pontas é zero."""
    x = float(V.suave(0, 1.2, q) * (1 - V.suave(16, 21, q)))
    p.gira("LeftArm", V.giro(V.unit((p.R["Spine2"] @ A(0, -1, 0)) * A(1, 1, 0)), MANGA * x))
    return p


def solta_terco(P):
    """Na corrida o fio do terço entrava na saia do quadro 15 ao 1: balança mais para a frente e um pouco para fora nessa altura do passo."""
    n = len(P) - 1
    for q, p in enumerate(P):
        x, f = abs((q - 18.5 + n / 2) % n - n / 2), V.unit((p.R["Spine2"] @ A(0, -1, 0)) * A(1, 1, 0))
        p.gira("sec_rosario_1", V.giro(np.cross(V.Z, f), 26 * float(1 - V.suave(4, 9, x))) @ V.giro(f, 12 * float(1 - V.suave(0, 5, x))))
    return P


def acoes(de=ACOES, terco=False):
    """{ação: poses, uma por quadro}"""
    c, g = V.Corpo.do_glb(CORPO), pega()
    parado = V.poses_do_glb(c, de, "idle_light-loop")
    k = dict(GUARDA, punho=A(*GUARDA["punho"]) - parado[0].p["RightArm"])
    anda, corre = V.poses_do_glb(c, de, "walk_light-loop"), V.poses_do_glb(c, de, "run_light-loop")
    fa, fc = V.fase_do_passo(anda), V.fase_do_passo(corre)
    onda = lambda f, f0: math.cos(2 * math.pi * (f - f0 - .05))  # noqa: E731
    r = {"idle_light-loop": V.ciclo(parado, g, k),
         "walk_light-loop": V.ciclo(anda, g, k, lambda f: ((.006 * onda(f, fa), -.020 * onda(f, fa), .008 * onda(f, fa)), (0, 0, .03 * onda(f, fa + .1)))),
         "run_light-loop": V.ciclo(corre, g, dict(k, punho=k["punho"] + A(-.01, .02, .015)), lambda f: ((.010 * onda(f, fc), -.040 * onda(f, fc), .020 * onda(f, fc)), (0, 0, .05 * onda(f, fc + .1))))}
    if terco:
        solta_terco(r["run_light-loop"])
    base = r["idle_light-loop"][0]
    K = V.duelo(base, g, GUARDA, ARMAR, CRUZA, RODA, V.PASSA, V.rumo_do_passo(base, anda))
    for n in V.TEMPOS:
        P, em = V.faz_golpe(n, base, g, K)
        r[n] = V.balanca([afasta(p, q) for q, p in enumerate(P)], lambda q, em=em: afasta(em(q), q), SOLTOS)
    return r


def grava(novas, de=ACOES, saida=ACOES):
    """As ações de `de` com estas no lugar das do mesmo nome, na mesma ordem. Nos ciclos só entram os canais do braço direito."""
    import acoes_novas as N
    j, blob = N.ler_glb(de)
    nj, nb = N.so_esqueleto(de)
    for an in j["animations"]:
        if an["name"] not in novas:
            nb.acao(j, blob, an)
            continue
        T, R = V.locais(novas[an["name"]])
        o = dict(nodes=j["nodes"], accessors=[], bufferViews=[], animations=[])
        dados = bytearray()

        def poe(x, tipo):
            x = np.asarray(x, "<f4")
            o["bufferViews"].append(dict(buffer=0, byteOffset=len(dados), byteLength=x.nbytes))
            o["accessors"].append(dict(bufferView=len(o["bufferViews"]) - 1, componentType=5126, count=len(x), type=tipo, **(dict(min=[float(x.min())], max=[float(x.max())]) if tipo == "SCALAR" else {})))
            dados.extend(x.tobytes())
            return len(o["accessors"]) - 1
        n = len(novas[an["name"]])
        t = poe(np.arange(n) / 30, "SCALAR")
        ch, sa = [], []
        braco = "-loop" in an["name"]
        for c in an["channels"]:
            nome, via, s = j["nodes"][c["target"]["node"]]["name"], c["target"]["path"], an["samplers"][c["sampler"]]
            if via == "scale" or braco and not any(x in nome for x in ("RightArm", "RightForeArm", "RightHand") + (("sec_rosario_1",) if an["name"] == "run_light-loop" else ())):
                x = N.matriz(j, blob, s["output"])
                a, b = (poe(N.matriz(j, blob, s["input"]), "SCALAR"), poe(x, "VEC4" if via == "rotation" else "VEC3")) if braco else (t, poe(np.repeat(x[:1], n, 0), "VEC3"))
            else:
                a, b = t, poe((R if via == "rotation" else T)[nome], "VEC4" if via == "rotation" else "VEC3")
            sa.append(dict(input=a, output=b, interpolation="LINEAR"))
            ch.append(dict(sampler=len(sa) - 1, target=c["target"]))
        o["animations"] = [dict(name=an["name"], channels=ch, samplers=sa)]
        nb.acao(o, bytes(dados), o["animations"][0])
    N.gravar_glb(saida, nj, bytes(nb.blob))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--de", type=pathlib.Path, default=ACOES)
    p.add_argument("--saida", type=pathlib.Path, default=ACOES)
    p.add_argument("--terco", action="store_true", help="afasta o terço da saia no run_light-loop; só sobre um ciclo acabado de gerar, porque soma")
    a = p.parse_args()
    g, r = pega(), acoes(a.de, a.terco)
    for n, P in r.items():
        c = [V.contas(p, g) for p in P]
        print(n, {k: (round(min(x[k] for x in c), 2), round(max(x[k] for x in c), 2)) for k in c[0]})
    grava(r, a.de, a.saida)


if __name__ == "__main__":
    main()
