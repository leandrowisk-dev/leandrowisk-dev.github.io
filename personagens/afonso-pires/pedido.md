# Afonso Pires, "o Pedrisco" — Pedido

Parte do pedido dos dez camponeses: [../camponeses/pedido.md](../camponeses/pedido.md).

- **Quem:** Pastor de 25 anos, pequeno e rijo, que vigia o alto e luta de longe com a funda.
- **Papel:** gente comum de Vilar do Ermo que defende a casa do necromante, o vilão.
- **Dupla:** quinta (Afonso e Sancha). Segue o estilo das anteriores.
- **Entrega:** humano realista, esqueleto Mixamo, `.glb` e `.fbx`, versão cheia (até 18 mil triângulos) e leve (até 5 mil), sete ações.

## Decisões do Diretor
- As mesmas das outras duplas (ver `../estevao-gil/pedido.md` e `../maria-afonso/pedido.md`).
- `death` termina com o corpo no chão e se lê a 52°.
- Rosto à luz sob o capuz recuado: aprovado, para não lembrar o Venâncio.
- Joelhos a 26° parado: aprovado, é a âncora dele.
- A capa pende de `Spine2`; o Animador adapta `comum/saia.py` para isso.
- Tiro sai 0,63 s depois do comando: aprovado. Pedra da mão some por escala no osso; as chaves têm de sobreviver à exportação.
- Correia da bolsa: é do Modelador, porque segue a capa (até 344 triângulos na cheia, 70 na leve).

## Log
- 2026-12-23 — Roteiro separado do grupo.
- 2026-12-23 — Designer entregou; Diretor aprovou.
- 2026-12-23 — Props entregou funda, pedra, bolsa, chocalho e faca; Diretor aprovou.
- 2026-12-24 — Modelador entregou; Diretor aprovou corpo e roupa.
- 2026-12-24 — Materiais entregues. Diretor devolveu a malha ao Modelador: a camisa fura a capa no ombro esquerdo; faixas do joelho e da canela.
- 2026-12-24 — Malha corrigida (ombro esquerdo, faixas, pálpebra da leve). Diretor testou o braço em três alturas, cheia e leve, e aprovou. Volta a Materiais para repintar.
- 2026-12-24 — Materiais refeitos na malha nova; Diretor aprovou, cheia e leve. Próximo: Animador, depois da Sancha.
- 2026-12-24 — Sete ações entregues; Diretor olhou de perto, com chão e sombra na queda, e aprovou. Segue para a rodada 1 do Revisor.
- 2026-12-24 — Rodada 1 do Revisor: duas correções de pano (barra da túnica na corrida, capuz em pé na queda). O Diretor tinha deixado passar as duas. Volta ao Animador.
- 2026-12-24 — Correções da rodada 1 prontas (túnica, capuz, correia, funda); Diretor aprovou. Rodada 2 do Revisor.
- 2026-12-24 — Rodada 2 do Revisor: aprovado. Ficha escrita. Fica para o fim: na leve, a capa corta a correia por trás no `attack` e no `hit`.
