# Guia: rig, tecido e animação (padrão AAA no nosso pipeline)

Para o **Animador**, o **Modelador** e o **Revisor**. Vale para o humano Mixamo de 52 ossos do
`estudio/humano.py`, exportado em `.glb`/`.fbx` para Godot 4, Unity, Mixamo e web. As receitas
foram testadas no `bpy` 5.3.1 do estúdio.

Respostas às perguntas do usuário:
- **Os tecidos são maleáveis?** Hoje, só em parte. A roupa dobra com o corpo (`vestir`/`pesos_saia`),
  mas não tem inércia: a barra não balança e a capa não esvoaça. Faltam **ossos secundários**
  (seção 2).
- **O livro na corrente vai balançar?** Hoje, não. `prender()` cola o livro a um osso, como um bloco
  rígido. Ele balança com a cadeia `sec_corrente_*` → `sec_livro`, animada nas ações e/ou simulada
  por mola na engine.
- **Quem anima?** O agente `animador` (`.claude/agents/animador.md`), seguindo este guia.

## 1. Princípios (e o porquê)

1. **Só ossos de deformação vão para a engine.** Restrições do Blender (Copy Rotation, Damped Track,
   IK) não são exportadas, porque glTF e FBX levam só a hierarquia e as curvas. Tudo o que uma
   restrição faz precisa ser **gravado em keyframes** (bake) ou refeito na engine.
2. **Nomes Mixamo intocáveis; extras com `sec_`.** O BoneMap `SkeletonProfileHumanoid` do Godot, o
   Avatar Humanoid do Unity e o Mixamo mapeiam pelo nome. Um extra parecido confunde o mapeamento.
3. **Híbrido: o principal à mão e a reação por física.** O God of War aplica simulação dinâmica por
   cima da animação à mão, e o Assassin's Creed usa física nos acessórios para suavizar transições.
   O bake é exato, mas não reage a misturas de animação. A mola reage a tudo, mas não tem direção
   de arte. Por isso os dois se somam.
4. **Pano complexo: proxy de baixa resolução e depois ossos** (como no Alan Wake). Simular a malha
   final é caro, e exportadores e Mixamo não levam simulação. Ossos, toda engine entende.
5. **Cadeias de 2 a 4 ossos, sem galho, uma por "fita" de pano.** O `SpringBoneSimulator3D` do Godot
   não aceita cadeia em Y, e cada osso custa CPU.
6. **No máximo 4 influências por vértice, normalizadas.** É o que o `inspecionar_glb.py`, o Godot,
   o Unity e o three.js tratam bem. O "Preserve Volume" (dual quaternion) não vai para o glTF.
7. **Confira os pesos na pose de jogo, não só na T-pose.** Em jogo, os braços passam quase todo o
   tempo abaixados, e o ombro quebra justamente a −60°.
8. **Ciclos in-place, golpes com deslocamento.** A engine move a cápsula no andar e no correr.
   Ataque, morte e esquiva levam o deslocamento no quadril (root motion). Assim a locomoção responde
   ao controle, e o pé não escorrega no golpe.
9. **Responsividade acima da antecipação.** Antecipação curta e golpe em 2 a 4 quadros. O peso fica
   na recuperação, que pode ser cancelada a partir de certo quadro (Cooper, *Game Anim*; as janelas
   de cancelamento do God of War).
10. **Os 12 princípios, adaptados a jogo.** Comprimir e esticar só na pele, nunca com escala de
    osso. Antecipação curta. Encenação com silhueta legível de 3/4. Blocagem pose a pose.
    Continuidade e sobreposição nos `sec_` e nos dedos atrasados. Aceleração e desaceleração com
    Bézier. Mãos e cabeça em arcos. Ação secundária na respiração e no livro. Holds de 2 a 4
    quadros. Exagero de 10–20% nos golpes. Desenho sólido: nada atravessa. Apelo: a personalidade
    do roteiro aparece no movimento.

## 2. Ossos secundários: hábito longo, capa curta, capuz e livro na corrente

