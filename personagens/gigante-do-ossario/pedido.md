# Gigante do Ossário — Pedido

- **Data:** 2026-12-24. Origem: encomenda do Estúdio de Jogos para Vilar do Ermo.
- **Quem:** a suprema do Venâncio Cardo: ossos arrumados que se erguem por 12 s e pisam o chão a cada 1,5 s.
- **Tamanho:** cerca de 3,5 m, com vão para se ver quem está atrás.
- **Versão leve:** até 7 730 triângulos, um material opaco. Cheia até 25 000.
- **Ações:** `spawn`, `idle-loop`, `walk-loop`, `stomp-loop`, `death`; `hit` se sobrar tempo.
- **Regras:** sem sangue, crânios só de adulto, luz verde-água só no nicho e nas juntas.

## Log
- 2026-12-24 — Design aprovado pelo Diretor, com boneco de volumes antes do modelo.
- 2026-12-26 — Boneco da forma A (arco que anda) visto. O Estúdio de Jogos pede uma forma B, com braços. O usuário escolhe entre as duas; o modelo só começa depois.
- 2026-12-26 — Forma B pronta (`conceito_b.png`, `escolha.jpg`). O Modelador, o Estúdio de Jogos e o Diretor recomendam a B. Espera a escolha do usuário.

## Se for a B
- Mão com cara de punho fechado, mais pesada do que o pé, para o aviso no alto se ler.
- Dizer a largura só de corpo e pernas: há passagens de 2,4 m; alvo até 2,2 m. A colisão é só dessa parte.
- `stomp-loop` com os punhos: direito em 0,70 s, esquerdo em 2,20 s; dano em roda de 3 m a partir de onde o punho cai (1,20 m à frente).
- Punho plantado 0,20 m mais afastado, para o contorno a 45° não virar mancha.
