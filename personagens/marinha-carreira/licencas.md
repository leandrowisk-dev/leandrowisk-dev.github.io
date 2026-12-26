# Marinha Carreira: licenças

Só entram dados CC0 ou imagens geradas por código no estúdio. Nada de marca, logótipo ou produto reconhecível.

| O quê | Fonte | Link | Licença | Data | Onde foi usado |
|---|---|---|---|---|---|
| Malha base do corpo, alvos de forma e pesos | MakeHuman, dados distribuídos com o MPFB2 (só lidos, nenhum código executado) | http://www.makehumancommunity.org/ | CC0 1.0 | 2026-12-25 | cabeça, mãos e corpo de medida |
| Caban (`caban_cor_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/caban | CC0 1.0 | 2026-12-21 | `capinha`, `saia`, `calca` |
| Hessian 230 (`hessian_230_cor_1k.jpg`), colormass e Rico Cilliers | Poly Haven | https://polyhaven.com/a/hessian_230 | CC0 1.0 | 2026-12-21 | `linho`: mangas, gola, ataduras |
| Fabric Leather 02 (`fabric_leather_02_cor_1k.jpg`), Rob Tuytel | Poly Haven | https://polyhaven.com/a/fabric_leather_02 | CC0 1.0 | 2026-12-21 | `couro`: sapatos |
| Lã pisada, burel, pó da estrada, pregas, costuras, desgaste, ferro, cabelo | geradas pelo estúdio: `marinha-carreira/materiais.py` | — | CC0 (do estúdio) | 2026-12-25 | todas as superfícies |
| Pele, olho, mão e trama dos panos | geradas pelo estúdio: `camponeses/comum/pintura.py` | — | CC0 (do estúdio) | 2026-12-25 | `pele`, `olhos`, `linho`, `calca` |
| Canudo, correia e faca: desenho de nós, costuras, lacre e punho | gerados pelo estúdio: `marinha-carreira/props.py` | — | CC0 (do estúdio) | 2026-12-24 | `cana`, `couro`, `ferro` |
| Máscaras de tingir | geradas pelo estúdio: `modelo.py: mascara()` | — | CC0 (do estúdio) | 2026-12-25 | `marinha-carreira_mascara.png`, `marinha-carreira_leve_mascara.png` |

Das fotos usa-se só a **irregularidade em cinza** (arquivo `_cor_1k.jpg`), somada ao desenho feito por código. Os originais ficam em `estudio/vendor/texturas/polyhaven/`, fora do git, e
`estudio/texturas.py: baixar()` busca-os de novo; sem rede, a pintura sai só com o código, sem quebrar. Licença do Poly Haven: https://polyhaven.com/license (vale para todos os assets; a API não traz o campo por asset).
Imagens embutidas nos `.glb` e `.fbx`; as máscaras ficam ao lado.