Nome: `sec_<peça>_<posição><n>`, ou `sec_<peça>_<n>` sem posição. O n = 1 é a raiz. Posições: F
(frente), T (trás), E (esquerda, +X), D (direita) e combinações como FE (frente-esquerda). O
personagem olha para −Y.

| Peça | Ossos | Pai do 1º osso | Nº |
|---|---|---|---|
| Barra do hábito (8 colunas × 3) | `sec_barra_{F,FE,E,TE,T,TD,D,FD}1..3` | `mixamorig:Hips` | 24 |
| Capa curta (4 × 2) | `sec_capa_{TE,TD,E,D}1..2` | `mixamorig:Spine2` | 8 |
| Capuz | `sec_capuz_1` → `sec_capuz_2` | `mixamorig:Head` | 2 |
| Livro | `sec_corrente_1` → `sec_corrente_2` → `sec_livro` | `mixamorig:Hips` (cinto, lado E) | 3 |
| **Total** | | | **37 (89 ossos)** |

**Versão econômica** (NPC de fundo ou mobile): barra com F, T, E e D, capa com 2 colunas, capuz e
corrente com 1 osso cada. São 20 extras.

**Posição:**
- **Barra:** o osso 1 nasce no meio da coxa, sobre o pano. Os ossos 2 e 3 seguem o caimento até a
  barra.
- **Capa:** começa na linha do ombro.
- **Capuz:** `sec_capuz_1` nasce na nuca.
- **Corrente:** a cabeça de cada osso fica **no pino do elo** (o ponto de giro). A de `sec_livro`
  fica na argola do livro.

**Pesos** (até 4 influências):
- **Barra, da cintura ao meio da coxa:** o `pesos_saia(...)` atual (Hips, UpLeg e um pouco de Leg).
- **Barra, abaixo disso:**
  - na vertical, 2 ossos vizinhos da coluna, linear ao longo do osso, com uma rampa de 5 a 8 cm
    vinda de UpLeg;
  - na horizontal, as 2 colunas mais próximas pelo ângulo em volta do quadril (cosseno);
  - total: 2 × 2 = 4 influências. Depois, `vertex_group_smooth` e normalizar.
- **Capa:** a gola 100% em Spine2/Neck e o resto como a barra.
- **Capuz:** a borda do rosto 100% em Head, a nuca em Neck/Spine2 e o caimento em `sec_capuz_*`.
- **Corrente e livro:** **rígidos**, 100% por elo e o livro 100% em `sec_livro`. Peso suave faz o
  metal esticar como borracha.

**Saia longa sem atravessar as pernas:**
1. Esconda a pele coberta (`ocultar_pele`) e dê folga com `afastar` (1,5 a 3 cm no joelho).
2. Nas ações, as colunas **seguem a coxa com atraso**: antes do bake, Copy Rotation da coxa do mesmo
   lado com influência de 0,6–0,8 em FE/FD, 0,3 em E/D e 0,3–0,5 em T/TE/TD; F leva duas de 0,5,
   uma de cada coxa. Faça o bake e atrase as chaves de 2 a 3 quadros.
3. Na engine, ponha colisores de cápsula em UpLeg e Leg dos dois lados, e em Hips para a corrente.

**Em cada destino:**

