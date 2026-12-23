# Pero Anes: licenças das texturas

Só entra textura CC0 do Poly Haven ou gerada por código no estúdio. Nada de marca, logotipo ou produto reconhecível.
Das fotos do Poly Haven usa-se apenas a **irregularidade em cinza** (arquivo `_diff_1k.jpg`), somada à trama desenhada por
código; os originais ficam em `estudio/vendor/texturas/polyhaven/` (fora do git) e `estudio/texturas.py: baixar()` os busca
de novo. Sem rede, a pintura sai só com o código, sem quebrar.

| Textura (arquivo) | Fonte | Link | Licença | Data | Onde foi usada |
|---|---|---|---|---|---|
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `barro`: remendo do joelho |
| Hessian 230 (`hessian_230_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `linho`, `touca`: camisa, touca, cordões |
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `couro`: sapatos |
| Lã rala, lã aberta, caroço, ponto grosso | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `barro`, `calca`, remendos |
| Alecrim | gerada pelo estúdio | `props.py` e `pero-anes/materiais.py` | CC0 (do estúdio) | 2026-12-23 | `alecrim` e o pano por baixo |
| Pele, manchas de idade, olho, mão, barba e cabelo | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `pele`, `olhos`, `cabelo` |
| Couro cru do elo e dos capuzes | gerada pelo estúdio | `props.py` | CC0 (do estúdio) | 2026-12-23 | `couro__cru` |
| Madeira do cabo e do pírtigo | gerada pelo estúdio | `props.py` | CC0 (do estúdio) | 2026-12-23 | `madeira`, `madeira__pirtigo` |

Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
Imagens finais: `pero-anes*_cor`, `_normal`, `_orm`, `_rugosidade`, `_metal`, embutidas no `.glb` e nos `.fbx`.
