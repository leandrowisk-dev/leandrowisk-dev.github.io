# Sancha Rodrigues, "a Garça": revisão

## Rodada 1 — 2026-12-24

**Veredito:** APROVADO

Modelo, texturas e as sete ações aprovados, nas duas versões. O tiro é o melhor uso de um objeto no grupo: tira, encaixa, puxa até o queixo e solta, com mãos que
parecem de gente. Há dois encontros que o `animacao.md` não declara; nenhum se nota na câmera do jogo.

### Inspeção do modelo
| | Triângulos | Altura | Ossos | Influências | Atlas | `.glb` | Problemas |
|---|---:|---:|---:|---:|---:|---:|---|
| Cheia | 17 707 | 1,756 m | 64 | 4 | 2048 | 4 651 KB | nenhum |
| Leve | 4 985 | 1,757 m | 64 | 4 | 512 | 1 058 KB | nenhum |

Uma malha e um material de duas faces. `.glb` e `.fbx` iguais em repouso e nas sete ações, até 0,01 mm.

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido e roteiro | ✅ | caçadora magra e comprida, de arco curto; gente da vila, não soldada |
| Âncoras no corpo | ✅ | trança nas costas com a pena de garça, aljava à direita, tira gasta no antebraço E, remendos |
| Silhueta e leitura a 52° | ✅ | arco na diagonal e aljava: lê-se como arqueira em todas as ações |
| Costas e perfil | ✅ | trança a prumo, túnica em pregas, rachas laterais limpas |
| Materiais | ✅ | lã, linho, couro, madeira, cabelo e pele distinguem-se; sem emenda nem estiramento à vista |
| Ombro, cotovelo, punho e dedos | ✅ | parecem de gente nas sete ações; nenhuma pose impossível |
| `attack` | ✅ | a corda acompanha os dedos, as lâminas vergam, a mão solta junto ao rosto |
| `alert` | ✅ | susto no 4 e 5, pose forte no 13, segura até o 22, 1,2 s; aponta com dois dedos e ergue o arco; olhar no inimigo; muda bem de cima |
| `hit` | ✅ | lê-se logo; flechas na manga direita: menor 1 |
| `idle-loop`, `walk-loop`, `run-loop` | ✅ | emendas de 0,0 mm, pés firmes; braço direito do `walk-loop`: menor 2 |
| `death` | ✅ | perde a perna, larga o arco, rola por cima da mão, acha a trança. A cabeça pousa no chão (15 mm) |
| Trança, aljava e arco | ✅ | pesam, atrasam e param: trança a 0,4 mm por quadro no fim, aljava e arco a zero |
| Túnica e calça | ✅ | ver "A calça na corrida" |
| Regerar | ✅ | sequência escrita |

**O que olhei.** Folhas de perto, do quadril para cima, a 400 px, de frente, a 45° e a 52°, a cada 3 quadros: `attack`, `alert`, `hit` e `death` na cheia;
`idle-loop`, `walk-loop` e `run-loop` na leve; quadros piores do `attack`, `alert`, `hit` e `death` na leve. Mais 16 fotos das mãos a 600 px, corpo inteiro com costas e perfil, e 24
quadros no tamanho do jogo. A régua `bracos.py`, lida nos `.glb` entregues, dá os mesmos avisos do `animacao.md`.

**As três dúvidas do Diretor.**
- **Braço direito no `walk-loop`:** vê-se, mas não parece defeito. De frente é um braço aberto que quase não balança; a 52° lê-se como quem contorna a aljava. Fica como menor 2.
- **Corda no punho, `attack` 10 a 14 e 22:** não se vê. Entra até 12 mm no 10 e até 3 nos outros. A 52°, mesmo a 600 px, parece passar à frente da manga; de perto e de
  45° nota-se no 10, por um quadro.
- **Flecha pela lâmina, `attack` 13 e 14:** não se vê. Nos quadros inteiros não há encontro: num está de um lado, no outro já está do outro. A 52° parece passar à frente.

