# Janaína Lume — Design

## Conceito visual
**"Um farol pequeno andando contra o vento."** Janaína é um triângulo âmbar e
luminoso (a capa da avó, grande demais) com uma nuvem de cachos escuros soprada
para o lado: de longe, ela é a luz da ilha; de perto, é uma menina de 16 anos
carregando objetos que não foram feitos para o tamanho dela. Tudo o que ela leva
no corpo é uma tarefa ou uma lembrança — chave (dever), lampião (luz de reserva),
bolsa de bilhetes (as gaivotas), lenço de renda (a avó).

## Silhueta
- **Forma base: triângulo em A (sino), levemente inclinado para a frente.** A capa
  de chuva desce dos ombros caídos e abre em sino até logo acima do joelho; embaixo
  saem pernas finas e tênis um pouco grandes. O triângulo é a forma do próprio
  farol (largo na base, estreito no alto) e a inclinação (~7° para a frente) é o
  hábito de "andar contra o vento".
- **Elemento marcante: a nuvem de cachos soprada para o lado esquerdo dela (+X).**
  Os cachos escapam ~22 cm para fora do contorno da cabeça, subindo levemente —
  é uma "bandeira" que só ela tem. Reforços da assimetria, todos no mesmo vento:
  barra da capa deslocada para +X, pontas do lenço sopradas para +X e para trás
  (+Y), a favor do vento que vem da frente-direita, pena da
  gaivota espetada acima do ombro esquerdo, lampião pendurado no quadril esquerdo
  e bolsa no quadril direito. Com a A-pose de 25°, lampião e bolsa se leem na
  vista 3/4 e de perfil; de frente, a assimetria fica com o cabelo e a pena.
- **Proporções:** ≈ 6 cabeças de altura (do queixo ao topo da cabeça ≈ 16,5% de
  H, sem contar o volume do cabelo; cabeça um pouco maior, cartunesca, mas
  ainda adolescente — não criança). Ombros estreitos *dentro* de uma capa com
  ombros largos e caídos (~0,38 m); quadril escondido pela saia da capa (~0,52 m
  de barra); pernas finas, cerca de 31% da altura visíveis abaixo da capa; mãos e
  tênis levemente grandes.

