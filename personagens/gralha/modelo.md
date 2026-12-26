# Gralha-preta: modelo

`python3 personagens/gralha/modelo.py [so_modelo] [so_imagens]`: sem argumentos faz os ficheiros e todas as imagens.

## Ficheiros
| Ficheiro | O que é |
|---|---|
| `gralha.glb` (19 KB) / `gralha.fbx` (37 KB) | as duas malhas, `pousada` e `voando`, com um material e uma textura |
| `modelo.py` | malha, pintura e exportação |
| `fotos.py` | imagens, GIFs e as contas do movimento (`bater`, `bicar`) |
| `animacoes/voar.gif`, `bicar.gif`, `dobras.png` | prova da cor do vértice: nenhuma pose foi feita à mão |

## Números
| | `pousada` | `voando` | limite |
|---|---|---|---|
| Triângulos | 142 | 150 | 150 cada |
| Corpo / bico / cauda / asas / pernas | 69 / 9 / 4 / 28 / 32 | 58 / 4 / 10 / 78 / 0 | |
| Vértices no `.glb` | 126 | 122 | |
| Tamanho (mm) | 120 × 453 × 289 de alto | 919 de asa × 454 | 450; 920; 290 |
| Origem | entre os pés, no chão | centro do corpo, z 0 | |

Um material opaco, de duas faces; textura de **64 × 64 só dela**, só de cor; rugosidade 0,85; sem ossos.

- **As duas malhas estão no mesmo sítio** (origem 0, 0, 0): aberto num visualizador, o ficheiro mostra uma por cima da outra. O jogo vai buscar cada malha pelo nome.
- **Textura comum dos miúdos:** não existe no repositório. Quando existir, copiar estes 64 × 64 para um canto da de 128 e multiplicar o UV por 0,5, mais o canto.
- **Frente** = -Y no Blender, **+Z** no `.glb`; altura = Y no `.glb`. Os números das receitas em baixo são do `.glb`, em metros.

## A marca: cor do vértice
`COLOR_0` = (1, 1, 1, marca): a marca está no **alfa**, linear, no `.glb` e no `.fbx` (os dois relidos: o pulso dá 0,35).

| Malha | Marca |
|---|---|
| `voando` | corpo, cabeça e cauda 0; asa cresce com a distância ao ombro: pulso 0,35, dedo mais comprido 1, primeiro e último dedo 0,85 a 0,89 |
| `pousada` | tudo 0; anel do pescoço 0,4; cabeça e bico 1 |

**Não tinge.** O vermelho, o verde e o azul são 1 e o material é opaco, caso em que o glTF manda ignorar o alfa. Em three.js 0.170, com `vertexColors` ligado como o `GLTFLoader` o deixa, a cor sai certa; não é preciso desligar nada. Se o jogo tornar o material transparente, a marca passa a apagar o corpo.

**Cor por instância:** não usar a do `MultiMesh`, porque multiplica `COLOR`, alfa incluído, e estraga a marca. Passar fase e tom em `INSTANCE_CUSTOM`.

## Receita para o jogo
Shader de Godot, um por forma. As mesmas contas correram em three.js, com um desenho por bando (`InstancedMesh`); em Godot não foram testadas.

```glsl
shader_type spatial;
render_mode cull_disabled;                       // asas e cauda são folhas de duas faces
uniform sampler2D cor : source_color, filter_linear_mipmap;
varying float tom;

// voando. INSTANCE_CUSTOM: x = atraso da batida (0 a 7), y = tom (0,9 a 1,1)
void vertex() {
    float m = COLOR.a;
    float t = TIME * 4.0 + INSTANCE_CUSTOM.x;    // 4 batidas por segundo
    float c = mod(t, 7.0);                       // 3 batidas e um segundo a planar
    float forca = 1.0 - smoothstep(2.2, 3.0, c) + smoothstep(6.6, 7.0, c);
    float h = m * (0.22 * forca * sin(6.28318 * t - 0.9 * m) - 0.04);   // ponta de -0,18 a +0,26
    VERTEX.x -= sign(VERTEX.x) * h * h / max(0.83 * m, 0.001);          // a asa roda, não estica
    VERTEX.y += h;
    tom = INSTANCE_CUSTOM.y;
}
void fragment() {
    ALBEDO = texture(cor, UV).rgb * tom * (FRONT_FACING ? 1.0 : 0.7);   // por baixo da asa, mais escuro
    ROUGHNESS = 0.85;
    SPECULAR = 0.15;                             // com o valor normal (0,5) o céu fá-la cinzenta
}
```
O `- 0.9 * m` atrasa a ponta em relação ao ombro: é o que dobra o pulso.

