# Caçador Sombrio: modelo 3D (forma)

Malha, esqueleto e pesos, a partir de `design.md` (capa B, capuz na cabeça). As cores são simples por peça: a pintura final é do setor de materiais.

## Ficheiros
| Ficheiro | O que é |
|---|---|
| `cacador-sombrio.glb`, `.fbx` | versão cheia, atlas 2048 |
| `cacador-sombrio_leve.glb`, `.fbx` | versão leve, atlas 1024 |
| `modelo.py` | refaz tudo: `bash estudio/setup.sh`, depois `python3 personagens/cacador-sombrio/modelo.py` |
| `esqueleto.py`, `fina.py`, `capa_fina.py`, `pecas_cacador.py`, `parte.py`, `montar.py` | ossos; formas finas do desenho; capa; peças do jogo; ferramentas |
| `planta.py`, `relevo.py`, `rosto.py`, `cores_simples.py`, `exporta.py` | UV, relevo, idade da cara, cor simples (a pintura final está em `pintura.py`), gravação |
| `pintura/zonas.png`, `.json` (e `_leve`) | planta do atlas: uma cor por peça, com nomes |
| `poses.py`, `medir.py`, `provas.py` | poses de prova e assentar da capa; medidas; imagens em `renders/` |

Com tudo por calcular demora uns 11 minutos. A pasta de trabalho é a variável `CACADOR_TRAB` ou a pasta temporária do sistema.

## Peças
| Peça da ficha | Objetos no código | Técnica | Ossos |
|---|---|---|---|
| cara e pescoço | `cara`, `olho_*`, `sobrancelha_*` | redução da cabeça do desenho; sai a pele que a máscara tapa | `Head`, `Neck` |
| meia máscara | `mascara` | redução da forma fina | `Head` |
| capuz e gola | `capuz`, `capuz_ponta`, `capuz_gola` | redução; gola em linhas certas | `Head`, `Neck`, `Spine2`, `sec_capuz` |
| gibão com mangas | `gibao`, `gola_la`, `carcela` | uma malha soldada, sovacos fechados | coluna, `Shoulder`, `Arm`, `ForeArm`, `Hips`, `UpLeg` |
| peitoral e lâminas | `peitoral`, `peitoral_lamina_*` | redução | `Spine1`, `Spine2`; a lâmina de baixo também `Spine` e `Hips` |
| fechos do lado | `correia_lado_*`, `fivela_lado_*` | fita e aro | `Spine1`, rijos |
| cintos, fivelas, tira | `cinto_largo`, `cinto_estreito`, `fivela_*`, `cinto_tira` | anel assente na roupa, aro, fita | `Hips`; tira em `sec_tira` |
| língua e correia | `lingua`, `correia_capa`, `fivela_capa` | redução e fita | os da manga que está por baixo; correia em `Spine1`, `Spine2` |
| broche | `broche_aro`, `broche_placa`, `broche_luz` | polígonos | `Spine2`, rijo |
| ombreira direita | `ombreira_0` a `_2`, `correia_ombreira`, cravos | redução | `RightShoulder`, `sec_ombro_D`, `RightArm` |
| capa | `capa_fora`, `capa_dentro`, `capa_beira` | pano simulado, acertado às larguras da ficha; duas folhas | `Spine2`, `sec_capa_*` |
| marca | `marca_vivo`, `marca_luz` | chapa saliente 6 mm sobre a capa | `Spine2`, rija |
| luvas | `luva_E`, `luva_D` | redução, 5 dedos | mãos e dedos |
| braçal, punho | `bracal`, `correia_bracal_*`, `fivela_bracal_*`, `punho` | redução, fitas | `LeftForeArm`; `RightForeArm`, rijos |
| calças, coxotes | `calca_*`, `coxote_*` | redução; debaixo da aba seguem a aba | `Hips`, `UpLeg`, `Leg` |
| botas | `bota_*`, `bota_dobra_*`, `bota_correia_*`, `bota_fivela_*` | forma própria de 0,300; fita; aro | `Leg`, `Foot`, `ToeBase` |

No ficheiro tudo isto é uma malha, `cacador`, com um material opaco e um esqueleto de 62 ossos (52 Mixamo e 10 `sec_*`), em T-pose.

