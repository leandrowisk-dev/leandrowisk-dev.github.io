# Dórdia Salgueiro: prato com vela, colar das nove casas e matraca

Código em `props.py` (base comum em `estudio/props_base.py`), conferência em `props.png`. Medidas em mm. Sem metal.
Regravar os avulsos: `python3 personagens/dordia-salgueiro/props.py`. Folha: `... props.py folha`.

| Função | Osso | Triângulos cheia / leve | Teto do design | Materiais |
|---|---|---|---|---|
| `prato_e_vela` | `sec_prato` | **572** / **98** | 500 / 150, com a chama | `barro`, `cera` |
| `chama` | `sec_chama` | **58** / **28** | | `chama` |
| `colar` | `mixamorig:Neck` no alto, `sec_colar` | **864** / **180** | 900 / 230 | `madeira`, `linho__cordel` |
| `matraca` | `mixamorig:Hips` | **516** / **68** | 500 / 120 | `madeira__matraca`, `linho__cordel` |
| **total** | | **2010** / **374** | 1900 / 500 | |

**Passa 110 na cheia**, no prato: a lasca é um corte de verdade na borda e os escorridos têm corpo. A folga do personagem (16 400 de 18 000)
cobre-o. Para cortar: `n = 17` em `prato_e_vela` para 13 tira uns 60.
Avulsos: `props/prato.glb` (a chama é filha do prato, no pivô dela), `props/colar.glb`, `props/matraca.glb` e os `_leve`.

## Uso
```python
import props as PR
p["prato"] = MO.de_prop(PR.prato_e_vela(versao), c, "sec_prato", M_prato, PR.pintor_prato_e_vela)      # M_prato: palma esquerda, eixos do mundo
p["chama"] = MO.de_prop(PR.chama(versao), c, "sec_chama", M_prato @ T(PR.PIVO_CHAMA), PR.pintor_chama)
p["colar"] = MO.de_prop(PR.colar(versao, caminho=laco), c, None, T(PR.PIVO_COLAR), PR.pintor_colar)    # None: já traz os dois grupos
p["matraca"] = MO.de_prop(PR.matraca(versao), c, "mixamorig:Hips", PR.matriz_matraca(cinto_mm=...), PR.pintor_matraca)
```

## Eixos e pega
- **Prato:** origem = centro da palma **esquerda**, +Z para cima, -Y para a frente. O fundo fica **12 acima** da origem (a carne da palma) e tem
  Ø 82: assenta inteiro na mão. Borda em z 32 a 34, r 65: é onde os dedos fecham, com 5 de grosso. `sec_prato` nivela, não a mão.
- **Chama:** pivô em (3,5; 4,2; 90), 4 abaixo da ponta do pavio: pode tombar e encolher sem o largar. Vai de z 90 a 130.
- **Colar:** `caminho` = laço em mm no mundo (T-pose), a começar na nuca e a descer pelo lado direito dela. `colocacao(caminho)` devolve o furo
  e os eixos de cada tabuinha. Cada tabuinha é rígida e fica inteira num osso só.
- **Matraca:** origem = meio do cinto, onde as laçadas prendem; -Y para fora da anca. Tomba 13° para trás, para não bater na coxa.

## Medidas na malha cheia
| | Design | Malha |
|---|---|---|
| Prato | Ø 130 × 22, borda 5, lasca 12 | iguais; a lasca corta a borda até à parede; marcas de roda e mancha de fogo pintadas |
| Vela | Ø 28, torta 4°, poça, escorridos | iguais; 52 à mostra acima da borda; dois escorridos de malha e três pintados; poça de 70 |
| Chama | 18 × 40 | igual, sólida e opaca |
| Tabuinhas | nove, ~48 × 26 × 6; seis no lado direito, três no fundo | nove feitios de 40 a 54, quina comida, furo, laçada; marcas a fogo pintadas |
| Matraca | tábua 210 × 95 × 16, batente 120 | iguais, com cabo de 62 da mesma tábua; tira de linho em cruz e nó |

## UV e pintura
- UV único de 0 a 1 por peça, sem sobreposição. Em 1024 px: prato 2400 a 2800 px/m (o fundo por baixo, 730), colar 3100, matraca 3000.
- **Emissão da chama: 1,2 e não 4,0.** Com 4 estoura e sai branca, sem o pé laranja; vi no render. `acender(ob, forca)` muda-a. A cor-base é preta: a
  chama não recebe luz.
- No colar, `loc` da tabuinha n = coordenadas dela + 1000 × (n + 1) em Y: é assim que a pintura escolhe a marca.

## Divergências e avisos
- **Roda com seis raios**, não quatro: com quatro lia como cruz.
- Ordem das marcas, do alto do lado direito ao fundo: escada, garfo, roda, dois riscos, casa, lua, seta, xis, pente. Traço simples, sem letra.
- **O laço padrão do colar é estimado.** O Modelador tem de passar o que assentar no vestido e no véu.
- O nó da nuca fica por baixo do véu; na leve não existe, nem as laçadas.
- Arestas abertas: laçadas, tiras e o pé da vela dentro da cera.
- Falta conferir no corpo: dedos à volta do prato, colar no peito, matraca na anca. O modelo ainda não existia.
