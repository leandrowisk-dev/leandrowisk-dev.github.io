# Mécia Andrade: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade, azul = metal, sempre 0).
Sem emissão. Atlas de 2048 na cheia e 512 na leve. Malha, normais, UV, triângulos, ossos e pesos dos dois `.glb` comparados com os do modelo aprovado: diferença 0, salvo os 12 pontos da beira dos olhos da leve (ver Limites). Nos três `.fbx`, posições, UV, pesos e ossos: o mesmo.
Fotos em `materiais.png` (primeira faixa, antes e depois a 42°); ao lado da Dórdia, da Senhorinha e da Maria em `tamanho_jogo.png`. Origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `castanha` | vestido, mangas, rolos | lã grossa em sarja, fio irregular nos dois sentidos; dobras tortas com crista e sulco, que param e mudam de lado; ombro gasto; joelho puído; pó e terra na barra; costuras com ponto | fio de 2,7 mm; sulcos de ~10 mm, a cada 66 a 92 mm | 0,91 / 0,94 / 0,97 | #6C442D |
| `castanha__avesso` | avesso da saia, forro | a mesma lã, na sombra | igual | 0,93 / 0,95 / 0,96 | #342218 |
| `linho` | faixa, nó, pontas, debrum, meias | linho cru com nós de fio, ourela com pesponto, vincos ao comprido, nódoa de erva junto de cada molho | fio de 1,9 mm | 0,85 / 0,89 / 0,91 | #B5A98B |
| `linho` da touca | touca, barra, atilhos | o mesmo linho mais lavado, franzido que sai do nó, costura ao meio | fio de 1,6 mm | 0,84 / 0,87 / 0,90 | #CCC3A9 |
| `erva` | quatro molhos | haste a haste, sombra funda entre elas, cordel torcido | haste de ~3 mm | 0,78 a 0,93 | hipericão #573B1F com flor ocre; alecrim #443C22; marcela #8A7545; carqueja #6C6434 |
| `madeira` | colheres | buxo: concha clara, cabo escuro de sebo e uso | veio ao comprido | 0,30 (pega) / 0,52 (concha) | #A7916D |
| `couro` | cinto | couro escuro, gretas ao través, quina gasta | gretas de ~9 mm | 0,49 / 0,57 / 0,69 | #47321D |
| `couro` | sapatos | couro velho, bico e sola raspados, pó | manchas de ~25 mm | 0,57 / 0,76 / 0,83 | #635139 |
| `pele`, `olhos` | rosto, mãos, antebraços | rugas da testa e do canto do olho, faces coradas, sombra do queixo levantada; nós dos dedos e cotovelos curtidos, ponta dos dedos amarela de erva | | 0,60; 0,26 | #B78972 |
| `cabelo` | cabelo, sobrancelha | grisalho com risca ao meio, madeixas puxadas para trás por cima da orelha; na nuca sobem para o carrapicho; raiz pintada na testa | fio de 1,7 mm | 0,62 / 0,68 / 0,74 | #685947 |

## Leitura (luminância linear mediana do mapa de cor, provisória e final)
| | Cheia | Leve |
|---|---|---|
| Saia | 0,109 → **0,075** | 0,108 → **0,075** |
| Peito do vestido | 0,096 → **0,070** | 0,094 → **0,069** |
| Faixa | 0,427 → **0,401** | 0,423 → **0,412** |
| Touca | 0,496 → **0,547** | 0,496 → **0,574** |
| Cinto | 0,057 → **0,037** | 0,070 → **0,043** |
| Alecrim, o mais escuro dos molhos | 0,101 → **0,046** | 0,123 → **0,069** |
| Marcela, o mais claro | 0,162 → **0,186** | 0,273 → **0,245** |

**Cor do vestido vista a 42°** (píxeis castanhos da imagem; p90 = parte iluminada):
| Foto | Mediana | p90 |
|---|---|---|
| Antes, `materiais.png` primeira faixa, cheia e leve | #724C42 | #885A4D |
| Agora, mesma foto e mesma luz, cheia | #5F4033 | #714C3C |
| Agora, mesma foto e mesma luz, leve | #604134 | #724E3D |
| Agora, `tamanho_jogo.png`, frente, cheia | #664536 | #76513F |
| Agora, `tamanho_jogo.png`, frente, leve | #664537 | #775140 |
| Alvo do design | | #80503F |

