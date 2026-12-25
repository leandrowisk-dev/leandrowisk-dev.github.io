# Egas Lamoso, "o Fiel": revisão

## Rodada 1 — 2026-12-25

**Veredito:** CORREÇÕES NECESSÁRIAS

Faltam duas coisas. O `hit` não se lê a 42°, e na cheia há um triângulo escuro na manga esquerda, visto de costas, em todas as ações.
O resto está aprovado: corpo, garnacha, vara e pedra, pintura e as outras nove ações, com a `death`.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 15 810 | 1,895 m | 64 | 4 | 2048 | 4 972 KB | nenhum |
| Leve | 4 808 | 1,89 m | 64 | 4 | 512 | 1 211 KB | nenhum |

Uma malha e um material. `.glb` e `.fbx` conferem nas dez ações (uns seis quadros de cada): 0,00 mm na cheia, até 0,39 na leve.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | fiscal que pesa e manda; sem sangue, sem verde-água; a balança lê-se como vara de longe |
| Âncoras e silhueta | ✅ | bloco vinho inteiro até o chão, arco claro da corrente, pedra redonda ao lado; mantém-se na leve, em tamanho de jogo |
| Costas | ❌ | pregas com peso, corrente assente e folhas a prumo; mas há um triângulo escuro na folha esquerda da cheia (correção 3) |
| Materiais | ✅ | lã, linho, estanho, madeira e pedra distinguem-se; o vinho lê-se escuro |
| Licenças e caminhos | ✅ | só CC0 e código do estúdio, registados; nenhum caminho de máquina |
| `attack` | ✅ | combate, com peso: a bacia recua 11 cm e avança 37, o tronco dobra e o olhar fica no alvo. Armado do 8 ao 17, acerto entre o 20 e o 21 (0,65 s), ferro a 1,24 e 1,36 m |
| `attack_2` | ✅ | o golpe mais forte dele: arma atrás, a pedra varre a frente, o corpo vai com ela e fica aberto. Peito de −61° a +62°, bacia 30 cm, acerto no 31 (1,00 s) |
| Vara e mãos nos golpes | ✅ | o eixo da vara não cruza corpo nem roupa em nenhum quadro; as trocas de pega passam por mão aberta e leem-se bem |
| `alert`, `order`, `call_group` | ✅ | três poses bem diferentes a 42°; `call_group` é a balança inteira |
| **`hit`** | ❌ | a 42° quase não muda (correções 1 e 2) |
| Ciclos | ✅ | emendas de 0,00 mm; pés a 0,75 e 1,77 m/s, como na tabela; o pano acompanha a perna |
| `death`, movimento | ✅ | bacia até 85 mm por quadro, cabeça 113, joelhos 86, pés 72: abaixo dos outros personagens. Oscila, larga a vara, tomba |
| `death`, pose final | ✅ | cabeça a 12 / 14 mm do chão, cotovelo e mão direitos pousados, pano assente; tudo parado do 76. `ver_queda.py`: nada paira |

**O que olhei.** Câmera do jogo: 42°, perspectiva, a 14 m, quadros de 440 a 640 px. Cheia: `attack` e `attack_2` de frente, de lado e de costas (36 e 32 quadros); `hit` de frente e de lado; `death` em 16 quadros
de frente, 12 de lado e a pose final de quatro lados, a 42° e a 10°; `alert`, `order` e `call_group` de frente e de costas; `walk` e `run` a 45° e de costas. Leve: `hit` de costas e as poses-chave de todas as outras, também reduzidas ao tamanho do jogo.
Medidos em todos os quadros das duas versões: chão, pés, emendas, passo por quadro e eixo da vara contra o corpo.

### As quatro perguntas do Diretor
1. **`death`:** assenta. A barra que corre 31 cm num quadro (39 para 40) é um canto do pano que se abre: vai num arco seguido do 37 ao 44, enquanto ele tomba, e lê-se como pano. Não é um salto de perna. A fita dentro do chão (21 a 23 mm, 44 e 45)
   não se vê a 42°. O rasgo do forro, no fim, vê-se a uns 500 px como um buraco escuro na dobra; no tamanho do jogo passa por sombra. Nenhum dos três trava.
2. **`attack` e `attack_2`:** combate, nos dois. O ombro esquerdo do 28 ao 33 parece de gente de todos os lados, apesar dos 126° na conta. A vara roça a folha direita, mas não se vê atravessá-la.
3. **`hit`:** é fraco, sim. Trava.
4. **Remendo do ombro direito:** não se vê no jogo. No `attack` 13, no `attack_2` 20 e no `order` 36, de costas, há a 1 m de largura uma dobra funda com elos meio enterrados na lã; em tamanho de jogo desaparece.

