# Martim Peres, "o Vara": revisão

## Rodada 1 — 2026-12-24

**Veredito:** CORREÇÕES NECESSÁRIAS

Falta uma coisa só: as pontas da fita da Aldonça. Corpo, roupa, forcado, texturas, braços, `attack`, `alert`, `hit` e a queda da `death`
estão aprovados. O conserto da fita mexe só no osso `sec_fita`; as outras juntas podem ficar como estão.

### Inspeção do modelo
| | Triângulos | Altura com chapéu | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 973 | 1,875 m | 59 | 4 | 2048 | 3 991 KB | nenhum |
| Leve | 4 983 | 1,876 m | 59 | 4 | 512 | 1 113 KB | nenhum |

Uma malha e um material de duas faces. `.glb` e `.fbx` iguais em repouso e nas oito ações (diferença 0,0 mm). `_mixamo.fbx`: sem ações, como está escrito.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | lavrador comum que defende a porta; nada de vilão nem de soldado |
| Âncoras no corpo | ✅ | comprido, ombros caídos, joelho dobrado; chapéu largo com mordida; túnica que sobra; fita no pulso esquerdo |
| Silhueta e leitura a 52° | ✅ | disco de palha e vara de três dentes, inconfundível |
| Costas e perfil | ✅ | papo sobre o cinto, pregas e barra limpos |
| Materiais | ✅ | lã, linho, palha, madeira e couro se distinguem; nada de plástico |
| Ombro, cotovelo, punho e dedos | ✅ | parecem de gente em todas as sete ações principais; ver abaixo |
| `attack` | ✅ | estocada ao peito de um alvo de pé: recua, investe, arranca e volta à guarda. Combate, não trabalho |
| `alert` | ✅ | susto no 4 e 5, forcado no inimigo do 13 ao 22, olhar sempre à frente; muda bem de cima. Cumpre a regra do pedido |
| `hit` | ✅ | verga para trás e apara |
| `death` | ✅ | corpo, chapéu e forcado caem com peso e param; a fita, não (correção 1) |
| `walk-loop`, `run-loop` | ✅ | sem emenda; calça através da túnica até 4 cm² num quadro da corrida (17) |
| Forcado contra corpo e roupa | ✅ | nenhum encontro nas sete ações, nas duas versões; só na fita, no `alert` |
| Emendas com o parado | ✅ | 0,0 mm |
| **Pontas da fita** | ❌ | sobem sozinhas, entram no braço e não param nem com ele morto |
| Regerar | ✅ | sequência completa |
| `work-loop` | ⚠️ | fora desta rodada: cabo na barra da túnica do 33 ao 35, já escrito |

**O que olhei.** Folhas de perto, do quadril para cima, a 400 px, de frente, a 45° e a 52°, a cada 3 quadros: `attack`, `alert`, `hit` e `death` na
cheia; `idle-loop`, `walk-loop` e `run-loop` na leve; quadros piores do `attack`, `alert`, `hit` e `death` na leve. Mais 28 fotos das mãos a 600 px.
A régua `bracos.py`, lida nos `.glb` entregues, dá os mesmos avisos do `animacao.md`, e nenhum é pose impossível: o tranco do golpe e o giro
ao largar o cabo leem-se como movimento, e o braço do 54 ao 58 da `death` é o corpo a rolar por cima dele.

**A mão da frente.** Por baixo do cabo, com os quatro dedos em volta: é pegada de lança e está certa. No parado e na marcha o polegar fecha
por cima. Quando os dedos abrem (`idle-loop` 15–27 e 91–105), a mão está a correr no cabo, e lê-se assim.

