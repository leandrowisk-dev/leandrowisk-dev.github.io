# A gente do mosteiro: revisão

## Rodada 1 — 2026-12-26

| Quem | Veredito |
|---|---|
| **Aldara Tourém** | **APROVADO** |
| **Rui Fragoso** | **APROVADO** |
| **Telo Alvão** | **CORREÇÕES NECESSÁRIAS**: uma, de pintura (Materiais) |

Nenhum dos três se confunde com o lacaio. As seis animações passam: não há braço partido, solto ou pendurado.
O que falta é o capuz do Telo: à distância do jogo lê-se como cabelo comprido, com franja e rabo de cavalo.

### Inspeção do modelo
| | Triângulos, cheia / leve | `.glb`, KB | Ossos | Influências | Atlas | Problemas |
|---|---|---|---:|---:|---|---|
| Aldara | 13 740 / 4 820 | 2 237 / 838 | 58 | 3 | 1024 / 512 | nenhum |
| Rui | 12 332 / 4 672 | 2 102 / 797 | 58 | 3 | 1024 / 512 | nenhum |
| Telo | 13 402 / 4 250 | 2 240 / 804 | 58 | 3 | 1024 / 512 | nenhum |

Uma malha, um material opaco de uma face, as duas ações em cada ficheiro. As quatro imagens são as mesmas, byte a byte, nas três pessoas.
**`.fbx`:** os seis reimportados e comparados com os `.glb` em todos os quadros das duas ações: mesma contagem de vértices e diferença máxima de 0,002 mm.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Amigo ou inimigo | ✅ | ao lado das quatro variantes do lacaio, de quatro lados, de dia, quase no escuro e em cinza, e misturados num grupo: nenhum tem o risco aceso nem a lâmina, e cada um tem um contorno que o lacaio não tem. O mais próximo é o Rui, pelo crânio nu e pela pose; o couro e a cruz das tiras separam-no, também de costas |
| Entre si, e de Soeiro, Domingos e Venâncio | ✅ | tabuleiro e aba com véu; couro e bola de ferro; escada. Os pares parecidos do design não se confundem |
| Quem é cada um: Aldara | ✅ | vendedora de feira de qualquer lado. De costas ficam a aba, o véu e os dois cantos do tabuleiro |
| Quem é cada um: Rui | ✅ | ferreiro: avental, malho, bojo polido. A pala já não parece caixa |
| **Quem é cada um: Telo** | ❌ | a escada lê-se muito bem; o capuz, não (correção 1) |
| `idle-loop`, os três | ✅ | todos os quadros, de três lados. Ciclo fecha a zero, passo máximo de 7 mm por quadro, sem salto. Três jeitos diferentes |
| `talk`, braços | ✅ | todos os quadros, ampliados, de quatro lados, e a 42° de frente, a 45°, de lado e de costas. Cotovelo dobra sempre para o lado certo; o osso não muda de comprimento. As poses seguradas (Aldara 25–31, Rui 15–29, Telo 14–27) são de gente. A mão só parece mole nos quadros de passagem (Rui 9 e 34, Telo 9 e 32), que duram 0,03 s cada |
| Mãos e objetos | ✅ | a mão que segura não desliza (0,00 mm). A que larga abre os dedos antes de sair e só fecha depois de chegar. A escada não se mexe; o malho sobe 95 mm e pousa |
| Ligação | ✅ | `talk` começa e acaba no quadro 1 do parado, a zero; os pés não andam; cheia e leve com o mesmo movimento |
| Atravessamentos | ✅ | cruzamento de faces entre peças: todos os quadros do `talk`, um em cada três do parado. Nenhum braço, tabuleiro, escada ou malho atravessa o corpo, a palha ou o avental. Restam as pegas e o vinco da observação 2 |
| Uma face só | ✅ | comparei cada vista com e sem as faces de costas, 240 por ficheiro, de cima, de lado e de baixo: a 42° vê-se através da peça em 15 pontos de 4 mm no pior caso (Rui, leve) e em 0 a 4 nos outros. A faixa de avesso na palha da leve é a do lacaio, e não se vê |
| Costuras e textura | ✅ | sem risca de cor a 42°. O chapéu está limpo |
| Órbitas e risco | ✅ | risco apagado; só as órbitas brilham |
| Roteiro | ✅ | três ofícios, três posturas. Sem marca religiosa, sangue, moeda ou balança |
| Licenças e caminhos | ✅ | tudo gerado pelo estúdio, CC0, registado. Nenhum caminho de máquina nos ficheiros, nem dentro dos `.glb` e `.fbx` |

