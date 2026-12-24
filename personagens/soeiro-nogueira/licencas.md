# Soeiro Nogueira: licenças das texturas

Só entra textura CC0 do Poly Haven ou gerada por código no estúdio. Nada de marca, logotipo ou produto reconhecível.
Das fotos do Poly Haven usa-se apenas a **irregularidade em cinza** (arquivo `_diff_1k.jpg`), somada ao desenho feito por código; os
originais ficam em `estudio/vendor/texturas/polyhaven/` (fora do git) e `estudio/texturas.py: baixar()` os busca de novo. Sem rede, a
pintura sai só com o código, sem quebrar.

| Textura (arquivo) | Fonte | Link | Licença | Data | Onde foi usada |
|---|---|---|---|---|---|
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `couro_cru`: capa e almofada; `couro`: botas, tiras e cinto |
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `pedra`: túnica e mangas |
| Hessian 230 (`hessian_230_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `pedra__gola`: gola |
| Couro cru, cal, corda torcida, feltro, barba | gerada pelo estúdio | `soeiro-nogueira/materiais.py` | CC0 (do estúdio) | 2026-12-24 | `couro_cru`, `couro__cal`, `corda`, `feltro`, `cabelo` |
| Lã aberta, pele, olho, mão e cabelo | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-24 | `feltro__calca`, `pele`, `olhos`, `cabelo` |
| Madeira da vara e pano de sinal | gerada pelo estúdio | `soeiro-nogueira/props.py` | CC0 (do estúdio) | 2026-12-24 | `madeira`, `tijolo` |

Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
Imagens finais: `soeiro-nogueira*_cor`, `_normal`, `_orm`, `_rugosidade`, `_metal`, embutidas no `.glb` e nos `.fbx`.
