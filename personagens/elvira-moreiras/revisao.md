# Elvira Moreiras, "a Espreita": revisão

## Rodada 1 — 2026-12-26

**Veredito:** APROVADO

Nada que bloqueie. O golpe lê-se como luta e não como varrer, nenhum braço ou punho parte, a queda tem peso e nada fica no ar. Os menores estão no fim.

### Inspeção do modelo
| | Cheia | Leve | Limite |
|---|---|---|---|
| Triângulos | 16 164 | 4 818 | 18 000 / 5 000 |
| Texturas | 2048 | 512 | 2048 / 512 |
| `.glb` | 4 775 KB | 886 KB (906 740 bytes) | leve: 1,2 MB |
| Ossos | 60 (52 Mixamo + 8 `sec_*`) | 60, os mesmos e na mesma ordem | 64 |
| Malhas / materiais | 1 / 1 opaco | 1 / 1 opaco | 1 / 1 |
| Influências por vértice | 4 | 4 | 4 |

- Inspetor sem problemas nas duas. Altura com a rodilha: 1,608 m.
- As mesmas sete ações, com os mesmos quadros, nas duas versões.
- `.fbx` reimportados no Blender: 30 quadros por segundo, sete ações, e os oito ossos que medi ficam a menos de 0,02 mm do `.glb`. O `_mixamo.fbx` tem só os 52 ossos e nenhuma ação.
- Nenhum caminho de máquina nos ficheiros da pasta.

### Golpe medido no ficheiro (igual nas duas versões, a menos de 2 cm)
| | Medido | `design.json` |
|---|---|---|
| Aviso | armada do 8 ao 16 (0,23 a 0,50 s), molho a 1,80 m de altura, atrás do ombro direito | 8–16 |
| Acerto | **20 (0,633 s)**: molho ao centro, 1,54 m à frente, 1,46 m de altura | 20, 0,633 s |
| Dano | do 19 (57 cm à direita dela) ao 21 (38 cm à esquerda) | 19–21 |
| Alcance | 1,58 m no 21 | não traz número; o `animacao.md` diz 1,58 m |

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido, roteiro e design | ✅ | Tecedeira de 42 anos, cheia de ancas, com rodilha, avental de barras e vassoura |
| `attack` | ✅ | Armada alta atrás do ombro, passo à frente e varrida à altura do peito e da cara. Punhos até 34°, sem dobra impossível; a mão esquerda solta abre para o lado, natural |
| `alert` | ✅ | Vassoura a prumo acima da cabeça e mão à boca: lê-se "chama a rua". O cabo não toca no corpo |
| `hit` | ✅ | Recuo claro, as duas mãos na vassoura. O pé esquerdo não sai do lugar; o direito dá um passo e volta |
| `death` | ✅ | Joelhos, tombo de lado e repouso no 53. No fim, a vassoura fica a 2 mm do chão, a rodilha a 0, a mão direita a 6 e a cabeça sobre o braço |
| `idle`, `walk`, `run` | ✅ | Emendas de 0,03 mm ou menos. Pés presos ao chão a 1,11 e 2,27 m/s |
| Emendas com o `idle-loop` | ✅ | `attack`, `hit`, `alert` e começo da `death`: 0,25 mm no pior ponto |
| Vassoura e rodilha | ✅ | A vassoura não atravessa braço, corpo nem roupa em nenhum quadro; a rodilha não atravessa braço nem mão ao cair |
| Pano | ⚠️ | Sem buracos no avental. Forro escuro em poucos quadros (menores 1 e 2) |
| Leitura a 64 px | ✅ | Anel claro com centro escuro, avental claro e leque da vassoura. Em cor e em cinza, não se confunde com as outras sete camponesas que pus ao lado |
| Materiais | ✅ | Lã, linho, giesta, madeira e couro distintos. A leve mantém a leitura da cheia |
| Documentos | ⚠️ | Números das ações certos; sobram trechos antigos (menores 7 a 9) |

**O que olhei.** Folhas de quadros a 42°. Leve: as sete ações em 0, 45, 90, 180, 270 e 315. Cheia: seis ações, em parte dos ângulos, e o `idle-loop` só em quadros soltos. Closes de ombro, punho e mãos nas duas.

### Correções obrigatórias
Nenhuma.

### Observações menores (não bloqueiam)
1. **[Animador]** `attack` 18–19, por trás (180), leve: forro escuro de cerca de 4 cm na barra da saia. Já aceito. No 19–20, de frente, há também um canto escuro pequeno na barra direita.
2. **[Animador]** `run-loop` 14–16, de frente, e 10–13, por trás: pontinhos do forro na barra. `death` 20–25: bicos do forro na barra ao ajoelhar; no fim, a 270, um canto escuro junto aos sapatos. Só se veem de perto.
3. **[Animador]** `death` 19–20, 0 e 45: vinco escuro de cerca de 3 cm na cinta do avental.
4. **[Animador]** `alert` 11–27: a ponta dos dedos da mão esquerda entra um pouco na cara, nas duas versões; a 45 a mão tapa boa parte do rosto. Do tamanho do jogo não se nota.
5. **[Animador]** `alert` 5–8: a mão direita abre para trocar de pega e a vassoura fica solta por um instante. Só de perto.
6. **[Materiais]** Cheia: vista pela ponta do molho, a sombra entre os tufos parece vão preto (`run-loop` e `attack`).
7. **[Designer]** `design.md`: a tabela de âncoras diz que ela recua "do 23 ao 42" (é do 26 ao 46), as contas de tela usam 17 mm por pixel (o `design.json` usa 11) e o orçamento é de 12 850 / 3 400. As variações por fator de cor e retângulo de UV já não valem: vale a máscara do `materiais.md`. `prompts-imagem.md` ainda pede câmera a 52°.
8. **[Modelador]** `modelo.md` ainda chama o atlas de "provisório" e cita quadros antigos do `attack`. O `_mixamo.fbx` tem 16 344 triângulos: é a malha de antes do corte da saia. Serve, mas convém dizê-lo.
9. **[Materiais]** `materiais.md` traz tamanhos de ficheiro antigos e "ainda sem as ações".
10. **[Diretor]** O pedido e o roteiro falam em acerto a 0,45 s; o entregue é 0,633 s. O `design.json` já está certo, e o aviso mais longo ajuda quem joga. O jogo deve usar 0,633 s.

**Não verifiquei:** Godot e Unity (não testados), mistura entre ações, molas dos `sec_*` no motor, variações de cor em movimento, os GIFs quadro a quadro e um grupo grande em cena no telemóvel. As seis vistas da cheia não foram todas abertas, mas os ossos, as ações e as medidas são iguais aos da leve.
