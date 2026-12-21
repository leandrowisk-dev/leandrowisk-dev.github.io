# Janaína Lume — Modelo 3D

Modelo low-poly de referência feito só com primitivas, em Blender (`bpy` 5.3.1, sem
interface), a partir de `design.json` e `design.md`.

- Script: `modelo.py` (rodar da raiz do repositório: `python3 personagens/janaina-lume/modelo.py`)
- Saídas: `janaina-lume.glb`, `preview.png` (3/4, colorido), `silhueta.png` (frente, preto chapado)
- Conferência: `python3 estudio/inspecionar_glb.py personagens/janaina-lume`

## Números do inspetor
| Item | Valor |
|---|---|
| Altura (caixa envolvente do inspetor) | 1,613 m (alvo 1,60 m, +0,8%; a altura real pelos vértices é 1,604 m: a caixa de objetos girados exagera um pouco) |
| Largura × profundidade | 0,862 m (de mão a mão) × 0,516 m |
| Malhas | 88 |
| Triângulos | 22 224 (limite 60 000) |
| Tamanho do `.glb` | 582,9 KB |
| Materiais | exatamente as 8 cores da paleta, com os mesmos nomes e hex |
| Problemas | `[]` |

## Medidas e pose
- Todas as alturas vêm de `marcos_altura_fracao_H` × H: cabeça do queixo (0,81H) ao
  topo (0,975H), olhos a 0,89H, ombros a 0,76H, chave a 0,70H, cinto a 0,58H, barra da
  capa a 0,31H, barra da calça a 0,12H, topo do tênis a 0,06H; cabelo chega a 1,0H.
- Larguras de `larguras_m`: ombros da capa 0,38 m, barra da capa com 0,52 m de diâmetro
  (deslocada 3 cm para +X e 2 cm para trás pelo vento) e o cacho mais externo saindo
  0,22 m além do contorno da cabeça (x máx. do cabelo = 0,345 m).
- Pose: braços em A a 25°. Tronco, cabeça, braços e tudo o que está preso neles
  inclinados 7° para a frente (−Y) em torno da cintura (`girar(...)`). Saia, pernas,
  cinto, lampião e bolsa não giram. A alça da bolsa liga as duas partes com
  `girar_ponto(...)`.

## Peças do design → objetos no modelo
| Peça (design.json) | Objeto(s) no modelo | Primitiva | Cor |
|---|---|---|---|
| cabeca | `cabeca` | esfera (raios 0,125 × 0,119 × 0,132) | pele |
| pescoco | `pescoco` | cilindro | pele |
| olhos | `olhos_E`, `olhos_D` | esferas achatadas (ovais verticais) | cabelo |
| sobrancelhas | `sobrancelhas_E`, `sobrancelhas_D` | caixas finas chanfradas, ponta interna mais baixa | cabelo |
| cabelo | `cabelo_calota`, `cabelo_nuca`, `cabelo_cacho_1..15`, `cabelo_franja` | esferas (calota, nuca, 15 cachos) + tronco de cone deitado (franja) | cabelo |
| camiseta_gola | `camiseta_gola` | cone truncado achatado em Y (trapézio branco no V) | branco_renda |
| capa_corpo | `capa_corpo`, `capa_corpo_ombros` | cone truncado elíptico + esfera achatada (ombros caídos) | capa_ambar |
| capa_saia | `capa_saia` | cone truncado com a barra deslocada para +X | capa_ambar |
| capa_gola | `capa_gola_E`, `capa_gola_D` | `fita` (caixas finas) em V aberto | capa_ambar |
| capa_capuz | `capa_capuz` | esfera achatada nas costas | capa_ambar |
| capa_mangas | `capa_mangas_E/D`, `capa_mangas_ombro_E/D` | segmento (tronco de cone) + esfera no ombro | capa_ambar |
| capa_punhos | `capa_punhos_E/D` | toro (raio do tubo 2,4 cm, mais grosso que a manga) | capa_ambar |
| capa_botoes | `capa_botoes_1..3` | esferas pequenas | ferro |
| antebracos | `antebracos_E/D` | cápsulas | pele |
| maos | `maos_E/D` | esferas achatadas | pele |
| cinto | `cinto` | toro achatado em Y | azul_mar |
| cinto_fivela | `cinto_fivela` | caixa chanfrada | ferro |
| calca | `calca_E/D`, `calca_barra_E/D` | segmentos + toros (barra dobrada) | azul_mar |
| canelas | `canelas_E/D` | cilindros | pele |
| tenis | `tenis_E/D` | caixas chanfradas | vermelho_farol |
| tenis_sola | `tenis_sola_E/D` | caixas baixas chanfradas, base em z = 0 | branco_renda |
| chave | `chave_anel`, `chave_haste`, `chave_dente_1`, `chave_dente_2` | toro + cilindro + 2 caixas (≈14 cm, de 1,06 a 1,20 m) | ferro |
| chave_cordao | `chave_cordao`, `chave_cordao_a_E/D`, `chave_cordao_b_E/D`, `chave_cordao_no_E/D` | toro no pescoço + segmentos em V (raio 7 mm) + esferas nas dobras | vermelho_farol |
| lenco_renda | `lenco_renda`, `lenco_renda_ponta_1`, `lenco_renda_ponta_2` | toro no pulso direito (−X) + 2 `fita`s sopradas para +X e para trás | branco_renda |
| lampiao | `lampiao_base`, `lampiao_globo`, `lampiao_tampa`, `lampiao_alca`, `lampiao_alca_gancho` | cilindro, esfera alongada, cone baixo, toro, segmento | latao / branco_renda / latao / ferro / ferro |
| bolsa | `bolsa`, `bolsa_aba`, `bolsa_aba_topo` | caixas chanfradas (22 × 8 × 18 cm) | azul_mar |
| bolsa_alca | `bolsa_alca_1..3` (ombro até o peito), `bolsa_alca_baixo_1..2` (peito até a bolsa) | `fita`s encadeadas | azul_mar |
| bolsa_bilhetes | `bolsa_bilhetes_1..3` | cilindros em leque | branco_renda |
| bolsa_pena | `bolsa_pena`, `bolsa_pena_haste` | tronco de cone achatado + segmento fino | branco_renda |

