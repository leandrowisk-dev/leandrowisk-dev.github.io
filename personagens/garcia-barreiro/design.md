# Garcia Barreiro, "o Emprestado" — Design

Medidas em milímetros, salvo indicação. Esquerda e direita são as dele. Frente = -Y, esquerda dele = +X, chão em z 0. Alturas do
corpo e alcance dos braços são **estimados por proporção**: o Modelador mede o corpo pronto e mantém as folgas. Números de tela são
calculados para a câmera do jogo (42° fixos, lente 32°, 14 m: ~11 por pixel) e para a prova dura de 64 px (~24 por pixel); o render confirma. Detalhe para máquina: `design.json`.
**É um tipo repetido:** vários na tela, malha barata, variação por tom e por peça que o jogo liga e desliga.

## Conceito visual
**"A estaca."** Um bloco acolchoado com uma cúpula de ferro em cima, dois pés enterrados e uma haste a prumo ao lado. O corpo é dele; o ferro, a
faixa e o chuço são do concelho, contados. Os outros balançam; ele não.

## 1. Silhueta e leitura
- **Forma base: bloco reto** sobre pernas abertas. Ombros 520, cintura 440, barra do gibão 500.
- **Elemento marcante:** a cúpula fosca, o único capacete do vale, e a risca cor de vinho em diagonal sobre pano claro.
- **Proporção:** 1,78 m, ~7,5 cabeças, pescoço grosso.
- **Assimetria:** faixa do ombro direito à anca esquerda; chuço à direita; ferrugem maior de um lado do gorro.

| Parte, câmera a 42° | Na prova de 64 px | No jogo (11 por pixel) | Se não aparecer |
|---|---|---|---|
| Gorro de ferro | 9 × 9 px | 19 × 20 px | clarear a crista; nunca crescer a peça |
| Gibão | 22 px nos ombros | 47 px | clarear a almofada, não a costura |
| Riscas da costura | não se leem uma a uma | 3 a 4 px cada | é textura; a 64 px só quebram o brilho |
| Faixa | 5 px, com ourela de menos de 1 px | 10 px, com ourela de 1 px | alargar a ourela até 20 |
| Chuço | 55 × 1 px | 120 × 3 px | clarear a haste |

**Valores** (luminância linear; chão 0,03 a 0,05): touca **0,53**; gibão cru **0,39**, vale 0,16; haste 0,18; ferro 0,15 com crista 0,36; faixa 0,13; calça 0,09.

### Os quatro do lote, lado a lado
| | Forma vista de cima | Cor dominante | Linha da arma |
|---|---|---|---|
| **Garcia**, Miliciano, 1,78 m | **bloco claro com cúpula de ferro** e risca vinho em diagonal | linho cru #B7A784 | haste reta de 1,78 m, **a prumo, ao lado direito**, da altura dele |
| **Marinha**, Corredeira, 1,58 m | **seta**: bico à frente, duas pontas atrás, risco claro em diagonal | ferrugem lavada #B5795A | lâmina curta e larga, baixa, 340 |
| **Brás**, Ajudante, 1,68 m | **quadrado atrás de uma cabeça descoberta**, com varas a sair | castanho #8E7253 e couro claro #C2A684 | pau grosso de 1,30 m, **em diagonal à frente**, a duas mãos |
| **Elvira**, Vizinha, 1,58 m | **anel claro** sobre painel claro listado | avental #BDB08F sobre castanho #7B6048 | risco inclinado de 1,50 m com **leque castanho no chão** |

Nenhum dos quatro divide com outro a cabeça, o que leva às costas ou a direção da arma. Em cinza, a 64 px, a ordem de busca é: cabeça, costas, arma.

### Por que não se confunde com os outros, nem em cinza
| Quem poderia confundir | O que separa |
|---|---|
| Egas (vinho, haste em pé) | vinho é uma risca, não o corpo todo; pernas à vista; haste sem pedra e 27 cm mais baixa |
| Senhorinha (vara a prumo) | a dela é escura, torta, **à frente** e a duas mãos; a dele é clara, reta, ao lado |
| Soeiro (vara clara) | a dele encosta no ombro, inclinada, com pano; disco escuro na cabeça |
| Domingos (cabeça escura e redonda, tronco claro) | touca de pano e barriga de couro até a canela; aqui a cabeça **reflete** e a calça aparece |
| Estêvão (bloco claro) | cabeça de cabelo, sem risca; machado |
| Lacaio (cinza no alto) | ferro só na cabeça, 12 px; o lacaio tem o disco nos ombros, 40 px |

