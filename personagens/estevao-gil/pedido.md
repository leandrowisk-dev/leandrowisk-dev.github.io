# Estêvão Gil, "o Cepo" — Pedido

Parte do pedido dos dez camponeses: [../camponeses/pedido.md](../camponeses/pedido.md).

- **Quem:** Lenhador de 30 anos que ensinou o atalho ao necromante sem saber e agora fecha o caminho com o machado. Irmão da Constança.
- **Papel:** gente comum de Vilar do Ermo que defende a casa do necromante, o vilão.
- **Dupla:** é a primeira; define o estilo dos outros oito.
- **Entrega:** humano realista, esqueleto Mixamo, `.glb` e `.fbx`, versão cheia (até 18 mil triângulos) e leve (até 5 mil), sete ações.

## Decisões do Diretor
- As duas versões são obrigatórias. A leve é a que o jogo no celular deve usar com vários na tela.
- Esforço em silhueta, caimento, contraste de material e ferramenta; rosto só não pode parecer manequim.
- Conferir de costas, de lado e por cima (~52°), além da frente. Metal conferido em luz com reflexo.
- Encaixes por região ficam separáveis no arquivo de trabalho; kits de troca só se o usuário pedir.

## Log
- 2026-12-23 — Roteirista e Designer entregaram; Diretor aprovou. Props e Modelador começam juntos.
- 2026-12-23 — Props: ferramentas e objetos prontos nas duas versões. Diretor aprovou.
- 2026-12-23 — Diretor viu o primeiro corpo: colete e machado aprovados; pediu saia da túnica mais pesada, corpo mais largo, rugas na calça e costas do velo com volume.
- 2026-12-23 — Modelador, rodada 1: cheia e leve prontas, inspetor sem problemas. Diretor aprovou o conjunto e pediu ajustes (chapéu, queda da saia, pregas da túnica, leves).
- 2026-12-23 — Modelador, rodada 2: ajustes feitos. Diretor aprovou o modelo. Materiais e Animador começam juntos.
- 2026-12-23 — Materiais: texturas finais entregues, Diretor aprovou. Frestas pequenas na gola (Constança; Estêvão leve) ficam para acerto de vértices depois da animação.
- 2026-12-23 — Animador, rodada 1: sete ações entregues. Diretor pediu correção: machado mais para trás na subida e mão fora do velo na morte.
- 2026-12-23 — Modelador: `camponeses/comum/gola.py` fecha as frestas da gola só movendo vértices. O Animador aplica ao exportar.
- 2026-12-23 — Animador, rodada 2: correções entregues, Diretor aprovou. Vai ao Revisor.
- 2026-12-23 — Revisor, rodada 1: CORREÇÕES pequenas (gola, imagens antigas, texto). Modelador e Animador corrigindo.
- 2026-12-23 — Rodada de correção da revisão: gola, queda, ossos do pano, imagens e textos. Volta ao Revisor.
- 2026-12-23 — Revisor, rodada 2: APROVADO. Diretor aprovou e fechou a ficha. Material dos `.glb` passou a ter duas faces.
- 2026-12-24 — `attack` de combate entregue; o antigo virou `work-loop`. Diretor aprovou; Revisor confere.
- 2026-12-24 — Revisor achou erro no código comum: o antebraço esquerdo girava ao contrário e torcia o punho. Linha corrigida; todas as ações serão resolvidas de novo.
- 2026-12-24 — Todas as ações resolvidas de novo; `attack`, `alert` e `death` novos. Diretor aprovou. Vai ao Revisor.
- 2026-12-24 — Ataque e alerta novos; 4ª rodada de revisão: APROVADO.
