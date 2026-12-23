# Guia de materiais PBR para personagens

Para o **Artista de materiais** e o **Revisor**: o que os estúdios AAA fazem, traduzido
para texturas por código (numpy e Pillow, sem GPU) em `.glb` e `.fbx`. **[testado]** =
conferido no Blender 5.3 deste ambiente. **[estimativa]** = sem medida publicada.

## 1. Princípios (e o porquê de cada um)

1. **Albedo é cor sem luz**, sem sombra, AO ou brilho pintados: o motor calcula a luz,
   e o que estiver pintado erra quando ela muda. A micro-oclusão entra só como um tom leve.
2. **Não metal fica entre ~50 e ~240 sRGB** (30 no mínimo tolerado). Carvão ≈ 39 e
   neve ≈ 232; fora disso a GI quebra e o personagem parece recortado.
3. **Metálico é 0 ou 1** (meio-termo só na transição). O glTF mistura linearmente um
   BRDF de metal e um de dielétrico, e 0,5 não existe. Ferrugem, pátina e sujeira = 0.
4. **Metal tem albedo claro (~140–255 sRGB)**, porque é o F0 medido (70–100% de
   reflexão). Metal "escuro" se faz com rugosidade e sujeira, não com albedo preto.
5. **Não metal reflete 4%** (F0 0,04, IOR 1,5, fixo no glTF). A pele reflete ~2,8%
   (`Specular IOR Level` 0,35). O brilho do dielétrico vem da rugosidade.
6. **A rugosidade conta a história** e independe da cor. Rugosidade uniforme é o sinal
   nº 1 de amador, e materiais com a mesma rugosidade parecem o mesmo material.
7. **Escala física** (fio 0,4–1,1 mm, anel 1–10 mm, poro 0,04–0,5 mm): o olho mede o
   tamanho do personagem pelo detalhe, e uma trama gigante vira "boneco".
8. **Três escalas:** macro (manchas e sujeira, 10–50 cm), meso (veio, trama, costura,
   1–10 mm) e micro (< 1 mm, na normal e na rugosidade). Com uma só, o material vira
   papel de parede de perto ou fica liso de longe.
9. **Desgaste com causa:** bordas convexas gastas, sujeira nas cavidades e **de baixo
   para cima** (barra, botas), polimento onde se toca. Aleatório lê como ruído; com
   causa, lê como história.
10. **A paleta manda:** a textura de cor é um multiplicador perto de 1,0; o detalhe
    aparece de perto e não muda a leitura de longe (`silhueta.png`).
11. **sRGB × linear:** cor e emissivo são sRGB; rugosidade, metálico, AO e normal são
    lineares (Non-Color). Rugosidade lida como sRGB fica brilhante nos médios.

## 2. Valores por material

O albedo vem da **paleta do Designer**; a tabela serve para ver se a cor é plausível.
Os valores sRGB de 8 bits foram convertidos de medidas lineares.

