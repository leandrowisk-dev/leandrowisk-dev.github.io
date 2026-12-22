# Venâncio Cardo — Design

Este texto descreve o personagem como ele é hoje (22/12/2026). Esquerda e direita são as dele.

| Assunto | Onde está o detalhe |
|---|---|
| Peças, medidas, cores e ossos, para máquina | `design.json` |
| Cajado e as armas dos 6 níveis | `cajado.md` |
| Kits de armadura | `kits.md`, `kits.json` |
| Ombreiras, cinto e braçadeira | `armadura-v3.md` |
| Animações | `animacao.md` |
| Cores finais e texturas | `materiais.md` |

## Conceito visual
**"Um monge que carrega a espinha dos irmãos, e a única luz dele é a dos mortos."**
Venâncio ainda se veste de beneditino. Por cima da túnica vão o escapulário preto e o capuz do abade, que ele
vestiu porque não sobrou quem presidisse o ofício. Os ossos dos irmãos não ficam espalhados: formam uma coluna de
vértebras nas costas, e ela reaparece na curva do cajado, em volta do crânio do abade. A magia tem uma cor só,
verde-água.

## Silhueta
- **Forma base: ampulheta alta e estreita.** Em cima, um bloco claro (capuz e mozeta, ~0,58 m de largura). No meio, a
  cintura da corda e do cinto (~0,33 m). Embaixo, a saia de pregas (~0,74 m na barra). O corpo é magro; o volume vem do pano.
- **Elemento marcante:** o cajado, mais alto que ele (2,15 m), com uma **curva de vértebras cheia de espinhos em volta do
  crânio** e a campainha de ferro logo abaixo. Um vão em meia-lua separa o crânio da curva.
- **Capuz fundo e arredondado**, sem ponta no alto e sem cauda. A nuca fecha redonda, com pregas que caem nos ombros.
- **Mozeta curta:** acaba no alto do peito e deixa ver o escapulário, na frente e nas costas.
- **Assimetria nos braços e nos objetos.** As roupas grandes são simétricas.
  - Esquerda: manga larga, terço no punho, livro grande no quadril.
  - Direita: manga cortada, antebraço necrosado com braçadeira, cajado, tinteiro e crânio pequeno.
- **Proporções:** humano real, 1,72 m e ~7,5 cabeças. Capuz e cajado não contam na altura.

**Em preto chapado têm de aparecer:** cabeça redonda, degraus das ombreiras, a curva de espinhos com o crânio dentro, o sino
solto, a manga larga, o livro saindo do quadril e a barra larga.

## Pose
| Pose | Mão esquerda | Onde |
|---|---|---|
| **Parado no jogo** | **fechada, segurando o terço à frente do ventre**; o fio pende por baixo e o polegar passa as contas | `idle-loop`; é dela que toda ação sai e a ela que volta |
| Chamado | aberta, palma para baixo, puxando os mortos do chão | `summon`; em `cast` ela busca a força na runa do livro e a solta |
| Apresentação (pose de trabalho) | estendida, no gesto de chamar | `pose_apresentacao` no `design.json`, base do `rig_teste.png`; `preview.png` e `silhueta.png` saem do 1º quadro do `idle-loop` |

Nas três, as costas são curvadas (~22°), o pescoço vai à frente e os olhos acesos aparecem sob a borda do capuz. A direita
segura o cajado na vertical.

**Animações (10):** `attack`, `cast`, `death`, `hit`, `idle-loop`, `run-loop`, `summon`, `turn_l`, `turn_r`, `walk-loop`.

## Rosto e corpo
- Homem de 50 anos, ibérico, magro e gasto. Bochechas e têmporas fundas, nariz longo, barba grisalha rala.
- **Pele cinzenta**, sem rosado. O rosto fica quase todo na sombra do capuz.
- **Olhos acesos** em verde-água: os dois pontos de luz dentro da boca preta do capuz.
- **Mão e antebraço direitos necrosados:** pele cinza-azulada, veias acesas, pontas dos dedos pretas. Sem ferida nem
  deformação.
- **Mão esquerda viva**, com polegar, indicador e médio manchados de tinta.

## Roupas e acessórios

