# Cão de guarda — Design

- **Quer:** que ninguém passe do muro sem ele saber. Guarda o que é dele: o casal, o rebanho, o homem que lhe dá pão.
- **Teme:** pouco. Só foge quando o dono cai ou quando a casa se cala; e foge para dentro, para o rebanho.
- **Avisa:** levanta-se, põe-se de frente e **ladra duas vezes, com as mãos a saltar do chão**. Só depois corre.

Medidas em milímetros. Frente = -Y, esquerda dele = +X, chão em z 0. Esqueleto **canino**: mesmos ossos do lobo, **posições próprias** (seção 2). Regras em [`../animais/esqueletos.md`](../animais/esqueletos.md).
Números de tela são calculados (17 por pixel); nada foi renderizado. Tipo mastim da serra, sem nome de raça: em 1350 não havia raças.

## 1. Silhueta e leitura
**"O portão."** Um bloco claro e largo sobre quatro colunas, cabeça grande, cauda enrolada. Onde o lobo é um risco, ele é um quadrado.

| Parte, câmera a 52° | A 64 px | Se não aparecer |
|---|---|---|
| Corpo | 66 × **18 px** | alargar o peito até 330 |
| Malhas escuras | cabeça, sela e raiz da cauda: 3 manchas | juntar manchas pequenas, nunca acrescentar |
| Coleira | 3 px, escura no pescoço claro | alargar até 65 |
| Cauda no `alert` | gancho de 14 px por cima da garupa | |
| Sentado | triângulo de 45 px, com as malhas em cima | |

**Valores** (chão 0,03 a 0,05): pelo claro **0,52**; malha 0,15; coleira 0,05.

| Não parece lobo porque | Lobo | Cão |
|---|---|---|
| Largura | 11 px | 18 px |
| Cor de cima | dorso escuro | **dorso claro com malhas** |
| Orelha | em pé | **caída, em triângulo** |
| Cabeça | baixa, estreita, focinho comprido | alta, larga, testa marcada, beiço |
| Cauda | a direito | em gancho |
| Pescoço | crina | barbela e **coleira** |

## 2. Corpo
**750 na cernelha,** tão alto como comprido (750 da ponta do ombro à nádega). **O cotovelo passa de meia altura.** ~60 kg.
| Medida | Valor |
|---|---|
| Peito | 300 de largo, 345 de fundo, quilha a z 405 |
| Barriga | 260 de largo, z 440, pouco recolhida |
| Cabeça | 285 × 190; focinho 125, mais curto que o crânio; degrau da testa 30 |
| Orelha | 120, cai até a altura do olho |
| Beiço | desce 15 abaixo do queixo |
| Cauda | 430 com pelo, até o jarrete; grossa, 95 |
| Mãos | 110 × 95, a 210 uma da outra |

**Posições diferentes das do lobo** (y, z; lado esquerdo com x):
| Osso | Cabeça → ponta |
|---|---|
| `pelvis`, `lombo`, `peito` | (245, 660) → (110, 680) → (-50, 685) → (-355, 650) |
| `pescoco_1`, `_2` | (-365, 640) → (-440, 710) → (-520, 785) |
| `cabeca` / `queixo` | (-520, 785) → (-800, 715) / (-590, 725) → (-775, 685) |
| `orelha_E` | x 80, (-560, 835) → x 105, (-590, 725) |
| `cauda_1` a `_3` | (318, 650) → (400, 565) → (445, 430) → (455, 290) |
| `escapula_E`, x 60 → 95 | (-300, 715) → (-400, 565) |
| `umero_E`, x 95 → 105 | (-400, 565) → (-254, 398) |
| `radio_E`, x 105 → 100 | (-254, 398) → (-264, 145) |
| `mao_E`, `dedos_mao_E`, x 100 → 105 | (-264, 145) → (-291, 36) → (-355, 12) |
| `femur_E`, x 85 → 105 | (255, 615) → (171, 385) |
| `tibia_E`, x 105 → 92 | (171, 385) → (311, 178) |
| `metatarso_E`, `dedos_pe_E`, x 92 → 95 | (311, 178) → (291, 36) → (236, 12) |

## 3. Pelo, cores e coleira
Pelo grosso e meio comprido: 50 no pescoço e na nádega, curto na cara, na orelha e nas pernas. Volume já na malha. **Dez pontas:** 4 no pescoço, 2 em cada nádega, 2 na cauda. Sujo de terra até ao cotovelo.

