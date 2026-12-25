# Domingos Vasques, "o Cravo": revisão

## Rodada 1 — 2026-12-23

**Veredito:** CORREÇÕES NECESSÁRIAS

O avental foi bem corrigido: em `walk-loop`, `run-loop`, `attack` e `death`, o avesso não fura mais a frente em manchas. O que impede a aprovação
são três coisas menores: a perna atravessa o couro no parado, a camisa fura a correia na leve, e a ordem de regeração não está escrita.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 987 | 1,686 m | 60 | 4 | 2048 | 3 964 KB | nenhum |
| Leve | 4 989 | 1,687 m | 60 | 4 | 512 | 1 005 KB | nenhum |

Uma malha e um material de duas faces. `.glb` e `.fbx` iguais em repouso e nas sete ações, até 0,01 mm. `_mixamo.fbx`: 52 ossos, sem ações.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | Ferrador de 50 anos, barrigudo, com medo e culpa; ferramenta de trabalho, não arma de guerra |
| Roteiro → design | ✅ | As três âncoras resolvidas: barril, avental com touca, ferradura no peito |
| `design.md` ↔ `design.json` | ✅ | Paleta, peças, altura e ações iguais |
| Design → prompts | ✅ | Mesmas cores, peças e idade |
| Design → modelo | ✅ | Todas as peças obrigatórias existem e aparecem. Costas limpas: Y de couro, camisa com pregas |
| Leitura a 52° | ✅ | Touca escura, correias, frente de couro e duas ferramentas; não se confunde com o Estêvão |
| Props e pegas | ✅ | As mãos fecham no martelo e na tenaz; a tenaz abre pelo rebite |
| Materiais | ✅ | Couro, linho, lã e ferro respondem diferente à luz; nada parece plástico |
| Gola com a cabeça virada | ✅ | `alert` 40 e giro de 40° para o outro lado: sem fresta e sem pele sobre o linho |
| Camisa × correia, na leve | ❌ | Correção 2 |
| Avental em `walk-loop`, `run-loop` e `attack` | ✅ | De frente e a 52°, nas duas versões. Lascas de até uns 9 cm², por poucos quadros |
| Avental em `death` | ✅ | O couro cobre as coxas e assenta. Restam encontros curtos na queda, já aceitos pelo Diretor |
| Avental em `idle-loop` | ❌ | Correção 1 |
| `attack`, `hit`, `alert`, `death` | ✅ | O golpe abre no 7, morde no 12 e bate no 21 e no 27. A morte tem peso e para no fim |
| Ciclos, emendas e troca de ação | ✅ | Emenda dos ciclos em 0,00 mm; volta ao parado até 0,04 mm; depois da `death`, o couro não herda deformação |
| Ordem de regeração | ❌ | Correção 3 |

### Correções obrigatórias
1. **[Animador] No `idle-loop`, a perna esquerda atravessa o avental.** Abre uma mancha cinza de calça de uns 6 × 13 cm, ao lado do joelho
   esquerdo dele, mais ou menos do quadro 37 ao 67 dos 97. É um segundo a cada volta, na ação que mais aparece.

   | Pior quadro (49), cm² de calça à vista | De frente | A 50° para a esquerda dele | A 52° de altura |
   |---|---:|---:|---:|
   | Cheia | 39 | 60 | 37 |
   | Leve | 13 | 22 | 13 |

   O `animacao.md`, linha 57, diz que isso vem da pose parada, mas no quadro 1 a mancha é de 0 a 1 cm². Ela vem da troca de peso.
   → Levar a aba esquerda (`sec_avental_E1` e `E2`) para a frente junto com a coxa nesses quadros, e corrigir a linha 57.
   Conferir: `idle-loop` 43, 49 e 55, de 0° a 50°, sem calça na frente do couro, nas duas versões; as outras seis ações iguais.
2. **[Modelador] Na leve, a camisa fura a correia do ombro direito.** Uma ponta clara de linho, de uns 5 × 2 cm, sai no meio do couro, junto ao
   pescoço. Aparece parado, andando e no `alert`, de frente, de costas e a 52° (7 a 9 cm²), na versão que o jogo mais usa.
   → Baixar os vértices da camisa sob a correia, ou subir a correia ali, só movendo vértices. Aplicar no `_leve.glb` e no `_leve.fbx`.
   Conferir: `idle-loop` 1 e `walk-loop` 23 a 52°, e `alert` 40 a 60° para cada lado, sem linho sobre o couro.
