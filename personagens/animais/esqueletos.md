# Esqueletos de animais: canino, de casco, pesado

Três famílias para os quadrúpedes de Vilar do Ermo. Dados para máquina: [`esqueletos.json`](esqueletos.json).
Medidas em milímetros, no tamanho do **primeiro animal** de cada família: lobo (700 na cernelha), ovelha (650), javali (800).
Frente = -Y, esquerda do animal = +X, chão em z 0, y 0 perto do meio entre as mãos e os pés (no lobo é o meio exato; na ovelha fica 23 à frente dele, no javali 10). "Mão" é a pata da frente; "pé", a de trás.
As posições são **calculadas**: saem do comprimento de cada osso e do ângulo parado. Nada foi renderizado. Fontes e dúvidas no fim.

## 1. Regras das três
- **Não é Mixamo.** O `design.json` de um animal **não tem a chave `rig`**: com ela, `inspecionar_glb.py` exige os ossos humanos. Usa `esqueleto`.
- **Nomes iguais** nas três famílias para a mesma parte. `_E` é a esquerda, `_D` a direita.
- **A raiz é `pelvis`**, como `Hips` nas pessoas. Só ela, as escápulas e o que o design disser têm posição animada; o resto só gira.
- **Eixos:** +Y do osso vai da cabeça à ponta. **O X local fica paralelo ao +X do mundo nos dois lados**, sem espelhar. Então, em qualquer osso:

  | Giro +X | Efeito |
  |---|---|
  | perna | a ponta vai **para trás** |
  | pescoço, cabeça, queixo | a ponta vai **para baixo** (queixo: abre a boca) |
  | cauda | a ponta vai **para cima** |

- **Só o X é livre** no cotovelo, no carpo, no joelho e no jarrete: são dobradiças. Escápula, úmero, fêmur, pescoço, cabeça e cauda giram também em Z e Y, até 15° na perna.
- Até **4 ossos por vértice** (melhor 3). Nenhum osso de deformação além destes.
- **Cinemática inversa** só no trabalho: alvo na mão e no pé. O `.glb` leva os giros gravados em todos os ossos.

## 2. Anatomia: o que não pode sair errado
1. **O animal anda na ponta dos dedos.** O que parece "joelho virado para trás" atrás é o **jarrete** (o calcanhar): fica alto, a um quarto da altura. O joelho verdadeiro está em cima, junto à barriga, e dobra **para a frente**.
2. **Cotovelo encostado ao peito**, à altura do fim das costelas. Nunca solto, nunca à altura da barriga. Dobra para trás.
3. **A mão tem um pulso (carpo) baixo**, que dobra para trás. Entre o carpo e o chão há só o metacarpo.
4. **A escápula não tem articulação com o tronco.** Está pendurada em músculo e **desliza**: gira à volta do terço de cima e sobe quando o peso desce entre os braços. É dela que vem boa parte do passo.
   Animal com escápula parada parece mesa a andar.
5. **Escápula e antebraço mexem quase em paralelo; fêmur e metatarso também.** É a conta rápida para saber se uma pose está certa.
6. **A cernelha cai sobre a mão; a ponta da nádega cai sobre o pé.**
7. O pescoço sai **de entre as escápulas**, à frente e baixo, não do alto das costas.

| Parado, em graus (ângulo de dentro) | Canino | De casco | Pesado |
|---|---|---|---|
| Ombro (escápula e úmero) | 115 | 100 | 110 |
| Cotovelo | 143 | 130 | 135 |
| Joelho | 127 | 116 | 124 |
| Jarrete | 136 | 136 | 141 |

## 3. Canino — 30 ossos (teto 32)
Serve a: **lobo, cão, raposa, lobo de osso**. Duas vagas: `extra_1` (manta de junco do lobo de osso) e `extra_2`.

