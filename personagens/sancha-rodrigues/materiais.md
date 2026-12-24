# Sancha Rodrigues: materiais

Um material opaco, de duas faces, com três mapas: **cor**, **normal** (OpenGL, +Y) e **ORM** (vermelho = oclusão, verde = rugosidade,
azul = metal). Atlas de 2048 na cheia e 512 na leve. Malha, UV e pesos são os do modelo aprovado: conferidos vértice a vértice,
diferença 0. Fotos em `materiais.png` (pose parada, com os mesmos mapas do `.glb`); origem das texturas em `licencas.md`.

## Superfícies (medidas no mapa final da cheia; rugosidade = p5 / mediana / p95)
| Material | Peças | Textura | Escala | Rugosidade | Cor mediana |
|---|---|---|---|---|---|
| **`musgo`** | túnica, mangas | lã batida, tafetá, tingida em casa: tinta em nuvem, meada que varia, fibra que não pegou | fio de 1,6 mm | 0,92 / 0,95 / 0,97 | corpo #6E613D; saia #655936 |
| `musgo__avesso` | avesso da túnica e das mangas | o mesmo pano, sem sol | fio de 1,6 mm | 0,95 | #615738 |
| `musgo__remendo` | remendo da coxa e do cotovelo | outro pano, trama aberta, ponto à vista | fio de 2,6 mm | 0,96 | #826F48 |
| `terra` | calça | sarja justa; joelho ralo, puxões de silva | fio de 1,8 mm | 0,92 / 0,95 / 0,96 | #62533D |
| `linho` | gola, punhos, camisa, corda, fios | tafetá; corda torcida, meio encardido dos dedos | fio de 1,2 mm | 0,88 / 0,91 / 0,93 | #9D9174; corda #B8A887 |
| **`madeira`** | arco, flechas | cerne avermelhado na barriga, alburno claro nas costas, dois nós, falha de casca | veio de 3 mm | 0,44 / 0,58 / 0,67 | arco #8B5933 |
| `couro` | aljava, cinto, sapatos, pega, braçadeira | grão, vergas, riscos de silva; boca da aljava lustrada | grão de 0,6 a 2 mm | 0,53 / 0,66 / 0,81 | #59422E |
| `pena` | pena de garça, penas das flechas | barbas a 35°, raque clara | barba de 1,35 mm | 0,58 / 0,61 | #A9A291 |
| **`cabelo`** | cabelo, trança, sobrancelha | fio que nasce na risca, cruza a cabeça e entra na trança | mecha de 1,9 e 5 mm | 0,61 / 0,66 / 0,69 | cabelo #8D6234; trança #634220 |
| `pele`, `olhos` | rosto, mãos | poro, sarda leve, nuca queimada | poro de ~1 mm | 0,59; 0,26 | #B18364 |

Densidade na cheia, em pontos por mm: rosto 1,7, mãos 1,2, cabelo 1,1, túnica e aljava 0,9, calça 0,6.

## O que conta história
- **Túnica:** deixou de ser um verde só. Ombros e alto das costas desbotados para a palha, fundo das dobras escuro, barra puída e encardida.
- **Lado da corda:** peito esquerdo ralo onde a corda roça; braçadeira com a risca lisa. **Lado da aljava:** anca direita escura e lustrada,
  com o pano ralo em volta.
- **Cabelo:** a risca mostra a pele, a raiz é escura dos dois lados, o fio corre até a nuca e segue cada perna da trança; ponta queimada de sol.
- **Rosto:** pouco sol, vinco do nariz quase apagado, lábio com cor, sobrancelha fina: lê como mulher nas duas versões.

## Diferenças do design
- Verde mais baixo e mais pardo que #7A7340 no meio do pano; o desbotado e a crista é que chegam a ele. O render puxava para o verde-limão.
- Cobre menos laranja (#8E6334 em vez de #A8743A), longe do ruivo dos Gil. Pele 3 graus mais amarela.
- **Madeira do arco:** olmo, como no `design.md` e no `props.md`. Pintei cerne e alburno.
  O nome fica para a direção decidir.
- Pena em cinza morno: o neutro azulava na luz da cena.

## A leve não é a cheia reduzida
Pintada de novo a 512, a partir da malha leve: sem fio, sarda nem barba de pena; mecha, risca e veio mais largos; o ponto do remendo vira alinhavo.

## Tamanhos (KB)
| Arquivo | Antes | Com o material final |
|---|---|---|
| `sancha-rodrigues.glb` | 2111 | 4175 |
| `sancha-rodrigues.fbx` | 6183 | 3970 |
| `sancha-rodrigues_mixamo.fbx` | 6154 | 3941 |
| `sancha-rodrigues_leve.glb` | 454 | 584 |
| `sancha-rodrigues_leve.fbx` | 703 | 572 |

Ainda sem as ações, que somam o seu próprio peso.

## Reaplicar ou trocar
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base    sancha-rodrigues cheia   # campos por ponto e oclusão (uma vez por malha)
python3 personagens/camponeses/comum/materiais.py pintar  sancha-rodrigues cheia   # grava as cinco imagens
python3 personagens/camponeses/comum/materiais.py aplicar sancha-rodrigues cheia   # .glb, .fbx e _mixamo.fbx (se já há ações, só troca imagem)
python3 personagens/camponeses/comum/materiais.py trocar  <pasta de mapas> <arquivo .glb ou .fbx> ...
```
O mesmo com `leve`. `MAT_TRABALHO` muda a pasta de trabalho. Onde cada coisa vai: `sancha-rodrigues/materiais.py`; as receitas, em `comum/pintura.py`.
No Unity, use `_metal.png` (metal no RGB, lisura no alfa) com o `.fbx`; Godot e web leem o ORM do `.glb` direto.

## Limites
- A borda branca na boca da aljava não aparece mais: conferida de dois lados, a boca é toda couro.
  Não achei branco no mapa; na foto avulsa devia ser a luz rasante na quina. O mesmo vale para a bolsa do Afonso.
- Na leve, o remendo da coxa afunda na prega; o mesmo retalho está pintado na túnica por baixo.
