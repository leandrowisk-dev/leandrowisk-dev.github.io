# Garcia Barreiro, "o Emprestado": modelo

Miliciano de 38 anos, 1,78 m: gibão acolchoado cru, gorro de ferro sobre touca de linho, faixa vinho, chuço a prumo. O gibão está em `gibao.py`; o resto do corpo e da roupa em
`pecas.py`; as poses de prova em `pose.py`; gorro e chuço vêm de `props.py`. O código comum vem de `../camponeses/comum/`, sem alteração. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/garcia-barreiro/modelo.py            # cheia, leve, imagens, medidas e tamanho de jogo (~30 min)
... modelo.py cheia | leve                               # só uma versão, com as imagens dela
... modelo.py imagens cheia | leve                       # refaz as imagens sem exportar
... modelo.py jogo                                       # só tamanho_jogo.png (precisa das duas versões já renderizadas)
```
**Cuidado:** regrava os `.glb` e `.fbx` só com a pintura provisória e sem ações. Depois dele, nesta ordem: `materiais.py` (`base`, `pintar`, `aplicar`) e `animacao.py` (`base`, `resolver`, `exportar`). O `exportar` acerta também a UV do
fundo do fundilho (`acerto_uv.py`).

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 514 (limite 18 000) | 10 057 | 2048, 58% ocupado | 0,70 px/mm | 52 + 6 | 4, soma 1,0 |
| Leve | 4 725 (limite 5 000) | 3 152 | 512, 52% ocupado | 0,17 px/mm | 52 + 6 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. Com pintura e as sete ações: `.glb` de 4 553 892 bytes, `_leve.glb` de 830 496 (limite 1,2 MB). `_mixamo.fbx`: só os 52 ossos, sem ações.
UV: 255 texels repetidos na cheia, 18 na leve, fora o fundo do fundilho, que partilha de propósito um canto do próprio fundilho.
Com o gorro, 1,80 m.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| corpo, olhos | `cabeca`, `mao_*`, `olho_*`, `sobrancelha` | pele do MakeHuman reduzida; sob a roupa não existe | os do corpo | 3 931 |
| touca | `touca`, `touca_barra`, `atilho` | casca justa ao crânio, bainha, atilho com nó sob o queixo | `Head`, `Neck` na nuca | 1 012 |
| gorro | `gorro` | Props | `Head` | 460 |
| gibão, tronco | `gibao_corpo` | grade única de 28 canais costurados, da barra à gola; três colunas por almofada na cheia, uma na leve; duas pregas baixas de cada lado da cintura (`PREGAS`) e uma de cada lado de cada sovaco | tronco, `Hips`, `sec_barra_*` | 3 624 |
| gibão, barra | `gibao_beira`, `gibao_avesso` | espessura de 15 e verso, folha a folha | os da barra | 904 |
| gibão, mangas | `manga_*`, `manga_boca_*` | tubo de 12 canais, costurado ao tronco; uma prega no cotovelo e outras mais baixas ao longo do braço | `Arm`, `ForeArm` | 2 252 |
| gibão, gola | `gibao_gola`, `lacos` | tira em pé de 43, aberta à frente; três laços de linho (na leve são tinta) | `Neck`, `Spine2` | 634 |
| gola de linho | `gola` | um dedo de camisa por dentro da gola | `Neck`, `Spine2` | 322 |
| faixa | `faixa`, `faixa_no`, `faixa_ponta_*` | tira projetada no gibão; nó e duas pontas | os do gibão por baixo; pontas em `sec_faixa` | 1 176 |
| calça | `calca_*`, `calca_boca_*`, `fundilho` | tubo com joelho e pregas; concha escura entre as pernas | `UpLeg`, `Leg`, `Hips` | 1 412 |
| sapatos | `sapato_*`, `tira_*` | casca do pé, sola e palmilha; tira com nó só na cheia | `Leg`, `Foot`, `ToeBase` | 1 254 |
| chuço | `chuco` | Props | `sec_arma` | 384 |
| (sem peça) | `forro` | versos que alguma pose mostra | os da peça de fora | 149 |

O gibão afunda 13 por baixo da faixa: sem isso a almofada rompe a lã quando o ombro dobra.

**Pregas do gibão.** As linhas da malha estão a 20 a 30 umas das outras: uma prega mais estreita do que quatro linhas sai em degraus. Por isso `Tronco.pregas` e `altura_manga` devolvem duas alturas: a larga (onda de uns
100, 5 a 9 de alto), que a malha leva, e a fina (o vinco no fundo), que só vai no relevo. A leve leva metade da larga na malha e o resto no relevo. No alto do ombro e atrás da gola a almofada também passa em parte para o relevo.

## Ossos extras
| Osso | Pai | Origem (mm) | Para quê |
|---|---|---|---|
| `sec_arma` | `RightHand` | palma direita (s 1060 da haste), +Z para o ferro | chuço |
| `sec_faixa` | `Hips` | (234, -50, 952) | pontas da faixa |
| `sec_barra_FE`, `sec_barra_TE` | `Hips` | articulação da anca esquerda (112, 3, 966) | frente e costas da folha esquerda |
| `sec_barra_FD`, `sec_barra_TD` | `Hips` | articulação da anca direita (-112, 3, 966) | frente e costas da folha direita |

## Pintura
Já é a final: superfícies, máscara de variação e tamanhos em `materiais.md`. A do `modelo.py` é só um rascunho por baixo.
- Superfícies no atributo de face `superficie`: `pele`, `olhos`, `cabelo`, `linho`, `gibao`, `gibao__avesso`, `faixa`, `burel`, `couro`, `ferro`, `freixo`.
- **Costura:** o escuro cai no vale da malha, e o vinco das pregas no fundo da onda (`Tronco.pregas`, `altura_manga`). `gibao.Tinta` devolve cor e relevo por posição em T-pose e acerta com o canal.
- **Fundo do `fundilho`:** o `modelo.py` deixa-lhe a UV toda num ponto, na borda de outra peça; na leve isso dava uma mancha avermelhada entre as coxas na `death`. O `acerto_uv.py` leva 8 triângulos na leve e 13 na cheia (12 do
  fundo e 1 do `forro` por dentro dele) para a parte escura do próprio fundilho, onde a máscara é a da calça. Só corrige arquivos já exportados: não abre o Blender.

## Poses e ações
As ações entregues estão em `animacao.md`. As poses de prova em `pose.POSES` são o ponto de partida delas.
- **Barra do gibão, a regra:** os `sec_barra_*` nascem na anca e só levam **rotação**. A coxa vai à frente: `F` do lado dela roda o mesmo que ela, `T` fica. Vai atrás: ao contrário. Entre 6° e 20° entra aos poucos.
- **Pontas da faixa:** a prumo e para fora do gibão.
- **Chuço:** `pose.chuco(ps, PR.matriz(palma_mm, direção, s_palma=pega), direita, esquerda)` leva as palmas às pegas e fecha os dedos. Mão vazia: `pose.fecha_vazia`.
- **Posições do chuço nas ações entregues** (mm, lidas no `.glb`; pega em s a partir do pé da haste):

  | Ação, quadro | Direita | Esquerda | Pé da haste | Ponta |
  |---|---|---|---|---|
  | `idle-loop`, 1 | 1060 | punho fechado ao lado | (-415, -91, 2) | (-390, -190, 1779) |
  | `walk-loop`, 1 | 1060 | punho fechado | (-414, -23, 60) | (-394, -149, 1835) |
  | `run-loop`, 1 | 1060 | punho fechado | (-369, 538, 98) | (-321, -373, 1626) |
  | `attack`, 8 | 620 | 1360 | (-418, 1033, 1007) | (-200, -733, 1016) |
  | `attack`, 17 | 620 | 1360 | (-417, 1077, 1006) | (-196, -689, 988) |
  | `attack`, 21 (acerto) | 620 | 1010 | (-432, 299, 944) | (-12, -1421, 1119) |
  | `hit`, 3 | 1060 | punho fechado | (-415, -91, 2) | (-362, -76, 1781) |
  | `alert`, 13 | 620 | 1200 | (-944, -356, 1127) | (818, -468, 1351) |
  | `death`, 64 | largou | largou | (-372, -116, 18) | (-1903, 792, 34) |

## Poses testadas (mm; cheia, e leve entre parênteses)
São as poses de prova do Modelador (`pose.POSES`), de antes das ações: `attack` e `death` mudaram depois. As medidas das ações entregues estão em `animacao.md`.

| Pose | Perna × barra | Tronco × gibão | Haste ao gibão, cheia | Gorro à gola | Queixo à gola |
|---|---:|---:|---:|---:|---:|
| parada | 10 (12) | 4 (5) | 157 | 141 | 8 (14) |
| passo | 22 (24) | 4 (5) | 171 | 138 | 9 (14) |
| corrida | 16 (16) | 4 (5) | 118 | 129 | 9 (14) |
| `attack`, 13 | 4 (6) | 3 (6) | 31 | 132 | 9 (13) |
| `attack`, 17 | 7 (8) | 3 (5) | 26 | 130 | 9 (12) |
| `hit` | 15 (16) | 4 (5) | 122 | 138 | 9 (14) |
| `alert`, 13 | 11 (13) | 5 (6) | 187 | 140 | 9 (14) |
| braços à frente, erguidos, cruzados | 10 (12) | 5 (5) | sem chuço | 141 | 8 (11) |
| cabeça 40° aos lados, 25° para baixo | 10 (12) | 4 (5) | 157 | 130 | 6 (10) |
| deitado (`death`, repouso) | 6 (10) | 5 (6) | 389 | 146 | 9 (15) |
| coxas a 60° e -30°, agachado, sentado | ver limites | 4 (5); sentado, ver limites | 167 ou mais | 113 | 7 (10) |

Na leve a distância da haste não serve: a haste só tem vértices nas pontas. O chuço e as poses são os mesmos.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`).
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `garcia-barreiro_mixamo.fbx`. As ações voltam sem chuço, faixa nem barra animados: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `garcia-barreiro.glb` ou `_leve.glb`.

