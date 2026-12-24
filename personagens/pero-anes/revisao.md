# Pero Anes, "o Moinha": revisão

## Rodada 1 — 2026-12-24

**Veredito:** CORREÇÕES NECESSÁRIAS

Falta uma coisa só: na `death`, a coxa rasga a frente da camisa ao sentar. Corpo, roupa, mangual, texturas, braços e as outras seis ações principais
estão aprovados.

As pontas da touca, que não paravam depois da morte e entravam no rosto, foram refeitas pelo Animador enquanto eu revisava. Esta rodada vale para os
arquivos novos (05:18 de 24/12). Entre os dois, só as pontas da touca mudaram: o resto do corpo está igual, 0,0 mm, nas oito ações.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 913 | 1,606 m | 60 | 4 | 2048 | 4 065 KB | nenhum |
| Leve | 4 983 | 1,606 m | 60 | 4 | 512 | 1 129 KB | nenhum |

Uma malha e um material de duas faces. `.glb` e `.fbx` iguais em repouso e nas oito ações, até 0,01 mm.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | velho debulhador que defende o adro; nada de vilão nem de soldado |
| Âncoras no corpo | ✅ | pequeno, curvado, touca branca atada no queixo, camisa larga remendada, alecrim no ombro, mangual |
| Silhueta e leitura a 52° | ✅ | touca clara e o ângulo do mangual, só dele no grupo |
| Costas e perfil | ✅ | corcova, remendos e barra limpos |
| Materiais | ✅ | linho, lã, couro, madeira e pele de velho se distinguem; nada de plástico |
| Ombro, cotovelo, punho e dedos | ✅ | parecem de gente nas sete ações principais |
| `attack` | ✅ | o pau sobe por cima da cabeça e cai no 17 à altura de um homem de pé, com passo e volta à guarda. Combate, não trabalho |
| `alert` | ✅ | mangual erguido e braço esquerdo aberto barrando a passagem, do 13 ao 23; olhar sempre à frente; muda bem de cima. Cumpre o pedido |
| `hit`, `idle-loop`, `walk-loop`, `run-loop` | ✅ | peso, emendas de 0,0 mm, nada furando |
| `death`, movimento | ✅ | tenta o passo atrás, usa o cabo de bengala, senta, larga, a mão vai ao alecrim, deita. A mais bonita do grupo |
| **`death`, camisa** | ❌ | a coxa sai pela frente da camisa (correção 1) |
| Manchas claras na camisa (`attack` 24, `death` 6) | ✅ | é só luz nas faces das pregas: calça na frente da camisa, 0 cm² nos dois |
| Mangual (pendurado) | ✅ | a prumo parado e andando, cai com peso, não entra no corpo e para com ele (0,0 mm por quadro do 61 ao 80) |
| Pontas da touca (penduradas) | ✅ | a prumo parado e andando, nunca para cima fora da queda; do 75 ao 80 andam até 2,7 mm por quadro. Ver a menor 1 |
| `work-loop` | — | fora desta rodada |

**O que olhei.** Folhas de perto, do quadril para cima, a 400 px, de frente, a 45° e a 52°, a cada 3 quadros: `attack`, `alert`, `hit` e `death` na cheia;
`idle-loop`, `walk-loop` e `run-loop` na leve; quadros piores do `attack`, `alert`, `hit` e `death` na leve. Mais 12 fotos das mãos e 12 do rosto e da touca a 600 px.
A régua `bracos.py`, lida nos `.glb` entregues, dá os mesmos avisos do `animacao.md`, e nenhum é pose impossível: o ombro a 103° (`death` 20–26) é ele
pendurado no cabo com as duas mãos, e lê-se assim.

### Correções obrigatórias
1. **[Animador] Na `death`, do 17 ao 31, a coxa atravessa a frente da camisa.** Não é a lasca junto da barra: a calça escura abre um buraco no meio do pano claro,
   do lado esquerdo dele, e a barra fica solta por cima do joelho. Vê-se no jogo, a 52°, e de 45°. O `animacao.md` diz "não se vê por fora".

   | Calça na frente da camisa, cm² (pior vista) | 18 | 19 | 20 | 21 | 23 | 25 a 30 |
   |---|---:|---:|---:|---:|---:|---:|
   | Cheia, a 52° | 39 | 93 | 131 | 130 | 53 | 39 a 51 |
   | Leve, a 52° | — | 14 | — | 81 | 81 | 39 a 62 |

   É maior do que as que deixei passar na queda da Maria (81), e aqui é calça escura no meio de pano claro. Nas outras ações é 0.
   → Subir a frente da camisa com a coxa (`sec_camisa_FE` e `FD`) desde o 16, para o pano pousar em cima dela, ou deixar cair entre as pernas antes de
   os joelhos abrirem. Conferir: até 20 cm² em qualquer quadro, de −50° a 50°, a 10° e a 52°, nas duas versões; acertar a frase do `animacao.md`.

### Observações menores (não bloqueiam)
1. **Pontas da touca:** no `attack` 14–18 encostam no queixo (até 16 mm) e na `death` 22–32 e 71–80 entram na manga (até 30). É o que o texto diz; de perto parecem
   pano amassado contra o braço. Pode ficar.
2. **[Animador] `death`, 67 a 80:** três pontos escuros de cerca de 1 cm na dobra da manga esquerda, no corpo já parado. Só de perto.
3. **[Animador] `death`, 40 a 60:** calça na frente da camisa até 78 cm² (56), visto do lado direito dele e de baixo. Se a correção 1 mexer na barra, vale olhar.
4. **Textos atrasados:** `design.json`, linha 285, e `design.md`, linhas 189 a 206 (`attack` de 62 quadros que bate no chão); `pedido.md` ("sete ações"); `modelo.md`, linhas 42 (cor e
   relevo "provisórios") e 68 ("Backface culling ligado"; o material é de duas faces); `props.md`, linha 86 ("Não conferido": a pega e o alecrim estão certos); `materiais.md`,
   linha 43 (tamanhos de antes das ações).

### Para fechar a rodada 2
Correção 1 nos quatro arquivos com ações, `death` nos GIFs, e a frase do `animacao.md`.
