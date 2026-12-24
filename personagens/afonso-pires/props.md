# Afonso Pires: funda, pedra, bolsa, chocalho e faca

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm.
Regravar os avulsos: `python3 personagens/afonso-pires/props.py` (~2 min). Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve (teto) | Materiais |
|---|---|---|---|
| `funda` | cinco `sec_*`, por grupos | **1304** / **294** (1400 / 300) | `la` |
| `pedra` | `sec_pedra` | **120** / **40** (120 / 40) | `pedra` |
| `bolsa` | `sec_bolsa` | **656** / **190** (1000 / 260, com a correia) | `couro`, `pedra` |
| `chocalho` | `Hips` | **342** / **80** (350 / 80) | `ferro`, `la`, `couro` |
| `faca` | `Hips` | **268** / **56** (300 / 70) | `couro`, `ferro` |

Avulsos: `props/<nome>.glb` e `props/<nome>_leve.glb`, sem esqueleto, sem a textura final. **Projétil: `props/pedra.glb`**, 120
triângulos, atlas de 128, origem no centro.

**A correia de 38 não está aqui**: segue a capa e tem os pesos dela, é do Modelador. Sobram 344 / 70 triângulos do teto. Passa nas duas
presilhas da bolsa, em `ALCAS` = (±109, 0, 34) no referencial da bolsa; o vão é de 30 por ~10.

## Uso
```python
import props as PR
fu = PR.funda(versao)                                                # já traz os grupos de sec_arma, sec_funda_2, _malha, _solta1, _solta2
p["funda"] = MO.de_prop(fu, c, None, b["sec_arma"].matrix_local, PR.pintor_funda)
# a pedra nasce em (0, 0, PR.Z_PEDRA) do mesmo referencial, 100% em sec_pedra
p["pedra"] = MO.de_prop(PR.pedra(versao), c, "sec_pedra", b["sec_arma"].matrix_local @ Matrix.Translation((0, 0, PR.Z_PEDRA / 1000)), PR.pintor_pedra)
p["bolsa"] = MO.de_prop(PR.bolsa(versao), c, "sec_bolsa", np.array(PR.matriz_bolsa()), PR.pintor_bolsa)
p["chocalho"] = MO.de_prop(PR.chocalho(versao), c, "Hips", np.array(PR.matriz_no_cinto((85, y, 950), fora)), PR.pintor_chocalho)
p["faca"] = MO.de_prop(PR.faca(versao), c, "Hips", np.array(PR.matriz_no_cinto(ponto, fora, inclina)), PR.pintor_faca)
```
`ponto` = face de fora do cinto (26 × 3): as voltas do chocalho e o passador da faca abraçam-no.

## Eixos e origem
| Prop | Origem | Eixos |
|---|---|---|
| Funda | dedeira, na palma **direita** | +Z para a pedra; -X a corda presa, +X a de largar; Y = largura da trança |
| Pedra | centro | Z = os 38 |
| Bolsa | meio da boca (225, -40, 950) | +Z para cima; **-Y para fora**; X = comprimento |
| Chocalho, faca | face de fora do cinto | -Y para fora; o chocalho pende em -Z; +Z da faca = cabo |

## Funda: pivôs, pesos e limites (para o Animador)
No descanso está esticada e dobrada: a corda de largar volta à mão, ao lado da presa. Pivôs em `PIVOS` (referencial da funda):

| Osso (pai) | Pivô no descanso | Move | Dobra até |
|---|---|---|---|
| `sec_arma` (`RightHand`) | (0, 0, 0) | dedeira e a presa até 320 | a mão |
| `sec_funda_2` (`sec_arma`) | (-14,6; 0; 320) | a presa, de 320 a 668 | 120° |
| `sec_funda_malha` (`sec_funda_2`) | (-28, 0, 668) | malhete | 110° |
| `sec_funda_solta1` (`sec_funda_malha`) | (28, 0, 668) | a de largar, de 668 a 320; o eixo dela aponta para a mão | 110° |
| `sec_funda_solta2` (`sec_funda_solta1`) | (14,6; 6,5; 320) | a de largar, de 320 ao nó | 120° |
| `sec_pedra` (`sec_funda_malha`) | (0, 0, 685) | a pedra | fica |

