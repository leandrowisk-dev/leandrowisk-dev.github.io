"""Do personagem pronto às entregas: exporta, mede em mm e tira as fotos. O modelo.py de cada camponês só chama
`rodar(modulo, poses, argv)`.

O módulo do personagem precisa de: SLUG, AQUI, cena(), gerar(versao, exporta, c), CLOSES (closes da folha),
PARES (camadas a medir), e opcionais medir(c, ps, p) -> dict (folgas só dele) e QUADRO = (alvo, largura) das fotos
da pose parada, para quem segura coisa comprida."""
from __future__ import annotations

import json
import pathlib
import sys
import tempfile

import bpy
import numpy as np

import blender_lib as bl
from . import montar as MO, pose as PO, vista as VI
from .malha import SUPS, Malha, juntar


def pasta_tmp(slug):
    p = pathlib.Path(tempfile.gettempdir()) / "camponeses" / slug
    p.mkdir(parents=True, exist_ok=True)
    return p


def posta(ps, *ms):
    """Malhas já na pose, numa só."""
    return juntar([Malha(ps.malha(m), m.F, sup="?") for m in ms if m is not None and len(m.F)])


def folga(ps, dentro, fora, alcance=.05, onde=None):
    """Folga (mm) de cada vértice da camada de fora até a de dentro; negativa = a de dentro atravessou.
    Só vale onde o ponto mais perto está de frente (senão é outra parte do corpo)."""
    from mathutils import Vector
    b, V = posta(ps, *dentro).bvh(), posta(ps, *fora).V
    d = []
    for v in V if onde is None else V[onde(V)]:
        h = b.find_nearest(Vector(v), alcance)
        if h[0] is not None:
            x = (Vector(v) - h[0]).dot(h[1])
            if abs(x) >= .75 * h[3]:
                d.append(x)
    d = np.array(d) * 1000
    return dict(menor=round(float(d.min()), 1), atravessa=int((d < -.5).sum()), n=len(d)) if len(d) else None


def distancia(ps, A, B):
    """Menor distância (mm) entre os vértices de A e a superfície de B (sem sinal)."""
    from mathutils import Vector
    b = posta(ps, *B).bvh()
    return round(min(b.find_nearest(Vector(v))[3] for v in posta(ps, *A).V) * 1000, 1)


def _titulo(im, y, t):
    from PIL import ImageDraw
    ImageDraw.Draw(im).text((10, y), t, fill="#C8CCD8")


def silhueta(ob, caminho, az=28, el=8, alvo=(0, -.05, .88), larg=1.95):
    from PIL import Image
    s = bpy.context.scene
    s.render.film_transparent = True
    VI.foto(caminho, az, el, alvo, larg, (900, 1200), 8)
    s.render.film_transparent = False
    a = np.array(Image.open(caminho).convert("RGBA"))[..., 3] / 255.
    Image.fromarray((235 - 217 * a).astype(np.uint8)).convert("RGB").save(caminho)


def rodar(X, PZ, argv):
    a = list(argv)
    if a and a[0] == "trabalho":
        import humano  # noqa: F401
        c = X.cena()
        c, ob, J, p, inteiras, inf = X.gerar("cheia", False, c)
        mats = bl.materiais_da_paleta(c.design["paleta"], c.design.get("materiais"))
        novos = {}

        def mt(s):
            if s in mats:
                return mats[s]
            if s not in novos:
                k = mats.get(s.split("__")[0]) or next(iter(mats.values()))
                novos[s] = k.copy()
                novos[s].name = s
            return novos[s]
        MO.trabalho(c, inteiras, p, a[1], mt)
        return
    exporta = "imagens" not in a
    vs = [v for v in ("cheia", "leve") if v in a] or ["cheia", "leve"]
    for v in vs:
        uma(X, PZ, v, exporta)
    compor(X)


