# Domingos Vasques: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade,
azul = metal). Atlas de 2048 na cheia e 512 na leve. Malha, UV e pesos são os do modelo aprovado: conferidos vértice a vértice,
diferença 0. Fotos em `materiais.png` (pose parada do modelo, com os mesmos mapas do `.glb`); origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa final da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Metal | Cor mediana |
|---|---|---|---|---|---|---|
| `couro` | avental | poro de boi, vinco de dobra, lustro e queima por uso | poro de 4 mm, vinco de 1,4 mm | 0,49 / 0,62 / 0,90; barriga 0,49, barra 0,90 | 0 | #694228; barra #291C14 |
| `couro__escuro` | correias, reforço, sapatos | grão, quina clara, pesponto cru | grão de 0,6 a 2 mm, ponto de 5 mm | 0,49 / 0,62 / 0,78 | 0 | #5F4128 |
| `couro__camurca` | beirada e avesso do avental | camurça; preta onde o fogo mordeu | grão fino | 0,83 / 0,86 / 0,89 | 0 | #7E5F40 |
| `linho` (e avesso) | camisa, gola, rolos, pontos | tafetá irregular com foto Hessian | fio de 1,3 mm | 0,91 / 0,93 / 0,95 | 0 | #A29578 |
| `fuligem` | touca | lã pisoada: feltro, sem trama | pelo de 4 mm | 0,92 / 0,94 / 0,96 | 0 | #483A2F |
| `fuligem__calca` | calça | tafetá grosso com mescla | fio de 2,3 mm | 0,94 / 0,96 / 0,98 | 0 | #594B3E |
| `ferro__martelo`, `ferro__forja` | corpo do martelo, tenaz | preto de forja batido, carepa em placas | batida de 12 a 14 mm | 0,43 / 0,52 / 0,59 | 0,90 a 0,92 | #58585C |
| `ferro__face`, `ferro__atrito` | face e gume; boca e pega da tenaz | risco de uso; a pega é escura e lisa | risco de 0,8 mm | 0,19 na face; 0,22 a 0,44 na tenaz | 1,0 | #C7C8CC na face |
| `ferro__ferradura` | ferradura | corpo escuro, aro de fora gasto, dois furos com ferrugem (sem metal) | batida de 8 mm | 0,25 / 0,45 / 0,54 | 0,95 | #666666 |
| `madeira` | cabo do martelo | veio ao longo do cabo; pega escura | veio de 0,4 a 3 mm | 0,42 / 0,63 / 0,80 | 0 | #775A3A |
| `pele`, `olhos`, `cabelo` | rosto, braços, mãos; bigode, têmporas | poro, corado, cicatriz, fuligem no nó e na unha; cerda | poro de ~1 mm | 0,60; 0,26; 0,69 | 0 | #A06A50; íris #45372A; #635647 |

Densidade na cheia: rosto 1,5 ponto por mm, ferramentas 1,2, mãos 0,9, avental 0,8, camisa 0,7, calça 0,5. Na leve, um ponto mede cerca de 5 mm.

## O que conta história
- **Avental, por uso e não por mancha solta:** peito, barriga e coxas roçados, mais claros e com brilho em faixas (bancada, bicho, casco);
  arrasto de mão suja no quadril, dos dois lados; beiradas do peito engorduradas.
- **Fogo:** 170 queimaduras miúdas e 9 maiores num leque no meio, na altura da bigorna, com furo preto e borda levantada; fuligem que
  escorre; barra seca, craquelada e chamuscada, mais alta perto das três mordidas da malha.
- **Dobra:** vincos sob a barriga, na correia, no sovaco do peito e acima do joelho, com a crista clara ao lado do fundo.
- **Ferro escuro, claro só onde trabalha:** face e gume do martelo, boca da tenaz, quinas roçadas e o aro da ferradura. Couro preto
  de tanino em volta dela.
- **Reforço da coxa:** liso no centro, arranhado de casco. Correias poídas no alto do ombro, com pesponto nas pontas.
- **Pele:** rosto, nariz largo e antebraço corados, braço de cima mais claro, testa branca sob a touca, veia miúda, barba de três dias
  na cor, cicatrizes de fagulha diferentes em cada braço, fuligem nos nós, unhas e linhas da palma. Bigode amarelado de fumo no meio.
- **Panos:** suor seco entre as espáduas, no sovaco e na gola; fumo nos ombros e rolos; sal e sebo na testa da touca; poeira só na canela e na sola.

## Diferenças do design
- O chamuscado desceu do colo para a barra, como pediu a direção: no colo ele virava camuflagem.
- A pega da tenaz ficou escura e lisa (#5E5D5E), não clara: prata em toda a haste era o que dava o ar de cromado.
- Nove cicatrizes pequenas (quatro num braço, cinco no outro), e não seis.
- O couro leva a cor 7% menos vermelha que #7B4A2A: a luz quente e o rebate avermelham na cena.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem poro, arranhão nem craquelado; 26 fagulhas maiores; vinco e pesponto mais largos; reforço
com pesponto pintado; cicatriz só como um tom (viravam pontos brancos); bigode, sobrancelha e íris com mais contraste; lustro do avental menos forte (0,47), porque sem o poro ele virava bola de plástico.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---|---|
| `domingos-vasques.glb` | 2190 | 3501 |
| `domingos-vasques.fbx` | 8991 | 3482 |
| `domingos-vasques_mixamo.fbx` | 8976 | 3467 |
| `domingos-vasques_leve.glb` | 447 | 542 |
| `domingos-vasques_leve.fbx` | 806 | 569 |

Medidos antes das ações, que somam o seu próprio peso.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    domingos-vasques cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  domingos-vasques cheia   # grava as cinco imagens
python3 personagens/camponeses/comum/materiais.py aplicar domingos-vasques cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/camponeses/comum/materiais.py trocar  <pasta de mapas> <arquivo .glb ou .fbx> ...
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. Se a malha mudou, isto é o passo 2 da sequência em `animacao.md`, "Regerar". Onde cada coisa vai e o que gastou: `domingos-vasques/materiais.py`. As
receitas: `comum/pintura.py` (`couro_grosso`, `chamusco`, `fagulhas`, `ferro_de_forja` são novas e servem aos outros).
No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem o ORM do `.glb` direto.

## Limites
- O metal depende do que há para refletir: em cena toda escura ele escurece. Os closes de ferro usam um estúdio de painéis.
- Poro e fio de 1 mm ficam no limite do mapa: aparecem como grão irregular, não um a um.
