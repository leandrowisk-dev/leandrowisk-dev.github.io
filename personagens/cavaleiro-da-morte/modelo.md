# Cavaleiro da Morte: modelo

Duas versões com a mesma silhueta e o mesmo esqueleto (52 ossos Mixamo + 12 `sec_*`, em T). Uma malha, um material opaco de duas faces, até 4 pesos por vértice.

| | cheia | leve |
|---|---|---|
| vestido (triângulos) | 17 961 | 5 873 |
| peças de base: peito, braços, pernas, pés | 1 670 / 1 846 / 1 709 / 696 | 539 / 580 / 511 / 248 |
| atlas | 2048 | 1024 |
| ficheiros | `cavaleiro-da-morte.glb`, `.fbx`, `pecas/` | `cavaleiro-da-morte_leve.glb`, `.fbx`, `pecas_leve/` |

`pecas*/`: `corpo` (sempre presente), `<encaixe>_t1` (armadura) e `<encaixe>_t0` (vazio) para `peito`, `bracos`, `pernas`, `pes`; `cabeca_t1` não tem base, vazia não mostra nada. A manta vai no `peito_t1`. Cada peça traz o esqueleto inteiro e a sua textura.

## Refazer

```bash
python3 personagens/cavaleiro-da-morte/modelo.py                                            # tudo, cerca de 30 min
python3 personagens/cavaleiro-da-morte/modelo.py --so peito --assa peito --exporta peito    # só uma peça, nas duas versões
python3 personagens/cavaleiro-da-morte/modelo.py --versao leve --exporta                    # só pintura e ficheiros
python3 personagens/cavaleiro-da-morte/provas.py folhas --so malhas bases                   # imagens de prova
```

| Encaixe | Ficheiro | Técnica |
|---|---|---|
| corpo, cabeca | `peca_corpo.py` | crânio cheio por redução guiada; crânio leve por pontos postos à mão; crina em mechas |
| peito, manta | `peca_peito.py` | chapas, costelas em lâmina; pano do conceito |
| bracos, pernas, pes | `peca_bracos.py`, `peca_pernas.py` | chapas, correias, luva; o lado direito é o espelho exato do esquerdo |
| `*_t0` | `peca_base.py` | malha, gibão e couro talhados sobre o corpo base |

**Formas finas:** não há ficheiros pesados. São as funções de distância do conceito (`conceitos/`); cada parte guarda a sua em `Parte.campo` e `relevo.py` passa-as para a normal, a quina e a oclusão. **UV:** `planta.py` (`LUGAR` tem o sítio de cada encaixe no atlas). **Intermédios:** pasta `$CAVALEIRO_TRAB`, fora do repositório.

## Para o Artista de materiais

A pintura entra só em **`tinta.py`, função `pinta(m, encaixe, versao)`**. Agora devolve cor lisa por matéria. `m` já traz, por texel: matéria, nome da peça, posição e normal em descanso, quina, avesso, oclusão, altura do desenho (argolas, fios, acolchoado) e coordenadas ao comprido (lista no topo do ficheiro). As mesmas matérias estão em imagem em `mascaras/<versão>/<peça>_ids.png` (ferro, ferro_pardo, osso, manta, crina, malha, couro, brasa, mais `negro` nas órbitas e `dente`). Depois de pintar: `modelo.py --exporta`. Braços, pernas e pés partilham a pintura dos dois lados: nada de marcas únicas aí.

## Para o Animador

- **Cabeça** (somar 40% no pescoço e 60% na cabeça): baixar até 10°; levantar até 25°; virar até 40°, e acima de 30° levantar 8°; tombar até 12°.
- **Ombreiras** (`sec_ombro_*`): seguem o braço 35% e 80%; braço até 140°. Ao virar a cabeça acima de 25°, a do lado para onde vira desliza até 0,036 m para fora e 0,016 para baixo.
- **Crina** (`sec_crina_*`): acompanha a manta. Quando o pano vai para trás, a crina roda 75% disso, ou ele atravessa-a. Ao agachar muito, algumas pontas tocam no pano.
- Sem ossos extra em cotovelos e joelhos. As poses de prova estão em `poses.py`.

## Uso

Godot: importar o `.glb` com BoneMap `SkeletonProfileHumanoid`. Unity: `.fbx`, Rig = Humanoid. Mixamo: enviar o `.fbx`. Web: `GLTFLoader`. A brasa é emissão, com força 1,6. Para trocar uma peça, ligar a malha de `pecas*/` ao esqueleto do `corpo`.

## Inspetor

`python3 estudio/inspecionar_glb.py personagens/cavaleiro-da-morte [leve]`: `problemas: []` nas duas; 64 ossos, 4 influências, altura 2,14 m (o desenho pede 2,2 ±5%).
