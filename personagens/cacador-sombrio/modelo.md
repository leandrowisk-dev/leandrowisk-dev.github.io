# Caçador Sombrio: modelo 3D (forma)

Malha, esqueleto e pesos, a partir de `design.md` (capa B, capuz na cabeça). As cores são simples por peça: a pintura final é do setor de materiais.

## Ficheiros
| Ficheiro | O que é |
|---|---|
| `cacador-sombrio.glb`, `.fbx` | versão cheia, atlas 2048 |
| `cacador-sombrio_leve.glb`, `.fbx` | versão leve, atlas 1024 |
| `modelo.py` | refaz tudo: `bash estudio/setup.sh`, depois `python3 personagens/cacador-sombrio/modelo.py` |
| `esqueleto.py`, `fina.py`, `capa_fina.py`, `pecas_cacador.py`, `parte.py`, `montar.py` | ossos; formas finas do desenho; capa; peças do jogo; ferramentas |
| `planta.py`, `relevo.py`, `cores_simples.py`, `exporta.py` | UV, relevo, cor provisória, gravação |
| `poses.py`, `medir.py`, `provas.py` | poses de prova e assentar da capa; medidas; imagens em `renders/` |

Com tudo por calcular demora uns 10 minutos; com a base humana já em cache, uns 5. A pasta de trabalho é a variável `CACADOR_TRAB` ou a pasta temporária do sistema.

## Peças
| Peça da ficha | Objetos no código | Técnica | Ossos |
|---|---|---|---|
| cara e pescoço | `cara`, `olho_*`, `sobrancelha_*` | redução da cabeça do desenho; sai a pele que a máscara tapa | `Head`, `Neck` |
| meia máscara | `mascara` | redução da forma fina | `Head` |
| capuz e gola | `capuz`, `capuz_ponta`, `capuz_gola` | redução; gola em linhas certas | `Head`, `Neck`, `Spine2`, `sec_capuz` |
| gibão com mangas | `gibao`, `gola_la`, `carcela` | uma malha soldada, sovacos fechados | coluna, `Shoulder`, `Arm`, `ForeArm`, `Hips`, `UpLeg` |
| peitoral e lâminas | `peitoral`, `peitoral_lamina_*` | redução | `Spine1`, `Spine2`; a lâmina de baixo também `Spine` e `Hips` |
| fechos do lado | `correia_lado_*`, `fivela_lado_*` | fita e aro | `Spine1`, rijos |
| cintos, fivelas, tira | `cinto_largo`, `cinto_estreito`, `fivela_*`, `cinto_tira` | anel assente na roupa, aro, fita | `Hips`; tira em `sec_tira` |
| língua e correia | `lingua`, `correia_capa`, `fivela_capa` | redução e fita | os da manga que está por baixo; correia em `Spine1`, `Spine2` |
| broche | `broche_aro`, `broche_placa`, `broche_luz` | polígonos | `Spine2`, rijo |
| ombreira direita | `ombreira_0` a `_2`, `correia_ombreira`, cravos | redução | `RightShoulder`, `sec_ombro_D`, `RightArm` |
| capa | `capa_fora`, `capa_dentro`, `capa_beira` | pano simulado, acertado às larguras da ficha; duas folhas | `Spine2`, `sec_capa_*` |
| marca | `marca_vivo`, `marca_luz` | chapa saliente 6 mm sobre a capa | `Spine2`, rija |
| luvas | `luva_E`, `luva_D` | redução, 5 dedos | mãos e dedos |
| braçal, punho | `bracal`, `correia_bracal_*`, `fivela_bracal_*`, `punho` | redução, fitas | `LeftForeArm`; `RightForeArm`, rijos |
| calças, coxotes | `calca_*`, `coxote_*` | redução; debaixo da aba seguem a aba | `Hips`, `UpLeg`, `Leg` |
| botas | `bota_*`, `bota_dobra_*`, `bota_correia_*`, `bota_fivela_*` | forma própria de 0,300; fita; aro | `Leg`, `Foot`, `ToeBase` |

No ficheiro tudo isto é uma malha, `cacador`, com um material opaco e um esqueleto de 62 ossos (52 Mixamo e 10 `sec_*`), em T-pose.

