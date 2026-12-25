# Dórdia Salgueiro, "a Ladainha": revisão

## Rodada 1 — 2026-12-25

**Veredito:** CORREÇÕES NECESSÁRIAS

Falta uma coisa só: na `death`, os dois joelhos furam a saia, e ficam assim no corpo caído, à vista da câmera do jogo. Acontece na cheia e na leve.
Corpo, véu, objetos, pintura e as outras oito ações estão aprovados. O véu refeito na queda também: cai, pousa e tem peso.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 993 | 1,599 m | 63 | 4 | 2048 | 4 099 KB | nenhum |
| Leve | 4 982 | 1,602 m | 63 | 4 | 512 | 1 046 KB | nenhum |

Uma malha e um material de duas faces. `.glb` e `.fbx` iguais nas nove ações, nas duas versões, até 0,01 mm (sete ou mais quadros de cada).

### Escala usada
A 64 px (17 mm por ponto) e na escala do jogo: li a câmera na cópia local do ramo do Estúdio de Jogos (`regras.json` e `camera_jogo.gd`), e ela está a 14 m, com abertura de 32°. Dá 7,4 mm por ponto num ecrã de 1080 linhas.
Lá a inclinação é **42°, e não 52°**. Revi a 52°, como pedido, e repeti a 42° o golpe, o alerta e o corpo caído: as conclusões são as mesmas.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | rezadeira de mãos abertas; nem freira nem fantasma. Sem sangue, sem verde-água; a chama é amarela |
| Âncoras no corpo | ✅ | véu até ao joelho com a fenda escura, vela no prato, nove tabuinhas de um lado só, matraca atada |
| Silhueta e cor a 64 px | ✅ | ao lado da Senhorinha, Guiomar, Maria, Sancha, Catarina e Constança, em cor e em cinza: é a única clara até ao joelho e sem arma |
| Costas e perfil | ✅ | pregas largas que caem a prumo; de costas é um sino de linho com a barra listada |
| Pintura | ✅ | linho, lã, barro, cera, madeira e couro distinguem-se; nada de plástico. As listras lêem-se na leve |
| Licenças e caminhos | ✅ | só CC0 e código do estúdio; nenhum caminho de máquina nos textos, `.glb` ou `.fbx` |
| `attack`, combate e peso | ✅ | empurrão de corpo inteiro: a bacia avança 21 cm, o pé 28, o peito roda 64°. Não parece trabalho nem golpe só de braço |
| `attack`, aviso | ✅ | armado do 5 ao 13, com os dois pés no chão e a palma erguida; aguenta parado. De cima, a asa direita do véu abre |
| `attack`, acerto | ✅ | no 16 (0,50 s): palma a 0,82 m à frente e 1,33 m de altura; 0,85 m no 17 |
| `alert` | ✅ | o queixo sobe e o rosto aparece no 3 e 4 (0,10 s), com a vela ainda em baixo; só depois ela sobe, até ao 12 (0,37 s) |
| `call-loop` e `call_end` | ✅ | asas abertas, a pose que mais muda de cima; 1,50 + 0,97 = 2,47 s; as duas emendam a 1 mm |
| `hit` | ✅ | fecha-se sobre a vela no 4; lê-se bem de cima |
| Ciclos | ✅ | emendas de 0,00 mm; pés à velocidade da tabela (0,80 e 2,00 m/s) |
| Saltos de um quadro | ✅ | fora do golpe, o pior é o pé na `run-loop`, 87 mm; na `death`: pés 50, joelhos 59, bacia 69 |
| `death`, véu e peso | ✅ | recua, senta-se, o pano enfuna do 19 ao 22 e assenta no 24. De lado, já não fica armado. A vela pousada no chão é o melhor momento |
| `death`, pose final | ✅ | cabeça, mãos, pés e véu pousados; `ver_queda.py`: nem cabeça nem braço no ar. Ver a observação 2, sobre o prato |
| **`death`, saia** | ❌ | os joelhos furam a saia (correção 1) |

