# Brás Carvalhal, "o Lasca": revisão

## Rodada 1 — 2026-12-26

**Veredito:** CORREÇÕES NECESSÁRIAS

Falta uma coisa só: no `attack`, com o corpo quase parado de pau armado, a frente do avental sobe sozinha 11 cm e fica em bico no ar. É a pose que o jogador mais olha, e o bico vê-se no tamanho do jogo.
Modelo, pintura, leitura, golpe, mãos e as outras seis ações estão aprovados. A `death` pousa bem.

### Inspeção do modelo
| | Triângulos | Altura com cabelo e varas | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 079 | 1,739 m | 58 | 4 | 2048 | 5 045 KB | nenhum |
| Leve | 4 929 | 1,740 m | 58 | 4 | 512 | 832 KB | nenhum |

- **Orçamentos:** cumpridos nas duas versões. Os 58 ossos são 52 `mixamorig` e 6 `sec_*`.
- **`.glb`:** as sete ações nos dois, com as durações da ficha.
- **`.fbx`:** os dois reimportados no Blender, com as sete ações a 30 fps. Todos os quadros batem com o `.glb`: até 0,005 mm na cheia e 0,23 mm na leve.
- **`_mixamo.fbx`:** 52 ossos, nenhum `sec_*`, nenhuma ação.
- **Caminhos de máquina:** nenhum nos ficheiros, nem dentro dos blocos comprimidos dos `.fbx`.
- **Licenças:** `licencas.md` e `materiais.md` dizem o mesmo: três texturas CC0 da Poly Haven, base MakeHuman CC0, resto do estúdio.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido, roteiro e âncoras | ✅ | aprendiz adulto, magro, cabeça nua, cesto com raios às costas, avental remendado, pau a duas mãos. Sem verde-água, sangue ou caricatura |
| Leitura no tamanho do jogo | ✅ | ao lado de Marinha, Senhorinha, Egas, Martim, Soeiro, Estêvão e Domingos, separa-se pelo cesto escuro com varas claras e pelo avental claro. O mais próximo é o Martim, pela cor da túnica, mas o chapéu de palha e a forquilha separam-no |
| Corpo, pano e pintura, com costas | ✅ | vime, linho, couro, madeira e pele distinguem-se nas duas versões. Nada solto nem aberto atrás |
| Braços, punhos e mãos | ✅ | vistos de perto nas duas versões: pega fechada, punhos direitos, nada torcido nem pendurado |
| `attack`, leitura e tempo | ✅ | recua, arma por cima do ombro, passo longo e pancada: é combate de qualquer lado. Arma feita no 8 e segura até o 17. Muda 44 a 54% do contorno contra o parado (diferença sobre união, oito lados) |
| `attack`, acerto aos 0,70 s | ✅ | no 22 a ponta do pau está a 1,37 m à frente e 1,50 m de altura; o ponto mais longe é o 23 |
| **`attack`, avental armado** | ❌ | sobe sozinho do 8 ao 17. Correção 1 |
| `alert` | ✅ | cabeça levanta até o 4, pau atravessado no alto: diz "vi-te" e chama gente. Contra a pose armada muda 48 a 61%, não se confundem. A 45° o antebraço tapa meia cara do 13 ao 22, mas no jogo a cara tem uns 12 píxeis: não incomoda |
| `hit` | ✅ | contorno a mudar 28, 33, 42, 34, 29, 38, 43 e 26% no 4; a cabeça anda 263 mm até o 5 |
| `walk-loop`, `run-loop` | ✅ | pés presos a 1,11 e 2,16 m/s, até 0,6 mm por quadro. Emendas de 0,00 mm |
| `idle-loop` | ✅ | emenda de 0,00 mm, pés parados. Muito discreto |
| `death` | ✅ | cai sentado, olha as mãos, tomba com o cesto. No fim: cabeça a 4 e 10 mm do chão, cesto 1 e 2, pau 1 e 0, parado desde perto do 60. Sem pontas no ar nem buraco escuro |
| Peças a atravessar | ✅ | em todos os quadros, nas duas versões, o pau nunca toca corpo, cabeça ou cesto, e cesto e raios nunca tocam a cabeça. Sobra o cesto a roçar as costas da túnica, escondido |
| Textos | ⚠️ | vários ainda descrevem o golpe e o modelo antigos. Ver observações menores |

