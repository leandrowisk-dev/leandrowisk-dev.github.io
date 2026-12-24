# Constança Gil, "a Restolha": revisão

## Rodada 1 — 2026-12-23

**Veredito:** CORREÇÕES NECESSÁRIAS. São quatro itens obrigatórios, pequenos: três na gola e nos textos, um de imagens. Silhueta, saia
apanhada, chapéu, foice, texturas e as sete ações estão aprovados: nenhuma animação precisa ser refeita.

### Como foi conferido
Os arquivos finais foram abertos de novo no Blender: os dois `.glb` e os três `.fbx`, todos os quadros de todas as ações. Fotos próprias
em Cycles, com uma face só, como no jogo: parada de frente, costas, lados e a 52°; `attack` a 52° na cheia; `death` a 52° nas duas
versões, por vários lados; gola de perto com a cabeça virada. Godot, Unity, three.js e o site do Mixamo não foram testados.

### Inspeção do modelo
| | Cheia | Leve | `_mixamo.fbx` |
|---|---|---|---|
| Triângulos (limite) | 17 957 (18 000) | 4 965 (5 000) | 17 957 |
| Malhas; materiais; atlas | 1; 1; 2048 | 1; 1; 512 | 1; 1; 2048 |
| Ossos; influências por vértice | 62; 4 | 62; 4 | 52; 4 |
| Altura com chapéu, em T-pose | 1,657 m | 1,657 m | igual à cheia |
| Ações | 7 | 7 | nenhuma, como documentado |
| Problemas do inspetor | nenhum | nenhum | não se aplica |

`.glb` e `.fbx` têm os mesmos nomes de ação, os mesmos quadros e a mesma malha em movimento (diferença até 0,01 mm). Quadros e tempos batem com
o `animacao.md`. As texturas do `_mixamo.fbx` são as da cheia; a gola, não (correção 1).

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e história | ✅ | ceifeira que defende a casa, sem pose de guerreira nem sexualização; o necromante é o vilão |
| Âncoras do roteiro | ✅ | postura da ceifa, saia presa com lenço e chapéu, três dedais: todas se veem |
| Leitura a 52° | ✅ | disco de palha, dois gomos ruivos, saia clara e arco da foice, nas duas versões |
| Diferente do irmão | ✅ | outra silhueta, outra roupa, outra arma; o ruivo e os talhos ligam os dois |
| Costas e lados | ⚠️ | caimento bom, pregas com peso; na leve há um furo na nuca (correção 2) |
| Ar de plástico | ✅ | lã, linho, palha, cana, couro e ferro se separam |
| Lâmina | ✅ | fio claro por dentro do arco, corpo batido mais escuro; muda com o ângulo e o movimento |
| `attack` | ✅ | um golpe só, amplo, de fora para dentro; começa e acaba no parado (0,01 mm), volta desacelerando |
| `death` | ⚠️ | larga a foice, ajoelha, apoia a mão, senta e deita; leitura muito boa. Ver "Pontos declarados" |
| Ciclos e pés | ✅ | emendas em 0,00 mm; pé no chão escorrega até 0,2 mm por quadro nas velocidades da tabela |
| Gola com a cabeça virada | ❌ | cheia fechada; leve com furo; `_mixamo.fbx` com a gola antiga (correções 1 e 2) |
| Documentos entre si | ❌ | parentesco errado no `modelo.md` (correção 3) |
| Imagens batem com o arquivo | ❌ | quatro antigas (correção 4). `preview`, `silhueta`, `rig_teste` e os nove GIFs servem |
| Licenças | ✅ | Poly Haven CC0 com autor, link e data; o resto, do estúdio |
| Dados pessoais | ✅ | nenhum caminho de máquina, endereço ou nome de modelo de IA em texto, imagem, `.glb` ou `.fbx`. Nomes reais, só os créditos das texturas |

