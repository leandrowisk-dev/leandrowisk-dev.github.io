# Janaína Lume — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-21, 1 rodada de revisão + ajustes de texto do Designer)
**Conceito:** "Um farol pequeno andando contra o vento": uma guardiã de farol de 16
anos que quer provar que dá conta sozinha e conversa com as gaivotas.

## Identidade
- **Nome:** Janaína Celeste Lume. A vila a chama de "Jana", a avó de "Lumezinha" e os
  pescadores de fora de "a menina do farol".
- **Idade:** 16 anos. Humana.
- **Origem:** Ilha do Sal Miúdo, ilha fictícia a algumas horas de barco da costa
  entre o Ceará e o Rio Grande do Norte, nos dias de hoje. A ilha vive de pesca
  artesanal, renda de bilro e rádio.
- **Papel:** zeladora interina do Farol do Sal Miúdo e protagonista de um jogo de
  aventura para todas as idades.

## Personalidade e motivação
- **Traços:** teimosa de um jeito bom, engenhosa (conserta tudo com arame e linha de
  pesca), calorosa e brincalhona, observadora, responsável demais para a idade.
- **Desejo:** manter o farol aceso sozinha até a avó voltar do tratamento no
  continente.
- **Necessidade:** aceitar ajuda e se permitir ter 16 anos.
- **Medo:** que a avó não volte, e que a ilha descubra que ela não é tão forte quanto
  finge.
- **Conflito:** a vontade de resolver tudo sozinha contra problemas que só se resolvem
  quando ela junta a vila, os pescadores e, quem sabe, as gaivotas. A gaivota
  Capitão Fiapo é sua mensageira, e a história nunca confirma se ela a entende de
  verdade.

## Visual
- **Silhueta:** triângulo em A (um sino) inclinado para a frente, contra o vento. O
  elemento marcante é a nuvem de cachos escuros soprada para o lado esquerdo dela.
  Uma pena de gaivota espeta acima do ombro.
- **Roupa:** capa de chuva amarela da avó, grande demais, com mangas dobradas em
  punhos grossos; calça corsário azul; tênis vermelhos.
- **Objetos:**
  - chave de ferro do farol no peito, num cordão vermelho;
  - lenço de renda de bilro da avó no pulso;
  - lampião de latão no quadril esquerdo;
  - bolsa de lona com bilhetes enrolados e a pena na alça, no quadril direito.

| Paleta | Hex | Uso |
|---|---|---|
| capa_ambar (dominante) | #F4B223 | Capa de chuva |
| azul_mar (secundária) | #1E6E8E | Calça, cinto, bolsa e alça |
| branco_renda (secundária) | #F5F0E1 | Lenço, gola, globo do lampião, bilhetes, pena, solas |
| vermelho_farol (acento) | #D2392B | Cordão da chave e tênis |
| pele | #A8693F | Rosto, pescoço, antebraços, mãos, canelas |
| cabelo | #3A2417 | Cabelo, olhos, sobrancelhas |
| latao | #A9782A | Corpo e tampa do lampião |
| ferro | #4A525C | Chave, alça do lampião, fivela, botões |

## Modelo 3D
- **Arquivo:** [janaina-lume.glb](janaina-lume.glb), gerado por [modelo.py](modelo.py).
- **Números:** 1,60 m de altura, 88 peças, 22 224 triângulos e cerca de 583 KB.
- **Inspetor:** a paleta bate com os materiais, sem nenhum problema apontado.
- **Silhueta de conferência:** [silhueta.png](silhueta.png).

## Arquivos
- Pedido e log: [pedido.md](pedido.md)
- Roteiro: [roteiro.md](roteiro.md)
- Design: [design.md](design.md) · [design.json](design.json)
- Prompts de imagem: [prompts-imagem.md](prompts-imagem.md)
- Modelo 3D: [janaina-lume.glb](janaina-lume.glb) · script [modelo.py](modelo.py) · notas [modelo.md](modelo.md)
- Revisão: [revisao.md](revisao.md)

## Ressalvas
- O globo do lampião não brilha no modelo. Ele usa o mesmo branco da renda, e uma
  emissão acenderia todas as peças brancas. O brilho pode ser feito no shader do jogo.
- De frente, o lampião quase não aparece no contorno. Ele aparece bem no 3/4 e de
  perfil, e isso foi aceito pelo Revisor.