| Chave | Hex | Uso |
|---|---|---|
| `claro` | #CDBE9E | **dominante**: corpo, pernas, focinho, ponta da cauda |
| `malha` | #7E6A50 | cabeça e orelhas (com risca clara na testa), sela descaída para a esquerda, raiz da cauda; pelo misturado de escuro #4A3E30 |
| `couro` | #5A3B26 | coleira |
| `escuro` | #2A241F | nariz, beiço, contorno do olho, unha |
| `boca` | #8A5450 | língua |
| `dente` | #CFC3A8 | dentes |
| `olhos` | #6B4A28 | olhos castanhos |

**Coleira:** couro de **55 × 6**, com nó de couro e ponta de 80, afundada 12 no pelo, com o pelo a fugir dos dois lados. Sem bico de ferro e sem metal. Segue `pescoco_1`.
**Superfícies:** pelo 0,88, mechas de 40 a 70; couro 0,55, esfregado #7E5A3E; nariz 0,35; beiço 0,45. `texturas.pelo`; `comum/pintura.couro`.

## 4. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30. **Sem `death`:** é animal de camponês, foge com `run-loop`.
| Ação | Quadros | Segundos | O que faz |
|---|---|---|---|
| `idle-loop` | 90 | 2,97 | de pé, cabeça alta; olha 25° para cada lado, no 30 e no 62; a cauda balança 8° |
| `walk-loop` | 25 | 0,80 | **passo**, pesado: a cabeça sobe e desce 20, a pele do ombro rola |
| `run-loop` | 13 | 0,40 | galope do lobo, com menos dobra: lombo ±10° |
| `sit-loop` | 90 | 2,97 | ver abaixo |
| `attack` | 34 | 1,10 | ver abaixo |
| `hit` | 10 | 0,30 | não foge: baixa a cabeça, o peito cede 40, volta |
| `alert` | 25 | 0,80 | dois latidos, ver abaixo |

| | Passada | Velocidade | Ordem |
|---|---|---|---|
| `walk-loop` | 0,96 m | **1,2 m/s** | pé E 1, mão E 7, pé D 13, mão D 19; 15 quadros de apoio |
| `run-loop` | 2,20 m | **5,5 m/s** | pé D 1, pé E 2, voo, mão E 7, mão D 8, voo; 3 de apoio |

### `attack` (acerto no 12 = 0,37 s)
1–4 peso para trás, cabeça baixa, beiço sobe; **5–7 segura de frente, imóvel**; 8–11 carrega com o peito, as mãos a 200 do chão; **12 a boca fecha em (0, -960, 860)**, com a bacia 220 à frente do lugar; 13–17 empurra mais 80 com o corpo; 18 mãos no chão; 19–34 recua para o lugar,
sempre de frente. Dano do 11 ao 14; cancelável do 20. O lobo salta e sai; **o cão empurra e fica**.

### `alert`: ladra
A cabeça vira até o 5, a cauda enrola por cima da garupa. **Latido no 7 e no 17 (0,20 e 0,53 s):** o focinho sobe 20°, a boca abre 30° num quadro e fecha em três, o peito salta e **as mãos saem 60 do chão**. Pose forte no 7. Do 21 ao 25 volta.
De cima, o bloco dá dois saltos para a frente, de 40. O jogo pode repetir a ação.

### `sit-loop`
Mãos no sítio, garupa no chão, tronco 39° em pé. Anca a (y 218, z 185), joelho (-26, 200), jarrete (174, 50): **o metatarso fica deitado no chão**. Cauda pousada, para a direita. Boca aberta 10°, a língua a mexer com a respiração; no 50 uma orelha levanta-se.
Entrada e saída com mistura de 0,3 s.

## 5. Orçamento e variação
Leve **2 490** de 2 500, atlas 512, 30 ossos. Cheia de trabalho até 6 000.
**Variação:** escala 0,94 a 1,05; a cor toda por 0,85 a 1,05. **As malhas são da textura:** se o jogo quiser um cão todo pardo, é a mesma malha com outra textura de 512, não outro modelo.

## 6. Notas para o Modelador
**Essencial, nesta ordem:** largura; dorso claro com três malhas; orelha caída; coleira; cotovelo alto e pernas direitas.
**Reaproveita do lobo:** a malha das pernas, a boca, os laços das articulações e as ações, regravadas com cinemática inversa para as novas posições.
**Não incluir:** orelha cortada, coleira de picos, corrente, dentes à mostra parado, baba, rugas de molosso moderno, preto e castanho de cão pastor.
