# Senhorinha Fagundes: aguilhada e bolsa do contrato

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm; `s` = distância ao fio da pazinha.
Regravar os avulsos: `python3 personagens/senhorinha-fagundes/props.py`. Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve | Teto do design | Materiais |
|---|---|---|---|---|
| `aguilhada` | `sec_arma` | **1298** / **199** | 1300 / 320 | `zambujeiro`, `ferro` |
| `bolsa` | pesos do vestido, sem osso | **300** / **46** | 350 / 80 | `encerado`, `encerado__pergaminho` |

Avulsos: `props/aguilhada.glb`, `props/bolsa.glb` e os `_leve`.

## Uso
```python
import props as PR
A = b["sec_arma"].matrix_local
p["aguilhada"] = MO.de_prop(PR.aguilhada(versao), c, "sec_arma", A, PR.pintor_aguilhada)
bo = PR.bolsa(versao, assenta=f)                           # f(x, z) -> (ponto, normal) no vestido, em mm; copie os pesos dele
PR.matriz_na_pose(), PR.matriz_na_tpose()                  # vara -> mundo; o pé fica em (20, -380, 0)
PR.pega(s)                                                 # centro da palma sobre o eixo torto (m, no referencial da vara)
```

## Eixos e pegas
**Aguilhada:** origem = eixo real da vara no centro da palma **direita** parada (s 1100); +Z para a ponteira; **+X = face da pazinha**, para cima na
T-pose e para a frente na pose parada. As curvas de 22 e 16 ficam em Y: de frente e de cima lê-se o S.
**A vara entorta:** ponha as palmas em `pega(s)`, nunca na linha reta entre as pontas.

| Pega | Direita, s | Esquerda, s | Ø |
|---|---|---|---|
| parada | 1100 | 1200, encostada por cima | 45 |
| andar, correr | 1100 | | 45 |
| golpe | 750 | 1250 | 47; 44 |
| `alert`, `call_group` | 900 | | 46 |
| morte | 1250 | | 44 |

**Bolsa:** origem = meio da face de trás, encostada ao vestido; +Z para cima; -Y para fora do peito. Centro em (20, -, 1235). Prenda-a rígida ao pano
que está por baixo ou copie os pesos vértice a vértice: `loc` fica no plano dela, a pintura não muda com a curva.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Comprimento; Ø em baixo, na mão, na ponta | 1850; 50, 45, 38, ±4 | iguais |
| Curvas | 22 em s 600; 16 ao contrário em s 1350 | iguais |
| Nós | nove, salientes 6 a 11 | iguais, nas alturas do design; galho cortado com anéis e cerne escuro; nenhum nas pegas |
| Pegas | s 700 a 900 e 1000 a 1260 | iguais, sem casca, escurecidas pelo sebo, mais lisas |
| Ponteira | alvado 55, bico 35, Ø 9, romba de 3 | iguais, um cravo |
| Pazinha | 92 × 5, alvado 50, fio gasto em curva | iguais; o fio come 13 de um canto e 5 do outro; dois cravos |
| Bolsa | 130 × 160 × 10, pala 45, botão Ø 16, canto 26 × 14 | iguais; pala um nada levantada no canto que a mão puxa |

## UV e pintura
- UV único de 0 a 1 por peça, sem sobreposição. Em 1024 px: aguilhada 1570 px/m, bolsa 5500.
- **A terra é pintada dentro de `ferro`** (sem metal, rugosidade 0,95): `ferro__terra` não precisa de material próprio no atlas.
- O veio dá uma volta à vara a cada metro e meio e desvia-se dos nós.
- Na leve, três nós pequenos, os cravos e a espessura do pergaminho são só pintura.

## Divergências e avisos
- **A bolsa é `vestir`**, do Modelador: aqui vai a função. Na folha está dobrada num peito de exemplo de raio 210.
- Sem pano, fita ou couro na vara, como manda o design.
- Arestas abertas: ferragem por dentro da madeira e a costa da bolsa.
- Falta conferir no corpo: dedos na vara, bolsa entre as beiras do lenço (15 de folga). O modelo ainda não existia.
