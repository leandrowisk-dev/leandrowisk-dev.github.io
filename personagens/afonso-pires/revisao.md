# Afonso Pires, "o Pedrisco": revisão

## Rodada 1 — 2026-12-24

**Veredito:** CORREÇÕES NECESSÁRIAS

O corpo, os braços, as mãos, o tiro de funda, o `alert` e a queda estão aprovados. O que impede são dois panos, ambos do Animador: a coxa direita rasga a barra
da túnica a cada passada da corrida, e o capuz fica em pé, armado, na pose final da `death`.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 980 | 1,612 m | 64 | 4 | 2048 | 2 987 KB | nenhum |
| Leve | 4 983 | 1,606 m | 64 | 4 | 512 | 976 KB | nenhum |

Uma malha e um material de duas faces. `.glb` e `.fbx` iguais nas sete ações, até 0,09 mm.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | pastor novo e miúdo, de funda; gente da vila, não soldado |
| Silhueta e leitura a 52° | ✅ | capuz, capa listrada de pregas, bolsa de pedras e funda; não se confunde com os outros |
| Costas e perfil | ⚠️ | capa em pregas e remendo bem; correia afastada das costas: menor 1 |
| Materiais | ✅ | lã, linho, couro, corda e pele distinguem-se; sem emenda nem estiramento à vista |
| Ombro, cotovelo, punho e dedos | ✅ | parecem de gente nas sete ações; nenhuma pose impossível |
| `attack` | ✅ | lê-se como arremesso: ver ponto 2 |
| `alert` | ✅ | susto no 4 e 5, pose forte no 13, segura até o 22, 1,2 s; aponta e ergue a funda; olhar no inimigo; muda bem de cima |
| `hit` | ✅ | encolhe, a capa abre, lê-se logo |
| `idle-loop`, `walk-loop` | ✅ | emendas de 0,0 mm, pés firmes, túnica limpa (até 3 cm² de calça) |
| `run-loop` | ❌ | a coxa direita fura a túnica: correção 1 |
| `death`, corpo | ✅ | tropeça, larga a funda, cai sobre as mãos. No fim, cabeça a 2 mm do chão (6 na leve), mãos e cotovelos a 10 ou menos: nada paira |
| `death`, capuz | ❌ | casca em pé: correção 2 |
| Bolsa, chocalho e faca | ✅ | a bolsa pesa, atrasa e para; chocalho e faca: ver ponto 5 |
| Textos | ⚠️ | menor 5 |

**O que olhei.** Folhas de perto, do quadril para cima, a 350 a 400 px, de frente, a 45° e a 52°: `attack`, `alert`, `hit` e `death` na cheia, a cada 3 quadros;
`walk-loop` e `run-loop` (a cada 3) e `idle-loop` (a cada 6) na leve. Mais closes da coxa, axila, funda, capuz e correia, a corrida da cheia, a pose final das duas versões,
corpo inteiro com costas e perfil, 36 fotos no tamanho do jogo e o `ver_queda.py`. A régua `bracos.py`, lida nos `.glb`, dá os mesmos avisos do `animacao.md`.

### Os seis pontos do Diretor
1. **Franja escura na `run-loop` 15: é defeito, e não é avesso nem buraco na malha.** É a calça: a coxa direita sobe e atravessa a barra da túnica, que fica recortada em dentes à volta dela.
   Acontece nas duas versões, e pior na cheia. Correção 1.
2. **`attack` 18 a 24: arremesso, sem dúvida.** O cotovelo vai à frente da mão, o tronco vira, o pé esquerdo recebe o peso e o braço cruza o corpo depois da largada. A mudança de 32° no 20
   é o chicote do disparo; quadro a quadro não se vê junta a saltar. Aprovado.
3. **Capuz: parece armado; não passa. Correia: passa, com ressalva.** Cair para trás ao tropeçar é natural e fica bem até o 22. Depois, o capuz mantém a forma de quando tinha a cabeça dentro.
   Correção 2. A correia não é problema da queda: tem a mesma folga em todas as ações. Menor 1.
4. **Axila no `alert` 13 a 20: não é furo.** Vê-se a camisa, em sombra, e o forro escuro da capa por trás dela, porque o braço ergue a aba. Com a capa aberta de lado, é o que se espera. A 52° não se nota.
5. **Chocalho e faca rígidos: não se nota.** Na corrida o chocalho fica a 12 a 16° da vertical e a faca a 21 a 26°. A 52° só se vê o chocalho, pequeno, a acompanhar o cinto. Não peço osso novo.
6. **Pontas da funda: sim, há trecho partido em linha reta.** Do 16 em diante cada corda são dois paus com uma quina no meio, e assim fica no chão, em losango. Menor 2.

