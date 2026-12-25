# Egas Lamoso, "o Fiel": modelo

Homem de garnacha até o chão, corrente de estanho de ombro a ombro e vara com a pedra pendurada. O corpo, a cota e a colocação dos props estão em `pecas.py`; a
garnacha em `garnacha.py`; as poses de prova em `pose.py`; vara, corrente curta, pedra e corrente de ofício vêm de `props.py`. O resto vem de `../camponeses/comum/`,
sem alteração. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/egas-lamoso/modelo.py                    # cheia, leve, imagens, medidas e tamanho de jogo
... modelo.py cheia | leve                                   # só uma versão, com as imagens dela
... modelo.py imagens cheia | leve                           # refaz as imagens sem exportar
... modelo.py jogo                                           # só tamanho_jogo.png (precisa das duas versões já renderizadas)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 15 810 (limite 18 000) | 9 916 | 2048, 69% ocupado | 0,70 px/mm | 52 + 12 | 4, soma 1,0 |
| Leve | 4 808 (limite 5 000) | 3 761 | 512, 61% ocupado | 0,17 px/mm | 52 + 12 | 4, soma 1,0 |

Uma malha, um material opaco de duas faces, escala 1. `_leve.glb`: ~465 kB. UV: 27 texels repetidos na cheia, 180 na leve. `_mixamo.fbx`: só os 52 ossos. Altura 1,89 m
com cabelo e sola.

**Silhueta a 52° e 64 px: passa.** É o único bloco alto e inteiro até o chão, com arco claro e pedra redonda ao lado, contra o Soeiro, a Dórdia, os dez camponeses e o
Venâncio. Em cinza, o mais próximo é a Guiomar: mais baixa, com cintura e com o disco da tampa. Ver `tamanho_jogo.png`.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| corpo, olhos | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; sob a roupa não existe | os do corpo | 3 591 |
| cabelo e barba | `cabelo`, `barba`, `sobrancelha` | calotas; a barba traz o bigode e acaba em linha reta | `Head` | 782 |
| cota e gola | `cota_*`, `cota_boca_*`, `botoes_*`, `gola` | casca do braço, só o que a manga deixa ver | `Arm`, `ForeArm`, `Neck`, `Spine2` | 1 508 |
| garnacha | `garnacha_ombros` | casca do tronco, cava própria | tronco, `Shoulder`, `Arm` | 739 |
|  | `manga_*`, `manga_fita_*`, `manga_forro_*` | folha aberta à frente, desenhada na pose parada | `Arm`, `sec_manga_*` | 1 848 |
|  | `garnacha_saia`, `garnacha_fita`, `saia_avesso` | grade de doze pregas, fita de forro, avesso escuro na barra | `Hips`, `UpLeg`, `sec_garnacha_*` | 2 160 |
| sapatos | `sapato_*`, `meia_*` | casca do pé, sola | `Leg`, `Foot`, `ToeBase` | 873 |
| corrente de ofício | `corrente_de_oficio` | Props, elo a elo sobre o pano | um peso igual em cada elo; medalha e elos da frente em `sec_medalha` | 1 804 |
| vara | `vara` | Props | `sec_arma` | 762 |
| corrente curta, pedra | os mesmos | Props | `sec_pedra_1`, `sec_pedra_2` | 1 302 |
| (sem peça) | `forro` | versos que alguma pose mostra (`comum/avesso.py`), menos os que uma dobra viraria para fora | os da peça de fora | 441 |

Superfícies para Materiais: as chaves de `design.json["superficies"]`, no atributo de face `superficie`. Cores e relevo do atlas são provisórios. Rugas, pó da barra e
costura da fita já estão no sítio certo e saem de `garnacha.py`.

## Como a garnacha foi feita
1. Ombros, mangas e corrente são traçados **na pose parada** e vão à T-pose pelo inverso da mistura dos ossos. Assentam ao milímetro na parada; **na T-pose as folhas
   abrem-se em arco e alguns elos dos ombros entram no pano: é esperado.**
2. Na parada os braços já rodaram sobre si (-49° o esquerdo, +40° o direito). A abertura de cada manga é posta à frente do braço **como ele está ali**, por isso as duas não
   são espelho uma da outra.
3. A folha fica sempre atrás do cotovelo.
4. A saia tem duas filas de ossos ao meio (`F`/`FF`, `T`/`TT`): o pano cai entre as pernas e cobre o pé de trás no passo.

