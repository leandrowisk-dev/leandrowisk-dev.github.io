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
- **É do Venâncio, e se distingue de um esqueleto comum:** esqueleto é inimigo comum em jogo de masmorra. Este tem de se distinguir de
  um esqueleto inimigo na hora, visto de cima (~50°) e pequeno na tela: pela silhueta e pela luz de
  cor única, não por um detalhe de perto.
- **Uso:** Godot, Unity, Mixamo e web, com esqueleto pronto.

## Premissas assumidas
- "Lacaio" = um tipo só de servo, um esqueleto humano. Variações ficam para depois, se o usuário pedir.
- Sem nome próprio: é parte da história que ninguém saiba quem ele foi.
- Pasta `lacaio-do-ermo`.
- Vários na tela: precisa ser bem mais leve que o Venâncio (95 mil triângulos). Duas versões do
  mesmo modelo, com a arma: a **cheia**, até 12 000 triângulos, e a **leve**, até 4 000, para muitos na
  tela. Cada uma com 1 malha, 1 material, 1 atlas de 1024 (512 na leve) e até 4 influências por vértice.
- Mesmo esqueleto Mixamo do Venâncio, com o mínimo de ossos extras para pano e pendurados.
- Animações: parado, andar, correr, ataque (um só, com volta suave ao parado), dano, morte
  (desmonta em ossos) e nascer (levanta do chão, no tempo do `summon` do Venâncio).

## Decisões do Diretor
- **Arquivos:** `lacaio-do-ermo.glb`/`.fbx` (cheia) e `lacaio-do-ermo_leve.glb`/`.fbx` (leve). Conferir com
  `python3 estudio/inspecionar_glb.py personagens/lacaio-do-ermo` e com `... personagens/lacaio-do-ermo leve`.
- **Ataque:** fica a roçada larga e baixa do roteiro, com um passo reto à frente e o arco centrado no alvo.
- **Morte:** usa translação de ossos; na Unity, importar como Generic. Apagar o risco é do jogo.
- **Pose:** joelhos em ~26°, nunca guarda agachada.
- **Lâmina clara:** corpo em `#8A8C90`. Escura, ela sumia no piso visto de cima e sobrava só o fio.
- **Luz:** força 1,0 (0,6 com ACES), não 4,0: acima de 1,5 o verde-água vira ciano.
- **Sem kits:** o lacaio não equipa peças; os kits são do dono.

## Log
- 2026-12-22 — Diretor: briefing aberto.
- 2026-12-22 — Roteirista: roçador sem nome da estrada do mosteiro; seis âncoras visuais. Diretor aprovou o roteiro.
- 2026-12-22 — Designer: design, medidas e orçamento de triângulos. Diretor aprovou e decidiu os pontos em aberto.
- 2026-12-22 — Props: roçadoura (814 triângulos na cheia, 270 na leve). Diretor aprovou e mandou clarear a lâmina.
- 2026-12-22 — Modelador, rodada 1: esqueleto, capa, linho, rig e as duas versões (11 632 e 3 846 triângulos). Diretor pediu correções no fêmur, cotovelo, coluna, gola e mão esquerda.
- 2026-12-22 — Modelador, rodada 2: fêmur, cotovelo, vértebras, gola, mão esquerda e folga do linho corrigidos (11 884 e 3 968 triângulos). Diretor aprovou a forma.
- 2026-12-22 — Materiais: 1 malha, 1 material e 1 atlas por versão, tudo gerado por código. Diretor aprovou; inspetor sem problemas nas duas versões.
- 2026-12-23 — Usuário: a arma do lacaio não reage à luz como os cajados e armaduras. Medido: metal 0,74 contra 0,90 a 0,98. Voltou a Materiais.
- 2026-12-23 — Materiais: ferro refeito com metal 1,0 e relevo martelado; o brilho agora anda pela lâmina como no cajado do dono. Diretor aprovou; entra nos arquivos finais depois das animações.
- 2026-12-23 — Usuário: a lâmina ainda parecia opaca. Causa: a luz do painel era uniforme demais. Painel com luz de estúdio com reflexos; prévia do lacaio com a lâmina nova e a pose parada.
- 2026-12-23 — Usuário definiu: o necromante é o vilão. O lacaio serve ao vilão e ataca a vila; "aliado" aqui quer dizer aliado do necromante. A forma não muda.
- 2026-12-23 — Animador: sete ações nas duas versões. Diretor viu quadro a quadro e aprovou. Lâmina nova trocada nos cinco arquivos; inspetor sem problemas.
- 2026-12-23 — Revisor, rodada 1: CORRIGIR (patela solta na cheia, seção "Uso", quatro imagens antigas).
- 2026-12-23 — Revisor, rodada 2: APROVADO. Diretor aprovou o personagem.
