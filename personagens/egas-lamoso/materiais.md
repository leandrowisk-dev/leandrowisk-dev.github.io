# Egas Lamoso: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade, azul = metal).
Sem emissão. Atlas de 2048 na cheia e 512 na leve. Malha, UV, ossos, pesos e nomes comparados com os arquivos do modelo aprovado: diferença 0.
Fotos em `materiais.png`; a primeira faixa é o antes e depois a 52°, a segunda são os 64 px ao lado do Soeiro e da Dórdia. Origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `vinho` | garnacha e mangas | lã pisoada: pelo penteado para baixo, sarja que só volta onde o uso comeu o pelo (ventre, alto das pregas, roçado da corrente); fundo da prega na cor; pó e lama só junto da barra | fio de 2,1 mm; lama até ~25 mm, pó até ~80 | 0,85 / 0,91 / 0,94 | #5E2333 |
| `vinho__avesso` | avesso da saia, versos | a mesma lã, na sombra | igual | 0,87 / 0,91 / 0,94 | #2A1018 |
| `forro` | fita da barra e das mangas, forro | lã clara de fio grosso: chuleio junto do vinho, segunda costura a meio, emendas; suja na barra e na ponta da folha | fio de 4,4 mm; ponto a cada 11 e a cada 14 | 0,94 / 0,96 / 0,98 | #968565 |
| `estanho` | corrente, medalha, botões | batido, fundo do relevo com sebo, moldura gasta, medalha polida do polegar | batida de 8 mm | 0,46 / 0,55 / 0,66 (metal 0,91) | #8D897E |
| `madeira` | haste | freixo oleado, veio ao comprido, pega mais lisa; riscas em lâmina de estanho baço, com beira escura e um cravinho por face | veio de ~4,6 mm; riscas de 40 e de 6 | 0,33 / 0,49 / 0,57 | #7D6A4A |
| `ferro` | ponta, cabeça, corrente, cinta | martelado, casca escura; cravos na frente da cinta, pintados com relevo | batida de ~11 mm | 0,51 / 0,59 / 0,65 (metal 0,95) | #55514C |
| `pedra` | pedra | granito em três tons, lustro na volta de cima | grão de 2 a 4 mm; 13 a 16 na leve | 0,60 / 0,86 / 0,86 | #7E7C76 |
| `pedra__raspada` | fundo da pedra | mais clara, riscos paralelos de cinzel | a cada 9 mm; 18 na leve | 0,95 | #C9C7BD |
| `cota` | antebraço, gola, meias | sarja cinza; punho dobrado e pespontado, cotovelo coçado, abertura dos botões | fio de 1,9 mm | 0,91 / 0,94 / 0,96 | #4E4740 |
| `cota__sapato` | sapatos | couro engraxado, pó na sola | grão de 0,6 mm | 0,44 / 0,55 / 0,82 | #4A3F37 |
| `cabelo` | cabelo, barba, sobrancelha | fios da testa para a nuca, pela posição e não pela UV; têmpora e queixo mais brancos | fio de 1,7 mm | 0,67 / 0,74 / 0,75 | #655F57 |
| `pele`, `olhos` | cabeça, mãos | poro, rugas da testa, papo, face corada, barba que se desfaz na pele | poro de ~3 mm | 0,59; 0,26 | #A67B60 |

## A garnacha, antes e depois (render a 52°, só os pontos da garnacha)
| | Matiz mediano (p10 a p90) | Entre 338° e 350° | Cor mediana | Luminância mediana (p90) | Fundo |
|---|---|---:|---|---|---:|
| Cheia, antes | 343,8° (335,5 a 346,9) | 77% | #794352 | 0,087 (0,127) | 0,027 |
| **Cheia, depois** | **346,8° (340,7 a 350,3)** | **87%** | **#61343E** | **0,054 (0,075)** | 0,027 |
| Leve, antes | 343,8° (335,4 a 346,9) | 78% | #794352 | 0,087 (0,124) | 0,027 |
| **Leve, depois** | **346,7° (340,5 a 350,2)** | **87%** | **#61343F** | **0,054 (0,075)** | 0,027 |

Luz do `modelo.py`. O que tirou o rosa foi a claridade, que caiu 38%, e o matiz 3° mais quente; a saturação ficou em 0,46. O bloco tem o dobro da luminância do fundo e a
fita clara fecha-lhe o contorno.

## Diferenças do design
- **Vinho #602333**, crista #753142, vale #33101C (design #93455A, #B0647A, #4B202E): com a luz do estúdio o tom do design lê-se rosa.
- **Forro de lã clara cosida**, e não caracol de cordeiro: pedido do Diretor.
- **Estanho #99958A**, rugosidade 0,55 (design #B9B8B2 e 0,40): estourava em branco. O arco continua a ser a parte clara do peito.
- **Haste de freixo #806441** (design #8A6238), menos laranja. **Riscas #B4AFA2** (design #C6C2B4).

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem trama nem pesponto fino; grão da pedra e riscos de cinzel maiores; cravos e botões pintados, porque ali não têm malha.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---:|---:|
| `egas-lamoso.glb` | 2369 | 4105 |
| `egas-lamoso.fbx` | 10088 | 4223 |
| `egas-lamoso_mixamo.fbx` | 10064 | 4199 |
| `egas-lamoso_leve.glb` | 463 | 508 |
| `egas-lamoso_leve.fbx` | 887 | 563 |

Ainda sem as ações. Na leve sobram ~690 KB para elas até ao teto de 1,2 MB.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    egas-lamoso cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  egas-lamoso cheia   # grava as imagens
python3 personagens/camponeses/comum/materiais.py aplicar egas-lamoso cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. As cores estão em `VINHO`, `CLARO`, `CINZA` e `METAIS`, no `materiais.py` daqui. O `modelo.py` regrava os arquivos com o
atlas provisório: depois dele, rode `aplicar`. No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem tudo do `.glb`.

## Limites
- **Riscas:** clareadas pelo Diretor (`METAIS["estanho"]["risca"]` = `#B4AFA2`) para se lerem na câmera do jogo; a 64 px viram só um pontilhado. As imagens de conferência são de antes desse acerto.
- **Leve, pedra:** a UV da volta de cima é esticada e o grão sai em traço curto, não em ponto.
- **Leve, medalha:** a balança é uma mancha (já constava do modelo). **Leve, fita:** o chuleio vira sombra mole.
- **Emenda do peito:** a junção das duas malhas do tronco ainda mostra um risco fino entre a corrente; numa prega da barra há um degrau de sombra. São da malha.
- **Costas:** com a contraluz fria a lã puxa um pouco para o roxo, sem sair do vinho.
- **`rig_teste.png`** ainda tem o atlas provisório: sai do `modelo.py`.
