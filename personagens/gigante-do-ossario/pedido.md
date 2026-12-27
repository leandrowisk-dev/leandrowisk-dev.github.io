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
- 2026-12-26 — **O usuário recusou as duas formas:** "Eu não gostei do design do gole de ossos". A, B e o design antigo foram para `recusados/`. Começa concept art nova, do zero, com três propostas.

## Concept art nova: o que vale para as três
- Cabeça e olhos sempre visíveis. Lê-se esqueleto e ameaça à primeira vista.
- Poucos ossos GRANDES e legíveis. Nada de tubo coberto de ossinhos, nem crânios em fila.
- Vãos entre os ossos dos membros. Mãos e pés que se reconhecem.
- Sem sangue; verde-água só na luz da magia.
- Cerca de 3,5 m; corpo e pernas até 2,2 m de largura; golpe com o punho no chão; legível pequeno, na câmera de 42°.
- O vão para passar por baixo deixou de ser obrigatório.
- Modelo só depois da escolha do usuário.

### Propostas
1. **Colosso de costelas:** bruto curvado, caixa torácica enorme e aberta com a luz presa dentro, crânio grande e baixo entre os ombros, braços compridos com garras.
2. **Besta de ossos:** crânio de animal com chifres, corpo pesado apoiado nos punhos, espinha com pontas.
3. **Rei dos mortos:** gigante de pé, feito de esqueletos entrelaçados, restos de mortalha, coroa de costelas.

## Escolha do usuário (2026-12-26): a 2, Besta de Ossos
"2". O modelo tem de ficar igual a `conceitos/proposta_2.png` (também `conceitos/besta_frente_e_jogo.jpg`): crânio de auroque com chifres largos, crista de cinco pontas em leque, peito fundo, punhos de gorila, ancas baixas, argola e corrente, corda no pescoço, mortalha rasgada na garupa.
Medidas do desenho: 3,62 m com a crista, 3,26 m de largura, 2,00 m de corpo e pernas, 4,1 m de fundo.
Nome na tela: "Besta do Ossário". No jogo é aliada, não empurra ninguém e só bate em paredes (círculo de 1,0 m debaixo dos ombros).
As propostas 1 e 3 ficam guardadas em `conceitos/`; não se desenvolvem.

## Design aprovado pelo Diretor (2026-12-26)
`design.md` e `design.json`. Um acréscimo: osso `olhos` (filho de `cabeca`, 41 no total) que leva os discos acesos; encolhe a quase zero na `death` e cresce no `spawn`, para os olhos apagarem mesmo que o jogo não mexa na emissão. Modelador começa por um boneco de volumes ao lado da imagem escolhida.

## Modelo aprovado pelo Diretor (2026-12-27)
Cheia 24 449 triângulos, leve 7 711; fiel ao desenho. Aceito, e vale para o Animador no lugar do `design.md`: lados da crista como na imagem; punho no alto em (±1,90; 0; 3,35); queda do punho por x 1,34; monte da `death` com um chifre até 1,21 m. Estúdio de jogos: círculo de 1,0 m é raio; onda no centro da roda, pó no punho; o jogo também baixa a emissão nos primeiros 0,27 s da `death`.

## Materiais aprovados pelo Diretor (2026-12-27)
Cor e acabamento iguais ao desenho nas duas versões. Facetas da leve e peito vazado aceites: não se notam na câmera do jogo.

## Animações aprovadas pelo Diretor (2026-12-27)
Seis ações. Vistas em grande: soco com o corpo todo, nascer e desfazer-se convincentes. Aceites: cruzamentos curtos de ossos por baixo do corpo e no monte; aviso com o punho em x ±1,80. Segue para o Revisor.

## Aprovada pelo Diretor (2026-12-27)
Corrente refeita (sem saltos), sacudidela do `spawn` mais pesada, documentos acertados. Entregue ao Estúdio de Jogos.
