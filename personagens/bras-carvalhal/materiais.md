# Brás Carvalhal: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade, azul = metal, sempre 0).
Sem emissão. Atlas de 2048 na cheia e 512 na leve. Malha, UV, ossos e pesos dos `.glb` comparados com os do modelo aprovado: diferença 0.
Fotos em `materiais.png` (primeira faixa, antes e depois a 42°; segunda, quatro variações da leve); os 64 px, ao lado do Soeiro e do Martim, em `tamanho_jogo.png`.
Origem das texturas em `licencas.md`.

## Variações de cor: é uma MÁSCARA
A túnica **não** foi junta num retângulo do atlas: isso mudava a UV do modelo aprovado. Cada versão tem uma imagem à parte, do tamanho do atlas, na mesma UV:

| Arquivo | Vermelho | Verde | Azul |
|---|---|---|---|
| `bras-carvalhal_leve_mascara.png` (512), `bras-carvalhal_mascara.png` (2048) | túnica | avental, sem o debrum | cabelo e sobrancelha |

A conta, em valores **lineares**, por canal: `cor × (1 + máscara × (fator − 1))`. Onde há serradura a máscara desce: o pó não muda de cor com o pano.

| Peça | Fatores (R, G, B) |
|---|---|
| Túnica | castanho 1, 1, 1 · palha 1,84, 2,15, 1,98 · cinza 0,95, 1,24, 1,78 · escuro 0,50, 0,47, 0,46 |
| Avental | claro 1, 1, 1 · curtido 0,66, 0,52, 0,42 · cinzento 0,74, 0,80, 0,98 |
| Cabelo | castanho 1, 1, 1 · preto 0,27, 0,36, 0,59 · louro 2,07, 2,37, 1,93 |

São 4 × 3 × 3 = 36 combinações com a mesma malha. Duas maneiras de as usar:
- **Imagem pronta** (a que foi fotografada): `python3 personagens/bras-carvalhal/materiais.py variar leve palha curtido preto saida.jpg` grava só o mapa de cor, para trocar o `albedo_texture`.
  Precisa dos mapas finais na pasta de trabalho (`pintar`).
- **No shader**, uma textura para todos e três cores por figura (trecho **não testado** no Godot):
```
shader_type spatial;
render_mode cull_disabled;
uniform sampler2D cor : source_color; uniform sampler2D orm; uniform sampler2D relevo : hint_normal; uniform sampler2D mascara;
instance uniform vec3 f_tunica = vec3(1.0); instance uniform vec3 f_avental = vec3(1.0); instance uniform vec3 f_cabelo = vec3(1.0);
void fragment() {
	vec3 m = texture(mascara, UV).rgb, o = texture(orm, UV).rgb;
	ALBEDO = texture(cor, UV).rgb * mix(vec3(1.0), f_tunica, m.r) * mix(vec3(1.0), f_avental, m.g) * mix(vec3(1.0), f_cabelo, m.b);
	AO = o.r; ROUGHNESS = o.g; METALLIC = o.b; NORMAL_MAP = texture(relevo, UV).rgb;
}
```
Os fatores são números lineares, não cores do seletor. Se `instance uniform` não existir no `gl_compatibility` da versão usada, um material por combinação.
A máscara deve ser importada sem compressão com perdas e como dado, não como cor.

## Superfícies (medidas no mapa da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| `tunica` | corpo, cintura, saia, mangas | lã com trama, fio irregular; franzido escuro no fundo, alto gasto; suor na gola, serradura nos antebraços | fio de 2,7 mm | 0,90 / 0,95 / 0,97 | #7B6245 |
| `tunica__avesso` | avesso da saia, boca das mangas | a mesma lã, na sombra | igual | 0,93 / 0,95 / 0,97 | #443321 |
| `avental`, `avental__risco` | avental | couro claro: grão, manchas de uso, riscos de medir, mancha da mão, dois remendos cosidos, pingos de cola, serradura nas dobras | ponto do remendo de 10,5 mm; pesponto de 10,6 | 0,58 / 0,67 / 0,78 | #A68A68 |
| `avental__debrum` | beira | couro mais escuro, com pesponto claro | | 0,60 / 0,61 / 0,66 | #6E5439 |
| `avental__avesso` | avesso | carnaz, sem brilho | | 0,93 | #806643 |
| `cesto` | cesto | vime em tabuleiro, tira a tira: tom de cada tira, fibra ao comprido, sombra nos cruzamentos, beira enrolada | tiras de pé de ~32 mm, as deitadas de ~44 | 0,61 / 0,75 / 0,88 | #9B7A4E |
| `cesto__boca` | fundo | quase preto | | 0,95 | #170E08 |
| `carvalho` (raios) | `opc_raios` | madeira rachada de fresco, **clara**, topo mais claro | veio fino, ao comprido | 0,78 / 0,80 / 0,82 | #C7AE82 |
| `carvalho` (pau) | `pau_de_carvalho` | madeira velha, **castanha**; polida nas duas pegas, corte novo no encaixe | veio largo, ao comprido | 0,42 / 0,65 / 0,82 | #856541 |
| `couro` | correias, cinta, sapatos | couro escuro, vincos, quina raspada; pó no sapato | | 0,55 / 0,69 / 0,85 | #543D29 |
| `linho` | gola, punhos | linho com nós | fio de 1,5 mm | 0,90 / 0,93 / 0,95 | #908062 |
| `calca`, `calca__remendo` | calça | tafetá de fio aberto, joelho gasto, um remendo cosido | fio de 3,0 mm | 0,93 / 0,95 / 0,97 | #5C5549, #827460 |
| `pele`, `olhos` | rosto, mãos | barba de dois dias, pescoço roçado da correia, cola seca nos dedos | fio da barba de 1,6 mm | 0,59; 0,26 | #AA7B5C |
| `cabelo` | cabelo, sobrancelha | mechas do redemoinho para fora | | 0,60 / 0,65 / 0,74 | #614731 |

