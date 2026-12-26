# Gralha-preta: revisão

## Rodada 1 — 2026-12-26

**Veredito:** CORREÇÕES NECESSÁRIAS: duas, só no texto da receita em `modelo.md`. **A malha, a pintura, o `.glb` e o `.fbx` passam e não se mexem.**

Corri a receita no Godot 4.7.2, *Compatibility*, a versão e o renderizador do Vilar do Ermo. Seguida à letra, a gralha voa com as asas paradas e a pousada sai branca ou toda preta. Com as duas correções, as duas formas mexem-se e ficam com a cor certa.

### Inspeção do modelo
| | `pousada` | `voando` |
|---|---|---|
| Triângulos / vértices | 142 / 126 | 150 / 122 |
| Tamanho (mm) | 120 × 453 × 289 de alto | 919 × 454 |
| Origem | entre os pés, sola a 1 mm do chão | centro do corpo |
| `COLOR_0` | RGBA, RGB = 1; alfa 0, 0,4 e 1 | RGBA, RGB = 1; alfa 0 a 1, pulso 0,35 |

Um material opaco de duas faces, textura de 64 × 64, 18,8 KB, nós sem rotação nem escala. Os avisos do inspetor (2 malhas, altura) são os esperados.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Lê-se ave preta, pousada | ✅ | three.js, 42°, lente 32°, 14 m, oito direções, chão claro, terroso, escuro e quase negro, a 720 linhas e a metade (cerca de 64 px por pessoa). Bico, cauda e pernas leem-se. No escuro, de frente e a 64 px, é só um ponto: aceite, já declarado |
| Lê-se ave preta, a voar | ✅ | cruz com dedos em todas as direções e chãos; a faixa clara segura-a no escuro |
| Bando de 11 no chão | ✅ | direção, escala, tom e atraso sorteados: lê-se como bando. Encostadas a menos de 30 cm, juntam-se numa mancha |
| Batida | ✅ | a 60 quadros por segundo, ciclo inteiro: ponta de -177 a +259 mm; arestas entre 0,80 e 1,15 do comprimento; nenhuma face vira; a emenda fecha a menos de 0,01 mm |
| Bicada | ✅ | pés parados (0 mm), nada abaixo do chão, bico a 2 mm dele, ciclo fecha a zero |
| Faces e buracos | ✅ | pintei os avessos de vermelho e vi as duas formas de seis lados, em três momentos: nenhum buraco. O avesso só aparece no alto da coxa e atrás da borda da asa fechada, escuro. As duas faces têm de ficar ligadas |
| `.fbx` | ✅ | reimportado: mesmos triângulos, UV e marca; posições iguais a menos de 0,001 mm |
| Regerar | ✅ | `modelo.py so_modelo`, numa cópia, dá o mesmo `.glb`, byte a byte |
| **Receita do Godot: a marca chega ao shader** | ❌ | correção 1 |
| **Receita do Godot: `pousada` completa** | ❌ | correção 2 |
| Receita: sintaxe, unidades, eixos | ✅ | o shader `voando` compila como está; o de `pousada`, com a correção 2. Metros, Y para cima, bico em +Z |
| Caminhos e licenças | ✅ | nenhum caminho de máquina no texto, nas imagens, no `.glb` ou no `.fbx`. Tudo do estúdio, CC0 |

### Correções obrigatórias
1. **[Modelador] `modelo.md`: `use_colors` desligado apaga a marca.** Em *Compatibility*, um `MultiMesh` com `use_custom_data` ligado e `use_colors` desligado entrega `COLOR` = (0, 0, 0, 0) ao shader. A asa fica parada, e na bicada o corpo inclina mas o pescoço não dobra. Visto em 4.3 e em 4.7.2.
   → Em "Uso", trocar para: `use_custom_data` **e** `use_colors` ligados, antes de `instance_count`, e `set_instance_color(i, Color.WHITE)` em **cada** instância. Em "Cor por instância", dizer o mesmo: a cor fica ligada e sempre branca, porque multiplica a marca; o tom continua em `INSTANCE_CUSTOM.y`.
   **Conferir:** em 4.7.2 *Compatibility*, a asa bate e o pescoço dobra.