**O que olhei.** Na leve, a 42° e de seis lados: todos os quadros de `walk-loop`, `run-loop`, `attack`, `hit`, `alert` e `death`, e um em cada dois do `idle-loop`. De perto, nas duas versões: mãos, avental e cadáver. Medi todos os quadros com programa meu, a partir dos `.glb`.

### Correções obrigatórias
1. **[Animador]** `attack`, 8 ao 17: o tronco e as coxas quase não mexem, mas a barra da frente sobe de 612 para 726 mm na leve e de 649 para 745 na cheia. O culpado é o `sec_saia_FD`, que abre de 29° para 60° enquanto a coxa direita vai só de 37° para 41° e a folha do meio fica entre 8° e 14°. A barra acaba a 18 cm da coxa mais próxima, quase na horizontal, em bico. Vê-se a 90°, 270° e 300°, mesmo no tamanho do jogo.
   → O `sec_saia_FD` deve seguir a coxa direita e pousar nela. Vale confirmar se quem o levanta é a simulação do pano ou o `avental_por_cima`.
   Conferir: do 8 ao 17, a barra da frente sobe no máximo 3 cm; o `sec_saia_FD` fica até 10° acima da coxa direita; a folga da barra à coxa não passa de 13 cm; o avental continua por cima da túnica; a perna não fura o pano. O 18 ao 22 tem de ligar sem salto.
   Arquivos: `animacao.py`, `.glb`, `.fbx`, GIFs e `animacao.md`.

### Observações menores (não bloqueiam)
- **[Animador]** `death`, pausa sentada: do 31 ao 38 nenhum osso anda mais de 1,1 mm por quadro. São 0,23 s congelados e depois arranca de repente no 39. Uma respiração ou a cabeça a cair 2 ou 3 cm bastava.
- **[Animador]** `death`, 49: um canto do avental entra 32 mm no chão (30 na leve). Não se vê a 42° de nenhum dos seis lados: aceite.
- **[Animador]** `run-loop`: de frente, na leve, a mão esquerda parece mais encostada à barriga do que a agarrar a correia.
- **[Animador]** `idle-loop`: o puxão da correia, do 34 ao 54, mal se nota no jogo.
- **[Modelador]** Leve: a costura do ombro tem um recorte em dentes, e o ombro esquerdo faz quina no `attack` 8 a 13 e no `alert` 8 a 10. Só se vê de perto.
- **[Modelador]** Cheia: no `attack` 13 e 17 aparece um risco escuro curto junto à barra do avental. Só de perto; rever ao corrigir o pano.
- **[Designer]** `design.md`, secção 8, e `design.json`: o `attack` ainda tem 43 quadros, contato no 18 e pau a prumo. O entregue tem 47 quadros, acerto no 22, dano do 21 ao 23 e a arma por cima do ombro. As âncoras citam quadros antigos, e as peças trocáveis e as 144 figuras já não existem: são 36 combinações pela máscara.
- **[Designer]** `design.json` e `prompts-imagem.md` nº 7 ainda falam em câmera a 52°; é 42°. Os tons da túnica no `design.json` são 3 e em `materiais.md` são 4.
- **[Modelador]** `modelo.md`: 17 080 e 4 931 triângulos (são 17 079 e 4 929), atlas "provisório" e dúvidas já respondidas pelo Diretor.
- **[Materiais]** `materiais.md`: "ainda sem as ações" e tamanhos de ficheiro antigos.
- **[Animador]** `animacao.md`: diz que o design está a 52° e acerta no 18, mas o `design.md` já foi emendado na câmera e no cabeçalho do golpe.

**Não verifiquei:** Godot e Unity; misturas entre ações; a física de mola; os GIFs entregues, quadro a quadro; os links das licenças; as variações de cor em movimento; a cheia em todos os quadros (só medida, e vista em quadros escolhidos). As minhas imagens são de three.js, com luz mais fria que a do jogo.

### Para fechar a rodada 2
Basta a correção 1. Vou rever o `attack` inteiro nas duas versões, os `.fbx`, e confirmar que as outras seis ações não mudaram.

## Rodada 2 — 2026-12-26

**Veredito:** APROVADO