### Pontos declarados pelo Animador
**Não bloqueiam.**
- **Pano 12 a 13 mm no chão, `death` 54:** confirmado (12,0 na cheia, 13,1 na leve). Dura poucos quadros e não se vê a 52°.
- **Saia sobre saia, até 28 mm na leve:** não se nota a 52°. São dois panos, e o contorno não muda.
- **Não declarado:** na `death`, a saia de baixo abre furos escuros vistos de trás e do lado direito, quadros 20 a 26 e 39 a 45, nas duas versões.
  No tamanho do jogo são manchas de poucos pixels, com cara de sombra. Também não bloqueia (observação 1).

### Correções obrigatórias
1. **[Modelador] O `constanca-gil_mixamo.fbx` ficou com a gola antiga, com frestas.** É de antes do `comum/gola.py`, e o exportador do Animador não
   mexe nele. Contra o `.fbx` principal, 187 vértices estão fora do lugar, até 31 mm, todos na gola (altura de 1,32 a 1,40 m).
   → Aplicar `acertar_gola(ob, "constanca-gil", "cheia")` e exportar de novo só esse arquivo, com os 52 ossos e as mesmas texturas.
   Conferir: em repouso, diferença 0 para o `.fbx` principal.
   *Importa: alto para quem usar o Mixamo; nenhum no `.glb`.*
2. **[Modelador] Na leve há um furo triangular de uns 18 × 10 mm nas costas do vestido, à esquerda da queda do lenço.** Aparece em todas as ações
   conferidas, até parada, e de trás a 52°. Em repouso fica perto de (60, 33, 1357) mm. Não existe na leve de antes do acerto da gola: um ponto da
   gola, levado para dentro, puxou o pano das costas.
   → Corrigir a linha da tabela `("constanca-gil", "leve")` e exportar de novo `_leve.glb` e `_leve.fbx`.
   Conferir: parada, `alert` 20 e `walk-loop` 8, de costas e a 30° para cada lado, sem furo e sem fresta nova.
   *Importa: médio. De longe é um pixel, mas é fixo e fica na versão que o jogo mais usa.*
3. **[Modelador] `modelo.md`, primeira linha: "Ceifeira, mulher do Estêvão".** Ela é **irmã** dele, no roteiro, no design e no pedido.
   → "Ceifeira, irmã do Estêvão."
4. **[Materiais] Quatro imagens mostram o que já mudou.** `tpose.png`, `materiais.png` e `../camponeses/dupla.png` têm a gola com frestas;
   `vistas.png` é da fase de modelagem, com cor e relevo provisórios.
   → Refazer as três primeiras a partir dos `.glb` finais, depois da correção 2. Refazer ou apagar `vistas.png`, que nenhum documento cita.
   No `materiais.md`, tirar de "Limites" as frestas de 3 a 8 mm "nas duas versões".

### Observações menores (não bloqueiam)
1. **[Animador] Furos da saia na `death`:** o `animacao.md` diz que "não aparece perna nem buraco". Citar os quadros 20 a 26 e 39 a 45, vistos de trás.
   Se houver nova rodada de animação, abrir um pouco `sec_saia_T2` e `sec_saia_D2` ali.
2. **[Animador] Fim da `death`:** a barra da saia ainda anda 11 mm por quadro no último, e congela em movimento. O texto diz que ela assenta até o 63.
   Cinco quadros a mais, ou frear do 60 em diante, resolvem.
3. **[Designer] `attack` no design:** `design.md` e `design.json` dizem que ela agarra nos quadros 7 a 9 e não citam a foice aberta para trás. No arquivo,
   ela agarra do 10 ao 12. Acerto (14), cancelamento (28) e total (36) batem.
4. **[Designer] Chapéu:** design e tabela do grupo dizem Ø 320; o modelo tem 336, desvio pedido pelo Diretor e registrado no `modelo.md`.
5. **[Materiais] `materiais.md`:** a tabela de tamanhos é de antes das animações. Hoje: 4239 KB (`.glb`), 7416 (`.fbx`), 1102 (`_leve.glb`) e
   4201 (`_leve.fbx`).
6. **[Modelador] Remendo das costas:** a beira direita entra numa prega e o ponto em cruz se deforma; na leve vira um triângulo escuro. Só de perto.
7. **[Modelador] `modelo.md`** ainda chama de provisórios cor, relevo e rugosidade, que já são finais.

