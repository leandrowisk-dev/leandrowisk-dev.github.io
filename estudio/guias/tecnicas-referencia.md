# Técnicas aprendidas da referência (números para reproduzir em Blender)

Fonte: o código do personagem de referência que o diretor aprovou (um cavaleiro e um
necromante feitos em three.js por código). **Isto ensina técnica, não peça.** Não copie
armadura, cota, cruz ou elmo para outro personagem. Use cada técnica onde ela faz sentido
no design do personagem em produção (veja `metodo-estudio.md`).

## 0. Por que sai "massinha de modelar" (e como a referência evita)
O diretor rejeitou o primeiro pano simulado do necromante: "parece massinha". As causas
foram estas, e nenhuma delas é a simulação:
| Causa da massinha | O que a referência faz |
|---|---|
| Pano grosso (capuz com 14 mm) e borda redonda, como um tubo | Folha fina de 5 mm, folha de dentro escura (× 0,4) e parede só na barra |
| Borda sem acabamento | **Beirada virada** em relevo (`4,5 mm·exp(−(d/5 mm)²)`), sulco de pesponto, rebites e costuras |
| Uma cor lisa por peça | **Desenho no pano em metros**: faixa de debrum, pesponto tracejado a 2,4 cm da barra, costura do meio das costas, trama, cruz, desgaste. Tudo segue o pano dobrado |
| Normal de lã forte ou ruído grosso | Trama fina (2–3 mm) misturada a 30%; nada de "pele de laranja" |
| Tudo do mesmo valor e fosco | Degraus de valor, avesso escuro, especular do pano × 0,25 e metal que reflete |
| Sombra só da luz | AO e cavidade na cor (bake), quina gasta mais clara |
| Render em Cycles cinza e macio | Mostrar na mesma luz da referência: sem tone mapping, hemisfério 0,9, sol 2,2, contraluz 1,6, `RoomEnvironment` 0,55 |

Regra: **toda peça de pano tem borda acabada e desenho em metros do pano.** Pano liso, sem
borda e sem costura lê como massinha, por melhor que seja o caimento.

## 0b. A prega é DESENHADA, a simulação só assenta (o ponto que faltava)
Na referência o pano já **nasce** com pregas regulares e o fundo delas já nasce escuro. A
física só dá peso. Esperar a simulação inventar dobras dá pano liso com amassados
aleatórios. `f` = 0 em cima, 1 na barra; `k` = 0..1 na largura; `liso` = smoothstep.
| Peça | Prega (raio somado) | Cor do vértice (multiplica) |
|---|---|---|
| Capa | `dobra = cos((k−0,5)·2π·6)`; `r += 0,026·liso(0,12, 0,9, f)·(1+dobra) + 0,05·f`; abre 36% mais larga embaixo | `1 − 0,17·liso(0,12, 0,9, f)·(1−dobra)` |
| Saia | `dobra = sin(k·2π·(4 na folha de trás, 2 em cada folha da frente) + 0,6)`; `r += 0,012·f·(1+dobra)` | `1 − 0,14·f·(1−dobra)`; avesso × 0,5 |
| Capuz, parte de baixo | `0,007·sin(ph·6 + th·2,5)·liso(0,9, 2,2, th)` e, na descida, `0,003·sin(ph·8 + 0,5)` | forro a 35% |

- Vale escuro e crista clara **na cor** é o que faz a prega ler de longe em qualquer luz:
  `1 − 0,17·(1−dobra)` chega a **−34%** no fundo da prega.
- Pintura do pano: cor base × trama a 30% × (0,95 a 1,0 de ruído fino). Faixa da borda em
  OUTRA cor, com linha de sombra de 4 mm a −35% na costura da faixa. Pesponto a 2,4 cm da
  barra, 65% cheio, 90 traços por metro, −35%. Costura do meio das costas com 2,2 mm, −40%.
  Peça aplicada: sombra de 4 mm em volta, −30%.
- O pano é **limpo**. O interesse vem da prega, da faixa, da costura e do contraste entre peças.
- A régua é sempre o arquivo **original** que o usuário mandou, em qualidade cheia; nunca a
  versão leve ou reduzida dele.
