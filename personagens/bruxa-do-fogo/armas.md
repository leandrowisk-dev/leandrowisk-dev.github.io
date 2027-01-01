# Armas da Bruxa do Fogo

Quatro armas, iguais a `conceitos/armas_2.jpg`. Imagem: `renders/armas_modelo.jpg`. Código: `armas_jogo.py` (faz) e `provas_armas.py` (prova).

| Arma | Ficheiro | Cheia (`pecas/`) | Leve (`pecas_leve/`) | Medidas | Mão |
|---|---|---|---|---|---|
| Varinha | `arma_varinha.glb` | 364 tri, 100 KB | 140 tri, 33 KB | 0,37 m; punho Ø 0,023 | direita, punho fechado |
| Orbe | `arma_orbe.glb` | 1048 tri, 648 KB | 386 tri, 112 KB | bola 0,21 m; 0,32 com aros | direita, a flutuar |
| Livro | `arma_livro.glb` | 1368 tri, 553 KB | 356 tri, 104 KB | 0,43 x 0,28 x 0,25 m aberto | esquerda |
| Cajado | `arma_cajado.glb` | 1608 tri, 633 KB | 562 tri, 124 KB | 2,07 m; cabeça 0,64 m | as duas |

Cada ficheiro tem um material opaco e nenhum esqueleto. Textura 1024x512 na cheia e 512x256 na leve (varinha: 1024x128 e 512x64), com cor, relevo, oclusão/aspereza/metal e emissão. Todas as malhas são fechadas: nenhuma aresta solta, nenhum triângulo nulo.

## Encaixe
Os números estão em `armas.json`: osso, posição (m) e rotação (quaternião x, y, z, w), locais ao osso, nos eixos do glTF. Servem às duas versões.

- **Varinha e cajado:** origem na pega da direita, +Z ao comprido, para o lado do polegar.
- **Varinha:** segura-se com o punho fechado à volta do cabo e o polegar deitado por cima (`varinha_pega.json`). Os dedos certos são os do quadro 1 de `idle_wand-loop`, como diz `armas.json`. Imagem certa: `animacoes/varinha_pegada_v2.jpg`; `renders/armas_modelo.jpg` ainda mostra a pega antiga.
- **Cajado:** `pega_direita` 0 e `pega_esquerda` -0,43 m. O ponto da palma esquerda é `encaixe_da_mao_esquerda`.
- **Orbe:** não roda com a mão. `posicao` é a palma; o centro da bola fica em palma + `flutua.acima`, no mundo. Quatro nós com a origem no centro: `arma_orbe_bola`, `arma_orbe_aro_1`, `arma_orbe_aro_2` e `arma_orbe_lascas`. Cada aro roda à volta do seu próprio Y (já vem inclinado); as lascas, à volta de Y.
- **Livro:** origem no lombo, +Y para cima, pousado na palma esquerda. A chama da mão direita continua.
- **Godot:** `BoneAttachment3D` no osso, a arma como filha, com essa posição e esse quaternião. O orbe leva `top_level` e segue a palma.

## Fogo
Não vai no modelo. `chama` diz onde nasce (`metros` no `eixo`, a contar da origem), a `forca` (1 = a do cajado) e a largura e altura do desenho.

| Arma | Ponto | Força | Largura x altura | Até à cabeça, na pose de prova |
|---|---|---|---|---|
| Varinha | 0,294 em +Z | 0,15 | 0,02 x 0,08 m | 0,72 m |
| Orbe | 0,062 em +Y | 0,70 | 0,12 x 0,27 m | 0,41 m |
| Livro | 0,096 em +Y | 0,45 | 0,11 x 0,30 m | 0,46 m |
| Cajado | 0,817 em +Z | 1,00 | 0,19 x 0,48 m | 0,69 m |

As brasas do modelo (emissão 1,6) ficam acesas sem o efeito; para as apagar na `death`, baixar a força de emissão do material.

## Medido na guarda do cajado
- Madeira à gola 276 mm, à cara 290, à ombreira ou manga 197, à saia 148. Chama a 0,69 m da cabeça (mínimo pedido: 0,25).
- As mãos entram até 4 mm no couro da pega; na varinha, 3 mm; no livro, 8 mm, onde a ponta de um dedo encontra a dobradiça de baixo (não se nota nas provas).
- No desenho, a mão esquerda ficava a 7 cm da haste, sem lhe chegar. A guarda de prova subiu e deitou o cajado (`GUARDA`, em `armas_jogo.py`); agora as duas mãos agarram. As ações finais estão em `animacao.md`.

## Simplificado
- **Orbe:** as placas da crosta são uma pele só, com as frestas pintadas em brasa; só as quatro que largaram são peças à parte. Rebites dos aros pintados.
- **Livro:** 8 folhas grossas e dois maços na cheia, 6 e dois na leve. As folhas repartem 4 pinturas (2 na leve). Na leve, as dobradiças e a argola são pintadas.
- **Cajado:** na leve, as cintas dos braços e os cravos são pintados.
- **Livro fechado:** não há. As folhas vergam e as capas são uma malha só: fechá-lo pede outra malha e outra pintura.

## Refazer
`LACAIO_CACHE=<pasta> BRUXA_TRAB=<pasta> python3 personagens/bruxa-do-fogo/armas_jogo.py --so orbe` (`--versao leve`; `--pinta` só repinta; `--registo` só refaz os encaixes). Provas: `provas_armas.py`; folgas: `provas_armas.py --que medir`.

Pintura gerada pelo estúdio, CC0: cobre e couro de `tinta.py`; madeira, carvão, ferro e folha de `armas_jogo.py`. Nenhuma imagem baixada.
