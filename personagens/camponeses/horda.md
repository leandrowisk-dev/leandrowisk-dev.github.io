# Versão de horda

`<slug>_horda.glb`, ao lado do `_leve.glb`: para multidões de 40 a 60, vistas a 14 m. De perto e nas elites, use a leve ou a cheia.

![leve x horda](horda.jpg)

| Figura | Triângulos | Vértices | Ossos por vértice | KB | Leve (tri / vért. / KB) |
|---|---|---|---|---|---|
| Arqueira, [`sancha-rodrigues`](../sancha-rodrigues/) | 1 437 | 1 623 | 2 | 728 | 4 985 / 5 922 / 1 007 |
| Malhador, [`pero-anes`](../pero-anes/) | 1 318 | 1 368 | 2 | 848 | 4 983 / 5 547 / 1 130 |
| Pastor, [`afonso-pires`](../afonso-pires/) | 1 489 | 1 784 | 2 | 821 | 4 983 / 5 577 / 988 |
| Forcado, [`martim-peres`](../martim-peres/) | 1 348 | 1 516 | 2 | 897 | 4 983 / 5 441 / 1 118 |

Limites: 1 500 triângulos, 2 300 vértices, 2 ossos. Uma malha, um material opaco de duas faces, três imagens de 512 (cor, ORM, relevo).
Esqueleto, pose de repouso e ações são cópia exata dos do leve: `conferir` compara valor a valor e a diferença é zero.

## Refazer
```
python3 personagens/camponeses/horda.py arqueira      # ou malhador, pastor, forcado (uns 20 s cada)
python3 personagens/camponeses/horda.py conferir      # números, comparação com o leve e o que mais estica
THREE_DIR=<pasta do three> python3 personagens/camponeses/prova_horda.py      # horda.jpg
```
Se o `_leve.glb` mudar de malha, `horda.py` para e avisa: os números das peças têm de ser revistos. Se só mudarem as ações, basta correr de novo.

## Como é feita
- **Malha nova, não redução.** Roupa, braços, pernas, sapatos e cabeça são tubos de anéis: cada anel é medido no leve por raios e posto onde a peça dobra. `horda_base.py` tem as ferramentas, `horda.py` a lista de peças de cada um.
- **Pesos:** para cada vértice escolhe-se o par de ossos que melhor repete, em todas as ações, o caminho que o ponto faz no leve.
- **Textura:** cor, ORM e relevo projetados do leve para um retalho novo. A rugosidade tem mínimo de 0,6, para as faces largas não piscarem.
- **À mão:** mãos (luva com polegar), todas as armas, chapéu, capuz e cabeças.

| | Arma | Cabeça |
|---|---|---|
| Arqueira | arco de 4 lados, uma vez e meia mais grosso; corda em prisma de 1 cm, mais clara | rosto e cabelo numa forma só; trança de 4 lados |
| Malhador | cabo e pírtigo mais grossos; o elo tem uma ponta presa em cada pau e não se solta | touca redonda e nariz no vértice da frente |
| Pastor | duas cordas em prisma, malhete em folha, pedra à parte | capuz de 11 colunas, sem o bico de trás |
| Forcado | cabo de 5 lados e três dentes | aba de 12 lados, copa à parte |

Só a capa e a correia do Pastor vêm de redução automática, peça a peça.

## Limites conhecidos
- Saias sem racha: a roupa é um tubo fechado e o pano estica onde o leve abre. Pior caso na `death` da Arqueira (quadros 23 a 25), de joelhos.
- `death` do Malhador, sentado (quadro 54): a coxa aparece num canto da camisa, visto de trás.
- Os dedos não se separam; na Arqueira, a mão que puxa a corda é um punho.
- Uma folha só, sem forro: por dentro da capa vê-se a cor de fora. O material tem de ficar de duas faces.
- Provado em three.js. No Godot ainda não.