## 2. Corpo
38 anos, tronco forte, pescoço grosso, pernas de quem amassa barro. Nariz um pouco torto para a esquerda, queixo largo, dois vincos na testa. Mãos secas, com barro na unha. Cabelo quase todo escondido.

## 3. Roupa, de dentro para fora
| # | Peça | Espessura / folga | Forma e caimento | Como fica presa |
|---|---|---|---|---|
| 1 | Sapatos | 2,5 / 4 | couro, z 90, bico redondo, barro no canto da sola | tira |
| 2 | Calça de lã | 2,5 / 4 | quase justa, com três dobras no tornozelo | — |
| 3 | **Gibão acolchoado** | **22 no tronco, 15 na manga** / 6 | ver abaixo | seis pares de laços à frente |
| 4 | **Faixa** | 2,5 / 2 | ver abaixo | nó na anca esquerda |
| 5 | Touca ou capuz (peça de trocar) | 2 ou 5 / 3 | ver seção 6 | — |
| 6 | **Gorro de ferro** | 2 / 8 | ver abaixo | sem correia à vista |

### Gibão acolchoado (a peça principal)
- Linho grosso por fora e por dentro, com enchimento. **~3 kg (estimado).** Do pescoço a **z 640**, meio da coxa. Aberto à frente e atrás de z 900 para baixo, para a perna passar.
- **Costura em riscas verticais**, a cada 42 no tronco e 34 ao comprido da manga. Entre costuras o pano faz almofada de 7. A risca passa por cima do ombro sem quebrar: é o que se vê de cima.
- **Caimento:** pano com enchimento não faz prega; faz **dobra grossa e curta**. Três na dobra do cotovelo, duas na cintura, uma na axila. A barra fica afastada da coxa 25 e cai a direito.
- Gola em pé de 45, acolchoada. **Dois remendos:** cotovelo direito (90 × 70) e abaixo do peito, à esquerda (70 × 85), em burel, com ponto à vista.
- **Barro seco** nos 110 da barra e nos joelhos. Não é sujeira espalhada: é ofício.

### Faixa
Lã vinho **desbotada**, 120 de largo, do ombro direito à anca esquerda, na frente e nas costas. **Ourela crua de 16 dos dois lados**: sem ela, a faixa some no gibão ferrugem e no castanho.
Nó achatado de 70 × 50 em z 960; duas pontas, de 230 e 170, em `sec_faixa`. Aperta o gibão 6. Prumo: as pontas caem a direito e atrasam 3 quadros.

### Gorro de ferro
Calota de uma chapa só, **205 × 236, 105 de altura, beira nivelada em z 1694**, sem aba, sem bico e sem crista. Borda dobrada de 5. ~0,9 kg (estimado).
**Quatro mossas** rasas, Ø 30 a 45, fundo de 4: duas à frente à direita, uma atrás à esquerda, uma no alto. Ferrugem junto à borda e no fundo das mossas.
A forma é igual à frente e atrás: assim o jogo gira-o 180° e as mossas mudam de lugar (seção 6).

### Gola: não repetir a fresta
`cabeca_pano.Gola`, na cor da touca, por dentro da gola do gibão: fundo de 45, entra até 30, pele escondida recuada 6. **Fica na malha base**, com touca ou com capuz.
**Teste:** cabeça a 40° para cada lado e 25° para baixo, com a touca e com o capuz, em cheia e leve.

## 4. O chuço
Freixo liso, arma de arca, igual para todos. ~1,2 kg (calculado). `s` = distância a partir do pé.
| Parte | Medida |
|---|---|
| **Total** | **1780**, a altura dele |
| Haste | Ø 34 embaixo, 32 na mão, 28 no alvado; **reta** |
| Ferro | s 1530 a 1780: alvado de 110, folha em losango de **140 × 38 × 8**, sem asas; dois fios claros de 4 |
| Marca de arca | dois anéis queimados, de 8, em s 1420 e 1440 |

Equilíbrio em s 1040. Nada pendura.
**Mãos:** parada, andar e correr, direita em **1060**. `attack`: direita **620**, esquerda **1180**. `alert`: direita **620**, esquerda **1200**. `sec_arma`: origem na palma direita (s 1060), +Z para o ferro.

## 5. Paleta e materiais
| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `gibao` | #B7A784 | **dominante**: gibão | o corpo dele |
| `faixa` | #8B5560 | **acento**: faixa | a cor de Pedralva, gasta |
| `ferro` | #6F6D69 | gorro, ferro do chuço | emprestado |
| `freixo` | #8F7350 | haste | |
| `linho` | #C9BFA6 | gola, ourela, touca | |
| `burel` | #5E5348 | calça, remendos, capuz | |
| `couro` | #5A4030 | sapatos | |
| `pele` | #B98A6C | corpo | |
| `cabelo` | #4A3829 | sobrancelha, barba | |
| `olhos` | #4A3A2C | olhos | |

