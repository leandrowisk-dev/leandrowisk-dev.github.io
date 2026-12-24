# Marinha Carreira, "a Poeira" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dela. Frente = -Y, esquerda dela = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção**: o Modelador mede o corpo pronto e mantém as folgas. Números de tela são
calculados (17 por pixel, a escala do grupo a 64 px); o render confirma. Detalhe para máquina: `design.json`.
**É um tipo repetido:** várias na tela, malha barata, variação só por tom.

## Conceito visual
**"A seta."** Tudo nela aponta para a frente: o corpo inclinado, o bico da capinha no peito, as duas pontas que ficam para trás. Só o canudo vai de través:
é o que ela leva sem saber o que é.

## 1. Silhueta e leitura
- **Forma base: seta.** Bico à frente em z 1000, 500 nos ombros, duas pontas compridas atrás.
- **Elemento marcante:** o canudo claro em diagonal entre as duas pontas da capinha.
- **Proporção:** 1,58 m, ~7,3 cabeças: cabeça pequena, ombro e anca de mulher feita. **É por aí que lê como adulta de longe**, com a passada larga e o rosto queimado, marcado nos olhos.
- **Assimetria:** canudo do ombro esquerdo à anca direita; faca à direita; pé esquerdo adiantado.

| Parte, câmera a 52° | A 64 px | A 100 px | Se não aparecer |
|---|---|---|---|
| Capinha | 29 px nos ombros | 46 px | clarear a crista |
| Pontas, a correr | 8 px na raiz, 2 na ponta, 28 px para trás | 44 px para trás | alargar a ponta para 50 |
| Canudo | 25 × 4 px | 39 × 6 px | clarear a cana; Ø até 72 |
| Trança | 27 × 2,5 px | 42 × 4 px | engrossar para 48 |
| Lâmina | 12 × 3 px | 19 × 4 px | clarear o fio |
| Pernas | duas riscas mais claras que a saia | | clarear a calça |

**Valores** (luminância linear; chão 0,03 a 0,05): camisa **0,45**; cana 0,43; capinha **0,24**, vale 0,08; calça 0,17; saia 0,12; trança 0,09.

### Os quatro do lote, lado a lado
| | Forma vista de cima | Cor dominante | Linha da arma |
|---|---|---|---|
| **Garcia**, Miliciano, 1,78 m | **bloco claro com cúpula de ferro** e risca vinho em diagonal | linho cru #B7A784 | haste reta de 1,78 m, **a prumo, ao lado direito** |
| **Marinha**, Corredeira, 1,58 m | **seta**: bico à frente, duas pontas atrás, risco claro em diagonal | ferrugem lavada #B5795A | lâmina curta e larga, baixa, 340 |
| **Brás**, Ajudante, 1,68 m | **quadrado atrás de uma cabeça descoberta**, com varas a sair | castanho #8E7253 e couro claro #C2A684 | pau grosso de 1,30 m, **em diagonal à frente**, a duas mãos |
| **Elvira**, Vizinha, 1,58 m | **anel claro** sobre painel claro listado | avental #BDB08F sobre castanho #7B6048 | risco inclinado de 1,50 m com **leque castanho no chão** |

### Por que não se confunde com os outros, nem em cinza
| Quem poderia confundir | O que separa |
|---|---|
| Sancha (trança, cabeça nua, magra) | cabelo cor de cobre, 1,75 m, arco; aqui há pano nos ombros e duas pontas |
| Afonso (inclinado, capa) | uma capa só, com capuz, até a panturrilha; aqui são **duas pontas separadas** e a saia vê-se entre elas |
| Senhorinha (triângulo nos ombros) | o dela acaba numa ponta só, larga, sobre saia até o chão; cabeça branca |
| Constança (avermelhada) | o ruivo dela está na saia; tem chapéu de palha |
| Catarina (manto curto) | X largo com nó atrás; é baixa e larga |
| Lacaio (pano nos ombros) | disco cinza, fechado; aqui a capinha cinza é mais clara, **sempre com cana e camisa claras** |