### Correções obrigatórias
1. **[Animador] `run-loop`: a coxa direita atravessa a túnica.** Do 11 ao 16, a cada passada. O pano some por dentro da coxa e sobram dentes e uma lasca solta na anca (na cheia, bem à vista no 15 e 16).
   É à vista a 52°, de perto. No tamanho do jogo lê-se como túnica curta, mas é um ciclo e pisca sempre no mesmo sítio. O `animacao.md` não o declara: a tabela só mede a perna fora da capa.

   | Calça à frente da túnica a 52°, cm² (pior vista) | 11 | 12 | 13 | 14 | 15 | 16 |
   |---|---:|---:|---:|---:|---:|---:|
   | Cheia | 45 | 17 | 16 | 46 | 52 | 26 |
   | Leve | 35 | 28 | 17 | 23 | 21 | 12 |

   → A barra tem de subir com a coxa e pousar por cima dela, ou o joelho subir menos. Conferir: até 5 cm² em todos os quadros do ciclo, de −50° a 50°, a 10° e a 52°, nas duas versões,
   e a barra sem dentes no 11, 14, 15 e 16, vista de perto. O lado esquerdo (2 a 7) chega a 15 cm² na cheia e 17 na leve: se vier junto, melhor.
2. **[Animador] `death`: o capuz fica em pé sobre a nuca, aberto como um funil.** Do 31 ao fim, nas duas versões. Deitado de bruços, o capuz vazio ainda mede 20 × 26 × 26 cm, quase o mesmo que
   vestido, e sobe a 41 cm do chão: é o ponto mais alto do corpo caído, uns 18 cm acima do pano da nuca. Lã sem cabeça dentro cai. No tamanho do jogo lê-se como
   capuz caído; de perto, a 52° e em qualquer vista mais baixa, parece uma casca dura. É a pose que fica na tela.
   → Deitar `sec_capuz` para trás, sobre as costas, e achatá-lo (por escala no osso, se girar não bastar), a assentar com o corpo, entre o 31 e o 47. Conferir na pose final: ponto mais alto do capuz
   até uns 8 cm acima do pano por baixo dele, sem entrar na capa nem na correia à vista, boca do capuz fechada ou caída, nas duas versões; e parado do 47 ao fim.

### Observações menores (não bloqueiam)
1. **[Modelador] Correia nas costas:** passa a até 49 mm do pano na cheia e 44 a 48 na leve, em todas as ações, com ar à vista entre ela e a capa, a 45° e a 52°, de perto. Na pose final a ponta ainda
   sobra para fora da bolsa, como uma lâmina. No tamanho do jogo são poucos pixels. **É a primeira que eu corrigiria:** aproximar a correia do pano (até uns 15 mm) resolve todas as ações de uma vez.
2. **[Animador] Funda em segmentos retos:** `attack` 22 a 31 e `death` do 16 ao fim. No tamanho do jogo a quina ainda se percebe no `attack` 30. Alargar a passagem de pesos entre os ossos
   da corda, para a dobra virar curva, e no chão desencontrar as duas cordas.
3. **[Animador] `death` 20 a 26, cheia:** a coxa também rasga a túnica, até 54 cm² no 25 (26 na leve, no 24). De frente a 52° é até 1, e dura menos de um quarto de segundo. Falta no `animacao.md`.
4. **[Animador] Leve, pose final:** um canto do remendo da capa fica levantado.
5. **Textos atrasados:** `design.json` e `design.md` (`alert` e `death` de 72 quadros; valem 37 e 76); `pedido.md`, linha 16 (tiro a 0,67 s; sai a 0,63); `modelo.md`, linhas 42 (cor e relevo
   "provisórios") e 69 ("Backface culling ligado"; o material é de duas faces); `props.md`, linhas 14 ("pintura provisória") e 89 ("Não conferido").

### Para fechar a rodada 2
Só a `run-loop` e a `death`, nas duas versões: as duas medidas acima, folhas de perto dos quadros citados, `ver_queda.py` e as emendas. Se a correia for mexida, uma passada rápida pelas outras ações.
Nada mais precisa ser refeito.

## Rodada 2 — 2026-12-24

**Veredito:** APROVADO