- **Riqueza vem de materiais diferentes lado a lado** (na referência: aço, malha, couro, pelo
  e linho). Personagem quase só de pano liso perde, por melhor que seja a dobra. Cada
  personagem precisa de 4 ou mais materiais próprios dele que se separem a 4 m.
- Conferir sempre em **pose** (`idle-loop`), ao lado da referência e na mesma luz. A T-pose
  esconde a saia que afunila nas pernas e a capa que vira tábua.

## 1. Pano solto simulado (Cloth do Blender)
A referência usou uma grade de pontos com peso (Verlet). No Blender o equivalente é o
modificador Cloth sobre uma grade/tubo, com pinning e colisão.

| Ponto | Valor na referência | Tradução para bpy |
|---|---|---|
| Resolução | 0,3–0,6 ponto/cm (2–4 cm entre pontos); pano grosso não precisa de mais | malha de simulação com arestas de 2–4 cm; subdividir depois, se faltar curva |
| Presa | 2–3 fileiras de cima (saia no quadril, capa no tronco) | grupo de pinning nas fileiras de cima, pesado nesse osso |
| Cós da saia | segue a pele do cinto, não só o quadril | as fileiras presas copiam os pesos do vértice de pele mais perto |
| Rigidez | estrutural 1, cisalhamento 0,6, dobra 0,25 | tension/compression altos, shear médio, **bending alto** (lã dobra largo) |
| Anti-embolo da capa | varetas longas (4–18 células) que **só empurram** quando encolhem abaixo de 82–92% | bending alto + `internal springs` ou pressure baixo; conferir o embolo medindo |
| Amortecimento | 0,955–0,99; velocidade máxima 3,2 m/s; gravidade 8,5–9,8 | air damping alto, quality 8–12, passos fixos |
| Assentamento | 300 passos a 60/s antes de mostrar | simular ~120–300 quadros parado e aplicar o quadro final |
| Colisão | tabela de raio do tronco (72 ângulos × fatias de 2 cm, vales cheios), cápsulas de coxa, canela, braço e antebraço (raio = distância média da pele × 1,2), cápsula pescoço→cabeça e linha dos ombros | colisor = corpo **com folga**: casca inflada 3–5 cm na saia e capa, mais cápsulas simples nas pernas e braços |
| Folgas | saia 2–4 cm, capa 4,5–5 cm, manto por fora da saia +3 cm | thickness outer do colisor e distância mínima |
| Lado forçado | a capa nunca passa à frente de onde nasce (+3 cm); contra o braço, sai sempre por trás. A saia fica sempre por fora da perna | depois de assentar, projetar os pontos que passaram para o lado certo (pós-processo em numpy) |
| Espessura | segunda folha a 5 mm para dentro, cor × 0,4, parede na barra | Solidify 3–5 mm com rim; o lado de dentro com material mais escuro |
| Barra rasgada | "dentes" de 4 colunas, de 3 a 9,5 cm de altura; 30% maiores; pesos 1 / 0,62 / 0,28 nas 3 últimas fileiras. Na textura: dentes de 8–34 px e buracos | cortar a malha (boolean ou apagar faces por ruído) com borda irregular; nunca um vinco |
| Camadas | o que está por baixo segue a capa e nunca passa por fora dela (folga 1,4–2,4 cm) | ordem de simulação de dentro para fora; a de cima colide com a de baixo |

**Capa e manto, como nascem nos ombros.** Em cada ângulo, pegue o **casco convexo
superior** dos pontos da pele e das peças dos ombros, afaste 1,6 cm, comece a 8,5 cm
do eixo do pescoço e desça até o chão. Os pesos vão todos no **tronco**: presa no braço,
ela sobe montada nele. Abertura total de 2,8 rad centrada nas costas; com 3,6 rad o
braço furava.

**Capuz (casca, não simulado).** Coordenadas esféricas a partir do centro da cabeça.
- Raio = alcance da cabeça + volume de 2,6–3,8 cm, com bico atrás de 3 cm e dobras de
  7 mm só na parte de baixo.
- Abertura do rosto em **superelipse** (topo reto, sem bico em V), avançando 3 cm sobre
  a testa, com aba de 1,2 cm.
