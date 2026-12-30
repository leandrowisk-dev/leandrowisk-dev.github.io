# Estúdio de Jogos fechado em 2026-12-27

**Reaberto pelo usuário em 2026-12-30.** Os dois trabalhos abaixo foram retomados; o resto fica como registo.

O usuário pediu: "Fecha o estúdio de jogos e deixe somente o de personagem até eu pedir pra reabrir". Só ele reabre.

**No ar:** a versão com hordas, elites, equilíbrio e as Covas dos Roçadores com o visual novo. 637 testes, 0 falhas.

## Dois trabalhos parados a meio
Nenhum foi revisto nem testado. Não estão no jogo. Aplicar com `git am <arquivo>` num ramo que saia do principal.

| Arquivo | O que tem | O que falta |
|---|---|---|
| `arvore-livre.patch` | Dados da árvore (`arvore_livre.json`), simulador e conferência com hordas de 14, 24 e 40 | Fechar as contas (pior combinação até 150%), documento, dados para o jogo, lista para o Programador. As medidas guardadas ficaram de fora: refazer com `livro/livre.py --guarda` |
| `leveza.patch` | Primeiro commit: nitidez 3D que se ajusta sozinha, escolha e quadros por segundo nas Opções. Segundo: imagens comprimidas na placa (Basis Universal), por provar | Medir memória, página e aspeto; inimigos longe a pensar menos; poupar 20 mil triângulos; bateria completa |

## Ordem ao reabrir
1. `leveza`: libertar memória de vídeo (Covas com 40 vivos: 163,5 MB de 165).
2. Árvore livre: contas, depois Programador.
3. Visual novo no resto do vale, com as correções escritas em `../d4/mapa.md`.
4. Etapa 4: Besta do Ossário e `ult_ossuary`, já entregues pelo Estúdio de Personagens (`../../plano-conjunto.md`).