As duas correções da rodada 1 estão feitas, nas duas versões: a coxa já não fura a túnica e o capuz cai e deita. A correia das costas ficou encostada à capa. Sobra um defeito da leve que me
escapou na rodada 1 (menor 1): não bloqueia, mas é o primeiro que eu corrigiria.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 980 | 1,612 m | 64 | 4 | 2048 | 2 999 KB | nenhum |
| Leve | 4 983 | 1,606 m | 64 | 4 | 512 | 988 KB | nenhum |

`.glb` e `.fbx` iguais nas sete ações, até 0,05 mm; emendas dos ciclos 0,0 mm.

**O corpo não mudou desde o `e2e2b33`.** Comparei os 52 ossos Mixamo quadro a quadro, nas sete ações, `.glb` e `.fbx`, cheia e leve: nenhum saiu do lugar nem girou. Mudaram só os ossos da funda
(`attack` e `death`) e o `sec_capuz` (`death`). Na malha, mudaram a calça sob a túnica, a túnica, a correia e, na leve, o remendo da capa.

### Correções da rodada 1
| Correção | Status | Medida |
|---|---|---|
| 1. `run-loop`: a coxa atravessa a túnica | ✅ resolvida | calça à frente da túnica: até 3 cm² em todos os quadros, nas duas versões (eram 52 e 35). Barra inteira no 11, 14, 15 e 16 |
| 2. `death`: capuz em pé | ✅ resolvida | ponto mais alto do capuz: 247 mm do chão na cheia e 245 na leve (eram 411 e 412). Deita do 31 ao 46 e para |
| Menor 1: correia longe das costas | ✅ | folga mediana de 35 para 15 mm na cheia e de 31 para 23 na leve. Já não se vê ar entre ela e a capa |
| Menor 2: funda em segmentos retos | ✅ | a quina abriu; no `attack` 28 a 35 lê-se como corda. No chão as duas cruzam-se |
| Menor 3: coxa na `death` 20 a 26 | ✅ | até 3 cm² (eram 54) |
| Menor 4: canto do remendo da leve | ✅ | assentado |

### Os pontos do Diretor
1. **Ponta da correia, uns 5 cm fora, na cheia:** passa. É a sobra de uma correia para lá da fivela, e a 52° lê-se assim. De perto e de lado é direita demais: menor 2.
2. **Capuz deitado na leve, 88 mm:** passa. A meta de 80 era um guia. O capuz da leve acaba tão baixo como o da cheia, abaixo do alto das costas, e parece pano caído. A boca fica entreaberta, sem funil.
3. **Túnica no `run-loop` 11 a 13:** passa. A coxa sobe quase na horizontal e o pano junta-se na dobra da anca, que é onde devia. De frente e baixo a túnica parece curta nesses quadros; a 52°, não.

**O que olhei.** Folhas de perto, de 400 px, de frente, a 45° e a 52°: `death` na cheia, a cada 3 quadros, e `run-loop` na leve, a cada 2. Closes da corrida nas duas, da pose final de oito lados nas duas,
do capuz a cair, da funda e da correia por trás em todas as ações; tamanho do jogo e queda com chão. Cabeça a 2 e 6 mm do chão, mãos e cotovelos a 10 ou menos.

### Observações menores (não bloqueiam)
1. **[Animador] Leve, correia cortada pela capa, vista de costas:** no `attack` do 19 ao 27 e no `hit` do 5 ao 9, uma prega da capa passa por cima da correia, que aparece em dois ou três pedaços
   (até 40 cm² no 25 do `attack` e 23 no 7 do `hit`; na corrida, 7). A cheia não tem isto. **Já existia na versão da rodada 1**, com os mesmos números: não vi a leve por trás nessas ações.
   Não bloqueia porque dura até 0,3 s, só na leve e só de costas, e no tamanho do jogo não se percebe. De perto, a 52°, vê-se. → Afastar da capa só o troço do meio da correia da leve, 15 a 20 mm, em
   `acerto_panos.py`; ou mais um corte ali, se o orçamento deixar (sobram 17 triângulos). Conferir por trás o 23 e o 25 do `attack` e o 7 do `hit`.
2. **[Modelador] Cheia, ponta da correia na `death`:** direita como lâmina. Dobrar a ponta para baixo ou encurtá-la.
3. **`death` 34 a 40 e pose final:** a aba da capa sobre a perna esquerda vira para cima, com o canto a uns 20 cm do chão. Rente ao chão parece uma barbatana; a 52° parece dobra do pano.