| Superfície | Base | Crista | Vale | Rugosidade | Metal | Relevo e desgaste | Fonte |
|---|---|---|---|---|---|---|---|
| Linho do gibão | #B7A784 | #C8BA98 | #7A6B4E | 0,92 | 0 | trama grossa de 1,4; almofada entre costuras; costura funda, com fio à vista; gola e punho encardidos #8E7D5E; barro #A08A6E | `linho`, com `hessian_230`; canal das costuras novo |
| Lã da faixa | #8B5560 | #A06E77 | #55323A | 0,95 | 0 | sarja de 1,6; mais desbotada no ombro; ourela #C9BFA6 | `pano`, com `caban` |
| Ferro do gorro | #6F6D69 | #A5A29B | #34322F | **0,55**; polido da mão 0,40 | **0,92** | martelado largo; mossa com beira clara; ferrugem #7A4E36, rugosidade 0,90 e **sem metal** | `metal(martelo)` |
| Ferro do chuço | #6F6D69 | #B4B1A9 no fio | #34322F | 0,48; fio 0,26 | 0,95 | martelado fino; picado de ferrugem no alvado | `metal(martelo)` |
| Freixo | #8F7350 | #AB8E66 | #5B452E | 0,58; pega 0,40 | 0 | veio reto e aberto; pega #A08058; dois anéis queimados #3A2A1E | `madeira` |
| Burel | #5E5348 | #74685A | #362E27 | 0,95 | 0 | sarja de 2,0; barro no joelho | `pano`, com `caban` |
| Touca, gola | #C9BFA6 | #D8CFB9 | #8C8269 | 0,88 | 0 | fio fino; suor na testa | `linho` |
| Couro | #5A4030 | #7C5B45 | #33231A | 0,60 | 0 | grão de 0,6; barro no canto | `couro`, com `fabric_leather_02` |
| Pele | #B98A6C | #CB9F82 | #8E614A | 0,60 | 0 | vinco na testa; sol no pescoço | `pele_base`, `rosto`, `mao` |

**Contra o plástico:** a costura funda tem de escurecer **na cor**, não só no relevo. **O gorro** só lê como ferro com claros e escuros para refletir; cinza liso é falha.

## 6. O que varia de um para outro
O jogo sorteia uma vez, ao nascer. **Nenhuma variação muda a silhueta, o esqueleto ou as ações.**

**Tom:** multiplica a cor, em valor linear, só dentro do retângulo daquela peça no atlas. O material continua um só.
| Retângulo | Tons (R; G; B) | Resultado |
|---|---|---|
| `tom_gibao` | cru (1; 1; 1) · ferrugem (0,83; 0,46; 0,44) · castanho (0,56; 0,46; 0,42) | #B7A784 · #A8755A · #8D7558 |
| `tom_ferro` (só o gorro) | limpo (1; 1; 1) · velho (0,82; 0,68; 0,56) | mais escuro e pardo, nunca laranja |
| `tom_faixa` | Pedralva (1; 1; 1) · Bispo (0,22; 0,95; 0,85) | #93455A · #484353, cinza-carvão. Não é sorteio: a cor diz de quem é o miliciano |

**Peças que ligam e desligam:** malhas pequenas no mesmo arquivo, com o mesmo esqueleto, atlas e material.
| Malha | Regra | Forma |
|---|---|---|
| `opc_touca` | touca **ou** capuz, sempre um | linho justo, cobre a orelha, fita debaixo do queixo |
| `opc_capuz` | touca **ou** capuz | burel de 5; cobre orelha, queixo e pescoço; gola curta de 60 **por dentro** da gola do gibão, para não alargar o ombro |
| `opc_barba` | com ou sem | castanha, curta, 14 no queixo |

**Mossas:** o jogo gira `sec_gorro` 0° ou 180° à volta do eixo vertical. As ações **não têm chave** nesse osso.
**Regras:** capuz nunca com gibão castanho: sem a touca, faltaria o ponto claro na cabeça. Dois iguais nunca lado a lado. Escala no jogo de **0,97 a 1,03**, com a velocidade do passo multiplicada pela mesma escala. Início em quadro
sorteado; **giro de cabeça de até ±10° só no `idle-loop`, `walk-loop` e `run-loop`**.
**Conta:** 3 gibões × touca ou capuz, menos o par proibido = 5; × 2 ferros × 2 posições × barba = **40 figuras**.
**Não varia por sorteio:** faixa, chuço, formato do gorro.