| Material | Albedo sRGB | Metal | Rugosidade | Escala do detalhe | Fonte |
|---|---|---|---|---|---|
| Lã (hábito, manto) | 50–220 | 0 | 0,80–1,00 | fio ~1,1 mm (≈ 9 fios/cm) | Rug.: Roblox. Fios: Durham (reconstrução) |
| Linho | 120–230 (cru 190–215) | 0 | 0,75–0,95 | fio 0,4–0,6 mm (17–24 fios/cm) | Rug.: Roblox. Fios: Wolverton (ADS) |
| Couro | 35–150 (preto ≈ 35/36/38) | 0 | 0,50–0,70 (polido 0,25–0,40) | grão 0,3–1 mm; vinco 2–10 mm | Unity *Dark Dielectric*; Roblox |
| Madeira | nova 158–172; velha 97–110 | 0 | 0,70–0,90 (verniz 0,20–0,30) | anel 1–10 mm; poro 0,1–0,3 mm | Albedo: tabela não oficial¹; rug.: Roblox |
| Ferro forjado/aço | 140–200 (polido 197/199/200) | 1 | 0,30–0,70 | risco 0,05–0,2 mm | Unreal (0,56/0,57/0,58 linear) |
| Ferrugem | 60–140 laranja-marrom [estimativa] | **0** | 0,75–0,95 | mancha 2–30 mm | Óxido = dielétrico (Guia PBR Adobe) |
| Bronze | ≈ 220/170/120 [estimativa] | 1 | 0,25–0,60 | riscos, polimento | Cobre 250/209/194 (Unreal) |
| Pátina (verdete) | verde 80–160 [estimativa] | **0** | 0,70–0,90 | nas cavidades | Guia PBR Adobe |
| Ouro / prata | 255/227/157 / 252/250/245 | 1 | 0,10–0,40 | — | Unreal; spec. glTF (ouro) |
| Osso | 180–225 amarelado [estimativa] | 0 | 0,45–0,75 | poro 0,1–0,5 mm; lamelas | Rug.: Roblox (≈ 0,5) |
| Pele | 108 (escura) a 160 (clara) | 0 | 0,35–0,60 (começar em 0,40) | poro 0,04–0,08 e 0,25–0,5 mm | Albedo¹; rug.: Epic; poros: Flament 2015 |
| Papel/pergaminho | 203–218 / 150–200 | 0 | 0,70–0,95 | fibra 0,02–1 mm | Albedo¹ |
| Corda | 110–190 | 0 | 0,85–1,00 | torção ~1–1,5× o diâmetro [estimativa] | Rug.: Roblox |
| Limite: carvão | ≈ 39 | 0 | 0,90–1,00 | — | Unreal (0,02 linear) |

¹ Tabelas de albedo de terceiros (pele 0,15–0,35 linear; madeira; papel 0,6–0,7
linear), achadas pela busca, e não documentos oficiais. A Unity (*Making believable
visuals*) diz que um não metal pintado abaixo de 0,2 é escuro demais e acima de 0,8 é
claro demais.

## 3. Receitas procedurais (numpy + Pillow)

Para repetir **sem emenda**:
1. todo ruído vem de grades periódicas (índice `% c`);
2. as frequências são **inteiras** por ladrilho (fios, anéis, células);
3. as distâncias e derivadas dão a volta (`np.roll`, `(d + n/2) % n - n/2`).

Teste: `d = np.abs(h - np.roll(h, 1, 1)).mean(0)`; `d[0]` (emenda) deve estar dentro de
`d[1:]`. Cada receita devolve `cor` (multiplicador **linear** 0,8–1,0), `rug` e `h`
(altura). Todas foram testadas: repetem sem emenda e geram 1024² em < 1 s (o metal em ~15 s).