### Pano
| Peça | Como é |
|---|---|
| **Túnica e saia** | lã carvão; tronco justo e 14 pregas largas até ~4 cm do chão. **O fundo das dobras é escuro e frio, e a crista é mais clara**: é isso que dá peso ao pano. Barra com faixa cinza-osso entre dois vivos pretos, pesponto e poeira leve; 2 cortes discretos atrás |
| **Manga esquerda** | larga, em sino, com a mesma faixa na boca; cobre o livro quando o braço baixa |
| **Manga direita** | cortada acima do cotovelo, com uma tira de linho cinza amarrada na borda |
| **Escapulário** | painel preto, na frente e nas costas, com faixa dupla cinza-osso no contorno. No rodapé, **lápides bordadas com 41 traços**, um por irmão enterrado |
| **Capuz e mozeta** | um pano só, de lã cinza-osso quente, com debrum preto e pesponto claro. O forro é preto e faz a boca do capuz |
| **Pés** | bota de pano e tiras de mortalha |

### Ossos na roupa
- **Coluna das costas:** 14 vértebras e um sacro, no eixo do escapulário, maiores para baixo. Cada uma tem **forma de
  vértebra de verdade** (corpo, arco, espinho atrás e processos dos lados). É o motivo das costas, claro sobre preto.
- **Franja da frente:** 5 falanges penduradas na barra do escapulário.

### Armadura de relicário
Osso, ferro enegrecido e couro. Não é armadura de cavaleiro.
- **Ombreiras:** 3 placas de osso em telha por ombro; a de cima é uma omoplata. Moldura e rebites de ferro.
- **Correias** finas de couro sobre a mozeta, com um colchete de ferro no peito.
- **Cinto largo de couro** logo abaixo da corda, com fivela em ogiva e argolas. Tudo o que pende da cintura sai delas.
- **Braçadeira curta** só no braço direito, aberta sobre a veia acesa: ferro para segurar a necrose que sobe.

### Objetos
| Objeto | Como é |
|---|---|
| **Cajado, o Báculo da Espinha** | haste torta de freixo queimado, com 41 talhos. No alto, uma curva de 10 vértebras com espinhos abraça o crânio do abade e acaba num anel aceso, a vértebra do Tomé. O crânio tem as órbitas acesas e a **boca atada por uma tira de couro**. Pega de couro, tira de linho, ponteira feita da sapata da pá |
| **Campainha de finados** | sino de ferro escuro num gancho, solto da haste |
| **Livro dos Defuntos** | códice grosso de couro escuro com cantoneiras de ferro, preso por corrente no quadril esquerdo. Runa verde-água na capa, luz entre as folhas e uma fita vermelha |
| **Tinteiro de chifre e pena** | na frente-direita do cinto, com a tinta acesa |
| **Crânio do peregrino** | pequeno e baço, no quadril direito |
| **Terço de osso** | 3 voltas no punho esquerdo e um fio que acaba numa falange |

## Kits de equipamento
Venâncio tem **seis kits**, com os níveis comuns a todos os heróis: de Couro, de Ferro, de Aço, Gravado, Encantado e do
Abismo. **Só trocam peças:** máscara, ombreiras (com peito e coluna), braçadeiras, bacia, botas e arma. A roupa, o corpo e
as animações são sempre os mesmos, e o jogador pode misturar níveis. O visual deste documento é o nível 0.
Nos níveis 1 e 2 a arma não tem o crânio: ele fica na igreja, porque Venâncio não quer juiz olhando.
O nível 4 é **chapa escura com ouro**; a versão em marfim é só uma paleta alternativa.
Desenho e medidas estão em `kits.md` e `kits.json`; como gerar e trocar, em `kits/LEIA.md`.

## Paleta
Uma escala de quatro valores e um acento. A textura só escurece a cor do material, então a **cor que se vê** no pano sai da
pintura e pode diferir do hex da paleta (`materiais.md`).