### Correções obrigatórias
1. **[Animador] As pontas da fita desafiam o peso.** Deviam pender; em vez disso saltam sem parar e ficam em pé como antenas.

   | Ação | Quadros com as pontas acima do horizonte | Quadros em que entram no braço ou na mão, cheia / leve |
   |---|---:|---:|
   | `idle-loop` | 31 de 113 (até 59°) | 37 / 28 |
   | `walk-loop` | 12 de 37 (até 54°) | 24 / 12 |
   | `run-loop` | 9 de 25 | 15 / 12 |
   | `attack` | 25 de 44 | 29 / 24 |
   | `alert` | 13 de 37 | 18 / 16 |
   | `hit` | 9 de 16 (até 84°) | 8 / 3 |
   | `death` | 30 de 80 | 45 / 31 |

   Vê-se bem no `idle-loop` 43, 61 e 79, no `walk-loop` 7 e no `hit` 7; no `idle-loop` 28 elas somem dentro do braço. Na `death` é pior: do 71 ao 80 o corpo está parado
   (até 1 mm por quadro) e a fita anda 31 a 60 mm por quadro, de pé no 70 e no 73, e congela no meio do salto no 80. No `alert`, o cabo corta a fita no 15, 21, 24 e 25.
   Causa provável: com o antebraço corrigido, o nó, que nasceu por baixo do pulso, ficou 15 a 21 mm **acima** do eixo do braço. O pêndulo tenta
   cair através do braço, a cápsula empurra-o de volta, e ele quica.
   → As pontas repousam sobre o pulso e escorrem por um dos lados dele, com balanço curto, ou o osso passa a pender da face de baixo do pulso. O que pende não pode
   ganhar energia sozinho.
   Conferir: no `idle-loop` e no `walk-loop`, nenhum quadro acima do horizonte; nas outras, só nos 3 a 5 quadros logo depois de um movimento brusco; fora do braço e do cabo em todas;
   na `death`, parada do 71 em diante. Acrescentar a fita à tabela de medidas do `animacao.md`.

### Observações menores (não bloqueiam)
- **Polegar da frente:** o `animacao.md` diz "polegar fechado por cima". No `attack` (6 a 26), no `alert` (7 a 30) e no `hit` (4 a 7) ele vai esticado ao lado do cabo, a 5 a 7 mm. Numa mão
  que guia, é natural; se for fácil, feche-o do 13 ao 22 do `alert`, quando a mão está parada. Ou acerte o texto.
- **Dedos que abrem para correr no cabo** (até 20 mm no `idle-loop`, 18 no `attack`): certo, mas a tabela só dá a distância da palma. Vale uma linha.
- **`death` 33 a 48:** lasca de calça na dobra do quadril direito, até 8 cm² na cheia e 7 na leve. É o que o texto descreve; quase não se vê.
- **`work-loop`** (para o fim): o cabo na barra do 33 ao 35, punhos de lado (52° no 14, 49° no 13).
- Textos atrasados: `design.json` e `design.md` ainda trazem o `attack` do feno (54 quadros, acerto no 14, dentes a 300 mm do chão) e as sete ações; bastam uma nota que mande ao
  `animacao.md`. `modelo.md`: "Backface culling ligado" (o material é de duas faces), "cor e relevo provisórios" e "nó por baixo". `props.md`: "Não conferido", na
  última linha. `materiais.md`: tamanhos sem as ações.
- `vistas.png` é de antes das texturas e nenhum texto a cita: pode sair do repositório. `tpose.png` corta o topo do chapéu.

### Para fechar a rodada 2
Basta a correção 1. Vou medir a direção das pontas, o encontro com o braço e com o cabo nas oito ações, e ver de perto `idle-loop`, `walk-loop`, `hit` e o fim da `death`. As outras
juntas só são vistas de novo se os números delas mudarem.

## Rodada 2 — 2026-12-24

**Veredito:** APROVADO

A fita agora pende e para. Comparei os quatro arquivos com os da rodada 1, vértice a vértice e osso a osso: só mudaram `sec_fita`, em todas as ações, e o polegar esquerdo, no `attack`, `alert`
e `hit`. Tudo o mais é o que já estava aprovado.

### Inspeção do modelo
Sem problemas nas duas versões: 17 973 / 4 983 triângulos, 1,875 m, 59 ossos, 4 influências; `.glb` 3 996 / 1 118 KB. `.glb` e `.fbx` iguais em todas as ações (0,00 mm); emendas e volta ao
parado em 0,00 mm. A régua `bracos.py` dá os mesmos avisos da rodada 1.