## 2. Corpo
25 anos, magra, pernas rijas, ombros direitos. Busto discreto, coberto por três panos. Rosto de sol, nariz com a pele a descascar, vinco nos olhos de os franzir. **Traço de adulta:** maçã do rosto marcada, queixo definido, cabeça de 216.
Cabelo castanho apanhado numa trança só, com fios soltos nas têmporas.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | Sapatos | 2,5 / 4 | couro, z 100, justos ao pé, com pó | cordão |
| 2 | **Calça de burel** | 2,5 / 4 | da cintura ao tornozelo, **fechada**, com volta atada em z 120; joelho gasto | atadura |
| 3 | Camisa | 1,5 / 12 na manga | linho; manga comprida, atada no punho; quatro dobras acima do punho | cordão |
| 4 | **Saia com corpo** | 2,5 / 8 | sem manga, reta no tronco; do cinto de pano à **barra em z 430**, abaixo do joelho; 400 na anca, 470 na barra, 420 de fundo; roda de 1,6 m; dez pregas | pela cabeça |
| 5 | **Capinha** | 3 / 8 | a peça principal; ver abaixo | alfinete de pau no pescoço |
| 6 | **Canudo** | — | ver abaixo | correia de través |

### Capinha de duas pontas (a peça principal)
- Lã batida, **~0,45 kg (calculado)**. À frente desce em bico até **z 1000**, coberta uma metade pela outra. Dos lados para em z 1080, 95 acima do cotovelo.
- **Atrás abre em V até z 1120** e desce em **duas pontas**: 130 de largo na raiz, 35 no fim, até **z 520**. Cada uma acaba num **nó de Ø 32**: é o peso que a faz voar e voltar.
- **Caimento:** três dobras largas em cada ombro, que correm para o bico. As pontas têm uma dobra a todo o comprimento, como uma telha: não ficam chatas.
- Prende em `Spine2` e `Shoulder`, e até 50% em `Arm`. Beira virada de 10. Avesso mais escuro.
- **A correr,** as pontas sobem 45° a 60° e batem alternadas ±12°, 3 quadros atrasadas. Param sobre as costas, nunca dentro delas.

### Canudo de recados
Cana grossa, **560 × Ø 66**, ~0,5 kg (estimado). Dois nós da cana, em relevo. **Tampa de couro de 60** em cada ponta; a de cima atada e selada com lacre escuro. Centro em (20, 165, 1170), **50° da horizontal**:
ponta de baixo em (-160, 185, 956), ponta de cima em (200, 185, 1384). **A ponta de cima passa 110 acima do ombro:** de frente, vê-se ao lado do pescoço.
Correia de couro de 24, do ombro esquerdo à cintura à direita, **por cima da capinha**: afunda o pano 5, com um franzido de cada lado. Assenta na capinha, sem ficar no ar. Segue `Spine2`; não tem osso.

### Trança
460 de comprimento, Ø 42 na nuca e 24 na ponta, de z 1350 a z 900. **Passa por cima do canudo**, com fio claro de 30 no fim. Dois ossos.

### Gola: não repetir a fresta
`cabeca_pano.Gola`, na cor da camisa: fundo de 45, entra até 30, pele escondida recuada 6.
**Teste:** cabeça a 40° para cada lado e 25° para baixo, em cheia e leve; a trança não entra no canudo.

