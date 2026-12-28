# Mem Cerdeira, o Cavaleiro da Morte — Ficha do personagem

![preview](preview.png)

**Status:** aprovado pelo Diretor (2026-12-28, 1 rodada de revisão); à espera do aval final do usuário.
**Conceito:** o Cavaleiro sem Cavalo, um soldado a pé que veste o cavalo morto: o crânio dele por elmo, a crina pelas costas e as costelas no peito.

## Identidade
- **Quem é:** capitão de soldados mortos que ninguém pagou, 46 anos. É o único vivo da companhia.
- **Papel:** segunda classe jogável de Vilar do Ermo, linha de frente. Bate, aguenta e comanda.
- **Desejo:** o celeiro, os telhados e o inverno. **Medo:** ser só um homem com fome.
- **Fala:** "Ninguém te dispensou."

## Personalidade
Frio na conta, paciente até lhe tocarem, duro sem prazer. Passo pesado e igual, sem pressa.

## Visual
- **Silhueta:** cabeça comprida de cavalo, ombros largos, crina preta até ao meio das costas, manta rasgada.
- **Armadura:** ferro negro gasto nas quinas, com geada nos ombros; costelas de cavalo atadas ao peito.
- **Marca:** a brasa vermelha nas órbitas, que apaga quando ele morre.

| Paleta | Hex | Uso |
|---|---|---|
| ferro | #565B61 | armadura e armas |
| osso | #D3C7AC | crânio, costelas, cabos |
| manta | #3D3129 | manta |
| crina | #1D1A1F | crina |
| brasa | #E03018 | órbitas, raiz da espada, maça |

## Modelo 3D
64 ossos (52 do Mixamo e 12 de pano e crina), uma malha e um material.

| Versão | Triângulos | Atlas | Quando usar |
|---|---|---|---|
| Cheia | 17 649 | 2048 | câmera perto |
| Leve | 5 882 | 1024 | em jogo, celular |

| Uso | Arquivo |
|---|---|
| Godot, web | [cavaleiro-da-morte.glb](cavaleiro-da-morte.glb) · [cavaleiro-da-morte_leve.glb](cavaleiro-da-morte_leve.glb) |
| Unity | [cavaleiro-da-morte.fbx](cavaleiro-da-morte.fbx) · [cavaleiro-da-morte_leve.fbx](cavaleiro-da-morte_leve.fbx) |
| Peças que trocam | [pecas/](pecas/) · [pecas_leve/](pecas_leve/) (`_t1` armadura, `_t0` sem ela) |
| Só as animações | [acoes/](acoes/) |

## Armas
Encaixe de cada uma em [armas.json](armas.json), explicação em [armas.md](armas.md).

| Conjunto | Golpes |
|---|---|
| Espada grande (1,44 m) e escudo | `attack_1`, `attack_2`, `attack_3` |
| Maça | os mesmos |
| Machado de guerra, duas mãos | `attack_1_2h`, `attack_2_2h`, `attack_3_2h` |
| Lança, duas mãos | `spear_1`, `spear_2`, `attack_3_2h` |

## Animações (20)
Parado, andar, correr, investida, dano e morte, cada uma com versão de uma mão e de duas (`_2h`), mais os oito golpes acima. Tempos, impactos e alcances em [animacao.md](animacao.md).
**Para o jogo:** a brasa apaga aos 1,60 s da morte, tanto a do corpo como a da arma.

## Outros arquivos
[roteiro.md](roteiro.md) · [design.md](design.md) · [design.json](design.json) · [modelo.md](modelo.md) · [revisao.md](revisao.md) · [licencas.md](licencas.md)

## Ressalvas
- Não foi testado no Godot nem no Unity.
- Na queda, a manta e o escudo atravessam-se no ar por cerca de 0,3 s. No fim da morte com arma de duas mãos, o cabo fica inclinado por cima da perna.
- O metal precisa de um ambiente que reflita no motor; sem isso fica apagado.
- Por fazer, quando o jogo pedir: bloqueio com o escudo e as magias da classe (lista em `design.md`, secção 9).
