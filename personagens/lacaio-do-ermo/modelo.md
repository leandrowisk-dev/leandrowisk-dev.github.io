# Lacaio do Ermo: modelo

Esqueleto feito osso por osso (campos de distância em mm), com capa de junco, tira de linho e a roçadoura do
setor de Props. Nada vem da pele do MakeHuman: dela só sai o esqueleto, o mesmo do Venâncio × 0,942 (juntas
conferidas a menos de 0,2 mm a cada execução).

```
python3 personagens/lacaio-do-ermo/modelo.py                  # tudo: cheia, leve, imagens e medidas
python3 personagens/lacaio-do-ermo/modelo.py cheia            # só uma versão (cheia ou leve)
python3 personagens/lacaio-do-ermo/modelo.py alta SAIDA.blend # malha alta + baixa + tiras planas, para assar
python3 personagens/lacaio-do-ermo/modelo.py topo             # refaz leitura_topo.png
```
`LACAIO_CACHE=pasta` guarda as malhas entre execuções (do zero são alguns minutos); `LACAIO_MEDIDAS=pasta` grava as
medidas completas em JSON.

## Peças
| Peça (objeto) | Osso | Técnica | Cheia | Leve |
|---|---|---|---:|---:|
| `cranio` (com mandíbula) | `Head` | campo, redução simétrica | 1 360 | 480 |
| `pescoco` | `Neck` | campo | 98 | 24 |
| `costelas` | `Spine2` | campo, redução simétrica | 722 | 214 |
| `coluna` (3 ilhas) | `Spine2`, `Spine1`, `Spine` | campo | 460 | 140 |
| `bacia` | `Hips` | campo, redução simétrica | 760 | 268 |
| `femures` | `UpLeg` | campo, espelhado | 500 | 140 |
| `canelas` (tíbia, fíbula, patela) | `Leg` | campo, espelhado | 460 | 184 |
| `pes` | `Foot`, `ToeBase` | campo, espelhado | 800 | 252 |
| `umeros` | `Arm` | campo, espelhado | 180 | 64 |
| `antebracos` | `ForeArm` | campo, espelhado | 360 | 128 |
| `maos` | `Hand` e cada falange no seu dedo | campo, espelhado | 1 084 | 356 |
| `linha_antebraco` | `LeftForeArm` | manga feita à mão; as 14 voltas vêm do bake | 80 | pintada |
| `linho` | volta e nó `sec_capa`; pontas `sec_linho` | varredura | 416 | 140 |
| `capa_junco` | `sec_capa`, `sec_capa_E/_D/_T` | superfície calculada, feixe a feixe | 3 538 | 1 186 |
| `rocadoura` | `sec_arma` | `props.py` | 814 | 270 |
| **Total** | | | 11 632 | 3 846 |

`risco` e `orbitas` são adesivos **só de trabalho** (marcados com a propriedade `so_trabalho`), para as imagens desta etapa.
Na versão final são textura: 0 triângulos.

## Esqueleto
52 ossos Mixamo + 6: `sec_capa`, `sec_capa_E`, `sec_capa_D`, `sec_capa_T`, `sec_linho`, `sec_arma`. Cada osso do corpo é uma
ilha 100% presa a um osso do rig. A capa segue a regra do design: até 110 mm da gola, `sec_capa`; de 110 a 190 passa ao
painel; dali em diante, painel. Entre 100° e 135° a camada de cima divide o peso com as costas.
Na `leve`, indicador + médio e anelar + mínimo são um bloco só, presos ao médio e ao anelar.

`pose.py` traz o que o Animador precisa: braço por IK até a palma no cabo (`braco`), dedos que fecham até encostar
(`fechar_dedos`), painéis que copiam o braço (`paineis`) e a pose parada (`parado`).

## UV0 (atlas de 1024; a leve usa o mesmo desenho)
Mapa em `uv.py`, em px com a origem embaixo à esquerda.

| Bloco | x, y, largura, altura |
|---|---|
| seis tiras de junco (3 de cima, 3 de baixo), repetidas | 4 a 460, 4 a 618 |
| corda, avesso e corte da capa, repetidos | 4 a 460, 624 a 788 |
| gola da capa | 276, 654, 184, 134 |
| crânio | 468, 4, 296, 490 |
| linho | 468, 500, 250, 288 |
| ossos | 724, 500, 296, 288 e 4, 796, 1016, 224 |
| roçadoura | 768, 0, 256, 492 |

