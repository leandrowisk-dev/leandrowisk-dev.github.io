# Besta do Ossário: modelo

`python3 personagens/gigante-do-ossario/modelo.py [cheia] [leve] [imagens]`: sem argumentos faz tudo (peças pesadas, as duas malhas, UV, assados, `.glb`, `.fbx`, folgas e imagens). Demora uns 25 minutos para os modelos com os materiais finais e uns 30 para as imagens nesta máquina de 4 núcleos, partilhada com outro trabalho. Com `imagens` só fotografa.

**Cuidado:** correr `modelo.py` regrava os `.glb` e `.fbx` sem ações. No fim ele chama `materiais.py`, que põe a pintura final (`materiais.md`). Depois é preciso correr `animacao.py exportar`.

## Ficheiros
| Ficheiro | O que é |
|---|---|
| `gigante-do-ossario_leve.glb` / `.fbx` | a do jogo |
| `gigante-do-ossario.glb` / `.fbx` | a de trabalho |
| `forma.py` | as peças pesadas do desenho (`conceitos/gigante.py`, `proposta_2`), postas na pose de descanso: 3,3 milhões de triângulos |
| `limpa.py` | a malha do jogo, peça por peça; `ALVO` tem os triângulos de cada uma |
| `assar.py` | UV e mapas provisórios |
| `materiais.py`, `pintura.py` | os mapas finais e a troca dentro dos ficheiros |
| `postura.py` | esqueleto, cinemática inversa e as poses de prova |
| `provas.py` | folgas entre partes, contacto com o chão |
| `retratos.py` | as imagens |

## Números
| | leve | cheia | limite |
|---|---|---|---|
| Triângulos | 7 711 | 24 449 | 7 730 / 25 000 |
| Atlas | 1024 | 2048 | |
| `.glb` final, com materiais e ações | 1 807 KB | 5 042 KB | |
| Malhas / materiais / ossos / influências | 1 / 1 opaco de duas faces / 41 / 3 | igual | 1 / 1 / 41 / 4 |
| Vértices com pesos misturados (pano) | 1,4% | 1,6% | |
| Altura / largura / fundo no descanso | 3,62 / 3,30 / 3,68 | 3,64 / 3,29 / 3,67 | 3,62 / 3,26 / 3,7 |
| Atlas cheio (margem de 1,5 px) | 52% | 56% | |
| px por metro: crânio, punhos, chifres, costelas, crista | 174, 177, 207, 112, 121 | 364, 362, 427, 236, 253 | |
| Erro médio contra a malha pesada | 1,5 a 6 mm (vértebras ~9, sob as pontas da crista ~18) | 0,5 a 3,4 mm | |

`inspecionar_glb.py` nas duas versões: `"problemas": []`. O `design.json` não tem chave `rig`, por isso ele **não confere o esqueleto**. Ossos (41, com os nomes do design), pesos (soma 1,0000), influências (no máximo 3), faces duplas, emissão e material opaco foram conferidos à parte, dentro dos `.glb`. Só a `root` não tem malha.

## Peças
Tudo é o objeto `corpo`, na mesma malha. Cada osso é **rígido**: 100% de um osso do esqueleto, com as pontas enterradas na junta vizinha.

| Peça | Técnica | Osso | Cheia | Leve |
|---|---|---|---|---|
| Crânio | redução por zonas (mais malha na órbita, no nariz e na testa), metade espelhada, ajuste à forma pesada | `cabeca` | 2 800 | 900 |
| Queixo e dentes | igual; os dentes da frente são malha | `queixo` | 1 200 | 298 |
| Olhos | disco com língua para cima, feito à mão | `olhos` | 160 | 48 |
| Chifres | anéis à mão, com os ressaltos no contorno | `cabeca` | 1 532 | 476 |
| Punhos | carpo e pontas dos dedos fundidos por malha de volume; cada osso comprido à parte | `mao_*`, `dedos_mao_*` | 4 660 | 1 768 |
| Crista (5) | lâminas mais largas do que no desenho: 0,15 na base e 0,11 a meio | `crista_1`, `crista_2`, `pescoco_1` | 1 000 | 300 |
| Vértebras (12) | redução e ajuste | `pelvis`, `lombo`, `peito`, `pescoco_*` | 1 890 | 454 |
| Costelas (6 pares) | redução e ajuste | par 1 `lombo`; 2 a 6 `costelas_*` | 2 592 | 984 |
| Omoplatas, úmeros, rádios e cúbitos | redução e ajuste | `escapula_*`, `umero_*`, `radio_*`, `cubito_*` | 3 196 | 948 |
| Bacia, fêmures, canelas com patela | redução e ajuste | `pelvis`, `femur_*`, `tibia_*` | 2 718 | 742 |
| Pés | tarso com metatarsos e dedos à parte | `pe_*`, `dedos_pe_*` | 996 | 292 |
| Argola e corrente | aros à mão | `sec_argola`, `sec_corrente_1/2` | 472 | 204 |
| Corda | tubo com as voltas; duas pontas soltas | `pescoco_1`, `sec_corda_1/2` | 392 | 178 |
| Mortalha | pano simulado do desenho, recortado: beira e rasgões são contorno da malha | `peito`, `lombo`, `pelvis`, `sec_mortalha_*` (misturados) | 511 | 130 |
| Terra e raízes | torrões e 14 raízes | `peito`, `lombo` | 334 | 0 |

