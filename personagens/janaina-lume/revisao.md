# Janaína Lume — Revisão

## Rodada 1 — 2026-12-21

**Veredito:** APROVADO

### Inspeção do modelo
`python3 estudio/inspecionar_glb.py personagens/janaina-lume`:

| Item | Valor |
|---|---|
| Altura | 1,613 m pela caixa envolvente (alvo 1,60 m, +0,8%, dentro da tolerância); pelos vértices, z de 0,000 a 1,604 m |
| Largura × profundidade | 0,862 m × 0,516 m |
| Triângulos | 22 224 (limite 60 000) |
| Malhas | 88 |
| Tamanho | 582,9 KB |
| Materiais | `azul_mar` #1E6E8E, `branco_renda` #F5F0E1, `cabelo` #3A2417, `capa_ambar` #F4B223, `ferro` #4A525C, `latao` #A9782A, `pele` #A8693F, `vermelho_farol` #D2392B: as 8 cores da paleta, com os mesmos nomes e hex |
| Problemas | `[]` |

Conferências extras do Revisor, feitas com o GLB importado no bpy, com renders de frente, dos dois perfis e de costas e com um teste de interseção BVH entre todas as malhas (arquivos só no scratchpad, fora do repositório):
- **Medidas batem com o design:** cabelo sai 0,224 m além da cabeça (x máx. 0,349 m); a barra da capa vai de x −0,230 a +0,290 (0,52 m de diâmetro, centro +3 cm), em z 0,496 m (0,31H); ombros da capa com 0,38 m; chave de z 1,042 a 1,177 m (13,5 cm, centro ≈ 0,70H); pena com ponta em z 1,342 m, acima do ombro (≈ 1,22 m); lampião com ≈ 20 cm, contando a alça.
- **Nada atravessa o que não deveria:** lampião e bolsa não tocam a saia (folgas de ≈ 1 a 3 cm), a bolsa não toca mangas nem mãos e a chave fica à frente da alça (y −0,192 contra −0,163). Todas as interseções encontradas são encaixes declarados no `modelo.md` (cordão no pescoço, gancho no cinto, canela no tênis etc.).
- **Nada flutua:** o lampião está preso ao cinto pelo gancho, a bolsa pela alça, a pena pela alça, a chave pelo cordão e as pontas do lenço pelo toro do pulso.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido → todos: tom, papel, público, restrições | ✅ | Protagonista calorosa e aventureira, classificação livre, paleta clara sem nada sombrio. Roteiro, design e modelo entregam o mesmo personagem. |
| Roteiro: dados básicos consistentes | ✅ | 16 anos, Ilha do Sal Miúdo, Dona Celeste, Seu Tonho, Duda e o ritmo "oito lampejos" coerentes do começo ao fim. A supervisão adulta está explícita. |
| Roteiro: motivação, medo e conflito ligados à história | ✅ | O desejo (dar conta sozinha) contra a necessidade (aceitar ajuda) aparece no conflito (vila, pescadores e gaivotas) e na fala de exemplo. |
| Roteiro → Design: as 7 âncoras resolvidas | ✅ | A tabela de âncoras cobre as 7: capa, chave, lenço, lampião, bolsa com pena, vento/inclinação e paleta. |
| Roteiro → Design: idade, época, cultura, ofício, clima | ✅ | Capa de chuva da avó, calça corsário, tênis de lona, renda de bilro e lona de vela de jangada combinam com o litoral nordestino atual, ventoso e de sol forte. |
| Roteiro → Design: paleta e silhueta × personalidade | ✅ | O triângulo âmbar lembra o farol. A inclinação e o cabelo soprado mostram a menina "contra o vento". |
| design.md ↔ design.json: paleta, peças, altura | ✅ | 8 cores idênticas, 1,60 m, 29 peças (18 obrigatórias). Toda peça usa uma chave da paleta. |
| design.json: proporções internas | ⚠️ | `cabecas_de_altura: 5.5` não fecha com os marcos: do queixo (0,81) ao topo da cabeça (0,975) dá 0,165H, ou seja ≈ 6,1 cabeças (≈ 5,2 contando o cabelo). Ver observações. |
| Design → Prompts: cores, peças, idade, silhueta | ✅ | Os 8 hex se repetem com o mesmo nome. 16 anos, lenço no pulso direito, lampião no quadril esquerdo, bolsa no direito e cabelo "blown to her left" são consistentes. Nenhum prompt contradiz roteiro ou design. |
| Design → Prompts: comprimento da capa | ⚠️ | Os prompts dizem "knee-length" e o design.md alterna entre "logo acima do joelho" e "até o joelho" (tabela de âncoras). Diferença pequena. |
| Design → Modelo: inspetor (paleta = materiais, altura, triângulos) | ✅ | Sem problemas. |
| Design → Modelo: peças obrigatórias existem e aparecem no preview | ✅ | As 18 obrigatórias existem com os nomes esperados e aparecem no `preview.png`. O lenço aparece só como o toro branco no pulso direito, e as pontas leem melhor de perfil. |
| Design → Modelo: elemento marcante na silhueta | ✅ | A nuvem de cachos sai claramente para +X, só de um lado. A pena forma o espinho acima do ombro esquerdo. |
| Design → Modelo: lampião × bolsa na silhueta frontal | ⚠️ | Aparecem só como pequenas saliências entre a saia e os braços. Ver a dúvida 1 abaixo. |
| Design → Modelo: proporções | ✅ | O modelo segue à risca os `marcos_altura_fracao_H`. A divergência de "cabeças" vem do design, não do modelo. |
| Design → Modelo: defeitos visíveis | ✅ | Nenhuma peça flutua, atravessa o corpo ou sai da câmera. A assimetria é toda intencional (vento). |
| Cabelo "nunca arrumado" | ⚠️ | De frente e de costas, lê como nuvem soprada. No 3/4 do `preview.png`, as esferas em fileiras regulares lembram um coque trançado arrumado. É questão de gosto e não bloqueia. |
| Globo do lampião sem emissão | ✅ | Aceitável: o design diz "pode ter emissão fraca", ou seja, é opcional. Um material extra emissivo quebraria a regra "paleta = materiais" do inspetor, e emitir no `branco_renda` acenderia lenço, pena, bilhetes, gola e sola juntos. O brilho fica para o shader do jogo ou para a animação "lampião aceso". |

