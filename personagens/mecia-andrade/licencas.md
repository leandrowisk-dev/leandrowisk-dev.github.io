# Mécia Andrade: licenças

Só entram dados CC0 ou imagens geradas por código no estúdio. Nada de marca, logótipo ou produto reconhecível.

| O quê | Fonte | Link | Licença | Data | Onde foi usado |
|---|---|---|---|---|---|
| Malha base do corpo, alvos de forma e pesos | MakeHuman, dados distribuídos com o MPFB2 (só lidos, nenhum código executado) | http://www.makehumancommunity.org/ | CC0 1.0 | 2026-12-26 | cabeça, mãos, antebraços e corpo de medida |
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `castanha`: vestido, mangas, rolos |
| Hessian 230 (`hessian_230_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `linho`: faixa, touca, debrum, meias |
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `couro`: cinto, sapatos |
| Dobras, joelho puído, pó, costuras, nódoas de erva, vincos da faixa, franzido da touca, molhos, cordéis, colheres, cabelo | geradas pelo estúdio: `mecia-andrade/materiais.py` | — | CC0 (do estúdio) | 2026-12-26 | todas as superfícies |
| Pele, olhos, mãos, trama dos panos, couro | geradas pelo estúdio: `camponeses/comum/pintura.py`, retocadas em `mecia-andrade/materiais.py` | — | CC0 (do estúdio) | 2026-12-26 | `pele`, `olhos`, `linho`, `couro` |

Das fotos usa-se só a **irregularidade em cinza**, somada ao desenho feito por código, e só na versão cheia. Já estavam na pasta do estúdio desde 2026-12-21; nada de novo foi baixado.
Os originais ficam em `estudio/vendor/texturas/polyhaven/`, fora do git, e `estudio/texturas.py: baixar()` busca-os de novo; sem rede, a pintura sai só com o código.
Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
As imagens vão embutidas nos `.glb` e `.fbx`.
