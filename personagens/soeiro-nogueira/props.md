# Soeiro Nogueira: vara de puxador, pano de sinal e corda

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm; `s` = distância ao pé da vara. Sem metal.
Regravar os avulsos: `python3 personagens/soeiro-nogueira/props.py`. Folha: `... props.py folha`. Pano contra a vara: `... props.py folgas`.

| Função | Osso | Triângulos cheia / leve | Teto do design | Materiais |
|---|---|---|---|---|
| `vara` | `sec_arma` | **476** / **108** | 600 / 130 | `madeira`, `madeira__molhada` |
| `pano_de_sinal` | `sec_arma` (gola e fio), `sec_pano_1`, `sec_pano_A`, `sec_pano_B` | **790** / **156** | 700 / 170 | `tijolo` |
| vara e pano | | **1266** / **264** | 1300 / 300 | |
| `corda` | pesos da túnica | **884** / **196** | 900 / 200 | `corda` |

O pano passa 90 do dele na cheia, com o que a vara poupa: é o objeto de leitura, e o nó e as pregas precisam de forma.
Avulsos: `props/vara_com_pano.glb`, `props/corda.glb` e os `_leve`. O pano, no avulso, vai no descanso (tiras em -X), sem ossos.

## Uso
```python
import props as PR
A = b["sec_arma"].matrix_local
p["vara"] = MO.de_prop(PR.vara(versao), c, "sec_arma", A, PR.pintor_vara)
p["pano_de_sinal"] = MO.de_prop(PR.pano_de_sinal(versao), c, None, A, PR.pintor_pano_de_sinal)   # None: já traz os quatro grupos
co = PR.corda(versao, caminhos=[volta1, volta2])           # linhas fechadas em mm, já assentadas na calha; origem do mundo
PR.PIVOS                                                   # cabeça (mm, no referencial da vara) e pai de cada osso do pano
PR.matriz_na_pose(), PR.matriz_na_tpose()                  # vara -> mundo
PR.pano_a_prumo(vara_no_mundo, para=(0, 0, -1))            # matriz local de `sec_pano_1`: giro **e** posição
```

## Eixos e pegas
Origem = eixo da vara no centro da palma **direita** parada (s 680); +Z para a ponta do pano; +X para cima na T-pose; tiras em -X, largura em Y.
A vara entorta 16: a palma segue o eixo real, `pega(s)` dá o ponto. Apoio na almofada em **s 1050**, 18 de raio ali.

| Pega | Direita, s (z local) | Esquerda, s (z local) | Ø |
|---|---|---|---|
| parada, andar, correr | 680 (0) | | 40 |
| golpe | 1250 (570) | 770 (90) | 37; 40 |
| `alert` | 1100 (420) | 1500 (820) | 38; 36 |
| `order` | 1100 (420) | | 38 |

## Pano: o que o Animador precisa saber
- **`sec_pano_1` leva giro e posição.** O nó anda à volta da vara para ficar do lado de baixo; `pano_a_prumo` devolve as duas coisas. Só com o
  giro, as tiras atravessam a madeira quando a vara roda na mão.
- Medido na cheia, a prumo, com a vara de -90° a 90° e 8 rolamentos: o pano entra na madeira **0** de -45° a 90°, 0,8 a -60° e 1,8 a -75° (ponta para
  baixo, encostado à gola: não se vê).
- `deita_max=80`: com a vara a prumo as tiras descem coladas a ela, a 10° do eixo, e não por dentro.
- Pivôs no referencial da vara: `sec_pano_1` (-21, 0, 1570); `_A` (-171, 16, 1570); `_B` (-171, -16, 1570). A A tem 560, a B 500.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Vara: comprimento; Ø pé, mão, ponta; curva | 2350; 44, 38, 28; 16 | iguais; faces rasas de enxó, nenhum cilindro |
| Linha da água; pega polida; cal no pé | s 1300; 600 a 1350; 60 | iguais, pintadas; a cal acaba em crosta gretada e salpicos |
| Tiras | 560 e 500 × 85 | iguais, 2 de grosso, uma prega funda ao comprido, apanhadas no nó |
| Atado | s 2250, gola e fio cru | ranhura, gola de 60, três voltas de fio, nó, ponta de fio solta |
| Corda | Ø 34, três pernas, sulco 5, passo 46 | iguais; o sulco é relevo pintado e o contorno segue-o; nó chato com duas pontas |

## UV e pintura
- UV único de 0 a 1 por peça, sem sobreposição. Em 1024 px: vara 1640 px/m, pano 1600 a 2700, corda 1500.
- Um pintor por peça (`pintor_<peça>`): cor, rugosidade, metal e relevo em mm. A torção da corda vem de `rel` (ângulo, comprimento), por isso
  segue qualquer caminho. `torcida()` serve a quem quiser o relevo na geometria.

## Divergências e avisos
- **A corda é `vestir`**, logo do Modelador: aqui vai a função. O caminho padrão é estimado; passe as voltas já assentadas na calha, com
  `no_em` no ponto do nó. Sai sem pesos.
- **Fivelas: nenhuma.** O design fecha o cinto com nó de couro.
- **Fio cru e pesponto do pano** não têm cor própria no design: usei `cores_pintadas.pedra.gola_crista`. Se o Designer quiser outra, é uma linha.
- **Pé felpudo:** as fibras são pintadas sobre um pé esbeiçado. Em espigões de malha pareciam dentes.
- Arestas abertas: beiras da gola e das tiras, pontas do fio e da corda.
- Falta conferir no corpo: dedos à volta da vara, vara na almofada, corda na túnica. O modelo ainda não existia.
