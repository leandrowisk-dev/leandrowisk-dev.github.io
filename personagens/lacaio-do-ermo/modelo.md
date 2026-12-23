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
**Cuidado:** `modelo.py` regrava os `.glb` e `.fbx` daqui sem textura e sem ações. Depois dele, rode `materiais.py` e `animacao.py exportar`.
`LACAIO_CACHE=pasta` guarda as malhas entre execuções (do zero são alguns minutos); `LACAIO_MEDIDAS=pasta` grava as
medidas completas em JSON.

## Peças
| Peça (objeto) | Osso | Técnica | Cheia | Leve |
|---|---|---|---:|---:|
| `cranio` (com mandíbula) | `Head` | campo, redução simétrica | 1 360 | 480 |
| `pescoco` | `Neck` | campo | 98 | 24 |
| `costelas` | `Spine2` | campo, redução simétrica | 722 | 214 |
| `coluna` (3 blocos + processos laterais) | `Spine2`, `Spine1`, `Spine` | campo; processos em blocos rombudos feitos à mão | 504 | 180 |
| `bacia` | `Hips` | campo, redução simétrica | 760 | 268 |
| `femures` | `UpLeg` | campo, espelhado | 556 | 180 |
| `canelas` (tíbia, fíbula, patela) | `Leg` | campo, espelhado | 460 | 184 |
| `pes` | `Foot`, `ToeBase` | campo, espelhado | 800 | 252 |
| `umeros` | `Arm` | campo, espelhado | 216 | 64 |
| `antebracos` | `ForeArm` | campo, espelhado | 428 | 140 |
| `maos` | `Hand` e cada falange no seu dedo | campo, espelhado | 1 084 | 356 |
| `linha_antebraco` | `LeftForeArm` | manga feita à mão; as 14 voltas vêm do bake | 80 | pintada |
| `linho` | volta, nó e forro `sec_capa`; pontas `sec_linho` | varredura; forro = anel de pano por dentro da gola | 464 | 170 |
| `capa_junco` | `sec_capa`, `sec_capa_E/_D/_T` | superfície calculada, feixe a feixe | 3 538 | 1 186 |
| `rocadoura` | `sec_arma` | `props.py` | 814 | 270 |
| **Total** | | | 11 884 | 3 968 |

`risco` e `orbitas` são adesivos **só de trabalho** (marcados com a propriedade `so_trabalho`), para as imagens desta etapa.
Na versão final são textura: 0 triângulos. Contando os adesivos, os arquivos têm 11 984 e 3 996.

## Esqueleto
52 ossos Mixamo + 6: `sec_capa`, `sec_capa_E`, `sec_capa_D`, `sec_capa_T`, `sec_linho`, `sec_arma`. Cada osso do corpo é uma
ilha 100% presa a um osso do rig. A capa segue a regra do design: até 110 mm da gola, `sec_capa`; de 110 a 190 passa ao
painel; dali em diante, painel. Entre 100° e 135° a camada de cima divide o peso com as costas.
Na `leve`, indicador + médio e anelar + mínimo são um bloco só, presos ao médio e ao anelar.

`pose.py` traz o que o Animador precisa: braço por IK até a palma no cabo (`braco`), dedos que fecham até encostar
(`fechar_dedos` faz o punho, `fechar_por_passo` a pega simples), painéis que copiam o braço (`paineis`) e a pose parada (`parado`).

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

`uv_base.npz` guarda a UV da rodada 1. `modelo.py` devolve cada peça ao lugar de antes enquanto os triângulos dela não mudarem; o
que mudou é aberto de novo e entra no espaço livre do próprio bloco. Na rodada 2 mudaram, nas duas versões: `coluna` inteira, `femures`,
`umeros`, `antebracos` e a ilha nova `linho_forro`. O resto é idêntico, inclusive volta e pontas do linho, que só mudaram de forma.
Para assar: a baixa fica a até 5 mm da alta nos ossos longos, a 12 mm no linho e a 13 mm na coluna, onde ela tampa os furos entre as vértebras.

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
| Pegas | 1160 e 1020 | 1150 e 1040 | 1160 entra no encaixe; 1020 fica longe; o punho esquerdo dobra 39° para os nós dos dedos virem à frente |
| Dedos do pé | vão até 1,5 | miolo dentro da cabeça do metatarso | o rig dobra todos numa junta 17 mm acima delas |
| Patela (cheia) | encosta no fêmur em T-pose | recuada 10 mm (`RECUO_PATELA`, em `ossos.py`) | presa à canela, ela se afastava até 13,6 mm com o joelho dobrado. Em T-pose entra até 5,8 mm no fêmur, por trás |
| Leve | amarrações em volume | pintadas | triângulos para o crânio e as mãos |

