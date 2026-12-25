# Dórdia Salgueiro: licenças das texturas

Só entra textura CC0 do Poly Haven ou gerada por código no estúdio. Nada de marca, logotipo ou produto reconhecível.
Das fotos do Poly Haven usa-se apenas a **irregularidade em cinza** (arquivo `_diff_1k.jpg`), somada ao desenho feito por código; os
originais ficam em `estudio/vendor/texturas/polyhaven/` (fora do git) e `estudio/texturas.py: baixar()` os busca de novo. Sem rede, a
pintura sai só com o código, sem quebrar.

| Textura (arquivo) | Fonte | Link | Licença | Data | Onde foi usada |
|---|---|---|---|---|---|
| Hessian 230 (`hessian_230_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `linho`: véu, beira e avesso |
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `burel`: vestido, mangas, gola |
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `couro`: cinto, sapatos e tiras |
| Tafetá de fio de roca, listras, vincos, pó, pingos de cera, cabelo | gerada pelo estúdio | `dordia-salgueiro/materiais.py` | CC0 (do estúdio) | 2026-12-25 | `linho`, `burel`, `cera`, `cabelo` |
| Pele, olho e mão | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-25 | `pele`, `olhos` |
| Barro, cera, chama, tabuinhas, cordel e matraca | gerada pelo estúdio | `dordia-salgueiro/props.py` | CC0 (do estúdio) | 2026-12-24 | `barro`, `cera`, `chama`, `madeira`, `linho__cordel` |

Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
Imagens finais: `dordia-salgueiro*_cor`, `_normal`, `_orm`, `_emissao`, `_rugosidade`, `_metal`, embutidas no `.glb` e nos `.fbx`.