3. **[Animador] A ordem de regeração não está clara, e uma etapa não tem comando.** Cada `.md` explica só a sua parte. Quem refizer hoje erra em
   três pontos:
   - `modelo.py` regrava os cinco arquivos sem textura e sem ações. O aviso existe, mas não diz o que rodar depois.
   - Se a malha do avental mudar, `animacao.py base` para e pede tabela nova. Só que nenhum comando chama `casca.recuar`, e não está escrito que é
     preciso apagar o `acerto_casca.json` antes, porque o próprio `base` para com a tabela velha.
   - O que são `TRAB`, `MAPAS` e `DESTINO` não aparece em nenhum `.md`.

   → Criar o comando que gera a tabela (por exemplo, `animacao.py casca TRAB`) e pôr esta sequência em "Regerar", no `animacao.md`, com um
   link no `modelo.md` e outro no `materiais.md`:
   1. `modelo.py`: malha e pesos.
   2. `materiais.py base`, `pintar` e `aplicar`, na cheia e na leve: texturas, inclusive no `_mixamo.fbx`.
   3. Só se a malha mudou: apagar `acerto_casca.json`; `animacao.py base TRAB`; `resolver TRAB`; `casca TRAB`.
   4. `animacao.py base TRAB` (aplica a tabela), `resolver`, `medir` e `exportar TRAB MAPAS DESTINO`.
   5. `gifs`, `imagens` e o inspetor nas duas versões.

   E os atalhos: se só mudou a textura, `pintar` e `aplicar` bastam; se só mudou uma ação, começar no 4. Montei a sequência lendo o código;
   não a executei. Conferir: rodar uma vez numa pasta de trabalho nova.

### Observações menores (não bloqueiam)
1. **[Modelador] `_mixamo.fbx`:** no andar e no correr, a coxa atravessa o avental dos dois lados, porque lá o couro fica preso ao quadril. A saia da
   Constança faz o mesmo, então é limite do formato. O `animacao.md`, linha 107, só fala em "sem balanço": dizer que a coxa aparece. Ligar as abas às
   coxas nesse arquivo melhoraria. O avesso dele também é o antigo (850 vértices, até 32 mm); nos seis quadros que testei, não aparece.
2. **[Modelador] `modelo.md`:** linha 72, "Backface culling ligado" → "material de duas faces" (o `.glb` já sai assim; no `.fbx`, ligar na engine).
   Linha 41, "provisórios" → são finais. Linhas 63, 88 e 89: a mão que escorrega na tenaz já foi decidida (8°, mão fixa). Linha 18: 4 989.
3. **[Materiais] `materiais.md`, linhas 47 a 56:** tamanhos de antes das ações. Hoje, em KB: 3 964 (`.glb`), 7 036 (`.fbx`), 3 467 (`_mixamo.fbx`),
   1 005 (`_leve.glb`) e 4 124 (`_leve.fbx`).
4. **[Designer] Decisões que não voltaram ao design:** a tenaz abre 8°, e não 16° e 14° (`design.md`, linhas 112 a 115, 180 e 182; `design.json`, linhas
   186, 222, 244 e 251). O chamuscado é na barra, e não do colo ao joelho (`design.md`, linha 70). A pega da tenaz é escura (`design.md`, linha 104).
   "Decisão pendente" (linha 219) já foi aprovada.
5. **[Props] `props.md`, linha 74:** "Não conferido: dedos nas hastes" → conferido, até 8°.
6. **[Materiais] `vistas.png`** é de antes das texturas, e nenhum documento a cita. Apagar, como na primeira dupla.
7. **[Modelador] `silhueta.png`:** no ângulo escolhido, o corpo esconde as duas ferramentas, que são o elemento marcante. De lado elas aparecem bem.
8. **[Animador] `death`:** o assento desliza 21 mm (limite 10), e na leve aparece uma mancha de avesso na coxa direita, de uns 5 cm, no 57 e no 60, vista do
   lado direito dele. Pode ficar assim.

### Para fechar a rodada 2
Repetir os quadros das correções 1 e 2, o inspetor nas duas versões, a comparação `.glb` × `.fbx` e a leitura do "Regerar".

## Rodada 2 — 2026-12-23

**Veredito:** APROVADO

### Inspeção do modelo
Inspetor sem problemas nas duas versões: 17 987 e 4 989 triângulos, 60 ossos, até 4 influências. `.glb` e `.fbx` iguais em repouso e nas sete ações,
até 0,01 mm. Texturas idênticas às da rodada 1.