## 4. A faca de mato
**340 de comprimento.** Lâmina de **210 × 46 × 4**, direita, com a ponta caída para o corte; dorso grosso. Cabo de 130, Ø 28, forrado de couro, com cordão. ~0,35 kg (estimado).
Fio claro de 5, afiado a mais e já comido no meio. Sempre na mão direita: **sem bainha**. `sec_arma`: origem no meio do cabo, +Z para a ponta, a 270.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `capinha` | #B5795A | **dominante de cima**: capinha | pó da estrada |
| `saia` | #6F5C49 | saia com corpo | |
| `linho` | #BFB295 | camisa, gola; fio em `linho__fio` | |
| `calca` | #7A6E5C | calça | |
| `cana` | #C4AC74 | **acento**: canudo | o recado fechado |
| `couro` | #5E4330 | tampas, correia, sapatos, cabo da faca | |
| `ferro` | #77746E | lâmina | |
| `pele` | #AD7C5E | corpo | |
| `cabelo` | #6B4F3A | cabelo, trança | |
| `olhos` | #3E2F24 | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Lã da capinha | #B5795A | #C98E6D | #6E4532 | 0,95 | 0 | sarja de 1,8, batida; ombros desbotados #BF8B6E; pó #A89272 nas pontas; avesso #7D523C | `pano`, com `caban` |
| Lã da saia | #6F5C49 | #857059 | #3D3126 | 0,94 | 0 | sarja de 1,6; pó nos 80 da barra; fio puxado das silvas | `pano`; `poeira` |
| Linho | #BFB295 | #D0C4A8 | #82765B | 0,90 | 0 | fio de 1,2; punho encardido | `linho`, com `hessian_230` |
| Burel da calça | #7A6E5C | #8E816D | #473E32 | 0,95 | 0 | sarja de 2,0; joelho claro e ralo; pó até z 250 | `pano` |
| Cana | #C4AC74 | #D8C28C | #8A7446 | **0,42** | 0 | fibra fina ao comprido; dois nós; risco de unha; mais escura onde roça nas costas | `madeira`, parâmetros novos |
| Couro | #5E4330 | #82604A | #35241A | 0,58; correia 0,44 | 0 | grão de 0,6; lacre #4A2A22 | `couro`, com `fabric_leather_02` |
| Ferro | #77746E | #B8B5AD no fio | #393734 | 0,46; fio 0,24 | 0,95 | riscos de pedra de afiar; pinta de ferrugem junto ao cabo | `metal(riscos)` |
| Pele | #AD7C5E | #C09073 | #825640 | 0,60 | 0 | vermelho no nariz e na maçã do rosto; pó | `pele_base`, `rosto`, `mao` |
| Cabelo | #6B4F3A | #86654B | #3E2C20 | 0,62 | 0 | três madeixas; fio solto pintado | `cabelo` |

**A cana é a única coisa lisa e lustrosa.** Se a capinha parecer plástico, falta escurecer o fundo da dobra na cor.

## 6. O que varia de uma para outra
**Só tom:** multiplica a cor, em valor linear, dentro do retângulo daquela peça no atlas. **Nenhuma peça liga ou desliga**; a malha é uma só, com um material.
| Retângulo | Tons (R; G; B) | Resultado |
|---|---|---|
| `tom_capinha` | ferrugem (1; 1; 1) · palha (1,24; 2,13; 1,84) · castanho (0,55; 0,82; 0,87) · cinza de lã (0,52; 1,27; 2,41) | #B5795A · #C7AB78 · #8A6E54 · #868788 |
| `tom_saia` | castanho (1; 1; 1) · cinza (0,98; 1,35; 1,91) · ferrugem escura (1,36; 0,85; 0,75) | #6F5C49 · #6E6A64 · #80553F |
| `tom_cabelo` | castanho (1; 1; 1) · quase preto (0,33; 0,44; 0,62) · castanho claro (1,84; 1,96; 1,66) | #6B4F3A · #3E342D · #8E6D4B |
| `tom_fio` | cru (1; 1; 1) · ferrugem (0,60; 0,19; 0,13) · azul gasto (0,19; 0,28; 0,53) | |

**Regras:** capinha e saia nunca da mesma cor. Ruivo não: é dos Gil. A cinza é a que mais se aproxima do Lacaio: no máximo **uma em cada cinco**. Duas iguais nunca lado a lado.
Escala no jogo de **0,97 a 1,03**, com a velocidade do passo pela mesma escala; início em quadro sorteado; giro de cabeça de até ±12° só nos ciclos.
**Conta:** 9 pares de capinha e saia × 3 cabelos × 3 fios = **81 figuras**.
**Não varia:** trança, pontas, canudo, faca, comprimento da saia.

