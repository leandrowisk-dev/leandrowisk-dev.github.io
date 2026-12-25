# Dórdia Salgueiro: materiais

Um material opaco, de duas faces, com quatro mapas: **cor**, **normal** (OpenGL, +Y), **ORM** (vermelho = oclusão, verde = rugosidade,
azul = metal, sempre 0 nela) e **emissão** (só a chama; o resto é preto). Atlas de 2048 na cheia e 512 na leve. Malha, UV, ossos e pesos
são os do modelo aprovado: comparados número a número com os `.glb` anteriores, diferença 0. Fotos em `materiais.png`; as últimas
faixas mostram as três poses em que o pano mais estica e põem-na ao lado do Soeiro e do Martim, a 52° e a 64 px. Origem das texturas em
`licencas.md`.

## Superfícies (medidas no mapa final da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `linho` | véu e beira | tafetá de fio de roca: cada fio com o seu tom, grossura e nós; meadas desiguais; vincos curtos; fundo das pregas escuro na cor | fio de 2,25 mm | 0,91 / 0,93 / 0,95 | #C4B494 |
| `linho__lista` | listras do véu | os próprios fios, castanhos: quatro da urdidura e quatro da trama, que se cruzam nos cantos | duas de 9 mm, a 34 e 52 da beira | 0,93 | lista do design, 16% mais escura |
| `linho__avesso` | avesso do véu | o mesmo tear, na sombra; a listra também passa para este lado | fio de 2,25 mm | 0,93 | #81735B |
| `burel` | vestido, mangas, gola | sarja de lã de tinta caseira, com borboto; cotovelo e joelhos ruços; pó e lama seca na barra | fio de 1,8 mm; pó até ~105 mm | 0,93 / 0,95 / 0,97 | #534A42 |
| `couro` | cinto, sapatos | grão fino; bico raspado até ao cru, pó na sola | grão de 0,6 mm | 0,56 / 0,68 / 0,93 | #705A45 |
| `barro` | prato | marcas de roda, mancha de fogo, borda mais lisa (pintor de Props) | anéis de ~2 mm | 0,60 / 0,78 / 0,84 | #9A6246 |
| `cera` | vela, poça, pingos no véu e nos dedos | lisa, escorrida, mais clara junto à chama | pingo de 3 a 5 mm | 0,35 / 0,36 / 0,43 | #C8B380 |
| `chama` | chama | cor-base preta; a cor vai no mapa de emissão, força 1,2 | — | 1,0 | #FFC766 na emissão |
| `madeira` | tabuinhas | veio, quina gasta de dedos, marca queimada | marca de ~2 mm | 0,44 / 0,65 / 0,70 | #B38E5E |
| `madeira__matraca` | matraca | amassados do batente, cabo com sebo | veio de 3,6 mm | 0,43 / 0,61 / 0,64 | #785D42 |
| `linho__cordel` | cordel, tira da matraca | duas pernas torcidas; escuro onde passam os dedos | volta de 9 mm | 0,75 / 0,88 / 0,89 | #A1957B |
| `pele`, `olhos`, `cabelo` | cabeça, mãos, cabelo | poro, olheira, rugas da testa e da boca, veia na mão; fio cinza a partir da risca | poro de ~1 mm | 0,59; 0,26; 0,71 | #AB8166; #5C5249 |

Densidade na cheia, em pontos por mm: rosto 1,3; prato, colar e matraca 0,8 a 0,9; véu 0,8; vestido 0,6; avesso do véu 0,4.

## Os três pedidos sobre o véu
- **Linha horizontal nas costas:** não era costura nem emenda. Era o vinco do design, do lençol dobrado em quatro, desenhado como risco fino.
  O vinco agora é só volume mole, largo e partido; o deitado tem metade da força. A linha sumiu nas duas versões.
- **Listras retas na leve:** o modelo media a distância à beira nos poucos vértices da malha. Agora ela é medida ponto a ponto, na pose parada.
  Na leve as listras têm 11 mm, a 31 e 55 da beira: com 9 mm e o vão de 9 o ponto de 5 mm não as separava.
- **Trama que estica:** vi o golpe, o alerta e o chamar de perto, nas duas versões. A trama não se lê esticada. Onde o pano passa de 1,35 vez
  o contraste do fio baixa aos poucos, até perder 45%, para não se notar ao abrir.

## Diferenças do design
- Linho #C6B798 (design #C4B797) e fundo de prega #7E6F54 (design #847859): meio tom mais quente, porque a contraluz fria o levava para o verde.
- Lã com base em #574E47, e não #675F58: na luz do jogo o tom do design chegava ao cinza do Soeiro e perdia para o véu.
- Fio de 2,25 mm, e não 1,4: o atlas tem 0,8 ponto por mm no véu e não mostra fio mais fino.
- Nos cantos da barra as listras cruzam-se e vão até à beira, como saem do tear, em vez de virar em esquadria.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem fio nem pesponto; vincos a meia força. As marcas das tabuinhas têm um ou dois traços cada
(`SIMPLES`), porque a tabuinha mede 5 por 10 pontos.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---|---|
| `dordia-salgueiro.glb` | 2098 | 3510 |
| `dordia-salgueiro.fbx` | 8528 | 3417 |
| `dordia-salgueiro_mixamo.fbx` | 8505 | 3393 |
| `dordia-salgueiro_leve.glb` | 430 | 459 |
| `dordia-salgueiro_leve.fbx` | 821 | 498 |

Ainda sem as ações. Na leve sobram ~770 KB para elas até ao teto de 1,2 MB.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    dordia-salgueiro cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  dordia-salgueiro cheia   # grava as seis imagens
python3 personagens/camponeses/comum/materiais.py aplicar dordia-salgueiro cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/camponeses/comum/materiais.py trocar  <pasta de mapas> <arquivo .glb ou .fbx> ...
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. Onde cada coisa vai: `dordia-salgueiro/materiais.py`; as cores e medidas estão em
`LINHO`, `FIO`, `LISTAS`, `LISTAS_LEVE` e `LA`. O `modelo.py` regrava os arquivos com o atlas provisório: depois dele, rode `aplicar`.
No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`, e ligue a emissão com `_emissao.jpg`; Godot e web leem tudo do `.glb`.

**Mudou em `comum/materiais.py`** (só para quem pede): `EMISSAO = True` no arquivo do personagem acrescenta o mapa de emissão, ligado no mesmo
material. Quem não o tem segue com os mapas de antes. A força é `FORCA_EMISSAO`.

## Limites
- **Testa a 52°:** as listras acompanham as ondas do pano na testa e ainda sobem e descem um pouco. É da malha.
- **Alerta, na leve:** junto ao pescoço, do lado do braço erguido, o pano dobra sobre si e abre um risco escuro de poucos centímetros; na cheia
  há dois menores no chamar. É da malha e da pose, e não da pintura.
- **Leve, vestido:** a emenda das duas cascas a meio do peito mostra uma linha fina de sombra. É da malha.
- **Leve, mãos e olhos:** facetas e pálpebra em bico são da malha.
- **`vistas.png` e `tamanho_jogo.png`** ainda têm o atlas provisório: saem do `modelo.py`.
