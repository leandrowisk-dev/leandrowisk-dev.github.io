# Domingos Vasques: licenças das texturas

Só entra textura CC0 do Poly Haven ou gerada por código no estúdio. Nada de marca, logotipo ou produto reconhecível.
Das fotos do Poly Haven usa-se apenas a **irregularidade em cinza** (arquivo `_diff_1k.jpg`), somada à trama desenhada por
código; os originais ficam em `estudio/vendor/texturas/polyhaven/` (fora do git) e `estudio/texturas.py: baixar()` os busca
de novo. Sem rede, a pintura sai só com o código, sem quebrar.

| Textura (arquivo) | Fonte | Link | Licença | Data | Onde foi usada |
|---|---|---|---|---|---|
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `couro` e `couro__escuro`: avental, correias, reforço, sapatos |
| Hessian 230 (`hessian_230_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `linho`: camisa, gola, rolos, pontos |
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `fuligem`: touca |
| Vinco, queima, fagulha e lustro do avental | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `couro` |
| Camurça | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `couro__camurca`: beirada e avesso |
| Tafetá de lã grossa | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `fuligem__calca`: calça |
| Cerda e fio de cabelo | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `cabelo`: bigode, têmporas, sobrancelha |
| Pele, olho e mão | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `pele`, `olhos` |
| Madeira e ferro de forja (`props.py`) | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `madeira`, `ferro__*`: martelo, tenaz, ferradura |

Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
"Gerada pelo estúdio" = `personagens/camponeses/comum/pintura.py` e os pintores de ferramenta em `props.py`. Imagens finais: `domingos-vasques*_cor`, `_normal`, `_orm`,
`_rugosidade`, `_metal`, embutidas no `.glb` e nos `.fbx`.
