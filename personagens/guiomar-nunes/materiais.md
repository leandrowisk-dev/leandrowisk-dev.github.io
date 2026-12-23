# Guiomar Nunes: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade,
azul = metal). Atlas de 2048 na cheia e 512 na leve. Malha, UV e pesos são os do modelo aprovado: conferidos vértice a vértice,
diferença 0. Fotos em `materiais.png` (pose parada, com os mesmos mapas do `.glb`); origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa final da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `tabaco` | vestido, mangas, rolos | burel pisoado: sarja a 30%, fibra solta, bolinha de uso, tinta que desceu desigual | fio de 1,6 mm | 0,91 / 0,94 / 0,96; encosto da tampa ~0,86 | #665140 |
| `tabaco__poeira` | barra da saia | pó de chão na trama, some no fundo da prega | faixa de 40 a 120 mm | 0,97 | #A08A6F sobre a lã |
| `tabaco__avesso` | avesso da saia | o mesmo pano, com prega e pó | fio de 1,6 mm | 0,95 | #47372D |
| `veu` | véu, rolo, queda | linho fino, ralo em lugares, vinco de ferro no meio | fio de 0,9 mm | 0,88 / 0,91 / 0,93 | alto #A59883; queda #6A6050 |
| `linho` | gola, mangas, punhos, fios das chaves | tafetá irregular; punho úmido e pardo | fio de 1,2 mm | 0,80 / 0,92 / 0,95 | #A79A80 |
| `madeira` | tampa, por fora | veio por tábua, talhos novos, giz do fiado, marca de água | veio de ~8 mm | 0,66 / 0,77 / 0,83 | #8D6843 |
| `madeira__dentro`, `madeira__cabo` | tampa por dentro; cabo do cutelo | mais escura; pega polida, sebo nos rebites | veio de 2 a 11 mm | 0,80; 0,53 | #705133; #5F4129 |
| `ferro` | chapa do cutelo | martelado raso, escuro para as costas (metal 0,92) | marca de 14 mm, 0,5 de fundo | 0,36 / 0,47 / 0,55 | #575655 |
| `ferro__fio` | fio | riscos de pedra (metal 1,0) | 9 mm; 15 na leve | 0,27; leve 0,34 | #C4C3C1 |
| `ferro__chave` | argola e chaves | forja áspera, ferrugem no fundo, claro só onde roça (metal 0,9) | batida de 6 mm | 0,44 / 0,52 / 0,66 | #4E4C4D |
| `couro` | cinto, sapatos | grão, quina clara, vinco fundo sob a argola | grão de 0,6 a 2 mm | 0,47 / 0,63 / 0,84 | #563926 |
| `pele`, `olhos`, `cabelo` | rosto, mãos; bandós | rugas rasas, manchas de idade, veia; grisalho com risca | poro de ~1 mm | 0,59; 0,26; 0,68 | rosto #A98568; #62584C |

Densidade na cheia: rosto 1,5 ponto por mm, chaves 1,2, mãos 1,1, cutelo 1,0, tampa 0,9, véu 0,8, saia 0,7. Na leve, um ponto mede 3 a 6 mm.

## O que conta história
- **O vestido deixou de ser um cone de uma cor:** fundo de prega escuro e crista desbotada, pregas finas entre as grandes, sete costuras de
  nesga a prumo, franzido na cintura, rugas do busto, ombros desbotados e barra de poeira, mais alta atrás.
- **Marcas do ofício na lã:** lisa e clara onde a tampa e a barriga encostam, gordura de balcão no quadril direito, riscos claros debaixo
  das chaves.
- **Tampa:** menos laranja que a provisória; o giz subiu de força para se ler na câmera do jogo.
- **Cutelo:** ferro escuro e quente, claro só no fio, com rugosidade mínima de 0,27: reflete, mas não croma.
- **Ao lado da Catarina:** a lã dela é aveia, amarelada e clara; a da Guiomar, tabaco, mais escura e avermelhada.

## Diferenças do design
- As costuras das nesgas não estavam no design. Para tirar: `NESGAS` em `materiais.py`.
- O fio do cutelo ficou a 0,27, não 0,18: a 0,18 estourava em branco.
- O véu é linho gasto, como pediu a direção; o design falava em lã fina.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem fio, poro nem bolinha; pregas, costuras, bainha e giz mais largos; rugas menos e maiores.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---|---|
| `guiomar-nunes.glb` | 1910 | 4068 |
| `guiomar-nunes.fbx` | 5381 | 4024 |
| `guiomar-nunes_mixamo.fbx` | 5356 | 3999 |
| `guiomar-nunes_leve.glb` | 436 | 567 |
| `guiomar-nunes_leve.fbx` | 677 | 586 |

Ainda sem as ações, que somam o seu próprio peso.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    guiomar-nunes cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  guiomar-nunes cheia   # grava as cinco imagens
python3 personagens/camponeses/comum/materiais.py aplicar guiomar-nunes cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/camponeses/comum/materiais.py trocar  <pasta de mapas> <arquivo .glb ou .fbx> ...
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. Onde cada coisa vai: `guiomar-nunes/materiais.py`; as receitas, em `comum/pintura.py`.
No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem o ORM do `.glb` direto.

## Limites
- **Boca entreaberta (malha, cheia):** pelo vão dos lábios vê-se o verso da cabeça, que no render sai preto. A cor não resolve: é preciso
  fechar o vão, como se fez na leve.
- A nesga por dentro da gola depende do material de duas faces, já ligado no `.glb`. No Unity, ligue "Render Face: Both".
