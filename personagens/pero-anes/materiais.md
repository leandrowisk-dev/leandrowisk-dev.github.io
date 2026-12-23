# Pero Anes: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade,
azul = metal, sempre 0 nele). Atlas de 2048 na cheia e 512 na leve. Malha, UV e pesos são os do modelo aprovado: conferidos vértice a
vértice, diferença 0. Fotos em `materiais.png` (pose parada, com os mesmos mapas do `.glb`); origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa final da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `linho` | camisa, cordões, pontos | linho lavado sem goma: quase sem trama, amassado mole, ralo em mancha | fio de 1,6 mm | 0,84 / 0,91 / 0,93; costas mais lisas | #B3A281 |
| `linho__avesso` | avesso da camisa e das mangas | o mesmo pano, na sombra | fio de 1,6 mm | 0,92 | #564E39 |
| `touca` | touca, fita e nó | linho mais fino e mais claro; suor na testa, ponto miúdo na costura | fio de 1,0 mm | 0,87 / 0,89 / 0,91 | #CDC1A7 |
| `calca` | calça | tafetá grosso com mescla e caroço de lã, mais junto onde roça | fio de 2,4 mm, caroço de 2 a 4 mm | 0,93 / 0,95 / 0,97 | #77664C |
| `calca__remendo` | remendo da canela | lã mais grossa e escura | fio de 3 mm | 0,95 | #594C39 |
| `barro` | remendo do joelho | o mesmo pano da túnica do Martim | fio de 1,9 mm | 0,95 | #93714E |
| `madeira` | cabo do mangual | castanho mel; pegas escuras, enceradas pela mão | veio de 0,4 a 3 mm | 0,35 / 0,72 / 0,77 | #866442 |
| `madeira__pirtigo` | pírtigo | azinho escuro e frio; face batida lisa, amassados, lascas claras | batida de 15 mm | 0,38 / 0,58 / 0,82 | #6F5842 |
| `couro__cru` | elo, capuzes, alças | tira torcida, riscada, amarra escura; lisa onde roça | torção de ~8 mm | 0,60 / 0,72 / 0,92; elo 0,45 | #7E6140 |
| `couro` | sapatos | grão, bico raspado, calcanhar pisado, terra | grão de 0,6 a 2 mm | 0,57 / 0,78 / 0,85 | #6B4F35 |
| `alecrim` | raminho | agulha com nervura; verde-acinzentado | agulha de 15 mm | 0,85 | #7D8A70 |
| `pele`, `olhos`, `cabelo` | rosto, mãos, tornozelos; cabelo, sobrancelha | ruga rasa, veia, mancha de idade, barba branca em pontos | poro de ~1 mm | 0,61; 0,26; 0,69 | #AC8068; #A79C89 |

Densidade na cheia: rosto 1,8 ponto por mm, alecrim 1,6, elo 1,5, mãos 1,2, touca, cabo e pírtigo 1,1, camisa 0,95, calça 0,7. Na leve, um ponto mede 3 a 6 mm.

## O que conta história
- **Camisa:** costas e cotovelos alisados e mais claros; amarelo de suor na gola e nas axilas, com a risca onde a água parou.
- **Remendos de ponto grosso:** os dois da calça são malha; na camisa pintei quatro (cotovelo direito, dois nas costas, um na frente), de
  três linhos diferentes, a chuleio, com volume no normal.
- **Alecrim:** clareei e puxei para o verde. De frente a malha dele é um risco, por isso o pano por baixo leva sombra e agulhas esmagadas.
- **Rosto de velho:** manchas castanhas, chatas e de beira solta (nunca claras nem em relevo); barba em pontos soltos, só na cor; bolsa do
  olho, boca murcha, veia miúda no nariz. **Mãos:** veias grossas e pele solta.
- **Mangual:** duas pegas enceradas no cabo, couro liso só onde o elo roça, lasca clara na ponta do pírtigo.

## Diferenças do design
- Alecrim mais verde e mais claro que #7F7A5B: na cor do design ele se perdia no linho.
- Os remendos da camisa foram pedido da direção; o design só tinha os da calça.
- Cabo um pouco mais escuro e castanho que #A98457, para as três madeiras não se confundirem: pá da Maria clara, forcado prateado, este mel.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem poro, caroço nem pelo; barba e manchas viram tom; ponto dos remendos mais largo (o da
calça é pintado); rugas mais largas e menos; íris mais clara.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---|---|
| `pero-anes.glb` | 2351 | 3484 |
| `pero-anes.fbx` | 8993 | 3405 |
| `pero-anes_mixamo.fbx` | 8975 | 3388 |
| `pero-anes_leve.glb` | 443 | 550 |
| `pero-anes_leve.fbx` | 856 | 557 |

Ainda sem as ações, que somam o seu próprio peso.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    pero-anes cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  pero-anes cheia   # grava as cinco imagens
python3 personagens/camponeses/comum/materiais.py aplicar pero-anes cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/camponeses/comum/materiais.py trocar  <pasta de mapas> <arquivo .glb ou .fbx> ...
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. Onde cada coisa vai: `pero-anes/materiais.py`. As receitas novas de
`comum/pintura.py` servem aos outros: `encarocada`, `ponto_grosso`, `barba_rala`, `manchas_de_idade`, `boca_entreaberta`.
No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem o ORM do `.glb` direto.

## Limites
- **Verso na axila e no cotovelo esquerdos da leve:** com o material de duas faces a face de ~10 mm deixa de ser furo preto e mostra a cor do
  linho; como aponta para dentro, fica mais escura que o pano em volta. Num motor com faces de trás desligadas ela volta a ser furo.
- O alecrim visto bem de lado continua fino: é a malha.