### Para fechar a rodada 2
Comparar o `_mixamo.fbx` com o `.fbx`, olhar a nuca da leve nos quadros da correção 2, rodar o inspetor nas duas versões e abrir as imagens novas.

## Rodada 2 — 2026-12-23

**Veredito:** APROVADO

### Inspeção do modelo
Inspetor sem problemas nas duas versões: 17 957 e 4 965 triângulos, 1,657 m, 62 ossos, até 4 influências, 1 malha, 1 material, atlas de 2048 e 512.
`.glb` e `.fbx` iguais em repouso e nas sete ações (até 0,01 mm).

### Correções da rodada 1
| Item | Status | Observação |
|---|---|---|
| 1. Gola do `_mixamo.fbx` | ✅ | Nenhum ponto diferente do `.fbx` em repouso; 52 ossos, mesmas texturas |
| 2. Furo na nuca da leve | ✅ | Fechado parada, no `alert` 20 e no `walk-loop` 9, de costas e dos lados. Ver a menor 3 |
| 3. "Mulher do Estêvão" | ✅ | Agora "irmã do Estêvão" |
| 4. Imagens antigas | ✅ | `tpose.png`, `materiais.png` e `dupla.png` mostram o arquivo final; `vistas.png` apagada; `materiais.md` certo |
| Menor: fim da `death` | ✅ | O último passo caiu de 11 para 1,7 mm; ela para sem tranco |
| Menor: furos da saia na `death` | ⚠️ | Menores, mas não fechados. Ver a menor 1 |
| Menores: tamanhos e "provisórios" | ✅ | Textos conferidos |
| Menores: quadros do agarrão e chapéu | ⚠️ | Falta o texto, abaixo |
| Menor: remendo das costas | ⚠️ | Continua; só de perto. Pode ficar assim |

### Regressão
| Item | Status | Observação |
|---|---|---|
| `idle`, `walk`, `run`, `attack`, `hit`, `alert` | ✅ | Iguais à rodada 1; na leve só mudaram 9 pontos da gola |
| Ciclos e volta ao parado | ✅ | Emenda de 0,00 mm; `attack`, `hit` e `alert` voltam ao parado (até 0,05 mm) |
| Troca de ação depois da `death` | ✅ | O pano não herda a deformação: diferença 0,0 nas duas versões |
| 52°, parado e `attack` | ✅ | Chapéu, foice e volta ao parado leem bem nas duas versões |
| 52°, `death` | ⚠️ | A queda lê bem. Restam os furos da menor 1 |

### Observações menores (não bloqueiam)
1. **[Animador] Furos da saia na `death`: o texto diz "Quadros 20–26: fechados", e não estão.** Vê-se um furo escuro na barra de trás, sobre a perna
   direita, do 19 ao 28 nas duas versões, com uns 4 cm de lado na leve (24). Aparece de trás (160°) e do lado direito dela (290°), a 52°.
   Ele volta menor do 36 ao 43, e no 54 abre outro entre as pernas (visto de 225°).
   → Corrigir ao menos o texto, `animacao.md`, linhas 40 e 41: "Quadros 19–28, 36–45 e 52–55: abrem furos escuros pequenos na barra e na lateral, nas
   duas versões." No jogo, desligar o descarte de faces do material (na Godot, *Cull Mode: Disabled*) resolve sem refazer nada.
2. **[Designer] Agarrão do `attack`:** o arquivo está bom; o design ficou para trás. Só texto:
   - `design.md`, linha 122: "a foice abre para fora e para trás (1–7) enquanto a esquerda avança; a esquerda **agarra** (10–12); a foice
     entra e **puxa para si, rente** (13–17, acerto no 14), a 60 ou mais da mão esquerda; segura e **repara**, cabeça de lado (18–23); solta e
     recua meio passo (24–36)".
   - `design.json`, linha 211, campo `corpo`: os mesmos quadros.
3. **[Modelador] Nuca:** de costas e de perto ainda se vê um triângulo escuro pequeno entre o pescoço e a gola, ao lado do lenço, nas duas versões. Some
   a 52° na distância do jogo. Pode ficar assim.