| Destino | Como os `sec_*` se comportam e o que configurar |
|---|---|
| Godot 4.4+ | Entram no `Skeleton3D` (o importador troca `:` por `_` nos nomes Mixamo). Mola: um `SpringBoneSimulator3D` filho do esqueleto, com uma entrada por cadeia (root `sec_barra_F1`, end `sec_barra_F3`, *extend end bone* ligado). Rigidez alta na raiz e baixa na ponta (Curve), arrasto de 0,4 a 0,6 no pano; no livro, rigidez e arrasto baixos e mais gravidade. Colisores `SpringBoneCollisionCapsule3D` nas coxas e canelas. A mola volta para a pose animada, então bake e mola se somam. Não escale o esqueleto. No *Retarget*, **desligue** *Remove Tracks → Unmapped Bones*, senão as trilhas `sec_` somem. Torção: `CopyTransformModifier3D` (4.5+). `SoftBody3D` é caro e tem bugs: só numa capa de destaque. |
| Unity | No Humanoid, ficam fora do Avatar e só tocam as curvas gravadas se o clipe os incluir na *Mask* (Import → Animation → Mask → Transform); sem isso, ficam rígidos no pai. Mola: **Magica Cloth 2** *BoneCloth* em cada raiz `sec_*1`, com cápsulas nas pernas (exige Burst, Collections e Mathematics; 1 unidade = 1 m). Alternativa simples: **Dynamic Bone** (stiffness, elasticity, damping, inert). O `Cloth` nativo age sobre a malha e só colide com esfera e cápsula. Torção: *Twist Correction* do Animation Rigging. |
| Web (three.js) | Tocam as trilhas gravadas. Não há mola. |
| Mixamo | Só reconhece o esqueleto Mixamo: com extras, dá "Unable to map existing skeleton" ou os ignora, e as animações baixadas trazem **só os ossos Mixamo** (a barra vira tábua e o livro fica colado). Gere `<slug>_mixamo.fbx` só com os 52 ossos, com os pesos `sec_` devolvidos aos pais (barra → `pesos_saia`, capa → Spine2, livro → Hips), além do `.fbx`/`.glb` completo. No rig completo, as animações do Mixamo ganham o balanço pela mola da engine. Vem de relatos de fórum: confirme com um upload. |

**Torção e corretivos** (fase 2, se o `rig_teste.png` mostrar quebra):
- **Pulso:** o rig de 52 ossos não tem twist bones, e a torção da mão amassa o antebraço
  ("embrulho de bala"). Use `sec_LeftForeArmTwist`, filho de LeftForeArm a 50–60% do comprimento,
  com 50% do giro Y da mão (Copy Rotation só em Y). Ele pesa a metade distal do antebraço. O mesmo à
  direita.
- **Ombro:** primeiro os pesos. O topo do deltoide fica 40/60 entre Shoulder e Arm, e a axila entre
  Spine2 e Arm. Se achatar com o braço abaixado, use `sec_LeftArmTwist`, perto do ombro, com −50%
  do giro Y do braço.
- **Quadril:** a transição Hips/UpLeg é **larga** atrás (8 a 10 cm), no glúteo, e estreita na
  frente. Teste com a coxa a −90° e a +30°.
- **Joelho e cotovelo:** prefira osso auxiliar (que gira 50% da junta) a shape key corretiva. O
  osso funciona em qualquer engine, e a shape key precisa de driver em cada uma. A Santa Monica
  levou a pele do Ragnarök para juntas.
- **Sempre:** grave essas restrições nas ações. Animações do Mixamo não trazem o bake, então refaça
  a restrição na engine.

## 3. Animações básicas (30 fps; nos ciclos, o quadro N+1 = o quadro 1)

| Ação | Quadros | Duração | Loop | Deslocamento |
|---|---|---|---|---|
| `idle-loop` | 90–120 | 3–4 s | sim | nenhum |
| `walk-loop` | 30 (necromante: 36) | 1,0 s (1,2 s) | sim | in-place; anote os m/s |
| `run-loop` | 20 | 0,67 s | sim | in-place; anote os m/s |
| `turn_l` / `turn_r` (90°) | 24–30 | 0,8–1,0 s | não | giro no quadril |
| `attack_1` | 30–36 | 1,0–1,2 s | não | root motion opcional |
| `cast` | 45 | 1,5 s | não | nenhum |
| `hit` | 15 | 0,5 s | não | pequeno recuo |
| `death` | 60–75 | 2,0–2,5 s | não (segura o fim) | root motion |

Os nomes são em inglês curto. O Godot liga o loop sozinho quando o nome começa ou termina com
`loop`/`cycle`. Nas outras engines, marque o loop na importação.

**walk-loop (30 q):** uma passada esquerda e uma direita.

| Quadro | Pose | O que acontece |
|---|---|---|
| 1 | Contato D | Calcanhar D toca, pé E atrás na ponta, braços opostos às pernas no máximo |
| 4 | Recuo (down) | Joelho D dobra e recebe o peso; quadril **no ponto mais baixo** (−2 a −4 cm) |
| 8 | Passagem | Perna E passa dobrada ao lado da D; pé E a 3–5 cm do chão |
| 12 | Alto (up) | Perna D estica e empurra; quadril **no ponto mais alto** (+1 a +2 cm) |
| 16, 19, 23, 27 | Espelho | Igual a 1, 4, 8 e 12, com os lados trocados |
| 31 | = 1 | Fecha o ciclo |

