# Lacaio do Ermo: roçadoura

Único prop. Código em `props.py`, conferência em `props/rocadoura.png`.
Regravar os avulsos: `python3 personagens/lacaio-do-ermo/props.py` (3 s).

| Arquivo | Objeto | Osso | Triângulos (teto) | Materiais |
|---|---|---|---|---|
| `props/rocadoura.glb` | `rocadoura` | `sec_arma` | **814** (820) | `madeira`, `ferro` |
| `props/rocadoura_leve.glb` | `rocadoura` | `sec_arma` | **270** (300) | os mesmos |

Os `.glb` saem com a origem na pega, sem esqueleto e sem textura. Reuso na engine: prenda no osso da mão com matriz identidade.

## Uso no modelo
```python
import props
ob = props.rocadoura("cheia", m)            # ou "leve"; m = materiais da paleta
props.posicionar(ob, arm)                   # peso 100% em sec_arma, no descanso
props.matriz_na_pose()                      # prop -> mundo na pose parada (alvos do design)
props.pega("ataque", "esquerda")            # centro da palma, no referencial do prop, em metros
```
- **Origem:** eixo do cabo no centro da palma direita, na pose parada (1160 da ponta de baixo).
- **Eixos:** +Z vai para a lâmina, -Y é o lado do bico, +X é a face com a emenda e o cravo, virada para cima na pose parada.
- `posicionar` supõe que `sec_arma` nasce com esses mesmos eixos e a cabeça no centro da palma. Senão, passe `mt`.
- `PEGAS` traz as posições ao longo do cabo (mm); `PEGAS_LOCAL`, os pontos 3D já com a curva do cabo.
- Atributo de face `zona` (`ZONAS`): cabo, ponta, encaixe, emenda, cravo, lâmina, fio, costas, escondido.

## Medidas (mm, medidas na malha cheia)
| | Design | Malha |
|---|---|---|
| Total / cabo | 1640 / 1280 | 1640,0 / 1280 |
| Seção do cabo; flecha | 34 × 30; 12 | 34,0 × 30,0; 12, para trás. Nós a 190 e 615, 4 a 4,5 de relevo |
| Encaixe | Ø 42 a 36, emenda 3 | Ø 41,2–42,4 a 36 (10 lados), 3,0 |
| Largura da lâmina: base, meio, antes da ponta | 62, 70, 45 | 62,0, 69,9, 44,6 |
| Espessura: costas, fio | 7, 1,5 | 7,0, 1,5 (na leve o fio fecha em aresta) |
| Curva: raio, bico | 95, 78 | 95,0, 78,0, fecha a 70° |
| Gancho | 48 × 26, a 95 | 48 × 26; a ponta fica a 95 do encaixe |

Os 78 do bico contam a partir da linha do fio, como os 26 do gancho contam a partir das costas. As costas
afinam de 7 para 1,5 nos últimos 62 antes do bico. Dois dentes no fio, de 2,2 e 3.

## UV
Bloco de 256 × 492 px num atlas de 1024, a partir de (0, 0): madeira embaixo (256 × 205, 5%), ferro em cima
(256 × 287, 7%). `uv_origem` desloca o bloco; `BLOCO_UV` guarda os retângulos. Cabo em 3 pedaços de 400,
com a costura para baixo. Densidade: madeira ~500 px/m, ferro ~570. Sem sobreposição; folga mínima de 5 px entre ilhas.

## Avisos
- **Cor da lâmina (Materiais):** com o corpo `#45474C` do design, a lâmina some no piso `#2A2D38` e sobra só o fio, que
  lê como gancho de cajado. Com `#8A8C90` (a chave `ferro`) ela aparece nas três vistas. A ficha usa esse tom na coluna da direita.
- **Mão direita parada:** a palma de 78 vai até 1199 e o encaixe começa em 1190. Recue a mão ~10 ou deixe o indicador na borda.
- **Pé do cabo:** com o eixo em z 0 e 46°, a borda de baixo entra 9 no chão.
