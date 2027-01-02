# Caçador Sombrio: pintura

Tudo é gerado por código em `pintura.py`, no espaço, pela posição em T-pose. Não há imagens de fora. Um só material opaco.

| Matéria | Peças | Superfície | Escala | Aspereza |
|---|---|---|---|---|
| couro_capa | capa por fora | couro macio fosco, quase preto, alto das pregas em ardósia, terra na barra, reflexo violeta à volta da marca | poro 3 mm | .78 a .94 |
| prata | forro, língua | linho, barra suja | fio 3,6 mm | .85 a 1 |
| ardosia | gibão | lã de sarja, gomos escuros no fundo, cotovelos puídos | fio 4,6 mm | .85 a 1 |
| calca | calças | lã mais escura | fio 4 mm | .85 a 1 |
| couro_peitoral, couro_negro | peitoral, ombreira, braçal, coxotes | couro oleado, ramos pretos no fundo e roçados no alto, beira gasta | poro 3,6 mm | .60 a .84 |
| couro_capuz | capuz e gola | couro fino e fosco | poro 3 mm | .70 a .90 |
| couro_castanho | cintos, correias, luvas, punho, máscara, botas | manchas de óleo, vincos, riscos; na bota, tornozelo vincado, biqueira raspada e lama seca | poro 3,4 mm | .50 a .76, lama .93 |
| couro_claro | dobras das botas | camurça penteada | pelo 30 mm | .90 a 1 |
| ferro | fivelas, aro, cravos | escovado, fio claro na aresta, sujidade nos cantos | riscos 10 mm | .30 a .82 |
| chifre | placa do broche | veio comprido | 18 mm | .38 a .64 |
| luar | marca e risca do broche | miolo claro, parede violeta; é o que acende | | .80 |
| pele, olhos, sobrancelha | cara | sol, olheiras, pés de galinha, vincos | | .42 a .80, olhos .18 |

Pesponto: pontos de 10 mm a cada 15 mm, a 12 mm da beira. As correias estreitas só têm a beira gasta.

| | Mapas | `.glb` antes | `.glb` depois | `.fbx` antes | `.fbx` depois |
|---|---|---|---|---|---|
| cheia | 2048 | 3,19 MB | 5,64 MB | 2,69 MB | 5,23 MB |
| leve | 1024 | 1,24 MB | 1,64 MB | 1,09 MB | 1,53 MB |

Mapas: cor, normal, oclusão/aspereza/metal e emissão. No `.fbx`, a aspereza e o metal vão em imagens próprias.

## Repintar

    python3 modelo.py --versao cheia --pinta --exporta
    python3 modelo.py --versao leve --pinta --exporta
    python3 provas_pintura.py ver --vista bota rosto

- Mudar uma cor: as listas `NEGRO`, `PEITORAL`, `CAPUZ`, `CAPA`, `CINTO`, `BOTA`, `LUVA`, `MASCARA` (claro, meio, escuro, gasto).
- Trocar uma matéria: a função com o nome dela; o dicionário `faz`, em `pinta`, diz qual se usa.
- Apagar a marca no jogo: multiplicador de emissão a 0. O violeta do pano apaga-se com ela; fica só um tom pintado.

## O que ficou simplificado

- O desenho trata a capa como couro e o pedido de pintura como lã: ficou couro macio e fosco, com leitura de pano.
- Luvas, pernas e botas são espelhadas: as manchas repetem-se dos dois lados.
- A carcela do gibão não leva pesponto, porque a textura ali é esticada.
