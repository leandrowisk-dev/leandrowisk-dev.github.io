# Elvira Moreiras: licenças

Só entram dados CC0 ou imagens geradas por código no estúdio. Nada de marca, logótipo ou produto reconhecível.

| O quê | Fonte | Link | Licença | Data | Onde foi usado |
|---|---|---|---|---|---|
| Malha base do corpo, alvos de forma e pesos | MakeHuman, dados distribuídos com o MPFB2 (só lidos, nenhum código executado) | http://www.makehumancommunity.org/ | CC0 1.0 | 2026-12-25 | cabeça, mãos e corpo de medida |
| Caban (`caban_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `saia` (saia, corpete), `lenco` |
| Hessian 230 (`hessian_230_diff_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `avental` e barras; `linho`: mangas, gola, fita |
| Fabric Leather 02 (`fabric_leather_02_diff_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `couro`: sapatos |
| Sarja, pregas, barras de tear, bainhas, manchas, terra, laço do corpete, rodilha, giesta, vime, atilhos, cabelo | geradas pelo estúdio: `elvira-moreiras/materiais.py` | — | CC0 (do estúdio) | 2026-12-26 | todas as superfícies |
| Pau descascado do cabo (veio, nós, pegas) | gerado pelo estúdio: `elvira-moreiras/props.py` | — | CC0 (do estúdio) | 2026-12-24 | `madeira` |
| Pele, olhos, mãos, trama dos panos, couro | geradas pelo estúdio: `camponeses/comum/pintura.py` | — | CC0 (do estúdio) | 2026-12-26 | `pele`, `olhos`, `linho`, `couro` |
| Máscaras de tingir | geradas pelo estúdio: `elvira-moreiras/materiais.py mascara` | — | CC0 (do estúdio) | 2026-12-26 | `elvira-moreiras_mascara.png`, `elvira-moreiras_leve_mascara.png` |

Das fotos usa-se só a **irregularidade em cinza**, somada ao desenho feito por código, e só na versão cheia. Já estavam na pasta do estúdio desde 2026-12-21; nada de novo foi baixado.
Os originais ficam em `estudio/vendor/texturas/polyhaven/`, fora do git, e `estudio/texturas.py: baixar()` busca-os de novo; sem rede, a pintura sai só com o código.
Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets do site; a API não traz o campo por asset).
As imagens vão embutidas nos `.glb` e `.fbx`; as máscaras ficam ao lado.