## Leitura (luminância linear mediana do mapa de cor, provisória e final)
| | Cheia | Leve |
|---|---|---|
| Túnica | 0,163 → **0,133** | 0,163 → **0,136** |
| Avental | 0,337 → **0,296** | 0,330 → **0,302** |
| Cesto | 0,198 → **0,214** | 0,192 → **0,198** |
| Boca do cesto | 0,007 → **0,005** | 0,008 → **0,005** |
| Raios | 0,318 → **0,443** | 0,307 → **0,437** |
| Pau | 0,300 → **0,147** | 0,274 → **0,148** |

Os raios têm o triplo da luminância do pau (antes eram iguais) e quase noventa vezes a da boca. O avental tem o dobro da túnica.

## Diferenças do design
- **Pau e raios** eram os dois `carvalho`, com a mesma claridade (0,31): pedido de os separar. A chave continua `carvalho`.
- **Vime** mais claro e dourado do que o #A37B4E, para saltar da túnica vista de costas.
- **Túnica** um pouco mais escura do que a provisória, para se separar do vime e do avental.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem trama fina, com as manchas e as mechas maiores.
- **Olhos:** o buraco da órbita é um polígono com bicos, maior à esquerda. Pinta-se só uma amêndoa igual dos dois lados e o que sobra fica pele.
- **Cabelo:** mechas maiores e com mais contraste do que na cheia, para a casca não se ler lisa.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---:|---:|
| `bras-carvalhal.glb` | 2291 | 4590 |
| `bras-carvalhal.fbx` | 8210 | 4486 |
| `bras-carvalhal_mixamo.fbx` | 8199 | 4475 |
| `bras-carvalhal_leve.glb` | 468 | 483 |
| `bras-carvalhal_leve.fbx` | 827 | 506 |

Tamanhos de antes das ações; os de agora estão no `animacao.md`. A máscara fica fora do `.glb`: mais 25 KB na leve e 221 na cheia.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/bras-carvalhal/materiais.py       base    leve                  # pelo script dele: o comum falha nas correias, que não têm pesos no objeto
python3 personagens/camponeses/comum/materiais.py     pintar  bras-carvalhal leve
python3 personagens/camponeses/comum/materiais.py     aplicar bras-carvalhal leve   # .glb, .fbx e, na cheia, _mixamo.fbx
python3 personagens/bras-carvalhal/materiais.py       mascara leve                  # depois de `pintar`, sem `rapido`
```
O mesmo com `cheia`. As cores estão em `TUNICA`, `AVENTAL`, `COURO`, `RAIO` e `PAU`, e as variações em `TONS`, no `materiais.py` daqui. O `modelo.py` regrava os arquivos com o atlas
provisório: depois dele, rode `aplicar`.

## Limites
- **Leve, olho esquerdo:** já não está borrado, mas o recorte da malha continua maior do que o direito e, de perto, os dois olhos não são iguais.
- **Leve, cabelo:** visto de frente, a franja são poucas faces grandes e lê-se facetada. A cor ajuda no alto e de lado; ali não chega.
- **Leve, emenda do peito** (z 1236): o peito e o franzido encostam sem casar vértice a vértice e abre-se um fio escuro. É da malha; a pintura faz dele uma costura.
- **Leve, riscos e pontos do avental:** borrados de perto (0,19 px por mm).
- **Pau sobre a túnica:** luminância quase igual (0,147 e 0,133). A 64 px separa-os a aresta iluminada, não a cor. Com a túnica escura ou palha separa-se melhor.
- **Raios, cheia:** de perto, o veio mostra degraus de tom ao longo da vara.
- **De costas, cheia e leve:** o cesto tapa quase toda a túnica, e o que distingue as variações é a manga e a saia.
- **Túnica cinza:** aproxima-se do Soeiro na cor; o que os separa é o cesto e a cabeça descoberta. As variações foram vistas só na leve, na pose parada.
