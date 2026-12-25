# Brás Carvalhal: licenças das texturas

Só entra textura CC0 do Poly Haven ou gerada por código no estúdio. Nada de marca, logotipo ou produto reconhecível.
Das fotos do Poly Haven usa-se apenas a **irregularidade em cinza** (arquivo `_diff_1k.jpg`), somada ao desenho feito por código; os
originais ficam em `estudio/vendor/texturas/polyhaven/` (fora do git) e `estudio/texturas.py: baixar()` os busca de novo. Sem rede, a
pintura sai só com o código, sem quebrar.

| Textura (arquivo) | Fonte | Link | Licença | Data | Onde foi usada |
|---|---|---|---|---|---|
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `tunica` |
| Hessian 230 (`hessian_230_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `linho`: gola, punhos |
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `avental`; `couro`: correias, sapatos |
| Vime, raios, pau de carvalho, manchas e rugas do avental, remendos, cola, serradura, cabelo, máscara de tingir | gerada pelo estúdio | `bras-carvalhal/materiais.py` | CC0 (do estúdio) | 2026-12-25 | `cesto`, `carvalho`, `avental`, `tunica`, `cabelo` |
| Riscos de medir e mancha da mão | gerada pelo estúdio | `bras-carvalhal/avental_mestre.py` | CC0 (do estúdio) | 2026-12-25 | `avental` |
| Calça, pele, olho, mão, barba | gerada pelo estúdio | `comum/pintura.py` | CC0 (do estúdio) | 2026-12-25 | `calca`, `pele`, `olhos` |

Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
Imagens finais: `bras-carvalhal*_cor`, `_normal`, `_orm`, `_rugosidade`, `_metal`, embutidas no `.glb` e nos `.fbx`; `bras-carvalhal*_mascara.png`, ao lado.
