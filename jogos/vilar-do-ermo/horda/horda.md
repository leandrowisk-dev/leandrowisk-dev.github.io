# Prova técnica da horda

Projeto à parte, em `horda/projeto/`. Usa o mundo, a câmera, o Venâncio e os lacaios do jogo (commit `763c3f3`) e só gente que já existe:
os dez aldeões, o Lobo e o Lacaio. Nada em `projeto/` mudou. **Medido** = saiu da máquina; **estimado** = conta minha.

**27/12, segunda parte:** ritmo automático, luta no centro, tiros em voo, estados, sombra das casas e a versão de celular. Está na secção "Segunda parte"; os 10 passos já vêm corrigidos.

## Resposta curta
- **Dá para ter 40 em cena e 60 no pico**, em bandos, com 7 lacaios, herói, 2 elites e efeitos: 66 desenhos e 213 mil triângulos (medido nesta cena).
- **Caminho: multidão.** Um desenho por tipo de gente, com a animação gravada numa imagem que a placa lê. Elite, chefe, lacaio e herói ficam com o corpo inteiro.
- Corre em WebGL2 no Chromium, sem erro, e **não monta nenhum programa a meio da luta**.
- **Sem trabalho novo chega-se a 14.** Aos 24, o corpo de hoje já passa do teto.
- **Falta saber:** quadros por segundo num celular. Aqui não há placa de vídeo nem telefone. A página para medir está pronta: `python3 horda/publicar.py`, sai em `horda/web/`.

![Encontro de campo: acordam](fotos/campo-1-acordam.jpg)
![Encontro de campo: a luta](fotos/campo-2-luta.jpg)
![40, golpe em área](fotos/onda-40-golpe-em-area.jpg)
![Pico de 60](fotos/pico-60.jpg)
Na página exportada, no Chromium: `fotos/no-chromium-webgl2.jpg`. De perto: `fotos/de-perto.jpg`.

## Os caminhos comparados
| | Hoje (corpo inteiro) | Esqueletos aliviados | **Multidão** |
|---|---|---|---|
| Malha | 5 mil triângulos | 1.500 | 1.500 |
| Animação | esqueleto, ritmo pela distância | igual | gravada a 20 quadros/s, lida na placa, com mistura entre ações |
| Material | o do modelo | um só, luz no vértice | cor e sombra do motor (era luz no vértice) |
| Desenhos por inimigo | 1, mais 1 da sombra no jogo | 1 | **0: conta por tipo** |

Desenhos e triângulos: o maior valor da rodada, na página, com 2 elites de corpo inteiro nos três.

| Teto de vivos | Hoje | Esqueletos | **Multidão** |
|---|---|---|---|
| 8 | 68 / 153 mil | | |
| 14 | 76 / 180 mil | 74 / 110 mil | 61 / 117 mil |
| 24 | 94 / **265 mil** | 94 / 143 mil | 65 / 152 mil |
| 40 | 108 / **335 mil** | 108 / 164 mil | 65 / 183 mil |
| 60 | 129 / **441 mil** | 131 / 200 mil | 66 / 213 mil |
| 100 | | | 66 / **276 mil** |

**Estes números são os do contador da Godot, e ele conta a menos.** O que chega mesmo à placa está em "O que a placa recebe".

- **No jogo somem-se uns 44 desenhos** (tela, sinais): lá o pior quadro com 8 dá 112, aqui 68. Estimado para 60: multidão perto de 110; esqueletos perto de 175, fora do teto.
- Os triângulos da multidão incluem até 16 corpos no chão. O teto conta vivos: o bando seguinte só entra quando faltam 6, e a média do "60" foi 46 a 52. Com 60 vivos certos, estimo até 225 mil.
- **Gravar os ossos, não as posições.** São 131 a 360 KB por pessoa; em posições seriam 3 a 6 MB.
- Mistura (corpo inteiro para quem está perto): **só para elites.** A 14 m, o comum reduzido e o inteiro quase não se distinguem.

## Tempo de cálculo
**Sem tela, nesta máquina.** 300 quadros, mesma semente, 3 rodadas; quadro do meio, em milésimos de segundo. A máquina estava cheia (carga 14 a 20 em 4 núcleos), por isso não uso médias.