```python
import numpy as np
from PIL import Image

def _eixo(n, c):
    t = np.arange(n, dtype=np.float32) * c / n
    i0 = np.floor(t).astype(int); f = t - i0
    return i0, (i0 + 1) % c, f * f * (3 - 2 * f)

def ruido(n, cx, seed=0, oitavas=4, persist=0.5, cy=None):
    """Value noise periódico; cx≠cy dá ruído esticado (veio, fibras)."""
    rng = np.random.default_rng(seed); cy = cy or cx
    out = np.zeros((n, n), np.float32); amp, tot = 1.0, 0.0
    for o in range(oitavas):
        a_, b_ = cx * 2**o, cy * 2**o
        g = rng.random((b_, a_)).astype(np.float32)
        x0, x1, fx = _eixo(n, a_); y0, y1, fy = _eixo(n, b_)
        fy, fx = fy[:, None], fx[None, :]
        out += amp * ((g[y0][:, x0]*(1-fx) + g[y0][:, x1]*fx)*(1-fy)
                      + (g[y1][:, x0]*(1-fx) + g[y1][:, x1]*fx)*fy)
        tot += amp; amp *= persist
    return out / tot

def voronoi(n, c, seed=0):
    """Voronoi periódico: 1 ponto por célula, busca nas 9 vizinhas. d1, d2 em px."""
    p = np.random.default_rng(seed).random((c, c, 2)); s = n / c
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) + 0.5
    ci, cj = (y // s).astype(int), (x // s).astype(int)
    d1 = np.full((n, n), 1e9, np.float32); d2 = d1.copy()
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            i, j = ci + di, cj + dj; q = p[i % c, j % c]
            d = np.hypot(x - (j + q[..., 1]) * s, y - (i + q[..., 0]) * s)
            d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    return d1, d2

def normal_gl(h, forca):
    """Normal tangente OpenGL (+Y = verde para cima), como o glTF pede."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5   # linha 0 = topo
    v = np.stack([-dx * forca, dy * forca, np.ones_like(h)], -1)
    v /= np.linalg.norm(v, axis=-1, keepdims=True)
    return (v * 127.5 + 127.5).astype(np.uint8)          # azul sempre > 128

def srgb(lin):   # a cor é decodificada de sRGB pelo motor: codifique antes de salvar
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, 12.92*lin, 1.055*lin**(1/2.4) - 0.055)
```
```python
def salvar(prefixo, cor, rug, h, forca=4.0, ao=None, metal=0.0):
    Image.fromarray((srgb(cor) * 255 + .5).astype(np.uint8)).save(f"{prefixo}_cor.png")
    ao = np.ones_like(rug) if ao is None else ao
    orm = np.stack([ao, rug, np.broadcast_to(metal, rug.shape)], -1)  # R=AO G=rug B=metal
    Image.fromarray((np.clip(orm, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{prefixo}_orm.png")
    Image.fromarray(normal_gl(h, forca)).save(f"{prefixo}_normal.png")
```
A `forca` age por pixel (2–8). Ao dobrar a resolução do ladrilho, dobre a força.

**3.1 Trama de tecido (tafetá).** Fios em X e Y com perfil `|sin|`, alternando por
cima e por baixo num xadrez de células, com jitter (o fio não é reto), fiapos e
manchas de rugosidade.
```python
def trama(n=1024, fios=32, seed=1):           # fios por ladrilho: INTEIRO e par
    x = (np.arange(n) + 0.5) / n * fios; X, Y = np.meshgrid(x, x)
    j = ruido(n, 16, seed + 1) * 0.25          # fio não é reto
    fu, ft = np.abs(np.sin(np.pi*(X + j))), np.abs(np.sin(np.pi*(Y + j)))
    cima = ((np.floor(X) + np.floor(Y)) % 2) > 0
    h = np.where(cima, fu**.5*(.6+.4*ft), ft**.5*(.6+.4*fu))
    h = .85*h + .15*ruido(n, 64, seed + 2, 2)  # fiapos
    cor = .86 + .10*h + .06*(ruido(n, 8, seed) - .5)
    rug = .86 + .08*(1 - h) + .10*(ruido(n, 4, seed + 5, 3) - .5)  # topo do fio mais liso + manchas
    return cor, rug, h
```
Escala: lã grossa (9 fios/cm) com 32 fios por ladrilho dá um ladrilho de 3,5 cm
(`escala_m=0.035`); linho (20 fios/cm) dá 1,6 cm. Precisa de ≥ 4 px por fio, senão
gera moiré. Para sarja, use `cima = (floor(X) + floor(Y)) % 3 == 0` com `fios`
múltiplo de 3. Para lã felpuda, mais fiapos e `KHR_materials_sheen`.

**3.2 Veio de madeira.** Anéis numa fase que corre ao longo da peça (X), deformada
por ruído largo e esticado, com estrias e poros alongados.
```python
def madeira(n=1024, aneis=10, seed=2):
    Y = np.meshgrid(np.arange(n)/n, np.arange(n)/n)[1]
    fase = Y*aneis + .6*ruido(n, 2, seed, 3, cy=3)     # aneis: INTEIRO
    anel = (fase % 1)**3                               # lenho tardio fino e escuro
    fibras = ruido(n, 4, seed + 3, 3, cy=192)          # esticado ao longo de X
    poros = (ruido(n, 24, seed + 1, 1, cy=256) > .78).astype(np.float32)
    h = .5*(1 - anel) + .35*fibras - .3*poros
    return .80 + .17*(1 - anel) - .05*poros, .65 + .2*anel + .1*poros, h
```
Alinhe o X do UV ao comprimento do cajado. Na empunhadura, rugosidade −0,2 e cor
levemente mais escura (gordura).