## Números
| Medida | Ficha | Cheia | Leve |
|---|---|---|---|
| Triângulos | 17 800 / 6000 | 17 771 | 5797 |
| Ossos; influências | 62; 4 | 62; 4 | 62; 4 |
| Altura (m) | 1,90 ± 0,02 | 1,902 | 1,900 |
| Bota: comprimento (m) | 0,300 | 0,303 | 0,304 |
| Capuz: largura (m); folga máxima ao crânio (mm) | 0,215; 30 | 0,212; 29 | 0,208; 29 |
| Capa: largura a z 1,60 / 1,45 / 1,14 / 0,55 / 0,34 (m); barra 0,33 | 0,32 / 0,33 / 0,24 / 0,30 / 0,33 | 0,311 / 0,329 / 0,241 / 0,298 / 0,319 | 0,309 / 0,326 / 0,241 / 0,298 / 0,319 |
| Folga da capa em descanso (mm) | 12 | 13,8 | 13,4 |
| Folga da capa: corrida, calcanhar alto, esq. / dir. (mm) | -5 | 1,8 / 0,2 | 0,0 / 8,6 |
| corrida, impulso | -5 | -2,4 | 1,5 |
| agachado | -5 | 14,9 | 17,7 |
| rolar, três quadros | -5 | -3,6 | -1,9 |
| Ombreira atravessa gola / capa: braço a 0° (mm) | 3 | 0,0 / 0,0 | 0,0 / 0,0 |
| a 90° | 3 | 0,0 / 0,0 | 0,0 / 0,5 |
| a 140° | 3 | 0,0 / 0,8 | 0,0 / 1,7 |
| a puxar o arco | 4 | 0,0 / 1,6 | 0,0 / 1,2 |
| Mão fechada em Ø 30 mm: entra, esq. / dir. (mm) | 3 | 2,1 / 2,0 | 1,4 / 0,2 |
| Armas à capa, pose de apresentação: arco / adagas / besta / armadilhas (mm) | 20 | 25 / 22 / 24 / 199 | 29 / 22 / 25 / 197 |
| Armas aos braços, mesma pose (mm) | 30 | 39 / 44 / 37 / **17** | 40 / 44 / 37 / **17** |
| Armas a correr: a mais perto da capa (mm) | 20 | 93 | 93 |
| UV: a maior sobreposição num encaixe |  | 0,03 % | 0,07 % |
| UV, píxeis por metro: capa por fora / marca |  | 849 / 1409 | 431 / 806 |
| capuz / cara |  | 1103 / 1455 | 518 / 638 |
| gibão / peitoral / ombreira |  | 495 / 791 / 770 | 231 / 391 / 364 |
| luvas / calças / botas |  | 1190 / 656 / 708 | 565 / 328 / 288 |

Folga menor que zero é capa dentro da roupa. A negrito, o que falha.

**Triângulos por encaixe (cheia / leve):** corpo 3310 / 1106; peito 6166 / 1920; capa 2595 / 825; braços 3142 / 1116; pernas 1042 / 414; pés 1516 / 416. Dentro deles: gibão 2840 / 788, capuz e gola 1642 / 504, ombreira com correia 963 / 337, luvas 2300 / 900.

**`estudio/inspecionar_glb.py`:** `"problemas": []` na cheia e na leve.

## Retoques depois da aprovação da forma
- **Capa:** as beiras da racha enrolam até ao joelho e fecham na ponta; a barra ondula. As três pregas de cima de cada lado têm fundo, comprimento e linha diferentes.
- **Botas:** cano liso, com poucas dobras no tornozelo. Pé refeito, sem salto, sola com 8 mm à vista.
- **Ombro esquerdo:** redondo com a mão na anca.
- **Cara:** a máscara encosta à pele. A idade está só na testa, nas pálpebras e nas olheiras (`rosto.py`, relevo e sombra).
- **Gola:** duas dobras moles à volta do pescoço e linha de cima irregular. Sobre a ombreira, a aba sobe com a clavícula direita.
- **UV:** luvas, fivelas e gibão abertos de novo; antes saíam em triângulos soltos ou em pedaços rasgados.

As quatro diferenças à ficha (clavícula na ombreira, gola com a cabeça, `sec_capa_M` até 30° a rolar, língua com a manga) foram aprovadas e estão em `design.md` e `design.json`.

## Simplificações
- Rugas, costuras, ramos lavrados e gomos finos estão no relevo, não na malha.
- Na leve, as sobrancelhas, os cravos, e as fivelas do braçal e das botas não são malha; só as sobrancelhas estão pintadas.

## Para a pintura
**Repintar sem refazer a malha.** Criar `pintura.py` nesta pasta, com a função `pinta(partes, m, todas)`, igual à de `cores_simples.py`, que serve de modelo. Devolve `cor`, `normal`, `orm` e `emissao` (0 a 1, no tamanho de `m["normal"]`). Havendo `pintura.py`, o `modelo.py` usa-a em vez das cores simples.

