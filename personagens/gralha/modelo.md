# Gralha-preta: modelo

`python3 personagens/gralha/modelo.py [so_modelo] [so_imagens]`: sem argumentos faz os ficheiros e todas as imagens.

## Ficheiros
| Ficheiro | O que é |
|---|---|
| `gralha.glb` (19 KB) / `gralha.fbx` (37 KB) | as duas malhas, `pousada` e `voando`, com um material e uma textura |
| `modelo.py` | malha, pintura e exportação |
| `gralha_voando.gdshader`, `gralha_pousada.gdshader` | o movimento, para Godot |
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

**Cor por instância:** no `MultiMesh` do Godot fica **ligada e sempre branca**. Desligada, em *Compatibility*, `COLOR` chega a zero ao shader e nada se mexe; de outra cor, multiplica a marca. O tom vai em `INSTANCE_CUSTOM.y`.

## Receita para o jogo
Dois shaders prontos, `gralha_voando.gdshader` e `gralha_pousada.gdshader`, iguais aos blocos em baixo. Corridos em Godot 4.7.2, *Compatibility*, com o código que se segue.

### Montar um bando
```gdscript
# forma: "voando" ou "pousada"; cena: o gralha.glb instanciado
func bando(cena: Node, forma: String, quantas: int) -> MultiMeshInstance3D:
	var malha: Mesh = cena.find_child(forma, true, false).mesh
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true                  # os dois antes de instance_count
	mm.use_custom_data = true
	mm.mesh = malha
	mm.instance_count = quantas
	for i in quantas:
		mm.set_instance_color(i, Color.WHITE)
		mm.set_instance_custom_data(i, Color(randf() * 7.0, randf_range(0.9, 1.1), 0.0, 0.0))
	var mat := ShaderMaterial.new()
	mat.shader = load("res://gralha_%s.gdshader" % forma)
	mat.set_shader_parameter("cor", malha.surface_get_material(0).albedo_texture)
	var no := MultiMeshInstance3D.new()
	no.multimesh = mm
	no.material_override = mat
	no.extra_cull_margin = 0.3            # a asa sai da caixa da malha
	return no

# pôr a gralha i num sítio, a olhar para um ponto à mesma altura
func por(no: MultiMeshInstance3D, i: int, sitio: Vector3, alvo: Vector3, escala := 1.0) -> void:
	var b := Basis.looking_at(alvo - sitio, Vector3.UP, true)      # true: a frente dela é +Z
	no.multimesh.set_instance_transform(i, Transform3D(b.scaled(Vector3.ONE * escala), sitio))
```
Com um nó em vez de instância é `look_at(alvo, Vector3.UP, true)` (`use_model_front = true`). Sem isso voa de costas.

### `INSTANCE_CUSTOM`
| | `voando` | `pousada` |
|---|---|---|
| x | atraso da batida, 0 a 7 | atraso da bicada, 0 a 1,6 s |
| y | tom, 0,9 a 1,1 | tom, 0,9 a 1,1 |
| z | 1 = bate sem planar; 0 = três batidas e um segundo a planar | 1 = alerta, parada de pescoço esticado; 0 = bica |

- **Levantar voo:** trocar `pousada` por `voando` com a mesma direção, 0,15 m acima do chão e **z = 1**, para sair a bater. Depois de um segundo, levar z a 0 em cerca de 0,3 s.
- **Alerta:** levar z de 0 a 1 em cerca de 0,2 s. É o que a gralha faz na terra tomada, em vez de voar.
- **Bicada:** 0,13 s a descer, 0,06 em baixo, 0,17 a subir; duas seguidas e pausa.
- **Bando:** escala 0,92 a 1,06, direção, atraso e tom sorteados.

