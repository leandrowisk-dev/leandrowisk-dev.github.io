"""
Mede a mistura gravada por projeto/testes/medir_som.tscn: picos, distorção, força, e quem manda em cima de quem.

Uso: python3 jogos/vilar-do-ermo/medir_som.py <pasta com Master.f32, Musica.f32, Efeitos.f32 e som.json>
"""

import collections
import json
import pathlib
import sys

import numpy as np

TAXA = 44100


def db(x):
    return 20 * np.log10(max(float(x), 1e-9))


pasta = pathlib.Path(sys.argv[1])
som = json.loads((pasta / "som.json").read_text())
sinal = {b: np.fromfile(pasta / f"{b}.f32", "<f4").reshape(-1, 2) for b in ("Master", "Musica", "Efeitos")}
M = sinal["Master"]
partes = {"luta": (0, som["aperto"]), "aperto": (som["aperto"], som["silencio"]), "silêncio": (som["silencio"] + 0.15, som["estrondo"] - 0.02), "estrondo": (som["estrondo"], som["estrondo"] + 2.5)}
print(f"{len(M) / TAXA:.1f} s gravados, {som['perdidos']} quadros perdidos; até {max(s[3] for s in som['saiu'])} de pé; estrondo soou {som['estrondo_durou']:.2f} s")
for nome, (de, ate) in partes.items():
    x = M[int(de * TAXA):int(ate * TAXA)]
    passa = np.abs(x).max(1) > 1.0
    linha = f"{nome:9} pico {db(np.abs(x).max()):6.1f} dBFS, acima de 0: {passa.sum()} amostras ({1000 * passa.sum() / TAXA:.1f} ms), eficaz {db(np.sqrt((x ** 2).mean())):6.1f}"
    for b in ("Musica", "Efeitos"):  # captados antes do volume do barramento: -6 dB
        y = sinal[b][int(de * TAXA):int(ate * TAXA)]
        linha += f", {b.lower()} {db(np.sqrt((y ** 2).mean())) - 6:6.1f}"
    print(linha)
conta = collections.Counter(s[1] for s in som["saiu"] if s[0] < som["aperto"])
print("na luta:", ", ".join(f"{n} {k}" for n, k in conta.most_common()))
# quem soava quando passou de 0: o que saiu nos 0,3 s antes
alto = np.flatnonzero(np.abs(M).max(1) > 1.0) / TAXA
grupos = [alto[0]] if len(alto) else []
for t in alto:
    if t - grupos[-1] > 0.3:
        grupos.append(t)
for t in grupos:
    pico = np.abs(M[int(t * TAXA):int((t + 0.3) * TAXA)]).max()
    print(f"  {t:6.2f} s, {db(pico):4.1f} dBFS:", ", ".join(f"{s[1].split('/')[-1]} {s[2]:.0f}" for s in som["saiu"] if t - 0.3 < s[0] <= t + 0.02))