### Correções da rodada 1
| Item | Status | Observação |
|---|---|---|
| 1. Perna através do avental no `idle-loop` | ✅ | De 60 para 0 cm² na cheia e de 22 para 0 na leve, no quadro 49. O que resta no ciclo é uma lasca de até 3 cm² perto do 93, só na cheia |
| 2. Camisa na correia, na leve | ✅ | Some parado, andando e no `alert`, de frente, de costas e a 52°. Só dois vértices desceram, até 14 mm. Em `run-loop` e `attack` passam lascas de até 4 cm² |
| 3. Ordem de regeração | ✅ | Sequência inteira no "Regerar", com `TRAB`, `MAPAS`, `DESTINO`, atalhos e o comando `casca`; `modelo.md` e `materiais.md` apontam para ela. Bate com o código. Quem a executou foi o Animador, numa cópia; eu não repeti |
| Menores 1 a 6 | ✅ | Textos acertados e `vistas.png` apagada |
| Menores 7 e 8 | ⚠️ | `silhueta.png` e os detalhes da `death` ficam como estão |

### Regressão
| Item | Status | Observação |
|---|---|---|
| `walk-loop`, `run-loop`, `attack`, `hit`, `alert`, `death` | ✅ | Idênticas à rodada 1 (0,0 mm), fora os dois vértices da camisa na leve |
| `idle-loop` | ✅ | Só o avental mudou, até 18 mm. Emenda do ciclo em 0,00 mm; `attack`, `hit` e `alert` ainda voltam ao parado |
| Malha, UV e pesos | ✅ | Iguais |
| Troca de ação depois da `death` | ✅ | Diferença 0,0 nos quatro arquivos |

### Observação menor (não bloqueia)
- **[Animador] `animacao.md`, "Regerar", passo 5:** o inspetor só confere a cheia. Acrescentar a linha
  `python3 estudio/inspecionar_glb.py personagens/domingos-vasques leve`.

## Rodada 3 — 2026-12-24: `attack` de combate e `work-loop`

**Veredito:** CORREÇÕES NECESSÁRIAS, pelos dois itens que o Diretor já devolveu e pela correção 1.

> **Aviso sobre os números de quadro desta rodada** (acrescentado em 24/12). Os quadros citados para **braços, punhos e mãos** saíram deslocados, por erro das
> minhas ferramentas. O defeito e a correção continuam valendo; o quadro, não. Os tirados das folhas de perto estão um a menos (o 12 é o 13). Os da régua
> foram lidos a 24 quadros por segundo em vez de 30: o real é (número − 1) × 1,25 + 1 (o 9 é o 11). Para achar o lugar certo, vale a tabela
> de braços do `animacao.md`. Os quadros de pano (menor 1) estão certos: vieram de outra ferramenta.

### O que mudou nos arquivos
Comparado com a versão aprovada, antes do commit `10917e2`, nos `.glb` da cheia e da leve: malha, UV, pesos, imagens, material e esqueleto **idênticos**; as outras
seis ações, diferença 0,0; o `attack` antigo é o `work-loop`, diferença 0,0. `.fbx` igual ao `.glb` nas oito ações, até 0,01 mm. Inspetor sem problemas
nas duas versões. O `attack` novo começa e acaba no parado (0,02 mm), e a arma não atravessa corpo nem roupa em nenhum quadro.

### Checklist
| Item | Status | Observação |
|---|---|---|
| `attack` como golpe | ✅ | A tenaz abre a guarda, o martelo vem de lado na altura do rosto, com passo e volta à guarda. Lê a 52° e de frente |
| `attack`, coxa no couro (9) e punho direito | ❌ | Já com o Animador. O punho sai do limite do 8 ao 17, não só no 17: 81° de lado no 11 e 84° de dobra em volta do 15 |
| Outras ações, braços | ✅ | Parecem de gente |
| Camisa sob o couro, na leve | ⚠️ | Menor 1 |

Folhas de perto, do quadril para cima, 400 px, de frente e a 45°, na cheia (a leve tem os mesmos ossos): `attack`, `hit` e `run-loop` a cada 3
quadros; `work-loop` a cada 3; `death` (até o 28) a cada 4; `walk-loop` a cada 9; `idle-loop`, um. As juntas foram medidas em **todos** os quadros com `comum/bracos.py`. O `alert`
não foi julgado: vai ser refeito.

