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
