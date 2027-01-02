# Peso da página

Medido no Vilar do Ermo em 02/01/2027. Página de **48,8 para 36,4 MB**, com as mesmas coisas lá dentro.
Megas da página = o que se baixa: o texto dos pedaços pesa 23% mais do que os bytes que leva.

## Onde estava o peso (MB da página)
| O quê | Antes | Depois |
|---|---|---|
| Motor da Godot | 12,4 | 8,5 |
| Modelos: malhas, poses e as imagens deles | 15,0 | 10,8 |
| Imagens da interface, do chão e das folhas | 11,5 | 8,9 |
| Sons e música | 3,9 | 3,7 |
| Gente em multidão | 2,9 | 2,6 |
| Código, dados e letras | 2,6 | 1,5 |
| A página e quem abre o Brotli | 0,3 | 0,4 |

Cada tipo foi comprimido à parte.

## O que se fez
| Mudança | Página | Custa qualidade? | Serve para |
|---|---|---|---|
| Brotli em vez de gzip (`web/brotli.c`, `web/index.html`) | -8,6 (motor 3,9, jogo 4,7) | não | todos os jogos |
| Recursos e scripts que a Godot já comprimira, um a um, vão por comprimir para dentro do Brotli (`exportar.soltar`) | -1,3 | não | todos os jogos |
| Imagens sem perda que não precisavam de o ser, e ecrãs inteiros sem degraus (mipmaps) | -1,4 | não se vê | `.import` do jogo |
| `webp_compression`: método 6 e fator 100 em `project.godot` | -0,6 | não (mesma qualidade pedida) | já no projeto-base |
| Ícones do APK fora da página | -0,5 | não | `exclude_filter` da predefinição Web |

Abrir não ficou mais lento: o Brotli custa 0,4 s num processador quatro vezes mais lento do que o daqui, e a 30 Mbps poupam-se
2,2 s de espera (17,2 contra 15,0 até "Abrindo…"). Memória a abrir: 20 MB para o descompressor, e cada pedaço solta-se logo.
Com o jogo aberto, o pacote ocupa mais 3 MB de memória comum (os scripts vão abertos). Na de vídeo, nada sobe.

## Regras para o que vier
- Comprimir coisa a coisa dentro do pacote estraga a compressão do todo. Recursos com `FLAG_COMPRESS` e scripts: `soltar` trata deles.
- Imagem nova da interface: `compress/mode=1`, `lossy_quality=0.92`. Sem perda só para dados (`*_quem.png`) e brilhos lisos pequenos.
- Mipmaps são um terço da imagem, na página e na placa. Fundo que enche o ecrã não precisa deles; folha de peças desenhada pequena precisa.
- Mudou `webp_compression`? `testar.importar` apaga as imagens importadas e refá-las (selo em `.godot/webp.txt`).
- Exportar demora mais 1 a 2 minutos, do Brotli. O do motor fica guardado em `saida/apertadas/`.

## O que não valeu
- **Tirar chaves de animação:** só 8% das chaves sobram dentro de 0,09 grau. Daria perto de 0,1 MB.
- **Pôr os arquivos do pacote por ordem de tipo:** 0,2 MB pior do que a ordem da Godot.
- **xz:** só mais 0,3 MB fora no motor e nada no jogo, e pede um descompressor mais pesado (velocidade não medida).
- **Coisas sem uso:** quase nada. Testes e `addons/` já ficavam de fora, e todas as ações dos modelos são citadas no jogo.
- **Compilar a Godot sem os módulos que não usamos:** não se fez. O `.wasm` é o oficial (39,5 MB abertos: 34,5 de código e 4,7 de
  dados). Traz física e navegação 2D, letras de escrita complexa, rede e realidade aumentada, e deve ser a maior poupança que resta. Mas pede
  o Emscripten, mais disco do que os 3 GB livres aqui, e um motor guardado fora do git teria de ser compilado em cada sessão nova.
- **Letras com acento no texto dos pedaços:** 5 bytes em 3 sinais, em vez de 13 bits em 2 letras, dariam perto de 0,9 MB. Não se fez:
  falta saber se o host entrega esses sinais tal e qual.

## Medir outra vez
Tamanho de cada coisa: o índice do `.pck` lê-se como em `exportar.soltar`; comprima cada tipo à parte com `node estudio-jogos/web/apertar.js`.
