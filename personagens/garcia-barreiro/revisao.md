# Garcia Barreiro, "o Emprestado": revisão

## Rodada 1 — 2026-12-26

**Veredito:** APROVADO

Nada que bloqueie. A estocada lê-se como luta, nenhum braço parte, ele senta e deita mesmo no chão, e de longe não se confunde com os outros homens de haste. Os menores estão no fim; o 1 vale a pena corrigir antes de copiar este corpo para outros milicianos.

### Inspeção do modelo
| | Cheia | Leve | Limite |
|---|---|---|---|
| Triângulos | 17 514 | 4 725 | 18 000 / 5 000 |
| Texturas | 2048 | 512 | 2048 / 512 |
| `.glb` | 4 447 KB | 811 KB (830 496 bytes) | leve: 1,2 MB |
| Ossos | 58 (52 Mixamo + 6 `sec_*`) | 58, os mesmos | 64 |
| Malhas / materiais | 1 / 1 opaco | 1 / 1 opaco | 1 / 1 |
| Influências por vértice | 4 | 4 | 4 |

- Inspetor sem problemas nas duas. Altura com o gorro: 1,80 m.
- As mesmas sete ações, com os mesmos quadros, nas duas versões.
- `.fbx` reimportados no Blender: 30 quadros por segundo, sete ações, e os ossos que medi batem com o `.glb` (0,00 mm). O `_mixamo.fbx` tem só os 52 ossos e nenhuma ação.
- Nenhum caminho de máquina nos ficheiros da pasta.

### Golpe medido no ficheiro (igual nas duas versões)
| | Medido | `design.json` |
|---|---|---|
| Aviso | chuço recuado e parado do 8 ao 17 (0,23 a 0,53 s), ponta a 1 m de altura | bate |
| Acerto | **21 (0,667 s)**: ponta ao centro, 1,42 m à frente, 1,12 m de altura | 21, 0,667 s |
| Dano | do 20 (1,20 m) ao 22 (1,44 m) | 20–22 |
| Curso da ponta | 73 cm em 4 quadros | bate |

### Checklist
| Item | Status | Observação |
|---|---|---|
| Pedido, roteiro e design | ✅ | Homem largo e plantado, gorro de ferro, gibão acolchoado, faixa cor de vinho e chuço a prumo |
| `attack` | ✅ | Estocada baixa com as duas mãos e passo à frente. Mãos fechadas na haste, punhos até 56°. De frente é a vista mais fraca (já aceito) |
| `alert` | ✅ | Chuço atravessado como tranca: lê-se "daqui não passas" |
| `hit` | ✅ | Recuo curto; os pés não saem do lugar |
| `death` | ✅ | Senta no 24, tomba para trás e para no 57. No fim: cabeça a 6 mm do chão, tronco a 9, mãos a 3, chuço a 2, no máximo. Conferida também rasante, de lado |
| `idle`, `walk`, `run` | ✅ | Emendas de 0,01 mm ou menos. Pés presos ao chão a 1,12 e 2,40 m/s |
| Emendas com o `idle-loop` | ✅ | `attack` e `hit` a 0; começo do `alert` a 1,6 mm e da `death` a 2 mm |
| Chuço | ✅ | Não atravessa corpo, roupa nem cabeça em nenhuma ação |
| Pano | ⚠️ | Sem rasgos. Avesso e dobras escuras em poucos quadros (menores 1 a 4) |
| Leitura a 64 px | ✅ | Cúpula escura, bloco claro com riscas e faixa em diagonal. Em cor e em cinza, distinto do Soeiro (chapéu de aba, vara ao ombro com pano), do Egas (manto escuro até ao chão) e do Brás (cesto às costas) |
| Materiais | ✅ | Linho acolchoado, lã, ferro com ferrugem, freixo e couro distintos. A leve mantém a leitura da cheia |
| Documentos | ⚠️ | Números das ações certos; sobram trechos antigos (menores 8 a 11) |

**O que olhei.** Folhas de quadros a 42°. Leve: as sete ações em 0, 45, 90, 180, 270 e 315. Cheia: `attack` nos seis ângulos; `death`, `run-loop`, `alert` e `hit` em parte. Rasantes de lado de `death`, `hit` e `alert`. Closes de braços e mãos no golpe e da barra na queda.

### Correções obrigatórias
Nenhuma.

### Observações menores (não bloqueiam)
1. **[Modelador]** Leve, `death` 31–41, de frente (0): mancha oval castanho-avermelhada entre as coxas, por cerca de 0,3 s; nota-se até no tamanho do jogo, e na cheia não existe. Causa: os 8 triângulos do fundo do `fundilho` têm a UV toda no mesmo ponto (283, 16 do mapa de 512), na borda de outra peça, e apanham a cor dela. Correção: dar-lhes um ponto dentro da área escura do próprio `fundilho`. Na cheia a UV também está num ponto só, mas cai em cor certa.
2. **[Animador]** `death` 29–41, em 0, 45 e 315: folhas da frente abertas, com o avesso à vista e, até ao 33, um bico claro entre as coxas. Já aceito.
3. **[Animador]** `death` 52–56: a folha esquerda da barra ainda escorrega (até 6 cm num quadro, no 54) quando o corpo já quase parou. `death` 46–64: vinco escuro pequeno na abertura da frente, em 0, 270 e 315.
4. **[Animador]** Dobra da virilha: risco escuro no `run-loop` 4–12 e no `walk-loop` 10–16, em 45 e 270. `death` 11–19, a 270: fenda escura na anca direita. Só se veem de perto.
5. **[Animador]** `attack` 21–25, a 90: o tronco tapa o antebraço direito e o cotovelo alto parece um coto. O braço está inteiro; é o ângulo.
6. **[Animador]** `hit` discreto. Combina com ele, mas o jogo deve juntar um clarão ou som ao acerto.
7. **[Modelador]** Leve: a faixa faz uma aba dura no ombro direito. Só de perto.
8. **[Designer]** `design.md`: o `idle-loop` diz quadros 40 e 60 (são 38 e 61); o orçamento é de 10 250 / 2 810 (o entregue é 17 514 / 4 725); e o jogo já não pode girar o gorro 180°. O `props.md` repete o giro e cita um osso `sec_gorro` que não existe: o gorro vai com `Head`.
9. **[Modelador]** `modelo.md`: ainda diz pintura "provisória", "não gravei máscara", leve de 425 kB, e traz posições antigas do `attack` e do fim da `death`.
10. **[Materiais]** `materiais.md`: tamanhos de ficheiro de antes das ações, e um aviso de que as variações do `design.json` estão antigas. Já foram corrigidas.
11. **[Diretor]** Pedido e roteiro falam em acerto a 0,55 s; o entregue é 0,667 s. O jogo deve usar 0,667 s. O roteiro também promete variar touca, mossas e barba; hoje só variam as cores.

**Não verifiquei:** Godot e Unity (não testados), mistura entre ações, molas dos `sec_*` no motor, variações de cor em movimento, os GIFs quadro a quadro e um grupo grande em cena no telemóvel. As seis vistas da cheia não foram todas abertas, mas os ossos, as ações e as medidas são iguais aos da leve.

## Depois da revisão — 2026-12-26
O menor nº 1 (mancha avermelhada na `death`, na leve) foi corrigido pelo Modelador em `acerto_uv.py` e conferido pelo Diretor. Os textos antigos dos menores 8, 9 e 10 foram postos em dia.