## Desvios do design
- **Um só visual**, por ordem do Diretor: sem `opc_touca`, `opc_capuz` nem `opc_barba`. A touca está na malha.
- **Sem `sec_gorro`:** o gorro vai com `Head`. O jogo já não pode rodá-lo 180° para variar as mossas.
- **Quatro `sec_barra_*` a mais:** 58 ossos, e não 55. Só com `Hips` e `UpLeg` a coxa rasgava o lado da barra.
- **Gorro subido e menor:** beira a z 1707, e não 1694, inclinado 5° para trás, escala 0,895 × 0,97 × 0,885. Na posição do design tapava os olhos. `props.py` ficou como estava.
- **Ombros:** `pecas.ALVOS` alarga-os, e ajusta também pescoço, olhos e orelhas.
- **Repouso da `death` a 396 de alto,** no joelho direito. O alto do gorro fica a 243.
- **Câmera:** acertei `design.md`, `design.json` e `prompts-imagem.md` para 42° e 11 mm por píxel. A coluna de 100 px passou a ser a escala do jogo.

## Limites conhecidos
- **Coxas dobradas a 60° ou mais:** a medida acusa a perna 37 a 50 dentro da barra (coxas, agachado, sentado), e o tronco 49 dentro do gibão no sentado. É a dobra da virilha, onde o pano se amassa em si mesmo. Nas
  imagens nada fura, mas a medida não o prova.