4. **[Designer] Chapéu, opcional:** o design diz Ø 320 e o modelo tem 336, desvio já registrado no `modelo.md`. Se quiser igualar: `design.md`, linhas
   20, 47 e 145; `design.json`, linhas 139 e 174; `../camponeses/design.md`, linhas 34 e 63.
5. **[Props] `props.md`, linha 58:** "Não conferido: dedos fechados no cabo da foice" → conferido no modelo final.

## Rodada 3 — 2026-12-24: `attack` de combate e `work-loop`

**Veredito:** CORREÇÕES NECESSÁRIAS. O golpe lê bem; o punho da foice, não.

> **Aviso sobre os números de quadro desta rodada** (acrescentado em 24/12). Os quadros citados para **braços, punhos e mãos** saíram deslocados, por erro das
> minhas ferramentas. O defeito e a correção continuam valendo; o quadro, não. Os tirados das folhas de perto estão um a menos (o 12 é o 13). Os da régua
> foram lidos a 24 quadros por segundo em vez de 30: o real é (número − 1) × 1,25 + 1 (o 9 é o 11). Para achar o lugar certo, vale a tabela
> de braços do `animacao.md`. O quadro do acerto, 12, está certo.

### O que mudou nos arquivos
Comparado com a versão aprovada, antes do commit `10917e2`, nos `.glb` da cheia e da leve: malha, UV, pesos, imagens, material e esqueleto **idênticos**; as outras
seis ações, diferença 0,0; o `attack` antigo é o `work-loop`, diferença 0,0. `.fbx` igual ao `.glb` nas oito ações, até 0,01 mm. Inspetor sem problemas
nas duas versões. O `attack` novo começa e acaba no parado (0,02 mm), e a arma não atravessa corpo nem roupa em nenhum quadro.

### Checklist
| Item | Status | Observação |
|---|---|---|
| `attack` como golpe | ✅ | Foice atrás do ombro, passo, corte em diagonal, mão esquerda na frente do rosto, volta à guarda. A lâmina de fio no 13 foi aceita pelo Diretor |
| `attack`, punho direito | ❌ | Correção 2 |
| Outras ações, braços | ✅ | Parecem de gente. O `bracos.py` acusa o ombro direito no `run-loop` (102°, limite 90), mas a pose é natural |

Folhas de perto, do quadril para cima, 400 px, de frente e a 45°, na cheia (a leve tem os mesmos ossos): `attack`, `hit` e `run-loop` a cada 3
quadros; `work-loop` a cada 3; `death` (até o 24) a cada 5; `walk-loop` a cada 9; `idle-loop`, um. As juntas foram medidas em **todos** os quadros com `comum/bracos.py`. O `alert`
não foi julgado: vai ser refeito.

### Correções obrigatórias
1. **[Animador] O antebraço esquerdo gira para o lado contrário da mão** (código comum, vale para todos os camponeses). Em
   `camponeses/comum/animacao.py`, linha 545, `por_braco` usa `-s * self.PRONA * r["torce"]`. No braço direito (`s = -1`) o sinal sai certo; no
   esquerdo sai trocado: em vez de o antebraço assumir metade da torção, o punho fica com uma vez e meia. Medido aqui: 338 de
   338 quadros trocados na esquerda, 0 de 123 na direita.
   → Usar `self.PRONA * r["torce"]` nos dois lados e resolver de novo as ações. A mão e a arma não saem do lugar: só a pele do antebraço muda.
   Conferir: em todos os quadros com o antebraço girado, `ForeArm` e `Hand` giram para o mesmo lado, nos dois braços.
2. **[Animador] No `attack`, do 7 ao 13, o punho direito dobra ao contrário.** No 10, a mão dobra 126° para trás e aponta para a cabeça dela, com a foice saindo para
   o outro lado; no 12, o quadro do acerto, ainda são 107°. Vê-se de frente.
   → Levar a foice com o cotovelo e o antebraço, com a mão na linha do antebraço. Conferir com `bracos.py`: até 75° para o dorso e 45° de lado, do 7 ao 13,
   sem mudar a altura nem o quadro do acerto.