## 7. Pose parada: quase a ir
Tronco 10° à frente, joelhos 12°, pé esquerdo 120 adiantado, pés afastados 240. A faca baixa, fora do corpo; a esquerda na correia do canudo.
| Ponto | Posição | Conta |
|---|---|---|
| Ombros, já inclinados | (±158, -80, 1250) | estimado |
| Palma direita | (-300, -180, 830) | a 455 do ombro: 85% do alcance de 533 |
| Ponta da faca | (-273, -437, 749) | para a frente e para baixo |
| Palma esquerda, na correia | (60, -205, 1080) | a 234: cotovelo bem dobrado |

Ocupa 0,62 m de lado e 440 à frente.

## 8. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30.
| Ação | Quadros | Segundos | Corpo |
|---|---|---|---|
| `idle-loop` | 70 | 2,30 | muda o peso de pé duas vezes (no 18 e no 52); no 34 olha 25° para a direita, para a saída, e volta; a faca dá uma volta curta na mão |
| `walk-loop` | 27 | 0,87 | passo de 560, ligeiro, tronco 8°; as pontas balançam 10° |
| **`run-loop`** | 17 | 0,53 | ver abaixo |
| `attack` | 34 | 1,10 | ver abaixo |
| `hit` | 11 | 0,33 | dobra-se para o lado do golpe e salta 60 para trás com os dois pés; volta |
| `alert` | 30 | 0,97 | ver abaixo |
| `death` | 56 | 1,83 | ver abaixo |

Velocidade no jogo (calculada pelo passo): **1,29 m/s** a andar e **3,6 m/s** a correr. É **a mais rápida de todos** (Sancha, 3,3).

### `run-loop`: a ação dela
- **Corrida com voo:** cada pé toca o chão durante 5 quadros (0,17 s) e percorre 610, de 300 à frente a 310 atrás; depois há 3 quadros no ar. Passo de 0,96 m.
- Tronco **18° à frente**, cabeça a olhar em frente. Bacia sobe e desce 45. Cotovelos a 90°; a faca vai baixa ao lado, ponta para trás.
- **Cotovelo direito sempre a 270 ou mais do meio do corpo:** a ponta de baixo do canudo está ali; ficam 35 livres.
- Coxa até 45° à frente, joelho de trás até 100°. A saia abre à frente com a coxa; a calça aparece. As pontas voam, a trança salta de lado a lado.
- Em ciclo, nada passa de 600 à frente; o pé chega a 465.

### `attack`: curto, de baixo para o lado (acerto no 13 = 0,40 s)
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–6 | agacha 80 e gira 25° para a direita; a faca desce atrás da anca | palma (-360, -40, 760) |
| 7–9 | segura dois quadros: aviso curto | |
| 10–13 | pé direito 280 à frente; a faca sobe da direita baixa para a esquerda | |
| **13** | **contato com o meio da lâmina: (-30, -940, 1266)**, nas costelas | palma (-130, -780, 1200), a 435 do ombro: 82% |
| 14–17 | a lâmina segue até a esquerda, alta | palma (200, -560, 1330) |
| 18–24 | **salta para trás** para o lugar, já de lado; as pontas da capinha passam-lhe à frente | |
| 25–34 | volta à pose | |

Dano do 12 ao 14; **cancelável do 18**: é aí que ela foge.

### `alert`: vai arrancar (pose forte no 13 = 0,40 s)
1–5: a cabeça vira de uma vez; os ombros sobem. 5–13: **baixa-se para a partida**: pé direito 420 atrás, tronco 45°, mão esquerda quase no chão, faca recolhida atrás. No 13: palma esquerda (150, -430, 500), direita (-350, 20, 700).
As duas pontas saltam com a descida. Segura até o 21. De cima, ela passa de seta curta a seta comprida. O Afonso também se baixa, mas aponta com o braço; ela não aponta: vai.

### `death`: em L
| Quadros | O que acontece |
|---|---|
| 1–6 | o golpe apanha-a de lado; roda 30° |
| 7–18 | dois passos trocados, quase no lugar; a faca escapa no 12 e cai à direita, à frente |
| 19–30 | joelho direito no 21, mão esquerda no 25, peito no 30 |
| 31–42 | a cara pousa virada para a esquerda no 34; as ancas tombam para a direita e **as pernas ficam juntas, dobradas para o lado** |
| 36–48 | as pontas da capinha caem abertas em V nas costas; a trança cai para a frente, ao lado da cabeça |
| 48–56 | tudo parado |