O mapa é mais escuro do que a cor do design de propósito: a luz do estúdio aclara e avermelha. Com #80503F no mapa, o vestido lia-se tijolo.
A faixa está cinco vezes e meia mais clara do que o vestido (era quatro).

## Diferenças do design
| | Design | Agora | Porquê |
|---|---|---|---|
| Vestido, no mapa | #80503F | #6D442D | para se ver perto de #80503F na câmera |
| Joelho puído | #94614E | #8F6244 | menos vermelho; é mancha na cor, sem faces próprias |
| Alecrim | #756E45 | #443C22 | tem de ser o mais escuro dos quatro |
| Couro | #5A4030 | #46311C | o cinto lia-se rosado e claro contra a lã |
| Cabelo | #8F8880 | #71624E com fios claros | cinzento puro lia-se azul e frio |
| Sobrancelha | igual ao cabelo | pelo fino dentro da tira da malha, resto cor de pele | a tira inteira escura fazia-a parecer homem |

O design não pede remendo; não há nenhum.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem trama nem pesponto, com vincos, dobras e madeixas de traço mais largo e mais contraste no cabelo e na sobrancelha.

## Tamanhos (bytes)
| Arquivo | Antes | Agora |
|---|---:|---:|
| `mecia-andrade.glb` | 2 145 176 | 3 728 092 |
| `mecia-andrade.fbx` | 8 283 372 | 3 623 132 |
| `mecia-andrade_mixamo.fbx` | 8 268 252 | 3 608 076 |
| `mecia-andrade_leve.glb` | 449 872 | **501 204** |
| `mecia-andrade_leve.fbx` | 780 572 | 520 748 |

Ainda sem as ações. Em vizinhas já animadas elas somaram ~400 KB à leve; aqui sobram ~700 KB até 1,2 MB.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    mecia-andrade leve    # campos por ponto e oclusão (uma vez por malha, ~7 min)
python3 personagens/camponeses/comum/materiais.py pintar  mecia-andrade leve    # com `rapido` no fim, prova sem superamostra
python3 personagens/camponeses/comum/materiais.py aplicar mecia-andrade leve    # .glb, .fbx e, na cheia, _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/mecia-andrade/materiais.py    folhas  leve                  # depois: folhas jogo, folhas montar, fotos leve, fotos montar
```
O mesmo com `cheia`. As cores estão em `LA`, `LINHO`, `TOUCA`, `COURO`, `CABELO`, `ERVA` e nas de pele; a compressão da leve, em `QUALI`.
Para trocar uma textura de foto, mude o nome dela na chamada de `PT.pano`, `PT.linho` ou `PT.couro` (só ambientCG ou Poly Haven, CC0) e registre em `licencas.md`.
O `modelo.py` regrava os arquivos e as imagens com o atlas provisório: depois dele, rode `aplicar`.

## Limites
Da malha (só mudei o olho da leve):
- **Leve, canto do olho:** corrigido na malha (`pecas.olho_a_palpebra`, chamada pelo `modelo.py`). Era sobretudo um degrau: a beira do globo ficava vários milímetros atrás da pálpebra e, de lado ou de cima, abria uma fresta. Os 12 pontos da beira dos dois globos avançaram 8 a 13,5 mm; UV e pintura iguais. De perto fica um traço escuro fino à volta do olho e um ponto escuro no canto de baixo do olho direito, visto a 42°.
- **Leve, orelha, nariz e molhos:** facetados de perto.
- **Cheia, sobrancelha:** é uma tira saliente; a cor esconde-a de frente, mas de perto a espessura dela ainda faz sombra.

Da pintura:
- **Saia:** as dobras a mais são só pintadas e no normal; de lado, a silhueta continua a das oito pregas da malha.
- **Colheres e pontas da faixa** não deixam sombra assada na saia, porque se mexem nas ações.
- **Colheres a 64 px:** as duas conchas juntam-se numa barra clara de 3 píxeis; só a 100 px se contam duas. Falta distância entre elas, não contraste.
- **Leve, boca:** poucos pontos; de perto a cara é dura.
- Nada foi visto no Godot, com mipmaps, nem em movimento.