## Simplificações
- Quatro dedos por punho, com um só osso `dedos_mao_*`: abrem e fecham juntos. O polegar segue a mão.
- Os lados direito e esquerdo de punhos, braços, costelas, pernas e pés usam a mesma zona do atlas. Crânio, chifres, omoplatas e crista têm a sua.
- Na leve são pintura: rachas, poros, dentes de trás, a maioria dos anéis, fios da corda, unhas. Terra e raízes não existem.

## Desvios
- **Os lados da crista estão trocados em relação à tabela do `design.md`.** A tabela põe a ponta 1 para a esquerda; na imagem escolhida ela cai para a direita, e as outras alternam a partir daí. Com os lados da tabela, as pontas ficavam a 42 a 91 cm do sítio na imagem; trocados, ficam a 8 a 23. Segui a imagem. As alturas e as inclinações são as do design.
- **Malha:** a sugestão era de anéis por peça. Medi: com os mesmos triângulos, a redução com pesos seguida de ajuste à forma pesada erra metade (fêmur 1,2 contra 4,1 mm). Anéis só nos chifres, na argola, na corrente e na corda.
- **Pose do desenho:** joelhos e cotovelos a 5 a 11 cm do sítio, porque os dois lados passaram a ter o mesmo comprimento; crânio 6 cm mais atrás, porque roda nos côndilos. Vê-se em `comparacao.jpg`.
- **Omoplata esquerda** recuada 10 cm na pose do desenho e 8 no `erguido`: sem isso o chifre entrava nela.
- **Punho no alto** (`erguido`) em (±1,90; 0; 3,35), em vez de (±1,25; -1,05; 3,35). No sítio do design, visto a 315° e a 42°, 87% do punho caía em cima do corpo e perdia-se; assim são 24%, e no pior ângulo dos outros cinco 17%. O próprio design manda mudar o x e o y neste caso. O cotovelo dobra 90°. **Isto é só a pose de prova:** o `stomp-loop` usa ±1,80, com o punho fechado e à frente do ombro (`animacao.md`).
- **Raiz dos chifres** 1 cm mais grossa: o osso do crânio furava-a.
- **Monte da `death`:** 0,92 m de alto, com um chifre espetado até 1,21; planta de 3,35 × 3,25, contra 3,2 × 2,8. As pontas das costelas ficam até 0,7 m dentro da terra (as do par 1, que não se soltam da espinha). A espinha fica inteira, porque a mortalha se agarra a ela.

## Poses provadas
A tabela fala das poses de prova de `postura.POSES`, feitas antes das ações. `rig_teste.png` mostra agora quadros das próprias ações (versão leve; frente, diagonal, lado, 42° de frente e de costas), e `tamanho_jogo.png` o q 10 do `stomp-loop`. As folgas das ações estão em `animacao.md`. Folgas em mm, na malha leve. A cinemática inversa não falhou nenhum apoio (erro 0). O peso dos nós dos dedos e das solas fica entre -4 e +6 mm do chão, salvo o que se diz.

| Pose | Passa? | Folga mais curta |
|---|---|---|
| `desenho` (idle q 1) | sim | chifre / omoplata E 21; chifre / úmero E 84 |
| `erguido` (stomp q 4–16 e 49–61) | sim | chifre / omoplata do braço de apoio 95 |
| `queda` (q 19) | sim | chifre / punho que desce 93; tem de passar por **x 1,34**, por fora do chifre |
| `impacto` (q 22 e 67) | sim | corrente / queixo 73 |
| `troca` (q 40) | sim | nada abaixo de 120, fora a corrente |
| `passo` dos dois lados | sim | coxa / costelas 93; os dedos do pé da frente entram 20 no chão |
| `spawn_meio` (q 20) | sim | pernas todas debaixo do chão |
| `monte` (death q 50–67) | sim, com os desvios acima | os ossos do monte cruzam-se até 10 cm |