O avental fica pousado na coxa durante toda a pose armada e o bico desapareceu, também no tamanho do jogo. A `death` ganhou vida na pausa, e a mão do `run-loop` já não parece colada à barriga.

### Inspeção do modelo
- **Inspetor:** sem problemas nas duas versões. 17 079 e 4 929 triângulos, 58 ossos, 4 influências, 5 045 e 832 KB.
- **Contra o commit eff63bb:** posições, normais, UV, pesos, índices, ossos, material e imagens iguais nos dois `.glb`.
- **`idle-loop`, `walk-loop`, `hit` e `alert`:** iguais ao commit, 0,0000 mm de diferença em todos os quadros.
- **`.fbx`:** os dois reimportados, com as sete ações. Todos os quadros batem com o `.glb`: até 0,005 mm na cheia e 0,23 mm na leve.
- **`_mixamo.fbx`:** 52 ossos, nenhuma ação.

### Correção da rodada 1
| Meta, `attack` 8 ao 17 | Leve | Cheia | Status |
|---|---:|---:|---|
| Barra da frente sobe até 3 cm | desce de 631 a 614 e acaba a 627 mm | desce de 646 a 634 e acaba a 651 mm | ✅ |
| `sec_saia_FD` até 10° acima da coxa direita | 9 a 10° abaixo | 9 a 10° abaixo | ✅ |
| Folga da barra à coxa até 13 cm | 97 a 116 mm | 112 a 132 mm | ✅ passa 2 mm só no 10 e 1 no 11; não se vê |
| Avental por cima, perna por dentro | ✅ | ✅ | nada a furar, de quatro lados e de perto |
| 18 ao 22 sem salto | ✅ | ✅ | a barra anda 88, 129, 132, 128 e 114 mm por quadro, com o passo |

### Checklist do que mudou
| Item | Status | Observação |
|---|---|---|
| `attack` | ✅ | golpe, tempo e alcance iguais: acerto no 22, a 1,37 m e 1,50 m de altura. O pau não toca corpo, cabeça ou cesto |
| `death` | ✅ | os ombros sobem até o 32 e largam até o 38, a cabeça cai e liga ao tombo sem paragem. Pose final igual à aprovada: cabeça a 4 e 10 mm do chão, nada suspenso |
| `run-loop` | ✅ | punho fechado, 2 a 4 cm à frente do peito, sem tocar na roupa em nenhum quadro. O punho dobra 19 a 24° (antes 44 a 46°): mais natural. Emenda de 0,00 mm, pés presos a 2,16 m/s |
| Textos | ✅ | `animacao.md`, `design.md` e `design.json` descrevem as ações entregues. Ficam os restos abaixo |

**O que olhei.** Na leve, a 42° e de seis lados: todos os quadros de `attack`, `death` e `run-loop`. De perto, nas duas versões: avental armado e mão da corrida. O avental também no tamanho do jogo.

### Observações menores (não bloqueiam)
- **[Designer]** `design.md`, tabela de âncoras: "olhos quase fechados, recua para ajeitar o cesto" ainda aponta para o `attack` 12 ao 18 e 34. É do golpe antigo.
- **[Designer]** `design.md` e `design.json` mantêm as peças trocáveis e as 144 figuras; são 36, pela máscara. A câmera já está a 42° em todos.
- **[Modelador]** `modelo.md`: triângulos, atlas "provisório" e poses do `attack` antigas.
- **[Materiais]** `materiais.md`: tamanhos de ficheiro antigos.
- **[Animador]** `death`: o suspiro é pequeno, 8 mm no ombro. No jogo nota-se mais a cabeça a cair.
- **[Animador]** `run-loop`, cheia: a ponta solta da correia da cintura some-se em parte no avental, no 6 e no 11. Só de perto.
- **[Animador]** `attack` 20, cheia: risco escuro curto na barra do avental. Já não aparece na pose armada. Só de perto.
- Continuam aceites da rodada 1: canto do avental a 32 mm no chão no 49 da `death`, `idle-loop` discreto e ombro da leve recortado de perto.

**Não verifiquei:** Godot e Unity; misturas entre ações; a física de mola; os GIFs entregues; as variações de cor em movimento; a cheia em todos os quadros (medida inteira, vista só em quadros escolhidos).
