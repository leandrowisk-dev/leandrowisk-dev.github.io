# Dórdia Salgueiro, "a que ficou no Vale": modelo

Mulher de véu largo de lençol, vela na palma e colar de nove tabuinhas. O corpo, a roupa e a colocação dos props estão em `pecas.py`; o véu em `veu.py`;
as poses de prova em `pose.py`; prato, colar e matraca vêm de `props.py`. O resto vem de `../camponeses/comum/`. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/dordia-salgueiro/modelo.py               # cheia, leve, imagens, medidas e tamanho de jogo
... modelo.py cheia | leve                                   # só uma versão, com as imagens dela
... modelo.py imagens cheia | leve                           # refaz as imagens sem exportar
... modelo.py jogo                                           # só tamanho_jogo.png (precisa das duas versões já renderizadas)
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 993 (limite 18 000) | 10 306 | 2048, 54% ocupado | 0,8 px/mm | 52 + 11 | 4, soma 1,0 |
| Leve | 4 982 (limite 5 000) | 3 293 | 512, 53% ocupado | 0,19 px/mm | 52 + 11 | 4, soma 1,0 |

Uma malha, um material opaco de duas faces, escala 1. A chama é emissão no **mesmo** material (mapa `_emissao`, força 1,2; preto no resto do atlas).
`_leve.glb`: 440 kB. UV: 59 texels repetidos na cheia, 25 na leve. `_mixamo.fbx`: só os 52 ossos. Altura 1,60 m.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; sob a roupa não existe | os do corpo | 4 273 |
| `cabelo` | `cabelo`, `sobrancelha` | calota com risca ao meio, só o que a beira do véu mostra | `Head` | 297 |
| `vestido` | `vestido_corpo`, `vestido_cintura`, `gola`, `manga_*`, `manga_boca_*` | cascas do corpo; por baixo do véu afinam até 14 mm para não o furar | tronco, `Arm`, `ForeArm` | 2 459 |
|  | `vestido_saia`, `saia_avesso` | grade com dez pregas, avesso na barra | `Hips`, `UpLeg`, `sec_saia_*` | 1 996 |
| `cinto` | `cinto` | tira, nó à esquerda e duas pontas | `Hips` | 408 |
| `sapatos` | `sapato_*`, `tira_*`, `meia_*` | casca do pé, sola, tira com nó | `Leg`, `Foot`, `ToeBase` | 1 096 |
| `veu` | `veu`, `veu_beira`, `veu_avesso` | grade desenhada na pose parada (ver abaixo) | `Head`, `Neck`, `Spine2`, `Arm`, `ForeArm`, `sec_veu_*` | 5 372 |
| `colar` | `colar` | Props, assente no peito | `Neck`, `sec_colar` | 864 |
| `prato_e_vela`, `chama` | os mesmos | Props | `sec_prato`, `sec_chama` | 630 |
| `matraca` | `matraca` | Props, deitada no declive da saia | laçadas em `Hips`; tábuas com a saia onde encostam | 516 |
| (sem peça) | `forro` | versos que alguma pose mostra (`comum/avesso.py`) | os da peça de fora | 82 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. As cores e o relevo do atlas são provisórios;
listas, pesponto, vinco do lençol e pó da barra já estão no sítio certo, e saem de `veu.py`.

## Como o véu foi feito
É **desenhado, não simulado**. Experimentei uma simulação de pano por código e deitei-a fora: escorregava da cabeça e atravessava o braço. O que ficou, por ordem:
1. A forma é traçada **na pose parada, por cima do vestido**: larguras, doze pregas desiguais, rugas da têmpora, fenda da frente.
2. O pano que ficou dentro do corpo sai pela direção de fora, até pousar com 3 mm de folga.
3. Ganha até 22 mm de sobra nos sítios que os braços puxam nas sete poses de ação, e o vestido por baixo perde até 14.
4. Vai à T-pose pelo inverso da mistura dos ossos. Assenta ao milímetro na parada; **na T-pose parece uma asa aberta: é esperado**.
5. O avesso tem a mesma grade da frente e afasta-se dela onde, com o braço erguido, a atravessava.