**Repouso:** peito no chão, ancas de lado, corpo em L, canudo ainda atravessado nas costas, por abrir. Ponto mais alto, a ponta de cima do canudo, z até 350. Afonso também cai de frente, mas a direito e tapado pela capa.
Sem sangue. Ocupa 1,35 × 0,95 m. **Volumes rígidos ao deitar:** o canudo fica por cima; nada rígido por baixo. A saia cobre os joelhos até ao fim.

## 9. Ossos extras e encaixes
**Onze** além dos 52, 63 ao todo, uma vaga livre: `sec_arma`; `sec_ponta_E1`, `E2`, `D1`, `D2`; `sec_tranca_1`, `2`; saia: `sec_saia_FE`, `FD`, `F`, `T`.
- A saia é curta: chega **uma** coluna no meio da frente e uma no meio das costas, sem o segundo andar. `comum/saia.py`: `cima` = FE, FD, F, T; `baixo` vazio.
- As pontas prendem em `Spine2`: use os painéis da capa do Afonso, com a saia, o canudo e as pernas como obstáculo. Calcule a saia primeiro.
- **Metas:** perna fora da saia 0 nos ciclos e em repouso, até 20 em trânsito; pontas dentro do canudo ou das costas 0; pano sem corpo por baixo até 30 do chão.

**Encaixes para troca:** cabeça, peito (capinha, canudo), braços, pernas, pés, arma. Ver `design.json`.

## 10. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo` da Sancha como partida, mais baixa; `cabeca`, `mao_antebraco`; `mechas.sobrancelhas` | — |
| Cabelo e trança | `mechas.calota`, `plantar`; a trança da Sancha, encurtada | — |
| Camisa, saia, calça, sapatos | `roupa.casca_pano`, `manga`, `Saia`, `malha_saia`, `calca`, `calcado`; `saia_perna.pesos` | — |
| **Capinha** | ombros do manto da Catarina; `panos.queda` | bico à frente, duas pontas com nó |
| **Canudo** | `roupa.tubo`; `avental.correia`, `no_pano` | cana com tampas |
| Faca | a do Afonso, maior; `estudio/props_base.py` | — |

## 11. Onde cada detalhe é feito
Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Pontas com nó, bico, dobras do ombro, canudo com tampas, trança em três madeixas | malha | malha simples; a trança é um tubo ondulado |
| Correia, atadura da calça, cordões, nós da cana | malha rasa | relevo e cor |
| Pó, fios soltos, lacre | cor e rugosidade | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Capinha curta com duas pontas que voam | bico à frente, V atrás, duas pontas até z 520 com nó | — |
| Canudo de cana, tampa de couro, atravessado | 560 × 66 a 50°, por cima da capinha, com a tampa acima do ombro | caixa de mensageiro |
| Corpo inclinado, trança, saia sobre calça, faca de mato | 10° parada e 18° a correr; 460 de trança; barra em z 430 sobre calça fechada; lâmina de 210 × 46 | mensageiro com faca |
| Não sabe estar parada | peso muda duas vezes no `idle-loop` | |
| Golpe curto e afasta-se | contato no 13, salto para trás no 18 | |

## Orçamento
| | Malha única, nada a ligar |
|---|---|
| Cheia | **12 250** de 18 000 |
| Leve | **3 430** de 5 000 |

## Notas para o Modelador
**Essencial, nesta ordem:** duas pontas separadas; canudo claro em diagonal; corpo inclinado; pernas claras a correr; trança.
**Pode simplificar:** tronco debaixo da capinha, dentro dos sapatos, orelhas.
**Não incluir:** capuz, chapéu, lenço na cabeça, duas tranças, laço grande, decote, perna nua, bolsa, bainha, avental.
**Adulta sempre:** cabeça nunca maior que 216, nem olhos aumentados, nem saia acima do joelho.
**T-pose:** corpo a prumo. A capinha sobe com os braços; as pontas ficam a cair. A faca aponta para a frente, ao longo de Y.
