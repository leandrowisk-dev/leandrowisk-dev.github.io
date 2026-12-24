# Sancha Rodrigues: licenças das texturas

Só entra textura CC0 do Poly Haven ou gerada por código no estúdio. Nada de marca, logotipo ou produto reconhecível.
Das fotos do Poly Haven usa-se apenas a **irregularidade em cinza** (arquivo `_diff_1k.jpg`), somada à trama desenhada por
código; os originais ficam em `estudio/vendor/texturas/polyhaven/` (fora do git) e `estudio/texturas.py: baixar()` os busca
de novo. Sem rede, a pintura sai só com o código, sem quebrar.

| Textura (arquivo) | Fonte | Link | Licença | Data | Onde foi usada |
|---|---|---|---|---|---|
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `musgo`: túnica; `terra`: calça |
| Hessian 230 (`hessian_230_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `linho`: gola, punhos, camisa |
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `couro`: cinto, sapatos, braçadeira |
| Tinta de casa, desbotado, roçado da corda e da aljava, silva | gerada pelo estúdio | `sancha-rodrigues/materiais.py` e `comum/pintura.py` | CC0 (do estúdio) | 2026-12-24 | `musgo`, `terra` |
| Cabelo com risca, trança, pele, olho e mão | gerada pelo estúdio | `sancha-rodrigues/materiais.py` e `comum/pintura.py` | CC0 (do estúdio) | 2026-12-24 | `cabelo`, `pele`, `olhos` |
| Madeira do arco e das flechas, corda, couro da aljava, penas | gerada pelo estúdio | `props.py`; cerne e alburno em `sancha-rodrigues/materiais.py` | CC0 (do estúdio) | 2026-12-24 | `madeira`, `linho`, `couro`, `pena` |

Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
Imagens finais: `sancha-rodrigues*_cor`, `_normal`, `_orm`, `_rugosidade`, `_metal`, embutidas no `.glb` e nos `.fbx`.
