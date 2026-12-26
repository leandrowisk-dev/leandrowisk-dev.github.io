# Diagnóstico da interface de hoje

Fotos do robô em 1280 × 592 (`f2b/celular`) e código em `projeto/interface/`. O usuário tem razão: não há desenho, há caixas.

## Os cinco erros que valem para tudo
| Erro | Prova | Correção |
|---|---|---|
| Nenhum estilo | Letra padrão da Godot, caixa preta, borda fina (`estilo.gd`: tudo é `StyleBoxFlat`) | Uma direção só, com letra, material e moldura próprios |
| O laranja diz três coisas | Aba escolhida, botão principal e Lendário são laranja | Laranja só para Lendário. Escolhido muda de forma e de luz |
| Tudo do mesmo tamanho | Nome, número e explicação quase iguais | Três tamanhos: número grande, nome médio, resto calado |
| Cada tela é outra | Bolsa em painel, Árvore com abas à esquerda, Mapa com quatro botões | Um só Livro, com as abas sempre no mesmo lugar |
| Números em frase corrida | "+23% de dano; +8% de dano (4 a 8); 2% do dano…" | Uma linha por número. A faixa só ao segurar o dedo |

## Tela por tela
| Tela | Confunde | É feio | Correção |
|---|---|---|---|
| **Luta** | Vida, mana, nível, lacaios, lugar, missão e aviso empilhados num canto; três botões de texto em cima | Círculos chapados com nome por baixo; nomes ilegíveis no celular | Vida e mana em esferas embaixo; minimapa é o botão do mapa; um Livro no lugar de Bolsa e Mapa; botão sem nome |
| **Bolsa** | A peça vestida só aparece em texto; "Se trocar…" vira parágrafo | Silhuetas chapadas; 24 quadrados pretos; herói de costas, cortado pelo painel | Herói grande de frente, peças dos dois lados, dois cartões lado a lado, peça desenhada do modelo verdadeiro |
| **Herói** | Quatro números e umas 20 linhas de uma vez, com quebra no meio | Parece planilha | Quatro números à vista; tocar neles abre o painel de atributos |
| **Árvore** | Nove abas, e duas delas saem da árvore | Caixas com nome, sem desenho de habilidade | Aba Habilidades do mesmo Livro. O desenho da árvore é de `arvore-livre.md`. A aba Builds sai |
| **Mapa** | "Casal, força 0: fácil. Quantos: ? Como lutam: ?" | Quatro botões cinza ao lado de um mapa bom | Tocar no lugar do mapa abre um cartão curto. Fortaleza, ponto de viagem, masmorra e evento, cada um com a sua forma |
| **Prêmio** | Três cartões quase iguais; poder em parágrafo | Três caixas laranja | Manter três cartões e "Ficar"; peça grande, poder com nome e uma frase |
| **Rui, Gravar** | Quatro abas, duas grades, livro e preço juntos | Metade da tela vazia, texto na outra metade | Mesma moldura da bolsa: peça à direita, poder no meio, um botão com o preço dentro |
| **Aldara, Baú** | Cada loja arruma a grade de um jeito | As mesmas caixas | A grade fica sempre à direita e o botão sempre no canto do polegar |
| **Pausa** | Continuar, Jogo novo e Opções com quase o mesmo peso | Janela solta | Some. O Livro já para o jogo; Opções é a engrenagem |
| **Começo** | Dificuldade, explicação e começar na mesma caixa | Título na letra padrão | Heróis guardados, "Continuar" grande; dificuldade só ao criar |
| **Avisos** | Conselho e chefe aparecem um por cima do outro | Frase laranja no meio da luta | Uma voz por vez, no alto; conselho fora da luta |