### Correções obrigatórias
1. **[Animador] O antebraço esquerdo gira para o lado contrário da mão** (código comum, vale para todos os camponeses). Em
   `camponeses/comum/animacao.py`, linha 545, `por_braco` usa `-s * self.PRONA * r["torce"]`. No braço direito (`s = -1`) o sinal sai certo; no
   esquerdo sai trocado: em vez de o antebraço assumir metade da torção, o punho fica com uma vez e meia. Medido aqui: 388 de
   388 quadros trocados na esquerda, 0 de 125 na direita.
   → Usar `self.PRONA * r["torce"]` nos dois lados e resolver de novo as ações. A mão e a arma não saem do lugar: só a pele do antebraço muda.
   Conferir: em todos os quadros com o antebraço girado, `ForeArm` e `Hand` giram para o mesmo lado, nos dois braços.

### Observações menores (não bloqueiam)
1. **[Animador] Leve, `attack`, 5 a 22:** a camisa fura o peito do avental. Do 6 ao 10 é uma lasca clara acima da correia, até 10 cm²; do 12 ao 20, até 21 cm², na
   beirada junto da alça, onde parece dobra da camisa. Na cheia não se vê. O `animacao.md`, linha 54, diz que na leve a camisa ficou em 0: não vale para o `attack`.
   Como a ação vai ser resolvida de novo, vale baixar esses vértices.
2. **[Animador] `death`, 12 a 26:** o punho do martelo cai de lado até 63° (limite 45). Parece mão que afrouxa; pode ficar.

## Rodada 4 — 2026-12-24: as oito ações refeitas

**Veredito:** APROVADO

Os itens em aberto da rodada 3 estão resolvidos, e a cabeça pousa no chão. Nada do que sobra se nota na câmera do jogo.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 987 | 1,686 m | 60 | 4 | 2048 | 4 011 KB | nenhum |
| Leve | 4 989 | 1,687 m | 60 | 4 | 512 | 1 051 KB | nenhum |

Triângulos e UV iguais aos da rodada 3; só mudaram vértices de camisa e correias, até 18 mm. `.glb` e `.fbx` iguais nas oito ações, até 0,01 mm. Ciclos com emenda
de até 0,04 mm; `attack`, `hit` e `alert` voltam ao parado (0,01 mm).

### Itens que ficaram em aberto na rodada 3
| Item | Status | Observação |
|---|---|---|
| Correção 1: antebraço esquerdo gira ao contrário da mão | ✅ | gira para o mesmo lado em todos os quadros em pé. Resta um resíduo de 6° no fim da `death` (63 a 75), que não se vê |
| Do Diretor: coxa sobre o couro no `attack` 9 | ✅ | até 5 cm² na cheia, visto de baixo; 1 a 52°; zero na leve |
| Do Diretor: punho direito no `attack` | ✅ | de 84° para 48° de lado, só no 14; ver ponto 5 |
| `alert`, que ia ser refeito | ✅ | susto no 5, pose forte no 13, segura até o 23, 1,17 s. Olha para a frente, ergue o martelo ao inimigo, muda bem de cima |
| Menor 1: camisa pelo couro na leve | ✅ | zero em todas as ações |
| Menor 2: punho do martelo na `death` | ✅ | de 63° para 55°; ver ponto 2 |

### Queda
| Item | Status | Observação |
|---|---|---|
| Cabeça | ✅ | nuca a 8 mm do chão na cheia e 5 na leve. Com chão e sombra, a 8°, 25° e 52°, está deitado de verdade |
| Braços | ✅ | cotovelos a 1 e 8 mm, mão direita a 2; a esquerda pousa no peito, junto da ferradura |
| Ferramentas | ✅ | caem e param; não atravessam corpo nem roupa em nenhuma ação |

### Os cinco pontos do Diretor
1. **`death` 54–57, avesso do avental:** é só de trás da cabeça, até 127 cm² no 57 na cheia e 120 no 54 na leve; de frente, a 52°, até 1. É couro sobre couro, da mesma cor, e
   parece a dobra da cintura. A barra da camisa cruza a calça de lado, como pano torto. Não bloqueia.
2. **`death` 25–33 e 41–47, punho a 55°:** natural. No primeiro trecho o martelo pesa e a mão cede; no segundo, a mão está pousada no cabo com a cabeça do martelo no chão.
3. **`death` 27, coxa no couro:** a medida de 81 mm é por dentro. À vista não passam de 14 cm² do 24 ao 30 na cheia (20 na leve), só de lado ou de trás; de frente, a 52°, zero. Vi o 27 de quatro lados: o couro cobre a coxa.
4. **Correia das costas:** encosta. Fica a 4 mm do pano no ombro direito em todos os quadros medidos (8 na leve). O que parece folga é o verso escuro da
   correia, visto de topo quando o tronco vira. Atenção: num render que esconda o verso das faces, abre-se ali uma fresta falsa. O `.glb` é de duas faces.