**3.3 Couro.** O grão é a rede de sulcos nas bordas do Voronoi (`d2 − d1` pequeno),
mais ruído para os vincos.
```python
def couro(n=512, celulas=24, seed=4):          # 24×24 células por ladrilho
    d1, d2 = voronoi(n, celulas, seed)
    sulco = np.clip((d2 - d1) / 3.0, 0, 1)     # 0 na borda = vale
    h = .7*sulco + .3*ruido(n, 32, seed, 3)
    return .88 + .10*h, .55 + .20*(1 - sulco), h
```
Escala: 24 células em 1,5 cm dão ≈ 0,6 mm por célula. Dobras e bordas que roçam ficam
mais claras e lisas (0,35).

**3.4 Metal riscado.** Segmentos finos numa direção de polimento (±15°). O risco
**baixa** a rugosidade e afunda a altura, sobre manchas largas de rugosidade.
```python
def metal(n=1024, riscos=400, seed=5):
    rng = np.random.default_rng(seed); y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    r = np.zeros((n, n), np.float32); base = rng.uniform(0, np.pi)
    for _ in range(riscos):
        cx, cy = rng.random(2)*n; a = base + rng.normal(0, .25)
        dx, dy = (x - cx + n/2) % n - n/2, (y - cy + n/2) % n - n/2   # dá a volta
        u, v = dx*np.cos(a) + dy*np.sin(a), -dx*np.sin(a) + dy*np.cos(a)
        m = (np.abs(u) < rng.uniform(.02, .25)*n/2) & (np.abs(v) < .8)
        r[m] = np.maximum(r[m], rng.uniform(.3, 1))
    manchas = ruido(n, 4, seed + 1, 5)
    rug = np.clip(.35 + .25*(manchas - .5) - .15*r, .05, 1)
    return .92 + .08*manchas, rug, -.5*r
```
Leva ~15 s (para acelerar, recorte a janela de cada risco). No ferro forjado, some
marcas de martelo (células grandes de `voronoi` na altura). A ferrugem e a pátina
entram por máscara de cavidade com metálico 0 no canal B do ORM.

**3.5 Poros de pele.** Uma gaussiana no ponto de cada célula de Voronoi, mais
microsulcos esticados. Isso vai quase todo para a normal e a rugosidade.
```python
def pele(n=1024, celulas=50, seed=6):          # 2500 poros por ladrilho
    d1, _ = voronoi(n, celulas, seed)
    poro = np.exp(-(d1 / (n/celulas*.18))**2)
    h = -.6*poro - .25*ruido(n, 6, seed + 1, 3, cy=48)
    cor = .95 + .05*ruido(n, 8, seed + 2, 4) - .04*poro
    rug = .45 + .12*poro + .16*(ruido(n, 3, seed + 3, 3) - .5)
    return cor, rug, h
```
Escala: 50 células em 4 cm dão um espaçamento de 0,8 mm (bochecha); no nariz e na
testa, os poros são maiores. A zona T é mais lisa e oleosa (0,35), e as bochechas e o
corpo, mais ásperos (0,5–0,6). Para os poros aparecerem, o rosto precisa de ≥ 30 px/cm:
veja a seção 4 (variante `pele__rosto`).

