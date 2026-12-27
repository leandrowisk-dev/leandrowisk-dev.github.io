# Gigante do Ossário: três propostas (concept art)

Só desenho, para o usuário escolher. Comece por `folha`; `proposta_1`, `_2` e `_3` são as imagens grandes.
Para regerar: `python3 gigante.py --trab <pasta de rascunho>` (`--prop 2` faz só uma; `OSSADA_VOXEL=2` faz um rascunho rápido).

| | Altura | Largura total | Corpo + pernas | Fundo |
|---|---|---|---|---|
| 1. Colosso de Costelas | 3,49 m | 3,92 m (com o braço erguido) | 2,20 m | 3,4 m |
| 2. Besta de Ossos | 3,58 m com a crista | 3,30 m | 2,00 m | 4,1 m |
| 3. Rei dos Mortos | 3,50 m com a coroa | 3,67 m (com o braço estendido) | 1,61 m (sem os mortos agarrados) | 2,4 m |

## 1. Colosso de Costelas
**Ideia:** prisioneiro que arrebentou os grilhões. Traz a própria cova nas costas (terra e raízes) e uma alma presa na jaula do peito.
- **Forte:** a luz no peito lê-se de frente e de cima. Ombros e mãos muito maiores que as pernas. O murro no chão já está na pose. É a que tem menos peças.
- **Risco no modelo:** a chama precisa ser barata (duas ou três lâminas acesas, não névoa). Costelas largas gastam triângulos.
- **Risco na animação:** a cabeça fica à frente da jaula, então não pode baixar muito. A corrente pede de 4 a 6 ossos secundários.

## 2. Besta de Ossos
**Ideia:** touro de carga do tamanho de uma casa, com argola na venta e corda no pescoço. Apoia-se nos punhos como um gorila.
- **Forte:** é a silhueta que se reconhece mais depressa. Chifres, crista e punhos leem-se bem de cima.
- **Risco no modelo:** 4,1 m de fundo ocupa muito chão ao lado do jogador. As pontas da crista têm de abrir em leque, senão de frente viram uma só.
- **Risco na animação:** anda em quatro apoios, então pede ciclo próprio e punhos firmes no chão. Para socar, tem de se erguer.

## 3. Rei dos Mortos
**Ideia:** o rei veste os súditos: um morto agarrado a cada ombro, um pendurado na cintura e um ajoelhado na coxa.
Coroa de costelas em leque e mortalha pesada num ombro só.
- **Forte:** a mais majestosa e a que mais conta história. Os esqueletos agarrados mostram o tamanho dele sem precisar de ninguém ao lado.
- **Risco no modelo:** a mais cara. São quatro esqueletos a mais; em 25 mil triângulos cada um fica com cerca de 2 500, e na versão leve viram crânio, costelas e braços.
- **Risco na animação:** mortalha com ossos de pano. O morto da coxa tem de seguir a perna sem a atravessar. Em pé, tem de se dobrar muito para socar.

## Recomendação: a 1
É a que mais parece ter saído de um ossário. A luz no peito marca-a como suprema do Venâncio mesmo pequena na tela,
o golpe no chão sai natural e é a que cabe com mais folga nos triângulos. A 3 é a mais bonita parada, mas custa mais
e disputa o papel principal com o próprio Venâncio. A 2 serve bem se o usuário quiser um bicho em vez de um gigante.

## Medidas a rever no modelo final
- As imagens usam malhas pesadas (muito acima dos 25 mil triângulos); nada delas vai direto para o jogo.
- O crânio da 1 mistura gorila (viseira, mandíbula) com gente (dentes, focinho curto). Ainda dá para o puxar mais para gente.
