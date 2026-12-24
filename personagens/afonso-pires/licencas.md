# Afonso Pires: licenças das texturas

Só entra textura CC0 do Poly Haven ou gerada por código no estúdio. Nada de marca, logotipo ou produto reconhecível.
Das fotos do Poly Haven usa-se apenas a **irregularidade em cinza** (arquivo `_diff_1k.jpg`), somada à trama desenhada por
código; os originais ficam em `estudio/vendor/texturas/polyhaven/` (fora do git) e `estudio/texturas.py: baixar()` os busca
de novo. Sem rede, a pintura sai só com o código, sem quebrar.

| Textura (arquivo) | Fonte | Link | Licença | Data | Onde foi usada |
|---|---|---|---|---|---|
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `burel`: capa e capuz |
| Hessian 230 (`hessian_230_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `linho`: camisa e faixas |
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `couro`: correia, cinto, sapatos |
| Mescla da lã parda, sol, terra da barra, mato, calça de trama aberta | gerada pelo estúdio | `afonso-pires/materiais.py` e `comum/pintura.py` | CC0 (do estúdio) | 2026-12-24 | `burel`, `terra` |
| Pele, olho, mão, barba e cabelo | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-24 | `pele`, `olhos`, `cabelo` |
| Trança da funda, granito, couro da bolsa e da bainha, ferro do chocalho | gerada pelo estúdio | `props.py` | CC0 (do estúdio) | 2026-12-24 | `la`, `pedra`, `couro`, `ferro` |

Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
Imagens finais: `afonso-pires*_cor`, `_normal`, `_orm`, `_rugosidade`, `_metal`, embutidas no `.glb` e nos `.fbx`.
