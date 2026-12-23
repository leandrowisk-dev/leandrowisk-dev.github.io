# Estêvão Gil, "o Cepo": revisão

## Rodada 1 — 2026-12-23

**Veredito:** CORREÇÕES NECESSÁRIAS. São dois itens obrigatórios, pequenos. Silhueta, roupa, machado, texturas e as sete ações estão
aprovados: nenhuma animação precisa ser refeita.

### Como foi conferido
Os arquivos finais foram abertos de novo no Blender: os dois `.glb` e os três `.fbx`, todos os quadros de todas as ações. Fotos próprias
em Cycles, com uma face só, como no jogo: parado de frente, costas, lados e a 52°; `attack` a 52° na cheia; `death` a 52° nas duas
versões, por vários lados; gola de perto com a cabeça virada. Godot, Unity, three.js e o site do Mixamo não foram testados.

### Inspeção do modelo
| | Cheia | Leve | `_mixamo.fbx` |
|---|---|---|---|
| Triângulos (limite) | 17 985 (18 000) | 4 980 (5 000) | 17 985 |
| Malhas; materiais; atlas | 1; 1; 2048 | 1; 1; 512 | 1; 1; 2048 |
| Ossos; influências por vértice | 58; 4 | 58; 4 | 52; 4 |
| Altura com cabelo, em T-pose | 1,771 m | 1,766 m | igual à cheia |
| Ações | 7 | 7 | nenhuma, como documentado |
| Problemas do inspetor | nenhum | nenhum | não se aplica |

`.glb` e `.fbx` têm os mesmos nomes de ação, os mesmos quadros e a mesma malha em movimento (diferença até 0,01 mm). Quadros e tempos batem com
o `animacao.md` e com o design. O `_mixamo.fbx` tem a mesma malha, a mesma gola e as mesmas texturas da cheia.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e história | ✅ | gente comum, ferramenta de trabalho, pose de quem barra uma porta; o necromante é o vilão em todos os textos |
| Âncoras do roteiro | ✅ | quase quadrado, velo com mangas enroladas, cunha do pai: as três existem e se veem |
| Leitura a 52° | ✅ | bloco creme com cabeça escura e machado para fora, nas duas versões |
| Costas e lados | ✅ | velo com mechas e volume, cinto que aperta, barra com pregas; nada solto |
| Ar de plástico | ✅ | velo, lã, couro, madeira e ferro se separam sem depender da cor |
| Lâmina | ✅ | clareia e escurece com o ângulo, o fio acende; corpo batido diferente do aço |
| `attack` | ✅ | um golpe só, arco por cima e para baixo; começa e acaba no parado (0,05 mm) e desacelera até 2 mm por quadro |
| `death` | ⚠️ | boa leitura: crava, ajoelha, senta, tomba, larga o machado. Ver "Pontos declarados" |
| Ciclos e pés | ✅ | emendas em 0,00 mm; pé no chão escorrega até 0,2 mm por quadro nas velocidades da tabela |
| Gola com a cabeça virada | ❌ | leve sem fresta; na cheia a pele atravessa o linho (correção 1) |
| Imagens batem com o arquivo | ❌ | duas antigas (correção 2). `preview`, `tpose`, `silhueta`, `rig_teste` e os nove GIFs conferem |
| Documentos entre si | ⚠️ | detalhes velhos (observações 1 a 4) |
| Licenças | ✅ | Poly Haven CC0 com autor, link e data; o resto, do estúdio |
| Dados pessoais | ✅ | nenhum caminho de máquina, endereço ou nome de modelo de IA em texto, imagem, `.glb` ou `.fbx`. Nomes reais, só os créditos das texturas e dos estudos citados |

### Pontos declarados pelo Animador
**Não bloqueiam.**
- **Coxa pela túnica, `death` 37–47:** real, mas curta. A 52° aparecem recortes escuros na barra da túnica nos quadros 36 a 41, piores no 37, vistos
  de trás e do lado direito, e um retângulo no 46, de frente. No tamanho do jogo duram um ou dois quadros e parecem sombra. Só incomoda em câmera
  lenta ou de perto.
- **Cunha 4,9 mm no velo e 12 mm de calça no quadril em repouso:** não se veem a 52°.

### Correções obrigatórias
1. **[Modelador] Na cheia, a pele do pescoço atravessa a gola de linho quando ele vira a cabeça.** `alert`, quadros 32 a 44, lado direito
   do pescoço: duas a três manchas rosadas sobre o linho, a maior de uns 26 × 17 mm; um pouco também no `attack` 13. O `comum/gola.py`
   pula esta versão (`SEM_AJUSTE`), porque só procurava fresta.
   → Recuar a pele escondida pela gola na cheia, só movendo vértices, como na leve. Na mesma passada, fechar o furo de ~7 mm na
   túnica junto da beirada direita do colete, no alto do peito, com um fiapo branco ao lado: vê-se o fundo por ele, até parado. Aplicar
   no `.glb`, no `.fbx` e no `_mixamo.fbx`.
   Conferir: `alert` 33, 38 e 40 e parado, de frente e a 60° pela direita dele, sem pele sobre o linho e sem furo.
   *Importa: médio. A 52° é um ponto rosado; de perto, aparece.*
2. **[Materiais] Duas imagens não mostram o arquivo entregue.** `vistas.png` é da fase de modelagem, com cor e relevo provisórios.
   `materiais.png` tem a leve de antes do acerto da gola.
   → Refazer `materiais.png` a partir dos `.glb` finais, depois da correção 1. Refazer ou apagar `vistas.png`, que nenhum documento cita.

### Observações menores (não bloqueiam)
1. **[Materiais] `materiais.md`:** "Limites" ainda fala de frestas no olho e na gola da leve, já fechadas. A tabela de tamanhos é de antes das
   animações: hoje são 4846 KB (`.glb`), 7498 (`.fbx`), 1172 (`_leve.glb`) e 4074 (`_leve.fbx`).
2. **[Modelador] `modelo.md`:** o desvio do machado diz "10 acima do alvo". No arquivo final, o pé do cabo está em (153, -418, 877) e a palma
   direita em (-411, -452, 1106): cerca de 105 mm para a direita dele, 120 à frente e 3 a 18 **abaixo**. O texto também chama de provisórios cor e
   relevo que já são finais.
3. **[Designer] Tiras do colete:** o design pede duas tiras de couro na frente. Não existem no modelo e não estão nos desvios. O colete lê
   bem sem elas: tirar do `design.md`, do `design.json` e dos prompts.
4. **[Props] `props.md`:** "Não conferido: dedos fechados no cabo" já foi conferido pelo Modelador e pelo Animador.
5. **[Animador] `attack` sem alvo:** se ele erra, o machado para no ar e ele empurra o vazio com o pé, do 19 ao 38. É do roteiro, mas vale uma
   linha no `animacao.md`: no erro, saltar do 19 para o 39 com mistura curta.
6. **[Modelador] Túnica, na frente:** duas faixas verticais mudam de tom com borda reta. Visível só de perto.

### Para fechar a rodada 2
Olhar a gola nos quadros da correção 1, rodar o inspetor nas duas versões, comparar o `_mixamo.fbx` com a cheia e abrir as imagens novas.
