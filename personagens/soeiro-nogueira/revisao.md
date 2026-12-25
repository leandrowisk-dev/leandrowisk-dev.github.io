# Soeiro Nogueira, "o Arreda": revisão

## Rodada 1 — 2026-12-25

**Veredito:** CORREÇÕES NECESSÁRIAS

Falta uma coisa só: na `death`, do quadro 45 para o 46, a perna direita salta de trás para a frente do corpo. Acontece na cheia e na leve.
Corpo, roupa, vara, pintura e as outras sete ações estão aprovados.

### Inspeção do modelo
| | Triângulos | Altura com chapéu | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 965 | 1,887 m | 64 | 4 | 2048 | 5 251 KB | nenhum |
| Leve | 4 987 | 1,888 m | 64 | 4 | 512 | 1 097 KB | nenhum |

Uma malha e um material de duas faces. `.glb` e `.fbx` iguais nas oito ações, nas duas versões, até 0,01 mm (comparados no começo, no meio e no fim de cada uma).

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | capataz que manda; nem soldado nem vilão. Sem sangue, sem verde-água |
| Âncoras no corpo | ✅ | vara com pano tijolo, capa de um ombro só, corda a tiracolo, chapéu com o corte |
| Silhueta e leitura a 52° e a 64 px | ✅ | a meia-lua clara de um lado, o disco escuro e o pano no alto continuam a ler-se na leve |
| Costas e perfil | ✅ | corda assente no couro, capa em dobras largas, túnica em pregas com peso |
| Materiais | ✅ | couro, lã, corda, feltro, madeira e cal distinguem-se; nada de plástico |
| Licenças e caminhos | ✅ | só CC0 e código do estúdio, registados; nenhum caminho de máquina nos textos, `.glb` ou `.fbx` |
| `attack`, combate e peso | ✅ | o corpo todo bate: a bacia recua 13 cm, avança 43, o peito destorce 92° e o olhar fica no alvo |
| `attack`, aviso e acerto | ✅ | armado do 8 ao 17 (0,30 s); acerta no 21 (0,67 s), com a ponta a 1,62 m à frente e 1,48 de altura |
| `attack`, vara e mãos | ✅ | o eixo da vara não cruza corpo nem roupa em nenhum quadro; ombros, punhos e dedos parecem de gente |
| `alert` | ✅ | o queixo sobe e a cabeça encara o inimigo no 4 (0,10 s); vara apontada no 12. De cima, a pose muda bem |
| `order` | ✅ | duas batidas, vara ao alto com o pano aberto, e aponta no 36. É a ação que mais conta quem ele é |
| `hit` | ✅ | curto e discreto; a cabeça e o ombro acusam o golpe |
| Ciclos | ✅ | emendas de 0,02 a 0,07 mm; pés à velocidade da tabela (1,15 e 2,5 m/s); coxeia do lado certo |
| `death`, pose final | ✅ | cabeça a 2 mm do chão, mãos, joelhos e pés pousados; `ver_queda.py`: nada paira. A 52° lê-se bem |
| **`death`, movimento** | ❌ | a perna direita salta no 45 para 46 (correção 1) |

**O que olhei.** Cheia, de perto: `attack` de frente, a 45° dos dois lados, de perfil e de costas; `alert`, `order` e `hit` de frente e de costas; ciclos a 45°; `death` em 18 quadros e pose final
de oito lados. Leve a 52°, de frente e de costas, reduzida a 64 px, e o 43 a 48 da `death` de três lados. Emendas, pés e vara contra o corpo medidos em todos os quadros das duas versões.

### Correções obrigatórias
1. **[Animador] Na `death`, do 45 para o 46, a perna direita troca de lado num quadro só.** No 45 ele está de joelho no chão com o pé direito atrás; no 46 o joelho e o pé já estão à frente. O pé anda **668 mm**
   e o joelho **480 mm** em 1/30 s, e a bacia cai 144 mm de uma vez. O pior dos outros onze personagens com `death` (medidos na leve) anda 174 no pé, 216 no joelho e 126 na bacia. Vê-se a 52°, sobretudo dos lados: a perna desaparece
   de trás e aparece à frente, um salto de um terço da altura dele. Num jogo a 60 quadros, o meio-quadro também aparece, com a malha 33 mm dentro do chão. O `animacao.md` avisa das juntas rápidas, mas não deste salto.
   Não é o defeito já aceite (a coxa na túnica, 45 a 49), embora deva ter a mesma causa.
   → Repartir a passagem da perna pela queda, a partir do 38, quando a mão escapa e o corpo começa a tombar; ou deixar a perna direita dobrada atrás e mudar o repouso dela.
   Conferir, nas duas versões: nenhum quadro da `death` com mais de 200 mm no pé e no joelho e 130 na bacia; meios-quadros do 38 ao 50 até 15 mm dentro do chão; a pose final continua pousada; os quatro arquivos e os GIFs refeitos.

### Observações menores (não bloqueiam)
1. **[Animador] `death`, 64 a 78:** o corpo está parado, mas a ponta esquerda da túnica ainda treme, até 39 mm num quadro (70) e 13 a 18 no fim, e volta ao mesmo sítio. A 52° mal se nota. Como a `death` vai ser refeita, fixar a túnica a partir do 66.
2. **[Animador] `death`, 49 a 50:** a queda para de repente, com a bacia de 21 mm por quadro para 0. Dois quadros de assentar dariam mais peso.
3. **[Animador] `death_alto.gif`:** o pano de sinal sai do quadro no começo e no fim. É a cor dele: abrir um pouco a câmera.
4. **[Designer] Textos atrasados:** `design.md`, linhas 176 a 192, e `design.json` ainda dão o `attack` com 43 quadros, acerto no 19 (0,60 s) e alvo a 1,0 m. Entregue: 45, 21 (0,67 s) e 1,62 m. O jogo deve usar o `animacao.md`.
   O mesmo 0,60 s está no `roteiro.md`, linha 41.
5. **[Modelador] `modelo.md`, linha 43:** diz que a cor e o relevo são provisórios; já são os finais.

Já conhecido e aceite, não devolvido: capa que encosta na vara em `alert` e `order`, pontas do cinto nas pregas, coxa na `death` 45 a 49, e `vistas.png` e `tamanho_jogo.png` com a pintura provisória.

### Para fechar a rodada 2
Correção 1 na cheia e na leve (`.glb` e `.fbx`), `death.gif` e `death_alto.gif`, e a frase do `animacao.md`.
