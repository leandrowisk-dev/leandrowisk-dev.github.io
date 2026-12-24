# Soeiro Nogueira: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade,
azul = metal, sempre 0 nele). Atlas de 2048 na cheia e 512 na leve. Malha, UV, ossos e pesos são os do modelo aprovado: comparados
número a número com os `.glb` anteriores, diferença 0. Fotos em `materiais.png` (pose parada, com os mesmos mapas do `.glb`); a última
faixa põe-no ao lado do Martim, a 52° e a 64 px. Origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa final da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `couro_cru` | capa | pele grossa: poro, ruga, cicatriz, mancha de água, sebo escuro e liso, dobra de fio gasto, pó de cal | poro de 3,4 mm; ruga de 8 a 13; mancha de 65 a 170 | 0,42 / 0,72 / 0,84 | #968367; beira #C1AE8E |
| `couro_cru__almofada` | almofada | o mesmo couro, com mais sebo; gomos, pesponto afundado 2; calha da vara brunida | 44 pontos em volta | 0,42 / 0,61 / 0,75 | #8D7454 |
| `couro_cru__avesso` | avesso da capa | camurça felpuda, sem poro | pelo de 2,6 mm | 0,93 | #7C6849 |
| `pedra` | túnica, mangas | sarja de lã preta e branca fiada junta; ombro esquerdo e cotovelos desbotados; cal na barra, no punho e na coxa onde limpa a mão | fio de 1,8 mm | 0,93 / 0,95 / 0,97 | #6B6458 |
| `pedra__gola` | gola | tafetá fino, suado na dobra | fio de 1,1 mm | 0,91 / 0,93 / 0,94 | #7A7061 |
| `feltro__calca` | calça | lã aberta em mescla; joelho direito mais liso | fio de 2,8 mm | 0,95 | #51473E |
| `corda` | corda | três pernas torcidas, fios, cânhamo solto, cal junto ao sulco | crista a cada 34 mm, fundo de 5 | 0,65 / 0,87 / 0,93 | #5F4E3B |
| `feltro` | chapéu | pelo sem direção; sol no alto, suor no pé da copa, aresta e corte claros | pelo de 2 a 5 mm | 0,89 / 0,95 / 0,96 | #42382F |
| `couro`, `couro__cal` | botas, tiras, cinto | couro engraxado; véu de cal até ~160 de alto, crosta gretada na sola e no bico | placa de 12 mm; ilha de 25 a 75 | 0,52 / 0,78 / 0,96 | bota #7E6E5D |
| `madeira` | vara | veio, linha da água, pega polida (pintor de Props) | veio de 0,4 a 4 mm | 0,38 / 0,64 / 0,76 | #75634C |
| `tijolo` | pano da vara | trama fina, bainha com pesponto cru, metade de baixo desbotada (pintor de Props) | fio de 1,2 mm | 0,90 | #AF5636 |
| `pele`, `olhos`, `cabelo` | cabeça, mãos, cabelo, barba | poro, sol abaixo da aba, cal nos dedos; barba pelo a pelo, mais cinza no queixo | poro de ~1 mm | 0,58; 0,26; 0,67 a 0,80 | #9E694A; #52483F |

Densidade na cheia, em pontos por mm: rosto 1,4; mãos e almofada 1,0; capa 0,9; túnica, corda e chapéu 0,7; botas 0,7; calça 0,5.

## O que corrigiu
- **Capa:** lia lã rosada. Agora há troca de brilho (sebo liso contra couro seco e fosco), dobra com fio claro e tom puxado do rosa para o ocre-cinza.
- **Corda:** as cristas estavam a 15 mm e a leve só apanhava pontos. Uma volta de perna mede agora 102 mm (3 diâmetros), nas duas versões.
- **Pano da vara, leve:** a fila de pontos claros era o pesponto de 1 mm. Sai da leve; a bainha fica como sombra.
- **Chapéu:** o riscado vinha da grelha do ruído, alinhada com a aba. O feltro novo usa ruído girado, manchas largas e pelo sem direção.
- **Botas:** a cal segue uma regra (sola e bico cheios, peito do pé e ruga gastos), em ilhas largas, e não um malhado igual em toda a parte.

## Diferenças do design
- Couro cru com base em #AC9470, e não #B39272: na luz quente o tom do design voltava a sair rosado.
- Pedra com base em #696257, e não #7F7A70: mais escura para a capa mandar vista de cima, e mais quente, porque a contraluz fria a levava para o verde-água.
- Passo da corda: o design pede 46. Aqui a crista repete a cada 34 e a volta inteira mede 102.
- Sem remendos: o design não os tem. O desgaste é desbotado, cotovelo ralo e cal.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem poro, fio nem pesponto (virariam pontos); rugas e dobras mais largas; couro um tom abaixo;
sulco da corda mais largo e fundo; buço pintado, porque a leve não o tem em malha.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---|---|
| `soeiro-nogueira.glb` | 2564 | 4640 |
| `soeiro-nogueira.fbx` | 10438 | 4610 |
| `soeiro-nogueira_mixamo.fbx` | 10414 | 4585 |
| `soeiro-nogueira_leve.glb` | 445 | 487 |
| `soeiro-nogueira_leve.fbx` | 900 | 531 |

Ainda sem as ações. Na leve sobram ~700 KB para elas até ao teto de 1,2 MB (as do Martim somaram 635); por isso o JPEG da leve é um pouco mais
comprimido que o dos outros (`QUALI`).

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    soeiro-nogueira cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  soeiro-nogueira cheia   # grava as cinco imagens
python3 personagens/camponeses/comum/materiais.py aplicar soeiro-nogueira cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/camponeses/comum/materiais.py trocar  <pasta de mapas> <arquivo .glb ou .fbx> ...
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. Onde cada coisa vai: `soeiro-nogueira/materiais.py`; as cores estão em `CRU`
(couro cru), `PEDRA` (túnica) e `CAL`. O `modelo.py` regrava os arquivos com o atlas provisório: depois dele, rode `aplicar`.
No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem o ORM do `.glb` direto.

**Mudou em `comum/`** (o padrão não muda, os outros saem iguais): `materiais.py` aceita `ARMAS` e `QUALI` no arquivo do personagem;
`folha_materiais.py` aceita `SOBE`, `TPOSE` e `PREVIEW` (altura do quadro e ângulo), para quem tem arma acima da cabeça.

## Limites
- **Corda na cheia:** de muito perto os fios das pernas ficam grossos (um ponto do atlas mede 1,4 mm) e lembram fibra de madeira.
- **Leve, rosto:** barba em facetas e boca torta são da malha; a pintura só escurece a pele em volta.
- **Leve, túnica:** a emenda das duas cascas a meio do peito mostra uma linha fina de sombra. É da malha; tirei a oclusão pintada ali.
- **Leve, almofada:** sem pontos de linha; lê-se como oval acolchoada com a borda afundada.