**Não passam como estão no design:** o punho no alto (ver Desvios) e o caminho da queda. O texto diz que na queda o punho não vai para dentro de x -1,05 até z 1,9. A 1,05 ele atravessa o chifre 85 mm; com 1,34 a z 2,2 passa com 93 de folga. Do alto (1,90) ao chão (0,60), o caminho desce por fora do chifre e só entra abaixo dele.

## Pontos fracos
- **Leve, de perto:** aro da órbita, vértebras e corda com facetas à vista.
- As voltas da corda e as vértebras da nuca são um amontoado confuso por trás do crânio, na leve.
- O peito da leve fica vazio: no desenho vê-se terra e raízes entre as costelas. Foi o que o design pediu; se fizer falta, um torrão escuro custa uns 60 triângulos e passa do limite.
- A mortalha é curta de malha na leve (130): os rasgões ficam angulosos.
- No `monte` a peça maior de cada braço cruza as vizinhas. No jogo, a 14 m, não se nota; num grande plano nota-se.
- A 225°, no aviso do golpe, o punho encosta ao chifre na imagem; o braço lê-se.

## Para Materiais
- Quatro mapas, dentro do `.glb`: cor, normal (OpenGL, tangentes Mikktspace), ORM (oclusão no vermelho, ligada; rugosidade no verde; metal no azul, só no ferro) e emissão.
- `assar.mapas()` leva a cada texel a posição, a normal e as cavidades da **peça pesada correspondente** e avalia aí os materiais do desenho (`conceitos/cena.py`). Os acertos por cima estão em `_acertos()`: pé escuro e ponta clara na crista, raiz das costelas, ponta dos chifres.
- O brilho derramado está só no mapa de emissão (aro da órbita, costelas 4 a 6, omoplatas, corda, queixo), a cerca de 12% dos olhos ou menos.
- Força da emissão: 3,0 (`FORCA`, em `modelo.py` e `materiais.py`).
- A leve pinta-se a 2048 e reduz-se a 1024.
- Nenhuma textura de fora: tudo é gerado por código.

## Para o Animador
- **Eixos:** em todos os ossos o X é o mais paralelo possível ao da direita para a esquerda dela. **+X** baixa o focinho e o queixo e leva a ponta do membro para trás. A mesma regra nos dois lados: não espelhar sinais em X.
- **Têm posição animada:** `pelvis`, as escápulas e, na `death`, todos os soltos. **`olhos`** é o único com escala.
- **Poses prontas** em `postura.POSES`: `descanso`, `desenho`, `erguido_D/E`, `queda_D`, `impacto_D/E`, `troca_E`, `passo_D/E`, `spawn_meio`, `monte`. São extremos, não animação.
```python
import modelo, postura as PO
p = PO.Pose().tronco((0, .10, -.15), (-11, -8, 0))          # bacia (m, mundo) e giro do peito (graus, mundo)
p.cabeca_(PO.euler(x=-6, z=27), pescoco=(-4, 0, -8))        # giro da cabeça no mundo; dobra do pescoço
p.braco("E", PO.no_chao("E", .60, -1.20))                   # punho assente em (x, y); rola_mao() para o rolar sobre os nós
p.perna("D", (-.70, 1.05, .22))                             # tornozelo; rola_pe() para levantar o calcanhar
p.gira(queixo=6).move(escapula_E=(.05, .08, -.02)).pendura()   # graus locais; metros; corrente, corda e pano a prumo
p.erro                                                      # mm que faltaram a cada apoio: tem de dar 0
modelo.posar(arm, p)                                        # escreve matrix_basis em cada osso
```
- **`pendura()` no fim de cada quadro**, senão a corrente roda com a cabeça e fura o queixo. No `impacto` a corrente leva mais 10° para a frente.
- **A cabeça vira para o lado do braço de apoio** e a omoplata desse lado recua 8 cm.
- **`monte`:** a tabela `MONTE` dá, por osso, o giro e o sítio da cabeça do osso no mundo. A espinha não se desmonta.

## Uso
- **Não é Mixamo nem humanoide.** Não servem o BoneMap `SkeletonProfileHumanoid`, o Humanoid do Unity nem o site do Mixamo.
- **Godot 4:** importar `gigante-do-ossario_leve.glb`. A frente dela é o +Z do ficheiro. Os olhos apagam-se em `emission_energy_multiplier`.
- **Unity:** `gigante-do-ossario_leve.fbx`, Rig = **Generic**, Root node = `root`. O `.fbx` leva a rugosidade e o metal em imagens à parte.
- **three.js:** `GLTFLoader`; os olhos apagam-se em `material.emissiveIntensity`. Precisa de mapa de ambiente para o osso não ficar chapado.
