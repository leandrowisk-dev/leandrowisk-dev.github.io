"""Acerto final de malha por tabela: só move vértices, com a malha já em atlas e com pesos. Contagem, ordem, UV e pesos não mudam, então as
texturas prontas valem. As normais guardadas acompanham a face sozinhas: regravá-las abriria costuras novas no arquivo exportado."""
import numpy as np

TOL = 1.1e-4


def aplicar(ob, tabela, quem):
    """`tabela`: texto com "x y z x y z;" por linha, repouso e destino, em centésimos de milímetro. `ob` em repouso, em metros no mundo.
    Devolve quantos vértices mudaram (0 se já estava feito)."""
    lin = np.array(" ".join(tabela.split(";")).split(), float).reshape(-1, 2, 3) * 1e-5
    me, M = ob.data, np.array(ob.matrix_world, float)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    P, n = co @ M[:3, :3].T + M[:3, 3], 0
    volta = np.linalg.inv(M[:3, :3]).T
    for i, (de, para) in enumerate(lin):
        aqui = np.linalg.norm(P - de, axis=1) < TOL
        if aqui.any():
            co[aqui] = (para - M[:3, 3]) @ volta
            n += int(aqui.sum())
        elif not (np.linalg.norm(P - para, axis=1) < TOL).any():
            raise ValueError(f"acerto de {quem}: não achei o ponto {i} da tabela; a malha mudou, refaça a tabela")
    if n:
        me.vertices.foreach_set("co", co.ravel())
        me.update()
    return n
