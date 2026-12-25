# Maria Afonso, "a Fornada": revisão

## Rodada 1 — 2026-12-24

**Veredito:** CORREÇÕES NECESSÁRIAS

> **Aviso sobre os números de quadro desta rodada** (acrescentado em 24/12). Os quadros citados para **braços, punhos e mãos** saíram deslocados, por erro das
> minhas ferramentas. O defeito e a correção continuam valendo; o quadro, não. Os tirados das folhas de perto estão um a menos (o 12 é o 13). Os da régua
> foram lidos a 24 quadros por segundo em vez de 30: o real é (número − 1) × 1,25 + 1 (o 9 é o 11). Para achar o lugar certo, vale a tabela
> de braços do `animacao.md`. Os quadros de pano, saia, avental e alcance do golpe (correção 4 e menor 1) estão certos: vieram de outra ferramenta.

Corpo, roupa, pá, texturas e leitura estão aprovados, e o `idle-loop` está limpo. O que impede a aprovação está nos braços (`attack` e `death`)
e numa mancha no avental da leve ao correr.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 952 | 1,769 m | 64 | 4 | 2048 | 4 239 KB | nenhum |
| Leve | 4 996 | 1,769 m | 64 | 4 | 512 | 1 237 KB | nenhum |

Uma malha e um material de duas faces. `.glb` e `.fbx` iguais em repouso e nas oito ações, até 0,01 mm. `_mixamo.fbx`: 52 ossos, sem ações.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | Padeira de 45 anos, viúva; protege a casa com a ferramenta do ofício. Lê como mulher |
| Roteiro → design → prompts | ✅ | Avental de peito, pá e lenço resolvidos; mesmas cores, peças e idade |
| `design.md` e `design.json` ↔ entrega | ⚠️ | Ainda descrevem sete ações e o `attack` antigo. Vale o pedido; menor 3 |
| Design → modelo | ✅ | Todas as peças obrigatórias existem e aparecem; costas limpas, saia com pregas |
| Leitura a 52° e silhueta | ✅ | Frente clara, lenço redondo e a vara comprida com o disco |
| Props | ✅ | Pá de medidas críveis. Na `attack`, não atravessa corpo nem roupa em nenhum quadro |
| Materiais | ✅ | Linho, burel, madeira e barro respondem diferente à luz; nada parece plástico |
| `idle-loop`, −50° a 50°, a 10° e a 52° | ✅ | Zero de saia ou perna na frente do avental, nas duas versões, em 14 quadros do ciclo |
| `attack` como golpe | ✅ | Lê como ataque a 52° e de frente: pá atrás do ombro, passo, varrida e volta. No 14 o disco cruza a frente a 1,31–1,39 m do chão (peito e ombro de um homem de pé), de 1,1 a 1,6 m dela, a 19 m/s |
| `attack`, mãos | ❌ | Correção 2 |
| `death`, braços | ❌ | Correção 3 |
| `death`, o resto | ✅ | Joelhos, pá que cai, mão no chão, bruços. Tem peso e para no fim. Ver a menor 1 |
| `run-loop`, avental da leve | ❌ | Correção 4 |
| `walk-loop`, `hit`, `work-loop` | ✅ | Peso e pano bons; braços possíveis, fora a correção 1 |
| `alert` | — | Não julgado: vai ser refeito |
| Ciclos, emendas e troca de ação | ✅ | Emenda dos ciclos em 0,00 mm; volta ao parado até 0,01 mm; depois da `death`, o pano não herda deformação |

Folhas de perto, do quadril para cima, 400 px, de frente e a 45°, na cheia (a leve tem os mesmos ossos): `attack`, `hit` e `run-loop` a cada 3
quadros; `death` até largar a pá, a cada 3; `work-loop` a cada 6; `walk-loop` a cada 9; `idle-loop`, um. As juntas foram medidas em **todos** os quadros com `comum/bracos.py`. O `alert`
não foi julgado: vai ser refeito.

