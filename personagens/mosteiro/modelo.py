"""As três pessoas do Mosteiro de São Romão: Aldara Tourém, Rui Fragoso e Telo Alvão. Ver modelo.md.

    python3 modelo.py glb [aldara|rui|telo ...] [cheia|leve]     # <nome>/<nome>.glb e <nome>_leve.glb
    python3 modelo.py fbx [aldara|rui|telo ...] [cheia|leve]     # os mesmos em .fbx, a partir do .glb
    python3 modelo.py poses                                      # poses.json
    python3 modelo.py medir                                      # folgas na pose parada e na do gesto (mm)
    python3 modelo.py imagens                                    # preview.png e tamanho_jogo.png
    python3 modelo.py tudo

São variantes do lacaio: malha, pesos, esqueleto e atlas saem dos .glb aprovados dele, que só são lidos. `montagem.py` corta e junta,
`pecas.py` faz as sete peças novas, `tinta.py` pinta-as, `poses.py` põe na pose, `regua.py` mede e `fotos.py` fotografa.
"""
import pathlib
import sys

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import montagem as MO  # noqa: E402


def principal(ar):
    qs = [q for q in MO.NOMES if q in ar or MO.NOMES[q] in ar] or list(MO.NOMES)
    vs = [v for v in MO.VR.VERSOES if v in ar] or list(MO.VR.VERSOES)
    faz = ar[0] if ar else "tudo"
    if faz in ("glb", "tudo"):
        MO.fazer_glb(qs, vs)
    if faz in ("poses", "tudo"):
        import poses
        poses.principal()
    if faz in ("fbx", "tudo"):
        for q in qs:
            for v in vs:
                MO.fazer_fbx(q, v)
    if faz in ("medir", "tudo"):
        import regua
        regua.tabela()
    if faz in ("imagens", "tudo"):
        import fotos
        fotos.lado_a_lado(AQUI / "preview.png")
        fotos.tamanho_jogo(AQUI / "tamanho_jogo.png")


if __name__ == "__main__":
    principal(sys.argv[1:])