**A calça na corrida.** Na cheia, a 52°, a medida acusa 8 a 13 cm² de calça à frente da túnica em 8 dos 18 quadros (3 a 6 e 12 a 15). Fui ver os oito de perto: é o joelho a
aparecer por baixo da barra, sem recorte nem mancha no pano. Não é furo. A leve fica em 3 cm² ou menos.

### Correções obrigatórias
Nenhuma.

### Observações menores (não bloqueiam)
1. **[Animador] `hit` 4 a 9:** as flechas da aljava entram na manga e no antebraço direitos, até 43 mm na cheia (7) e 37 na leve. De perto, pela direita, as penas somem
   dentro da manga; a 52° o braço tapa. O `animacao.md` diz "não" nessa coluna. Se reabrir, abrir o cotovelo direito ou inclinar `sec_aljava` para trás nesses quadros.
2. **[Animador] `walk-loop`:** se reabrir, dar ao braço direito um balanço pequeno, de 5 a 8°, a partir do ombro. Na `run-loop`, os dois cotovelos abertos lembram asas; é possível e até combina com a alcunha.
3. **[Animador] `attack` 34:** a corda volta a entrar no antebraço esquerdo (11 mm na cheia, 6 na leve), ao baixar o arco. Falta no `animacao.md`.
4. **[Animador] `death`:** no 24, em plena queda, uma mancha de calça fura a túnica junto ao cinto (até 80 cm²; 26 no quadro 26). No tamanho do jogo não se nota.
   Os 60 cm² do 35 e os 17 a 19 da pose final são a perna que sai pela barra e passa por cima do pano: sem furo à vista. No fim, as costas ficam a uns 4 cm do chão; só rente ao chão se vê.