| Teto | Cabeça da multidão | Pôr na placa | Quadro todo, 3 rodadas | Ossos pelo caminho dos esqueletos |
|---|---|---|---|---|
| 10 | 0,11 | 0,08 | 0,86 a 0,92 | 0,26 |
| 14 | 0,13 | 0,09 | 0,89 a 0,96 | 0,32 |
| 20 | 0,18 | 0,11 | 0,95 a 1,03 | 0,46 |
| 24 | 0,22 | 0,12 | 1,04 a 1,17 | 0,58 |
| 40 | **0,35** | **0,17** | 1,32 a 1,38 | 1,09 |
| 60 | **0,54** | **0,21** | 1,54 a 1,77 | 1,45 |
| 100 | 0,78 | 0,27 | 1,86 a 2,06 | 3,05 |

Numa rodada anterior, com mais gente na máquina, o quadro inteiro variou de 1,05 a 2,29 ms para o mesmo caso (40). A ordem entre os caminhos não mudou.

**Na página (Chromium, linha principal).** Quadro do meio de 40 a 90 quadros:

| | Hoje, 8 | Hoje, 24 | Multidão 24 | Multidão 40 | Multidão 60 |
|---|---|---|---|---|---|
| Normal, ms | 17 | 23 | 15 a 18 | 15 a 18 | 17 a 19 |
| Travado 4 vezes, ms | 79 | 86 | 47 | 48 | 71 |

- O que se tira daqui: **a horda de 40 custa ao processador menos do que os 8 de hoje**, na mesma máquina e com o mesmo freio. Os números em si vêm de uma máquina cheia e não são de telefone.
- O quadro completo daqui (200 a 340 ms) é desenho feito pelo processador. Não diz nada sobre celular.
- "Hoje" aqui é só o corpo: a cabeça atual (`campones.gd`) não entrou, logo o ganho real não está medido.
- Um golpe em área: 20 alvos em 0,12 a 0,14 ms; 29 alvos em 0,18 ms.
- Programas montados depois de aberta a cena: multidão 0; corpo de hoje 11 (sem passar pelo aquecimento do jogo).
- Peso, 11 modelos: 4,7 MB em disco antes de comprimir; perto de 17 MB de vídeo (estimado: cor 512 sem compressão, 1,4 MB cada, mais ossos). A cena toda: 50 MB.

## Impacto por golpe, não por alvo
Medido com o `Efeitos` do jogo (`impacto.tscn`). Pausa do Venâncio, já sem os 67 ms que a ação tem sem alvo nenhum:

| Alvos | Chegam juntos, por alvo (hoje) | Um a cada 2 passos, por alvo (hoje) | Uma vez por golpe |
|---|---|---|---|
| 1 | 66 ms | 66 ms | 66 a 83 ms |
| 5 | 66 ms | **233 ms** | 66 ms |
| 10 | 83 ms | **300 ms** | 83 ms |
| 20 | 66 ms | **633 ms** | 66 ms |

**Corrige o plano:** no mesmo instante a pausa **não** soma, porque `congelar` só recomeça. Soma quando os acertos chegam em fila: bola que atravessa, onda, brasa. O tremor em fila sobe 9 vezes com 20 alvos.
O custo por alvo também cai: 0,42 para 0,16 ms com 20. Não consegui contar os desenhos do clarão por alvo; pelo código é 1 a mais por ferido, durante 0,09 s.
Na prova: uma pausa e um tremor por golpe, com teto; as faíscas de todos num desenho; quem morre cai em onda, do centro para fora.

## Como a horda luta
**Bandos, não uma massa.** Receitas em `horda.json`: pesado à frente, fracos em volta, quem atira atrás, elite no meio.
- **Acordar em cadeia:** vê a 7,5 m; chama os bandos a menos de 9 m, cerca de 1 s depois. Os fracos correm logo; o pesado e quem atira saem depois.
- **Ondas (atividades):** o bando seguinte aparece quando faltam 6, a 11 m, do lado mais longe dos bandos que ainda lutam.
- **Cada bando fica no seu lado**, num arco, em anéis. Quem espera anda; não fica a olhar.
- **Vez de atacar o herói:** 3, 4, 6, 8 e 10 com até 8, 14, 24, 40 e 60 vivos. No máximo 2 golpes grandes e 2 de longe. Mais 2 por lacaio.
- **Caminho:** um só mapa de distâncias até ao herói, feito aos poucos e só se alguém perder a linha reta.
- **Corpos:** 16 no chão, 9 s; os mais antigos descem primeiro. Erguer gasta o corpo e nasce o lacaio.