```glsl
// pousada. b = 0 em pé, 1 com o bico no chão
vec2 inclina(vec2 p, vec2 eixo, float a) {       // p = (z, y); positivo = para a frente e para baixo
    p -= eixo;
    return eixo + vec2(p.x * cos(a) + p.y * sin(a), p.y * cos(a) - p.x * sin(a));
}
void vertex() {
    float m = COLOR.a;
    float s = mod(TIME + INSTANCE_CUSTOM.x, 1.6);  // duas bicadas e pausa
    float b = smoothstep(0.15, 0.28, s) - smoothstep(0.34, 0.51, s) + smoothstep(0.58, 0.71, s) - smoothstep(0.77, 0.94, s);
    float k = max(smoothstep(0.055, 0.105, VERTEX.y), step(VERTEX.z, -0.07));   // 0 só nas pernas
    vec2 p = inclina(VERTEX.zy, vec2(0.040, 0.180), 0.908 * b * m);             // pescoço, 52 graus
    p = inclina(p, vec2(-0.010, 0.112), 0.576 * b * k);                         // corpo, 33 graus
    VERTEX.zy = p;
}
```
- **Bicada:** b de 0 a 1 em 0,13 s, segura 0,06, volta em 0,17; duas seguidas e pausa (ciclo de 1,6 s em `bicar.gif`).
- **Alerta** ("cala-se e estica o pescoço"): b = -0,3, parado. Visto em three.js: endireita-se bem.
- **Levantar:** trocar `pousada` por `voando` com a mesma direção, 0,15 m acima do chão.
- **Bando:** escala 0,92 a 1,06, direção e atraso sorteados.

## Desvios do design
| O quê | Design | Modelo | Porquê |
|---|---|---|---|
| Câmera | 52° | 42° | encomenda atual |
| Largura da asa a meio | 165 | 190 a 198 | cruz mais larga vista a 42° |
| Dedos da asa | 70 a 95 | 85, 108, 125, 122, 104 | contam-se a 11 mm por píxel |
| Canal da marca | vermelho | alfa | no vermelho, a cor do corpo saía verde-água em quem multiplica a cor do vértice |
| Marca nas pontas | 1 em todas | 0,85 a 1 | cresce com a distância: a asa não torce ao bater |
| Batida | ponta -180 a +260 | igual, medido do centro do corpo e já com os 6° do repouso | |
| Bicada | cabeça desce 120, avança 60 | o bico desce 243, até ao chão | com 120 o bico parava a 12 cm do chão |
| Corpo na bicada | parado | inclina 33° sobre as pernas | sem isso o pescoço esticava como elástico |
| Cores pintadas | #596070, #2B2D35 | #5C656F, #292D34 | na luz de prova o azul do design puxava ao violeta |
| Preto das penas de voo e da barriga | `preto` | escurecido para `bico` | mais contraste com a faixa clara |
| Rugosidade | 0,45 ou 0,7 | 0,85, reflexo a 30% | o céu refletido fazia-a cinzenta |
| Largura da cabeça | 62 | 68 na nuca, 52 na testa | testa redonda |
| Triângulos da asa `voando` | 88 | 78 | os 10 foram para a testa |

## Inspetor
`inspecionar_glb.py` acusa dois pontos, os dois por ele esperar uma malha única em pé; o inspetor não foi mexido:
- **"Esperada 1 malha, encontradas 2":** o design pede duas formas.
- **"Altura 0,33 difere de 0,29":** soma a `pousada` com a `voando`, que fica 4 cm abaixo do zero. A `pousada` sozinha mede 0,289.

Não acusa falta de esqueleto, porque o design não tem chave `rig`. Triângulos, material opaco e tamanho da textura passam.

## Pontos fracos
- **Chão muito escuro, pousada, a 64 píxeis por pessoa:** lê-se como mancha com bico e cauda, mas só de lado, a 45° e de costas; de frente é um ponto escuro. A voar lê-se sempre, pela faixa clara. Em chão claro não há problema.
- **De perto a `voando` é mais cinzenta do que preta** na faixa da asa: é o preço de não sumir no escuro.
- De perto, a borda da frente da asa fechada vê-se como uma quina, a testa faz um degrau a 45°, e na bicada as costas têm um risco preto fino ao longo da asa. Nas imagens ao tamanho do jogo não se notam.
- De lado ao nível dos olhos a asa aberta é uma folha sem espessura. A 42° não se nota.
- As contas mexem posições, não normais: a luz na asa não muda com a batida. Não incomodou nas imagens de three.js.
- A forma foi feita por medidas; não se viram fotografias de gralha. A cauda reta segue o design, que a dá como por confirmar.

## Uso
- **Godot:** duas `MultiMesh`, uma por malha, `use_custom_data` ligado e `use_colors` desligado.
- **Unity:** `gralha.fbx`, Rig = None. A marca é o alfa da cor do vértice; o Lit padrão ignora-a.
- **three.js:** `GLTFLoader` e `InstancedMesh`; a marca é `color.a`.
- **Mixamo:** não se aplica, não há esqueleto.