### Correção da rodada 1
| Ação | Pontas acima do horizonte, antes → agora | Dentro do braço ou da mão, antes → agora (cheia) |
|---|---:|---:|
| `idle-loop` | 31 → 0 | 37 → 0 |
| `walk-loop` | 12 → 0 | 24 → 0 |
| `run-loop` | 9 → 0 | 15 → 0 |
| `attack` | 25 → 0 | 29 → 0 |
| `alert` | 13 → 0 | 18 → 0 |
| `hit` | 9 → 0 | 8 → 0 |
| `death` | 30 → 5, até 4°, com o braço a rolar | 45 → 0 |

Na leve, igual. No fim da `death` anda até 0,5 mm por quadro (eram 31 a 60). O cabo já não corta a fita. De perto, as pontas saem do nó, dão a volta ao pulso e caem, como fita. ✅

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pontas da fita | ✅ | acima; 24 closes a 600 px, nas duas versões |
| Polegar esquerdo | ✅ | fechado sobre o cabo no `attack` 13, `alert` 8–18 e `hit` 5–7; parece mão que segura |
| Fita roçando a túnica, `death` 8–10 (na leve, também 19–23) | ✅ | **não se nota.** A 52° a mão está debaixo da aba do chapéu; de frente e de perto, as pontas pousam no pano da barriga |
| O resto | ✅ | sem mudança desde a rodada 1 |

### Observações menores (não bloqueiam)
- **`death`, pose final:** a cabeça fica a uns 16 cm do chão, sem apoio. Só rente ao chão se vê. É comum a vários camponeses: convém acertar no código comum, uma vez.
- `work-loop` (sem prioridade): cabo na fita do 23 ao 28 e na barra da túnica do 33 ao 35, já escritos.
- `pedido.md`, linha 8, ainda diz "sete ações".

## Rodada 3 — 2026-12-24

**Veredito:** APROVADO

Só a `death` mudou. Ele tomba para a esquerda e termina meio de bruços, com um joelho dobrado, o braço esquerdo estendido e a mão direita ao lado do rosto. É a pose final mais natural das quatro.

### Inspeção do modelo
Sem problemas; mesmos triângulos, altura e ossos. Comparei com o commit `652f3e4`, vértice a vértice, `.glb` e `.fbx`, cheia e leve: malha, UV, pesos, texturas e as outras sete ações são idênticos (0,0000 mm).
`.glb` e `.fbx` iguais entre si na `death`. `pouso.py`: cabeça a 6 mm do chão (5 na leve; eram 160), mãos −1 e 13, cotovelos 9 e −3, bacia 8. No fim, menos de 1 mm por quadro.

### Checklist da `death`
| Item | Status | Observação |
|---|---|---|
| Apoio no chão | ✅ | `ver_queda.py`: nada paira |
| Largar o cabo, 1 a 6 | ✅ | **não se nota como tranco.** Vi os seis quadros de frente, a 52° e de perto da mão: os dedos abrem, a mão recua com a palma para cima e vai à barriga. Os 77° são num quadro só (3), quando os dedos se soltam. Lê-se como reflexo da pancada, e a 52° a aba do chapéu distrai |
| Ombro direito −95° (60 a 80) | ✅ | parece de gente: braço à altura do ombro, cotovelo dobrado, palma no chão |
| Punho esquerdo −49° (5) e direito −51° (26) | ✅ | de passagem, com a mão a abrir |
| Tombo, 50 a 66 | ✅ | o braço corre no chão e o corpo rola por cima; ombro e cotovelo sem dobra impossível |
| Túnica | ✅ | calça à frente dela até 14 cm² a 52° (55), 4 no fim |
| Chapéu, forcado e fita | ✅ | caem, batem e param |

**O que olhei.** Folhas de perto, de frente, a 45° e a 52°, a cada 3 quadros; os quadros 1 a 6, um a um; pose final de oito lados; a leve na pose final; 16 fotos no tamanho do jogo.

### Correções obrigatórias
Nenhuma.

### Observações menores (não bloqueiam)
1. **[Animador] Se reabrir, 2 a 4:** espalhar o giro da mão esquerda por mais um ou dois quadros tira o aviso da régua.
2. **[Animador] Leve, pose final:** costura visível entre o ombro e as costas da túnica, só de perto.
3. `work-loop` (sem prioridade): cabo na fita do 23 ao 28 e na barra da túnica do 33 ao 35, já escritos.