| Chave | Hex | Uso | Significado |
|---|---|---|---|
| `habito` | #3A393F | dominante: túnica, mangas, meias (vê-se #3B3B43) | o preto beneditino, gasto |
| `tinta_preta` | #1F1E24 | escapulário (vê-se #18171C), forro do capuz, pontas dos dedos | a tinta e a sombra |
| `cinza_mortalha` | #66635E | corda, linho, barba; base da madeira do cajado. Capuz e mozeta são mais claros e quentes (vê-se #7A7367) | cinza de vela, a peça do abade |
| `osso` | #CBBE9C | crânios, vértebras, ombreiras, terço, folhas; base das faixas bordadas (#7F786A e #8F8771) | relíquias limpas |
| `couro` | #4A352A | cinto, correias, braçadeira | o ofício do encadernador |
| `ferro` | #8A8C90 | sino, corrente, fivela, molduras; é metal e lê escuro | o que foi enterrado |
| `pele` | #8C8580 | rosto e mão esquerda | o vivo sem cor |
| `necrose` | #5B6C7E | mão e antebraço direitos | o que morre primeiro |
| `espectral` | #3DFFC4 | **única cor de poder**: órbitas, anel do cajado, veias, runa, folhas, tinteiro | a luz dos mortos |
| `olhos` | #B4FFE8 | os olhos | a mesma luz, mais clara |
| `vermelho_rubrica` | #7A1C18 | só a fita do livro | o amor com que ele escrevia os nomes |

**Vizinhos que se separam:** boca preta no capuz claro; escapulário preto na túnica carvão; ossos claros no painel preto; mozeta
clara na túnica carvão. O pano é limpo e fosco; quem brilha é o ferro.

## Âncoras do roteiro → solução visual
| # | Âncora | Solução | Motivo de referência |
|---|---|---|---|
| 1 | Cajado com o crânio do abade e campainha | Báculo da Espinha: crânio dentro de uma curva de vértebras; sino de ferro no gancho | cajado com crânio, na forma de báculo de abade |
| 2 | Ossos dos 41 irmãos como relíquia | coluna de 14 vértebras e sacro, franja, terço; 41 traços no bordado e 41 talhos na haste | ossários de Évora e Sedlec; um ícone legível no lugar de muitos ossos pequenos |
| 3 | Capuz fundo, rosto na sombra, olhos acesos | capuz redondo sem cauda, forro preto, dois olhos emissivos | capuz com só os olhos brilhando |
| 4 | Mão direita necrosada, esquerda viva | manga cortada, faixa de linho, veias acesas e braçadeira aberta | parte do corpo "não humana" só com cor e luz |
| 5 | Livro acorrentado, runa e tinteiro acesos | livro pendurado das argolas do cinto, à esquerda; tinteiro à direita | grimório acorrentado |
| 6 | Hábito gasto, mozeta, corda | saia de pregas com barra limpa, mozeta curta, corda sobre o cinto | hábito beneditino real |
| 7 | Copista curvado que chama os mortos | parado, mão fechada no terço; o chamado fica em `cast`, `summon` | gesto de invocação |
| 8 | Uma só cor de poder | verde-água só em olhos, cajado, veias, livro e tinteiro; vermelho só na fita. **Sem almas em volta** | uma cor saturada sobre roupa escura |

**Focos, em ordem:** a boca do capuz com os olhos e o crânio do cajado ao lado; o terço na mão; a runa do livro. De costas, a
coluna. O olho descansa na saia.

## Notas para o Modelador
**Números de hoje:** 95 176 triângulos (limite 100 000), 5 malhas, **91 ossos** (52 Mixamo e 39 extras). O FBX do Mixamo leva
só os 52.

**Essencial:** boca preta com os olhos visíveis de frente; vão entre crânio e curva do cajado; coluna que lê como osso; contraste
das dobras da saia; ombreiras; livro com a runa; mão fechada no terço.

**Pode simplificar:** barba, pena, tiras dos pés, nó da faixa do braço.

**Não incluir:** cauda ou ponta no capuz, almas ou chamas em volta dele, barra em dente de serra, lama, sangue, armadura de
cavaleiro, cruz no peito. Letras legíveis também não, no nível 0; a exceção é o kit Encantado (nível 5), que traz
"REQVIEM AETERNAM DONA EIS" escrito nas faixas acesas.

## Histórico de correções
Em 21/12/2026 o personagem saiu do estilo de primitivas para humano realista e riggado. No mesmo dia foi refeito para ler como
necromante (cajado com crânio, mão necrosada, luz verde-água) e ganhou o design v2: ampulheta, escapulário com a coluna de
vértebras e escala de quatro valores. Em 22/12/2026 entraram a armadura de osso, ferro e couro, o pano com pregas e bordados e, a
pedido do usuário, saíram a cauda do capuz e as almas, a mozeta encurtou e o cajado foi refeito. Ainda em 22/12 a mão esquerda
passou a segurar o terço na pose parada, as vértebras ganharam forma de osso, as dobras da túnica ganharam contraste e ficaram
prontos os seis kits.
