# Javali — Design

- **Quer:** que o deixem fossar. Defende o souto, a lama e o caminho por onde sempre passa.
- **Teme:** ser cercado. É por isso que investe: abre um buraco e foge por ele.
- **Avisa:** **a crina levanta-se, a cabeça baixa e a mão risca o chão.** Depois corre a direito, e a direito não sabe virar.

Medidas em milímetros. Frente = -Y, esquerda dele = +X, chão em z 0. Esqueleto **pesado**, sem nenhuma mudança: [`../animais/esqueletos.md`](../animais/esqueletos.md). O urso parte dele.
Números de tela são calculados (17 por pixel); nada foi renderizado. É um bicho da serra, não uma besta.

## 1. Silhueta e leitura
**"A cunha."** Alta e grossa à frente, estreita atrás, a acabar num focinho comprido. Sem pescoço. Pernas curtas e finas de mais para o corpo.

| Parte, câmera a 52° | A 64 px | Se não aparecer |
|---|---|---|
| Corpo, do focinho à garupa | 75 px de lado, 59 de frente; **20 de largo no ombro, 14 na anca** | alargar o ombro, nunca a anca |
| Crina deitada | risca escura de 2 px | — |
| **Crina em pé** | **duas riscas claras em V, 3 a 4 px, da cernelha ao meio do dorso** (22 px) | clarear a base das cerdas; altura até 110 |
| Focinho | 10 × 5 px, mais claro na ponta | clarear a bochecha |
| Presas | 1 a 2 px, só de perto | não aumentar |

**Valores** (chão 0,03 a 0,05): flanco **0,11**, com pontas a 0,20; crina 0,03; **base da crina 0,36**; bochecha 0,20. É escuro: separa-se do chão pelas pontas claras das cerdas e pela sombra debaixo dele, não pela cor.

**O sinal que não falha:** parado, o dorso é uma linha escura. Zangado, acende-se uma risca clara no meio dele, vista de qualquer lado. É o mesmo sinal no `alert`, na `charge-loop` e no `attack`.

## 2. Corpo
**800 na cernelha,** com a crina deitada (pele a 790; crina em pé, 863). Macho adulto, ~85 kg.
| Medida | Valor |
|---|---|
| Focinho à nádega | 1 275 |
| Garupa | z 650: **o dorso desce 140 para trás** |
| Peito | 330 de largo, 470 de fundo com as cerdas: quilha a z 320, quase no cotovelo |
| Anca | 235 de largo |
| Cabeça | **390**, um terço do comprimento; 210 de largo nas faces; perfil a direito |
| Disco do focinho | 60 × 48 |
| Orelha | 110, em pé, peluda |
| Presas de baixo | **45 à vista**, Ø 13, curvas para cima e para trás; as de cima, 18 |
| Cauda | 185, a direito, com pincel; **sem caracol** |
| Pernas | abaixo do peito só 320; canela Ø 38; casco 55 × 45, com dois dedos soltos atrás, a z 45 |

O cotovelo fica **colado ao peito e quase escondido**; o jarrete é bem marcado, a z 195.
O ombro tem por baixo do pelo uma placa grossa: a massa do ombro é lisa, não musculosa.

## 3. Cerdas e crina
- **Volume na malha:** cachaço, bochecha, barriga da garganta.
- **Crina:** duas lâminas, da cernelha (y -400) ao meio do dorso (y -20), com a beira de cima dentada (12 dentes). A esquerda tem 90 de altura, a direita 66.
  Lado de fora escuro; **lado de dentro e base claros**. **Dobram, sem escala nenhuma,** nos ossos `crina_E` e `crina_D`:
  - **em pé,** abrem em V, 20° para cada lado, e mostram o claro;
  - **deitadas,** caem as duas para a direita, a esquerda por cima: só se vê o escuro, com ~15 de altura.
- Da nuca à cernelha as cerdas são volume e pintura escura, sem lâmina: ali o pescoço dobra.
- Oito pontas de malha: 2 em cada bochecha, 2 no peito, 2 no pincel da cauda.
- Cerdas pintadas de 40 a 70, ralas, a direito, cada uma com a ponta clara e rachada. **Sem ondas:** isto é cerda, não pelo de lobo.

| Chave | Hex | Uso |
|---|---|---|
| `cerda` | #655A4C | **dominante**: corpo; ponta #8C7C64 |
| `crina` | #2C2621 | crina, orelhas, pernas |
| `crina_base` | #B39F7A | lado de dentro da crina |
| `bochecha` | #8C7A62 | bochecha, focinho atrás do disco |
| `pele` | #6A5148 | disco do focinho, beiço |
| `presa` | #CFC2A0 | presas; raiz #9A8860 |
| `casco` | #241F1B | cascos |
| `boca` | #6E423C | dentro da boca |
| `olhos` | #3A2618 | olhos pequenos |

**Superfícies:** cerda 0,80; lama seca nas pernas e na barriga #6E5C46, 0,95; disco 0,40; presa 0,35; casco 0,50. Metal 0. Fonte: `texturas.pelo`, fio grosso e ralo; `texturas.lama`; `texturas.chifre`.