| Osso | Pai | Cabeça (x, y, z) | Ponta | Gira | O que faz |
|---|---|---|---|---|---|
| `pelvis` | — | 0, 250, 615 | 0, 130, 630 | X Y Z + posição | raiz |
| `lombo` | pelvis | 0, 130, 630 | 0, -40, 632 | X Z | dobra no galope: ±20° |
| `peito` | lombo | 0, -40, 632 | 0, -345, 600 | X Z | leva escápulas e pescoço |
| `pescoco_1`, `_2` | em cadeia | 0, -355, 590 → 0, -440, 650 | 0, -520, 722 | X Y Z | |
| `cabeca` | pescoco_2 | 0, -520, 722 | 0, -775, 660 | X Y Z | |
| `queixo` | cabeca | 0, -585, 672 | 0, -752, 636 | X, 0 a 35° | mordida, uivo, latido |
| `orelha_E` | cabeca | 45, -545, 765 | 62, -550, 868 | X Z | para trás = medo ou ataque |
| `cauda_1`, `_2`, `_3` | em cadeia | 0, 322, 610 → 395, 525 → 430, 405 (y, z) | 0, 440, 285 | X Z | |
| `escapula_E` | peito | 38, -315, 668 | 65, -400, 521 | X ±18° + posição | desliza: y ±20, z até +35 |
| `umero_E` | escapula | 65, -400, 521 | 70, -282, 353 | X | |
| `radio_E` | umero | 70, -282, 353 | 56, -292, 130 | X | |
| `mao_E` | radio | 56, -292, 130 | 55, -317, 32 | X | metacarpo |
| `dedos_mao_E` | mao | 55, -317, 32 | 60, -378, 10 | X | pousados no chão |
| `femur_E` | pelvis | 60, 265, 573 | 80, 198, 355 | X | |
| `tibia_E` | femur | 80, 198, 355 | 62, 336, 165 | X | |
| `metatarso_E` | tibia | 62, 336, 165 | 60, 317, 32 | X | o jarrete é a cabeça dele; o calcanhar sai 25 para trás, até z 188 |
| `dedos_pe_E` | metatarso | 60, 317, 32 | 62, 262, 10 | X | |

**Limites** (ângulo de dentro): ombro 60 a 160; cotovelo 40 a 165; carpo 35 a 195; anca 50 a 160; joelho 45 a 160; jarrete 40 a 163.

**Como serve aos outros**
| Animal | Cernelha | O que muda |
|---|---|---|
| Cão | 750 | perna 7% mais comprida, tronco igual, 35% mais largo; posições no `design.json` dele |
| Raposa | 380 | escala 0,54; perna 10% mais curta para o corpo; cauda 1,7 × |
| Lobo de osso | 700 | **iguais ao lobo**; `extra_1` leva a manta. Boca sempre fechada: `queixo` sem chave |

**Os três andamentos ficam prontos na família:** passo, trote e galope. Cada animal escolhe quais usa em `walk-loop` e `run-loop`.

## 4. De casco — 28 ossos (teto 28)
Serve a: **ovelha, cabra, corço, boi, mula, boi de osso**. Sem `lombo`: a coluna destes quase não dobra. Sem vaga.

| Osso | Pai | Cabeça (x, y, z) | Ponta | Gira | O que faz |
|---|---|---|---|---|---|
| `pelvis` | — | 0, 230, 590 | 0, 60, 600 | X Y Z + posição | raiz |
| `peito` | pelvis | 0, 60, 600 | 0, -320, 555 | X Z, ±8° | |
| `pescoco_1`, `_2` | em cadeia | 0, -330, 540 → 0, -408, 635 | 0, -490, 740 | X Y Z | tem de chegar ao chão para pastar |
| `cabeca` | pescoco_2 | 0, -490, 740 | 0, -650, 625 | X Y Z | |
| `queixo` | cabeca | 0, -520, 693 | 0, -632, 612 | X, Z ±6° | rumina **de lado** |
| `orelha_E` | cabeca | 52, -508, 748 | 150, -515, 722 | Y Z | cai para o lado |
| `cauda_1`, `_2` | em cadeia | 0, 300, 575 → 0, 325, 480 | 0, 330, 385 | X Z | |
| `escapula_E` | peito | 45, -289, 601 | 78, -366, 468 | X ±14° + posição | y ±12; z até +70 a pastar |
| `umero_E` | escapula | 78, -366, 468 | 82, -255, 375 | X | quase escondido no tronco |
| `radio_E` | umero | 82, -255, 375 | 72, -260, 208 | X | |
| `mao_E` | radio | 72, -260, 208 | 70, -260, 68 | X | canela |
| `dedos_mao_E` | mao | 70, -260, 68 | 72, -308, 8 | X | quartela e casco: 50° com o chão |
| `femur_E` | pelvis | 72, 237, 557 | 95, 170, 392 | X | |
| `tibia_E` | femur | 95, 170, 392 | 72, 312, 235 | X | |
| `metatarso_E` | tibia | 72, 312, 235 | 72, 306, 70 | X | canela; o jarrete sai 25 para trás, até z 262 |
| `dedos_pe_E` | metatarso | 72, 306, 70 | 75, 258, 8 | X | quartela e casco |