### `gralha_voando.gdshader`
```glsl
shader_type spatial;
// Gralha a voar. INSTANCE_CUSTOM: x = atraso da batida (0 a 7), y = tom (0.9 a 1.1), z = 1 bate sem planar (levantar voo), 0 bate e plana.
// Precisa de use_colors ligado e de cada instância com cor branca: a marca da asa vem em COLOR.a.
render_mode cull_disabled;                       // asas e cauda são folhas de duas faces

uniform sampler2D cor : source_color, filter_linear_mipmap;
varying float tom;

void vertex() {
    float m = COLOR.a;
    float t = TIME * 4.0 + INSTANCE_CUSTOM.x;    // 4 batidas por segundo
    float c = mod(t, 7.0);                       // 3 batidas e um segundo a planar
    float forca = 1.0 - smoothstep(2.2, 3.0, c) + smoothstep(6.6, 7.0, c);
    forca = max(forca, INSTANCE_CUSTOM.z);
    float h = m * (0.22 * forca * sin(6.28318 * t - 0.9 * m) - 0.04);   // ponta de -0,18 a +0,26 m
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

### `gralha_pousada.gdshader`
```glsl
shader_type spatial;
// Gralha pousada. INSTANCE_CUSTOM: x = atraso da bicada (0 a 1.6 s), y = tom (0.9 a 1.1), z = 1 em alerta (parada, pescoço esticado), 0 a bicar.
// Precisa de use_colors ligado e de cada instância com cor branca: a marca do pescoço vem em COLOR.a.
render_mode cull_disabled;                       // asas e cauda são folhas de duas faces

uniform sampler2D cor : source_color, filter_linear_mipmap;
varying float tom;

vec2 inclina(vec2 p, vec2 eixo, float a) {       // p = (z, y); positivo = para a frente e para baixo
    p -= eixo;
    return eixo + vec2(p.x * cos(a) + p.y * sin(a), p.y * cos(a) - p.x * sin(a));
}

void vertex() {
    float m = COLOR.a;
    float s = mod(TIME + INSTANCE_CUSTOM.x, 1.6);  // duas bicadas e pausa
    float b = smoothstep(0.15, 0.28, s) - smoothstep(0.34, 0.51, s) + smoothstep(0.58, 0.71, s) - smoothstep(0.77, 0.94, s);
    b = mix(b, -0.3, INSTANCE_CUSTOM.z);           // 0 em pé, 1 com o bico no chão, -0,3 em alerta
    float k = max(smoothstep(0.055, 0.105, VERTEX.y), step(VERTEX.z, -0.07));   // 0 só nas pernas
    vec2 p = inclina(VERTEX.zy, vec2(0.040, 0.180), 0.908 * b * m);             // pescoço, 52 graus
    p = inclina(p, vec2(-0.010, 0.112), 0.576 * b * k);                         // corpo, 33 graus
    VERTEX.zy = p;
    tom = INSTANCE_CUSTOM.y;
}

void fragment() {
    ALBEDO = texture(cor, UV).rgb * tom * (FRONT_FACING ? 1.0 : 0.7);
    ROUGHNESS = 0.85;
    SPECULAR = 0.15;                             // com o valor normal (0,5) o céu fá-la cinzenta
}
```

## Desvios do design
| O quê | Design | Modelo | Porquê |
|---|---|---|---|
| Câmera | 52° | 42° | encomenda atual |
| Largura da asa a meio | 165 | 190 a 198 | cruz mais larga vista a 42° |
| Dedos da asa | 70 a 95 | 85, 108, 125, 122, 104 | contam-se a 11 mm por píxel |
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
- **Godot:** duas `MultiMesh`, uma por malha, com `use_colors` **e** `use_custom_data` ligados antes de `instance_count`, e `set_instance_color(i, Color.WHITE)` em cada instância. Código em "Montar um bando".
- **Unity:** `gralha.fbx`, Rig = None. A marca é o alfa da cor do vértice; o Lit padrão ignora-a.
- **three.js:** `GLTFLoader` e `InstancedMesh`; a marca é `color.a`.
- **Mixamo:** não se aplica, não há esqueleto.
