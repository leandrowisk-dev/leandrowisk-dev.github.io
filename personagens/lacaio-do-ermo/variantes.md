# Lacaio do Ermo: as quatro variantes num arquivo

![as quatro, a 45 e a 52 graus](variantes.png)

| Arquivo | Tamanho | Para |
|---|---|---|
| `lacaio-do-ermo_variantes_leve.glb` | 2,1 MB | o jogo |
| `lacaio-do-ermo_variantes.glb` | 4,8 MB | perto da câmera |
| `lacaio-do-ermo_variantes_leve.fbx` / `lacaio-do-ermo_variantes.fbx` | 7,6 / 10,5 MB | Unity e outros |

Um esqueleto (58 ossos, os mesmos nomes), um material, um atlas (512 na leve, 1024 na cheia) e as **dez ações**:
`idle-loop`, `walk-loop`, `run-loop`, `attack`, `attack_2`, `attack_wide`, `hit`, `carry-loop`, `spawn`, `death`.
Mais uma, só para o `elite`: **`death_elite`**, no lugar da `death` (`animacao.md`).

## As malhas
Cada uma é um lacaio inteiro, com a arma. **Mostre uma e esconda as outras três**: todas nascem visíveis.

| Malha | Triângulos, leve / cheia | O que se vê de cima |
|---|---|---|
| `comum` | 3 968 / 11 884 | a aprovada, os mesmos dados |
| `rala` | 3 995 / 11 934 | contorno em estrela, com vãos |
| `remendada` | 3 991 / 11 944 | pano escuro no ombro direito, nas costas e no V |
| `elite` | 3 995 / 11 892 | ombros de asa e roçadoura maior |

- **three.js:** `gltf.scene.traverse(o => { if (o.isMesh) o.visible = o.name === "rala" })`. Para muitos lacaios, clone com `SkeletonUtils.clone` e apague do clone as três malhas que não usa.
- **Godot:** `visible` de cada `MeshInstance3D`. **Unity:** ligue só um `SkinnedMeshRenderer`; Rig Humanoid.
- As ações são do esqueleto, não da malha: servem às quatro, sem cópia. A exceção é a `death_elite`, desenhada para a asa.

## Regras
- **Escala do `elite`: 1,06**, fixa. No `carry-loop`, todos em 1,00, ele incluído.
- Sorteio de capa, altura, tom do junco e giro da cabeça: `design-variantes.md`, parte 4. O retângulo de UV do junco continua o mesmo; os remendos e a beira cortada da asa ficam fora dele e não tingem.
- No `.glb`, as rotações das ações estão em 16 bits (padrão do glTF). Diferença para as aprovadas: 0,12 mm no máximo.
- O material tem uma face só, como o aprovado. Não ligue as duas faces.

## Medidas (mm)
A menor folga de cada malha nas ações em pé (todas menos `spawn` e `death`), com ação e quadro. Alvos: braço à capa 8; arma à capa 12; chão até 1,5 para dentro.

| Malha | Versão | braço à capa | arma à capa | arma às pernas | cabeça à capa | linho à arma | chão: ossos | chão: arma |
|---|---|---|---|---|---|---|---|---|
| `comum` | leve | 5,8 (hit 7) | 10,7 (attack_wide 41) | 6,4 (hit 9) | 21,9 (attack_2 7) | 17,7 (attack 38) | 0,5 (attack 35) | -1,5 (idle-loop 118) |
| `comum` | cheia | 8,3 (hit 9) | 14,1 (attack_wide 41) | 7,8 (attack 20) | 21,7 (attack_2 7) | 10,4 (attack 38) | 0,0 (idle-loop 95) | -0,1 (idle-loop 118) |
| `rala` | leve | 16,7 (hit 7) | 15,7 (attack_wide 2) | 6,4 (hit 9) | 21,9 (attack_2 7) | 17,7 (attack 38) | 0,5 (attack 35) | -1,5 (idle-loop 118) |
| `rala` | cheia | 12,8 (attack_wide 14) | 19,8 (attack_wide 37) | 7,8 (attack 20) | 21,7 (attack_2 7) | 10,4 (attack 38) | 0,0 (idle-loop 95) | -0,1 (idle-loop 118) |
| `remendada` | leve | 5,8 (hit 7) | 10,7 (attack_wide 41) | 6,4 (hit 9) | 21,9 (attack_2 7) | 17,7 (attack 38) | 0,5 (attack 35) | -1,5 (idle-loop 118) |
| `remendada` | cheia | 8,3 (hit 9) | 14,1 (attack_wide 41) | 7,8 (attack 20) | 21,7 (attack_2 7) | 10,4 (attack 38) | 0,0 (idle-loop 95) | -0,1 (idle-loop 118) |
| `elite` | leve | 8,5 (hit 6) | 14,3 (hit 7) | 6,6 (hit 10) | 21,9 (attack_2 7) | 17,1 (attack 38) | 0,5 (attack 35) | -1,5 (idle-loop 118) |
| `elite` | cheia | 10,7 (hit 6) | 12,3 (hit 7) | 7,8 (attack 20) | 4,9 (attack_2 8) | 10,4 (attack 38) | 0,0 (idle-loop 95) | -0,1 (idle-loop 118) |

