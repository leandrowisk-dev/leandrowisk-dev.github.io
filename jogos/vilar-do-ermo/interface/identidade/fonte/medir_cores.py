"""Distância entre as cores das classes e as que já querem dizer outra coisa (OKLab x100), à vista normal e nos três daltonismos. python3 medir_cores.py"""
import itertools, numpy as np, emblemas as E
D = {"normal": np.eye(3), "deutera": np.array([[.367322, .860646, -.227968], [.280085, .672501, .047413], [-.011820, .042940, .968881]]), "prota": np.array([[.152286, 1.052583, -.204868], [.114503, .786281, .099216], [-.003882, -.048116, 1.051998]]), "trita": np.array([[1.255528, -.076749, -.178779], [-.078411, .930809, .147602], [.004733, .691367, .303900]])}
O = dict(comum="#E2B866", magica="#7FB0F5", rara="#F3CF55", lendaria="#FF9A45", perigo="#FF4A1E", melhor="#C2DE5C")


def ok(l):
    m1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); m2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
    return m2 @ np.cbrt(np.clip(m1 @ np.clip(l, 0, 1), 0, None))


for d, M in D.items():
    L = {k: ok(M @ np.array(E.linear(v))) for k, v in {**E.LUZ, **O}.items()}; r = sorted((100 * np.linalg.norm(L[a] - L[b]), a, b) for a, b in itertools.combinations(L, 2) if a in E.LUZ)
    print(d, "| entre classes:", ", ".join(f"{a}/{b} {x:.0f}" for x, a, b in [q for q in r if q[2] in E.LUZ][:3]), "| com o resto:", ", ".join(f"{a}/{b} {x:.0f}" for x, a, b in [q for q in r if q[2] in O][:4]))