### Correções obrigatórias
1. **[Materiais] Telo, `capuz` e `bico`: parece cabelo.** A 42° e 14 m, de frente e a 45°, vê-se um cabelo castanho liso, de franja, e de costas um rabo de cavalo; é o mesmo na cheia e na leve. Num sineiro de 63 anos muda quem ele é, e o capuz é a peça dele.
   Três causas, todas na pintura (`pinta_burel`, em `tinta.py`): a linha escura acima da testa, que desenha a franja; a beira do rosto da mesma cor do resto; e a linha escura onde o bico nasce, que desenha o elástico.
   → Clarear a beira do rosto a toda a volta, da testa ao queixo, como dobra de pano, cerca de 1 ponto de tela de largura (10 a 12 mm); apagar a linha escura da testa; apagar a da raiz do bico, para ele sair do capuz sem corte.
   Experimentei numa cópia da cheia, só de dia: com a beira em #96866C e sem a linha da testa, a franja desaparece de frente e a 45°, mas a beira fica perto da cor do osso; convém um tom que se separe dos dois. Escurecer ou acinzentar o castanho não basta: fica cabelo escuro. Não experimentei a raiz do bico: na cópia, a linha da nuca continuou lá.
   Se a raiz do bico continuar a parecer presa por fora depois da pintura, o Modelador alisa o degrau da nuca.
   **Conferir:** `telo-alvao_leve` a 42°, 11 mm por ponto, de frente, a 45° dos dois lados e de costas, ampliado 4 vezes: a beira clara vê-se a toda a volta do rosto e não há linha escura na testa nem na nuca.

   **Cuidado:** a imagem é a mesma nas três pessoas, por isso os seis `.glb` mudam. Só podem mudar os píxeis de `capuz` e `bico`. Depois de `modelo.py glb`, correr `animacao.py aplicar` e `animacao.py fbx`; ações, malha e pesos têm de ficar iguais aos de agora. Refazer `preview.png`, `tamanho_jogo.png` e as imagens do Telo.

### Observações menores (não bloqueiam)
1. **[Materiais] Correia da Aldara:** tem veio e nós de madeira; devia ser couro. De perto parece uma tábua dobrada, a 14 m não se nota. Aproveitar, já que o atlas vai ser refeito.
2. **[Animador] Aldara, `talk` 22 a 33:** a ponta de cima da correia faz um vinco e cruza a barra do véu, uns 3 cm, à esquerda dela. Só se vê de perto.
3. **[Animador] Aldara, `talk` visto a 45° do lado esquerdo dela:** a mão que oferece fica à frente da perna, osso sobre osso, e só se lê a aba a baixar. O `animacao.md` avisa disto no Rui e no Telo; falta dizê-lo dela.
4. **[Modelador] Rui:** a cinta fica afastada do avental nos lados e, de frente, vê-se o fundo entre as duas. Está atada a um esqueleto sem cintura, por isso aceita-se.
5. **[Modelador] `modelo.md`:** diz que os modelos vêm sem animações e dá os KB de antes delas (leve: 722, 688 e 700; são 838, 797 e 804).
6. **[Designer] `design.md` e `design.json`:** ainda têm os gestos e os ângulos antigos. O entregue foi aceite pelo Diretor.

### O que não verifiquei
Godot, Unity e o Mixamo; a mistura de 0,12 s a partir do meio do parado; o som da pancada; a luz e o chão verdadeiros do pátio (usei um chão liso, com luz de dia e quase no escuro). O `talk` a 42° visto do lado direito deles. As falas não estão nestes ficheiros. Não medi de novo as folgas em mm do `animacao.md`: procurei cruzamentos, não distâncias.

### Para fechar a rodada 2
Só a correção 1. Vejo o capuz nos quatro lados, nas duas versões, e confiro que o resto não mudou.

## Rodada 2 — 2026-12-26

| Quem | Veredito |
|---|---|
| **Aldara Tourém** | **APROVADO** |
| **Rui Fragoso** | **APROVADO** |
| **Telo Alvão** | **APROVADO** |

Revisto o commit `d9a8f2d` contra o `d3405c1`. **A correção 1 está resolvida:** o capuz do Telo lê-se como capuz de pano azul debruado, já não como cabelo. Não há correções obrigatórias.
O tom #42454F vale sobre o design, por decisão do Diretor.