**3.6 Osso.** Lamelas esticadas ao longo do osso, poros alongados e rachaduras finas
(bordas de um Voronoi grande, mascaradas para não fechar uma rede).
```python
def osso(n=1024, seed=7):
    fib = ruido(n, 3, seed, 4, cy=64)
    poros = (ruido(n, 48, seed + 1, 1, cy=160) > .8).astype(np.float32)
    d1, d2 = voronoi(n, 6, seed + 2)
    racha = np.clip(1 - (d2 - d1)/1.5, 0, 1) * (ruido(n, 8, seed + 3, 2) > .6)
    h = .4*fib - .4*poros - .6*racha
    rug = .55 + .15*(1 - fib) + .2*racha + .15*(ruido(n, 4, seed + 4, 3) - .5)
    return .85 + .12*fib - .06*poros - .10*racha, rug, h
```
Osso velho: mais amarelo e sujo nas rachaduras, e polido (0,4) onde é segurado.

**Papel e corda.** Papel: fibras curtas (`ruido(n, 64, s, 2)`) e manchas de 3–5 cm,
com bordas mais escuras. Corda: `|sin(π·(X + k·Y))|` ao longo do comprimento (`k`
inteiro = nº de pernas), com fibras esticadas na mesma direção.

**Máscaras de desgaste sem Substance:**
- **altura** (sujeira de baixo para cima): `clip((z0 + 0.35 - z) / 0.35, 0, 1) ** 1.5`,
  calculada por vértice em `COLOR_0` ou assada (sobe 20–40 cm da barra e das botas);
- **curvatura** (bordas gastas): *Geometry → Pointiness* (Cycles) assado, ou `h − blur(h)`
  para o detalhe fino;
- **cavidade/AO**: bake de AO no UV da peça, no canal R do ORM;
- **contato**: esferas em volta da mão, do cotovelo e do joelho → menos rugosidade e
  polimento.

A sujeira tem um brilho próximo ao do material embaixo (nunca manchas pretas) e é
**mais áspera** (rugosidade +0,1 a +0,2).

## 4. glTF, FBX e os nós do Blender

**glTF 2.0** (o `.glb` é a referência; leia a especificação):
- cor = `baseColorTexture` (sRGB) × `baseColorFactor` (linear) × `COLOR_0`;
- `metallicRoughnessTexture`: **G = rugosidade, B = metálico**, linear; o R é ignorado e
  pode guardar a **AO** (`occlusionTexture` lê o R) → um mapa **ORM**;
- `normalTexture`: espaço tangente, linear, **verde = +Y (OpenGL)**, azul > 0,5. Godot
  e Unity usam +Y; para o Unreal (DirectX), inverta o G;
- emissivo: `emissiveTexture` (sRGB) × `emissiveFactor`, com
  `KHR_materials_emissive_strength` acima de 1 **[testado]**;
- **não existe SSS ratificado** (`KHR_materials_subsurface` é rascunho;
  `KHR_materials_diffuse_transmission` é candidato, para folhas e orelhas finas). O
  `Subsurface Weight` do Blender **não sai** **[testado]**;
- `Specular IOR Level` 0,35 vira `KHR_materials_specular` com `specularFactor` 0,7
  (F0 2,8%, pele), e `Sheen Weight` vira `KHR_materials_sheen` **[testado]**;
- suporte: o three.js lê sheen, specular, clearcoat, transmission e
  texture_transform. O **Godot** só lê emissive_strength, texture_transform e unlit, e
  aplica o `KHR_texture_transform` **da textura de cor ao material inteiro**
  (`uv1_scale`). Logo, o visual tem que funcionar **só com o núcleo**, e todas as
  imagens de um material usam **a mesma** escala de UV.

**Nós para o exportador glTF [testado]:**
```
Image(det, sRGB) ──A─┐
                     Mix(RGBA, MULTIPLY, Factor 1) ─► Base Color   (A → baseColorTexture)
Cor da paleta ───B───┘                                             (B → baseColorFactor)
Image(ORM, Non-Color) ─► Separate Color ─G─► Roughness ─B─► Metallic
                                        ─R─► grupo "glTF Material Output" › Occlusion
Image(normal, Non-Color) ─► Normal Map (Tangent Space) ─► Normal
UV Map ─► Mapping (Point) ─► todas as Image do material   (→ KHR_texture_transform)
```
- `ShaderNodeMix`: `inputs[6]` = A, `inputs[7]` = B, `outputs[2]` = resultado. A cor da
  paleta no nó é **linear**: converta o hex sRGB do `design.json`.
