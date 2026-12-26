# Vilar do Ermo: som

Tudo nasce em `sons.py`, por código: nada de fora, nenhuma licença de terceiros. O volume de cada efeito está em
`projeto/interface/sons_do_jogo.gd`; o de cada música, em `projeto/interface/musica_do_jogo.gd`.

## Música
| Estado | Quando | O que soa | Volume |
|---|---|---|---|
| Calma | Ninguém desperto por perto (vale, mosteiro, cidades) | `musica_calma` (192 s) | -6 dB |
| Luta | Alguém desperto a menos de 16 m | `musica_luta` (64 s) por cima da calma | -6 dB, e a calma a -8 |
| Chefe | Quem manda desperto a menos de 26 m | `musica_chefe` (64 s) sozinha | -5 dB |

- Sobe de estado em 0,25 s mais a mistura (luta 0,25 s, chefe 0,8 s). Só desce depois de 12 s no estado e 5 s de
  sossego, e leva 7 s a sair. Cair leva logo à calma.
- As três têm 90 por minuto e ré menor. A calma volta onde parou; a luta e o chefe entram à vez na 1ª ou na 2ª parte.
- Parado o jogo (pausa, mapa, bolsa), a música fica a metade.
- Começa com a partida a andar, depois do primeiro toque.
- Laço: cada ogg tem uma entrada, que é o fim do próprio laço. A volta é o tamanho do arquivo menos `Som.LACOS`.
  Mudou o tamanho de uma música, mude lá.

## Web
Os efeitos tocam copiados no navegador, sem atraso. A música é lida aos poucos: copiada inteira pediria mais de 100 MB.
Por isso `project.godot` pede 340 ms de folga na web: um quadro demorado não a corta. O preço é a música (e o volume
dela) responder 0,4 s depois.

## Quem fica por cima
| Prioridade | Sons | Folga sobre a música do chefe |
|---|---|---|
| Perigo e dano | `alerta`, `grito_da_linha`, `reza`, `arco`, `golpe_acerto` nele | 10 dB ou mais |
| Ações dele | `golpe_acerto`, `golpe_grave`, `campainha`, `erguer`, `colher` | 24 dB ou mais |
| Pequenos | `recusa`, `passo` | `recusa` 10 dB; `passo` fica ao nível da música, 0 a 2 dB acima |

A folga é medida no terço de oitava em que o som mais sobressai, contra os momentos fortes da música. É conta, não é ouvido.
