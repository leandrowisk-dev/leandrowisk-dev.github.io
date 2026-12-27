# Besta do Ossário: revisão

## Rodada 1 — 2026-12-27

**Veredito:** APROVADO

A versão leve parece-se com o desenho escolhido e mete medo na câmera do jogo. Nada impede a entrega.
Há um defeito de animação barato de corrigir (a corrente aos saltos no `walk-loop`), uma imagem desatualizada e textos com valores antigos.

### Inspeção do modelo
| | Triângulos | Altura × largura × fundo | Ossos | Influências | Atlas | `.glb` / `.fbx` com ações | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 24 449 (teto 25 000) | 3,64 × 3,29 × 3,67 | 41 | 3 | 2048 | 5 042 / 6 324 KB | nenhum |
| Leve | 7 711 (teto 7 730) | 3,62 × 3,30 × 3,68 | 41 | 3 | 1024 | 1 807 / 3 557 KB | nenhum |

O inspetor não confere este esqueleto. Li os dois `.glb` à parte, com um leitor próprio, e refiz as poses vértice a vértice:
- Uma malha, um material opaco de duas faces (`besta`), quatro mapas, emissão 3,0. Os pesos somam 1. Nenhum triângulo degenerado.
- Ossos: os 40 do `design.json`, com os mesmos pais, mais `olhos`.
- Ações, a 30 fps: `spawn` 1,50 s, `idle-loop` 4,00, `walk-loop` 1,20, `stomp-loop` 3,00, `death` 2,20, `hit` 0,40. A `root` não anda.
- Emendas: `spawn` 46 → `stomp-loop` 77 e `stomp-loop` 32 → `death` 1 com diferença zero. O último quadro dos três ciclos é igual ao primeiro.
- `.fbx`: as seis ações e as cinco imagens estão lá. Em 13 quadros comparados por versão a malha bate com a do `.glb` até 0,01 mm. A `death` só bate com *Connected* desligado no Blender, como `animacao.md` avisa.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Leve igual a `proposta_2.png` | ✅ | chifres, testa, crista em leque, dorso alto, punhos, argola e corrente no sítio |
| Medo e leitura a 42°, seis ângulos | ✅ | vista também em three.js: olhos, chifres, crista e punhos leem-se; de costas ficam o leque, os chifres e a mortalha |
| Aviso do golpe | ✅ | punho fechado, separado do corpo nos seis ângulos |
| Leitura a 64 px | ✅ | chifres, crista e punhos; os olhos ficam com 1 ou 2 pontos |
| Materiais | ✅ | osso, chifre, ferro, corda e pano distinguem-se; sem emenda visível |
| Regras do pedido | ✅ | sem sangue, sem crânio humano, verde-água só nos olhos e no que derramam |
| Apoios | ✅ | no `idle-loop` e no `stomp-loop` nenhum punho desliza enquanto carrega peso; no `walk-loop` seguem o chão a 1,6 m/s; nada entra na terra, fora `spawn` e `death` |
| `spawn` | ✅ | nasce com peso; ver observação 1 |
| `stomp-loop` | ✅ | aviso, queda e acerto claros; punhos no chão a 0,70 e 2,20 s |
| `death` | ✅ | nada paira no fim; parada do 55 em diante; monte de 3,35 × 3,25, com um chifre a 1,21 |
| Corrente nos ciclos | ⚠️ | aos saltos no `walk-loop`: correção 1 |
| Documentos | ⚠️ | valores antigos: correções 3 a 6 |
| Caminhos privados | ✅ | nenhum nos textos, no código, nas imagens, nos `.glb` nem nos `.fbx` |
| Licenças | ⚠️ | texturas e conceitos cobertos; faltam malha, esqueleto e ações: correção 7 |

### IMPEDE a entrega
Nada.

### Corrigir se for barato
1. **[Animador]** No `walk-loop` a corrente dá um salto a cada volta: do quadro 36 para o 37 passa de um lado para o outro e desloca-se 40 cm num quadro. A segunda metade também estala nos quadros 5 a 8 e 25 a 29 (até 43 cm por quadro). São uns 36 pontos em 720p.
   A causa é a simulação, que não chega a repetir-se: `cadeia()` corre 4 voltas e depois copia o primeiro quadro para o último.
   → Em `mexer.py`, só na corrente e só nos ciclos: 16 voltas em vez de 4, `ar` 20 em vez de 5,5, e alisar as direções com `gaussian_filter1d(sigma=1.5, mode="wrap")` antes de `_pesado`. Experimentei em memória: o giro na emenda do `walk-loop` cai de 74° para 2°, o pior quadro de 85° para 23°, e a corrente não toca no chão. Não medi a folga com o queixo.
   Depois: `animacao.py exportar`, `folgas walk-loop`, `folgas stomp-loop`, confirmar as duas emendas e refazer as folhas e os GIF do `walk-loop` e do `stomp-loop`.
   Aceite: nenhum giro acima de 25° por quadro no `walk-loop`. No golpe, a chicotada do acerto pode ficar.