**O que olhei.** Leve a 52°: `death` de frente (quadro sim, quadro não) e de costas (17 a 48, todos); `attack` e `alert`, 1 a 24, todos; `hit` e `run-loop` inteiros; `walk-loop`, `call-loop` e `call_end` salteados. Leve de lado: `attack` e `death`.
Cheia: `attack` 3 a 20 e `alert` 1 a 12 de perto; `death` 40 a 47 e a pose final de vários lados. Saltos, pés, emendas e chão medidos em todos os quadros das duas versões. Furos no pano procurados por raios, de seis lados a 52°:
todos os quadros de `attack`, `alert`, `hit`, `run-loop` e `death`, e um em cada 2 a 20 nas outras.

### Correções obrigatórias
1. **[Animador] Na `death`, do 45 ao 74, os joelhos furam a saia e ficam à vista.** São duas manchas escuras a meio da saia, uma em cada coxa. Na leve, no quadro 74, a da direita mede **24 × 56 mm** e a da esquerda **32 × 24 mm**; o joelho
   sai uns 11 mm acima do pano. Na cheia são mais estreitas: a maior tem 40 × 32 mm. No 45 são maiores, nas duas. Como a pose final fica segura, o defeito dura enquanto o corpo estiver no chão. Na escala do jogo são 3 a 8 pontos, e lêem-se como buracos no pano, de qualquer lado;
   a 64 px passam por dobras. O próprio design pede 0 de perna fora em repouso. O `animacao.md` dá 22 e 16 mm de "perna pela saia" na `death`, mas não diz que ficam até ao fim.
   Do 23 ao 39 também saem, com ela sentada, mas o véu e os braços tapam boa parte.
   → Do 45 em diante, subir o pano uns 15 mm sobre os joelhos (`sec_saia_FE` e `sec_saia_FD`), ou baixar os joelhos o mesmo.
   Conferir, nas duas versões: do 45 ao 74, nenhum ponto da perna acima do pano, visto a 42° e a 52° de oito lados; do 23 ao 44, o menos possível; a barra não sobe do que está hoje; pés e saia continuam pousados; os quatro arquivos, os GIFs da `death` e o `rig_teste.png` refeitos.

### Observações menores (não bloqueiam)
**Aproveitar na mesma passagem, porque a `death` vai ser reaberta:**
1. **[Animador] `death`, 41 a 43: o cotovelo direito atravessa o véu, de costas.** No 42 a mancha tem 90 × 140 mm na leve e 120 × 140 na cheia (71 e 95 cm²), escura sobre o pano mais claro. Dura 0,1 s, por isso não bloqueia sozinha, mas na escala do jogo vê-se.
   É a mesma que, no 43, aparece de frente junto ao ombro; restos até ao 46. O `animacao.md` fala de "um furo de poucos centímetros" no 41 e 42: corrigir o texto, ou afastar o pano do braço.
2. **[Animador] `death`, 37 a 74: o prato fica a 13 mm do chão.** O osso `sec_prato` está a 1 mm, mas a origem dele é a palma, e o fundo do prato fica 12 acima (está no `props.md`). Baixar o osso 12 mm. De cima não se nota; rente ao chão, sim.
3. **[Animador] `death`, entre o 42 e o 43:** num jogo a 60 quadros, o véu entra 39 a 42 mm no chão a meio dos dois quadros. O texto diz 7 mm no máximo: vale só para os quadros inteiros.

**Para o fim:**
4. **[Animador] `death`, dos lados da saia, do 21 até ao fim:** o forro aparece em faixas escuras de corte direito, junto à barra. Já declarado para o fim da ação; começa logo que ela se senta.
5. **[Animador] `alert`, 12 a 24, só na cheia:** a manga direita sai pelo véu num ponto de 3 a 6 cm². O texto diz que não se vê; de frente e de perto, vê-se.
6. **[Animador] `attack`, 17 a 20:** o colar balança quase até à altura do prato. Um terço a menos dava-lhe mais peso.
7. **[Modelador] `modelo.md`:** o título chama-lhe "a que ficou no Vale"; ela é "a Ladainha". A linha 39 diz que cores e relevo são provisórios; já são os finais. A leve já não tem 440 kB, mas 1 046.
8. **[Designer] `design.md`, linhas 208, 210 e 214:** sentada no 26, rins no 42 e parada do 66. Entregue, e já certo no `design.json`: 25, 45 e 63.
9. **[Diretor] Câmera:** o pedido fala em 52° e o jogo usa 42°. Confirmar com o Estúdio de Jogos qual vale para as próximas revisões.

