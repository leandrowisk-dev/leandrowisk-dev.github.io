# Venâncio Cardo — Revisão

## Rodada 4 — 2026-12-22

**Veredito:** APROVADO COM RESSALVAS. O visual, o rig e os 6 kits passam. O personagem só fecha depois
dos 10 itens obrigatórios abaixo: 4 defeitos de modelo e pintura, 1 imagem, 1 limpeza de arquivos e 4 textos
ou contratos que não batem com o que existe.

**Fora desta rodada:** o cajado em `cast`, `attack`, `hit`, `summon`, `turn_l` e `death`, que está em correção no
Animador. Essas seis ações precisam de uma conferência própria depois.

### Inspeção do modelo
| Item | Medido |
|---|---|
| Problemas do inspetor | nenhum |
| Altura do corpo | 1,72 m (alvo 1,72 m) |
| Triângulos | 95 540 de 100 000: roupa 41 673, corpo 15 334, cajado 14 309, acessórios 12 275, armadura 11 949 |
| Rig | 91 ossos no `.glb` e no `.fbx`; 52 no FBX do Mixamo; máx. 4 influências; 0 vértices sem peso |
| Ações | 10 no `.glb` e no `.fbx`; um só ataque |
| Emenda com o parado (ossos em relação ao quadril) | 0 mm no começo e no fim das ações; no `hit`, 1,2 mm meio quadro antes do fim |
| Perna fora da saia | 0 vértices em `idle-loop`, `walk-loop`, `run-loop` e `turn_r` |
| Kits | 36 peças, 1 material cada, todas com o esqueleto do corpo; cada peça dentro do seu orçamento |
| Personagem com kit completo | 101 741 (nível 1) a 106 268 (nível 4) triângulos |
| Arma × capuz, máscara e ombreiras, níveis 1 a 6 | nenhum cruzamento em parado, andar, correr e `turn_r`; mínimo no correr: 18 mm do capuz, 23 mm da ombreira do nível 6 |

### Checklist
| Item | Status | Observação |
|---|---|---|
| Necromante medieval reconhecível | ✅ | Capuz fundo, olhos acesos, crânio na curva de vértebras, coluna nas costas e livro com runa. Lê também em preto chapado. |
| Sem cara de plástico, no nível da referência | ✅ | Na mesma luz, o pano tem trama, prega com sombra, debrum e pesponto. Osso, couro e ferro se separam. Exceção de perto: as botas dos kits. |
| Costas | ⚠️ | Capuz redondo, coluna no eixo e painel solto funcionam. Falham o bordado do rodapé e a borda da saia acima da corda (itens 3 e 4). |
| Capuz sem cauda, capa curta, sem almas, cajado refeito | ✅ | Os quatro conferidos em 6 ângulos. |
| Um ataque, com volta ao parado | ✅ | Medido nos ossos. O caminho do cajado fica para a próxima conferência. |
| Peças obrigatórias no modelo | ❌ | A `faixa_braco` não existe como faixa (item 1). |
| Kits: só peças trocam | ✅ | A roupa vem sempre do `corpo.glb`. |
| Kits: cada nível se distingue na câmera do jogo | ✅ | Fila dos 7 níveis a ~150 px, 33° de cima, de frente, de costas e de lado: castanho, ferro com velas, aço claro, ouro, verde-água e violeta. |
| Kits: misturas | ✅ | 4 misturas vistas, entre elas Ombreiras do Abismo com Máscara de Couro e com a Encantada. Nada se cruza à vista. |
| Kits: acabamento | ❌ | O arreio dos níveis 2 a 5 não chega à peça do peito (item 2). |
| Roteiro ↔ design ↔ prompts | ✅ | Âncoras, cores, lados, 41 traços, 41 talhos, 11 vértebras e as armas dos 6 níveis batem. |
| Documentos técnicos ↔ modelo | ❌ | Itens 8, 9 e 10. |
| Licenças | ✅ | As 5 texturas baixadas (Poly Haven) estão no `licencas.md` como CC0. O resto é gerado por código, inclusive a madeira dos kits. |
| Repositório público | ❌ | Itens 5 e 6. Nenhum e-mail nem nome de pessoa. |

### Correções obrigatórias
1. **[Modelador] Faixa de linho do braço direito.** Das duas voltas sobraram 4 triângulos soltos. O nó e as duas pontas
   flutuam sobre o cotovelo, e uma lasca clara aparece atrás dele. O recorte `z_faixa` é mais estreito que as faces do braço, e a
   casca sai vazia. → Construir as 2 voltas como anel próprio, apoiado na manga e na pele, com o nó encostado nelas. Conferir no
   parado, de trás e pela direita dele: a divisa entre manga e necrose fica toda coberta. Arquivo: `modelo.py`.
2. **[Modelador] Arreio dos kits 2, 3, 4 e 5.** As tiras da frente acabam no ar. Vão medido até a peça do peito: 17 a 20 mm no
   nível 2, 8 mm no 3, 16 mm no 4 e 11 mm no 5. No nível 2, a ponta da tira fica a uns 40 mm do ferro do triângulo, que
   parece colado no pano. Os níveis 1 e 6 estão certos. → Cada tira termina sob a peça ou numa argola presa a ela, com vão 0.
   Arquivo: `kits/peito.py`; regerar `peito_t2` a `peito_t5`.
3. **[Materiais] Bordado do rodapé das costas.** A linha de cima ondula e faz pontas, três das cinco lápides saem entortadas, e a
   moldura passa por cima da primeira. O rodapé da frente está reto, mas a moldura corta a última lápide no canto. → Desenhar
   o rodapé numa régua reta que ignore as dobras e deixar uma folga entre a moldura e as lápides das pontas. Continuam 7 × 3 e
   5 × 4 traços. Arquivo: `materiais.py`.