- Descida até os ombros pelo **casco convexo** do apoio + 1,8 cm, fechando em V debaixo
  do queixo. Copiar o apoio literalmente dá "prateleira + parede".
- **Costura sem divisão:** posição e normal médias na emenda.
- Pesos por altura: cabeça → pescoço → tronco. Forro a 35% do tom.

## 2. Peças rígidas por volume (SDF)
- smin polinomial (k ≈ 5–9% do tamanho) para fundir partes; smax para cavar.
- **Resolução por peça:** 2–3 mm para crânio, mão e bota; 1 mm para lâmina; 4–6 mm para
  o resto. Rodar tudo na resolução padrão quebra peça pequena.
- Alisar o campo antes de virar malha (quinas boleadas). Depois de reduzir, devolver os
  pontos à superfície (3–6 passadas) para tirar a rebarba.
- Normal = gradiente do campo. Cada material na sua malha.
- Em Blender: metaballs ou malha grossa → Remesh voxel → Smooth → Decimate → Shrinkwrap
  na malha densa. Ou gerar o campo em numpy e usar marching cubes (skimage).
- **Crânio:** medidas reais (19 × 14 × 10 cm, órbita 4 × 3,4). Órbitas de borda viva,
  abertura nasal em pera, mandíbula em U, 2 dentes faltando e 1 quebrado. Suturas em
  ziguezague (1,6 mm) **na textura/normal**, não na malha. AO por vértice amostrando o
  campo a 4, 10 e 20 mm.

## 3. Peça justa da pele
- Recorte por campo, com o triângulo cortado no meio da aresta (corte limpo).
- Empurrar pela normal; alisar sem descer de 60% da espessura.
- Folgas de referência: túnica 4–5 mm, calça 3,5 mm, bota 6 mm, luva 2–3 mm subindo
  **contínuo** até 9 mm no punho. Um degrau de folga abre uma fresta clara.
- Pesos: peça justa = o vértice de pele; ferragem = **os pesos do ponto onde assenta**
  (fivela no cinto, não no osso); peça que dobra = média dos 8 vértices mais perto, por 1/d².

## 4. Materiais
- **Pano:** rugosidade 0,95–0,97, especular baixo (no shader × 0,25), senão o ambiente
  lava a cor.
- **Osso:** rugosidade 0,72; dente 0,45.
- **Madeira** 0,85, **couro** 0,6–0,7.
- **Metal:** precisa de ambiente.
  - Aço: metal 0,92, rugosidade 0,34.
  - Ferro escuro: metal 0,55, rugosidade 0,42 ("metal puro fica preto sem ambiente").
  - Ferro gasto: metal 0,7, rugosidade 0,35.
- **Paleta do necromante da referência (escuro, mas com degraus):**
  - pano `#17161a`, borda do pano `#2a2622`;
  - couro `#2b2119`;
  - ferro `#45484b`, brilho `#6d7072`, gasto `#8a8d8c`;
  - osso `#cbbf9f`, sombra do osso `#6e6450`;
  - pele `#8d8a7a`;
  - verde mágico `#4dff7a`.
- **Desgaste nas quinas (máscara de curvatura):**
  1. Quina escura até 60%.
  2. Manchas de tom de 0,72–1,06×.
  3. Sujeira puxando para marrom.
  4. Lasca clara onde a quina gasta.
  5. Riscos.
  6. Rugosidade sobe na sujeira e desce na lasca.

  Força 0,2–0,25: **pouco**.
- **Cor de vértice é linear:** 0,42 linear já sai bege claro. Barro sobre lã escura:
  0,022, não 0,07.
- Alisar normais e cor nas peças de metal, ou o triângulo aparece no reflexo.

## 5. Pele que não parece manequim (o mínimo; não é a prioridade)
O manequim vem de três coisas: falta de sobrancelha, olho arregalado sem cílio e pele de
uma cor só. Na pele:
- **Cor:** tom variando ±9%, manchas senis, órbita arroxeada, ponta do nariz e pálpebra
  avermelhadas, lábio lilás-acastanhado, ossos +10% e bochecha funda −18%.