- **Pesos misturados em 80 no meio de cada corda** (280 a 360, em curva suave), com anéis a cada 10 na cheia e a cada 20 na leve. **Junto ao
  malhete só em 24**, na corda, até metade: o pivô fica no fim dela, e com os 80 do design a corda saía em S. O pano é rígido.
- **Dobre em volta de Y local** (a face larga da trança). De lado a trança vira de cutelo e enruga. A 100° perde um terço da grossura no meio
  da curva, a 120° metade.
- Ao longo da corda, 1 grau em `sec_funda_2` são ~6 no malhete.
- `PR.na_pose()`, `PR.girando()` e `PR.aberta()` devolvem {osso: matriz descanso -> mundo, em mm} das três formas, calculadas dos pontos da
  mão e do malhete. Servem de chave ou de alvo. Na pose parada as dobras são 92° e 102°, a pedra cai em (120, -430, 930) e o ponto mais baixo em z 691.
- **Nó na palma:** de 1 a 19 o nó tem de ficar no polegar. `sec_funda_solta2` está no fim da cadeia: trave por posição (o nó fica a 12 da dedeira).
- **Pedra:** nada além dela tem peso em `sec_pedra`, e ela não tem outro. Encolhe para o próprio centro, dentro do malhete. Chaves
  como no design: 1 no 19, 0,001 no 20, 1 no 45.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Cordas | 640 cada, 12 × 5 | 639; 12 × 5; na leve 14 de largo (o design deixa ir a 14) |
| Dedeira; nó | laço de 34; Ø 13 | 34 por dentro, 44 por fora; Ø 13 |
| Malhete | 120 × 70, fundo 18 | 120 ao longo do arco, 70, 18, 5 de grosso |
| Mão ao centro da pedra; aberta | 690; ~1400 | **685**; ~1410 |
| Pedra | 52 × 46 × 38, ~120 g | 52 × 46 × 38, 45 cm³, ~119 g |
| Bolsa | 240 × 200 × 110 | 235 × 200 × 102 (217 na boca); quatro pedras (duas na leve) |
| Chocalho | 60 × 50 × 34, asa 16, lã 14 fora | iguais |
| Faca | cabo 95, bainha 130 | iguais |

## UV, atributos e pintura
- UV único de 0 a 1, sem sobreposição nem espelho. Em 1024 px: funda 3570 px/m, bolsa 1840, chocalho 6830, faca 6620, pedra 9480.
- `tranca3(u, t)` em `props.py` é a trança chata de três: serve à lã de outros. `rel` do malhete = (mm do eixo, mm ao longo). `granito(L)` é a
  pedra; a bolsa usa-a também.
- Cores do `design.json`. Ferro escuro e áspero (0,50 a 0,64), metálico 0,85; claro só na beira da boca e no alto da asa. Ferrugem, 0.

## Divergências e avisos
- **Pedra a 685, não 690:** com 690 furava o malhete, que tem 5 de grosso. Encosta no pano sem sair por fora.
- **Não há fio claro:** a faca nunca sai e o design manda não modelar a lâmina. O claro do metal ficou no chocalho.
- **Projétil igual à pedra cheia:** o atlas de `pedra.glb` tem 128, como pede o design; os outros têm 512 a 2048.
- **Leitura a 52°** (leve, ~18 mm por pixel): a funda lê como um V claro e o malhete como ponta mais clara; não foi preciso clarear a lã. As
  duas pedras leem na bolsa. O chocalho é um ponto escuro; a lã na boca só se vê de frente e de baixo.
- **Aberto de propósito:** pontas das cordas (dentro dos nós), presilhas e voltas de couro.
- **Não conferido nesta etapa** (visto depois, em `animacao.md` e `revisao.md`): dedos na dedeira e no nó, volta por cima da cabeça sem tocar no capuz, bolsa contra a capa, assento no cinto (faltam o
  corpo e a roupa dele).