**O casco pousa de chapa.** O boleto (a cabeça de `dedos_*`) desce até 25 com o peso e volta: é a mola deles.
**Limites:** ombro 80 a 145; cotovelo 60 a 160; carpo 45 a 182, **nunca para a frente**; joelho 60 a 150; jarrete 60 a 165.

| Animal | Cernelha | O que muda |
|---|---|---|
| Cabra | 700 | escala 1,08; pescoço 10° mais em pé; chifre na malha, em `cabeca` |
| Corço | 700 | canelas 1,35 ×, tronco 0,85 ×, garupa 20 mais alta que a cernelha |
| Boi e boi de osso | 1350 | escala 2,08; osso mais grosso, canela 0,85 ×, pescoço na horizontal; a canga é peça solta |
| Mula | 1350 | escala 2,08; pescoço 1,25 ×, cabeça 1,1 ×, casco inteiro; orelha para cima |

O passo é o da ovelha, com a velocidade a crescer com a **raiz da escala** (2,08 → 1,44), não com a escala: senão o boi parece miniatura.

## 5. Pesado — 31 ossos (teto 32)
Serve a: **javali, urso, e os de osso**. Só parado e andar passam de um para o outro.

| Osso | Pai | Cabeça (x, y, z) | Ponta | Gira | O que faz |
|---|---|---|---|---|---|
| `pelvis` | — | 0, 270, 570 | 0, 130, 600 | X Y Z + posição | raiz |
| `lombo` | pelvis | 0, 130, 600 | 0, -60, 625 | X Z, ±12° | |
| `peito` | lombo | 0, -60, 625 | 0, -400, 560 | X Z | |
| `pescoco_1`, `_2` | em cadeia | 0, -410, 550 → 0, -490, 540 | 0, -565, 535 | X Y Z | no javali quase não se vê |
| `cabeca` | pescoco_2 | 0, -565, 535 | 0, -925, 385 | X Y Z | |
| `queixo` | cabeca | 0, -630, 455 | 0, -880, 362 | X, 0 a 25° | |
| `focinho` | cabeca | 0, -870, 408 | 0, -925, 385 | X Z, ±15° | disco do nariz; no urso, o lábio |
| `orelha_E` | cabeca | 75, -600, 600 | 95, -610, 705 | X Z | |
| `crina_E` | peito | 12, -210, 756 | 43, -210, 841 | só na dobradiça | lâmina esquerda das cerdas, 90 de altura |
| `crina_D` | peito | -12, -210, 750 | -35, -210, 812 | só na dobradiça | lâmina direita, 66 de altura |
| `cauda_1` | pelvis | 0, 345, 590 | 0, 385, 410 | X Z | |
| `escapula_E` | peito | 55, -358, 618 | 92, -449, 423 | X ±14° + posição | y ±15, z até +25 |
| `umero_E` | escapula | 92, -449, 423 | 98, -318, 292 | X | dentro do tronco |
| `radio_E` | umero | 98, -318, 292 | 78, -318, 134 | X | |
| `mao_E` | radio | 78, -318, 134 | 75, -318, 50 | X | |
| `dedos_mao_E` | mao | 75, -318, 50 | 78, -352, 6 | X | |
| `femur_E` | pelvis | 80, 284, 527 | 105, 217, 320 | X | |
| `tibia_E` | femur | 105, 217, 320 | 72, 340, 162 | X | |
| `metatarso_E` | tibia | 72, 340, 162 | 70, 338, 52 | X | o jarrete sai 28 para trás, até z 195 |
| `dedos_pe_E` | metatarso | 70, 338, 52 | 72, 298, 6 | X | |

**O urso apoia a planta do pé inteira, com o calcanhar no chão.** No descanso dele, `metatarso` fica **deitado**, com o jarrete a z ~75, e `mao` a 35° do chão. Os nomes são os mesmos; as posições, dele. De pé (2 m), quem levanta é `pelvis`.
Ele não tem os dois ossos da crina: fica com 29.

