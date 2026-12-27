# Cavaleiro da Morte: modelo

Duas versões com a mesma silhueta e o mesmo esqueleto (52 ossos Mixamo + 12 `sec_*`, em T). Uma malha, um material opaco de duas faces, até 4 pesos por vértice.

| | cheia | leve |
|---|---|---|
| vestido (triângulos) | 17 649 | 5 882 |
| peças de base: peito, braços, pernas, pés | 1 670 / 1 846 / 1 709 / 696 | 539 / 580 / 511 / 248 |
| atlas | 2048 | 1024 |
| ficheiros | `cavaleiro-da-morte.glb`, `.fbx`, `pecas/` | `cavaleiro-da-morte_leve.glb`, `.fbx`, `pecas_leve/` |

`pecas*/`: `corpo` (sempre presente), `<encaixe>_t1` (armadura) e `<encaixe>_t0` (vazio) para `peito`, `bracos`, `pernas`, `pes`; `cabeca_t1` não tem base, vazia não mostra nada. A manta vai no `peito_t1`. Cada peça traz o esqueleto inteiro e a sua textura.

## Refazer

```bash
python3 personagens/cavaleiro-da-morte/modelo.py                                            # tudo, cerca de 30 min
python3 personagens/cavaleiro-da-morte/modelo.py --so peito --assa peito --exporta peito    # só uma peça, nas duas versões
python3 personagens/cavaleiro-da-morte/modelo.py --versao leve --exporta                    # só pintura e ficheiros
python3 personagens/cavaleiro-da-morte/provas_pintura.py comparacao vistas bases preview    # imagens de prova
```

| Encaixe | Ficheiro | Técnica |
|---|---|---|
| corpo, cabeca | `peca_corpo.py` | crânio cheio por redução guiada; crânio leve por pontos postos à mão; crina em mechas |
| peito, manta | `peca_peito.py` | chapas, costelas em lâmina; pano do conceito |
| bracos, pernas, pes | `peca_bracos.py`, `peca_pernas.py` | chapas, correias, luva; o lado direito é o espelho exato do esquerdo |
| `*_t0` | `peca_base.py` | malha, gibão e couro talhados sobre o corpo base |

**Formas finas:** não há ficheiros pesados. São as funções de distância do conceito (`conceitos/`); cada parte guarda a sua em `Parte.campo` e `relevo.py` passa-as para a normal, a quina e a oclusão. **UV:** `planta.py` (`LUGAR` tem o sítio de cada encaixe no atlas). **Intermédios:** pasta `$CAVALEIRO_TRAB`, fora do repositório.

## Pintura

Toda em **`tinta.py`**, por código e no espaço (posição em descanso): sem emendas entre ilhas, sem imagens baixadas. As receitas são as do desenho (`conceitos/cena.py`, `ferragem.py`). Depois de mexer: `modelo.py --exporta` (cerca de 2 min, não refaz relevo). Provas: `provas_pintura.py comparacao vistas bases preview`, dos ficheiros entregues e com a luz do desenho.

| Matéria | Função | O que leva | Escala |
|---|---|---|---|
| ferro, ferro_pardo | `ferro` | dois tons quase negros, tom por chapa, martelado, mossas, riscos em grupos, quina nua partida, ferrugem só onde a oclusão fecha; geada só no alto das ombreiras; nas pernas o gasto não sai da quina | martelado 4 cm; riscos 2 a 5 cm |
| osso, dente | `osso` | creme sujo, nódoas, veio, rachas ao comprido, poros em cachos, costura do focinho; dente amarelo com sulco escuro; avesso das costelas negro | poros 3 a 6 mm |
| manta | `manta` | sarja, desbotado, beira puída, pesponto falhado, buraco queimado, barra com geada e fiapos | fio 8 mm (cheia) |
| crina | `crina` | negra, fio a fio, cada mecha aberta em duas pontas; geada só no último quinto | 5 a 7 mm |
| malha | `malha` | argola de metal, vão preto; tamanho da argola em `relevo.PASSO` | 1,2 a 2,1 cm (cheia); 2,6 a 4,4 (leve) |
| couro | `couro` | rugas, gasto nas quinas, pesponto, pó nas botas | rugas 6 mm |
| brasa, negro | `brasa` | carvão rachado, pousado no fundo de cada órbita para se ver de frente a 42°; o lume passa para as paredes negras à volta e morre antes da beira | carvões 1,4 cm |

- **Sombra das costelas:** `_sombra_das_costelas` escurece o ferro até 4,5 cm por trás delas.
- **Dois lados iguais:** braços, pernas e pés usam a mesma imagem; aí só há desgaste miúdo.
- **Crina com metal 0,8:** é de propósito. Tira o espelho branco que a punha cinzenta; não corrigir para 0.
- **Avesso da manta:** é a mesma folha e a mesma imagem do direito. Para o escurecer mais é preciso outra folha: mais 800 triângulos na cheia (passa o teto) e 324 na leve.
- **O metal precisa de ambiente com claro e escuro** (sonda de reflexo ou céu). Sem isso o ferro fica chapado.
- As matérias por texel estão em `mascaras/<versão>/<peça>_ids.png`.

## Para o Animador

- **Cabeça** (somar 40% no pescoço e 60% na cabeça): baixar até 10°; levantar até 25°; virar até 40°, e acima de 30° levantar 8°; tombar até 12°.
- **Ombreiras** (`sec_ombro_*`): seguem o braço 35% e 80%; braço até 140°. Ao virar a cabeça acima de 25°, a do lado para onde vira desliza até 0,036 m para fora e 0,016 para baixo.
- **Crina** (`sec_crina_*`): acompanha a manta. Quando o pano vai para trás, a crina roda 75% disso, ou ele atravessa-a. Ao agachar muito, algumas pontas tocam no pano.
- Sem ossos extra em cotovelos e joelhos. As poses de prova estão em `poses.py`.

## Uso

Godot: importar o `.glb` com BoneMap `SkeletonProfileHumanoid`. Unity: `.fbx`, Rig = Humanoid. Mixamo: enviar o `.fbx`. Web: `GLTFLoader`. A brasa é emissão, com força 1,6 no material; a imagem já traz a de cada sítio. Para trocar uma peça, ligar a malha de `pecas*/` ao esqueleto do `corpo`.

## Inspetor

`python3 estudio/inspecionar_glb.py personagens/cavaleiro-da-morte [leve]`: `problemas: []` nas duas; 64 ossos, 4 influências, altura 2,14 m (o desenho pede 2,2 ±5%).