## Números
| Medida | Ficha | Cheia | Leve |
|---|---|---|---|
| Triângulos | 17 800 / 6000 | 17 653 | 5773 |
| Ossos; influências | 62; 4 | 62; 4 | 62; 4 |
| Altura (m) | 1,90 ± 0,02 | 1,902 | 1,900 |
| Bota: comprimento (m) | 0,300 | 0,303 | 0,303 |
| Capuz: largura (m); folga máxima ao crânio (mm) | 0,215; 30 | 0,212; 29 | 0,208; 29 |
| Capa: largura a z 1,60 / 1,45 / 1,14 / 0,55 / 0,34 (m) | 0,32 / 0,33 / 0,24 / 0,30 / 0,33 | 0,312 / 0,329 / 0,242 / 0,298 / 0,327 | 0,311 / 0,326 / 0,243 / 0,298 / 0,327 |
| Folga da capa em descanso (mm) | 12 | 13,6 | **7,0** |
| Folga da capa: corrida, calcanhar alto, esq. / dir. (mm) | -5 | 1,4 / 0,9 | -0,6 / 8,7 |
| corrida, impulso | -5 | -0,9 | 0,3 |
| agachado | -5 | 49 | 54 |
| rolar, três quadros | -5 | -1,7 | -1,9 |
| Ombreira atravessa gola / capa: braço a 0° (mm) | 3 | 0,0 / 0,0 | 0,0 / 0,0 |
| a 90° | 3 | 0,0 / 0,7 | 0,0 / 0,0 |
| a 140° | 3 | 0,2 / 2,7 | 0,2 / 0,6 |
| a puxar o arco | 3 | 0,0 / **3,7** | **11,6** / 0,5 |
| Mão fechada em Ø 30 mm: entra (mm) | 3 | 2,1 | 1,4 |
| Armas paradas à capa: arco / adagas / besta / armadilhas (mm) | 20 | **7 / 5 / 5** / 178 | **9 / 2 / 5** / 175 |
| Armas a correr: a mais perto da capa (mm) | 20 | 54 | 54 |

Folga menor que zero é capa dentro da roupa. A negrito, o que falha.

**Triângulos por encaixe (cheia / leve):** corpo 3210 / 1079; peito 6160 / 1921; capa 2389 / 825; braços 3242 / 1116; pernas 1082 / 414; pés 1570 / 418. Dentro deles: gibão 2841 / 789, capuz e gola 1572 / 504, ombreira com correia 957 / 337, luvas 2400 / 900.

**`estudio/inspecionar_glb.py`:** `"problemas": []` na cheia e na leve.

## O que difere da ficha, e porquê
1. **Ombreira, lâmina de cima:** a ponta que entra na gola segue a clavícula e só a de fora segue `sec_ombro_D`. Toda rija, subia uns 27 mm com o braço caído e furava a gola.
2. **Gola do capuz:** o alto roda com a cabeça, e a aba sobre os ombros fica com o tronco. Com tudo no tronco, o queixo e o capuz furavam-na a virar 50°.
3. **`sec_capa_M` a rolar:** usei até 30° para dentro (a ficha diz 5°). Com 5° a capa fazia um bico na cintura. Nas outras poses fica dentro dos 5°.
4. **Língua:** segue a lã da manga que tem por baixo, para não a atravessar quando o braço desce.

## Simplificações
- Rugas, costuras, ramos lavrados e gomos finos estão no relevo, não na malha.
- Na leve, as sobrancelhas, os cravos, e as fivelas do braçal e das botas não são malha; só as sobrancelhas estão pintadas.
- A costura ao meio da capa e os pontos à volta das peças ficam para a pintura.

## O que ficou fraco
- **Armas a menos de 20 mm da capa** com ele parado (arco, adagas, besta).
- **A puxar o arco, na leve,** a ombreira entra 11,6 mm na gola; na cheia entra 3,7 mm na capa.
- **Folga da capa na leve em descanso:** 7 mm, abaixo dos 12 pedidos.
- **Abertura da capa:** no desenho as pontas enrolam e abrem mais; aqui são mais direitas. Em cima há mais pregas do que no desenho.
- **Cara** mais nova e lisa do que no desenho; de lado vê-se uma pequena fresta escura entre o nariz e a máscara.
- **Ombro esquerdo** com a mão na anca: contorno um pouco anguloso. Cano da bota com relevo aos quadrados.
- **Gola ao olhar para cima:** estica e parece um tubo.

## Como usar
- **Godot:** importar o `.glb`; em Skeleton3D, Retarget com um BoneMap `SkeletonProfileHumanoid` (reconhece os nomes Mixamo). Os `sec_*` ficam de fora do mapa. Luz: `emission_energy_multiplier` 0,7 parado, 1,3 no golpe, 0 na morte.
- **Unity:** importar o `.fbx`; Rig, Animation Type `Humanoid`. Nos `sec_*`, usar o que as ações trouxerem ou uma mola por cima. O FBX não leva a emissão ligada com a força certa: confirmar o mapa e a intensidade no material.
- **Mixamo:** enviar o `.fbx`; os ossos já têm os nomes. Os `sec_*` podem perder-se nas animações descarregadas, e a capa fica então rija.
- **Web (three.js):** `GLTFLoader`; `material.emissiveIntensity` controla a luz.
- **Capa em movimento:** `poses.pano(e)` procura os ângulos dos `sec_capa_*` para qualquer pose. Serve para gravar as ações.

## Dúvidas para o Designer
1. Aceita as quatro diferenças de cima? A terceira muda um limite da tabela da secção 5.
2. Com as caixas nos sítios da secção 8, o arco, as adagas e a besta ficam a menos de 20 mm da capa na pose parada (números acima). Chegar as armas 20 mm para fora resolve?