def uma(X, PZ, versao, exporta):
    t = pasta_tmp(X.SLUG)
    c = X.cena()
    c, ob, J, p, _, inf = X.gerar(versao, exporta, c)
    cheia = versao == "cheia"
    VI.uma_face(ob)
    luz = VI.estudio()
    if cheia:
        for b in c.arm.pose.bones:
            b.matrix_basis.identity()
        VI.foto(X.AQUI / "tpose.png", 0, 6, (0, -.05, .86), 1.95, (1200, 1200), 40)
    med = {"triangulos": inf["triangulos"], "vertices": inf["vertices"], "cobertura": inf["cobertura"], "texels_sobrepostos": inf["texels_sobrepostos"], "max_influencias": inf["max_influencias"], "soma_pesos": inf["soma_pesos"],
           "px_por_mm": inf["px_por_mm"], "por_peca": inf["por_peca"], "superficies": list(SUPS), "poses": {}}
    rig = []
    for nome, f in PZ.POSES.items():
        ps, r = f(c)
        m = {"ik": r}
        for k, (de, fo, onde) in X.PARES.items():
            if all(x in p for x in de + fo):
                m[k] = folga(ps, [p[x] for x in de], [p[x] for x in fo], onde=onde)
        if hasattr(X, "medir"):
            m.update(X.medir(c, ps, p, nome))
        med["poses"][nome] = m
        ps.aplicar()
        if nome == "parada":
            qa, ql = getattr(X, "QUADRO", ((-.12, -.06, .87), 1.62))
            if cheia:
                VI.foto(X.AQUI / "preview.png", 28, 8, qa, ql, (900, 1200), 64)
                silhueta(ob, X.AQUI / "silhueta.png", larg=ql, alvo=qa)
            q, lq = (qa[0] * .6 if hasattr(X, "QUADRO") else 0, -.10, .87), getattr(X, "QUADRO", (0, 1.42))[1]
            VI.folha([(0, 5, q, lq), (180, 5, q, lq), (90, 5, q, lq), (-90, 5, q, lq), (0, 52, (q[0], -.12, .92), lq)], t / f"vistas_{versao}.png", (520, 693), 36,
                     titulos=[f"{versao} · {x}" for x in ("frente", "costas", "lado esquerdo", "lado direito", "de cima, 52 graus")])
            cl = X.CLOSES if cheia else X.CLOSES[:5]
            VI.folha([x[1:] for x in cl], t / f"closes_{versao}.png", (520, 520), 36, colunas=5, titulos=[f"{versao} · {x[0]}" for x in cl])
            VI.foto(t / f"dupla_frente_{versao}.png", 14, 6, (qa[0], -.10, .87), ql, (900, 1125), 48)
            VI.foto(t / f"dupla_cima_{versao}.png", 14, 52, (qa[0], -.12, .92), ql, (900, 1125), 48)
        elif cheia:
            rig += [(nome, az, el) for az, el in ((28, 8), (205, 10))]
            VI.folha([(28, 8, (0, -.12, .90), 1.55), (205, 10, (0, -.12, .90), 1.55)], t / f"rig_{nome}.png", (520, 693), 28, titulos=[nome, nome + " · costas"])
    (t / f"medidas_{versao}.json").write_text(json.dumps(med, ensure_ascii=False, default=float, indent=1))
    VI.limpar_luz(luz)
    if cheia:
        bl._registrar_iteracao(X.AQUI, dict(altura_m=round(float(J.V[:, 2].max()), 3), malhas=1, triangulos=inf["triangulos"]))
    print(f"[{X.SLUG}] {versao}: pronto", flush=True)


def _pilha(ims, colunas=1):
    from PIL import Image
    L = [ims[i: i + colunas] for i in range(0, len(ims), colunas)]
    w = max(sum(i.width for i in l_) for l_ in L)
    h = sum(max(i.height for i in l_) for l_ in L)
    T = Image.new("RGB", (w, h), "#15171D")
    y = 0
    for l_ in L:
        x = 0
        for i in l_:
            T.paste(i, (x, y))
            x += i.width
        y += max(i.height for i in l_)
    return T


def compor(X):
    """vistas.png (cheia, closes, leve) e rig_teste.png, a partir das partes já renderizadas."""
    from PIL import Image
    t = pasta_tmp(X.SLUG)
    ab = lambda n: Image.open(t / n).convert("RGB")  # noqa: E731
    fs = [f"{k}_{v}.png" for v in ("cheia", "leve") for k in ("vistas", "closes") if (t / f"{k}_{v}.png").exists()]
    if fs:
        _pilha([ab(f) for f in fs]).save(X.AQUI / "vistas.png")
    rg = [f for f in ("rig_passo.png", "rig_erguidos.png", "rig_agachado.png", "rig_golpe.png", "rig_alerta.png", "rig_ajoelhado.png", "rig_deitado.png") if (t / f).exists()]
    if rg:
        _pilha([ab(f) for f in rg], 2).save(X.AQUI / "rig_teste.png")


_ = (sys, PO)
