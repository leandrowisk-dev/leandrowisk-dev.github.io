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