- **Faixa ao pé da gola:** na pose de prova `attack` 13 a medida acusa um único vértice da beira da faixa (ombro direito, junto da gola) 15 dentro do gibão. Na imagem não se vê furo.
- **`_mixamo.fbx`:** o fundo do fundilho ainda tem a UV antiga, num ponto só. A cor lá é castanha escura, sem vermelho; só a máscara de variação não o apanha.
- **Leve, por cima do nó:** a beira da faixa afasta-se do gibão no lado esquerdo e deixa uma fresta. Já lá estava; no jogo é cerca de um píxel.
- **Leve, sentado:** duas lascas de gibão com menos de 10 rompem a faixa no ombro direito. No jogo é menos de um píxel.
- **Leve, de perto:** sobrancelhas partidas, olhos duros, beira da faixa em degraus. Para retrato, use a cheia.
- **`attack` visto de frente a 42°:** o chuço aponta para a câmera e encurta. A estocada lê-se de lado e a 45°.
- **Braços cruzados:** a pose só prova o pano; as mãos não pousam nos braços.
- **Agachado:** as pontas da faixa ficam espetadas para fora 36°.

## Dúvidas respondidas pelo Diretor
- Variação só de cor chega.
- O repouso da `death` pode ficar a cerca de 400, desde que a folha direita da barra assente na coxa e não fique em pé como um tubo.