**A crina dobra, não escala.** A dobradiça corre ao comprido do dorso, de (y -400, z 778) a (y -20, z 722). Ângulo a partir da vertical,
+ para a esquerda: **em pé, E +20° e D -20°**, abertas em V; **deitada, E -105° e D -100°**: caem as duas para a direita, a E por
cima da D, com o lado escuro para fora. O descanso do esqueleto é com elas em pé.
**Limites:** ombro 75 a 145; cotovelo 55 a 155; joelho 60 a 150; jarrete 60 a 160.

## 6. Andamentos
30 quadros por segundo. Ciclo de N quadros dura (N - 1) / 30 s; o último é igual ao primeiro. "E" e "D" são os lados.
| Andamento | Ordem | Apoio | Quem usa |
|---|---|---|---|
| **Passo** | pé E, mão E, pé D, mão D, a um quarto do ciclo cada | 62 a 65% do ciclo; sempre 2 ou 3 no chão | cão, ovelha, javali em `walk-loop` |
| **Trote** | mão E com pé D; mão D com pé E | 43% e um instante no ar entre os pares | lobo em `walk-loop`; javali em `run-loop` |
| **Galope de canino** (rotatório) | pé D, pé E, **voo esticado**, mão E, mão D, **voo encolhido** | 25% | lobo e cão em `run-loop` |
| **Galope dos outros** (transverso) | pé D, pé E, mão D, mão E, **um voo só, encolhido** | 27 a 31% | ovelha em `run-loop`; javali em `charge-loop` |

**No trote, o pé cai onde a mão do mesmo lado pisou:** meia passada tem de ser quase igual à distância entre mãos e pés parado (lobo: 640 contra 634). É a conferência mais rápida.
**Pé no chão não patina:** recua à velocidade do ciclo, em linha reta, até 2 de erro.

## 7. Pelo e lã no limite de triângulos
- **Massa primeiro:** o pelo grosso (pescoço, peito, nádega, cauda) é o próprio volume da malha, já inchado. Não se põe pelo por cima de um corpo liso.
- **Poucas pontas de malha,** só onde quebram o contorno visto de cima: cunhas de 4 a 8 triângulos, opacas, a apontar para trás, com a base enterrada 15.
- **O resto é pintura e relevo:** mechas de 20 a 60, na direção do pelo, ponta clara e raiz escura. **Sem transparência, sem folhas cruzadas, sem capas em camadas.**
- O sentido do pelo: do focinho para trás, a descer nas pernas, em redemoinho no peito.

## 8. Fontes e o que falta confirmar
**Limite (24/12/2026):** só li resumos de busca. Tentei abrir as páginas e **a rede deste ambiente não deixou**. Não vi nenhuma imagem.
| O quê | De onde veio |
|---|---|
| Ordem dos pés no galope de canino e os dois voos | [Universidade de Minnesota, anatomia veterinária](https://vanat.ahc.umn.edu/gaits/rotGallop.html); só carnívoros o usam, em regra ([mesma casa](https://vanat.ahc.umn.edu/gaits/info.html)) |
| Trote do lobo, 8,7 km/h em viagem | [Serviço Geológico dos EUA, lobos do Ártico](https://pubs.usgs.gov/publication/5222641) |
| A escápula é quem mais move o braço | [estudo com beagles](https://agris.fao.org/search/en/records/65dff24c63b8185d9cb0352b) |
| Alturas e pesos de cada animal | `referencias.md` de cada um |
| **Comprimento dos ossos do lobo, do cão e da ovelha** | altura dividida pelos fatores que a arqueologia usa (cão: úmero 3,37, rádio 3,22, fêmur 3,01, tíbia 2,92; ovelha: 4,28, 4,02, 3,53, 3,01, canelas 4,89 e 4,54). **Cito-os de memória: a busca não os confirmou** |
| Ossos do javali | estimativa minha, com alguns fatores de porco também de memória |
| Escápulas do lobo e do javali, metacarpos, dedos, ângulos parados, limites de giro | conhecimento geral de anatomia; **sem fonte lida** |

**Antes de modelar,** compare o perfil com uma fotografia de lado ou um esqueleto de museu de cada animal. Se uma articulação ficar a mais de 15 mm, vale a referência.
