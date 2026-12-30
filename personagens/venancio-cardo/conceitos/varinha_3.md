# Varinha do Venâncio, refeita: conceito

**Escolhida a A, já modelada** (ver "O modelo do jogo"). Desenho: `varinha_3.jpg`. Código: `varinha_3.py`. O pedido: uma varinha que pareça uma varinha de verdade e se segure como tal. As ações ainda são as antigas.

| | A. Osso fino | B. Madeira negra |
|---|---|---|
| **Comprimento** | 0,365 m | 0,364 m |
| **Punho** | 0,10 m, Ø 0,022; topo Ø 0,025 | 0,10 m, Ø 0,023 |
| **Haste** | Ø 0,016 a 0,003, três lados moles, arco de 3 mm | Ø 0,015 a 0,003, seis faces |
| **Matéria** | um osso de asa, cinzento-pardo, poros e manchas, mais escuro para a ponta | teixo quase preto, polido onde a mão passa |
| **Trabalho** | punho com os traços curtos da escrita dele; dois cordões | punho torneado com caneluras; um anel de osso, embutido e rente |
| **Luz verde-água** | ponta, uma linha de cada lado com barbas curtas, como uma pena | ponta, uma linha em três das seis faces, quatro golpes de contagem |
| **Largura no jogo** | punho 2 px, haste 1 px | igual |

Sem bola, garra, hélice nem nada pendurado. A escrita não é alfabeto nenhum.

## Família e diferenças
- **Dele:** a cor do osso do cajado, os traços do livro e a mesma luz.
- **Da Bruxa:** a dela é castanha, de galho torto, com chama. As dele são direitas e frias, com luz e sem chama.

## A pega (igual nas duas)
Parte da pega aprovada na Bruxa e foi refeita por contato com a malha da mão dele, que é nua e cerca de 3% maior. Dobras em graus, da raiz para a ponta:

| Dedo | 1 | 2 | 3 |
|---|---|---|---|
| Indicador | 5 | 5 | 5 |
| Médio | 20 | 30 | 48 |
| Anelar | 82 | 87 | 36 |
| Mindinho | 88 | 45 | 15 |
| Polegar | oposição 12, abre 35 | 0 | 0 |

| | Guarda | A lançar |
|---|---|---|
| **Desvio varinha-antebraço** | 11° | 12° |
| Dobra do punho | 22° | 22° |
| Dobra do cotovelo | 90° | 25° |
| Mão abaixo do ombro | 170 mm | 94 mm |
| Ponta para cima | 25° | 9° |

Indicador, médio, anelar e polegar tocam a madeira a 1 mm ou menos. O mindinho fica a 3 mm. A palma afunda até 3 mm no punho, como carne apertada: no modelo, confirmar que não aparece.

**Manga e capuz:** o braço direito dele é nu, só com a braçadeira. A lançar, vista de frente, de costas e de trás pela esquerda (135°), a varinha fica sempre à vista: nem o capuz nem a manga esquerda a tapam. Conferido só com a armadura base; faltam as outras.

## Lê-se em pequeno?
Sozinha, mal: a 64 px ficam a ponta acesa e o risco verde, como na da Bruxa. Fora da mão veem-se 12 a 20 px de comprimento, conforme o lado. A atual lia-se melhor em miniatura, por ter a cabeça larga: é o preço de parecer varinha de verdade. O risco no ar passa a ser efeito obrigatório do jogo.
- **A:** o maior risco é passar por madeira velha. No modelo, manter os poros e o cinzento, sem amarelo.
- **B:** o maior risco é a haste sumir em chão escuro. Quem a salva são o anel claro e a linha acesa.

## Decisão
**O usuário escolheu a A, Osso fino.** (A minha recomendação tinha sido a B; fica só como registo.)

## O modelo do jogo
`kits/glb/arma_varinha_t1.glb` (2 832 triângulos, 1024) e `kits/glb_leve/arma_varinha_t1.glb` (816, 512), de `kits/varinha.py`. Prova ao lado do desenho: `varinha_3_modelo.jpg`.
Mudou de propósito em relação ao desenho: haste mais clara no meio, para se ler como osso; punho e ranhuras escuros; topo com dois lombos e um rego, como a cabeça de um osso, na mesma largura.
As barbas da linha acesa ficaram mais discretas do que no desenho. O `.glb` já leva o encaixe novo: o Animador só mexe na mão e no braço.

## O que muda em `wand_1` e `wand_2`
- **Tempos:** nada. O tiro continua a 0,12 s, a máscara, a mistura e a cadeia 1-2-1-2 são as mesmas.
- **Varinha na palma:** `NA_PALMA` passa de 42 para 57 graus, com mais 6 graus para dentro da palma. No `.glb` está feito; falta em `acoes_novas.py`. No osso `mixamorig:RightHand` o rumo é (-0,098; 0,835; 0,542) e o meio do punho fica em (-0,032; 0,104; 0,010) m.
- **`DESVIO`:** de 18 para 12 graus. O punho dobra 22 em vez de 30.
- **Dedos:** os da tabela acima (`PEGA` em `varinha_3.py`; quem os aplica é `Q.empunha`), nas duas ações e nos três `*_light-loop`. Em `hit`, `dash`, `death` e `turn_*` tocam-se por cima, como hoje.
- **Ponto do tiro:** de (-0,034; 0,403; 0,361) para (-0,061; 0,348; 0,168) m no mesmo osso.
- **`wand_1`:** a pose de lançar da folha é a dela, no braço aberto. Basta refazer punho e mão.
- **`wand_2`:** mesma estocada; não a testei nesta folha. Rever a mão no recuo, porque a ponta passa mais perto do peito.
- **Guarda:** a mão desce cerca de 13 cm e o cotovelo abre de 120 para 90 graus. Se o animador preferir a guarda atual, a pega serve na mesma.
- **Conferir de novo:** folgas às peças de todos os kits, e a morte: sem os ganchos, a varinha pousa direita no chão.

O rasto verde e as poses da folha são só de prova. Tudo gerado por código do estúdio, CC0; nenhuma imagem baixada. O corpo é o `.glb` do próprio estúdio.
