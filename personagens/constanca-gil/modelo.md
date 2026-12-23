# Constança Gil: modelo

Ceifeira, mulher do Estêvão. O que é dela está em `pecas.py`; saia apanhada, lenço, mangas e sapatos vêm dos módulos
de `../camponeses/comum/`. Corpo: dados CC0 do MakeHuman, só lidos.

```
python3 personagens/constanca-gil/modelo.py                  # cheia, leve, imagens e medidas (~8 min com a máquina dividida)
... modelo.py cheia | leve                                   # só exporta uma versão
... modelo.py imagens cheia | leve                           # refaz as imagens
... modelo.py trabalho SAIDA.blend                           # peças e corpo inteiros + malha final (não versionar)
```
**Cuidado:** regrava os `.glb` e `.fbx`. Texturas e ações dos outros setores entram depois dele.

## Números (inspetor: `problemas` vazio nas duas)
| | Triângulos | Vértices | Atlas | Densidade mediana | Ossos | Influências |
|---|---:|---:|---|---:|---|---|
| Cheia | 17 907 (limite 18 000) | 10 093 | 2048, 56% ocupado | 0,84 px/mm | 52 + 10 | 4, soma 1,0 |
| Leve | 4 942 (limite 5 000) | 2 981 | 512, 57% ocupado | 0,22 px/mm | 52 + 10 | 4, soma 1,0 |

Uma malha, um material opaco, escala 1. Topo do chapéu em z 1 671 (corpo 1,63; teto do design 1 690).
`_mixamo.fbx`: só os 52 ossos. Saia presa 534 mm de largura (design 540); barra de baixo 532 (520).
UV: 59 texels repetidos em 4 milhões, quase todos nas dobras das mãos.

## Peças
| Peça do design | Objetos | Técnica | Ossos | Cheia |
|---|---|---|---|---:|
| `corpo`, `olhos` | `cabeca`, `mao_*`, `olho_*` | pele do MakeHuman reduzida; o que a roupa cobre não existe | os do corpo | 3 550 |
| `cabelo` | `cabelo`, `sobrancelha` | mechas em telhado, só nas têmporas | `Head` | 142 |
| `lenco` | `lenco`, `lenco_borda`, `lenco_queda` | casca com abertura do rosto, lábio varrido, queda com frente e verso | `Head`, `Neck`, `sec_lenco` | 1 432 |
| `chapeu` | `chapeu` (com cordão e nó) | Props | `Head` | 1 422 |
| `camisa` | `camisa_*`, `punho_*` | manga com três dobras, punho virado | corpo | 976 |
| `vestido_corpo` | `vestido_*`, `manga_*`, `rolo_*` | casca com ponte no busto, franzido que nasce no cinto | corpo | 2 439 |
| `saia_presa` | `saia_presa`, `presa_avesso`, `saia_aba`, `remendo*` | catenárias entre dois pontos presos a ±60°, gomo, leque com avesso; atrás cai do cinto | `Hips`, `UpLeg`, `sec_saia_*` | 3 466 |
| `saia_de_baixo` | `saia_de_baixo`, `saia_avesso` | 12 pregas do cós à barra; sob a saia presa ela não existe | idem | 860 |
| `meias`, `sapatos` | `meia_*`, `sapato_*`, `tira_*` | anéis com rugas; casca do pé e sola | `Leg`, `Foot`, `ToeBase` | 1 612 |
| `cinto` | `cinto` | cinta, nó e duas pontas | `Hips`, `sec_saia_*` | 476 |
| `dedais`, `foice` | idem | Props (`props.py`) | `LeftHandMiddle2/Ring2/Pinky2` (o cordão, `LeftHand`), `sec_arma` | 1 532 |

Superfícies para Materiais (nomes do design, atributo de face `superficie` e função em `comum/superficies.py`):
`pele olhos cabelo linho ruivo ruivo__avesso aveia aveia__avesso couro palha palha__cana madeira ferro ferro__fio`.
Cor, relevo e rugosidade do atlas são provisórios.

## Poses testadas (mm; negativo = atravessa)
| Pose | Perna × saia de baixo | Saia de baixo × presa | Giro F1/T1/E1/D1 | Giro F2/T2/E2/D2 |
|---|---:|---:|---|---|
| parada | -0,9 (1 de 98) | 2,6 (0 de 599) | 37 / 0 / 0 / 1 | 0 / 2 / 0 / 17 |
| passo largo | -2,6 (2 de 81) | -1,9 (3 de 589) | 40 / 3 / 0 / 0 | 0 / 51 / 0 / 5 |
| braços erguidos | 10,1 (0 de 122) | 4,6 (0 de 595) | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| agachado | -46,0 (33 de 95) | -10,2 (4 de 641) | 78 / 0 / 2 / 1 | 2 / 0 / 1 / 1 |
| golpe, quadro 14 | -7,8 (5 de 100) | -1,3 (1 de 611) | 74 / 0 / 0 / 7 | 0 / 16 / 0 / 33 |

Parada: mão direita a 28,3 do gomo (mínimo 20), foice a 48,8 da saia, sola no chão. Dedais: folga de -0,5 a 0,2 no dedo.
Indicador e médio no cabo com vão de -0,9 a 1,2; anelar até 7,8. Golpe: foice a 216 da mão que agarra (mínimo 60).

## Pesos e ossos extras
- As duas saias usam a mesma função de pesos: andam juntas. O alto da frente segue 75% da coxa; de z 740 para baixo entram os painéis.
- `sec_saia_F1/T1/E1/D1` (pivô z 720) e `F2/T2/E2/D2` (z 470). O painel da frente cobre as duas coxas, até 62° de cada lado.
- Animação: gire o 1 até a coxa caber e devolva ~75% no 2, para a barra voltar à vertical.
- `sec_lenco`: a queda da nuca. `sec_arma`: palma direita, +Z para a lâmina, fio em -Y local.

## Uso
- **Unity:** Rig **Generic** (Humanoid descarta os `sec_*`). Backface culling ligado.
- **Godot:** importar o `.glb` **sem redirecionar** o esqueleto (o BoneMap só conhece os 52).
- **Mixamo:** enviar `constanca-gil_mixamo.fbx`. As ações voltam sem saia animada: complete os `sec_saia_*`.
- **Web:** three.js `GLTFLoader`, `constanca-gil.glb` ou `_leve.glb` (longe, muitos em cena).

## Desvios do design
- `sec_saia_F1` passa do limite de 45°: vai a ~70 no golpe, porque o joelho da frente sobe mais que o painel.
- Cano do sapato em z 115, mais alto que "boca aberta": com ele baixo a meia furava na dobra do pé.
- Punho direito com a pega 25° oblíqua, para a câmera de 52° ver o arco da foice.

## Limites conhecidos
- Agachado fundo: a coxa ainda atravessa a saia (ver tabela). Para sentar ou ajoelhar, a animação precisa abrir também E1 e D1.
- Leve: a boca e as sobrancelhas ficam duras de perto; a manga emenda numa costura caída, e com os braços erguidos abre um vinco escuro atrás do ombro.
- Vento e corrida: `sec_saia_*` só foi testado nas cinco poses da tabela.
- Olhando rente por baixo do gomo veem-se fendas de poucos milímetros entre a saia e o avesso.

## Dúvidas para o Designer
1. O limite de `sec_saia_F1` pode subir de 45° para 75°?