2. **[Modelador]** `tamanho_jogo.png` mostra o golpe com a pose de prova antiga (`erguido_D`, mão aberta) e corta o punho a 45° e de lado. → Em `retratos.py`, função `jogo`, usar o quadro 10 do `stomp-loop`, baixar o enquadramento até o punho caber e refazer a imagem.
3. **[Designer]** `design.md`, trocar os valores já substituídos:
   | Secção | Está | Passa a |
   |---|---|---|
   | 1 | a andar, largura 2,9; entra 0,25 em cada parede | 3,32; entra 0,46 |
   | 2, peças | olhos no osso `cabeca`; mortalha em `lombo`, `pelvis`, `sec_mortalha_*` | olhos no osso `olhos`; mortalha também em `peito` |
   | 2, total | 24 260 e 7 618 | juntar o real: 24 449 e 7 711 |
   | 2, crista | lados E, D, E, D, E | D, E, D, E, D (mesmos graus) |
   | 3 | 40 ossos | 41, com `cabeca > olhos` na árvore |
   | 4, `stomp-loop` | punho no alto (-1,25; -1,05; 3,35), dedos entreabertos | x ±1,80, como em `animacao.md`; punho fechado |
   | 4, `stomp-loop` | aviso: peito +11°, bacia 1,24; 0,95 | +27°; 1,41; 0,83 |
   | 4, `stomp-loop` | na queda, x até -1,05 | x -1,34, por fora do chifre |
   | 4, `stomp-loop` | esquerdo é espelho do direito | mesmos tempos, gesto diferente |
   | 4, `death` | cabeça solta-se no 8; parado do 50; monte 0,95, em 3,2 × 2,8 | no 6; do 55; 0,93 e um chifre a 1,21, em 3,35 × 3,25 |
   | 4, `death` | nenhum osso encolhe; brilho do `spawn` sobe de 0,77 a 0,97 s | só `olhos` encolhe; de 0,63 a 0,77 s |
   | 6 | pontas, de frente, em x -0,43, -0,17, 0,23, 0,44, 0,55 | -0,55, -0,45, -0,23, 0,18, 0,44 |
4. **[Designer]** `design.json`, os mesmos valores: `crista[].lado`; `largura_a_andar` 3,32; `ossos_total` 41 e a entrada `olhos` (pai `cabeca`); peça `olhos` com `osso: "olhos"`; `punho_no_alto_m`; `bacia_y_z.alto` e `peito_graus.alto`; `spawn.emissao_sobe_s` [0.63, 0.77] e `eventos.pontas` 3; `death.parado_a_partir_de` 55 e `monte_m` [3.35, 3.25, 1.21].
5. **[Modelador]** `modelo.md`:
   - tamanho dos `.glb`: 1 807 e 5 042 KB, já com as ações;
   - punho no alto: dizer que ±1,90 é só a pose de prova e que a ação usa ±1,80;
   - `rig_teste.png`: a tabela "Poses provadas" fala das poses de prova, mas a imagem agora mostra quadros das ações;
   - apagar "Dúvidas para o Designer": o Diretor já respondeu às quatro em `pedido.md`.
6. **[Materiais e Animador]** Tamanhos e largura:
   - `materiais.md`: a tabela "antes / depois" é sem ações. Dizê-lo e juntar os finais: `.glb` 5 042 e 1 807 KB, `.fbx` 6 324 e 3 557 KB. (Materiais)
   - `animacao.md`: os 2,34 m para o lado são ao erguer (quadro 46). No aviso são 2,16. (Animador)
7. **[Materiais]** `licencas.md` só fala de texturas. → Juntar uma linha para a malha e o esqueleto (`forma.py`, `limpa.py`, `postura.py`, e `campo.py` do Lacaio, do estúdio) e outra para as seis ações (`animacao.py`, `mexer.py`, por código, sem captura de movimento). Ambas CC0, como em `lobo/licencas.md`.

### Anotar (não bloqueia, não pede trabalho)
1. `spawn`, quadros 37 a 41: a sacudidela da cabeça é rápida de mais para o tamanho do bicho; a ponta do chifre anda até 1,1 m num quadro. Se o `spawn` for reaberto, baixar o giro de ±13° para uns ±8° (`cab`, chaves 37,6 a 41,2).
2. No `.fbx` as ações chamam-se `esqueleto|walk-loop`, com prefixo. No Unity, contar com esse nome ou mudá-lo na importação. No `.glb` os nomes são limpos.
3. Em relação ao desenho: chifres um pouco mais escuros e regulares, menos rachas e menos verde no braço direito. A 14 m não se nota.
4. `silhueta.png` corta a ponta de um chifre a 140°. O teste vale na mesma.
5. Godot e Unity continuam por provar. Provado em three.js e no Blender.
6. **[Diretor]** Não há `ficha.md`, como a do lobo, nem `roteiro.md`, `referencias.md` e `prompts-imagem.md`: o papel vem do `pedido.md` e o alvo é a imagem escolhida. Em `personagens/fila.md` a linha do Gigante ainda diz que se espera a escolha do usuário.

Não reabri o que o Diretor já aceitou: facetas e peito vazado da leve, lados da crista, punho a ±1,80, cruzamentos curtos por baixo do corpo e no monte da `death`.