Detalhes da caminhada:
- **Corpo:** o quadril gira ±4–6° para a perna da frente e cai ±3–5° do lado da perna livre; os
  ombros giram ao contrário (±3–5°); a cabeça compensa, para o olhar ficar nivelado; os braços
  atrasam de 1 a 2 q do ombro para a mão.
- **Pé de apoio:** recua a **velocidade constante**. É isso que define um in-place correto.
- **Barra:** segue a coxa com 2 a 4 q de atraso.
- **Livro:** um pêndulo de 0,3 m tem período T = 2π√(L/g) ≈ 1,1 s, quase o do balanço lateral do
  quadril (1 por ciclo). Faça o balanço lateral com ~¼ de ciclo (7–8 q) de atraso e um "tique"
  para frente e para trás a cada passo.
- **Necromante curvado:** passo curto, quadril que sobe pouco e cai mais de lado, braços quase
  parados.

**Poses-chave das outras ações:**

| Ação | Quadros e poses |
|---|---|
| `run-loop` | 1 contato D; 3 recuo (o mais baixo); 6 impulso; 8 voo, com os dois pés no ar; 11–18 espelho; 21 = 1. Tronco inclinado 8–15° e cotovelos a ~90°. Barra e capa mais para trás. |
| `idle-loop` | Respiração: Spine1/Spine2 +1–2° e ombros +0,5 cm no meio do ciclo. Peso lateral muito leve. Cabeça atrasada 6–10 q do peito. Dedos relaxados. Nunca parada total. |
| `turn` | Em cascata: olhar e cabeça 1–6, peito 4–10, quadril 8–16, dois passos curtos 10–20, acomodação 20–30. |
| `attack_1` | 1–3 guarda; 4–12 antecipação (segura 2 q no extremo); 13–15 golpe em **2–3 q**; 15 impacto (evento `hit`); 15–19 overshoot e hold; 20–36 volta à guarda, cancelável a partir de ~24. |
| `cast` | 1–10 junta as mãos; 10–20 ergue e carrega (tremor leve); 22 liberação (evento `cast`); 22–26 follow-through, com capa e barra reagindo; 26–45 recuperação. |
| `hit` | Sem antecipação. 3 deslocamento máximo, para longe do golpe; 3–8 assentamento com overshoot; 15 de volta ao idle. |
| `death` | 1–6 reação; 6–20 joelhos cedem; 20–35 queda; 35–40 impacto com quique pequeno; 40–60 acomodação. Termina com o quadril no chão e a pose parada. |

O glTF não guarda eventos. Anote em `animacao.md` os quadros de `hit`, `cast` e do contato dos pés,
para virarem method track no Godot ou AnimationEvent no Unity.

## 4. Receitas bpy (testadas no bpy 5.3.1)

**Eixos.** Depois de `_normalizar_rolls`, as poses em graus seguem a convenção do `posar()`: X+
inclina a coluna para a frente, X− levanta a coxa, X+ dobra o joelho e Z− abaixa o braço esquerdo.
A `location` de um pose bone fica **no espaço do osso**. No Hips, Y local = cima e Z local =
frente (−Y do mundo).

