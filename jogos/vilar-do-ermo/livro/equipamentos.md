# Equipamentos
**O que é.** Tudo o que se veste: 7 encaixes no corpo e 3 de joia.
**Para que serve.** Cada peça responde a uma pergunta só. Arma: como eu bato. Armadura: como eu aguento e me movo. Joia: o que falta à minha build.

## Decidido
1. **Encaixes:** arma, mão esquerda (só com arma de uma mão), cabeça, peito, braços, pernas, pés; dois anéis e um amuleto.
2. **Uma peça mostra no máximo 6 linhas,** nesta ordem: fixa, atributo primário, até 3 sorteadas, poder. O elemento da arma vem dentro da fixa, com o ícone.
3. **Cada arma e cada armadura tem um visual só e um nome só.** O que cresce é o **Poder**, um número de 10 a 60. A tela diz: "Lanterna dos Mortos, Lendário, Poder 47".
4. **Raridade:**

| Nome | Cor | Linhas sorteadas | Poder lendário | Chance no Normal | Ferro ao desmanchar |
|---|---|---|---|---|---|
| **Comum** | Branco | 0 | não | 60% | 1 |
| **Mágico** | Azul | 1 | não | 28% | 2 |
| **Raro** | Amarelo | 2 | não | 10% | 5 |
| **Lendário** | Laranja | 3 | sim | 2% | 12 |
| **Único** | Dourado, moldura própria | 3 fixas | o dele, que não sai em mais nada | só de chefe e casa grande | 12 |

   A raridade também se vê sem cor: pontos no canto do ícone, um por degrau acima de Comum. O poder existe só no Lendário e no Único, senão a cor mente.
   **Na B1b** o Lendário já cai, com 3 linhas da metade de cima da faixa, e ainda sem poder. **Da etapa 2 em diante** cai já com o dele, e os guardados aceitam um, no Ferreiro. Único, só da etapa 3 em diante.
5. **Linha fixa:** vem da família. Valor a cada 10 de Poder, vezes a sorte de 0,90 a 1,10.
6. **Linhas sorteadas:** `faixa × (0,6 + 0,02 × Poder)`, e a tela mostra a faixa. Nenhuma se repete na mesma peça. Quais saem em cada encaixe, e o número de cada Poder: [atributos](atributos.md).
7. **Até onde vai o Poder:** Normal, 30; Tormento 1, 40; 2, 45; 3, 50 (os que estão no jogo); 4, 55; 5 e 6, 60. Cai qualquer número nos 10 abaixo do teto. No Normal sobe com o **nível do herói**, e não com as cidades: é o que ele sabe fazer que manda, faça que caminho fizer.

   | Nível a que chega | Normal e Fácil: o que cai, baús e Aldara | Normal e Fácil: prêmio de cidade | Difícil: o que cai, baús e Aldara | Difícil: prêmio de cidade |
   |---|---|---|---|---|
   | 1 | até 10 | 10 | até 10 | 10 |
   | 3 | até 20 | 10 | até 20 | 10 |
   | 6 | até 25 | 20 | até 25 | 20 |
   | 8 | até 30 | 30 | até 25 | 20 |
   | 9 | até 30 | 30 | até 30 | 30 |

   No Difícil o nível sobe mais depressa: na última cidade ele tem 9, e não 8. Os níveis saíram do piloto: na jornada Casal, Vilar, Pedralva, são os que ele tem ao tomar cada uma, e por isso 10, 20 e 30 chegam no mesmo momento de antes.
8. **Poder lendário:** muda uma habilidade, um tipo de arma ou uma regra; nunca é só número. Uns vão em **peça de ataque** (arma, cabeça, braços), outros em **peça de defesa** (peito, pernas, pés). O mesmo duas vezes não soma. Ao desmanchar, fica guardado no Livro de poderes.
9. **Essência** de frio, de fogo, de raio ou de podridão: poderes lendários como os outros, que trocam o elemento de uma habilidade ou dos que ele ergue. Vão em qualquer encaixe.
10. **Peça única:** tem nome, história e forma própria. **Só uma vestida.** Não se copia. As 6 primeiras ganham modelo; as outras onze ficam no papel.
11. **Cada cidade tomada pela primeira vez, da etapa 2 em diante:** ele escolhe 1 de 3 Lendários. A arma de elemento já cai sozinha; não se dá à parte.
12. **Ouro, Ferro, Ferreiro, mercadora, bolsa e baú:** [ouro e mosteiro](ouro-e-mosteiro.md). **Gravar** e o **Livro de poderes:** [lendários e Ultimate](lendarios-e-ultimate.md).
13. **Comparar:** linha a linha, "+5 dano, −10 vida". Sem nota nem seta. Poder que não serve à build aparece cinza, com o motivo.
14. **Peça guardada nunca perde número.** Mudam de aspecto só as de nível 2 e as do Claustro.

## O que não faz
- Peça não dá habilidade: isso é da árvore.
- Raridade não dá força por si: dá mais linhas.
- O Ferreiro não muda a cara da peça.
- Aqui não se vende nada por dinheiro de verdade.

## Com quem se liga
[Armas](armas.md) e [armaduras](armaduras.md) dizem as famílias. [Joias](joias.md) completam. [Atributos](atributos.md) dizem que linhas existem. [Combate](combate.md) tem os tetos.
Catálogos: [poderes](dados/necromante/poderes.json), [poderes comuns](dados/comum/poderes.json), [únicas](dados/necromante/unicos.json), [regras de sorteio](dados/comum/jogo/pecas.json).