O prato está colado à palma também na T-pose, por isso ali aparece **de cabeça para baixo**. Com a palma para cima fica de pé.

## Para o Animador: como mexer o véu
A regra completa está em `pose.veu` e `pose.por_fora`; pode ser chamada quadro a quadro.
- `sec_veu_E/D`: a cabeça do osso anda **85%** do que o meio do antebraço andou em relação à T-pose, e o osso pende a prumo. **Nunca mais para dentro do que na parada**: é isto que impede a manga de furar o pano.
- **O braço que sai do pano** (`attack` a direita, `alert` a esquerda): esse lado segue só **60%** e a beira da frente recua 20 a 25° em volta da vertical. Com 85% o antebraço fura o pano em vez de sair pela fenda. No `hit`, 50%.
- `call-loop`: mais 8° para fora em cada lado. É o que dá as asas.
- `sec_veu_T1` fica com as costas quando ela se inclina para a frente; `T2` procura o prumo (60%). A saia empurra-os para fora.
- `sec_saia_F` e `T` (meio da frente e das costas) só obedecem ao peso: o pano cai entre as pernas. Assente com `comum/pose.soltar_saia`, com os sapatos na lista de obstáculos.
- **No chão** (sentada, ajoelhada) essa conta não serve: rode à mão, em X. Sentada: `FE` e `FD` -90, `F` -86, `T` 72.
- `sec_colar` pende a prumo; com o tronco para trás, vai com o peito.

## Poses testadas, versão cheia (mm; negativo = atravessa)
| Pose | Perna × vestido | Vestido × véu | Manga × véu | Cabeça × véu | Chama ao linho | Estica (p99) |
|---|---:|---:|---:|---:|---:|---:|
| parada | 16,6 (0 de 89) | 7,1 (0 de 233) | 6,5 (0 de 76) | 3,3 (0 de 268) | 118 | 1,0 |
| passo | 3,8 (0 de 100) | 2,4 (0 de 252) | 7,1 (0 de 73) | 2,9 (0 de 276) | 114 | 1,09 |
| corrida | 5,4 (0 de 78) | 2,3 (0 de 241) | -1,2 (1 de 67) | 2,9 (0 de 278) | 114 | 1,36 |
| recolhe (`attack`, 12) | 3,3 (0 de 142) | 1,0 (0 de 220) | -14,8 (2 de 87) | 3,3 (0 de 272) | 96 | 1,36 |
| golpe (`attack`, 16) | 3,4 (0 de 155) | 2,3 (0 de 225) | -19,1 (3 de 71) | 2,9 (0 de 303) | 99 | 1,91 |
| alerta (`alert`, 12) | 16,6 (0 de 89) | 5,8 (0 de 221) | -13,2 (1 de 75) | 3,3 (0 de 291) | 227 | 2,01 |
| chamar (`call-loop`) | 16,6 (0 de 89) | 2,9 (0 de 254) | -12,5 (3 de 74) | 2,9 (0 de 309) | 170 | 2,02 |
| chamou (`call_end`, 16) | 16,6 (0 de 89) | 4,8 (0 de 226) | 7,6 (0 de 67) | 3,3 (0 de 264) | 124 | 1,23 |
| encolhe (`hit`) | 4,5 (0 de 136) | 5,9 (0 de 178) | 19,8 (0 de 30) | 3,3 (0 de 276) | 156 | 1,55 |
| cabeça 40° à esquerda, 25° para baixo | 16,6 (0 de 89) | 7,0 (0 de 210) | 6,5 (0 de 77) | 2,9 (0 de 290) | 118 | 1,34 |
| cabeça 40° à direita, 25° para baixo | 16,6 (0 de 89) | 4,8 (0 de 211) | 6,5 (0 de 76) | 3,3 (0 de 300) | 118 | 1,36 |
| braços erguidos (prova) | 15,8 (0 de 93) | 4,1 (0 de 146) | 6,9 (0 de 32) | 3,3 (0 de 331) | 250 | 3,06 |
| ajoelhada (prova) | 3,4 (0 de 75) | 3,3 (0 de 302) | 4,6 (0 de 82) | 2,9 (0 de 277) | 123 | 1,85 |
| sentada (`death`, 26) | -11,7 (12 de 161) | -31,9 (2 de 240) | -5,0 (3 de 73) | 3,3 (0 de 276) | 152 | 2,07 |
| deitada (`death`, 74) | 10,5 (0 de 225) | 4,0 (0 de 214) | 1,0 (0 de 63) | 2,9 (0 de 305) | 111 | 2,4 |