### Avaliação das dúvidas do Modelador
1. **Lampião fora do contorno da saia na vista frontal (abrir os braços para ~32° ou subir o lampião).** **Não exige correção.** O checklist pede que o *elemento marcante* apareça na silhueta, e ele aparece. O cabelo e a pena já garantem a assimetria frontal, e o lampião lê muito bem no `preview.png` (3/4) e no perfil esquerdo. O conflito nasce no design: A-pose de 25° com os punhos dobrados na altura do quadril, e ao mesmo tempo o texto "lampião × bolsa garantem a leitura em silhueta.png". Se alguém tiver de mexer, quem decide é o **Designer**, ajustando a frase em `design.md` (seção "Pose") e não o modelo. Os 25° devem ser mantidos.
2. **Pontas do lenço "sopradas para +X" a partir do pulso −X.** **Não exige correção no modelo.** A interpretação do Modelador (+X e para trás, +Y) é a correta, porque bate com o vento "vindo da frente-direita" do campo `silhueta.assimetria` do `design.json` (as pontas ficam em y +0,025 a +0,161). O texto do design é que ficou ambíguo. O esclarecimento cabe ao **Designer** e não bloqueia.

### Correções
Nenhuma correção bloqueante.

### Observações menores (não bloqueiam)
- **[Designer]** Harmonizar proporções no `design.json` e no `design.md`: ou `cabecas_de_altura` passa a ≈ 6 (e "≈ 18%" na nota de `cabeca` vira "≈ 16,5%"), ou `queixo` desce para ≈ 0,795 para fechar as 5,5 cabeças. O "5.5 heads tall" dos prompts 2, 3 e 6 deve acompanhar a decisão.
- **[Designer]** Na nota de `lenco_renda` (`design.json`) e na seção "Silhueta" do `design.md`, trocar "sopradas para +X" por "sopradas para +X e para trás (+Y), a favor do vento que vem da frente-direita", para registrar o que o modelo já faz.
- **[Designer]** Na seção "Pose" do `design.md`, registrar que, com A-pose de 25°, lampião e bolsa leem na vista 3/4 e de perfil, e que a assimetria frontal fica com o cabelo e a pena.
- **[Designer]** Unificar o comprimento da capa: "logo acima do joelho" no `design.md`, incluindo a tabela de âncoras, que hoje diz "até o joelho", e "just above the knee" nos prompts, que hoje dizem "knee-length".
- **[Modelador]** Opcional, de gosto: no 3/4 o cabelo parece um coque arrumado. Variar mais o tamanho e a altura dos `cabelo_cacho_*` do lado +X, ou soltar 1 ou 2 cachos menores mais para fora e para cima, reforçaria o "nunca arrumado" sem mudar a silhueta.
- **[Modelador]** O `modelo.md` diz "O pescoço e os ombros do corpo dela não foram modelados", mas existe o objeto `pescoco`. Ajustar a frase para "os ombros do corpo dela não foram modelados; o pescoço aparece só entre a gola e a cabeça".
- **[Modelador]** Detalhes desprezíveis: `capa_botoes_3` encosta no cinto, a bolsa fica ≈ 3 cm afastada da saia (pendurada pela alça, plausível) e as solas sobram poucos milímetros em volta do tênis. Nada a fazer, a menos que haja nova rodada por outro motivo.