### Correções obrigatórias
1. **[Designer] O `hit` do design é pequeno demais para a câmera.** `design.md`, linha 188, e `design.json` pedem 20 mm nos joelhos e 15° no peito, e foi isso que o Animador entregou. A 42°, do 1 ao 4, de frente, os quadros parecem iguais: a garnacha tapa os joelhos,
   as mãos não saem do sítio e a vara fica parada. Quanto do contorno muda a 42°, no melhor dos 12 primeiros quadros, na leve:

   | | Frente | Lado | Costas | Cabeça anda |
   |---|---:|---:|---:|---:|
   | Egas | 12% | 20% | 15% | 118 mm |
   | Guiomar (também de saia) | 22% | 29% | 24% | 123 mm |
   | Dórdia (também de saia) | 31% | 43% | 29% | 121 mm |
   | Soeiro | 35% | 42% | 40% | 113 mm |

   Só a Senhorinha tem um valor tão baixo de frente e de costas (10% e 13%). Num chefe, que leva muitos golpes, o jogador precisa de ver que acertou.
   → Novos números no `design.md` e no `design.json`. Pode continuar a não recuar: pés e ferro no chão, que é a cara dele. O que tem de crescer é o que se vê de cima: cabeça, ombros, o braço da medalha, a vara a inclinar e a pedra a saltar.
   Conferir: os dois arquivos com os mesmos números, e a mudança concentrada nos primeiros 5 quadros.
2. **[Animador] Refazer o `hit` com os números da correção 1**, na cheia e na leve, `.glb` e `.fbx`, GIFs e tabela do `animacao.md`.
   Conferir, a 42°, contra o quadro 1: contorno a mudar pelo menos 25% de frente, 30% de lado e 25% de costas, com o máximo até o quadro 6 (hoje cai no 6, no 10 e no 7); cabeça 180 mm ou mais; pés e ferro sem escorregar; barra acima do chão;
   braço direito sem furar a folha; volta à pose do `idle`; 18 quadros. As outras nove ações iguais às de agora. A leve está em 1,18 de 1,20 MB: atenção ao peso.
3. **[Modelador] Cheia: triângulo escuro na folha da manga esquerda, de costas.** Uns 3 × 4 cm, a meio da folha, logo abaixo do cotovelo. Vê-se parado, a andar, a correr e no `order`, já em quadros de 440 px; a leve não o tem.
   É um remendo solto de dois triângulos (faces 15 653 e 15 654 do `.glb`), virado para dentro, que sai menos de 1 mm por cima da lã. Por baixo a lã está inteira.
   → Tirar o remendo, ou recuá-lo 4 mm ou mais para dentro. Conferir: `idle-loop` 1, `walk-loop` 13 e `order` 36 de costas, a 42°, com 0,5 m de largura, sem mancha; a leve e as ações sem mudança.

### Observações menores (não bloqueiam)
1. **[Animador] `death`, 39 a 41:** se voltar a mexer nela, repartir o canto da barra por mais dois quadros. Não é preciso abrir a ação só por isto.
2. **[Animador] `death`, fim:** o forro rasgado da folha direita vê-se um pouco mais do que o `animacao.md` diz ("só de perto").
3. **[Animador] `attack_2`, 29 e 30, de frente:** a lã come um pedaço de dois elos da corrente, à direita do peito, e um bico preto fino sai do ombro direito. Só de perto.
4. **[Designer] Textos atrasados:** `design.md` diz que o tronco não se inclina mais de 8° (entregue, no `attack`: 23°), que a `death` repousa com 430 mm de altura (entregue: 645) e fala da câmera a 52°. O entregue está melhor; acertar os textos.
5. **[Animador] GIFs `_alto`:** são a 52°. A câmera agora é a 42°; refazer quando regerar o `hit`.
6. **[Modelador] `modelo.md`:** `_leve.glb` com "~465 kB" (são 1 211) e a pintura dada como provisória.

**Não medido:** a pedra contra o corpo em todos os quadros, e a vara com a grossura toda (só o eixo). Nas imagens não vi nenhum toque.

### Para fechar a rodada 2
Correções 1 a 3. Vejo o `hit` inteiro a 42° nas duas versões, a manga esquerda de costas na cheia, e confiro que o resto não mudou.
