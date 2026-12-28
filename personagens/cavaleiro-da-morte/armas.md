# Armas do Cavaleiro da Morte

Cinco armas, iguais a `conceitos/armas.jpg` e `conceitos/espada_grande.jpg`. Imagem: `renders/armas_modelo.jpg`. Código: `armas_jogo.py` (faz) e `provas_armas.py` (prova).

| Arma | Ficheiro | Cheia (`pecas/`) | Leve (`pecas_leve/`) | Comprimento | Mãos |
|---|---|---|---|---|---|
| Espada grande | `arma_espada.glb` | 942 tri, 470 KB | 360 tri, 92 KB | 1,44 m | 1 |
| Escudo | `arma_escudo.glb` | 1116 tri, 635 KB | 400 tri, 104 KB | 0,78 x 0,51 m | braço esquerdo |
| Machado de guerra | `arma_machado.glb` | 1246 tri, 509 KB | 400 tri, 106 KB | 1,56 m | 2 |
| Lança | `arma_lanca.glb` | 1207 tri, 474 KB | 363 tri, 94 KB | 2,41 m | 2 |
| Maça | `arma_maca.glb` | 1468 tri, 510 KB | 488 tri, 115 KB | 0,92 m | 1 |

Espada e escudo juntos na leve: 760 triângulos. Cada ficheiro tem 1 malha e 1 material opaco, sem esqueleto. Textura 1024x512 na cheia (o quadro `arma` do atlas do personagem) e 512x256 na leve. Só a espada e a maça têm brasa (emissão).

## Encaixe
Os números estão em `armas.json`: osso, posição (m) e rotação (quaternião x, y, z, w), locais ao osso, nos eixos do glTF. Servem às duas versões.

- **No ficheiro:** origem no meio da pega da direita (na lança, 0,55 m abaixo: o encaixe já desconta), haste em +Z, gume em +Y. No escudo, +Y é para cima e +Z é a face.
- **Godot:** `BoneAttachment3D` no osso, a arma como filha, com essa posição e esse quaternião.
- **Rotação à volta da haste**, para a chapa se ver de frente e de costas: espada -30, machado -45, lança -70, maça 0 (é igual em toda a volta).
- **Escudo:** no `LeftForeArm`, preso por duas correias. Os 0,05 m pedidos já estão incluídos, mais 0,03 m para livrar a ombreira.

| Chapa visível na câmera do jogo | Frente | Costas |
|---|---|---|
| Espada | 81% | 54% |
| Escudo | 61% | 60% (o avesso) |
| Machado (pose de prova) | 88% | 50% |
| Lança (pose de prova, encaixe antigo) | 56% | 60% |

**Duas mãos:** `pega_direita` e `pega_esquerda` ao longo de +Z: machado 0 e -0,49 m, lança +0,55 e +0,06 m. As mãos ficam à mesma distância nas duas armas, por isso as ações `_2h` servem a ambas. O ponto da palma esquerda é `encaixe_da_mao_esquerda`.

## Ações de cada arma
- **Espada e escudo, maça:** as nove de uma mão.
- **Machado:** `attack_1_2h`, `attack_2_2h`, `attack_3_2h` e as comuns `_2h`.
- **Lança:** `spear_1`, `spear_2`, `attack_3_2h` e as comuns `_2h`.
- Tempos, impactos e o que ainda se nota: `animacao.md`.

## Simplificado
- A crina da lança é rígida, com cerca de metade do comprimento do desenho.
- No escudo leve, os incisivos são um bloco só, com os dentes pintados.
- As seis abas da maça partilham duas pinturas.
- O avesso do escudo é a mesma casca da frente: o material tem de ficar com duas faces.

## Refazer
`LACAIO_CACHE=<pasta> python3 personagens/cavaleiro-da-morte/armas_jogo.py --so espada` (`--versao leve`; `--pinta` só repinta; `--registo` só refaz o `armas.json`).

Pintura gerada pelo estúdio, CC0: `tinta.py`, mais o fio e a madeira de `armas_jogo.py`. Nenhuma imagem baixada.
