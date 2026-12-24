# Martim Peres, "o Vara" — Pedido

Parte do pedido dos dez camponeses: [../camponeses/pedido.md](../camponeses/pedido.md).

- **Quem:** Lavrador de 40 anos, magro e comprido, que cuida da mulher que já não o conhece e mantém os mortos longe com o forcado.
- **Papel:** gente comum de Vilar do Ermo que defende a casa do necromante, o vilão.
- **Dupla:** terceira (Martim e Pero, filho e pai). Segue o estilo das duas primeiras.
- **Entrega:** humano realista, esqueleto Mixamo, `.glb` e `.fbx`, versão cheia (até 18 mil triângulos) e leve (até 5 mil), sete ações.

## Decisões do Diretor
- As mesmas das outras duplas (ver `../estevao-gil/pedido.md` e `../maria-afonso/pedido.md`).
- Ferramenta comprida em `walk-loop` e `run-loop`: largura total de até 1,1 m.
- Até 8 ossos extras por pessoa.

## Log
- 2026-12-23 — Roteiro separado do grupo. Designer começa.
- 2026-12-23 — Designer entregou; Diretor aprovou e pediu que as duas mortes terminem no chão. Props começa.
- 2026-12-23 — Props entregou; Diretor aprovou. Próximo: Modelador, quando terminar a segunda dupla.
- 2026-12-23 — Modelador entregou corpo e roupa (17.973 e 4.984 triângulos); Diretor aprovou.
- 2026-12-23 — Materiais entregou; Diretor aprovou. Acerto pequeno de malha antes da animação: fechar o canto do olho.
- 2026-12-23 — Acerto de malha entregue e aprovado (`acerto.py`). Próximo: animação, depois da Maria.
- 2026-12-24 — Animador entregou as animações; Diretor aprovou todas menos a `death`: o cabo atravessa o ombro do 15 ao 25.
- 2026-12-24 — Usuário apontou o braço esquerdo torcido no `attack`. Diretor retirou a aprovação; correção com o Animador, com conferência de pose em todas as ações.
- 2026-12-24 — Revisor achou erro no código comum: o antebraço esquerdo girava ao contrário e torcia o punho. Linha corrigida; todas as ações serão resolvidas de novo.
- 2026-12-24 — Animador entregou as ações refeitas (antebraço e `alert` novos). Diretor olhou de perto e aprovou as sete principais; segue para o Revisor.
- 2026-12-24 — Revisor, rodada 1: aprovado menos a fita do pulso, que sobe e atravessa o braço. Voltou ao Animador.
- 2026-12-24 — Fita do pulso refeita; Diretor olhou de perto e aprovou. Segue para a rodada 2 do Revisor.
- 2026-12-24 — Revisor aprovou. O Diretor segurou o fechamento: no fim da `death` a cabeça fica no ar, visível com chão e sombra. Volta ao Animador.
- 2026-12-24 — Queda refeita, corpo apoiado no chão. Diretor olhou com chão e sombra e quadro a quadro e aprovou. Volta ao Revisor.
- 2026-12-24 — Rodada 3 do Revisor: aprovado. Ficha escrita.