Já conhecido e aceite, não devolvido: canela na barra de trás da saia na `run-loop`, vincos do véu junto ao pescoço, tabuinhas na barra da saia na `death` (34 a 36), e `vistas.png` e `tamanho_jogo.png` com a pintura provisória.

### O que não verifiquei
Os arquivos dentro de Godot, Unity ou three.js; as misturas entre ações; a física de mola; o `_mixamo.fbx`; a folga da chama ao linho e a rotação dos braços (só o que diz o `animacao.md`). `idle-loop` só por medida e na primeira pose.
Os links das licenças não foram abertos.

### Para fechar a rodada 2
Correção 1 na cheia e na leve (`.glb` e `.fbx`), `death.gif`, `death_alto.gif`, `rig_teste.png` e as frases do `animacao.md`.

## Rodada 2 — 2026-12-25

**Veredito:** APROVADO

Os joelhos já não furam a saia, em nenhum quadro do 21 ao 74, na cheia e na leve. A queda ficou mais limpa também no véu e no prato.

### Inspeção do modelo
Sem problemas nas duas versões: 17 993 / 4 982 triângulos, 63 ossos, 4 influências; `.glb` 4 099 / 1 046 KB. Comparei com os arquivos da rodada 1, vértice a vértice, em todos os quadros: as outras oito ações são idênticas (0,000 mm).
`.glb` e `.fbx` iguais nas nove, até 0,01 mm (oito ou mais quadros de cada).

### O que mudou na `death`
| | Antes, cheia / leve | Agora, cheia / leve |
|---|---:|---:|
| Perna à vista pelo pano, 21 a 74 (oito lados; 42° e 52°) | duas manchas, até 40 × 32 / 24 × 56 mm no fim | nada |
| Manga pelo véu, de costas, 41 | 31 / 14 cm² | nada |
| Manga pelo véu, de costas, 42 | 95 / 71 cm² | restos de uns 20 / menos de 8 cm², só nesse quadro |
| Prato ao chão, do 37 em diante | 13 mm | 1 mm |
| Véu dentro do chão, entre o 42 e o 43 | 42 / 39 mm | 12 / 11 mm |
| Pior salto num quadro: pé, joelho, bacia | 50, 59, 69 mm | iguais |

### Checklist
| Item | Status | Observação |
|---|---|---|
| Joelhos e saia | ✅ | o pano cobre os joelhos e assenta com o corpo, sem tremer; do 62 em diante nada anda mais de 1 mm por quadro |
| Calcanhares | ✅ | não se nota: 6 a 7 mm por quadro no máximo, menos de um ponto na escala do jogo, e lê-se como as pernas a esticar enquanto ela se deita. Os pés não saem do chão |
| Cotovelo | ✅ | limpo no 41; no 42, uns pontos no véu durante um quadro. No 43 a manga já está fora da beira do pano. Na escala do jogo passa despercebido |
| Véu e prato | ✅ | o véu vira por cima dos braços sem mergulhar no chão; o prato está pousado |
| Pose final | ✅ | igual à aprovada, com a barra da frente mais fechada sobre as canelas |
| GIFs e `rig_teste.png` | ✅ | são da queda nova |
| `animacao.md` | ✅ | as medidas conferem com as minhas, salvo a observação 1 |

### Correções obrigatórias
Nenhuma.

### Observações menores (não bloqueiam)
1. **[Animador] `animacao.md`, linha da `death`:** o texto diz que os calcanhares escorregam do 41 ao 54. O esquerdo já se mexe do 27 ao 34, ao pousar a vela (até 3 mm por quadro), e recomeça no 36. Não se vê; é só acertar a frase.
2. Continuam para o fim as observações 4 a 9 da rodada 1 (forro nos lados da saia, ponto da manga no `alert`, colar no `attack`, `modelo.md`, `design.md` e o ângulo da câmera).

**O que olhei.** A 42°. Leve: de frente, 19 a 60, todos; de costas, 19 a 46, todos; de lado, um em cada dois do 21 ao 59; pose final de quatro lados, de perto. Cheia: de frente e de costas, um em cada quatro do 19 ao 71, e o 41 a 44 de perto.
Não vi a cheia de lado em imagem: aí valem as medidas, feitas em todos os quadros do 19 ao 62, no 66 e no 74. Não testei na engine.
