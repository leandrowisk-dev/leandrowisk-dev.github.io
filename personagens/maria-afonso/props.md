# Maria Afonso: pá de forno e carimbo

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm. Ela não tem metal.
Regravar os avulsos: `python3 personagens/maria-afonso/props.py` (~1 min). Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve (teto) | Materiais |
|---|---|---|---|
| `pa` | `sec_arma` | **908** / **264** (1000 / 300) | `madeira`, `madeira__paleta` |
| `carimbo` (com o cordão) | `sec_carimbo` + `mixamorig:Spine2` | **498** / **97** (500 / 100) | `madeira__carimbo`, `linho` |

Avulsos: `props/<nome>.glb` e `props/<nome>_leve.glb`, sem esqueleto, com pintura provisória.
Reuso na engine: prenda no osso com matriz identidade; para largar no chão, solte o objeto.

## Uso
```python
import props as PR
p["pa"] = MO.de_prop(PR.pa(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_pa)
ca = PR.pesar_carimbo(PR.carimbo(versao, cordao=pontos))      # pontos: a volta medida por cima da gola
p["carimbo"] = MO.de_prop(ca, c, None, mt, PR.pintor_carimbo) # None: o prop já traz os pesos
PR.matriz_na_pose()                                # pá -> mundo na pose parada, face para cima
PR.matriz_na_pose(dir, esq, "ataque_no_acerto", giro=95)      # outra pega; `giro` em volta do cabo
PR.pega("andar_correr", "esquerda")                # centro da palma (m), sobre o eixo real
```

## Eixos e pegas
**Pá:** origem = eixo do cabo no centro da palma **direita** parada (s 500). +Z para o disco, **+X = face de cima**, ±Y = largura.
Na T-pose o osso é `("sec_arma", "RightHand", pal, pal + [-.10, 0, 0], (0, -1, 0))`: é o do Estêvão com a **cauda para o outro lado**,
senão a face fica para baixo. Raio do cabo na palma: **15** (o cabo tem 34 na largura e 30 na altura).

| Pega | Direita, do pé; ponto local (x, y, z) | Esquerda, do pé; ponto local |
|---|---|---|
| parada | 500; (0, 0, 0) | 950; (-2,1; 2,2; 450) |
| andar e correr | 500; (0, 0, 0) | 900; (-1,8; 2,3; 400) |
| golpe, recuo | 180; (-0,6; -4,9; -320) | 620; (-0,3; 1,3; 120) |
| golpe, acerto | 180; idem | 350; (0; -2,1; -150) |
| golpe, fim da varrida | 180; idem | 600; (-0,2; 1,1; 100) |

O cabo é curvo: ao correr a mão, use `pega`, não o +Z. Com as palmas exatas nos alvos do design, o pé sai a 6 do alvo e o disco a 15.

**Carimbo:** origem = furo do cabinho. **-Y = face riscada, para fora**; +Z para cima; o cabinho vai até y +18 e é ele que encosta no
avental: ponha a origem **18 à frente do pano**. Alto do disco em z +35, nó em z +40.
`pesar_carimbo`: até 110 acima do furo é tudo `sec_carimbo`; de 110 a 235 passa para `Spine2`.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Pá: total; cabo; pé | 2050; 34 × 30; Ø 38 | 2050; 34 × 30 (±0,5 de plaina); Ø 38 |
| Curva da vara | 10 | 10 para +Y, no meio |
| Pescoço | 62 × 14, 120 por baixo da paleta | iguais; a ponta afina para 5 |
| Paleta: Ø; meio; borda; chanfro | 310; 18; 7; 60 | 309; 18; 7; 60, **todo na face de cima**; por baixo é lisa, para deslizar |
| Cravilhas; dentes; racha | 3 de Ø 9, 2 fora; até 4; 70 | iguais; 4 e 3; 70, aberta de lado a lado da tábua |
| Carimbo: disco; cabinho; sulco; cordão | Ø 70 × 14; 31 × Ø 18; 2,5; 3 | iguais; Ø 15 junto ao disco, para o cordão assentar |

## UV, atributos e pintura
- UV único de 0 a 1 por prop, sem sobreposição nem espelho. Em 1024 px: pá 1383 px/m, carimbo 3665. No atlas de 2048, lados de
  **780 e 310 px** deixam os dois perto de 1100 px/m.
- `zona`, `loc` e `rel` como nos outros props. `loc` da pá em mm no referencial do prop (s = z + 500).
- `pintor_pa` e `pintor_carimbo` são a receita por texel, com as cores do `design.json`. Pega 0,46 de s 120 a 1000, mais escura
  nas duas palmas; arco queimado de 25 com carvão na borda; farinha no poro. Na leve, cravilhas, racha e sulcos são pintados.

## Divergências e avisos
- **Carimbo de face para a frente é licença:** pendurado só pelo furo do cabinho, ele viraria a face para baixo. Assim lê a 52° e de
  frente. Se quiser peso, incline até 15° para baixo pela matriz.
- Volta do cordão padrão estimada pelo design (gola em z 1450 e 1482): passe a sua, senão ela atravessa a gola.
- **Arestas abertas** (24 na pá, 22 no carimbo): bases de cravilha e pontas do cordão, enterradas.
- **Não conferido:** dedos fechados no cabo. Depende da mão posada do Modelador.
