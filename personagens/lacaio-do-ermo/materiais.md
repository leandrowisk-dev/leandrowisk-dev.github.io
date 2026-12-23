# Lacaio do Ermo: materiais

Uma malha, um material (`lacaio`) e um atlas por versão, tudo opaco. Código: `materiais.py` (assar, montar, exportar),
`pintura.py` (cores e desenho), `vitrine.py` (imagens).

```
python3 personagens/lacaio-do-ermo/modelo.py alta ALTA.blend              # malha alta (Modelador)
python3 personagens/lacaio-do-ermo/materiais.py tudo ALTA.blend SAIDA     # as duas versões (~5 min)
python3 personagens/lacaio-do-ermo/materiais.py imagens SAIDA             # materiais.png, preview, tpose, com_o_dono, leitura_topo
```
`SAIDA` é uma pasta de trabalho fora do git, por exemplo `estudio/vendor/texturas/gerado/lacaio`. Depois, copie os `.glb`,
`.fbx` e as imagens para cá. **`modelo.py` regrava os `.glb` e `.fbx` daqui sem textura:** depois dele, rode `materiais.py`.
Mudou só a pintura? `tudo` reaproveita a base e o relevo assados e refaz o resto (~2 min).

## Superfícies
| Superfície | O que foi pintado | Rugosidade | Escala do detalhe | px/mm na cheia |
|---|---|---|---|---:|
| Osso | marfim, cera e cinza de chuva em degraus; ponta porosa; fundo escuro, quina clara; 1 rachadura no fêmur direito e 1 na tíbia esquerda; canela e pé mais escuros | 0,58 a 0,90 | manchas de 35 a 95 mm, poro de 3 a 5 mm | 0,37 |
| Crânio | suturas, dentes com vãos, linha da boca fechada, têmpora e órbitas | 0,50 a 0,85 | suturas de ~2 mm | 0,80 |
| Junco | talos em 3 camadas, 6 tons, pontas desencontradas e cortadas; sombra pintada sob a camada de cima | 0,75 (crista) a 0,94 | talos de 3 a 5 mm | 2,2 × 1 |
| Corda e gola | junco torcido em 3 fios | 0,82 a 0,90 | volta de ~33 mm | 1 |
| Linho | trama, dobras escuras, bainha com pesponto, ponta desfiada; volta do pescoço mais escura | 0,90 a 0,95 | fio de 3 mm, pesponto de 9 mm | 0,48 |
| Ferro | metal 1,0 na lâmina, no gancho e no cravo; cor quase lisa; brilho vem do relevo (seção abaulada, curva ao comprido, marcas de martelo) e da rugosidade; carepa fosca no encaixe com quinas em metal vivo | 0,15 a 0,24 (fio e faixa amolada), 0,30 a 0,40 (corpo), 0,75 (carepa) | martelo de ~20 mm | 0,57 |
| Madeira | veio, dois nós, pega lustrosa de 250 a 1200, terra nos 60 de baixo | 0,82; pega 0,55 | veio de 5 a 11 mm | 0,50 |
| Linha | 14 voltas (relevo na cheia, pintura na leve) | 0,52 a 0,72 | 6,4 mm | 0,37 |

A pintura do que não se repete é feita na posição 3D do ponto, em mm: não aparece emenda entre as ilhas de UV. As pontas das
línguas da capa leem todas a mesma linha da tira, para o corte claro cair sempre na beirada (só o UV mudou).

## Luz
- **Força no arquivo: 1,0**, e não 4,0 como no design. Acima de ~1,5 o verde estoura e vira ciano.
- Conferido em three.js com a luz de referência: sem mapeamento, ACES, AgX e Neutral dão matiz de 155 a 161° (verde-água).
  ACES e AgX desbotam: com ACES, use 0,6. Com brilho (bloom), aumente o bloom, não a força.
- Para apagar o risco, leve a força a 0: sobra tinta verde-escura.
- As órbitas estão no mesmo mapa, a 35%. Não há controle separado.

## Arquivos
| | Cheia | Leve |
|---|---:|---:|
| Atlas | 1024 | 512 |
| `.glb` final, com as 7 ações | 2946 KB | 1419 KB |
| `.fbx` final, com as 7 ações | 5941 KB | 4551 KB |
| `_mixamo.fbx`, sem ações | 2196 KB | — |

Mapas no `.glb`: cor, normal (OpenGL) e oclusão/rugosidade/metal em JPEG; emissão em PNG. **Uma face só** (`doubleSided` falso): a malha é fechada e a capa
tem avesso. O `.fbx` não guarda isso: na engine, deixe o material sem dupla face. O `.fbx` leva rugosidade e metal em
imagens separadas; o alfa do metal é a suavidade, no formato da Unity.

## Trocar algo
- **Só as imagens de um arquivo pronto, já animado:**
  `python3 personagens/lacaio-do-ermo/materiais.py trocar PASTA lacaio-do-ermo.glb lacaio-do-ermo.fbx lacaio-do-ermo_leve.glb lacaio-do-ermo_leve.fbx`.
  `PASTA` contém `mapas_cheia` e `mapas_leve` (depois de `tudo`, é `SAIDA/_mat`). Muda o arquivo no lugar; malha, ossos e
  animações ficam idênticos. O `.fbx` precisa ter sido exportado com `materiais.ligar(mat, mapas, fbx=True)`; se faltar imagem,
  o comando para sem mudar nada.
- **Cor:** tabela `C` no alto de `pintura.py`. **Força da luz:** `FORCA_LUZ` em `materiais.py`.
- **Peso do arquivo:** `QUALI` (qualidade do JPEG) em `materiais.py`.

## Limites
- A 0,37 px/mm, poro e grão dos ossos do corpo só aparecem como mancha: a leitura vem da variação larga de tom.
- No alto da capa a tira fica três vezes mais estreita que na beirada: de perto, os talos ali são finos demais e borram. Na
  engine, ligue o filtro anisotrópico (4x ou mais) nesse material.
- A lâmina ocupa 0,57 px/mm (0,29 na leve). O bloco dela tem espaço livre, mas usá-lo exige mudar a UV.
- O terço da lâmina junto ao encaixe reflete o chão em várias posições e fica mais liso que o resto.
- Na leve, algumas faces finas se atravessam (ilíaco direito, camada de baixo da capa, forro da gola). Com uma face só isso não
  aparece, e a oclusão desses pontos foi corrigida; com dupla face voltam manchas escuras. O conserto de raiz é na malha.
- A faceta da malha baixa aparece nos vincos da capa e no nó de linho em close.