## Inspetor e medidas
| Medida | Cheia | Leve |
|---|---:|---:|
| Altura (sola ao topo do crânio) | 1618,7 mm | 1617,5 mm |
| Ossos do rig / influências por vértice, no máximo | 58 / 3 | 58 / 3 |
| Vértices sem peso | 0 | 0 |
| Ilhas / com face invertida / com volume negativo | 71 / 0 / 0 | 50 / 0 / 0 |
| Pior vão de junta, em repouso e nos limites | 0,86 mm | 0,9 mm |
| Patela ao fêmur ou à tíbia: pose parada / pior quadro das ações em pé | 0 / 4,2 mm (`run-loop`, `spawn`) | fundida à tíbia |
| Capa ao úmero: repouso / pior caso | 20,6 / 15,3 mm | 78,8 / 71,4 mm |
| Capa às costelas: repouso / pior caso | 18,3 / 18,3 mm | 18,1 / 18,1 mm |
| Capa às pontas do linho, fora do nó: pior caso / pose parada | 2,5 / 9,0 mm | 7,1 / 17,7 mm |
| Linho ao pescoço: repouso / pior caso | 4,6 / 1,8 mm | 6,9 / 5,4 mm |
| Linho ao crânio: repouso / pior caso | 18,9 / 2,0 mm | 28,1 / 5,8 mm |
| Mãos no cabo, na pose parada: quanto entram | 2,4 mm | 4,2 mm |
| Sobreposição de UV (fora a capa) | 0 px | 0 px |

Limites medidos: braço a 50° para o lado, 60° para a frente e 35° + 45° juntos; coluna de -6° a 12° por osso; joelho até 90°; punho
±45° de dobra e ±35° de torção; falanges até 90° (a última até 60°). Cabeça: 20° para a frente e para trás,
giro de 35°, giro de 35° com 12° à frente e 15° de lado, com 40% do ângulo no pescoço e 60% na cabeça. Além de 20° para a frente o queixo
encosta no linho. "Fora do nó" = abaixo de z 1322: acima disso a raiz das pontas fica escondida no nó.

Todas as ilhas são fechadas, menos as cinco cordas da cheia, abertas por baixo, onde entram na capa. O inspetor só reclama de haver
várias malhas e materiais: a junção em 1 malha e 1 material é do setor de Materiais. Ele conta também os adesivos de trabalho.

## Uso
Igual ao [`animacao.md`](animacao.md), seção "Tocar", que tem os detalhes. `death` e `spawn` movem ossos por **translação**, e
redirecionar para outro esqueleto joga isso fora: os ossos deixam de cair.

- **Godot 4**: use o `.glb` sem redirecionar (sem BoneMap). O sufixo `-loop` liga o loop sozinho.
- **Unity**: use o `.fbx` com *Rig = Generic*, e não *Humanoid*. Marque *Loop Time* nos três `-loop`.
- **Mixamo**: envie `lacaio-do-ermo_mixamo.fbx` (52 ossos padrão, sem ações), e não o `.fbx` de 58 ossos. Com as animações de lá
  a capa fica rígida, e braço alto a fura.
- **Web (three.js)**: `GLTFLoader` lê o `.glb` direto. Com sombra ligada, `light.shadow.bias = -0.002`.
- Em jogo, com vários na tela, use a `_leve`.
- **O metal precisa de um ambiente com contraste para brilhar.** A lâmina é metal puro: mostra o que está em volta. Dê a ela um céu ou uma
  sonda de reflexo com partes claras e escuras (Godot: `Sky` ou `ReflectionProbe`; Unity: *Skybox* ou *Reflection Probe*; three.js:
  `scene.environment`). Com ambiente liso, de uma cor só, ela fica cinza e opaca.

## Dúvidas para o Designer
1. O braço do rig é ~65 mm mais curto que o do desenho. A pose ficou de pé com a mudança acima; se quiser o cabo a 46°, a mão
   esquerda precisa pegar perto de 1100, quase junto da direita.
2. O fêmur ganhou 17 mm de cada lado por causa das juntas do quadril do Venâncio: a bacia ficou mais larga. Está bem assim?
