# Lacaio do Ermo — Pedido

## Pedido original
> Agora faz o lacaio que ele invoca

("ele" é o necromante [Venâncio Cardo](../venancio-cardo/ficha.md).)

## Briefing
- **Conceito:** o morto que se ergue do chão quando Venâncio o chama: um esqueleto humano animado,
  silencioso e obediente, que luta e trabalha por ele. O roteiro do Venâncio já fala dele: "ossos
  animados, silenciosos e obedientes, consertam o telhado da igreja, cavam covas decentes e guardam
  a estrada contra os saqueadores".
- **Papel no jogo:** aliado invocado, visto de longe e de cima, vários ao mesmo tempo na tela.
- **Tom:** sombrio e digno, sem carne, sangue nem horror (12+), no mesmo mundo do Venâncio.
- **Estilo:** realista, no nível de acabamento do Venâncio. Sem aparência de plástico ou de massinha:
  osso com textura, pano com peso, ferro que brilha de forma diferente do osso.
- **Leitura:** em um segundo, "é do Venâncio" (mesma luz verde-água, mesmo osso, mesmo cinza) e "não é
  o Venâncio" (menor presença, silhueta própria).
- **Uso:** Godot, Unity, Mixamo e web, com esqueleto pronto.

## Premissas assumidas
- "Lacaio" = um tipo só de servo, um esqueleto humano. Variações ficam para depois, se o usuário pedir.
- Sem nome próprio: é parte da história que ninguém saiba quem ele foi.
- Pasta `lacaio-do-ermo`.
- Vários na tela: precisa ser bem mais leve que o Venâncio (95 mil triângulos). Teto do modelo com a
  arma: 15 000 triângulos, 1 malha, 1 material com um atlas de 1024, até 4 influências por vértice.
- Mesmo esqueleto Mixamo do Venâncio, com o mínimo de ossos extras para pano e pendurados.
- Animações: parado, andar, correr, ataque (um só, com volta suave ao parado), dano, morte
  (desmonta em ossos) e nascer (levanta do chão, no tempo do `summon` do Venâncio).

## Log
- 2026-12-22 — Diretor: briefing aberto.