```bash
python3 modelo.py                          # uma vez, para encher a pasta de trabalho
python3 modelo.py --pinta capa --exporta   # repinta só um encaixe e grava os quatro ficheiros
python3 modelo.py --pinta --exporta        # repinta tudo
```
Não usar `--so` nem `--assa`: o primeiro refaz a malha, o segundo a UV e o relevo. A pasta de trabalho tem de sobreviver entre corridas (`CACADOR_TRAB`).

**Zonas.** `pintura/zonas.png` (2048) e `zonas_leve.png` (1024): uma cor chapada por peça, preto onde está vazio. O `.json` dá, por nome de peça, a cor, o encaixe, a matéria da paleta, a caixa em píxeis e, em `tambem`, a peça do lado direito que usa a mesma pintura. Braços (só as luvas), pernas e pés partilham a pintura entre os dois lados: o que se pinta num aparece espelhado no outro.

**Mapas que `m` traz**, ao dobro do tamanho final, menos `normal` e `id`:

| Chave | O que é |
|---|---|
| `zona`, `zonas` | número da peça em cada píxel (0 = vazio) e a lista dos nomes: peça `zonas[n - 1]` |
| `ids` | matéria, pela ordem de `relevo.IDS` |
| `P`, `n0` | posição (m) em T-pose e normal da malha |
| `quina` | 1 = aresta gasta; negativo = fundo de dobra; 2 = beira da capa |
| `beira` | distância (m) à beira aberta da peça, até 0,08 |
| `tela` | só na capa: planta do pano em metros, sem distorção |

**Luz.** Só duas peças acendem: `marca_luz` (1,0) e `broche_luz` (0,5), por `cores_simples.ACESO`. O reflexo violeta na capa, à volta da marca, está pintado em `pintura.py`; a distância usada é `capa_fina.marca(x, z)`, negativa dentro da seta.

**Pespontos** (pontos de 0,009 a cada 0,015, a 0,012 da beira):
- seguir `beira` = 0,012 em `capa_fora`, `capa_dentro`, `capuz_gola`, `peitoral`, `peitoral_lamina_*`, `ombreira_*`, `coxote_*`, `bota_dobra_*`, `bracal`, `punho`, `mascara`, cintos e correias;
- ao meio da capa, em `P` x = 0, de z 1,10 até à gola, parando 0,03 antes da marca por baixo e por cima;
- no gibão: barra, rachas e costura por baixo de cada manga;
- algumas peças têm beiras escondidas por baixo de outras, e `beira` também as conta: confirmar à vista.

**Costuras da UV:** gibão em duas frentes, costas e duas mangas (abertas por baixo); luva em palma e dorso; capa a meio das costas, do pescoço à ponta da racha, debaixo do pesponto. Densidades na tabela de números.

## Pontos fracos
- **Capa a mexer:** só assenta bem com os ângulos de `poses.pano`; com rotação à mão ou mola sem colisão atravessa as pernas. Há que gravar os ângulos em cada ação.
- **Rolar e impulso:** a capa entra até 3,6 mm na roupa. Não se nota à distância de jogo.
- **Agachado:** a ponta da barra fica a 12 mm do chão.
- **Beiras enroladas:** de muito perto vê-se que o rolo é facetado.
- **Braço esquerdo muito levantado:** fica um vinco no cimo do ombro a 90° e a 140°.
- **Máscara:** fica um degrau pequeno ao lado esquerdo do nariz.
- **UV da leve:** o gibão tem ilhas miúdas nas dobras escondidas debaixo do peitoral e dos cintos.

## Como usar
- **Godot:** importar o `.glb`; em Skeleton3D, Retarget com um BoneMap `SkeletonProfileHumanoid` (reconhece os nomes Mixamo). Os `sec_*` ficam de fora do mapa. Luz: `emission_energy_multiplier` 0,7 parado, 1,3 no golpe, 0 na morte.
- **Unity:** importar o `.fbx`; Rig, Animation Type `Humanoid`. Nos `sec_*`, usar o que as ações trouxerem ou uma mola por cima. O FBX não leva a emissão ligada com a força certa: confirmar o mapa e a intensidade no material.
- **Mixamo:** enviar o `.fbx`; os ossos já têm os nomes. Os `sec_*` podem perder-se nas animações descarregadas, e a capa fica então rija.
- **Web (three.js):** `GLTFLoader`; `material.emissiveIntensity` controla a luz.
- **Capa em movimento:** `poses.pano(e)` procura os ângulos dos `sec_capa_*` para qualquer pose. Serve para gravar as ações.

## Dúvidas para o Designer
1. **Aljava:** para ficar a 20 mm da capa na pose de apresentação, a boca teve de sair 40 mm (x -0,27), e não 20. Serve?
2. **Armadilhas:** com a mão na anca ficam a 17 mm do braço, e a ficha pede 30. Com o braço caído, ficam a 48 mm. Aceita-se na pose de apresentação?
