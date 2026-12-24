# Guiomar Nunes, "a Tranca": revisão

## Rodada 1 — 2026-12-24

**Veredito:** CORREÇÕES NECESSÁRIAS

Falta uma coisa só: na cheia, com ela já caída, o véu afunda nas costas e deixa um retalho solto. Corpo, roupa, tampa, cutelo, chaves, texturas,
braços e as outras seis ações estão aprovados. A versão leve não tem o defeito.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 863 | 1,631 m | 64 | 4 | 2048 | 4 564 KB | nenhum |
| Leve | 4 992 | 1,628 m | 64 | 4 | 512 | 1 063 KB | nenhum |

Uma malha e um material de duas faces. `.glb` e `.fbx` iguais em repouso e nas sete ações, até 0,01 mm.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | taberneira que é a porta da casa; nada de vilã nem de soldado |
| Âncoras no corpo | ✅ | larga, véu na nuca, tampa de pipa com contas a giz, cutelo, molho de chaves |
| Silhueta e leitura a 52° | ✅ | o disco da tampa e o véu claro nas costas; só dela no grupo |
| Costas e perfil | ✅ | véu em pregas, cinto com nó, saia que cai com peso |
| Materiais | ✅ | lã, linho, madeira, ferro e pele se distinguem; nada de plástico |
| Ombro, cotovelo, punho e dedos | ✅ | parecem de gente nas sete ações |
| Punho direito a 57° no corte (`attack` 13) | ✅ | aceito: ver abaixo |
| `attack` | ✅ | empurra com a tampa no 9 e 10, abre a porta e corta por cima no 14, com passo e volta. O melhor golpe do grupo: conta quem ela é |
| `alert` | ✅ | susto no 4 e 5; cutelo apontado do 13 ao 22, tampa fechada à frente; olhar sempre no inimigo; muda bem de cima. A tampa no lugar da mão nas chaves faz sentido |
| `hit`, `idle-loop`, `walk-loop`, `run-loop` | ✅ | peso, emendas de 0,0 mm, nada furando |
| `death`, movimento | ✅ | ajoelha atrás da tampa, segura a borda, a tampa cai e ela deita o rosto nela. Tem peso e para |
| Chaves (penduradas) | ✅ | a prumo parada e andando, balançam nos golpes e param com ela; entram na saia até 3 mm nos ciclos, 7 no `attack` e, por um instante, 29 na `death` (20), sem aparecer |
| **Véu (pendurado)** | ❌ | cai certo e para, mas atravessa as costas no fim da `death`, na cheia (correção 1) |
| Tampa e cutelo | ✅ | pega firme, sem tocar no corpo; no chão, param |
| Barra da saia no chão | ✅ | não se nota: parece pano que arrasta |
| Regerar | ✅ | sequência escrita |

**O que olhei.** Folhas de perto, do quadril para cima, a 400 px, de frente, a 45° e a 52°, a cada 3 quadros: `attack`, `alert`, `hit` e `death` na cheia;
`idle-loop`, `walk-loop` e `run-loop` na leve; quadros piores do `attack`, `alert`, `hit` e `death`, perfil e costas na leve. Mais 16 fotos das mãos a 600 px. A régua `bracos.py`, lida nos `.glb`
entregues, dá os mesmos avisos do `animacao.md`.

**O punho direito.** No `attack` 13, visto do lado dela, a mão quebra em ângulo com o antebraço: é a pose mais forçada que aceitei no grupo. Fica porque o ombro e o
cotovelo levam o golpe, a mão continua fechada no cabo, e a posição dura um quadro no meio do corte; no 14, o do acerto, já parece natural. De frente e a 52° não se
nota. No `alert`, os 48° com o braço esticado leem-se como quem aponta.

### Correções obrigatórias
1. **[Animador] Na `death` da cheia, do 60 ao 80, o lado esquerdo do véu entra nas costas.** O canto afunda até 46 mm no vestido, e sobra à vista um retalho claro de uns
   5 × 12 cm, separado do resto pelo pano castanho. É a pose final, que fica na tela, e vê-se a 52° e de 45°. O `animacao.md` diz "por fora vê-se só a queda".
   Na leve, o véu assenta inteiro; no 58 da cheia, também.
   → Assentar o véu por cima das costas nesses quadros (girar ou erguer `sec_veu` como na leve), ou recuar com pesos o canto esquerdo.
   Conferir: do 58 ao 80, de cima e a 52°, o véu é uma peça só, com o canto esquerdo à vista; acertar a frase do `animacao.md`.

### Observações menores (não bloqueiam)
1. **[Animador] Leve, `attack` 21:** dois bicos do vestido, de 1 a 2 cm, furam o alto do véu. Só de costas e de perto.
2. **[Animador] `attack` 12 e 13:** se for refazer algo aqui, levar uns 15° do punho para o antebraço. Não é pedido.
3. **Textos atrasados:** `design.json`, linhas 277 e 280, e `design.md`, linhas 173 a 178 (`attack` de 54 quadros com acerto no 20; `alert` de 78, com as chaves); `modelo.md`,
   linhas 39 (cor e relevo "provisórios") e 66 ("Backface culling ligado"; o material é de duas faces); `props.md`, linhas 12 e 70 ("pintura provisória", "Não conferido": a pega e as
   chaves estão certas); `materiais.md`, linha 42 (tamanhos sem as ações).

### Para fechar a rodada 2
Correção 1 na cheia (`.glb` e `.fbx`), `death` nos GIFs, e a frase do `animacao.md`.

## Rodada 2 — 2026-12-24

**Veredito:** APROVADO

O véu fica inteiro por cima das costas e o retalho solto desapareceu. Comparei os quatro arquivos com os da rodada 1, vértice a vértice: só mudou `sec_veu`, na `death`, do 51 ao 80.

### Inspeção do modelo
Sem problemas nas duas versões: 17 863 / 4 992 triângulos, 1,631 m, 64 ossos, 4 influências; `.glb` 4 565 / 1 064 KB. `.glb` e `.fbx` iguais em todas as ações (até 0,01 mm).

### Correção da rodada 1
| `death`, véu dentro do vestido | Antes | Agora |
|---|---:|---:|
| Cheia, 64 a 80 | 107 a 119 de 489 pontos, até 46 mm | 2 de 489, debaixo da nuca |
| Leve, 60 a 80 | 16 a 32 de 176, até 40 mm | 0 |

A 52°, de frente, de lado e de trás, nas duas versões: uma peça só, com as pregas a descer da nuca. ✅

### Checklist
| Item | Status | Observação |
|---|---|---|
| Véu na `death` | ✅ | inteiro do 56 ao 80 e parado no fim |
| O resto | ✅ | sem mudança desde a rodada 1 |

### Observações menores (não bloqueiam)
1. **[Animador] O véu ficou um pouco alto.** Para não furar, afastou-se das costas: metade dele a cerca de 50 mm (eram 13), e a barra até 94 na cheia e 118 na leve. A 52° lê-se como pano grosso; de lado e
   rente ao chão, a barra parece uma tábua em balanço. Se for mexer de novo, baixar a barra até uns 30 mm.
2. **`death`, pose final:** a cabeça apoia-se no braço e na tampa: está certa.
3. As menores da rodada 1 continuam valendo; `pedido.md`, linha 8, ainda diz "sete ações".
