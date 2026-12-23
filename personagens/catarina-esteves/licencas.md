# Catarina Esteves: licenças das texturas

Só entra textura CC0 do Poly Haven ou gerada por código no estúdio. Nada de marca, logotipo ou produto reconhecível.
Das fotos do Poly Haven usa-se apenas a **irregularidade em cinza** (arquivo `_diff_1k.jpg`), somada à trama desenhada por
código; os originais ficam em `estudio/vendor/texturas/polyhaven/` (fora do git) e `estudio/texturas.py: baixar()` os busca
de novo. Sem rede, a pintura sai só com o código, sem quebrar.

| Textura (arquivo) | Fonte | Link | Licença | Data | Onde foi usada |
|---|---|---|---|---|---|
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `mostarda`: manto |
| Hessian 230 (`hessian_230_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `linho`: lenço, gola, faixa, anágua, meias |
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `couro`: sapatos |
| Lã aberta, lã encharcada, linha da água, respingos | gerada pelo estúdio | `catarina-esteves/materiais.py` e `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `aveia`, `molhada`, remendo |
| Pele, olho, mão e cabelo | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `pele`, `olhos`, `cabelo` |
| Madeira lavada do batedor | gerada pelo estúdio | `props.py` | CC0 (do estúdio) | 2026-12-23 | `madeira` |
| Fio torcido do cordel | gerada pelo estúdio | `props.py` | CC0 (do estúdio) | 2026-12-23 | `linho__cordel` |

Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
Imagens finais: `catarina-esteves*_cor`, `_normal`, `_orm`, `_rugosidade`, `_metal`, embutidas no `.glb` e nos `.fbx`.