## Rosto e corpo
- **Pele:** morena quente, bronzeada de sol (`pele` #A8693F).
- **Cabelo:** castanho-escuro quase preto (`cabelo` #3A2417), cacheado e volumoso,
  solto, sempre empurrado pelo vento para a esquerda dela e um pouco para trás;
  franja varrida para o mesmo lado. Nunca simétrico, nunca "arrumado".
- **Olhos:** grandes, castanho-escuros (mesma cor do cabelo), um pouco afastados;
  sobrancelhas grossas, com a ponta interna levemente baixa — expressão
  determinada, com um meio-sorriso de canto (no 3D o sorriso é opcional; a
  expressão vem das sobrancelhas).
- **Postura:** de pé, peso para a frente, tronco e cabeça inclinados ~7° para a
  frente; braços levemente abertos. Ombros um pouco erguidos, como quem enfrenta
  a ventania (e "o ombro sobe" quando ela mente — detalhe para animação).
- **Marcas:** nenhuma cicatriz; o "desgaste" está nas roupas (mangas dobradas,
  capa grande demais), não no corpo.

## Roupas e acessórios
| Peça | Forma | Material | Cor (paleta) | Função na história |
|---|---|---|---|---|
| Capa de chuva | corpo reto + saia em sino até logo acima do joelho, gola em V levantada, capuz caído nas costas, 3 botões | lona emborrachada | `capa_ambar` (botões `ferro`) | era da avó; responsabilidade "grande demais"; repete a cor da luz do farol |
| Mangas dobradas | mangas largas até meio antebraço + punho dobrado grosso | idem | `capa_ambar` | a capa não serve nela — ela se adaptou |
| Camiseta | só a gola aparece no V da capa | algodão | `branco_renda` | fundo claro que destaca a chave |
| Cinto | aperta a capa na cintura, fivela de ferro | lona | `azul_mar` (fivela `ferro`) | "ajuste" improvisado da capa; segura o lampião |
| Calça corsário | até meia canela, barra dobrada | brim | `azul_mar` | roupa prática de quem sobe escada e entra em bote |
| Tênis | lona, sola branca, um pouco grandes | lona/borracha | `vermelho_farol` + sola `branco_renda` | acento vermelho das faixas do farol; sobe de dois em dois degraus |
| Chave do farol | anel + haste + dentes, ~14 cm, exagerada | ferro | `ferro` | **objeto-chave**: o farol está sob a guarda dela |
| Cordão da chave | cordão grosso ao redor do pescoço, em V até a chave | corda trançada | `vermelho_farol` | ela nunca tira a chave |
| Lenço de renda | amarrado no pulso direito, duas pontas sopradas para +X e para trás (+Y) | renda de bilro | `branco_renda` | herança da avó rendeira; ela enrola a ponta no dedo quando pensa |
| Lampião de mão | base e tampa de latão, globo leitoso, alça de ferro; no quadril esquerdo | latão, vidro | `latao`, `branco_renda`, `ferro` | luz de reserva quando a lâmpada automática falha |
| Bolsa a tiracolo | bolsa retangular com aba, alça cruzando o peito do ombro esquerdo ao quadril direito | lona de vela de jangada tingida | `azul_mar` | carrega os bilhetes das gaivotas |
| Bilhetes | 3 rolinhos saindo da bolsa em leque | papel | `branco_renda` | mensagens para barcos e vila |
| Pena de gaivota | presa na alça perto do ombro esquerdo, apontando para cima | pena | `branco_renda` | vínculo com Capitão Fiapo e as mensageiras |

## Paleta
Hierarquia: **1 dominante** (âmbar) · **2 secundárias** (azul-mar, branco) ·
**1 acento** (vermelho) · cores de suporte (pele, cabelo, latão, ferro).

| Chave | Hex | Uso | Significado |
|---|---|---|---|
| capa_ambar | #F4B223 | capa inteira (corpo, saia, mangas, punhos, gola, capuz) — **dominante** | a luz do farol; a responsabilidade herdada |
| azul_mar | #1E6E8E | calça, cinto, bolsa e alça — **secundária** | o mar ao redor da ilha; trabalho prático |
| branco_renda | #F5F0E1 | lenço de renda, gola da camiseta, globo do lampião, bilhetes, pena, sola dos tênis — **secundária** | a renda da avó, as gaivotas, o papel dos bilhetes |
| vermelho_farol | #D2392B | cordão da chave e tênis — **acento** | as faixas vermelhas do farol; coragem |
| pele | #A8693F | rosto, pescoço, antebraços, mãos, canelas | gente do litoral, sol forte |
| cabelo | #3A2417 | cabelo, olhos, sobrancelhas | o vento (cabelo sempre em movimento) |
| latao | #A9782A | corpo e tampa do lampião | a luz de reserva, objeto antigo e cuidado |
| ferro | #4A525C | chave, alça do lampião, fivela, botões da capa | o farol (estrutura velha, sólida) |

Nada de preto puro nem tons sombrios: o mais escuro é o castanho do cabelo e o
cinza-azulado do ferro. O latão é mais escuro e mais marrom que o âmbar da capa de
propósito, para o lampião não sumir contra a capa.

## Âncoras do roteiro → solução visual
| # | Âncora do roteiro | Solução |
|---|---|---|
| 1 | Capa de chuva amarela grande demais, mangas dobradas (da avó) | capa `capa_ambar` com ombros caídos mais largos que o corpo, saia em sino até logo acima do joelho, mangas largas com **punhos dobrados em toro grosso**; é a cor dominante e a base triangular da silhueta |
| 2 | Chave de ferro do farol no pescoço, cordão grosso | chave exagerada (~14 cm) em `ferro` no centro do peito, sobre a gola branca (contraste máximo), cordão grosso `vermelho_farol` em V |
| 3 | Lenço de renda de bilro branco da avó (pulso ou cabelo) | amarrado no **pulso direito**, com duas pontas sopradas pelo vento para +X e para trás (+Y); `branco_renda` |
| 4 | Lampião de mão de latão no cinto/bolsa | lampião `latao` com globo `branco_renda` e alça `ferro`, pendurado no cinto no **quadril esquerdo** |
| 5 | Bolsa de lona com rolinhos de bilhete e pena de gaivota na alça | bolsa `azul_mar` (lona de vela de jangada) no quadril direito, 3 rolinhos brancos saindo da aba, pena branca presa na alça perto do ombro esquerdo |
| 6 | Cabelo soprado para um lado, postura inclinada contra o vento | nuvem de cachos deslocada para +X (elemento marcante), tronco inclinado ~7° para a frente, barra da capa e pontas do lenço no mesmo vento |
| 7 | Paleta amarelo-âmbar, azul-mar, branco, toque de vermelho | exatamente essa hierarquia: âmbar dominante, azul-mar e branco secundárias, vermelho só no cordão e nos tênis |

## Notas para o Modelador
**Essencial (não simplificar):**
1. **Nuvem de cachos para +X** — tem que aparecer na `silhueta.png` (vista de
   frente) como um volume que sai claramente para fora da cabeça, de um lado só.
2. **Triângulo da capa** — ombros caídos e saia em cone truncado largo; a barra
   (~0,52 m de diâmetro) é a parte mais larga do corpo (sem contar o cabelo).
3. **Punhos dobrados** — toros visivelmente mais grossos que a manga.
4. **Chave** grande no peito, à frente de tudo (gola, alça, botões); cordão vermelho.
5. **Lampião** no quadril esquerdo (+X) e **bolsa** no quadril direito (-X), ambos
   por fora da saia da capa (sem atravessá-la).
6. Todas as 8 cores da paleta precisam aparecer (veja `paleta_uso` no
   `design.json`).

**Marcos de altura** (fração de H = 1,60 m): topo do cabelo 1.00 · topo da
cabeça 0.975 · olhos 0.89 · queixo 0.81 · ombros 0.76 · chave 0.70 · cinto 0.58 ·
barra da capa 0.31 · joelho 0.27 · barra da calça 0.12 · topo do tênis 0.06.

**Pode simplificar:** botões da capa, capuz, gola em V (pode virar um cone curto
aberto), fivela, sola separada do tênis (se omitir, use `branco_renda` em outra
peça — ele já está em lenço, gola, globo, bilhetes e pena), sobrancelhas, sorriso.

**Pose:** A-pose com braços ~25° abertos; a inclinação para a frente pode ser uma
rotação de ~7° do tronco+cabeça em torno da cintura (para -Y), mantendo os pés no
chão. A inclinação não aparece na vista frontal. Com os braços a 25°, lampião e
bolsa ficam quase dentro do contorno da saia e dos braços na frente: eles se leem
na vista 3/4 (`preview.png`) e de perfil. Na `silhueta.png` frontal, a assimetria
fica com o cabelo (nuvem para +X) e com a pena (espinho acima do ombro esquerdo).
Mantenha os 25°.

**Não incluir:** a gaivota Capitão Fiapo (fica para um modelo separado no futuro).

## Histórico de correções
- **Rodada 1 (observações menores do Revisor, só texto; modelo inalterado):**
  1. Proporção: de 5,5 para **≈ 6 cabeças**, que é o que os marcos de altura dão
     (queixo 0,81 → topo da cabeça 0,975 ≈ 16,5% de H). Atualizado em `design.md`,
     `design.json` (`cabecas_de_altura` e nota de `cabeca`) e prompts 2, 3 e 6.
  2. Lenço: pontas sopradas **para +X e para trás (+Y)**, a favor do vento da
     frente-direita (como já está no modelo). Atualizado em `design.md`,
     `design.json` (`lenco_renda`) e no prompt 3.
  3. Pose: registrado que lampião e bolsa se leem no 3/4 e de perfil e que a
     assimetria frontal fica com o cabelo e a pena (seções "Silhueta" e "Pose").
  4. Comprimento da capa unificado em **"logo acima do joelho"** (barra em 0,31H,
     joelho em 0,27H) em `design.md`, `design.json` e "just above the knee" nos
     prompts 2, 3, 6 e nos Descritores fixos.
