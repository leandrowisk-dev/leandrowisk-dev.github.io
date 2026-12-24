# Martim Peres: forcado e chapéu

Código em `props.py` (base em `estudio/props_base.py`; chapéu em `camponeses/comum/chapeu.py`), conferência em `props.png`. Medidas em mm. Sem metal.
Regravar os avulsos: `python3 personagens/martim-peres/props.py`. Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve (teto) | Materiais |
|---|---|---|---|
| `forcado` | `sec_arma` | **1220** / **328** (1400 / 360) | `madeira`, `madeira__dentes` |
| `chapeu` | `sec_chapeu` | **1782** / **374** (1900 / 420) | `palha`, `burel` |

A **fita da Aldonça** não está aqui: no `design.json` ela é `vestir` (`avental.fita_pano` e `no_pano`), fica com o Modelador.
Avulsos: `props/<nome>.glb` e `props/<nome>_leve.glb`, sem esqueleto, com pintura provisória. Reuso: prenda no osso com matriz identidade.

## Uso
```python
import props as PR
p["forcado"] = MO.de_prop(PR.forcado(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_forcado)
p["chapeu"] = MO.de_prop(PR.chapeu(versao), c, "sec_chapeu", PR.matriz_chapeu((0, y, 1765)), PR.pintor_chapeu)
PR.matriz_na_pose()                                      # forcado -> mundo na pose parada, dentes para cima
PR.matriz_na_pose(dir, esq, "ataque_no_acerto", giro=40) # outra pega; `giro` em volta do cabo
PR.pega("andar_correr", "esquerda"); PR.ponta("m")       # palma (m); ponta de um dente (mm): "e", "m", "d"
```

## Eixos e pegas
**Forcado:** origem = eixo do cabo no centro da palma **direita** parada (s 440). +Z para os dentes, **+X = para onde os dentes curvam**
(para cima), **+Y = dente direito**. Osso igual ao da pá da Maria: `("sec_arma", "RightHand", pal, pal + [-.10, 0, 0], (0, -1, 0))`.
Raio do cabo na palma: 16 em X e 17 em Y.

| Pega | Direita, do pé; ponto local (x, y, z) | Esquerda, do pé; ponto local |
|---|---|---|
| parada | 440; (0, 0, 0) | 893; (-3,7; 1,8; 453) |
| andar e correr | 440; (0, 0, 0) | 880; (-3,6; 2,0; 440) |
| golpe, recuo | 180; (-1,3; -6,1; -260) | 620; (-1,0; 2,6; 180) |
| golpe, erguido | 180; idem | 480; (-0,1; 0,7; 40) |
| golpe, acerto | 180; idem | 400; (0; -0,8; -40) |

O cabo é curvo: ao correr a mão, use `pega`, não o +Z. Com as palmas exatas nos alvos, o pé sai a 11 do alvo e a forquilha a 14.
A ponta do meio sai em (424, -1066, **812**): o alvo do design (z 742) não conta a curva de 65 dos dentes.
Pontas locais: esquerda (63, -141, 1234), meio (62, -16, 1260), direita (58, 117, 1224).

**Chapéu:** origem = centro da copa no plano da aba; +Z para cima; -Y frente. `matriz_chapeu` já tomba 6° para trás.
Vão de dentro: 176 × 204 a 58 de altura; o forro da copa desce até z 65 a 76, porque o alto é afundado: **confira o cocuruto**.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Forcado: total; cabo; junto à forquilha | 1700; 35 × 32; 30 × 30 | 1700; 35 × 32 (±1,5, raspado à mão); 30 × 30 |
| Curva; nós; pé | 14; 2, com 3 fora; arredondado | 14 para +Y, a meio; 2 tocos cortados, em s 655 e 1178; Ø 36, com quina gasta |
| Forquilha | 1360 a 1430, até 48 × 34 | **48 × 34 em s 1374**, e continua a abrir (ver abaixo); axilas em s ~1407 (esq.) e ~1427 (dir.) |
| Dentes, medidos de s 1380 | 320; raiz 26; ponta 13; abertura 260; sobem 65 | 328, 328 e 316; 25 a 26; 13 a 14; **258**; 61 a 66 |
| Pontas; casca | 50 queimados + 30; 40 | iguais; lasca de 40 a 60, solta 2, com farrapos pintados em volta |
| Chapéu: total; copa; dentro; altura | 450 × 470; 186 × 212; 178 × 204; 95 | 451 × 468; 185 × 213; 176 × 204; 93, com o alto afundado 14 |
| Queda; onda; mordida; fita | 7° e 14°; 9; 60 × 24; 22 | iguais; 60 × 24 com 6 fiapos; 22, com sobra cosida atrás à esquerda |

**Galho, não tridente:** o cabo e os três dentes são uma pele só, soldada; a junta sai de uma união macia dos três eixos. O esquerdo nasce 20 mais
baixo e tem cotovelo; o do meio desvia-se dele; o direito é mais fino e 12 mais curto; cada ponta gastou para um lado.

## UV, atributos e pintura
- UV único de 0 a 1 por prop, sem sobreposição nem espelho. Em 1024 px: forcado ~1800 px/m, chapéu ~1250. No atlas de 2048, lados de
  **630 e 880 px** deixam os dois perto de 1100 px/m. O avesso do chapéu tem 60% da densidade e o forro da copa 40%.
- `zona`, `loc` e `rel` como nos outros props. No forcado, `loc` em mm (s = z + 440); na palha, `rel` = (ângulo, mm pela trança).
- `pintor_forcado` guia o veio por dente (`_galho_de` diz a que galho o texel pertence). Pega 0,44, dentes 0,40 por cima, queimado 0,82.
- Na leve, nós, casca e fita do chapéu são só pintura.

## `comum/chapeu.py`: o chapéu de qualquer um
`CH.Feitio(copa, altura, aba, cai, onda, borda, alto, aneis, mordida, fita...)` + `CH.chapeu(F, versao, mats, amarra)`, com `amarra` = `"cordao"`,
`"fita"` ou `None`, e `CH.pintor(F, cores, velha, cordao, fita)`. **`Feitio()` sem nada é o da Constança:** comparei com o `props.py` dela, cheia e
leve, com e sem cordão: vértices, faces, UV, normais e pintura com diferença **zero**. Os arquivos dela não mudaram.

## Divergências e avisos
- **Aba de 130, não 140:** o pedido desta rodada dizia 140; `design.md` e `design.json` dizem 130 (450 × 470). Fiquei com o design.
  Para 140: `aba=(235, 245)` no `FEITIO`.
- **Forquilha mais larga que 48:** três dentes de raiz 26 lado a lado pedem ~75 antes de se separarem. Passa de 48 em s 1374 e chega aí a ~75.
- **Arestas abertas** só em peças enterradas ou soltas: nós e casca (36 no forcado), fita e pontas de palha no chapéu.
- Dedos no cabo e chapéu na cabeça: conferidos no modelo e nas animações (`revisao.md`).
