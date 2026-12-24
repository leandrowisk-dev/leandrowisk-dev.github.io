# Garcia Barreiro: gorro de ferro e chuço da arca

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm; `s` = distância ao pé da haste.
Regravar os avulsos: `python3 personagens/garcia-barreiro/props.py`. Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve | Teto do design | Materiais |
|---|---|---|---|---|
| `gorro` | `sec_gorro` | **460** / **108** | 500 / 120 | `ferro` |
| `chuco` | `sec_arma` | **384** / **40** | 450 / 130 | `freixo`, `ferro` |

Avulsos: `props/gorro.glb`, `props/chuco.glb` e os `_leve`.

## Uso
```python
import props as PR
p["gorro"] = MO.de_prop(PR.gorro(versao), c, "sec_gorro", PR.matriz_gorro((0, 0, 1694)), PR.pintor_gorro)
p["chuco"] = MO.de_prop(PR.chuco(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_chuco)
PR.matriz_na_pose(), PR.matriz_na_tpose(palma)             # chuço -> mundo; o pé fica em (-400, -91, 2)
```

## Eixos e pegas
**Gorro:** origem = meio da beira, no pivô `sec_gorro`; eixos do mundo, -Y = frente. **A forma é igual à frente e atrás:** o jogo pode girá-lo 180°.
**Chuço:** origem = eixo da haste no centro da palma direita parada (s 1060); +Z para o ferro; +X = face larga da folha, para a frente na pose.

| Pega | Direita, s (z local) | Esquerda, s (z local) | Ø |
|---|---|---|---|
| parada, andar, correr | 1060 (0) | | 32 |
| `attack` | 620 (-440) | 1180 (120) | 33; 31 |
| `alert` | 620 (-440) | 1200 (140) | 33; 31 |

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Gorro | 205 × 236, 105 de alto, beira reta de 5 | iguais; aberto por baixo, com 20 de aba para dentro (a cabeça tapa o resto) |
| Mossas | quatro, Ø 30 a 45, fundo 4 | iguais, em relevo pintado: duas à frente à direita, uma atrás à esquerda, uma no alto |
| Chuço | 1780, Ø 34, 32, 28 | iguais |
| Ferro | s 1530 a 1780; alvado 110; folha 140 × 38 × 8, dois fios de 4 | iguais; nervura ao meio, dois cravos, costura do alvado |
| Marca da arca | dois anéis queimados de 8 em s 1420 e 1440 | iguais, com o chamuscado em volta |

## UV e pintura
- UV único de 0 a 1 por peça, sem sobreposição. Em 1024 px: gorro 2890 px/m, chuço 1290.
- **O ferro não pode ficar cinza liso.** Quem o salva são as manchas grandes de casca escura contra o ferro limpo do alto; guarde-as no atlas mesmo com pouca resolução.
- Nos fios claros da folha o metal desce para 0,70: a 0,95 refletem o céu escuro e somem.
- `ferrugem` é pintada dentro de `ferro` (metal quase 0, rugosidade 0,90).

## Avisos
- Folga de 8 do gorro à cabeça: falta medir quando houver corpo. A mossa mais funda não entra na chapa (é relevo pintado).
- Na leve, cravos, nervura e aba de dentro ficam só na pintura.
