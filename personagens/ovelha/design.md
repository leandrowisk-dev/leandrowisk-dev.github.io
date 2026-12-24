# Ovelha — Design

- **Quer:** erva e estar encostada às outras. Vai para onde a da frente vai.
- **Teme:** tudo o que venha depressa, e ficar de fora do novelo. Foge em bando, sem escolher para onde.
- **Avisa:** as cabeças sobem todas ao mesmo tempo. A seguir correm.

Medidas em milímetros. Frente = -Y, esquerda dela = +X, chão em z 0. Esqueleto **de casco**, sem nenhuma mudança: [`../animais/esqueletos.md`](../animais/esqueletos.md). É o primeiro da família: boi, mula, cabra e corço partem dela.
Números de tela são calculados (17 por pixel); nada foi renderizado. **Aparece às dezenas:** é a malha mais barata das que têm ossos.

## 1. Silhueta e leitura
**"O novelo."** Uma bola comprida cor de pão, com uma cabeça escura pendurada à frente e quatro paus por baixo.

| Parte, câmera a 52° | A 64 px | Se não aparecer |
|---|---|---|
| Velo | **oval de 47 × 25 px** | nunca afinar a cintura: o velo não tem cintura |
| Cabeça | 9 × 7 px, escura | escurecer a cara, não aumentar |
| Orelhas | risco de 18 px, na horizontal | alargar até 40 |
| A pastar | a cabeça some à frente do oval e ficam as orelhas | |
| Em rebanho | cada uma separa-se pela **sombra debaixo do velo** e pela cabeça | escurecer a barriga na cor |

**Valores** (chão 0,03 a 0,05): velo **0,36**, fundo da mecha 0,12; cara 0,03; perna 0,04. Estêvão (velo no colete) é mais claro, 0,54, e tem pernas de gente.

## 2. Corpo
**650 na cernelha** com o corpo nu a 620; velo por cima até 665. Fêmea, sem cornos. ~38 kg.
| Medida | Valor |
|---|---|
| Ponta do ombro à nádega, nu | 690 |
| Velo | 800 de comprido, **420 de largo**, de z 290 a z 665; 45 a 60 de grosso |
| Cabeça | 200 × 95; perfil um pouco arqueado; testa com um tufo |
| Orelha | 100 × 35, na horizontal, cai 8° |
| Pescoço | 256 de osso: **o nariz tem de chegar ao chão**; velo até a nuca |
| Canela | 24 de grosso; casco 45 × 38, **fendido**, dividido só na pintura |
| Cauda | 190 mais a lã, até o jarrete: não se cortava |

- **As pernas saem do velo já finas:** o cotovelo e o joelho ficam dentro da lã. O que se vê é antebraço, carpo, canela; atrás, perna, **jarrete** e canela.
- Pernas a 140 uma da outra; joelhos de trás um pouco para fora.
- **Olho de lado,** com a pupila deitada; só de perto.

## 3. Lã
Lã churra: comprida e lisa em **mechas pontudas que caem**, não carapinha de peluche.
- **O velo é um volume só,** com ondas largas na malha e a beira de baixo irregular (±20): é dali que nasce a leitura de lã.
- **Dez pontas de malha** na beira de baixo e no peito, de 30 a 50, mais o tufo da testa.
- Mechas pintadas de 50 × 18, a descer do dorso, que se **abre ao meio numa risca**. Fundo escuro na cor.
- Sujidade: barro seco na barriga, na nádega e na cauda; palha presa em dois sítios. Limpo, não ferido.

| Chave | Hex | Uso |
|---|---|---|
| `la` | #B59E78 | **dominante**: velo |
| `cara` | #3B3028 | cara, orelhas, pernas |
| `barro` | #7A654A | sujidade |
| `casco` | #2A2420 | casco, nariz |
| `olhos` | #8A6A32 | olhos |

**Superfícies:** lã 0,95, ponta da mecha #CBB48C, fundo #6A583E; pelo curto da cara 0,80, com luz #574A3E na testa e no nariz; casco 0,55. Metal 0. Fonte: `texturas.la_feltrada`, com mechas desenhadas.

## 4. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30. Só três; o resto é do jogo.
| Ação | Quadros | Segundos | O que faz |
|---|---|---|---|
| `idle-loop` | 120 | 3,97 | **pasta**: ver abaixo |
| `walk-loop` | 31 | 1,00 | **passo**, cabeça a z ~600, a acenar 25 com cada mão; o velo balança 2 quadros atrasado |
| `run-loop` | 14 | 0,43 | **galope transverso**, um voo só; pescoço esticado, garupa a saltar 60 |

| | Passada | Velocidade | Ordem e apoio |
|---|---|---|---|
| `walk-loop` | 0,70 m | **0,70 m/s** | pé E 1, mão E 9, pé D 16, mão D 24; 19 quadros de apoio, nunca menos de 2 no chão |
| `run-loop` | 1,50 m | **3,46 m/s** | pé D 1, pé E 3, mão D 6, mão E 8, no ar do 12 ao 14; 4 de apoio |

**`idle-loop`:** mão esquerda 170 à frente e direita 90 atrás; o peito desce 70 **entre as escápulas**, que sobem; pescoço quase a prumo, **nariz a z 20**. Arranca erva no 8, 20, 32, 52 e 64: a cabeça puxa 25 para trás e o queixo roda de lado. Do 78 ao 104 levanta a cabeça até z 480 e rumina
três vezes, a olhar em frente; volta no 120. Uma orelha sacode no 44.
**Cabeças que sobem juntas:** o jogo consegue o aviso ao saltar todo o rebanho para o quadro 88 desta ação.
Comece cada uma num quadro sorteado, ou pastam em coro.

**Fugir:** o `run-loop` pode tocar de 0,75 a 1,2 (2,6 a 4,2 m/s).

## 5. Orçamento e variação
Leve **1 180** de 1 200, 1 malha, 1 material, atlas 256, 28 ossos, até 0,5 MB. Cheia de trabalho até 4 000, atlas 512.
**Variação, sem malha nova:** escala 0,90 a 1,08; cor toda por 0,85 a 1,08; **uma em cada doze é preta**: cor toda por (0,30; 0,28; 0,28). Espelhar a sujidade não vale a pena.
**Peso no arquivo:** nas três ações, gravar só os giros que mudam; `queixo` e orelhas não têm chave em `run-loop`.

## 6. Notas para o Modelador
**Essencial, nesta ordem:** oval sem cintura; cabeça escura; jarrete e carpo no lugar; beira de baixo irregular; orelhas na horizontal.
**Pode simplificar:** barriga (fechada, plana), dentro da boca (não abre: rumina fechada), dedos do casco.
**Teste:** a pastar, o velo do pescoço não pode rasgar na garganta: quatro laços entre `peito` e `pescoco_1`.
**Não incluir:** caracóis de desenho animado, cornos, sino, tinta de marca, corda, olhos grandes.