- Dois valores da leve ficam abaixo do alvo, e já eram assim na aprovada: braço a 5,8 no `hit` 7 e arma a 10,7 no `attack_wide` 41 (`comum` e `remendada`).
- No `elite` cheio, o queixo passa a 4,9 da asa no `attack_2` 8. Não toca.
- `spawn`: do quadro 47 ao 51 ele ainda sai da terra e a capa encosta no crânio e no braço, igual à `comum`. Na `elite` leve, a arma passa a 11,5 da capa no 74.

## Versão de horda
![leve e horda, à câmera do jogo](horda.jpg)

`lacaio-do-ermo_variantes_horda.glb` (1,3 MB) e `.fbx` (7,1 MB): os mesmos nomes de malhas, ossos e ações da leve. **Troque só o arquivo.** As curvas são
as mesmas, byte a byte (diferença 0). Para muitos lacaios à câmera do jogo; de perto, use a leve.

Medido em 11 ações, um quadro em cada nove, quatro direções por quadro, à câmera do jogo (42 graus, lente 32, 14 m, 1080 linhas; 1 px = 7 mm):

| Malha | Triângulos, horda / leve | Contorno: maior desvio | Desvio em 95% das vistas até | Forro onde a leve mostra palha, pior vista | Ponto mais baixo, leve / horda |
|---|---|---|---|---|---|
| `comum` | 1 555 / 3 968 | 5,9 px (`death` 37) | 4,3 px | 4 px de área | -1,5 / -1,6 mm |
| `rala` | 1 601 / 3 995 | 5,9 px (`death` 37) | 4,2 px | 11 px | -1,5 / -1,6 mm |
| `remendada` | 1 688 / 3 991 | 5,9 px (`death` 37) | 4,3 px | 4 px | -1,5 / -1,6 mm |
| `elite` | 1 641 / 3 995 | 5,9 px (`death_elite` 37) | 4,6 px | 10 px | -62,7 / -62,7 mm (`death_elite`, igual à leve) |

Altura no descanso: 1618 mm (leve 1617). Nenhuma aresta estica mais do que na leve. O inspetor dá `problemas: []` em cada variante, com teto de 1700.

- **Onde ficou o triângulo:** crânio, lâmina, pontas da palha, joelhos. **De onde saiu:** relevo de cada feixe (vem do normal map), avesso da capa
  (forro grosso), forro do linho, dedos das mãos (dois blocos e o polegar), dedos dos pés (três faces cada), vértebras (um bloco por osso) e o que a câmera não vê.
- **Faces que faltam:** as que não se veem de 34 a 54 graus de altura foram tiradas. De baixo ou rente ao chão há buracos.
- O atlas tem o mesmo tamanho (512) e pesa menos. Só mudou a área dos ossos e do crânio; capa, linho e ferramenta leem os mesmos pontos.
  Não misture: a malha da horda precisa das imagens do arquivo dela.
- Ao dobro do tamanho de jogo notam-se: mãos sem dedos separados, pé mais cheio, coluna lisa e palha menos ondulada.
- Não foi testada numa engine. O `variantes.py medir` (folgas em mm) não foi refeito para ela.

## O que ainda está aberto
1. **`rala` a 64 px:** distingue-se pelo contorno roído e pela palha mais escura, mas é a mais discreta das três.

## Como refazer
```bash
python3 variantes.py glb       # os dois .glb
python3 variantes.py fbx       # os dois .fbx, a partir dos .glb
python3 variantes.py medir     # a tabela inteira: dez ações nas quatro malhas e a death_elite, duas versões
python3 variantes.py imagem    # variantes.png
python3 horda.py tudo          # a versão de horda: .glb, .fbx, medidas, inspetor e horda.jpg (perto de uma hora)
```
`capa_variantes.py` faz as capas, `atlas_variantes.py` os três ladrilhos novos (pano com costura, miolo do pano e beira da asa) em blocos vazios do atlas; o resto da imagem não muda um pixel.
Os arquivos aprovados são só lidos. O `inspecionar_glb.py` acusa neste arquivo "4 malhas" e a soma dos triângulos das quatro; é o esperado.
