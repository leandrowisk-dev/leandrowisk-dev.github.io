# Animação do Brás Carvalhal: EM PAUSA

Pausa por decisão do dono do projeto (2026-12-25). **Nada foi exportado:** os `.glb`, `.fbx` e `rig_teste.png` da pasta são os do Modelador, só com a T-pose e sem ações. Não há GIFs.
O trabalho está todo em `animacao.py`: as sete ações estão escritas e calculam até ao fim; nenhuma está acabada. As contas (`TRAB`) ficaram numa pasta temporária e refazem-se com `base` e `resolver`.

## Ações (30 fps; o segundo do quadro q é (q-1)/30)

| Ação | Quadros | Duração | Loop | Velocidade | Marcas |
|---|---:|---:|---|---|---|
| `idle-loop` | 84 | 2,77 s | sim | 0 | 34 a 54: a esquerda larga o pau, puxa a correia do cesto e volta |
| `walk-loop` | 29 | 0,93 s | sim | 1,11 m/s | direita no chão no 1, esquerda no 15 |
| `run-loop` | 21 | 0,67 s | sim | 2,16 m/s | pau só na direita, a esquerda na correia |
| `attack` | 43 | 1,40 s | não | 0 | pose armada 8 a 14 (0,23 a 0,43 s); acerto no 18 (0,57 s) |
| `hit` | 16 | 0,50 s | não | 0 | ponto mais longe no 5; o pé direito recua 150 mm |
| `alert` | 34 | 1,10 s | não | 0 | cabeça até ao 4; pose forte do 13 ao 22 |
| `death` | 66 | 2,17 s | não | 0 | pau no chão no 16; sentado no 24; tomba do 39 ao 52; parado do 60 |

## O que está feito e o que falta

Visto = folhas rápidas a 42° e de perfil, na malha leve. "Pesos novos" = o acerto do avental, em baixo.

| Ação | Feito | Falta |
|---|---|---|
| `idle-loop` | calculada com pano e pesos novos; vista de frente e a 35° | ver de perto a mão na correia |
| `walk-loop` | calculada com pano e pesos novos; vista sem os pesos novos | confirmar que a túnica já não fura o avental (furava no 12) |
| `run-loop` | calculada com pano e pesos novos; vista sem os pesos novos | o mesmo; o pau baixa mais no 14 do que no 4: ver se incomoda |
| `attack` | calculada com pano e pesos novos; lê-se como combate e a cara fica à vista | ver com os pesos novos (a túnica furava o avental do 16 ao 21). O punho esquerdo dobrava 69° e torcia 72° no acerto; mudei a direção do pau para o aliviar e não voltei a medir |
| `hit` | calculada com pano e pesos novos | medir a meta de baixo e ver |
| `alert` | calculada só com os pesos antigos; a cabeça vem primeiro e a pose lê-se | recalcular com os pesos novos e ver de perto |
| `death` | corpo, braços, cesto e pau assentam, vistos nas folhas | **a túnica.** Na simulação dobrava para cima da barriga e mostrava o avesso (18 ao 66). Troquei-a por `no_colo` (a saia segue as coxas, como na pose provada do Modelador). **Esse código nunca correu.** |

Em todas falta: `bracos`, `medir` e `saltos` nas duas versões, ver as folhas da malha cheia, exportar, `inspecionar_glb.py`, `ver_queda.py`, GIFs (3/4 e `_alto`) e `rig_teste.png`.
Os limites por quadro (pés e joelhos 200 mm, bacia 130), a emenda dos ciclos, os pés no chão e o pau contra corpo, cesto e chão **ainda não foram medidos**.

### Meta do `hit`
A 42°, na leve, contra o quadro 1: o contorno muda pelo menos 25% de frente, 30% de lado e 25% de costas, com o máximo até ao quadro 6, e a cabeça anda 180 mm ou mais.
A conta é a área que muda de estado a dividir pela área do quadro 1; assim dá os números que o revisor publicou para a Dórdia e a Guiomar, e perto dos do Soeiro.
A versão **anterior** deu 34% de frente, 57 e 67% dos lados e 32% de costas, com a cabeça a andar 242 mm, mas de um dos lados o máximo caía no 7. A de agora adianta o pico para o 5 e não foi medida.

## Próximo passo
Um processo de cada vez, com `nice -n 10`; `TRAB` é uma pasta temporária:

1. `animacao.py base TRAB cheia` e `base TRAB leve` (uns 4 a 7 minutos cada, com a máquina cheia).
2. `animacao.py resolver TRAB death` e ver 18, 24, 34, 45, 51 e 66 de frente, de lado e de costas: avesso escondido, pano sem entrar no chão.
3. `animacao.py resolver TRAB` para as sete; confirmar o avental no `walk-loop` 12 e no `attack` 16 a 21; medir o `hit`.
4. `bracos`, `medir` e `saltos`; corrigir. Só depois exportar, inspecionar e fazer os GIFs. A leve tem de ficar abaixo de 1,2 MB.

`SEM_PANO=1` no ambiente dá um rascunho rápido, sem saia. `base`, `medir` e `gifs` sem versão correm dois processos ao mesmo tempo: usar com versão, `_medir` e `_gif`.

## Decisões a manter
- **`attack` arma por cima do ombro esquerdo**, não como na pose `arma` do design: nessa, o antebraço tapava a cara a 42°. Bacia, tronco e pés abrem para a esquerda e o pé direito entra no golpe.
- **Pau:** direita a 250 mm da ponta lisa, esquerda a 640, sempre; polegares para o encaixe.
- **Pesos do avental** (`avental_na_tunica`): na cópia de trabalho, o avental recebe os pesos da túnica por baixo. Com os dele, a túnica furava-o quando uma folha da saia abria mais do que a vizinha. Não muda vértices, UV, faces nem texturas.
- Nada foi alterado em `../camponeses/comum/`.

## Ossos secundários

| Osso | Pai | O que faz |
|---|---|---|
| `sec_arma` | `RightHand` | o pau; solta-se da mão na `death` |
| `sec_cesto` | `Spine2` | cesto e raios; mola curta, chega atrasado ao peito e não entra nas costas |
| `sec_saia_F`, `sec_saia_FE`, `sec_saia_FD`, `sec_saia_T` | `Hips` | túnica e avental: frente, frente esquerda, frente direita e trás |

O esqueleto tem 58 ossos (52 do Mixamo e estes 6); o limite é 64. O Mixamo deita fora os `sec_*`.
A física de mola e o uso em Godot, Unity e three.js escrevem-se com a entrega, no molde de `../soeiro-nogueira/animacao.md`.