### Correções obrigatórias
1. **[Animador] O antebraço esquerdo gira para o lado contrário da mão** (código comum, vale para todos os camponeses). Em
   `camponeses/comum/animacao.py`, linha 545, `por_braco` usa `-s * self.PRONA * r["torce"]`. No braço direito (`s = -1`) o sinal sai certo; no
   esquerdo sai trocado: em vez de o antebraço assumir metade da torção, o punho fica com uma vez e meia. Medido aqui: 398 de
   398 quadros trocados na esquerda, 0 de 143 na direita. No parado, a mão esquerda gira até 108° sobre o antebraço; deveriam ser uns 36°.
   → Usar `self.PRONA * r["torce"]` nos dois lados e resolver de novo as ações. A mão e a arma não saem do lugar: só a pele do antebraço muda.
   Conferir: em todos os quadros com o antebraço girado, `ForeArm` e `Hand` giram para o mesmo lado, nos dois braços.
2. **[Animador] No `attack`, a mão esquerda.** Além da mão aberta do 12 ao 16, que já está com você, ela segue de palma para cima, com o cabo só
   apoiado, até o 28; e o antebraço passa do limite no 5–6 (−99°) e do 25 ao 27.
   → Estender o conserto até a volta à guarda. Conferir: dedos e polegar em volta do cabo em todos os quadros, e `bracos.py` sem aviso.
3. **[Animador] Na `death`, os braços se cruzam do 7 ao 21.** Com a pá em pé à esquerda dela, o braço direito passa por cima do esquerdo na altura do
   ombro, e a mão esquerda segura mais embaixo, de polegar para baixo. O `bracos.py` acusa os dois ombros, o antebraço e o punho esquerdos (−120° no 6).
   → Pôr a pá mais perto do meio do corpo, ou a mão direita embaixo e a esquerda em cima, sem cruzar. Conferir: `bracos.py` sem aviso até ela largar
   a pá, e os dois antebraços separados de frente e a 45°.
4. **[Animador] No `run-loop` da leve, o avesso do avental fura a frente.** Losangos escuros sobre o pano claro, no meio da barra, do quadro 16 ao 2:
   dez dos 22 quadros, até 14 cm², à vista a 52°. O `animacao.md` já declara 20 cm², mas numa corrida a mancha pisca a cada volta.
   → Recuar os vértices do avesso ali (peça de 28 triângulos). Conferir: até 3 cm² em todos os quadros, de −50° a 50°, a 10° e a 52°, e olhar também o
   triângulo pequeno da cheia, do 19 ao 21 (8 cm²).

### Observações menores (não bloqueiam)
1. **[Animador] `death`, 32 a 42:** ao ajoelhar, a saia fura a ponta do avental, junto dos joelhos: até 65 cm² na cheia (38) e 81 na leve (36); na leve,
   o avesso ainda abre 60 cm² no 40. É em trânsito e o braço distrai. Vale baixar se a queda for resolvida de novo pela correção 3.
2. **[Materiais] Manga direita:** no alto do braço há recortes de tom com borda dura. Na leve formam um degrau em volta da manga. Só de perto.
3. **[Designer] Texto atrasado:** `design.md`, seção 8 (`attack` da linha 155 em diante) e linha 140 (palma em s 950; o oficial é 900); `design.json`, linhas
   231, 236 e 242; `pedido.md`, linha 8 ("sete ações").
4. **[Modelador] `modelo.md`:** linha 40 (cor e relevo "provisórios") e linha 64 ("Backface culling ligado"; o material é de duas faces).
5. **[Materiais] `materiais.md`:** a tabela da linha 45 é de antes das ações; o furo atrás da orelha, linha 69, já foi fechado.
6. **[Props] `props.md`, linha 66:** "Não conferido: dedos fechados no cabo" → conferido na pose parada.
7. **[Animador] `animacao.md`:** no "Regerar", falta a linha do inspetor com `leve`; no trecho do Mixamo, dizer que a saia também aparece através do avental
   ao andar, correr e bater.
8. **`vistas.png` e `antes_depois.png`:** podem ser apagadas. As duas mostram a pele e os panos de antes da textura final. Nada cita a `vistas.png`, e a
   `materiais.png` a substitui; a outra é citada em `modelo.md`, linha 71: tirar a frase junto.