### Inspeção do modelo
| | Triângulos, cheia / leve | `.glb`, KB | Ossos | Influências | Problemas |
|---|---|---|---:|---:|---|
| Aldara | 13 740 / 4 820 | 2 238 / 839 | 58 | 3 | nenhum |
| Rui | 12 332 / 4 672 | 2 103 / 797 | 58 | 3 | nenhum |
| Telo | 13 514 / 4 410 | 2 226 / 814 | 58 | 3 | nenhum |

### Checklist
| Item | Status | Observação |
|---|---|---|
| Lê-se como pano | ✅ | a 42° e 11 mm por ponto, cheia e leve, de oito lados, em chão claro, escuro e dois azuis (um mais claro que o de `tamanho_jogo.png` e um da mesma cor), no parado e no gesto; no chão claro, no escuro e no azul mais claro, também quase sem luz. De frente e a 45° a bainha fecha o rosto e a franja desapareceu. De costas não há elástico: o bico sai do capuz. As costas são a vista mais fraca, porque quase não se vê bainha, mas a cor e o feitio bastam |
| Capuz contra o lacaio, o Rui e o Venâncio | ✅ | lado a lado com o lacaio comum e o de elite, o Rui e o Venâncio de manto azul montado com as peças leves, de quatro lados, de dia, quase no escuro e em cinza, e num grupo com sete. O Venâncio é uma massa azul até ao chão, com o arco aceso e sem cara; o Telo tem azul só na cabeça, cara de osso, palha, pernas à vista e escada. O lacaio tem o risco aceso e a lâmina |
| Bainha no crânio e no maxilar | ✅ | todos os quadros das duas ações. Só toca por baixo do queixo: até 0,6 mm na cheia (parado, 16 a 18 e 32 a 34) e 1,0 mm na leve (parado, 33); no `talk`, a leve encosta, a zero. Vista de perto em todos os quadros: não se nota |
| Bainha, capuz e bico na palha | ✅ | nenhum cruzamento de faces, em nenhum quadro, nas duas versões |
| O resto do Telo | ✅ | os triângulos fora do capuz e do bico são os mesmos, um a um; esqueleto e ações iguais |
| Aldara | ✅ | malha, normais, pesos, esqueleto e ações iguais; só mudou o UV da correia (256 pontos na cheia, 208 na leve). Agora é couro cosido |
| Rui | ✅ | malha, UV, normais, pesos, esqueleto e ações iguais |
| Imagem comum | ✅ | a mesma nas três pessoas, cheia e leve. A mudança está em `capuz`, `bico`, `forro_burel` e na zona nova da bainha. Na leve, 17 píxeis na borda da haste do malho apanham a cor do capuz ao lado; comparei de perto antes e depois e não se vê |
| `.fbx` | ✅ | os seis, em todos os quadros das duas ações: diferença máxima de 0,002 mm |
| Caminhos | ✅ | nenhum caminho de máquina nos ficheiros versionados |

### Correções obrigatórias
Nenhuma.

### Observações menores (não bloqueiam)
1. **[Materiais] Telo, risca fina no capuz e no bico:** a 14 m vê-se uma linha alaranjada muito ténue, de um ponto, no meio do capuz e ao longo do bico, nas duas versões. Desaparece quando desligo as versões reduzidas da textura (mipmaps): é a cor das zonas vizinhas do atlas, a 2 px, a entrar pela borda. Passa por costura. Quando se voltar a mexer no atlas: recolher uns 4 px o UV do meio do capuz e do bico, com a pintura do pano até à borda.
2. **[Estúdio de Jogos] Chão azul escuro:** aí o alto do capuz e o bico perdem contorno, como se vê em `tamanho_jogo.png`. O rosto debruado, a palha e a escada seguram a leitura. Em chão claro ou castanho não há problema.
3. **Da rodada 1:** a correia (1) e o `modelo.md` (5) estão resolvidos. Ficam a ponta da correia no véu (2), o aviso do gesto da Aldara a 45° no `animacao.md` (3), o vão da cinta do Rui (4) e o `design.md` com os gestos antigos (6), agora também com o capuz castanho.

### O que não verifiquei
Godot, Unity e Mixamo; a luz e o chão verdadeiros do jogo; o báculo na mão do Venâncio (comparei-o sem arma; a prancha dele mostra-o); do lacaio, a variante rala só entrou no grupo e a remendada não entrou nesta rodada. Os GIFs refeitos não foram abertos: vi os quadros a partir dos `.glb`.