## Para o Animador
A regra completa está em `pose.fim`; pode ser chamada quadro a quadro, com `c.pecas` montado, e na ordem dela: saia, mangas, folhas, medalha.
- **Mangas** (`pose.mangas`): o osso pende a prumo, virado com o peito. Quando o braço roda, a folha tem de virar com ele, senão vinca na cava. A função procura o giro em
  volta da vertical que menos a vinca. Valores achados (graus; + = anti-horário visto de cima):

  | Pose | Esquerda | Direita |
  |---|---:|---:|
  | parada, passo, corrida | 0 a 5 | -1 a 5 |
  | `attack`, 13 / 20 | -24 / -22 | 9 / 14 |
  | `attack_2`, 20 / 31 | 3 / **-32** | **64** / 17 |
  | `alert`, 13 | -3 | 9 |
  | `order`, 34 | -5 | -24 |
  | `call_group`, 20 | 0 | 23 |

  Entre poses, **interpole estes graus** em vez de procurar em cada quadro: a procura pode saltar de um lado para o outro.
- **Folha contra saia** (`por_fora`): abre só o que a saia empurra, até 20°. **Cotovelo** (`atras_do_cotovelo`): no `attack` a folha direita recua 31° no quadro 13 e 12° no 20.
- **`sec_medalha`** pende a prumo e gira até pousar no peito (`pose.medalha`): entra no máximo 3,4 na lã. Com o tronco a virar são 2 a 6° para fora.
- **`sec_garnacha_*`**: `comum/pose.soltar_saia`, com sapatos e fita na lista. `FF` e `TT` são filhos de `F` e `T`.
- **No chão** essa conta não serve: rode à mão, em X. Ajoelhado: `FE`/`FD` -6, `F` -5, `T` 47, `TT` 51, com os calcanhares 10° para dentro. Sentado: `FE`/`FD` -97, `F` -93, `FF` -3,
  `T` 62, `TT` 27.
- **Pedra**: `props.pendurar_livre` mantém-na a prumo e desvia-a da vara. Nos golpes o rumo é o argumento `para` de `pose.vara`.
- **`attack_2`, 31:** com a palma direita no ponto do design a haste cortava a barriga. Está em **(140, -480, 1150)**, ~100 mais à frente, com a bacia a (-30, +20) e o tronco a -20°.
- **`hit`:** o peito vira 15° **para a direita**. Para a esquerda, o braço furava a folha.
- **Barra:** nas poses de prova desce a -11 na corrida e -37 na estocada. O design pede sempre acima de 5: suba a bacia um pouco ou abra `F` e `T`.

## Poses testadas, versão cheia (mm; negativo = atravessa)
| Pose | Perna × saia | Tronco × garnacha | Vara à garnacha | Pedra à garnacha | Pedra à cabeça | Barra, z |
|---|---:|---:|---:|---:|---:|---:|
| parada | livre | 8,7 (0 de 153) | 34 | 302 | 460 | 15 a 74 |
| passo | 37,5 (0 de 1) | 9,2 (0 de 152) | 39 | 330 | 457 | 1 a 97 |
| corrida | 30,5 (0 de 3) | 9,3 (0 de 153) | 78 | 455 | 558 | -11 a 148 |
| mede (`attack`, 13) | livre | 8,7 (0 de 149) | 50 | 765 | 1 305 | -12 a 55 |
| estocada (`attack`, 20) | 6,7 (0 de 22) | 10,6 (0 de 150) | 35 | 716 | 1 289 | -37 a 96 |
| pesa (`attack_2`, 20) | livre | 7,7 (0 de 158) | **17** | 422 | 769 | -17 a 45 |
| varre (`attack_2`, 31) | 39,2 (0 de 4) | -41,9 (3 de 153) | 18 | 696 | 1 062 | -32 a 49 |
| encolhe (`hit`) | livre | 6,7 (0 de 152) | 29 | 285 | 411 | -11 a 52 |
| alerta (`alert`, 13) | livre | 7,0 (0 de 152) | 85 | 693 | 770 | 15 a 74 |
| ordem (`order`, 34) | livre | 9,3 (0 de 162) | 59 | 183 | 658 | 15 a 74 |
| chamar (`call_group`, 20) | livre | 9,4 (0 de 152) | 236 | 151 | 671 | 15 a 74 |
| cabeça 40° à esquerda, 25° para baixo | livre | 6,7 (0 de 151) | 34 | 302 | 487 | 15 a 74 |
| cabeça 40° à direita, 25° para baixo | livre | 4,7 (0 de 153) | 34 | 302 | 391 | 15 a 74 |
| braços erguidos (prova) | livre | 5,0 (0 de 144) | 363 | 754 | 799 | 28 a 80 |
| ajoelhado (prova) | livre | 6,7 (0 de 152) | 100 | 628 | 574 | no chão |
| sentado (prova) | -39,4 (21 de 80) | -39,4 (3 de 156) | 148 | 1 068 | 950 | no chão |
| deitado (`death`, 76) | livre | 7,8 (0 de 155) | 74 | 1 021 | 1 177 | no chão |