5. **Textos atrasados:** `design.json`, linha 254, e `design.md`, linha 178 (`alert` de 84 quadros, que ouve primeiro; vale o novo, de 37); flecha que desliza da aljava na `death` do
   design; `modelo.md`, linhas 43 (cor e relevo "provisórios") e 66 ("Backface culling ligado"; o material é de duas faces); `props.md`, linhas 14 e 86 ("pintura
   provisória", "Não conferido").

## `walk_back-loop` e a flecha solta — 2026-12-25

**Veredito:** APROVADO, com uma linha do `animacao.md` a corrigir antes de o jogo criar a flecha (observação 1)

| Item | Status | Observação |
|---|---|---|
| Lê como luta, a 45° e a 52° | ✅ | Recua de arco armado, sem largar o alvo. Tronco e flecha quietos: a mira oscila menos de 1° para cada lado |
| Ciclo e pés | ✅ | 29 quadros, 0,93 s, sem salto na emenda. Os pés apoiados andam 30 mm por quadro, os 0,90 m/s declarados, e não patinam |
| Arco, flecha, corda e pernas | ✅ | Nada toca o corpo nem a roupa em nenhum quadro. As pernas não se tocam |
| Flecha da mão | ✅ | Visível nos 29 quadros; no `attack` continua a sumir no 22 |
| `flecha.glb` e `flecha_leve.glb` | ✅ | Mesma forma e mesma cor da que está na mão, triângulo a triângulo. 138 e 47 triângulos, um material, nenhum caminho de máquina |
| Ações antigas | ✅ | As sete, a malha e as texturas iguais às do commit anterior, nas duas versões |

**Como olhei.** Renders próprios das duas versões, a 52° e 45°, de frente, de lado e de costas, mais closes; a flecha solta ao lado da que está na mão. Pés, ciclo e contatos medidos em todos os quadros.
O ciclo não emenda direto com o `idle-loop`, por ser outra pose: depende das misturas do `animacao.md`, que não testei, nem nada disto na engine.

### Observações menores (não bloqueiam)
1. **[Animador] `animacao.md`, "o tiro":** manda criar a flecha com "a posição e o giro de `sec_arma`". No `.glb`, o osso aponta para a ponta com **+Z** e o arquivo da flecha com **+Y**: seguido à
   letra, ela nasce atravessada, a 90° do alvo. → Acrescentar: giro de `sec_arma` seguido de +90° em X local. Conferi essa conta: cai em cima da flecha da mão. A tabela de posição e direção está certa. O eixo já era assim antes.
2. **[Modelador] Flecha da mão, nas duas versões:** o verso das três penas está 14 a 15 mm fora do lugar e aparece como três lâminas escuras soltas ao lado delas. Nas flechas da aljava o desvio é de 1,4 mm, e a
   flecha solta não tem o defeito. Já existia e escapou-me na rodada 1, porque renderizei o material com uma face só. A 52°, no tamanho do jogo, é um risco de um pixel. Agora a flecha fica sempre à vista no recuo: vale corrigir.
3. **[Animador] `animacao.md`, `walk_back-loop`:** diz que o pé esquerdo fica sempre do lado do inimigo. Não fica: do 12 ao 22 passa até 23 cm para trás do direito, como numa marcha normal. O movimento está bom; corrigir o texto.

## Rendição (2026-12-25)

**Veredito:** APROVADO, com uma linha do `animacao.md` a corrigir antes de o jogo pôr o som (observação 1)

| Item | Status | Observação |
|---|---|---|
| Inspetor e peso | ✅ | Sem problemas nas duas versões; leve com 1,03 MB. Dez ações, iguais na cheia, na leve e nos `.fbx`. Nenhum osso, ação ou ficheiro mudou de nome |
| Lê como rendição, a 52° e a 64 px | ✅ | É a mais clara das três: braços abertos, arco no chão. Não se confunde com `alert` nem `hit`. Em pé, de cabeça erguida |
| Arco pousado | ✅ | Bate no 37, para no 43 e fica a 3 mm do chão (1 na leve), a 13 cm do pé. Não cruza roupa, corpo nem pé em nenhum quadro |
| Arco a cair, 27 a 36 | ⚠️ | A ponta de baixo não toca o chão: observação 1 |
| Pés | ✅ | Deslizam até 0,3 mm por quadro |
| Emendas | ✅ | `hit`→`yield`, `yield`→`yield-loop` e o fecho do laço: 0,00 mm. Mistura de 0,15 s a partir de 13 pontos do `idle-loop`: pés até 0,3 mm por quadro, sem salto |
| Penas da flecha da mão | ✅ | O verso está agora a menos de 1 mm da face, nas duas versões (eram 9 a 15). As lâminas escuras sumiram. Fora esses vértices, a malha não mudou |
| Texto da flecha solta | ✅ | `sec_arma` mais 90° em X local cai em cima da flecha da mão: 0,0 mm, no `attack` e no recuo |
| Texto do `walk_back-loop` | ✅ | O pé esquerdo passa para trás do 12 ao 22, até 24 cm, como agora está escrito |
| Ações antigas | ✅ | Cheia igual ao commit anterior; leve a menos de 0,16 mm, em todos os meios-quadros das oito ações |

**Observações menores (não bloqueiam)**
1. **[Animador] `yield`, a ponta do arco:** o `animacao.md` diz que ela toca o chão no 27 (0,87 s) e pede ali um som. No ficheiro, nesse quadro, está a **158 mm** do chão; trava no ar, roda, e só chega perto no 36 (29 mm). A 52° não se nota,
   porque parece apoiada; de perfil, vê-se o vão e a sombra separada. → O mais simples: tirar do texto o toque e o som de 0,87 s, e deixar só o baque de 1,20 s, que está certo. Se reabrir a ação: ponta a 10 mm ou menos do chão do primeiro toque
   (28, pela queda) até o 37.

**Como olhei.** Renders próprios a 52°, a 12° e a 64 px, de quatro lados; closes das penas antes e depois; pés, arco, emendas e contatos medidos em todos os quadros das duas versões. Não testei na engine.