### Para fechar a rodada 2
Correções 1 a 4 nos quatro arquivos com ações, GIFs refeitos, e o `alert` novo.

## Rodada 2 — 2026-12-24

**Veredito:** APROVADO

As quatro correções da rodada 1 estão resolvidas, e o `alert` novo cumpre a regra do pedido. Ombros, cotovelos, punhos e dedos parecem de gente nas sete ações
principais. Os três pontos levantados pelo Diretor existem de perto, mas somem a 52° no tamanho do jogo.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 952 | 1,769 m | 64 | 4 | 2048 | 4 217 KB | nenhum |
| Leve | 4 996 | 1,769 m | 64 | 4 | 512 | 1 215 KB | nenhum |

`.glb` e `.fbx` iguais nas oito ações (até 0,01 mm). Emenda dos ciclos em 0,00 mm; volta ao parado em 0,01 mm. Abaixo do chão, só o avental por baixo dela na `death` (43 / 45 mm),
sem se ver.

### Correções da rodada 1
| | Estado | Como conferi |
|---|---|---|
| 1. Antebraço esquerdo girava ao contrário | ✅ resolvida | corrigido no código comum; antebraço e mão giram para o mesmo lado |
| 2. Mão esquerda no `attack` | ✅ resolvida | dedos em volta do cabo em todos os quadros (0 a 9 mm; o mínimo, até 14); 16 fotos de mãos a 600 px |
| 3. Braços cruzados na `death` | ✅ resolvida | pá em pé, mão esquerda em cima e direita embaixo; antebraços separados de frente, a 45° e a 52° |
| 4. Avental da leve ao correr | ✅ resolvida | de 14 para até 3 cm², num pontinho do 16 ao 22 |

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido, roteiro, design e modelo | ✅ | como na rodada 1; `design.md` e `design.json` já em dia |
| Ombro, cotovelo, punho e dedos | ✅ | naturais nas sete ações. O punho esquerdo passa do limite da régua (−52° no `alert` e na volta do `attack`): é a mão a guiar o cabo, e lê-se bem |
| `attack` | ✅ | varrida de combate: pá atrás do ombro, passo, disco à frente, volta à guarda |
| `alert` | ✅ | recolhe, baixa a pá e aponta-a ao inimigo do 12 ao 22, com o olhar nele; a silhueta muda muito a 52° |
| `hit` | ✅ | dobra-se sobre a pancada e volta |
| `death` | ✅ | apoia-se na pá, larga, mão no chão, bruços, para. Ver a menor 1 |
| `idle-loop`, `walk-loop`, `run-loop` | ✅ | sem emenda; nenhuma pose estranha |
| Pá contra corpo e roupa | ✅ | nenhum encontro nas sete ações, nas duas versões |
| Sinete pendurado | ✅ | sempre a prumo e nunca acima do horizonte; para quando ela para. Roça o antebraço esquerdo no `attack` 8–10 e 25–27 (10 a 20 mm) |
| Pontas do lenço | ✅ | saltam no `hit` e na queda, caem e param |

**O que olhei.** Folhas de perto, do quadril para cima, de frente, a 45° e a 52°, a cada 3 quadros: `attack`, `alert`, `hit` e `death` na cheia; `idle-loop`, `walk-loop` e `run-loop`
na leve; quadros piores na outra versão. Closes da saia, do avental e do sinete, e 12 fotos a 52° no tamanho do jogo.

### Os três pontos do Diretor
| Ponto | De perto | A 52°, no tamanho do jogo |
|---|---|---|
| Vestido na barra do avental, cheia, `alert` 12–20 e `death` 24 | bico de uns 2 cm no canto da barra; na `death`, duas manchas escuras, 5 × 3 cm juntas | não se nota |
| Canto escuro do avental, leve, `walk-loop` 31 e `run-loop` 19 | é o vão entre o peitoral e o avental, no lado da cintura, em sombra: roupa, não furo. No 19 há também o pontinho da correção 4 | não se nota |
| Sinete com ela deitada | na leve, assenta (0 a 1 mm); na cheia, fica 15 mm acima do chão. Só se vê com a câmera rente | não se nota: parece pousado |