- **Sombra do capuz pintada:** até −55% na testa.
- **Rugosidade:** 0,62 − 0,18 na zona oleosa. Pele velha é **fosca**; brilhando parece plástico.
- **Rugas finas** só no relevo (0,18 mm). Ruga desenhada parece risco de caneta.
- **Formas de velho na geometria:**
  - sobrancelha pesada +8,5 mm;
  - têmpora funda −6 mm;
  - bochecha chupada −8,5 mm;
  - sulco nasolabial;
  - cantos da boca caídos.

  O vinco é um sulco com um lado estufado, não um risco.
- **Olho:** branco escuro e úmido, só a íris acesa (emissivo 0,7). O olho todo aceso
  parece desenho animado.
- **Sobrancelha em fios** (~460 fitas de 4–8 mm).

## 6. Luz de apresentação
- `RoomEnvironment` 0,55 (no Blender: HDRI de estúdio fraco ou um World com gradiente).
- Hemisfério: céu `#dfe6ff`, chão `#3a3530`, intensidade 0,9.
- Sol quente `#fff1dd`, 2,2, de frente-esquerda-alto.
- Contraluz fria `#dfe6ff`, 1,6, de trás.
- Fundo `#2a2d38`, disco de chão `#3a3e4b`.
- Luz mágica fraca: com 2,2 pintava o manto todo de verde; usar ~0,2.

## 7. Conferência que pegou os defeitos
| Medida | Como |
|---|---|
| Perna atravessando o pano | Vértices da calça ou da bota a ≤ 3 cm do pano que ficam > 4 mm por fora dele. **Tolerância zero.** |
| Folga na cintura | 16 setores, a 4, 10 e 16 cm abaixo do cinto, em mm |
| Embolo | % de pares a 4 células com orientação invertida, no pior quadro; meta ≤ 8% |
| Malha furando placa | Raio de fora para dentro |
| Em pose | Atualizar as matrizes antes de medir |

## 8. Gosto do diretor (vale para todo personagem)
**Processo**
- Peças grandes e simples primeiro; crânios, correntes e gravações depois. Uma etapa
  aprovada por vez.
- Trabalhar simétrico.
- Repetir o **método** que ele já aprovou, com o mesmo código, não de memória.
- Listar os pontos fracos e **corrigir todos**.
- Medir antes de mostrar.
- Não reinterpretar demais o pedido.
- Para escolher, mostrar várias opções em imagem.
- Desempenho importa, mas a colisão do pano **nunca** é desligada para ganhar fps.

**Forma**
- Peça rígida termina **justa** no corpo, só com a beirada virada; nunca boca em sino.
- Nada de ponta no alto da cabeça.
- Nada "gordo": mais justo ao corpo.
- Mão meio aberta, não punho fechado que amassa.
- Capuz sem divisão no meio e sem bico em V na testa, com acabamento suave no ombro e no pescoço.
- Rachaduras finas e poucas; "craquelado" é rejeitado.
- Ferragens presas no cinto, não no corpo.

**Material**
- Metal tem que parecer metal: precisa de ambiente para refletir.
- Nada de "uma cor só": usado, desgastado, com degraus de tom.
- Nada pálido demais.
- Sujeira só quando pedida. Ele já pediu pano **limpo e novo**: perguntar antes de sujar.
- Pele que brilha e olho todo aceso são rejeitados.

**Pano e cabelo**
- O pano **nunca** é atravessado pela perna.
- Escorre pela superfície, não é fantasma: nunca reage sem encostar.
- Leve porém maleável, sem quicar; não emboca.
- Barba e cabelo pesam, caem e reagem atrasados, sem exagero de movimento.

**Pose e animação**
- Cotovelos longe do tronco.
- Ele odeia guarda agachada.
- Ataque reto à frente.
- Armar devagar, golpe rápido, recuperação longa.

**Prioridade**
- O "capriche no rosto" da referência foi um pedido específico daquele personagem, **não
  é regra geral**. A regra geral é **caprichar no design do personagem**: silhueta, roupa,
  caimento, props, contraste e leitura de longe. O rosto só precisa não parecer manequim
  (seção 5), sem rodada extra de detalhe.