"Atravessa" conta amostras. Manga × véu no golpe, no alerta, no recolhe e no chamar é o punho a sair pela beira do pano, não um furo.
Parada: véu 750 × 503, de z 447 a 1591; mão direita à matraca 110; chama ao rosto 317; solas a 0,0. Asas abertas: 1 200.
Cabeça a 40° para os dois lados e 25° para baixo: sem buraco na nuca nem no queixo, nas duas versões.

## Ossos extras
`sec_prato` (filho de `LeftHand`, palma, +Z para cima) e `sec_chama` (filho dele, no pavio: aceita escala 0,001 para apagar); `sec_colar`, `sec_veu_T1`, `sec_veu_E`, `sec_veu_D` (filhos de `Spine2`);
`sec_veu_T2` (filho de `T1`); `sec_saia_FE/FD/F/T` (filhos de `Hips`). Todos aceitam giro, posição e escala.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Material de duas faces e emissão ligada.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `dordia-salgueiro_mixamo.fbx`. As ações voltam sem pano nem prato animados: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `dordia-salgueiro.glb` ou `_leve.glb` (longe, muitas em cena).

## Desvios do design
- **Fenda mais larga:** 187 no pescoço (z 1350), 453 na cintura, 353 na barra, contra 150, 240 e 320. Abri-a para as mãos, a vela e o colar se verem a 52°. Valeu a silhueta.
- **Largura na barra** 750 e não 700. **Asas de 1 200** e não 1 250.
- **Véu feito na pose parada**, e não a meio caminho da de chamar: a parada é a que mais se vê. O preço está na coluna "Estica".
- **Esticamento acima de 1,6** no golpe, no alerta e no chamar (até 2,02 no p99), em dobras junto do ombro. Não se vê nas imagens; numa textura de trama pode ver-se.
- `sec_veu_E/D` a **85%** do antebraço, e não 70%.
- **Matraca:** as tábuas vão com a saia, e não com `Hips`. Presas ao quadril, metade entrava na saia no `hit`. Tomba 3° para trás em vez de 13°.
- **Golpe (pose de prova):** a mão esquerda está em (215, -250, 1000) e não atrás, em (230, 40, 1010): ali a chama ficava encostada ao linho. A palma direita chega a (-45, -780, 1300), 120 antes do alvo.
- **Emissão da chama 1,2**, não 4,0: decisão de Props, com 4 saía branca.

## Limites conhecidos
- **Braços acima da cabeça** (não é ação dela): o pano dobra em bico atrás dos ombros e estica até 3,06.
- **Ajoelhada** (prova): a saia de trás levanta para cobrir os pés e, vista por trás, mostra o vão. A barra passa abaixo do chão, que nas fotos está lá, como no jogo.
- **Sentada:** 12 pontos da perna passam até 11,7 mm na saia; assente quadro a quadro.
- **Deitada:** o pano é uma pose com giros fixos; os cantos do véu e da barra ficam no ar. A `death` tem de os assentar.
- **Prato, vela e chama somam 630 triângulos**, contra 500 do design. Cabe no total.
- **Leve:** as listas ficam serrilhadas de perto (512 px); as marcas das tabuinhas são manchas; laçadas e nó do colar não existem; dedos com menos lados.
- O `forro` só cobre o que se vê nas poses dela. Câmera por baixo ainda acha versos.

## Dúvidas para o Designer
- A fenda pode ficar com a largura medida acima?
- No `attack`, a vela pode ficar à frente da anca, em (215, -250, 1000)? Atrás dela, por dentro do pano, não há 90 mm de folga à chama.
- As asas de 1,2 m chegam? O design pede 1,25.