```python
import bpy, math
from bpy_extras import anim_utils
P = "mixamorig:"

def nova_acao(arm, nome):
    arm.animation_data_create()
    act = bpy.data.actions.new(nome)
    act.use_fake_user = True                     # não some ao trocar de ação
    arm.animation_data.action = act              # cria o "slot" automaticamente
    return act

def chave_pose(arm, quadro, pose, loc_hips=None):
    """pose = {osso: (rx, ry, rz) em graus}, mesma convenção de humano.posar."""
    for nome, (rx, ry, rz) in pose.items():
        pb = arm.pose.bones[nome]
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = tuple(math.radians(a) for a in (rx, ry, rz))
        pb.keyframe_insert("rotation_euler", frame=quadro, group=nome)
    if loc_hips is not None:                     # (lado, cima, frente) em metros
        h = arm.pose.bones[P + "Hips"]
        h.location = loc_hips
        h.keyframe_insert("location", frame=quadro, group=h.name)

def curvas(arm, act):
    """No Blender 5.x não existe act.fcurves: use o channelbag do slot."""
    cb = anim_utils.action_get_channelbag_for_slot(act, arm.animation_data.action_slot)
    return cb.fcurves

def acabamento(arm, act, quadros, ciclo=True):
    for fc in curvas(arm, act):
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"
            k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
        if ciclo:
            fc.modifiers.new("CYCLES")           # só suaviza a emenda dentro do Blender
        fc.update()
    act.frame_range = (1, quadros + 1)           # ciclo: chave em N+1 igual à do quadro 1
    act.use_frame_range = True
    act.use_cyclic = ciclo
```

**Ciclo sem emenda.** O exportador amostra quadro a quadro e ignora o modificador Cycles. O que fecha
o ciclo é **gravar no quadro N+1 a pose do quadro 1**. A ação vai de 1 a N+1 e dura N/30 s no glTF.

**Movimento crível por script.** O que é cíclico e suave (respiração, balanço, secundários) vira
função da **fase**, com um **atraso** por osso:

```python
def onda(fase, atraso=0.0, amp=1.0, harm=1):
    return amp * math.sin(2 * math.pi * harm * (fase - atraso))

N = 30
for q in range(1, N + 2):                         # inclui N+1 = quadro 1
    f = ((q - 1) % N) / N
    pose = {P + "Spine":  (2, onda(f, 0.00, 4), 0),   # tronco gira com o passo
            P + "Spine2": (0, onda(f, 0.05, -5), 0),  # ombros contra o quadril, atrasados
            P + "Head":   (0, onda(f, 0.10, 3), 0),   # cabeça compensa, mais atrasada
            "sec_corrente_1": (onda(f, 0.25, 6, 2), 0, onda(f, 0.25, 12))}  # pêndulo
    chave_pose(arm, q, pose, loc_hips=(0, -0.02 + 0.015 * math.cos(4 * math.pi * f), 0))
```

Pernas, contatos e golpes são **pose a pose**: bloque as poses da seção 3 com `chave_pose`, aplique
Bézier, faça os holds duplicando a chave 2 a 3 q depois e atrase de 1 a 3 q as chaves dos filhos.

**Pé no chão.** Meça o pé de apoio de quadro em quadro. O z deve ficar constante e o Δy por quadro
também. O Δy × 30 é a velocidade de jogo em m/s, que vai para o `animacao.md`.

```python
for q in range(1, 17):                            # contato até a passagem do pé D
    bpy.context.scene.frame_set(q)
    p = arm.matrix_world @ arm.pose.bones[P + "RightFoot"].head
    print(q, round(p.y, 3), round(p.z, 3))
```

**Cloth gravado em ossos.** Monte um proxy: uma faixa de 2 × 13 vértices com o grupo `pin` (linha
de cima, peso 1) e o grupo do osso-pai, com o modificador ARMATURE **antes** do CLOTH.

```python
cl = proxy.modifiers.new("pano", "CLOTH")
cl.settings.vertex_group_mass = "pin"
cl.settings.quality, cl.settings.mass = 8, 0.3
cl.point_cache.frame_start, cl.point_cache.frame_end = 1, fim
for i, n in enumerate(cadeia):                     # um grupo na ponta de cada osso
    g = proxy.vertex_groups.new(name="alvo_" + n)
    g.add(indices_da_linha[i], 1.0, "REPLACE")
    c = arm.pose.bones[n].constraints.new("DAMPED_TRACK")
    c.target, c.subtarget = proxy, "alvo_" + n
for q in range(1, fim + 1):                        # a simulação exige quadros EM ORDEM
    bpy.context.scene.frame_set(q)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="POSE")
for pb in arm.pose.bones:
    pb.select = pb.name in cadeia                  # no 5.x a seleção fica no pose bone
bpy.ops.nla.bake(frame_start=1, frame_end=fim, only_selected=True, visual_keying=True,
                 clear_constraints=True, use_current_action=True, bake_types={"POSE"})
```