34 regras com teste (`teste.tscn`) e 12 na amostra (`teste_amostra.tscn`), 0 falhas.

**Nas fotos confirmei:** reconhece-se cada tipo pela silhueta (chapéu, forcado, pá, tampa, lobo); as elites pelo aro de brasa; ninguém está em sincronia. O herói perdia-se quando cercado: agora ninguém fica a menos de 1 m e o aro dele vê-se por cima dos outros.

## Degraus
| Vivos | O que pede | Contas no jogo (estimado) |
|---|---|---|
| **14** | Nada de técnica nova: subir vagas, impacto por golpe, golpe que apanha vários | perto de 130 desenhos e 190 mil triângulos |
| **24** | **Já pede a multidão.** O corpo de hoje passa: 265 mil aqui, perto de 160 desenhos lá | perto de 110 e 155 mil |
| **40** | A mesma multidão, mais bandos, ondas e vida refeita. Técnica nova: nenhuma | perto de 110 e 185 mil |
| **60, pico** | Igual, por segundos | perto de 110 e 225 mil |

Aliviar só os esqueletos chega aos 24 (perto de 138 desenhos), rebenta aos 40 e seria deitado fora. Aconselho saltar.

## Limites
- **Celular não medido.** O que mais pode pesar é a placa: cada vértice lê 12 pontos de imagem, o dobro na troca de ação. Recuos, por ordem: não misturar entre quadros (metade das leituras), corpos com menos triângulos, 1.000 triângulos longe.
- Luz de lamparina ou fogo não a ilumina; hoje o jogo não tem nenhuma.
- Um tipo novo a mais em cena é 1 desenho; 100 vivos rebentam os triângulos.
- Faltam os jeitos próprios (Rezadeira, Capataz, ordem) e a fraqueza de cada um aos elementos.
- **Num encontro de campo a luta ainda pende para cima** nos primeiros 3 a 4 segundos: os três bandos vêm todos da frente e os fracos morrem antes de darem a volta. O resto resolve-se pondo um bando do outro lado da estrada (passo 8), não com mais regra.
- Números de dano sobre 20 alvos não foram desenhados: hão de ser somados num só por golpe.

## Segunda parte
### 1. Ritmo automático: `ritmo_da_horda.gd`
Módulo sozinho, sem nada da prova dentro. O jogo chama `quadro(us, vivos)` em cada quadro e `entre_bandos()` antes de chamar um bando; lê `teto()`. Números em `horda.json`, `ritmo_automatico`.
- **Desce** um degrau após 3 segundos seguidos abaixo de 29 por segundo (29 e não 30: um celular preso aos 30 marca 29,7).
- **Sobe** após 6 segundos a 45 ou mais, com a cena pelo menos a 60% do teto, e nunca antes de 20 s desde a queda.
- **Sem vaivém:** se subir falhou, a espera dobra, até 160 s. Pior caso simulado (folgado aos 24, afogado aos 40): 11 mudanças em 10 minutos.
- Não conta trocar de aba, um tranco solto, nem a gente que sobra do teto antigo.
- **Limite:** celular preso a 30 por segundo (modo de poupança) nunca mostra folga; se cair, não volta a subir.

11 testes. No Chromium daqui, a 4 por segundo, desceu sozinho de 40 para 24 e 14.

### 2. A luta no centro
Os bandos repartem a roda em fatias iguais e cada um tem o seu ângulo; quem espera fecha a roda antes de atacar. Os lacaios prendem no máximo 1 em cada 4 inimigos, guardam cada um o seu lado e não saem a mais de 3,7 m do herói. A câmera chega-se à luta até 1,4 m.

Mesmo piloto, 3 sementes, 15 s. Desvio medido no chão, a partir do herói, **sem** contar a ajuda da câmera:

| | Antes | Depois |
|---|---|---|
| Campo: meio da luta acima do herói | 3,2 a 3,6 m | 1,9 a 2,6 m |
| Campo: oitavos da roda com gente | 2,7 a 3,3 | 3,6 a 3,7 |
| Ondas: desvio para o lado | 0,6 a 1,5 m | 0,1 a 0,7 m |
| Ondas: inimigos a menos de 6 m | 14 a 16 | 17 a 18 |

Em cima antes, em baixo depois:
![Campo](fotos/centro-campo.jpg)
![Ondas](fotos/centro-ondas.jpg)

### 3. Tiros, estados e sombra
- **Seta e pedra voam** (12 e 9 m/s) para onde o alvo estava: dá para sair da frente, param na parede e acertam o lacaio que se atravessa. 1 desenho por espécie. O golpe bate no fim do voo.
- **Gelo, brasa e sangramento** com os números de `elementos.json`: o 2º gelo prende, a brasa derrete-o, a ferida acumula até 3 e dói o dobro a mexer. Contam de meio em meio segundo, sem pausa nem clarão. Vão dentro dos dados que já se mandavam: **0 desenhos a mais** na multidão, 1 por elite.

![Estados](fotos/estados.jpg)

- **Sombra das casas: é a do próprio motor, e não custa desenhos nem triângulos.** Eu tinha escrito que o sol era uma segunda passada: **estava errado**, medi-o na placa. O que custa é conta por ponto da tela; aqui, com desenho feito pelo processador, não se distinguiu do ruído (203 a 246 ms contra 197 a 244).
- **Alternativa pronta**, se o celular se queixar: `sombra=mapa`. Um mapa feito uma vez (1.281 peças em cerca de 0,1 s nesta máquina, sem o navegador) diz até que altura cada casa tapa o sol.

Em cima o mapa, em baixo o motor (o escolhido):
![Sombra](fotos/sombra-das-casas.jpg)

### 4. O que a placa recebe
Contado no navegador, chamada a chamada, com teto de 40 (27 de pé em média, mais corpos), pior quadro de 2 rodadas:

| | Desenhos | Triângulos |
|---|---|---|
| O que a Godot diz | 68 | 168 mil |
| O que chega à placa | **130** | **352 mil** |
| O mesmo, sem a passada de profundidade | **86** | **199 mil** |

A Godot desenha tudo o que é opaco duas vezes: uma só para a profundidade, outra com cor. Desliga-se com `rendering/driver/depth_prepass/enable=false` no `project.godot`, e o mesmo quadro fotografado com e sem ela saiu igual, ponto por ponto (na versão de computador, onde não contei as chamadas). **Vale para o jogo inteiro, já.** A Godot desliga-a sozinha em placas de celular pelo nome da placa, mas o navegador costuma esconder esse nome: suponho que no celular esteja ligada, e não o provei.
As medidas antigas do jogo (150 desenhos) são do contador da Godot; continuam boas para comparar, não como custo real.

### 5. A amostra de celular
`horda/web/`, 46,9 MB em 11 ficheiros, nos mesmos pedaços `.json` do jogo (fora do git; refaz-se com `publicar.py`). O `painel.py` só copia `estudio-jogos/saida/<jogo>/web/`: esta pasta tem o mesmo formato e publica-se igual.
- Arrastar à esquerda anda; **Golpe** e **Área** (roda gelo, brasa, ferida); os lacaios erguem-se sozinhos; cair e tocar recomeça.
- Em cima à direita: ritmo, vivos e teto; Auto, 24, 40 e 60.
- Parado, cai em 19 s com 60 e em 34 s com 40; com 24 e 14 aguenta 60 s. São números da amostra, não do jogo.
- Provado no Chromium a 844x390 com dedos (`tocar_web.js`): andar, dois dedos ao mesmo tempo, área, teto automático a descer, cair, recomeçar, escolher 60. 0 erros. Nenhum programa montado a meio da luta.

![Amostra, 60](fotos/celular-60.jpg)

## Pedido ao Estúdio de Personagens
**Limite por figura comum: 1.500 triângulos, até 2.300 vértices com as costuras.** Ossos: na multidão quase não contam (30 ou 64 custam o mesmo por vértice, muda só a imagem). Usem os de hoje, até 64, e **no máximo 2 ossos por vértice**. Elite, chefe e lacaio ficam nos 5 mil.
Não é preciso entregar nada gravado: o `.glb` leve de sempre serve, e a gravação é nossa. Nenhum comum novo é pedido.