- Grupo da AO: `g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")`
  e `g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")`.
  Ele não renderiza, só exporta. Com o mesmo ORM nos três, o `.glb` guarda **uma**
  imagem.
- Use PNG para cor, ORM e normal (JPEG faz blocos), até 1024 px por mapa, com o
  `.glb` abaixo de 20 MB.

**FBX [testado]:** o exportador só acha imagens **ligadas direto** ao Principled (Base
Color, Roughness, Metallic, Emission, Alpha) e a normal pelo Normal Map. Ele ignora
Mix e Separate Color, e por isso a cor de detalhe e o ORM somem (só a normal vai).
Antes de exportar o FBX:
1. asse `srgb(cor_paleta_lin × detalhe_lin)` numa imagem e ligue-a direto em Base Color;
2. ligue a rugosidade em cinza (Non-Color) direto em Roughness;
3. exporte com `path_mode="COPY", embed_textures=True` e restaure os nós. O `.glb`,
   que o inspetor confere, mantém o Mix.

**Texel density, tileable × único:**
- Referências: **5,12 px/cm em 3ª pessoa** e 10,24 px/cm em 1ª (Maxon). Não é padrão
  oficial; personagens AAA usam vários mapas de 2K a 4K.
- Com 1024 px, um UV único para o corpo dá ~5 px/cm, o que basta só para a cor macro.
  Por isso, o **detalhe é tileable** (`uv_mundo`, mesma densidade entre peças, no
  máximo 2× de diferença entre vizinhas). A **história** vai em `COLOR_0` (nós
  `Mix(det × paleta)` → `Mix MULTIPLY` com *Color Attribute* → Base Color; o fator e o
  `COLOR_0` saem certos **[testado]**, e o Godot usa a cor de vértice como albedo) ou
  em **variantes de material** (`habito__barra`, mais sujo e áspero).
- **Pele:** o rosto vira a variante `pele__rosto`, com um `Mapping` que amplia a ilha
  da cabeça do UV do MakeHuman (igual para cor, ORM e normal). Assim, os 1024 px
  cobrem só a cabeça, e os poros visíveis (0,25–0,5 mm) passam a ter pixels. Confira
  os px/cm resultantes.

**Pele em tempo real.** Os jogos AAA usam SSS em espaço de tela (Jimenez), pele
pré-integrada pela curvatura (Penner), perfis de difusão (HDRP, Unreal) e mapas de
espessura. Nada disso viaja no `.glb`. Simule com zonas de cor (vermelho em bochechas,
nariz, orelhas e nós dos dedos; azul-esverdeado leve na barba e nas olheiras;
amarelado na testa), rugosidade variável, poros na normal e specular 0,35. No motor,
ligue o SSS nativo (Godot Forward+: *Subsurface Scattering* + *Back Lighting*; HDRP:
*Diffusion Profile*). Cabelo: cartões com `alphaMode MASK` (~0,5), raiz escura,
pontas claras e rugosidade 0,3–0,5.

**Emissivos** (olhos, runas, almas): base escura e lisa, `Emission Color` da paleta e
`Emission Strength` 2–10. Nada de desgaste por cima; no máximo um gradiente de
intensidade do centro para a borda.

## 5. Checklists

**Artista de materiais**
- [ ] A cor é paleta (fator) × detalhe com média ≥ 0,9. Não metais ficam entre 50 e
      240 sRGB; metais ≥ 140 com metálico 1; ferrugem, pátina, sujeira e couro = 0.
- [ ] A rugosidade varia (desvio ≥ 0,03 no ladrilho, mais o desgaste), segue a seção 2
      e independe da cor.
- [ ] A escala está em mm reais (≥ 4 px por fio, poro ou risco), é igual entre peças do
      mesmo tecido, e o veio e a trama seguem a peça.
