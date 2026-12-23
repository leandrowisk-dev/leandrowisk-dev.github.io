# Pero Anes: mangual e alecrim

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm. Sem metal.
Regravar os avulsos: `python3 personagens/pero-anes/props.py`. Folha: `... props.py folha`. Tabela de ângulos: `... props.py angulos`.

| Função | Osso | Triângulos cheia / leve | Materiais |
|---|---|---|---|
| `cabo` (com capuz e alça) | `sec_arma` | **740** / **156** | `madeira`, `couro__cru` |
| `elo` | `sec_elo` | **360** / **64** | `couro__cru` |
| `pirtigo` (com capuz e alça) | `sec_pirtigo` | **582** / **124** | `madeira__pirtigo`, `couro__cru` |
| **mangual** | | **1682** / **344** (teto 1820 / 420) | |
| `alecrim` | pesos da camisa | **255** / **52** (260 / 60) | `alecrim` |

O design separa "elo e alças" (420 / 90). Aqui cada alça vai com a sua madeira, porque está no osso dela; a soma cabe no teto.
Avulsos: `props/mangual.glb` (pírtigo filho do elo, elo filho do cabo, cada um no seu pivô), `props/alecrim.glb` e os `_leve`.

## Uso
```python
import props as PR
A = b["sec_arma"].matrix_local; E, P = PR.elos()           # em linha
p["cabo"] = MO.de_prop(PR.cabo(versao), c, "sec_arma", A, PR.pintor_cabo)
p["elo"] = MO.de_prop(PR.elo(versao), c, "sec_elo", A @ E, PR.pintor_elo)
p["pirtigo"] = MO.de_prop(PR.pirtigo(versao), c, "sec_pirtigo", A @ E @ P, PR.pintor_pirtigo)
PR.matriz_na_pose()                                        # cabo -> mundo na pose parada
PR.elos(dobra_elo=40, dobra_pirtigo=35, rumo=90)           # matrizes locais dos dois ossos, já com o escorrego
PR.escorrega_elo(R), PR.escorrega_pirtigo(R)               # só o deslocamento (m) para um giro R qualquer
```

## Eixos e pegas
**Cabo:** origem = eixo no centro da palma **direita** (s 330); +Z para a ponta; +X para cima; `sec_arma` como o da pá da Maria.
**Elo:** origem em z local **1182** do cabo. Fica no plano XZ. **Pírtigo:** origem **66** adiante; a madeira vai de z 12 a 732;
**+X = face batida**. Na T-pose os três têm os mesmos eixos, em linha. Raio do cabo na palma: 16.

| Pega | Direita, do pé; ponto local (x, y, z) | Esquerda, do pé; ponto local |
|---|---|---|
| parada; andar e correr; golpe alto | 330; (0, 0, 0) | 700; (-1,1; 3,4; 370) |
| golpe de lado | 330; idem | 620; (-0,6; 3,0; 290) |
| golpe, acerto | 330; idem | 600; (-0,6; 2,9; 270) |
| morte, bengala | 900; (-2,2; 3,5; 570) | 1050; (-2,7; 2,5; 720) |

Com as palmas exatas nos alvos do design, o pé sai a 3 do alvo e a ponta a 11. Na pose parada, com o pau a prumo, a dobra total é de **99°**.

## Limites para o Animador
Medido na malha cheia, de 0 a 170° no total (metade em cada junta), em 8 rumos. Valor = quanto o couro entra no couro no pior rumo.

| Dobra total | 0 a 50 | 60 a 110 | 130 | 150 | 170 |
|---|---|---|---|---|---|
| **giro + escorrego** | 0 | 0,1 | 0,5 | 1,1 | 2,2 |
| só giro | até 0,5 | 0,6 a 1,9 | 2,4 | 2,7 | 2,7 |

- **O pau nunca cruza o cabo**: 0 cruzamentos de 0 a 170°, e em 2304 combinações desiguais (0 a 85° em cada junta, rumos iguais ou opostos, cheia e leve).
- **Use até 75° por junta** (150° no total, o limite do design): 1,1 no pior rumo, escondido na curva da tira. **Teto: 85°**. A partir de 105°
  entra 4 ou mais e o elo bate no capuz: não passar.
- Nos rumos puros (±X e ±Y) o escorrego deixa **0** até 85° por junta; o que sobra só aparece nos rumos em diagonal.
- **Escorrego:** duas tiras não rodam no mesmo ponto: uma rola na outra. `elos()` põe isso na **posição** de `sec_elo` e `sec_pirtigo`,
  no máximo 6,3. Se gravar só o giro, o erro fica na linha "só giro", invisível na câmera do jogo. Escala: sempre 1.
- **Torção** do pau no próprio eixo: até 20° sem se tocar em linha, 0,6 a 30°, 2,3 a 60° (limite do design). Dobrado a 75 + 75, some até 1,8.
- Esticado, sobra **0,25** de folga entre as tiras: sob peso não há vão à vista.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Cabo: comprimento; Ø pega; ponta; curva | 1500; 32; 30; 8 | 1500; 31 a 33; 30; 8, com o eixo a voltar à reta do pivô nos 250 finais |
| Capuz do cabo; do pírtigo; alça | 90; 85; 24 | 90; 85; couro de 2,6; alça de tira Ø 5,2, **18 acima da madeira** |
| Elo | 78 × 28, tira 7 | **78 × 28**, tira 7 (6,6 onde roça, 8 na emenda), emenda cosida com 4 pontos |
| Pírtigo: comprimento; Ø em cima, a 2/3, na ponta | 720; 42; 48; 44 | 720; 42 (47 com o capuz); 48; 44 |
| Lascas; vão entre madeiras | 200 finais; 90 | 5 levantadas até 4, mais cicatrizes pintadas; 90 |
| Alecrim | 90 × 28 | 97 × 26, 14 de fundo; 50 agulhas aos pares, quatro caídas |

## Alecrim
Origem = meio do raminho, **no pano** (y 0); **+Z para a ponta, que sai do ombro**; **+Y para fora do pano**. Dois pontos de linha crua em z -15 e 8
entram 0,6 no pano; prenda-o com os pesos da camisa num ponto só (z -4): rígido, senão as agulhas esticam. A ponta levanta 8 do pano.

## UV, atributos e pintura
- UV único de 0 a 1 por peça, sem sobreposição nem espelho. Em 1024 px: cabo 2160 px/m, pírtigo 2650, elo ~12500, alecrim ~11300. No atlas de
  2048, lados de **520, 425, 90 e 100 px** ficam perto de 1100 px/m; dê **130 a 160** ao elo e ao alecrim se sobrar.
- Um pintor por peça, `pintor_<peça>`. Pegas 0,40 em s 230 a 430 e 600 a 800; face batida 0,38; couro 0,72 e 0,45 onde roça.
- Na leve, amarra, costuras e lascas são pintadas; cada tufo do alecrim é um molho de agulhas pintado.
- As três peças do mangual pintam-se **uma a uma**: `couro__cru` repete-se e a textura de uma tomaria o lugar da outra no avulso.
  Só no `mangual.glb` os materiais levam o nome da peça no fim (`couro__cru_elo`).

## Divergências e avisos
- **Tira da alça redonda e fina (5,2), não fita larga:** uma fita de 15 furava o elo logo a 20°.
- **Lado de fora do capuz:** a costura fica em -X (por baixo na pose parada) e o nó da amarra em cima.
- **Arestas abertas:** capuzes por dentro da madeira, pontas da amarra e agulhas de duas faces.
- **Não conferido:** dedos fechados no cabo; costura do alecrim na camisa. Dependem do Modelador.