4. **[Modelador] Borda de cima da saia.** Acima da corda, dos lados e atrás, a saia encontra a túnica numa linha em serra, por volta
   de z 1,05. Parece erro de malha. → Esconder o encontro sob a corda ou fechar com uma borda lisa.
   Conferir de costas a 1,3 m. Arquivos: `simular_pano.py`, `modelo.py`.
5. **[Modelador] Caminhos da máquina dentro dos arquivos.** Os dois `.fbx` têm 213 ocorrências cada um, no caminho das
   texturas. `preview.png` e `silhueta.png` têm 1 cada, no metadado do Blender. → Exportar o FBX com caminho
   relativo e gravar as imagens sem metadado. Uma busca por raiz de pasta temporária nos binários tem de dar 0.
6. **[Designer] Menção a outro projeto do usuário.** `armadura-v3.md` linha 8, `design-v2.md` linhas 17, 22 e 342, e
   `referencias.md` linha 147 citam pelo nome os personagens de referência. → Trocar por "a referência técnica".
7. **[Modelador] `preview.png` sem os olhos.** No quadro do parado a borda do capuz cobre os dois: sobram 4 pixels verdes. O
   `design.json` exige que apareçam. → Baixar a câmera do preview e deixá-la mais de frente. O modelo não
   muda: a 20° e na altura do corpo os dois olhos aparecem.
8. **[Modelador] `modelo.md` desatualizado.**
   - Inspeção: cajado e acessórios são 14 309 e 12 275, e não 14 473 e 9 494. As parcelas de hoje não somam o total.
   - Tabela "Malhas": corpo, roupa, cajado e acessórios com números antigos, e falta a malha `armadura`.
   - "Conferência" e "Pendências" dizem que a perna sai da saia no andar e no correr. O `animacao.md` diz que não sai, e a medida
     desta rodada confirma o `animacao.md`.
9. **[Props] Boca do crânio no nível 6.** `kits.md`, `kits.json` e `cajado.md` prometem a forma-chave `fala` na arma. O
   `arma_t6.glb` não tem nenhuma forma-chave: a boca está aberta e parada. → Exportar a forma-chave. Se o Diretor preferir não ter o
   movimento, o Designer tira a promessa dos três arquivos.
10. **[Designer] Especificações que contradizem o que existe.**
    - `cajado.md`, seção 6: os recados ao Roteirista (tiras e arame, cauda, almas) já foram resolvidos. Remover.
    - `cajado.md`, 3.9: diz 6 764 triângulos, com corte acima de 7 000. O cajado tem 14 309. Remeter ao `props.md`, "O que mudou".
    - `armadura-v3.md`: pede o cinto "sem pesponto claro" e teto de 9 000 triângulos. O cinto tem pesponto claro, como diz o
      `materiais.md`, e a malha tem 11 949.
    - `kits.md`, seção 7, deixa em aberto o limite com kit. A conta é 66 360 do corpo mais 35 a 40 mil do kit. Registrar no
      `design.json` um limite para o personagem com kit (110 000 cobre todos).

Os itens 1, 3, 4, 5 e 7 cabem na mesma regeração que vai receber as animações corrigidas.

### Correções opcionais
- **[Modelador] Botas dos kits:** de perto parecem papel amassado, com a divisa entre metal e sola em serra; cinta, lâminas e
  ogiva não se reconhecem. Aparece só a ponta de um pé. Alisar a sola e separar os materiais resolve.
- **[Modelador] Nuca do nível 6:** as seis costelas saem de um ponto só e abrem em estrela. De costas parecem uma aranha
  pousada no capuz, e não costelas que o abraçam. Sugestão: raízes ao longo do aro e pontas voltadas para a frente.
- **[Modelador] Nuca do nível 3:** as penas caem quase paralelas; o `kits.md` pede leque.
- **[Materiais] Costura do capuz:** acaba de repente no alto, antes da borda, e no preview lê como mancha. Levar até o debrum.
- **[Materiais] Capa do livro:** marrom-acinzentada média; o roteiro pede quase preta. No preview ela é mais clara que o escapulário.
- **[Animador] `run-loop` com o nível 6:** o cajado passa a 23 mm da ombreira; a regra do `kits.json` é 30.
- **[Props] Contas do terço:** facetadas de perto.
- **[Materiais] `licencas.md`:** acrescentar a base humana do MakeHuman (CC0), que hoje só está no `README.md`.

### Limites conhecidos, aceitos
- No `rig_teste.png` a coxa a 75° fura a saia e o escapulário. Está registrado, e nenhuma ação conferida chega lá.
- Na câmera do jogo, 33° de cima, os olhos dele somem sob o capuz em todos os níveis. A leitura fica com o cajado e as costas.

## Histórico
- **Rodada 1** (21/12): interrompida pela troca do estilo de primitivas para humano realista. Sem revisão gravada.
- **Rodada 2** (21/12): rejeitada pelo usuário antes da revisão, porque não parecia um necromante.
- **Rodada 3** (21/12): modelo aprovado; correção de documentação (pose, emissão dos olhos e medidas do livro no design). Resolvida.
  As observações menores também: pés em panos, crânio do cinto a prumo, tinteiro à vista, crânio do peregrino e briefing.
- Entre as rodadas 3 e 4 mudaram pano, capuz, capa, cajado, armadura, pinturas e animações, e entraram os 6 kits.