- [ ] O teste 2×2 não mostra emenda nem estiramento de UV (mangas, saia).
- [ ] A normal é +Y, linear, com azul > 0,5 e força conferida no close.
- [ ] O desgaste tem causa (barra, botas, bordas, empunhadura). O emissivo está limpo.
- [ ] Os nós seguem a seção 4, com uma escala de UV por material, e o FBX recebe
      imagens ligadas direto.
- [ ] As texturas vão embutidas (≤ 1024 px, `.glb` < 20 MB) e o inspetor dá
      `"problemas": []`.
- [ ] Há closes do rosto, da mão com o prop e da barra, e o preview inteiro mantém a
      leitura.

**Revisor**
- [ ] De longe, as cores são as da paleta; de perto, pano, couro, madeira e metal se
      distinguem **sem a cor**.
- [ ] Não há trama gigante, moiré, emenda, mancha repetida nem detalhe esticado.
- [ ] Não há sombra pintada, preto puro em não metal nem metal escuro sem motivo.
- [ ] O desgaste conta o `roteiro.md` (idade, ofício, por onde anda).
- [ ] A pele não parece plástico nem tem dobras cinza. O emissivo está aceso.
- [ ] O FBX traz a cor (abra-o, não confie só no `.glb`).

## 6. Erros de amador e a correção

| Erro | Sintoma | Correção |
|---|---|---|
| Albedo escuro ou branco puro | Some no escuro ou estoura no sol | 50–240 sRGB (30 no preto medido); escureça pela rugosidade e pela AO |
| Sombra ou AO pintadas na cor | Dobras pretas que não mudam com a luz | A AO vai no R do ORM; na cor, só um tom leve |
| Rugosidade uniforme | Tudo vira plástico ou cera | Ruído largo, desgaste, sujeira e faixas por material |
| Metálico 0,5 "para sujar" | Metal cinza e morto | 1 no metal, 0 na sujeira, com uma máscara entre os dois |
| Metal com albedo escuro | Ferro preto e opaco | Albedo 140–200; o fosco vem da rugosidade 0,5–0,7 |
| Trama em escala errada | Pano de "tela de galinheiro" | Calcule pelos fios/cm e use `uv_mundo` em metros |
| Detalhe forte demais | A paleta muda; de longe vira ruído | Multiplicador 0,85–1,0; normal moderada; confira o preview |
| Repetição visível | A mesma mancha a cada 4 cm | Detalhe tileable + variação macro por `COLOR_0` ou variante |
| Normal DirectX | Relevo "afundado" | Gere em +Y (`normal_gl`) ou inverta o G |
| Mapas de dados em sRGB ou JPEG | Brilho errado, blocos | Non-Color e PNG |
| Desgaste aleatório | Arranhão no meio das costas | Curvatura, contato e altura |
| Mix e Separate no FBX | FBX cinza no Unity | Asse a cor e a rugosidade e ligue-as direto antes de exportar |
| Escalas de UV diferentes no material | No Godot, a normal sai do lugar | Um `Mapping` por material, igual em todas as imagens |
| Pele uniforme | Cara de boneco | Zonas de cor, poros, rugosidade variável, specular 0,35 |

## 7. Fontes

Lidas na íntegra (GitHub):
- glTF 2.0, especificação: https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/Specification.adoc ; extensões KHR: https://github.com/KhronosGroup/glTF/blob/main/extensions/README.md
- Blender, exportador glTF: https://github.com/KhronosGroup/glTF-Blender-IO/blob/main/docs/blender_docs/scene_gltf2.rst ; FBX: https://github.com/blender/blender/blob/main/scripts/addons_core/io_scene_fbx/export_fbx_bin.py e https://github.com/blender/blender/blob/main/scripts/modules/bpy_extras/node_shader_utils.py
- Godot, StandardMaterial3D: https://github.com/godotengine/godot-docs/blob/master/tutorials/3d/standard_material_3d.rst ; importador glTF: https://github.com/godotengine/godot/blob/master/modules/gltf/gltf_document.cpp
- three.js, GLTFLoader: https://github.com/mrdoob/three.js/blob/dev/examples/jsm/loaders/GLTFLoader.js