5. **`attack` 13–18, braço direito:** parece de gente. O ombro vai à frente, o cotovelo fica abaixo dele e o punho dobra como quem freia um martelo pesado.

**O que olhei.** Folhas de perto, a 400 px, de frente, a 45° e a 52°, a cada 3 quadros: `attack`, `alert`, `hit` e `death` na cheia; `walk-loop` e `run-loop` na leve; `idle-loop` na leve,
a cada 6. Mais closes de ombros, punhos e queda nas duas versões, costas e 18 quadros no tamanho do jogo. A régua `bracos.py`, lida nos `.glb`, dá os avisos do `animacao.md`.
O `work-loop` foi só medido, não olhado de perto.

### Correções obrigatórias
Nenhuma.

### Observações menores (não bloqueiam)
1. **[Animador] `attack` 2, cheia:** por um quadro, 14 cm² de calça passam pelo couro a 52° (21 vistos de baixo). No tamanho do jogo não se nota. Falta no `animacao.md`.
2. **[Modelador] Leve, pontas das correias no peito:** ficam a uns 2 cm do avental e fazem sombra por baixo. Só de perto. Já era assim nas rodadas anteriores, e eu não tinha apontado.
3. **[Animador] Leve, ombro direito, `attack` 15:** um ponto de pele de uns 5 mm fura a correia. No `run-loop` 6, uma lasca de camisa fura o couro junto ao quadril.
4. **[Animador] `death` 31 a 46, visto a 45° pela esquerda e rente ao chão:** a barra da camisa aparece recortada em dentes contra a calça, no quadril. A 52° o avental tapa.
5. **[Animador] `death` 22 a 31:** os dois pés saem do chão até 4 cm enquanto ele cai sentado. Lê-se como queda livre.
6. **[Animador] `work-loop` (prioridade baixa):** ombro direito a 106° do 13 ao 17, punho a 56° no 20 e salto do braço no 20 e 21, já escritos.
7. **Textos atrasados:** `ficha.md`, linha 33, descreve como ataque o gesto da forja; `design.json`, linhas 244 e 247, e `design.md`, linhas 172 e 175, trazem o `attack` de 54 quadros e o
   `alert` de 64, que olha para a esquerda.

## `attack_2`, a tenaz agarra e o martelo bate — 2026-12-25

**Veredito:** APROVADO

| Item | Status | Observação |
|---|---|---|
| Lê como luta, a 45° e a 52° | ✅ | Agarra, puxa e bate, em três tempos claros. De frente a 52° a tenaz encurta, mas o martelo no alto diz tudo |
| Aviso | ✅ | Pose clara do 9 ao 21, quase parada (martelo a menos de 0,3 m/s): aguenta 0,3 a 0,5 s, parando no 16 ou tocando mais devagar |
| Tempos do `animacao.md` | ✅ | Morde no 9 (0,27 s), puxa 21–25, acerta no 27 (0,87 s), 1 m à frente e a 1,30 m do chão; fim em 1,90 s |
| Emenda e pés | ✅ | Começa e acaba no quadro 1 do `idle-loop` (0,05 mm). Nenhum pé patina mais de 1 mm por quadro nem entra no chão |
| Armas e roupa | ✅ | Martelo e tenaz não tocam o corpo nem o couro em nenhum quadro. Na leve, ver observação 1 |
| Ações antigas | ✅ | As oito, a malha e as texturas iguais às do commit anterior, nas duas versões |

**Defeito declarado, na câmera do jogo:** o avesso da manga no aviso não se nota. É a boca da manga aberta, escura por dentro, e só se vê de perto e por trás.

**Como olhei.** Renders próprios das duas versões, a 52° e 45°, de frente, de lado e de costas, mais closes. Pés, emenda, percurso do martelo e contato das armas medidos em todos os quadros. Não testei na engine.

### Observações menores (não bloqueiam)
1. **[Animador] Leve, 8 a 21, não declarado:** no alto do ombro esquerdo a camisa fura a correia em duas manchas claras, de 2 a 3 cm² durante o aviso e até 6 no 21. Na cheia não há, e nas outras
   ações da leve não passa de 1,6. Com o corpo inteiro na tela, a 52°, são um ou dois pixels e não se notam; de perto, sim. O `animacao.md` diz que a camisa já não sai pelo couro na leve: corrigir a malha ou o texto.