2. **[Modelador] `modelo.md`: o shader de `pousada` está incompleto.** Sozinho, não compila (falta `shader_type`) e a ave sai branca. Com o cabeçalho e o `fragment()` do outro, compila sem aviso e sai **toda preta**, sem a faixa clara, porque `tom` nunca recebe valor.
   → Dar o bloco inteiro, pronto a copiar: `shader_type`, `render_mode`, `uniform`, `varying`, `inclina`, `vertex()` com `tom = INSTANCE_CUSTOM.y;` no fim, e `fragment()`.
   **Conferir:** copiar cada bloco para um `.gdshader` sem lhe tocar; os dois compilam e têm a mesma cor.

### Observações menores (não bloqueiam)
Convém aproveitar 1 a 4 na mesma passagem pelo `modelo.md`.
1. **Alerta:** a receita dá b = -0,3, mas o shader não tem por onde o pedir, e a gralha bica sem parar. Sugestão: `INSTANCE_CUSTOM.z` = 1 para o alerta, com `b = mix(b, -0.3, INSTANCE_CUSTOM.z)`. É o que o design pede para a terra tomada.
2. **Levantar voo:** com o atraso sorteado, uma gralha pode sair do chão já a planar. Para começar a bater: x = `-4.0 * tempo do shader` no momento da troca, e o sorteio pequeno (até 1).
3. **Direção:** o bico aponta para +Z e o `look_at` do Godot vira -Z para o alvo. Dizer que se usa `use_model_front = true`, senão voa de costas.
4. **Caixa de corte:** a asa sai da caixa da malha, até 18 cm acima e 13 cm abaixo. Uma ave isolada pode piscar na beira do ecrã; basta `extra_cull_margin` = 0,3.
5. **Tabela de desvios:** diz que o design pede a marca no vermelho; o `design.md` já diz alfa.
6. **De perto**, na bicada, a pele entre o pescoço e a cabeça estica até 2,3 vezes. A 14 m não se vê.

### Não verificado
- Telemóvel a sério, Android ou web: o Godot correu num computador sem placa gráfica, numa cena de prova com luz minha, não na do jogo.
- Outros renderizadores do Godot (*Mobile*, *Forward+*) e Unity.
- O alerta (b = -0,3): só em números; os pés ficam parados e nada passa o chão.
- Semelhança com uma gralha verdadeira: não comparei com fotografias.

## Rodada 2 — 2026-12-26

**Veredito:** APROVADO

Copiei os três blocos do `modelo.md` à letra para um projeto vazio, no Godot 4.7.2 *Compatibility*. As duas correções da rodada 1 estão resolvidas e as observações 1 a 5 também.

| Item | Status | Observação |
|---|---|---|
| Correção 1: a marca chega ao shader | ✅ | `use_colors` e `use_custom_data` ligados antes de `instance_count`, cor branca em cada instância. A asa bate e o pescoço dobra |
| Correção 2: `pousada` completa | ✅ | os dois shaders e o GDScript compilam sem erro nem aviso; a pousada tem a cor da outra, com a faixa clara |
| Blocos e ficheiros | ✅ | `gralha_voando.gdshader` e `gralha_pousada.gdshader` são iguais aos blocos, letra a letra |
| Bicada | ✅ | duas e pausa, bico no chão, pés parados |
| Alerta, z de 0 a 1 | ✅ | endireita-se, estica o pescoço e fica quieta; as que estavam a bicar sobem sem salto |
| Levantar voo, z de 1 a 0 | ✅ | com z = 1 nenhuma plana. A descer em 0,3 s, quadro a quadro a 60 por segundo, em sete pontos do ciclo: a batida encolhe até planar, sem salto. Em conta, para o ciclo todo, a ponta anda no máximo 91 mm por quadro, o mesmo da batida normal. De uma vez só saltaria 220 mm: descer aos poucos, como a receita manda |
| Tom | ✅ | medido na mesma pose: 0,90, 0,97 e 1,03 dão aves cada vez mais claras; a marca não muda |
| Bando misto virado para o alvo | ✅ | 10 pousadas e 8 a voar em roda: todas de bico para o alvo |
| Modelo | ✅ | `gralha.glb`, `gralha.fbx` e `modelo.py` iguais aos do commit a5a7406, byte a byte |
| Caminhos de máquina | ✅ | nenhum nos ficheiros novos |

Sem correções. Fica por verificar o mesmo da rodada 1, menos o alerta, que já vi: telemóvel, Android e web a sério, a luz do jogo, outros renderizadores e Unity.