Pelos trechos da busca (a rede deste ambiente bloqueou abrir a página):
- Adobe, *The PBR Guide*: https://www.adobe.com/learn/substance-3d-designer/web/the-pbr-guide-part-2 ; *Metal material references*: https://experienceleague.adobe.com/en/docs/substance-3d/general-knowledge/asm/metal-material-references ; *Metal Edge Wear*: https://experienceleague.adobe.com/en/docs/substance-3d-painter/using/effects/generators/metal-edge-wear
- Epic, *Physically Based Materials*: https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine ; *Creating Human Skin*: https://dev.epicgames.com/documentation/en-us/unreal-engine/creating-human-skin-in-unreal-engine
- Unity, *Material Charts*: https://docs.unity3d.com/Manual/StandardShaderMaterialCharts.html ; *Making believable visuals*: https://docs.unity3d.com/Manual/BestPracticeMakingBelievableVisuals5.html ; *Dark Dielectric Materials*: https://docs-alpha.unity3d.com/cn/2018.1/uploads/ExpertGuides/Dark_Dielectric_Materials.pdf ; HDRP SSS: https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.2/manual/skin-and-diffusive-surfaces-subsurface-scattering.html
- Roblox, *Material reference*: https://create.roblox.com/docs/art/modeling/material-reference ; Maxon, *Texel Density*: https://help.maxon.net/c4d/en-us/Content/html/Texel_Density.html
- Pele: Jimenez et al., *Separable SSS*: https://graphics.unizar.es/papers/Separable-Subsurface-Scattering.pdf ; Penner, *Pre-Integrated Skin* (SIGGRAPH 2011): https://www.slideshare.net/slideshow/penner-preintegrated-skin-rendering-siggraph-2011-advances-in-realtime-rendering-course/13966747 ; *GPU Gems 3*, cap. 14: https://developer.nvidia.com/gpugems/GPUGems3/gpugems3_ch14.html ; Flament et al. 2015 (poros): https://pmc.ncbi.nlm.nih.gov/articles/PMC4337418
- Ready at Dawn, *The Order: 1886* (GDC): https://gdcvault.com/play/1020485/ ; tecidos na SIGGRAPH 2015: https://history.siggraph.org/learning/melton-and-mustaches-the-character-art-and-shot-lighting-pipelines-of-the-order-1886
- Tecidos arqueológicos: Wolverton (ADS) https://archaeologydataservice.ac.uk/catalogue/adsdata/arch-7172-1/dissemination/mkmono_11_0_103.pdf ; Durham https://etheses.durham.ac.uk/id/eprint/5599/1/5599_3015.PDF
- 80 Level (sujeira de baixo para cima por *position map*; curvatura e AO; pele): https://80.lv/articles/wasteland-car-subtle-butcher/ , https://80.lv/articles/how-to-texture-an-authentic-old-stove-with-substance-3d-painter/ , https://80.lv/articles/how-to-create-skin-with-micro-details-for-a-realistic-3d-samurai
- GameDev.net, *Troubleshooting Physically-Based Content*: https://www.gamedev.net/articles/visual-arts/troubleshooting-physically-based-content-r4459/

## Metal precisa de algo claro E escuro para refletir
Metal 1,0 com boa textura ainda parece chapa cinza fosca num ambiente uniforme. Antes de culpar a
textura, teste a mesma peça em duas luzes: um ambiente liso e um estúdio com painéis claros
separados por vãos escuros (`estudioDeLuz` em `estudio/painel/index.html`), inclusive com rebote
baixo, que é o que a face virada para o chão reflete. No jogo isso equivale a um céu/ambiente com
contraste ou uma sonda de reflexo (Godot: `ReflectionProbe`; Unity: `Reflection Probe`). Sem isso,
nenhum metal brilha no jogo.
