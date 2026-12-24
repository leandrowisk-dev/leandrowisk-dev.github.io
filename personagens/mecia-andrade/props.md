# Mécia Andrade: duas colheres e quatro molhos de ervas

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm.
Regravar os avulsos: `python3 personagens/mecia-andrade/props.py`. Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve | Teto do design | Materiais |
|---|---|---|---|---|
| `colheres` | `sec_colheres` | **436** / **90** | 440 / 130 | `madeira`, `linho__cordel` |
| `molho_hipericao` (M1) | os pesos de um ponto da faixa | **302** / **70** | | `erva`, `erva__flor`, `linho__cordel` |
| `molho_alecrim` (M2) | idem | **329** / **70** | | `erva__escura`, `linho__cordel` |
| `molho_marcela` (M3) | idem | **296** / **70** | | `erva`, `erva__flor`, `linho__cordel` |
| `molho_carqueja` (M4, costas) | idem | **272** / **70** | | `erva`, `linho__cordel` |
| os quatro molhos | | **1199** / **280** | 1200 / 340 | |

Avulsos: `props/<função>.glb` e os `_leve`. O nó, o cinto e a faixa são roupa: não estão aqui.

## Uso
```python
import props as PR
co = PR.colheres(versao);        PR.posicionar(co, arm, "sec_colheres", PR.matriz_colheres())
mo = PR.molho_hipericao(versao); mo.matrix_world = PR.matriz_molho("molho_hipericao")     # depois, os pesos do ponto da faixa
PR.matriz_molho(nome, centro_mm, normal, torto)                                            # com o ponto medido no pano pronto
```

## Colheres
Origem = pivô `sec_colheres`, onde a laçada passa no cinto, (-75, -150, 990) no mundo; +Z para cima, -Y = frente.

| | Design | Malha |
|---|---|---|
| Cada colher | 130; cabo Ø 8, botão Ø 11, concha 44 × 34 × 10 | iguais; o cabo engrossa a 9 ao entrar na concha |
| Atado | cinco voltas de cordel | z -10 a -26, por baixo dos botões |
| Laçada | 18 | cordel de 3,4; por dentro, 34 de alto por 18 de fundo: dá a volta ao cinto de 26 |
| Conjunto | | 73 de largo; z -129 a 21 |

- **Abertas em V**, 7,6° cada uma: duas conchas de 34 não cabem lado a lado com os cabos juntos. Assim leem-se duas, com 5 de vão entre as conchas; tocam-se ao balançar.
- **Pega (`refuse`):** a palma a z 935 a 950 cai em z -55 a -40; ali os dois cabos ocupam 28 a 32 de largo por 8 de fundo. Cabos lisos e mais claros nesse troço.
- As conchas vão de z -129 a -85. Punho fechado até z -84 = 45 à vista.
- As três mossas de dentes estão na borda da colher da esquerda dela. São pintura e relevo, não malha.

## Molhos
Origem = meio do atado; +Z para as pontas; -Y = para fora; o lado +Y encosta na faixa. São rígidos.

| | Contorno | Tamanho (larg × esp × comp) |
|---|---|---|
| Hipericão | cachos pequenos em escada, hastes castanhas | 60 × 36 × 163 |
| Alecrim | sete ramos fechados e pontudos, agulhas a sair | 60 × 35 × 158 |
| Marcela | tapete largo de cabecinhas palha, hastes claras | 66 × 41 × 157 |
| Carqueja | talos chatos com degraus, sem flor | 55 × 26 × 156 |

- Cada um cai para um lado diferente (`_curva`) e `MOLHOS` tomba-os 12, -10, 14 e -13° em relação ao esquadro da faixa.
- Atado de 13 de largo, secção ~28 × 26: a faixa estrangula-se a 75 **por trás** dele. Encoste a origem a ~13 do pano. As pontas caem até 22 para o lado do corpo, a acompanhar a curva do peito: confira que não entram no vestido.
- Na leve, cada erva é um volume de seis lados denteado, com o contorno dela.

## UV e pintura
- UV único de 0 a 1 por peça, sem sobreposição. A pintura é provisória e serve de receita para o atlas.
- O nome do objeto decide a cor da haste em `pintor_molho`: não o mude antes de pintar.
- Nos cachos, `rel` = (volta, da copa 0 ao pé 1).
- Nenhum verde vivo: só as cores de `cores_pintadas`.

## Avisos
- **Falta conferir no corpo** (não há modelo ainda): assento na faixa, laçada no cinto, dedos nos cabos.
- A laçada atravessa a saia por trás do cinto uns 2 a 4: fica escondida pelo cinto.
- O hipericão vai sem folhas: não cabiam no teto.