Só a capa repete UV (tiras, corda, avesso, corte). No resto não há sobreposição.
No `.blend` da alta, a coleção `alta` tem um objeto `alta_<ilha>` por ilha; `baixa` tem a versão cheia; `mestres` tem sete
retângulos planos (`mestre_*`), com o relevo por cima e a UV no lugar certo, para assar as tiras e a corda uma vez só.

## O que mudou em relação ao design
| Item | Design | Modelo | Motivo |
|---|---|---|---|
| Braço | 300 + 230 | 231 + 233 | é o que o rig do Venâncio × 0,942 dá |
| Juntas do quadril | x ±88 | x ±105,5 | idem |
| Lado da capa embaixo | z 1045 | z 1080 | com o braço mais curto, a beirada cobriria o cotovelo |
| Camada de baixo | 460 | 432 | idem; a terceira amarração foi de 385 para 354 |
| Folga sobre o ombro | pivô ±165, 0, 1300 | ±166, -14,8, 1298,5 | é a junta exata do ombro, para a folga não mudar |
| Crista da bacia | z 970 | z 984 | encontra o sacro na junta `Spine` |
| Roçadoura na pose parada | y -240, 46° | y -220, 48° | a mão esquerda não alcançava; ombro esquerdo desce 8° e avança, tronco gira 6° |
| Pegas | 1160 e 1020 | 1150 e 1040 | 1160 entra no encaixe; 1020 fica longe |
| Dedos do pé | vão até 1,5 | miolo dentro da cabeça do metatarso | o rig dobra todos numa junta 17 mm acima delas |
| Leve | amarrações em volume | pintadas | triângulos para o crânio e as mãos |

## Inspetor e medidas
| Medida | Cheia | Leve |
|---|---:|---:|
| Altura (sola ao topo do crânio) | 1618,7 mm | 1617,5 mm |
| Ossos do rig / influências por vértice, no máximo | 58 / 3 | 58 / 3 |
| Vértices sem peso | 0 | 0 |
| Ilhas / com face invertida / com volume negativo | 68 / 0 / 0 | 47 / 0 / 0 |
| Pior vão de junta, em repouso e nos limites | 0,86 mm | 0,9 mm |
| Capa ao úmero: repouso / pior caso | 20,9 / 15,2 mm | 75,0 / 72,2 mm |
| Capa às costelas: repouso / pior caso | 18,3 / 18,3 mm | 18,1 / 18,1 mm |
| Capa às pontas do linho: pior caso | -5,6 mm | -0,7 mm |
| Sobreposição de UV (fora a capa) | 0 px | 0 px |

Limites medidos: braço a 50° para o lado, 60° para a frente e 35° + 45° juntos; coluna de -6° a 12° por osso; joelho até 90°; punho
±45° de dobra e ±35° de torção; falanges até 90° (a última até 60°). Negativo = encosta e entra: é a raiz das pontas do
linho, atrás do nó, onde o pano pousa na capa.

Todas as ilhas são fechadas, menos as cinco cordas da cheia, abertas por baixo, onde entram na capa. O inspetor só reclama de haver
várias malhas e materiais: a junção em 1 malha e 1 material é do setor de Materiais. Ele conta também os adesivos de trabalho.

## Uso
- **Godot 4**: importe o `.glb`; em Skeleton3D > Import use um BoneMap com o perfil `SkeletonProfileHumanoid` (reconhece Mixamo).
  Os `sec_*` ficam fora do mapa e tocam das animações.
- **Unity**: importe o `.fbx`, Rig = Humanoid. Os `sec_*` entram como ossos extras.
- **Mixamo**: envie o `.fbx` e mantenha o esqueleto. As animações de lá não movem a capa: aplique `paineis` depois.
- **Web (three.js)**: `GLTFLoader` lê o `.glb` direto. Use a `_leve` para o Lacaio em jogo.

## Dúvidas para o Designer
1. O braço do rig é ~65 mm mais curto que o do desenho. A pose ficou de pé com a mudança acima; se quiser o cabo a 46°, a mão
   esquerda precisa pegar perto de 1100, quase junto da direita.
2. O fêmur ganhou 17 mm de cada lado por causa das juntas do quadril do Venâncio: a bacia ficou mais larga. Está bem assim?