## 7. Pose parada: plantado
Pés afastados **480**, peso igual, joelhos 6°, queixo baixo 6°. A direita segura o chuço cravado no chão; a esquerda, fechada, ao lado da coxa, sem tocar.
| Ponto | Posição | Conta |
|---|---|---|
| Ombros | (±195, 0, 1430) | estimado |
| Pé do chuço | (-400, -90, 0) | 100 livres até o sapato |
| Direção | (0,014; -0,056; 0,998) | 3° para a frente |
| Palma direita (s 1060) | (-385, -150, 1060) | a 442 do ombro: 72% do alcance de 618 |
| Ponta | (-375, -191, 1777) | |
| Palma esquerda | (300, -60, 900) | a 546: 88% |

Ocupa 0,76 m de lado e 200 à frente.

## 8. Ações
30 quadros por segundo; tempo do quadro q = (q - 1) / 30.
| Ação | Quadros | Segundos | Corpo | Chuço |
|---|---|---|---|---|
| `idle-loop` | 90 | 2,97 | **os pés não mexem.** Respira; no 40 aperta os dedos na haste; no 60 enterra o calcanhar direito | cravado |
| `walk-loop` | 31 | 1,00 | passo de 560, pesado, pés abertos 260, tronco sem balanço; a esquerda balança 15° | a prumo, 60 acima do chão |
| `run-loop` | 21 | 0,67 | passo de 800, tronco 12° à frente, ombros fechados | inclinado 35°, ponta à frente e alta: palma (-330, -60, 1000), ponta a y -450, z 1560; pé a y +570, z 100 |
| `attack` | 40 | 1,30 | ver abaixo | |
| `hit` | 12 | 0,37 | **os pés não recuam:** queixo encolhe, ombro esquerdo cede 30 e volta; no 5 já olha para quem bateu | cravado |
| `alert` | 34 | 1,10 | ver abaixo | |
| `death` | 62 | 2,03 | ver abaixo | |

Velocidade no jogo (calculada pelo passo): **1,12 m/s** a andar, **2,4 m/s** a correr. Em ciclo, nada passa de 600 à frente.

### `attack`: estocada curta à barriga (acerto a 0,55 s, entre o 17 e o 18)
| Quadros | O que acontece | Onde |
|---|---|---|
| 1–8 | o pé **direito** vai 260 para trás e abre a base; o chuço deita; direita a s 620, esquerda a s 1180 | no 8: ponta a z 1000 |
| 9–13 | segura, chuço baixo: é o aviso | ponta (-90, -560, 1050) |
| 14–17 | o pé esquerdo bate no mesmo lugar; a anca e os braços empurram | |
| **17–18** | **contato: ponta (-30, -1000, 1200)**; trava dois quadros | esquerda (-165, -421, 1119); direita (-291, 119, 1043); pé da haste (-430, 718, 960) |
| 19–40 | o pé **direito vem à frente** ter com o esquerdo; o chuço volta a prumo e crava no 35 | |

**O pé da frente nunca recua:** abre atrás e fecha para a frente. Assim o golpe parece avançar e a ação acaba no lugar. Dano do 16 ao 19; cancelável do 26. A haste passa a ~39 da cintura, à direita.
Do 9 ao 20 o jogo pode ignorar empurrões.

### `alert`: a tranca (pose forte no 13 = 0,40 s)
1–5: a cabeça vira de uma vez, os ombros sobem. 5–13: os pés abrem mais 60 e batem no chão; **o chuço sobe atravessado à frente do peito, a duas mãos, como a tranca de uma porta.**
No 13: direita (-330, -330, 1080), esquerda (230, -360, 1230), pé da haste (-929, -298, 919), ponta (790, -390, 1380). Segura até o 23; crava no 31. De cima, a risca a prumo vira uma barra de 1,7 m: ninguém
mais faz isso com uma haste comprida (Estêvão atravessa um machado de 84 cm; Pero barra com o braço). Fora desta ação a largura fica abaixo de 1,1 m.

### `death`: os pés ficam
| Quadros | O que acontece |
|---|---|
| 1–8 | o golpe entra; ele curva-se sobre a haste e **não recua** |
| 9–24 | os joelhos cedem; senta-se atrás dos próprios pés, que continuam no lugar. Bacia no chão no 24 |
| 25–38 | o tronco vai para trás: costas no 34, **gorro no chão no 38** (som de ferro) |
| 30–42 | o chuço tomba para fora, à direita, a 80 ou mais do corpo; a mão ainda em cima |
| 39–52 | a perna esquerda escorrega e estica; o joelho direito tomba para dentro e encosta na coxa esquerda. **O pé direito não saiu do sítio** |
| 54–62 | tudo parado |