## 4. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30.
| Ação | Quadros | Segundos | O que faz |
|---|---|---|---|
| `idle-loop` | 100 | 3,30 | focinho a z 60, fossa duas vezes (no 20 e no 44: empurra 80 e levanta); no 70 levanta a cabeça e escuta; cauda sacode |
| `walk-loop` | 25 | 0,80 | **passo**, pernas curtas e rápidas, dorso parado, cabeça baixa a acenar 15 |
| `run-loop` | 15 | 0,47 | **trote**, cauda em pé: é como foge |
| `alert` | 22 | 0,70 | risca o chão, ver abaixo. **Acaba em pose de investida.** Se ele atacar, o jogo emenda no `attack` sem mistura; **se não atacar, mistura 0,30 s para o `idle-loop`** (ou 0,15 s para o `run-loop`, se foge), e a crina deita nesse tempo. Se só esperar, segura o quadro 22 até 0,5 s |
| `charge-loop` | 12 | 0,37 | **galope**, crina em pé, cabeça a z 330, a direito |
| `attack` | 36 | 1,17 | ver abaixo |
| `stun-loop` | 46 | 1,50 | ver abaixo |
| `hit` | 8 | 0,23 | quase não acusa: a cabeça vira 15° e a crina salta |
| `death` | 54 | 1,77 | ver abaixo |

| | Passada | Velocidade | Ordem e apoio |
|---|---|---|---|
| `walk-loop` | 0,80 m | **1,0 m/s** | pé E 1, mão E 7, pé D 13, mão D 19; 15 quadros de apoio |
| `run-loop` | 1,25 m | **2,68 m/s** | mão E com pé D no 1, mão D com pé E no 8; 6 de apoio |
| `charge-loop` | 2,20 m | **6,0 m/s** | pé D 1, pé E 2, mão D 5, mão E 7, no ar do 10 ao 12; 3 de apoio |

### `alert`: risca o chão
1–5: a cabeça vira de uma vez para a frente. **5–9 a crina levanta-se**, a cabeça baixa até z 300, as orelhas vão para trás. A mão direita risca **duas vezes**, do 6 ao 11 e do 13 ao 18: avança 60, crava e puxa 240 para trás. Pose forte no 9 (0,27 s).
Do 19 ao 22 o peso vai para trás. **Não volta à pose parada:** emenda no `attack` ou na `charge-loop`, com a crina em pé.

### `attack`: investida e gancho (acerto no 22 = 0,70 s da partida)
| Quadros | O que acontece |
|---|---|
| 1–8 | recolhe 150: garupa baixa, crina em pé, cabeça a z 300. **É o aviso** |
| 9–19 | dispara: um galope inteiro, no lugar; quem o leva é o jogo |
| 20–21 | as mãos cravam; a cabeça mete-se por baixo |
| **22** | **gancho de baixo para cima: presas de z 250 a z 620, a passar por (±55, -1020, 560)**, na coxa |
| 23–26 | a cabeça segue até z 760, virada 20° para a esquerda; os pés escorregam 100 |
| 27–36 | abana a cabeça; crina a meio |

Dano do 20 ao 24; cancelável do 28.
**Investida comprida:** `alert` → `attack` 1 a 12 → `charge-loop` as voltas que forem precisas → `attack` a partir do 13. O gancho cai **0,30 s** depois da entrada no 13. O quadro 12 e o 1 da `charge-loop` são a mesma pose.
**Quem sai da frente escapa:** na `charge-loop` ele não vira mais de 5°. O corpo todo aponta para onde vai, e a risca clara da crina desenha a linha.

### `stun-loop`: bateu no muro
Mãos abertas 330, joelhos de trás dobrados, garupa a balançar 40, cabeça pendurada a z 350 a fazer um oito de 15°, orelhas caídas, crina deitada. Sem estrelas e sem baba.

### `death`
1–10 as mãos dobram, os carpos no chão; 11–22 o focinho desliza 200; 23–34 a garupa cai para a esquerda; 35–44 a cabeça assenta, a crina baixa devagar até o 46; do 46 ao 54 parado.
**Repouso:** sobre o lado esquerdo, pernas esticadas e juntas. Alto até z 330. Ocupa 1,4 × 0,8 m. Sem sangue.

## 5. Orçamento e variação
Leve **2 422** de 2 500, 1 malha, 1 material, atlas 512, 31 ossos. Cheia de trabalho até 6 000, atlas 1024.
**Variação:** escala 0,88 a 1,05; cor toda por 0,85 a 1,15; quadro inicial sorteado.

## 6. Notas para o Modelador
**Essencial, nesta ordem:** cunha com a garupa baixa; cabeça comprida sem pescoço; crina que abre; pernas curtas e finas; focinho mais claro.
**Pode simplificar:** dentro da boca, dedos, disco (seis lados, narinas pintadas).
**Cuidado:** ao levantar, a lâmina esquerda sai primeiro e a direita um quadro depois; ao deitar, a direita vai primeiro. Assim não se atravessam.
**Não incluir:** presas de elefante, olhos vermelhos, corcunda exagerada, cauda em caracol, pele rosada, espuma, cicatriz.
