# Guiomar Nunes: cutelo de cozinha, tampa de barril e argola com chaves

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm.
Regravar os avulsos: `python3 personagens/guiomar-nunes/props.py` (~1 min). Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve (teto) | Materiais |
|---|---|---|---|
| `cutelo` | `sec_arma` | **550** / **146** (650 / 170) | `ferro`, `ferro__fio`, `madeira__cabo` |
| `tampa` | `sec_tampa` | **1104** / **256** (1200 / 330) | `madeira`, `madeira__dentro` |
| `chaves` | `sec_chaves` | **1249** / **196** (1250 / 230) | `ferro__chave`, `linho` |

Avulsos: `props/<nome>.glb` e `props/<nome>_leve.glb`, sem esqueleto, com pintura provisória.

## Uso
```python
import props as PR
p["cutelo"] = MO.de_prop(PR.cutelo(versao), c, "sec_arma", b["sec_arma"].matrix_local, PR.pintor_cutelo)
p["tampa"]  = MO.de_prop(PR.tampa(versao), c, "sec_tampa", b["sec_tampa"].matrix_local, PR.pintor_tampa)
p["chaves"] = MO.de_prop(PR.chaves(versao), c, "sec_chaves", np.array(PR.matriz_chaves()), PR.pintor_chaves)
PR.matriz_cutelo_na_pose(); PR.matriz_tampa_na_pose()        # prop -> mundo na pose parada
PR.chaves("cheia", quais=[4])                                        # só a chave de 150, com a argola
```

## Eixos e pegas
| Prop | Origem | Eixos |
|---|---|---|
| Cutelo | eixo do cabo na palma **direita**, a **65** do fim | +Z para a ponta (z 275); **-Y = fio**; ±X = chapas |
| Tampa | eixo da pega na palma **esquerda** | +Z ao longo da pega, para o batoque; **-Y = face de fora, a 77** |
| Chaves | alto da argola, no passador; pivô (-50, -225, 975) | pendem em -Z; -Y para fora da saia |

- Cabo do cutelo 31 × 24 na palma, 36 × 25 no fim. Pega da tampa Ø 27 a 29, com **38 livres** até a tábua e 164 entre as travessas.
- As matrizes de pose acertam todos os alvos do design a menos de 1. O **batoque fica no alto**, do lado de dentro do braço.
- **Chaves:** ocupam 15 atrás do pivô e 18 à frente. A saia tem de ficar 15 ou mais atrás de y -225. Um osso só: o leque é fixo.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Cutelo: total; lâmina; costas / fio | 340; 200 × 90; 4,5 / 1 | 340; 200 × 90 com a barriga de 5; 4,5 / 1 |
| Furo; rebites | Ø 12; 3 Ø 6 | furo vazado de oito lados; 3 por lado, 0,7 salientes; espiga de ferro à vista entre as talas |
| Tampa: disco; borda; chanfro | Ø 480 × 25; 8; 40 | Ø 479, com quatro mossas de 3,5 a 7; 25; 8; 40 |
| Tábuas; frestas | cinco, 70 a 115; 1,5 | 88, 112, 104, 78, 92, desniveladas até 1; 1,5, em V de 7 de fundo |
| Batoque; travessas | Ø 30 a 60 da borda, 8 fora; 380 × 36 × 48 a 200 | iguais; as pontas acompanham o chanfro |
| Argola; leque; altura | Ø 90; 120 × ~190; até z ~760 | Ø 88; 124; 224 com a argola, até z 751 |
| Chaves | nove, 150 a 62, três modelos, quatro com fio | iguais; um nó, dois nós, laço, três nós |

## UV, atributos e pintura
- UV único de 0 a 1 por malha, sem sobreposição nem espelho. Em 1024 px: cutelo 3254 px/m, tampa 1240 (por dentro 960), chaves 3850. No
  atlas de 2048, ~350, ~930 e ~300 px deixam tudo perto de 1130 px/m.
- `rel` da chapa do cutelo = (s, mm até o fio); `fio_y(s)` devolve a linha do fio. Metálico: ferro 0,92, chaves 0,90, fio 1,0; madeira,
  linho e ferrugem, 0. Cores do `design.json`.
- **Metal:** só lê como metal com painel claro e vão escuro (`props_base.estudio`), ou com céu e chão diferentes no jogo.
- **Na leve o fio claro tem 15, não 9, e rugosidade 0,34, não 0,18:** a 52° os 9 davam menos de meio pixel. É só cor; a malha é igual.
- A tampa leve é um disco só: frestas, cavilhas, talhos e giz são cor e relevo.

## Divergências e avisos
- **Marca de umidade:** foi pedida e o design não a tem na face de fora. Fiz uma linha de água na parte de baixo e um escorrido sob a
  rolha, em castanho frio, sem vermelho. Para tirar: `molha`, `linha` e `esc` em `pintor_tampa`.
- **Duas travessas**, como no design (o pedido dizia "travessa").
- **A pega assenta por cima das travessas**, não só entre elas: com 48 de travessa e 38 livres, o eixo cai 4 acima do topo. Fica num
  entalhe, com uma cavilha em cada ponta.
- **Plano do cutelo a 30°**, aprovado: é o padrão de `matriz_cutelo_na_pose()`. A 45° a chapa refletia o chão de trás e lia escura; a 30° pega
  o horizonte claro.
- **Argola e olhais em ferro de forja**, escuro e áspero (0,60 a 0,65). Só brilha (0,30) o arco de baixo da argola, do lado de cima, e o
  alto do vão de cada olhal, onde ferro roça ferro. É pedido do Diretor e vale sobre o "olhal lustroso" do design.
- **Leitura a 52°** (leve, ~18 mm por pixel): a tampa lê como madeira, com o tom das tábuas; as frestas, a rolha e os riscos separam-se a
  ~11 mm por pixel. Cutelo: a chapa lê clara, cinza-azulada, a 30°. Chaves: hastes escuras com um risco claro no arco
  da argola; não brilham como pontos claros.
- **Chaves encostadas:** há pares de até 8 triângulos que se tocam na cheia (12 na leve), entre olhais vizinhos e argola.
- **Arestas abertas** (cutelo 44, tampa 230, chaves ~110): dentro das frestas, das travessas, do cabo e dos olhais.
- **Não conferido:** dedos na pega e no cabo, folga da tampa ao vestido, chaves sobre a saia (faltam o corpo e a roupa dela).