Para ciclos: simule 3 ciclos e grave só o último, porque o pano precisa assentar. Depois copie o
quadro 1 para o N+1, misture os 4 a 6 quadros finais em direção a ele e apague o proxy.

**Várias ações → NLA → export:**

```python
arm.animation_data.action = None                   # nada ativo: o descanso fica em T-pose
for act in acoes:
    t = arm.animation_data.nla_tracks.new()
    t.name = act.name
    t.strips.new(act.name, int(act.frame_range[0]), act)
    t.mute = True
bpy.ops.export_scene.gltf(filepath=str(glb), export_format="GLB", export_skins=True,
    export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True,
    export_frame_step=1, export_anim_slide_to_zero=True, export_reset_pose_bones=True,
    export_influence_nb=4, export_yup=True)
bpy.ops.export_scene.fbx(filepath=str(fbx), object_types={"ARMATURE", "MESH"},
    add_leaf_bones=False, use_armature_deform_only=True, bake_anim=True,
    bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False,
    bake_anim_force_startend_keying=True, bake_anim_simplify_factor=0.0,
    apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y")
```

- `humano.gerar_saidas_rig` exporta hoje com `export_animations=False` e `bake_anim=False`. Para ter
  as animações, reexporte com os parâmetros acima.
- Defina `scene.render.fps = 30` antes de tudo.
- **glTF:** cada ação vira uma animação em segundos, com todos os ossos amostrados. No teste, 60 q
  deram 2,0 s e 30 q deram 1,0 s.
- **FBX:** cada ação vira um take `<armadura>|<ação>` (ex.: `venancio-cardo|walk-loop`).
- Os `sec_*` precisam ter pesos (ser de deformação), senão o `use_armature_deform_only` os remove.

Para conferir o `.glb`:

```python
import json, struct
d = open(glb, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; g = json.loads(d[20:20 + n])
for a in g["animations"]:
    t = max(g["accessors"][s["input"]]["max"][0] for s in a["samplers"])
    print(a["name"], len(a["channels"]), "canais", round(t, 3), "s")
```

## 5. Checklists

**Animador:**
- [ ] Os 52 ossos Mixamo estão intactos (nomes, hierarquia e T-pose). Os extras são só `sec_*`.
- [ ] Cadeias de 2 a 4 ossos, sem galho e com o pai certo. Corrente e livro com pesos rígidos.
- [ ] Até 4 influências, normalizadas, e `inspecionar_glb.py` com `"problemas": []`.
- [ ] Pesos testados com o braço a −60°, a coxa a −90°, o joelho a 90° e o pulso girado a 90°.
- [ ] 30 fps. Os ciclos têm N+1 = 1 e nome `*-loop`.
- [ ] O pé não escorrega e recua a velocidade constante. Os m/s estão anotados.
- [ ] Há peso: o quadril desce e sobe, os ombros giram contra o quadril e a cabeça fica estável.
- [ ] Há overlap: filhos de 1 a 3 q atrasados, `sec_*` de 2 a 4 q e livro com fase de pêndulo.
- [ ] O golpe sai em 2 a 4 q, com hold no impacto. Eventos e quadro de cancelamento anotados.
- [ ] Nada atravessa: saia × pernas, mão × cajado, livro × coxa, capuz × cabeça.
- [ ] Sem chaves de escala no corpo. Pano gravado na animação (`sec_*` de saia, túnica, avental) pode ter giro, posição e
      escala, e então **as três trilhas existem em todas as ações** (escala 1 onde não muda), senão o pano fica deformado ao trocar
      de ação. No Godot, desligar *Remove Immutable Tracks* na importação. Sem restrição nem proxy no arquivo final.
- [ ] `.glb` e `.fbx` têm todas as ações, com as durações conferidas pelo script.
- [ ] O `<slug>_mixamo.fbx` tem só os 52 ossos.
- [ ] O GIF de cada ação foi revisto quadro a quadro.