## Simplificações e decisões
- **Lampião sem brilho próprio:** o globo usa `branco_renda` sem emissão. O material é
  um só por cor da paleta, então a emissão faria a renda, a pena, os bilhetes, a gola e
  a sola brilharem junto. Também evitei criar um material fora da paleta.
- **Lampião e bolsa um pouco à frente** (azimutes −38° e 230° em volta da saia). Com os
  braços a 25°, os punhos dobrados ficam em z ≈ 0,86 m, bem na altura do quadril: o
  lampião a −25° e a bolsa a 215° batiam nas mangas. Por isso, na `silhueta.png`, o
  lampião aparece só como uma pequena saliência entre a saia e o braço esquerdo, e a
  bolsa como um volume entre a saia e o braço direito. A assimetria principal da vista
  de frente fica com a nuvem de cachos e a pena.
- **Lampião pendurado na vertical**, afastado ~6 cm da saia, preso ao cinto por um
  gancho de ferro (`lampiao_alca_gancho`). A alça sozinha não alcançava o cinto sem
  atravessar a saia em sino.
- **Bolsa inclinada ~14°**, acompanhando a inclinação da saia, para encostar na capa
  sem atravessá-la. O topo da bolsa fica ~6 cm abaixo do cinto.
- **Bilhetes** saem do topo da bolsa, por baixo da aba, abertos em leque e um pouco
  para fora. Ficaram visíveis de frente e de 3/4.
- **Alça da bolsa feita de 5 fitas retas** que acompanham a frente da capa: costas do
  ombro esquerdo, topo do ombro, frente do ombro, centro do peito (atrás da chave),
  fora do cinto e topo da bolsa. Cada trecho passa um pouco do ponto seguinte para
  fechar as dobras. Ela cruza por cima da gola da capa.
- **Chave 3,6 cm à frente do peito** para ficar à frente da gola branca, da alça e dos
  botões, como o design pede. Os dois trechos do cordão em V ficam parcialmente
  escondidos sob a gola da capa: o cordão aparece como um colar vermelho no pescoço e
  um "V" vermelho logo acima do anel da chave.
- **Gola em V** feita com duas `fita`s levantadas, e camiseta como um trapézio branco
  achatado. O pescoço e os ombros do corpo dela não foram modelados: ficam dentro da
  capa.
- **Cabelo:** 15 esferas de cacho de tamanhos diferentes formam um contorno ondulado.
  A nuvem principal sobe à medida que se afasta para +X e fica um pouco para trás (+Y).
  No lado −X há só três cachos pequenos colados à calota, para nunca ficar simétrico.
- **Sem sorriso**, que o design marca como opcional. A expressão vem das sobrancelhas
  (ponta interna mais baixa, determinada).
- **Botões** mantidos: a alça cruza o peito acima deles, então não colidem.
- Sobreposições que ficaram de propósito, porque são encaixes escondidos: o cordão
  entra no pescoço, o gancho entra no cinto, a canela entra no tênis, o antebraço entra
  na manga e na mão, o toro do lenço abraça o antebraço e os olhos e as sobrancelhas
  ficam semi-embutidos na cabeça.

## Dúvidas para o Designer
- **Lampião e bolsa na silhueta frontal:** com A-pose de 25°, os punhos dobrados ocupam
  a altura do quadril. Para o lampião aparecer bem fora do contorno da saia na
  `silhueta.png`, seria preciso abrir os braços para ~32° ou subir o lampião para o
  cinto. Mantive os 25° do design e puxei o lampião um pouco para a frente. Confirme se
  está bom assim.
- **Pontas do lenço "sopradas para +X":** como o lenço fica no pulso direito (−X),
  apontar para +X é apontar para o corpo. Interpretei como "para +X e para trás (+Y)",
  na direção do vento, e por isso as pontas aparecem melhor de perfil e de costas do
  que de frente.