![Reduções](fotos/reducao.jpg)

A 1.500 passam bem: Lenhador, Ceifeira, Padeira, Ferrador, Lavadeira, Taberneira, Lobo e as 4 variantes do Lacaio. A 1.000 quase todos perdem cabeça, touca, chapéu ou pés; só Lobo e Lacaio aguentam.

**Resolvido em 27/12.** A redução automática estragava a Arqueira (arco sumia), o Malhador (touca, mangual solto), o Pastor (funda, capuz) e o Forcado (aba). O Estúdio de Personagens fez as quatro malhas à mão (`<slug>_horda.glb`, commit `3d9eff7`) e a prova usa-as como vieram: 1.318 a 1.489 triângulos, 2 ossos por vértice, sem nova redução.
À esquerda a redução, à direita a feita à mão (parado, golpe e caído; de perto, a 8 m). A fila de trás é o modelo leve:
![À mão](fotos/a-mao-antes-depois.jpg)
Na câmera do jogo: `fotos/onda-40-malhas-a-mao.jpg`. O arco e o mangual já se leem a 14 m.
- **Falhas vistas:** nenhuma que trave. As mãos saem um pouco mais avermelhadas que no leve, só se nota de perto.
- **Duas faces:** só estes quatro usam `multidao_duas_faces.gdshader`; os outros continuam a desenhar uma. É mais um programa, montado antes da luta.
- A prova junta cor e sombra das dobras numa imagem só; o relevo e a rugosidade que vêm no ficheiro não são usados.

## Passos para levar ao jogo
| # | Passo | Ficheiros | O que se parte | Pronto quando |
|---|---|---|---|---|
| 1 | Impacto por golpe | `arte/efeitos.gd`, sinal novo em `nucleo/eventos.gd` com a lista de alvos | testes que contam pausas | 20 alvos em fila pausam o mesmo que 1 |
| 2 | **Desligar a passada de profundidade** e publicar a amostra | uma linha em `project.godot`; `horda/web/` | nada previsto; ver folhagem e água nas fotos | Fotos iguais; o usuário lê o ritmo no celular com 24, 40 e 60 |
| 3 | Degrau 14 com os corpos de hoje, já com a luta no centro | `regras.json`, `mundo.json`, `vez.gd`, `bando.gd`, `lacaio.gd` (posto e 3,7 m), câmera | `teste_defesas_aperto`, `peso*.json`, `medir_jornada` | Roteiro `peso` até 150 e 250 mil; luta a menos de 2,6 m do herói |
| 4 | `assar.gd` e `cozer.py` nas ferramentas do estúdio | `estudio-jogos/`; `elenco.json` diz quem vai para a multidão | importação mais lenta, 2 min | Refaz-se com um comando; teste que falha se a queda não mexer os ossos |
| 5 | Desenho em lotes, com a cabeça de hoje. **Luz, sombra e estados já prontos** | `arte/lotes.gd` novo com `multidao.gdshader(inc)`; `campones.gd` com corpo sem esqueleto; `sombra_simples.gd`, `aquecimento.gd`, `elementos_a_vista.gd` | tudo o que lê `ator.esqueleto`, `ator.malhas`, `material_overlay` ou osso de inimigo: rastro, clarão, `estados.gd` | Os mesmos testes e roteiros passam; 24 em cena até 150 desenhos; 0 programas a meio |
| 6 | Dano em área por lista, com estado e teto por golpe | `luta.gd`, `bola_do_cajado.gd`, `lamina_fria.gd`, `trevas.gd` | `teste_luta`, `teste_brasa`, `teste_frio`, `teste_trevas` | 20 alvos num golpe, uma conta de crítico, abaixo de 1 ms |
| 7 | Cabeça nova para os fracos, **com cerco e tiros em voo**; `campones.gd` fica para elite e jeitos | `jogo/multidao.gd`, `palco.camponeses`, `lacaio.gd`, `vez.gd`, `jeito_arqueira.gd` | 16 citações em `luta.gd`, 15 em `principal.gd`; 20 ficheiros em `testes/`; pilotos | 40 vivos; os dois tipos convivem num grupo; o piloto acaba o vale |
| 8 | Bandos, cadeia, ondas e **teto automático** | `ritmo_da_horda.gd` entra como está; `bando.gd`, `conquista.gd`, `defesa*.gd`, `coluna.gd`, dados | defesas de cidade, eventos, guerra; o prêmio não pode seguir o teto | Campo com 2 a 3 bandos, um deles do outro lado; o teto só muda entre bandos |
| 9 | Corpos: 16, com aviso só no mais perto | `corpo.gd`, `anel.gd`, `luta.gd` | `teste_corpo`, `teste_exercito` | Erguer, colher e estourar funcionam com corpo de multidão |
| 10 | 40, pico de 60, e afinar | dados, `medir_jornada` | todas as medidas antigas | Metas de `revisao/d4/1-luta.md` |