**Revisor:**
- [ ] As ações do `animacao.md` batem com o `.glb` (nome, duração e loop).
- [ ] O ciclo não salta: o primeiro e o último quadro do GIF são iguais.
- [ ] Nenhum pé desliza no contato nem afunda no chão.
- [ ] Ataque e magia têm silhueta legível de 3/4, e o golpe não é lento.
- [ ] A personalidade do `roteiro.md` aparece no ritmo e na postura.
- [ ] Barra, capa e livro balançam com atraso, sem tremer e sem atravessar.
- [ ] O `rig_teste.png` não mostra ombro achatado, pulso amassado nem quadril rasgado.
- [ ] O `animacao.md` explica a mola no Godot e no Unity e o que o Mixamo perde.
- [ ] A importação no Godot (`SkeletonProfileHumanoid`) e no Unity (Humanoid) continua
      funcionando.

## 6. Erros de amador e a correção

| Erro | Correção |
|---|---|
| Tudo linear, um "robô" | Bézier AUTO_CLAMPED e holds de 2 a 4 q nas poses fortes |
| Todos os ossos se mexem juntos | Overlap: filhos atrasados de 1 a 3 q e `sec_` de 2 a 4 q |
| Pé escorrega no contato | No in-place, velocidade do pé constante (script). Nos golpes, root motion |
| Ciclo "pula" na emenda | N+1 = 1, ação de 1 a N+1 e tangentes iguais nas pontas |
| Caminhada sem peso | Down e up no quadril, queda lateral e ombros em contraposição |
| Antecipação longa no ataque do jogador | Antecipação curta, golpe em 2–3 q e peso na recuperação cancelável |
| Idle congelado | Respiração, micro-transferência de peso e cabeça atrasada |
| Elo da corrente estica | Pesos rígidos, 100% por elo, com o giro no pino |
| Barra colada na coxa ou canela atravessando | Copy Rotation parcial e atrasada, cápsulas, pele escondida e folga |
| Exportar restrições sem bake | `nla.bake(visual_keying=True, clear_constraints=True)` ou restrição na engine |
| Escalar ossos para "esticar" | Nunca: a mola do Godot quebra e o Humanoid ignora a escala |
| Renomear ou reparentar ossos Mixamo | Quebra Godot, Unity e Mixamo. Extras só como filhos `sec_` |
| Achar que o Mixamo leva a capa | Ele descarta os extras: use a mola da engine e um FBX limpo |
| Corretivo só com shape key | Use um osso auxiliar, que funciona em toda engine |
| Pesos vistos só na T-pose | Teste com os braços abaixados, agachado e chutando |
| Hips afunda ou voa | A `location` é no espaço do osso: no Hips, Y local = cima |
| Cloth na malha final | Use um proxy de baixa resolução gravado em ossos, ou a mola na engine |

## 7. Fontes

Os sites docs.blender.org, docs.godotengine.org, docs.unity3d.com, magicasoft.jp e gamedeveloper.com
estão bloqueados na rede desta sessão. O que está acima vem dos resumos de busca dessas páginas e de
testes no `bpy` 5.3.1: export de várias ações em glb e fbx, cloth gravado em ossos e API de slots.