**Repouso:** de costas, uma perna esticada e a outra dobrada, faixa em diagonal à vista. Ponto mais alto, o joelho direito, z até 300. Domingos cai de costas reto e tapado pelo avental; Catarina aberta em estrela; Sancha torcida.
Sem sangue. Ocupa 1,85 × 0,9 m.
**Volumes rígidos ao deitar:** só o gorro; a cabeça assenta 10 mais alta por causa dele. A barra do gibão, aberta atrás, abre para os lados e cai entre as pernas.

## 9. Ossos extras e encaixes
**Três** além dos 52, 55 ao todo: `sec_arma` (mão direita), `sec_faixa` (`Hips`, pontas do nó), `sec_gorro` (`Head`, só para o jogo girar).
A barra do gibão não precisa de osso: aberta à frente e atrás, cada metade segue a coxa do seu lado, até 60%, e o resto `Hips`.
**Metas:** perna fora do gibão 0; barra dentro do chão 0; faixa a 2 do gibão ou mais; cotovelo a 60 do tronco ou mais.
**Encaixes para troca:** cabeça (gorro, touca, capuz), peito (faixa), pernas, pés, arma. Ver `design.json`.

## 10. O que reaproveita e o que é novo
| Peça | De `camponeses/comum/` | Novo |
|---|---|---|
| Corpo, cabeça, mãos | `corpo.Corpo` do Martim como partida, mais largo; `cabeca`, `mao_antebraco`; `mechas.sobrancelhas`, barba do Domingos | — |
| Calça, sapatos | `roupa.calca`, `calcado` | — |
| **Gibão** | `roupa.casca_pano`, `manga`, `costurar` da túnica do Martim, mais grossa | almofada em riscas, abertura à frente e atrás |
| Faixa | `avental.correia`, `queda_de_ponta`; `roupa.no` | ourela |
| Touca, capuz, gola | touca do Domingos; `cabeca_pano.justo`, `Gola` | capuz sem ombro |
| Gorro, chuço | `mechas.calota` (forma); `estudio/props_base.py` | calota de ferro com mossas |
| Queda | `pouso.cabeca`, `deita`, `braco` | — |

## 11. Onde cada detalhe é feito
Se não couber no orçamento, **sai do design**, não fica só no papel.
| Detalhe | Cheia | Leve |
|---|---|---|
| Barra e gola grossas, nó da faixa, dobras do cotovelo, gorro com borda, ferro do chuço | malha | malha simples |
| Riscas do gibão, mossas, laços, remendos | relevo e cor; a barra é ondulada na malha | relevo e cor |
| Barro, ferrugem, ourela, anéis queimados | cor e rugosidade | cor |

## Âncoras do roteiro → solução visual
| Âncora | Solução | Motivo (`referencias.md`) |
|---|---|---|
| Gorro redondo, sem aba, fosco, com mossas | calota de 205 × 236, quatro mossas, ferrugem na borda | calota de ferro sobre touca |
| Gibão acolchoado, riscas, remendos, faixa vinho a tiracolo | 22 de grosso, riscas a cada 42, dois remendos, faixa de 120 com ourela | defesa de linho enchido, costurada na vertical |
| Barro de telheiro na barra | 110 da barra e joelhos | — |
| Chuço da altura dele; pés plantados e abertos | 1780, reto; pés a 480, que nunca recuam | haste de infantaria |
| Encolhe o queixo e responde | `hit` de 0,37 s, sem mover os pés | |

## Orçamento
| | Malha base | Mais pesado à vista | Tudo o que está no arquivo |
|---|---|---|---|
| Cheia | 10 250 | 11 250 | 11 700 de 18 000 |
| Leve | 2 810 | 3 070 | 3 200 de 5 000 |

Cada peça ligada é uma chamada de desenho a mais: aqui, uma ou duas.

## Notas para o Modelador
**Essencial, nesta ordem:** cúpula de ferro; bloco claro com riscas; faixa em diagonal; pés abertos; haste reta a prumo.
**Pode simplificar:** dentro dos sapatos, corpo debaixo do gibão, cabelo sob a touca (não existe na malha).
**Não incluir:** aba no gorro, viseira, cota de malha, placa, ombreira, escudo, espada, cinto, luva, brasão, bandeirola no chuço.
**T-pose:** o chuço fica deitado ao longo de Y, à altura da mão. O gorro soma 16 à altura: 0,9%, dentro dos 5%.
