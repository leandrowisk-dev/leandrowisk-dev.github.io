# Egas Lamoso: licenças das texturas

Só entra textura CC0 do Poly Haven ou gerada por código no estúdio. Nada de marca, logotipo ou produto reconhecível.
Das fotos do Poly Haven usa-se apenas a **irregularidade em cinza** (arquivo `_diff_1k.jpg`), somada ao desenho feito por código; os
originais ficam em `estudio/vendor/texturas/polyhaven/` (fora do git) e `estudio/texturas.py: baixar()` os busca de novo. Sem rede, a
pintura sai só com o código, sem quebrar.

| Textura (arquivo) | Fonte | Link | Licença | Data | Onde foi usada |
|---|---|---|---|---|---|
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `vinho`, `forro`, `cota` |
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `cota__sapato` |
| Lã pisoada, pó e lama, costuras, cabelo e barba, granito da leve, cravos | gerada pelo estúdio | `egas-lamoso/materiais.py` | CC0 (do estúdio) | 2026-12-25 | `vinho`, `forro`, `cota`, `cabelo`, `pedra`, `ferro` |
| Pele, olho e mão | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-25 | `pele`, `olhos` |
| Estanho, madeira, ferro, granito e riscos de cinzel | gerada pelo estúdio | `egas-lamoso/props.py` | CC0 (do estúdio) | 2026-12-24 | `estanho`, `madeira`, `ferro`, `pedra` |

Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
Imagens finais: `egas-lamoso*_cor`, `_normal`, `_orm`, `_rugosidade`, `_metal`, embutidas no `.glb` e nos `.fbx`.