O 5 e o 7 são os grandes e não vão juntos: primeiro muda o desenho com a regra igual, depois a regra. Save não muda.

## O que pede ao equilíbrio
Medido com o herói automático da prova (golpe de 24 em cone, área de 30 com 3,9 m a cada 2,5 s, 7 lacaios de 13). Números meus, para arranque, medidos **antes** dos tiros em voo, dos estados e do cerco; depois, o herói automático levou cerca de metade do dano com 40 (49 a 89 em 15 s, contra 99 a 167), porque ele anda e as setas falham, e porque o gelo prende:

| Vivos | Abates por minuto | Alvos por golpe | Dano por segundo no herói |
|---|---|---|---|
| 14 | 141 | 2,7 | 1,6 |
| 24 | 229 | 4,0 | 7,1 |
| 40 | 345 | 4,6 | 6,9 |
| 60 | 446 | 4,8 | 8,7 |

- **Vida:** fraco cai com uma área (18 a 28 aqui); médio com dois golpes (30 a 40); pesado com três (60); elite 270 a 330. Mexer primeiro na área do golpe, só depois na vida.
- **Dano deles:** golpe de fraco 3 a 5, contra 6 a 18 hoje. O perigo vem do número e dos 2 golpes grandes. **O meio segundo sem levar golpe tem de baixar**, senão 40 batem como 3.
- **Experiência e ouro:** pagar por bando, não por cabeça. Regra: valor por inimigo = o de hoje vezes (abates por minuto de hoje ÷ os da tabela).
- **Peças:** a chance de 6% por inimigo daria perto de 20 peças por minuto com 40 em cena. Para 1 a 2: 0,3 a 0,5% no comum e o resto na elite e no fim do bando.
- **Mana, roubo de vida e efeitos "ao abater":** teto por golpe, senão 20 quedas enchem tudo.
- **Exército:** 7 lacaios param um bando inteiro. Lacaio segura no máximo 2 a 4 inimigos, já assim na prova.

## Refazer
```
python3 jogos/vilar-do-ermo/horda/trazer.py                 # copia do jogo e do ramo dos personagens, reduz, pinta e grava (2 min)
python3 jogos/vilar-do-ermo/horda/trazer.py --so-a-mao      # só as quatro malhas feitas à mão
python3 jogos/vilar-do-ermo/horda/medir.py regra            # tempos sem tela
python3 jogos/vilar-do-ermo/horda/medir.py web              # exporta e mede no Chromium (--freio 4 trava o processador)
python3 jogos/vilar-do-ermo/horda/medir.py tabela
jogos/vilar-do-ermo/horda/fotografar.sh 1280x592 n=40 fotos=/tmp/foto,150,213      # ou encontro=campo
python3 jogos/vilar-do-ermo/horda/publicar.py               # a página de celular, em horda/web/
node jogos/vilar-do-ermo/horda/tocar_web.js <página> <fotos>  # joga-a no Chromium com dedos
```
Fora do git: tudo o que `trazer.py` traz e `projeto/assado/`. Os modelos leves de `projeto/elenco/` refazem-se com `estudio-jogos/importar_personagem.py`.
Ficheiros: `multidao.gd` (cabeça), `lote.gd` e `multidao.gdshader` (desenho; `multidao_mapa.gdshader` e `sombra_das_casas.gd` são a alternativa), `ritmo_da_horda.gd`, `amostra.gd` e `tela_da_amostra.gd` (celular), `assar.gd` e `cozer.py` (redução), `prova.gd` (cena e medidas), `vitrine.gd` (comparação), `impacto.gd`.
