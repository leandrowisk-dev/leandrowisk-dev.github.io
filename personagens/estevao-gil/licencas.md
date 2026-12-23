# Estêvão Gil: licenças das texturas

Só entra textura CC0 do Poly Haven ou gerada por código no estúdio. Nada de marca, logotipo ou produto reconhecível.
Das fotos do Poly Haven usa-se apenas a **irregularidade em cinza** (arquivo `_diff_1k.jpg`), somada à trama desenhada por
código; os originais ficam em `estudio/vendor/texturas/polyhaven/` (fora do git) e `estudio/texturas.py: baixar()` os busca
de novo. Sem rede, a pintura sai só com o código, sem quebrar.

| Textura (arquivo) | Fonte | Link | Licença | Data | Onde foi usada |
|---|---|---|---|---|---|
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `ruivo` e `ruivo__avesso`: túnica, mangas, rolos, remendo |
| Hessian 230 (`hessian_230_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `linho`: gola e punho da camisa, linha dos pontos |
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `couro` e `couro__camurca`: botas, tiras, cinto, beirada e forro do colete |
| Velo em mechas | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `velo`, `velo__mecha`: colete |
| Tafetá de lã grossa | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `castanho`: calça |
| Fio de cabelo | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `cabelo`: cabelo, barba, sobrancelha |
| Pele, olho e mão | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `pele`, `olhos` |
| Madeira, ferro forjado e aço (`props.py`) | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-23 | `madeira`, `madeira__carvalho`, `ferro__*`: machado, cunha, fivela |

Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
"Gerada pelo estúdio" = `personagens/camponeses/comum/pintura.py` e os pintores de arma em `props.py`. Imagens finais: `estevao-gil*_cor`, `_normal`, `_orm`,
`_rugosidade`, `_metal`, embutidas no `.glb` e nos `.fbx`.