- **Godot:** [SpringBoneSimulator3D](https://docs.godotengine.org/en/4.4/classes/class_springbonesimulator3d.html) · [SpringBoneCollision3D](https://docs.godotengine.org/en/latest/classes/class_springbonecollision3d.html) · [Retarget e Remove Tracks](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/retargeting_3d_skeletons.html) · [Retarget no 4.0](https://godotengine.org/article/animation-retargeting-in-godot-4-0/) · [Sufixo loop](https://docs.godotengine.org/en/stable/tutorials/assets_pipeline/importing_3d_scenes/node_type_customization.html) · [CopyTransformModifier3D](https://docs.godotengine.org/en/4.5/classes/class_copytransformmodifier3d.html) · [SkeletonModifier3D e IK no 4.6](https://godotengine.org/article/inverse-kinematics-returns-to-godot-4-6/) · [SoftBody3D](https://docs.godotengine.org/en/4.5/tutorials/physics/soft_body.html)
- **Unity:** [Cloth](https://docs.unity3d.com/Manual/class-Cloth.html) · [Avatar e Humanoid](https://docs.unity3d.com/6000.4/Documentation/Manual/AvatarCreationandSetup.html) · [Ossos extras no Mecanim](https://discussions.unity.com/t/mecanim-and-additional-bones/500555) · [Twist Correction](https://docs.unity3d.com/Packages/com.unity.animation.rigging@1.2/manual/constraints/TwistCorrection.html) · [Mecanim Humanoids](https://blog.unity.com/technology/mecanim-humanoids) · [Magica Cloth 2](https://assetstore.unity.com/packages/tools/physics/magica-cloth-2-242307) · [Manual do Magica Cloth 2](https://magicasoft.jp/en/magica-cloth-2-2/) · [Dynamic Bone](https://scrapbox.io/ponicanote/Unity:DynamicBone)
- **Mixamo:** [Rig já existente](https://community.adobe.com/t5/mixamo-discussions/problem-with-uploading-already-rigged-characters/td-p/12915518) · ["Unable to map"](https://community.adobe.com/t5/mixamo-discussions/sorry-unable-to-map-your-existing-skeleton/td-p/13618173)
- **Blender:** [Exportador glTF](https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html) · [NLA no glTF](https://developer.blender.org/rBA6e430d2317889fcc9a256b3908ec05a95a03ac5c) · [FBX com todas as ações](https://issuetracker.unity3d.com/issues/using-multiple-animation-clips-in-blender-not-all-animation-clips-are-imported-using-a-blend-file) · [Modificador Cycles](https://docs.blender.org/api/5.1/bpy.types.FModifierCycles.html) · [Bake de simulação para o Godot](https://forum.godotengine.org/t/my-method-to-bake-simulations-from-blender-to-godot/128489)
- **Estúdios:** [Naughty Dog, GDC 2016](https://gdcvault.com/play/1023251/Technical-Art-Culture-of-Uncharted) · [Technical Art of Uncharted 4](https://advances.realtimerendering.com/other/2016/naughty_dog) · [Santa Monica, GDC 2023, deformação por juntas](https://gdcvault.com/play/1029203/Joint-Based-Skin-Deformation-in) · [God of War III](https://primagames.com/news/the-making-of-god-of-war-iii-1024881) · [Cloth do Alan Wake](https://www.gamedeveloper.com/programming/the-secrets-of-cloth-simulation-in-i-alan-wake-i-) · [GDC13 Animation Bootcamp](https://wolfire-blog.appspot.com/2013/04/GDC13-Summary-Animation-Bootcamp-Part-4-6) · [Simulador de cadeias da Blizzard](https://history.siggraph.org/learning/an-animator-friendly-chain-simulator-for-in-game-animations-at-blizzard-entertainment-by-sin-melapudi-and-havaldar) · [Jiggle bones no CRYENGINE](https://www.cryengine.com/docs/static/engines/cryengine-5/categories/23756816/pages/44959301)
- **Animação:** [Os 12 princípios em jogos](https://www.gamedeveloper.com/production/the-12-principles-of-animation-in-video-games) · [*Game Anim*, de Jonathan Cooper](https://www.routledge.com/Game-Anim-Video-Game-Animation-Explained/Cooper/p/book/9780367707651) · [Janelas de cancelamento](https://www.gamedeveloper.com/game-platforms/combat-canceled-i-god-of-war-i-action-game-design) · [Root motion × in-place](https://mocaponline.com/blogs/mocap-news/root-motion-vs-in-place-animation) · [Walk cycle](https://en.wikipedia.org/wiki/Walk_cycle) · [Corretivos](https://www.oreilly.com/library/view/a-complete-guide/9781000934786/xhtml/C_030_c27.xhtml) · [Twist Corrective do Unreal](https://dev.epicgames.com/documentation/unreal-engine/animation-blueprint-twist-corrective-in-unreal-engine) · [Pernas atravessando a saia](https://blenderartists.org/t/how-do-i-avoid-having-my-characters-legs-passing-through-his-cloths-when-he-walks/1442833/1)