"Atravessa" conta amostras contra a **pele inteira**, que na malha entregue não existe debaixo da garnacha: o que está negativo no varre e no sentado não aparece nas imagens. "Livre" = não há perna
a menos de 60 do pano.
Parada: ferro (-420, -170, 0), pedra (-574, -320, 1689), solas a 0. Ombros 624, barra 836 × 742 (leve: 621 e 821 × 719).

## Ossos extras
`sec_arma` (filho de `RightHand`, na palma, +Z para a cabeça de ferro), `sec_pedra_1` (filho dele, na ponta do braço), `sec_pedra_2` (filho de `sec_pedra_1`, na argola); `sec_medalha` (filho de `Spine2`);
`sec_manga_E/D` (filhos de `LeftArm`/`RightArm`); `sec_garnacha_FE/FD/F/T` (filhos de `Hips`), `FF` e `TT` (filhos de `F` e `T`). Todos aceitam giro, posição e escala.

Na T-pose a vara está deitada para a frente, colada à palma. Com o polegar para cima fica em pé, também no arquivo de 52 ossos.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Material de duas faces.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap "SkeletonProfileHumanoid" só conhece os 52).
- **Mixamo:** enviar `egas-lamoso_mixamo.fbx`. As ações voltam sem pano, pedra nem medalha animados: complete os `sec_*`.
- **Web:** three.js `GLTFLoader`, `egas-lamoso.glb` ou `_leve.glb` (longe, muitos em cena).

## Desvios do design
- **Matriz da vara na T-pose** é `pecas.matriz_vara`, e não a de `props.py`: a cabeça de ferro fica do lado do polegar.
- **Vinho mais escuro que #93455A na base** (2/3 base, 1/3 vale): com a luz do estúdio lia-se rosa. No render, a mediana do matiz é 343° e metade dos pontos cai entre 336° e 345°, um pouco mais roxo na sombra do que os 338° a 350° pedidos.
- **Corrente de ofício ~1 357 de comprido**, e não ~1 250: é o que o caminho mede sobre este corpo. Os quinze elos têm o tamanho do design e o vão entre eles é maior.
- **Barra 836 × 742**, e não 820 × 700. **Ombros 624**, e não 640.
- **Haste do `attack_2`** e **lado do `hit`**: ver Para o Animador.
- **Argola da pedra na versão leve:** em `props.py` acaba 14 acima da pedra. `pecas.balanca` estica-a até lá.

## Limites conhecidos
- **`call_group` e braços erguidos:** o pano sobe no peito e tapa parte do quarto elo de cada lado. Vê-se de perto.
- **`order`:** a manga direita vinca atrás do ombro; é a pose em que a cava mais sofre.
- **`attack_2`, 20:** a vara passa a 17 da garnacha. No **31**, a 18. O design pede 30.
- **Ajoelhado:** a saia de trás levanta para cobrir os sapatos e, por trás, vê-se o vão.
- **Sentado e deitado:** giros fixos; os cantos da barra ficam no ar. A `death` tem de os assentar.
- **Leve:** o desenho da medalha e dos elos é mancha; o granito fica liso; há um triângulo de fita dobrado atrás do braço direito.
- O `forro` só cobre o que se vê nas poses dele. Câmera por baixo ainda acha versos.

## Dúvidas para o Designer
- No `attack_2`, a palma direita pode ficar em (140, -480, 1150) no quadro 31?
- No `hit`, o peito pode virar para a direita?
- A corrente pode ficar com os vãos maiores, ou prefere elos de 80 para fechar os 1 357?