### Observações menores (não bloqueiam)
1. **[Animador] Pose final da `death`:** de cima, lê-se como caída. Rente ao chão, não: ela fica nas pontas dos dedos, com os cotovelos no ar (34 cm o esquerdo, 25 o direito)
   e a cabeça a 16 cm do chão, como quem vai levantar-se. A rodada 1 deixou passar. Se a queda for reaberta, ou se o jogo tiver câmera baixa: antebraços e rosto no chão.
   A cabeça suspensa repete-se noutros camponeses; convém acertar no código comum.
2. **[Animador] Sinete da cheia:** baixar 15 mm na pose final.
3. **[Animador] Saia por cima do avental ao ajoelhar:** na leve, até 59 cm² no 34, uma ponta marrom no canto da barra; na cheia, 12 no 33 e 32 deitada, por baixo. Em trânsito.
4. **[Materiais] Manga da leve:** o degrau de tom em volta do braço continua. Só de perto.
5. **[Props] `props.md`, linha 11:** "pintura provisória" refere-se aos avulsos; vale dizer.
6. `work-loop` (sem prioridade): antebraço esquerdo a −95° e punho a −51°.

## Rodada 3 — 2026-12-24

**Veredito:** APROVADO

Só a `death` mudou, e resolve a menor 1 da rodada 2: ela agora deita, com o rosto, os antebraços e as mãos no chão, em vez de ficar nas pontas dos dedos.

### Inspeção do modelo
Sem problemas; mesmos triângulos, altura e ossos. Comparei com o commit `652f3e4`, vértice a vértice, `.glb` e `.fbx`, cheia e leve: malha, UV, pesos, texturas e as outras sete ações são idênticos (0,0000 mm).
`.glb` e `.fbx` iguais entre si na `death` (0,01 mm). `pouso.py`: cabeça a 8 mm do chão (6 na leve), cotovelos 4 e −8, mãos 12 e −3, bacia 4. Parada do 66 ao 74.

### Checklist da `death`
| Item | Status | Observação |
|---|---|---|
| Apoio no chão | ✅ | `ver_queda.py`: nada paira |
| Ajoelhar, 14 a 21 | ✅ | desce em dois tempos, joelho D e joelho E. O quadril cai depressa em dois quadros (12 cm cada, 13 a 15) e para no baque; é igual ao que já estava aprovado, e lê-se como peso, não como salto |
| Avental e saia, 14 a 21 | ✅ | riscos e manchas pequenas na ponta esquerda do avental, em trânsito. A saia à frente dele chega a 37 cm² no 14 e 12 no 21. No tamanho do jogo não se nota |
| Pontas da saia, 27 a 33 | ✅ | os dois cantos dobram-se para fora e mostram o avesso, que é pintado. Saia comprida de quem se ajoelha faz isso; de trás e de lado, lê-se como pano amontoado |
| Ombros de −99 a −105° (52 a 74) | ✅ | parecem de gente: braços abertos na altura do ombro, cotovelos dobrados, palmas no chão. É como dorme quem dorme de bruços |
| Punho direito −87° (49 a 52) | ✅ | é a mão a receber o peso, 4 quadros |
| Sinete e lenço | ✅ | pousam e param |

**O que olhei.** Folhas de perto, de frente, a 45° e a 52°, a cada 3 quadros; 24 fotos do 14 ao 46, de frente, de lado e de trás; pose final de oito lados; a leve nos quadros piores; 16 fotos no tamanho do jogo.

### Correções obrigatórias
Nenhuma.

### Observações menores (não bloqueiam)
1. **[Animador] Pose final, canto esquerdo da saia:** é o mais duro dos dois, dobrado como cartão, com o avesso escuro à vista. No tamanho do jogo é uma pontinha. Se reabrir, deitá-lo mais uns centímetros.
2. **[Animador] Pose final, cheia:** 58 cm² de saia à frente do avental, vista rente ao chão; a 52°, 5.
3. As menores 3 a 6 da rodada 2 continuam valendo. As menores 1 e 2 estão resolvidas.

## `attack_2`, o giro largo — 2026-12-25

**Veredito:** APROVADO

