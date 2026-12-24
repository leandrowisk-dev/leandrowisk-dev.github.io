# Equipamentos
**O que é.** Tudo o que se veste: 7 encaixes no corpo e 4 de joia.
**Para que serve.** Cada peça responde a uma pergunta só. Arma: como eu bato. Armadura: como eu aguento e me movo. Joia: o que une tudo.

## Decidido
1. **Encaixes:** arma, mão esquerda (só com arma de uma mão), cabeça, peito, braços, pernas, pés; dois anéis, amuleto e selo.
2. **Uma peça mostra no máximo 6 linhas,** nesta ordem: fixa, atributo, até 3 extras, poder. O elemento da arma vem dentro da fixa, com o ícone.
3. **Linha fixa:** vem da família. Valor por nível × nível da peça × sorte de 0,90 a 1,10.
4. **Extras:** o valor é `faixa × (0,6 + 0,2 × nível da peça)`, e a tela mostra a faixa. Cada encaixe só aceita alguns: ofensa em arma, cabeça e braços; defesa em peito, pernas e pés. A lista está em `pecas.json`.
5. **Raridade:**

| | Extras | Poder | Chance no vale | Tinta ao raspar, × nível |
|---|---|---|---|---|
| Simples | 0 | não | 60% | 1 |
| Marcado | 1 | não | 28% | 2 |
| Lavrado | 2 | sim | 10% | 5 |
| Relíquia | 3 | sim, na metade de cima | 2% | 12 |
| **Única** | 2 | o dela, que não sai em mais nada | só de chefe e casa grande | 12 |

6. **Nível 1 a 6.** No vale até 3; do 4 em diante, no Inverno. O visual do nível é o mesmo para todos os heróis: de Couro, de Ferro, de Aço, Gravado, Encantado, do Abismo. A **forma** diz a classe.
7. **Poder:** muda uma habilidade, um tipo de arma ou uma regra; nunca é só número. Vai em **gume** (arma, cabeça, braços) ou em **pano** (peito, pernas, pés). O mesmo duas vezes não soma. Achado uma vez, fica no Livro das Margens.
8. **Rubrica:** o poder que troca o elemento de uma habilidade, ou dos que ele ergue. Vai em qualquer encaixe e ocupa o lugar de outro: esse é o preço. Certa na 1ª vitória do evento dela: Nevão, Queimada, Cheia, Transbordo.
9. **Peça única:** tem nome e história, e ocupa o lugar do poder sorteado. **Só uma vestida.** Não se copia.
10. **Primeira cidade tomada:** ele escolhe 1 de 3 poderes, e uma arma de brasa ou de geada.
11. **Scriptorium,** no mosteiro. Moeda única: tinta. Nada falha:

| Ação | Faz | Tinta |
|---|---|---|
| **Raspar** | Dá tinta e experiência; o poder novo vai para o livro | |
| **Inscrever** | Copia um poder do livro numa peça Marcada ou melhor | 8 × nível |
| **Juntar** | 3 da mesma raridade viram 1 da seguinte | 1, 3, 20, 20 × nível |
| **Emendar** | Troca um extra por 1 de 3; ou o atributo pelo outro do encaixe; ou o elemento da arma por um que já teve | 4 × nível, +50% a cada vez |
| **Iluminar** | +5% nas linhas, até 4 graus | 6, 12, 20, 30 × nível |
| **Passar a limpo** | Sobe 1 nível e mantém tudo | 25 × nível novo |

12. **Comparar:** quatro números, os mesmos na ficha e na peça: Golpe, Habilidade, Exército e Aguenta, com seta e cor. Poder que não serve à build aparece cinza, com o motivo.
13. **Peça antiga nunca perde número nem aparência.** Peça travada ou vestida não se raspa.

## O que não faz
- Peça não dá habilidade: isso é da árvore.
- Raridade não dá força por si: dá mais linhas.
- Aqui não se vende nada por dinheiro de verdade.

## Com quem se liga
[Armas](armas.md) e [armaduras](armaduras.md) dizem as famílias. [Joias](joias.md) levam os conjuntos. [Atributos](atributos.md) dizem qual sai em cada encaixe. [Combate](combate.md) tem os tetos.
Catálogos: [poderes](dados/necromante/poderes.json), [poderes comuns](dados/comum/poderes.json), [únicas](dados/necromante/unicos.json), [regras de sorteio](dados/comum/jogo/pecas.json).
