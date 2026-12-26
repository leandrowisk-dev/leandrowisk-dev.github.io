# Garcia Barreiro: licenças

Só entram dados CC0 ou imagens geradas por código no estúdio. Nada de marca, logótipo ou produto reconhecível.

| O quê | Fonte | Link | Licença | Data | Onde foi usado |
|---|---|---|---|---|---|
| Malha base do corpo, alvos de forma e pesos | MakeHuman, dados distribuídos com o MPFB2 (só lidos, nenhum código executado) | http://www.makehumancommunity.org/ | CC0 1.0 | 2026-12-26 | cabeça, mãos e corpo de medida |
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `faixa`, `burel` (calça) |
| Hessian 230 (`hessian_230_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `gibao`, `linho` (touca, gola, laços) |
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `couro`: sapatos |
| Costuras, almofadas, remendos, encardido, barro, ourela, ferro martelado, mossas, ferrugem | geradas pelo estúdio: `garcia-barreiro/materiais.py` | — | CC0 (do estúdio) | 2026-12-26 | todas as superfícies |
| Freixo da haste e alvado (veio, pegas, anéis queimados) | gerado pelo estúdio: `garcia-barreiro/props.py`, retocado em `materiais.py` | — | CC0 (do estúdio) | 2026-12-26 | `freixo`, `ferro` do chuço |
| Pele, olhos, mãos, trama dos panos, couro | geradas pelo estúdio: `camponeses/comum/pintura.py` | — | CC0 (do estúdio) | 2026-12-26 | `pele`, `olhos`, `linho`, `couro` |
| Máscaras de tingir | geradas pelo estúdio: `garcia-barreiro/materiais.py mascara` | — | CC0 (do estúdio) | 2026-12-26 | `garcia-barreiro_mascara.png`, `garcia-barreiro_leve_mascara.png` |

Das fotos usa-se só a **irregularidade em cinza**, somada ao desenho feito por código, e só na versão cheia. Já estavam na pasta do estúdio desde 2026-12-21; nada de novo foi baixado.
Os originais ficam em `estudio/vendor/texturas/polyhaven/`, fora do git, e `estudio/texturas.py: baixar()` busca-os de novo; sem rede, a pintura sai só com o código.
Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
As imagens vão embutidas nos `.glb` e `.fbx`; as máscaras ficam ao lado.