| Item | Status | Observação |
|---|---|---|
| Lê como luta, a 45° e a 52° | ✅ | Giro de corpo inteiro com a pá deitada, de frente, de lado e de costas. Não se confunde com o `attack` nem com o `work-loop` |
| Aviso | ✅ | Pose clara do 12 ao 22 (0,33 s), agachada, com a pá de lado. Quase não se mexe do 13 ao 17: parar no 17 aguenta até 0,5 s |
| Tempos do `animacao.md` | ✅ | Acerto no 26 (0,83 s), disco à frente, a 1,06 m do chão e 2,3 m dela; dano do 24 ao 27; fim em 2,03 s |
| Emenda e pés | ✅ | Começa e acaba no quadro 1 do `idle-loop` (0,01 mm). Os pés apoiados não patinam nem entram no chão |
| Corpo, mãos e roupa | ✅ | Ombros, cotovelos e pega de gente, nas duas versões |
| Ações antigas | ✅ | As oito, a malha e as texturas iguais às do commit anterior, nas duas versões |
| Leve com giros em 16 bits | ✅ | `ebb0092`, 1,14 MB: as nove ações ficam a menos de 0,3 mm da anterior |

**Defeitos declarados, na câmera do jogo:** nenhum se nota. A barra do avental só se vê levantada de perto e de baixo. O cabo a roçar a roupa, na leve, também não se vê a 25° nem a 52°; além do 26,
toca nos quadros 15 a 17, 24 e 35.

**Para o jogo:** o disco anda até 1,15 m por quadro entre o 24 e o 26. A colisão tem de varrer o arco de um quadro ao outro; testar só a posição do quadro falha o alvo.

**Como olhei.** Renders próprios das duas versões, a 52° e 45°, de frente, de lado e de costas, mais closes. Pés, emenda, percurso da pá e contato com a roupa medidos em todos os quadros. Não testei na engine.

## Rendição (2026-12-25)

**Veredito:** APROVADO

| Item | Status | Observação |
|---|---|---|
| Inspetor e peso | ✅ | Sem problemas nas duas versões; leve com 1,20 MB. Onze ações, iguais na cheia, na leve e nos `.fbx`. Nenhum osso, ação ou ficheiro mudou de nome |
| Lê como rendição, a 52° e a 64 px | ✅ | Pá no chão à frente dela, em pé, palmas abertas à cintura. Não se confunde com `alert` nem `hit`, em que a pá está nas mãos. Sem humilhação: a dobra é para pousar a pá, e ela volta a endireitar-se |
| Pá | ✅ | Disco no chão no 20, cabo no 41, parada no 46, a 0 mm do chão; no laço mexe até 0,5 mm (leve). A 27 cm do pé. Não cruza roupa, corpo nem pé em nenhum quadro |
| Pés | ✅ | Apoiados o tempo todo; deslizam até 0,4 mm por quadro |
| Emendas | ✅ | `hit`→`yield`, `yield`→`yield-loop` e o fecho do laço: 0,00 mm. Mistura de 0,15 s a partir de 13 pontos do `idle-loop`: pés até 0,5 mm por quadro, sem salto, pá fora da roupa |
| Nesga na barra do avental, 28 a 36 | ✅ | Não se vê a 52°, de frente nem dos dois lados a 45°, nem de perto |
| Ações antigas | ✅ | Malha, pintura e as nove ações iguais às do commit anterior (0,00 mm), nas duas versões |
| Tempos do `animacao.md` | ✅ | Conferem com o ficheiro |

**Observações menores (não bloqueiam)**
1. **[Animador] `.fbx`, já era assim antes:** relido no Blender, a ponta da saia fica até 10 mm fora do `.glb` no `yield`, 16 no `attack_2` e 57 na `death` (`sec_saia_*2`, nos quadros em que a saia tem escala desigual).
   O `animacao.md` diz 0,02 mm. Pode ser do leitor do Blender. Só interessa a quem usar o `.fbx`: conferir na engine ou corrigir a frase.

**Como olhei.** Renders próprios da cheia a 52° e da leve a 25° e a 64 px, de quatro lados; pés, pá, emendas e contatos medidos em todos os quadros das duas versões. Não testei na engine.
