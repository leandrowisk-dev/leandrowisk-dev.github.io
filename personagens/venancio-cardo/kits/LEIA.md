# Kits: como as peças são feitas e trocadas

O desenho das peças está em `../kits.md` e `../kits.json`: a roupa não muda; trocam 5 encaixes de peças rígidas e a arma,
em 6 níveis. Aqui está a máquina. **Situação:** os seis níveis
pintados (uma textura por encaixe).

## Gerar
```
VENANCIO_BLEND=/caminho/venancio.blend python3 ../modelo.py                 # uma vez: cena pronta do visual atual
python3 kits.py --base /caminho/venancio.blend --corpo --atual              # corpo.glb + peças do nível 0 (visual atual)
python3 kits.py --base /caminho/venancio.blend --nivel 1,2,3,4,5,6          # todas as peças, pintadas (15 a 20 min)
python3 kits.py --base ... --nivel 4 --encaixes peito,cabeca --saida /tmp/x # teste rápido
python3 kits.py --base ... --nivel 4 --variante marfim                      # outra cor, só em rascunho: <encaixe>_t4m.glb
```
Mudou a animação? Regerar o `.blend` e rodar `--corpo`: só o `corpo.glb` traz animação.

## O que sai
`glb/corpo.glb` (corpo, toda a roupa, livro, tinteiro, crânio, rosário, bota de pano, esqueleto e animações) e
`glb/<encaixe>_t<nível>.glb`, com encaixe = `cabeca`, `peito`, `bracos`, `pernas`, `pes`, `arma`. No nível 0 não existem
`cabeca_t0` nem `pernas_t0`: é só não pôr nada. Todos trazem o mesmo esqueleto, na mesma T-pose.

**Trocar uma peça** = tirar a malha do encaixe e pôr a outra no esqueleto do corpo.
- Godot: a malha (`MeshInstance3D`) entra como filha do `Skeleton3D` do corpo; a `Skin` casa os ossos por nome.
- Unity: `SkinnedMeshRenderer.bones` recebe os ossos do corpo com os mesmos nomes.
- three.js: `mesh.bind(new Skeleton(ossosDoCorpo, mesh.skeleton.boneInverses), new Matrix4())`.

A cena precisa de mapa de ambiente: sem reflexo, aço e prata ficam cinza. O gasto de quina, a sujeira e a sombra vêm na
textura (com `--sem-pintura`, na cor por vértice `COLOR_0`).

## Arquivos
| Arquivo | O que faz |
|---|---|
| `kits.py` | abre a cena, separa as peças atuais, chama os geradores, leva a arma para a mão e exporta |
| `comum.py` | caixa de ferramentas: materiais do `kits.json`, `folha` (placa por campo de distância), `cinta`, `varrer`, `cristal`, `vela`, `corda`, `rebites`, pesos, `Contexto` |
| `cabeca.py`, `peito.py`, `bracos.py`, `pernas.py`, `pes.py` | um gerador por encaixe |
| `arma.py` | setor Props: `modelar(nivel, contexto)` devolve `{parte: [objetos]}` no referencial da pega |
| `pintura.py` | pintores de textura, um por superfície, e a tabela `NIVEIS` (ver abaixo) |

## Velas do castiçal (`arma_t2`)
Ponta do pavio de cada vela, onde o jogo põe a chama. Metros, no espaço do osso `mixamorig:RightHand` do `.glb` (é a posição local de
um nó preso ao osso). Ordem da esquerda para a direita de quem o vê de frente. O +Z do osso é o "para cima" da arma.

| Vela | Osso (x, y, z) | Na arma, mm (x, y, z) |
|---|---|---|
| 1 | (0,079, 0,212, 0,777) | (-167, -2, 1921) |
| 2 | (0,046, 0,172, 0,841) | (-115, 2, 1985) |
| 3 | (0,001, 0,125, 0,905) | (-50, 1, 2049) |
| **4, a dele** | (-0,038, 0,086, 1,001) | (5, -2, 2145) |
| 5 | (-0,082, 0,043, 0,923) | (66, -4, 2067) |
| 6 | (-0,120, -0,003, 0,865) | (126, 1, 2009) |
| 7 | (-0,153, -0,037, 0,803) | (174, -1, 1947) |

Mudou `VELAS` em `arma.py`? A tabela muda junto: ponta = (x + tombo x + 5, tombo y - 1,5, topo + 5).

## Escrever uma peça
`modelar(nivel, ctx)` devolve a lista de malhas em T-pose, já pesadas.
- `ctx.mat("ouro")`: material do nível, pelo nome na paleta do `kits.json`. Um material por malha.
- `ctx.arvore("capuz")`: superfície de uma peça do corpo, para apoiar e medir. `ctx.posar()` volta à T-pose.
- Peso: `prender_na_pose` (rígida num osso), `prender_ponto` (rígida, com os pesos de um ponto do pano), `espelhar`.
- Camadas longas sobrepostas (aro, friso, faixa acesa) saem de `cinta`, com a mesma divisão; reduzidas em separado, uma fura a outra.

## Pintar um nível
O nível que tem entrada em `pintura.NIVEIS` sai pintado; `--sem-pintura` volta ao rascunho. Cada encaixe vira **uma malha, um
material e um atlas** (cor, ORM, normal, emissão): 1024 em peito, arma e cabeça, 512 nos outros (`LADO`).
- **Superfície** (nome na paleta do `kits.json`) → pintor e parâmetros. A cor vem do `kits.json`; `beira`, `sujo` e `patina`
  são os tons do gasto e da sujeira.

| Pintor | Onde | O que pinta |
|---|---|---|
| `couro` | 1, 2, 3 | grão, dobra, risco, mancha, corte claro na beirada |
| `corda` | 1 | três fios torcidos em volta do eixo de cada cordão (`_regua_da_corda` anda pelos anéis da malha), pelo solto; o couro em volta do furo fica encardido |
| `madeira` | 1 a 5 | haste = a pintura do cajado; resto = veio reto no eixo da peça. `terra` molha e suja a pá; `talho_aceso` acende os talhos |
| `ferro_batido` | 2 | martelo, carepa que descasca, ferrugem só na junta e na fresta |
| `cera` | 2 | grosso creme, fino claro e quente (a luz atravessa), fuligem pela distância ao `pavio` |
| `metal_nobre` | 1 a 5 | bronze, rebite, aço, latão, ouro, prata: escovado, risco, pátina na junta, aresta polida; `penas`/`placas` = barbas gravadas; `tinta` = tinta nas fendas do bico |
| `gravado` | 4 | `metal_nobre` + trepadeira dourada em relevo (`_vide`, ladrilho de 92 × 104 mm; escala por peça em `vide`) |
| `esmalte` | 5 | vidrado com craquelado; letras acesas e luz em volta (`letras` diz a regra de cada peça) |
| `cristal_vivo`, `luz_limpa`, `luz_viva` | 3 a 6 | cristal com miolo, runa e chama; brasa do nível 6 |
| `osso_claro`, `osso_poroso` | 1 a 5; 6 | grão ao longo do osso, poro, fenda, sujeira na cavidade |
| `chapa_forjada`, `fosco` | 6; 2 e 4 | metal preto; pavio e fundo de janela |

- **Letras (nível 5):** as runas de malha do gerador (`LETRA`) só servem de régua: `desenho_na_textura` guarda a posição delas em
  `LETRAS`, tira a malha, sobe o esmalte 0,8 mm (dentro da altura que a runa ocupava) e o pintor escreve `FRASE` com os `GLIFOS`.
  Outro texto: trocar `FRASE`. Outra letra: um item em `GLIFOS`.
- **Peça nova ou malha refeita:** nada a fazer se o nome da peça e a superfície continuarem os mesmos.
- **Rachadura:** o gerador desenha as linhas com `C.rachaduras`, como sempre. Na hora de pintar, a tirinha acesa vira guia, some da
  malha (nomes em `TIRINHA`) e a chapa sai sem o sulco. A linha entorta com um ruído do espaço, igual nas placas vizinhas, e
  por isso continua de uma para a outra. `rachas_soltas` põe rachadura em peça que não tem linha desenhada.
- **Luz derramada** (`derrama`): só das frestas grandes, só no que está virado para elas.
- **AO:** raio dentro do encaixe, somado ao `ao` por vértice (que já conhece o pano por baixo).
- **Bater da luz** (1,2 s no nível 6): multiplicar a força da emissão no motor; o mapa já separa o que acende.

## Leve (`glb_leve/`)
A versão para jogo no celular, com os mesmos nomes de arquivo, o mesmo esqueleto (91 ossos, mesma amarração e T-pose) e, no
`corpo.glb`, as mesmas 10 ações, copiadas sem reamostrar. Troca de peça igual à da cheia. Sai da cheia (`glb/`), que não é tocada:
```
python3 kits/leve.py --corpo --nivel 0,1,2,3,4,5,6  # tudo que está em glb_leve (uns 20 min)
python3 kits/leve.py --nivel 2 --encaixes peito     # uma peça; --saida manda para outra pasta
```
Mudou `glb/`? Rodar de novo só o que mudou. Mudou a animação? `--corpo`. As ações de `acoes/venancio_acoes.glb` ficam fora do
`corpo.glb` e colam nele com `acoes_novas.py anexar`. O forro do pano é medido também nas que estão em `acoes/aprovadas.txt`:
ação nova aprovada, rodar `--corpo` de novo (2 min). Níveis prontos: 0 a 6.

| | Triângulos | Textura | Draws |
|---|---|---|---|
| `corpo` | 16 250 | 1024 (ORM 512) | 1 |
| `peito` | 4 950 | 512 | 1 |
| `arma` | 3 950 | 512 | 1 |
| `cabeca` | 1 850 | 512 | 1 |
| `bracos` | 1 150 | 512 | 1 |
| `pernas` | 1 050 | 512 | 1 |
| `pes` | 850 | 256 | 1 |

Os números são o teto de cada encaixe (`PECA` e `CORPO` em `leve.py`; a peça pronta fica um pouco abaixo). A pior mistura dos
níveis 0 a 6 tem 29 916 triângulos, em 7 draws: sobram 84. Peça nova precisa ficar no tamanho das atuais.

- **Um material por arquivo**, com cor, normal, ORM e, onde há luz, emissão (JPEG). Extensões: `KHR_materials_specular` e
  `KHR_materials_emissive_strength`; sem elas a peça aparece igual, só com o brilho padrão.
- **Material de duas faces, e o avesso que aparece existe como malha** (forro do capuz, da manga, da saia e do escapulário). Não
  ligar o descarte de faces de trás: na pena, na túnica e onde nenhuma câmera vê o forro há folha única.
- **Roupa debaixo da mozeta** que só apareceria furando o pano sai da malha: os riscos escuros no ombro, que a cheia mostra nos
  gestos largos, quase somem. As normais do pano são as da cheia, então a luz não muda de uma pose para a outra.
- **Luz dos níveis 5 e 6:** cristal, anel e letreiro aceso guardam de 2/3 a todos os triângulos (`letreiros`), e a chapa escondida logo
  atrás da faixa sai da malha, para não a furar. A emissão a 52° fica com a mesma soma da cheia (até 9% de diferença nos kits inteiros).
- Rebite, runa, veia, linha de página e trama são pintura e relevo na textura, não malha.

| Arquivo | O que faz |
|---|---|
| `leve.py` | orçamento por peça, o que é visto em todas as ações, linha de comando |
| `leve_malha.py` | leitura do `.glb`, pose, redução que olha várias poses ao mesmo tempo, forro do pano (cópia da folha de fora, com os mesmos pesos: não a atravessa) |
| `leve_textura.py` | UV, leitura da cheia para a textura, gravação |

## Segunda família: linha Do Claustro (`_t<nível>b`)
Desenho em `design-familia-2.md` e `.json`. Seis peças de linho, crina, lã e madeira, mais a carta do bispo (`carta.glb`, sem encaixe próprio: **só
se usa sobre o Cilício ou sobre o peito 0**; nos peitos 1 a 6 o pingente atravessa-a). **Uma malha por peça para os seis níveis:** o nível troca só as imagens. A troca de peça
é igual à da primeira família e as duas misturam-se.

```
python3 kits/familia_b.py --base <base.blend> --campos <campos>     # cheia: cabeca, peito, bracos, pernas, pes, carta
python3 kits/arma_b.py --base <base.blend> --campos <campos>        # cheia: a Vara
python3 kits/leve_b.py --campos <campos> --receitas <receitas>      # leve: as sete
python3 kits/niveis_b.py --campos <campos> --receitas <receitas>    # imagens dos níveis 1 a 6
python3 kits/acerto_b.py --encaixes pernas,pes,peito                # no fim, uma vez: Barra, Sandálias e Cilício já prontos, cheia e leve
```
`<campos>` e `<receitas>` são pastas de trabalho, fora do repositório: guardam o que cada texel sabe (superfície, distância à beira, fundo do
fio) e a ligação da cheia ao UV da leve. Mudou uma peça? Correr os três passos dela, com `--encaixes`.

| | Cheia, tri | Leve, tri | Teto na leve | Textura cheia / leve |
|---|---|---|---|---|
| `arma_t1b` Vara | 8 967 | 3 875 | 3 906 | 1024 / 512 |
| `cabeca_t1b` Coifa | 4 028 | 1 813 | 1 840 | 1024 / 512 |
| `peito_t1b` Cilício | 12 487 | 4 868 | 4 882 | 1024 / 512 |
| `bracos_t1b` Mangas | 2 730 | 1 130 | 1 146 | 1024 / 512 |
| `pernas_t1b` Barra | 3 473 | 948 | 1 045 | 1024 / 512 |
| `pes_t1b` Sandálias | 1 920 | 830 | 847 | 512 / 256 |
| `carta` | 336 | 74 | 80 | 512 / 128 |

Na leve, a linha vestida tem 29 714 triângulos em 7 draws. A pior mistura das duas famílias continua em 29 916; com a carta, 29 990 em 8 draws.

### Níveis (`glb_leve/niveis/`)
`<encaixe>_t<nível>b_cor.jpg` entra como cor (sRGB); `<encaixe>_t<nível>b_orm.jpg` entra como dado: vermelho oclusão, **verde rugosidade,
azul metal**. O relevo é o que já está no `.glb` e não muda. O nível 1 é a mesma textura do `.glb`.

Em Godot, no material da peça: `albedo_texture`; `roughness_texture` (canal verde), `metallic_texture` (azul) e `ao_texture` (vermelho) com a mesma `_orm`;
`roughness` e `metallic` em 1. As imagens não têm o V invertido: usam o UV do `.glb` tal e qual.

| Peça | Imagem de luz (cinza) | Níveis 1 a 4 | Nível 5 | Nível 6 |
|---|---|---|---|---|
| Vara | a emissiva do `arma_t1b.glb` | `#3DFFC4`, força 3,0 | `#3DFFC4`, 4,0 | `#9A4DFF`, 3,5 |
| Cilício | `niveis/peito_b_luz.jpg` (256) | sem luz | `#3DFFC4`, 2,0 | `#9A4DFF`, 2,5 |
| as outras | nenhuma | | | |

A cor e a força vão no material (`emission`, `emission_energy_multiplier`, `emission_operator` em multiplicar); a imagem nunca muda.

Regras da pintura: filete com 6 mm ou mais, traço de escrita com 5; o fundo do fio e a sombra das dobras aparecem em todos os níveis; a
lã de ouro tem raiz escura e metal só na ponta do tufo; a escrita são hastes de pena, não são letras de alfabeto nenhum.

**Máscaras** (`glb/mascaras/<peça>.png`, no UV da cheia): vermelho = metal do nível, verde = pano, azul = tinta.

| Arquivo | O que faz |
|---|---|
| `familia_b.py`, `miudos_b.py`, `arma_b.py` | geradores: Barra, Cilício e Coifa; Mangas, Sandálias e carta; Vara |
| `pano_b.py` | recorta o pano do corpo e empurra-o para fora: a peça dobra como a roupa que cobre |
| `pintura_b.py` | pintores (linho, crina, pelego, freixo, osso cru, chumbo, pergaminho), máscaras e campos por texel |
| `leve_b.py` | versão leve: o pano nasce do `corpo.glb` leve; o resto é reduzido até ao teto |
| `niveis_b.py` | imagens dos níveis; `--provas <pasta>` monta um `.glb` por nível para ver |
| `glb_b.py` | lê e grava `.glb` sem mexer na malha: imagens, cor e força da luz |
| `acerto_b.py` | última passada, no `.glb` pronto: só lugar e pesos dos pontos. Barra e Sandálias na `death`; Cilício nas costas do ombro direito, com o braço atirado para a frente; no `corpo.glb`, o pano que furava a mozeta |

Nos níveis 3 e 6, `niveis_b.py` baixa 15% a cor linear das zonas claras (`brando`), porque o branco estourava na luz do jogo.

**`acerto_b.py`** não muda UV, imagens, normais, ossos nem ações, por isso não obriga a refazer níveis. Corre-se **uma vez** sobre a saída dos outros
passos (não sobre um ficheiro já acertado). O `corpo.glb` só precisa dele quando for refeito: `--encaixes corpo` (cerca de 45 min cada versão). Tudo de uma vez, a partir dos ficheiros sem acerto,
`--encaixes pernas,pes,corpo` leva umas 2 h; na prova deu os ficheiros daqui, byte a byte. `--encaixes peito` leva uns 8 minutos.

## Foice (ficheiros `arma_gadanha`)
Foice "de guerra", de meia-lua, no encaixe `arma`: mesma pega, mesmo osso, mesmo cabo e mesma troca de antes; mudaram a lâmina, o esporão e a argola. O nome dos
ficheiros continua `arma_gadanha`. Contorno aprovado em `conceitos/foice_1_formas.png` (B) e `foice_2_niveis.png`; medidas em `design-armas-novas.md`, secção 1. Uma
malha para os seis níveis, imagens no mesmo formato da linha Do Claustro (ver "Níveis" acima), mas com **menos ficheiros**, para a página pesar pouco.

```
python3 kits/gadanha.py --base <base.blend> --campos <campos>          # cheia
python3 kits/gadanha.py --leve --campos <campos> --receitas <receitas> # leve e imagens dos níveis; --provas <pasta> monta um .glb por nível
```

| | Triângulos | Teto | Textura |
|---|---|---|---|
| cheia, `glb/arma_gadanha_t1.glb` | 8 185 | 8 200 | 1024 |
| leve, `glb_leve/arma_gadanha_t1.glb` | 2 379 | 2 400 | 512 |

**Lâmina:** 156 mm no mais largo, chapa de 4,6, gume claro de 34, calcanhar cavado a acabar em bico, esporão atrás. O topo fica a 2493 mm: é a exceção desta arma ao limite de
2150. Na leve, a lâmina é feita de novo com 36 passos (não é reduzida), para a curva não ganhar quinas.

**Só vale nestas ações, as mesmas de antes:** `idle-loop`, `walk-loop`, `run-loop`, `dash`, `hit`, `turn_l`, `turn_r`, `attack_1` a `attack_3` e `scythe_spin`.
Nelas a lâmina e o esporão nunca chegam a menos de 246 mm do corpo ou de peça nenhuma, com os kits 1 a 6 e com a linha Do Claustro; o cabo só toca a saia num instante da `attack_1` (abaixo). **Não usar** em `attack`, `shovel_smash` e `death`: a lâmina entra no chão (na `death`, 0,53 m).

| Ação | Arma inteira, folga menor (cheia / leve) | Lâmina e esporão, folga ao corpo e às peças | Lâmina ao chão | Alcance da ponta |
|---|---|---|---|---|
| `idle-loop` | 80 / 79 mm | 411 mm | 2029 mm | 0,77 m |
| `walk-loop` | 12 / 13 mm | 392 mm | 1975 mm | 0,88 m |
| `run-loop` | 18 / 20 mm | 272 mm | 970 mm | 1,42 m |
| `dash` | 32 / 37 mm | 246 mm | 890 mm | 1,33 m |
| `hit` | 8 / 10 mm | 414 mm | 2030 mm | 0,76 m |
| `turn_l` | 11 / 10 mm | 413 mm | 2028 mm | 0,79 m |
| `turn_r` | 26 / 25 mm | 382 mm | 2030 mm | 0,76 m |
| `attack_1` | 14 / 14 mm | 414 mm | 184 mm | 1,62 m |
| `attack_2` | 56 / 56 mm | 414 mm | 187 mm | 1,88 m |
| `attack_3` | 38 / 38 mm | 414 mm | 138 mm | 2,03 m |
| `scythe_spin` | 18 / 22 mm | 410 mm | 153 mm | 1,69 m |

**No segundo do acerto** (raio a partir do meio dele). Nesta forma, o que chega mais longe é o alto da curva, não a ponta:

| Ação | Segundo | Ponta | Alto da curva |
|---|---|---|---|
| `attack_1` | 0,20 | 1,62 m, a 1,36 do chão | 1,86 m |
| `attack_2` | 0,20 | 1,72 m, a 0,37 | 1,93 m |
| `attack_3` | 0,35 | 1,92 m, a 0,47 | 2,11 m |
| `scythe_spin` | 0,45 | 1,58 m, a 0,80 | 1,83 m |

Medido quadro a quadro, com os kits 1 a 6 e a linha Do Claustro (o livro conta); a leve também a cada quinto de quadro. A folga menor é quase sempre do
cabo contra a saia ou a Barra; fora da conta ficam o braço direito e, na `run-loop`, a mão esquerda, que seguram o cabo. Na `attack_1`, **entre** dois quadros, aos 0,14 s, o cabo roça
a saia (até 8 mm, durante 0,01 s; o cabo é o de antes): é da ação, o cajado faz o mesmo. A ponteira do cabo entra no chão até 7 mm na `dash`, 5 na `turn_r`, 4 na `turn_l` e 2 no `hit` e na `scythe_spin`.

**No acerto da `attack_2` e da `attack_3` a lâmina está de perfil para a câmera** e, vista de frente, lê-se como um traço: é a ação que a põe assim (já era), e a curva vê-se antes e depois.

**Luz.** A imagem de luz (cinza, uma para os níveis 5 e 6) já vem dentro do `.glb`, com a **força a 0**: nos níveis 1 a 4 não se
mexe em nada. No 5, `#3DFFC4` com força 3,0; no 6, `#9A4DFF` com 3,5. As duas rachas do nível 6 são pintadas, não acendem. Na cheia, a imagem estava virada na vertical; está direita.

**Que ficheiro usa cada nível** (`glb_leve/niveis/arma_gadanha_…`, 512). Só há dois `_orm`; o jogo não deve pedir os que faltam.

| Nível | Cor | Brilho e metal | Luz |
|---|---|---|---|
| 1 | a do `.glb` | a do `.glb` | força 0 |
| 2 | `t2_cor.jpg` | `t2_orm.jpg` | força 0 |
| 3 | `t3_cor.jpg` | `t3_orm.jpg` | força 0 |
| 4 | `t4_cor.jpg` | `t3_orm.jpg` | força 0 |
| 5 | `t5_cor.jpg` | `t3_orm.jpg` | `#3DFFC4`, 3,0 |
| 6 | `t6_cor.jpg` | `t2_orm.jpg` | `#9A4DFF`, 3,5 |

Peso com os seis níveis: 658 KB (310 do `.glb` leve e 348 das sete imagens).

| Nível | Lâmina | Nervo e esporão | Ferragem e cabo |
|---|---|---|---|
| 1 | ferro velho com manchas de ferrugem | ferro escuro | argola e sino de bronze baço, corda |
| 2 | ferro preto, carepa, três rebites pintados na raiz | ferro escuro | argola e sino de ferro, cera pingada |
| 3 | aço claro, um sulco cinzento a seguir a curva | aço | argola e sino de latão: o dourado é só aí |
| 4 | preta, com trepadeira e filete de ouro | ouro | argola e sino de ouro |
| 5 | prata, faixa de esmalte junto às costas com a escrita acesa | prata | argola e sino de prata, corda clara |
| 6 | preta; acende a escrita, não as duas rachas | preto | argola e sino pretos |

**Metal só em parte.** Sem mapa de ambiente, metal inteiro fica preto. A chapa, o nervo e o esporão têm 0,35 de metal, o gume 0,50 e a ferragem dos níveis 2 a 6 0,65: leem-se só com
o sol e a luz do céu. Num golpe, a chapa clara pode dar um clarão de um quadro quando fica de frente para o sol.

**3 e 4 a 64 px, a 42°** (diferença média de cor, de frente, lado esquerdo, costas e lado direito): 19, 20, 24 e 13 com mapa de ambiente; 14, 16, 21 e 9 sem ele. O alvo era 10: só
falha, por pouco, o lado direito sem ambiente, em que a lâmina está quase de perfil.

## Varinha (`arma_varinha_t1`)
Varinha "Osso torcido", no encaixe `arma`: dois ossos em espiral, um claro e um escuro, abertos em volta de uma conta acesa. **Uma arma, um visual só:** não há níveis nem
imagens em `niveis/`. Rígida em `mixamorig:RightHand`, sem osso novo. **Vai rodada 42° na palma**, do polegar para os dedos, em volta do meio da pega:
aponta para (0; 0,669; 0,743) no osso, e não para +Z como as outras armas. O ângulo fica em `extras.na_palma` da malha. Contorno e cores: os de `conceitos/varinha_1_formas.png` (A), a prancha
aprovada. Osso marfim com veios, osso de ferro escuro polido, conta com redemoinho, punho de couro avermelhado.

```
python3 kits/varinha.py --base <base.blend> --campos <campos>          # cheia
python3 kits/varinha.py --leve --campos <campos> --receitas <receitas> # leve
python3 kits/varinha.py --rodar                                        # só o ângulo na palma (NA_PALMA) dos dois .glb prontos
```

| | Triângulos | Teto | Textura | Peso |
|---|---|---|---|---|
| cheia, `glb/arma_varinha_t1.glb` | 3 364 | 3 400 | 1024 | 994 KB |
| leve, `glb_leve/arma_varinha_t1.glb` | 986 | 1 000 | 512 | 241 KB |

A leve é feita de novo com menos anéis (33 por osso), não reduzida, para a espiral não ganhar quinas.

**Vale com** `idle_light-loop`, `walk_light-loop`, `run_light-loop`, `dash`, `hit` e `death`. Não toca no corpo nem em peça nenhuma, com a base, os kits 1 a 6 e a linha Do
Claustro (leve quadro a quadro, cheia de três em três):

| Ação | Folga ao corpo e às peças | Folga ao antebraço e ao braço direitos (cheia / leve) | Ao chão |
|---|---|---|---|
| `idle_light-loop` | 129 mm | 22 / 25 mm | 1243 mm |
| `walk_light-loop` | 118 mm | 21 / 24 mm | 1173 mm |
| `run_light-loop` | 142 mm | 21 / 23 mm | 1147 mm |
| `dash` | 128 mm | 25 / 28 mm | 865 mm |
| `hit` | 88 mm | 26 / 28 mm | 1071 mm |
| `death` | 12 mm | 19 / 19 mm | pousa; um gancho entra 12 mm |

**Dedos.** Fecham no cabo em `idle_light-loop`, `walk_light-loop`, `run_light-loop`, `wand_1` e `wand_2`. Em `hit`, `dash`, `death` e `turn_*` a mão fecha como no cajado: toque por
cima os dedos da direita do `idle_light-loop` (`animacao.md`, "Varinha").

**De onde sai o tiro:** no osso `mixamorig:RightHand`, em metros, (-0,034; 0,403; 0,361). O centro da conta fica em (-0,034; 0,313; 0,261).

**Luz.** A imagem de luz já vem no `.glb`, **acesa e com a cor** (é ela que mostra o redemoinho): cor do material branca, força **1,0**. Não multiplicar pela `#3DFFC4` nem subir
muito a força: a 1,0 o mais claro da conta fica verde-água; bem acima disso rebenta em branco. Acende também, muito pouco, o lado de dentro dos ossos.

**Metal só em parte.** O ferro tem 0,35 de metal e o reflexo vai pintado na cor: sem mapa de ambiente continua a ler-se como metal escuro, e não preto.

**Com a câmera atrás e à esquerda dele** (135°), o capuz tapa a mão e a cabeça da varinha aparece por cima dele. É da pose; só outra posição do braço o muda.

## Grimório (`arma_grimorio_t1`)
"Livro proibido", aberto, no encaixe `arma`, mas preso na mão **esquerda** (`mixamorig:LeftHand`); a direita vai vazia. **Uma arma, um visual só.** Rígido, sem osso novo.
Contorno e cores: os de `conceitos/grimorio_1_formas.png` (B), a prancha aprovada. A palma segura a lombada por baixo e uma tira de couro passa-lhe pelas costas da mão.
O texto são riscos sem sentido: não há escrita nem símbolo real. O livro da cintura fica.

```
python3 kits/grimorio.py --base <base.blend> --campos <campos>          # cheia
python3 kits/grimorio.py --leve --campos <campos> --receitas <receitas> # leve
```

| | Triângulos | Teto | Textura | Peso |
|---|---|---|---|---|
| cheia, `glb/arma_grimorio_t1.glb` | 3 594 | 4 000 | 1024 | 919 KB |
| leve, `glb_leve/arma_grimorio_t1.glb` | 1 064 | 1 200 | 512 | 244 KB |

**Só com as ações `*_book`** (`acoes/venancio_acoes.glb`; lista, tempos, máscaras e pontos de efeito em `animacao.md`, "Livro proibido"). Ao equipar o livro o jogo troca o conjunto
inteiro: `idle_book-loop`, `walk_book-loop`, `run_book-loop`, `dash_book`, `hit_book`, `death_book`, `drink_book`, `drink_run_book`, e ataca com `book_page` (fraco), `book_command`
(ordem) e `book_cast` (magia). Nas outras ações a palma esquerda olha para o lado e a mão vai fechada: o livro fica pendurado e corta o corpo.

**A pose** (parado; metros, no espaço das ações de `acoes_novas.py`; está em `acoes_livro.py`):

| Parado | Valor |
|---|---|
| punho esquerdo (`mE`) | (0,379; -0,325; 1,070) |
| para onde apontam os dedos (`mEy`) | (-0,10; -0,97; 0,20) |
| para onde olha a palma (`mEx`) | (-0,13; 0,20; 0,97), para cima e um pouco para ele |
| polo do cotovelo | (0; 0,40; -1) |
| terço | pendurado do punho, não enrolado na mão |
| dedos da esquerda | abertos e assentes na capa, polegar direito (`DEDOS_LIVRO`) |

Mudou em relação à primeira prova: o cotovelo fica mais por baixo e mais dobrado. Na outra, o antebraço torcia além do que um braço dá.

**Folgas do livro com as ações `*_book`** (leve; kits `0`, `t1`, `t3`, `t6`, `t1b`, `cova_t1` e `manto_t1`; em mm, o pior quadro):

| Ação | Manga esquerda | Peças do braço | Corpo e peito | Capuz do Manto (o antigo) | Livro da cintura e saia | Ao chão |
|---|---|---|---|---|---|---|
| `idle_book-loop` | 6 | 41 | 63 | mais de 200 | mais de 200 | 963 |
| `walk_book-loop` | 6 | 41 | 41 | mais de 200 | mais de 200 | 804 |
| `run_book-loop` | 6 | 41 | 34 | 191 | mais de 200 | 759 |
| `dash_book` | 6 | 41 | 46 | 135 | 149 | 704 |
| `hit_book` | toca 1 (um quadro) | 38 | 42 | 174 | mais de 200 | 785 |
| `book_page` | 6 | 41 | 60 | mais de 200 | mais de 200 | 970 |
| `book_command` | 6 | 41 | 40 | 41 | mais de 200 | 984 |
| `book_cast` | 2 | 39 | 40 | 193 | 198 | 788 |
| `death_book` | toca 5 | 32 | 29 | roça 6 (dois quadros) | 136 | 1 |

**A coluna "Peças do braço" não vale para o `cova_t1`:** a luva esquerda dele cruza a tira e a capa do livro em todos os quadros. Não se vê a 42°.

A direita passa a 43 mm da página na `book_page` (medido também entre quadros). Na `death_book` o livro acaba deitado no chão, de páginas para baixo, com a mão em cima: não é preciso escondê-lo. A corrente da
lombada é rígida e fica aí 10 cm espetada para cima; quem quiser esconde-a, ou dá-lhe um osso.

**Ponto da luz** (meio da dobra), no osso `mixamorig:LeftHand`, em metros: **(0,094; 0,212; 0,004)**. As páginas olham para +X do osso.

**Luz pintada.** A imagem de luz já vem no `.glb`, acesa e com a cor: cor do material branca, força **1,0**. Não multiplicar pela `#3DFFC4` nem subir muito a força, senão a dobra
rebenta em branco. O verde que cai nas páginas está na cor e na luz.

**Virar a folha ou fechar o livro:** não tem osso e, para já, não vale a pena. A folha que vira custa um osso novo nos dois `corpo.glb` (como o `sec_matraca_1`) e cerca de 60
triângulos; a 11 mm por pixel, um clarão na dobra diz o mesmo. Fechar custa dois ossos e um miolo que dobre, ou uma segunda malha trocada a meio de um efeito, que é mais barata.

**De lado e de trás:** só com a câmera atrás e à direita dele (225°) é que o capuz tapa a maior parte do livro.

## Frasco da poção de vida (`frasco_vida`)
Forma A da prancha `conceitos/frasco_1_formas.png`: bojo vermelho em ninho de ferro, rolha lacrada a cera. **Serve às seis classes:** é uma malha solta, sem esqueleto, com um
material opaco (o vidro é pintado). Origem no meio do bojo, gargalo para +Y, em metros.

```
python3 kits/frasco.py                      # os três .glb
python3 kits/frasco.py --icone <rascunho>   # o ícone, da cena da prancha
```

| Ficheiro | Triângulos | Teto | Textura | Peso |
|---|---|---|---|---|
| cheia, `glb/frasco_vida.glb` | 2 444 | 2 500 | 1024 | 418 KB |
| leve, `glb_leve/frasco_vida.glb` | 497 | 500 | 256 | 60 KB |
| leve sem rolha, `glb_leve/frasco_vida_aberto.glb` | 490 | 500 | 256 | 60 KB |
| botão, `icones/frasco_vida_256.png` e `_96.png` | | | fundo transparente, sem aro | 56 e 12 KB |

A rolha está fixa: para a esconder seria precisa uma segunda malha. Ao beber, trocar pelo `frasco_vida_aberto`, que tem os mesmos encaixes.

**Encaixes**, em relação ao osso (metros; giro em quaternião x, y, z, w):

| Onde | Osso | Posição | Giro | Boca do vidro, no osso |
|---|---|---|---|---|
| mão, ao beber (`drink`, `drink_run`; de 0,06 a 0,51 s) | `mixamorig:LeftHand` | 0,066; 0,085; 0 | 0,7071; 0; 0; 0,7071 (+90° em X) | 0,066; 0,085; 0,077 |
| cinto do Venâncio | `sec_barra_FD1` | -0,0030; 0,0907; -0,0975 | 0,9608; 0,0030; -0,2568; 0,1050 | 0,002; 0,015; -0,082 |
| cinto, corpo sem ossos de pano | `mixamorig:Hips` | -0,1223; -0,0508; 0,2297 | -0,2600; -0,2555; -0,0528; 0,9297 | -0,105; 0,015; 0,195 |

No próprio frasco: boca do vidro em (0; 0,077; 0), topo da rolha em (0; 0,098; 0), argola de pendurar em (0; 0,058; -0,025).

**No cinto do Venâncio** fica entre a fivela e o tinteiro, encostado ao pano e com o gargalo junto ao cinto, a 40 mm do tinteiro; o livro está do outro lado. Tem de ir no
`sec_barra_FD1`, o osso do pano (e do tinteiro) desse sítio: medido no kit 3, com `idle-loop`, `walk-loop`, `run-loop`, `idle_light-loop`, `walk_light-loop`, `run_light-loop`,
`dash`, `hit`, `attack_1` e `death`, entra no máximo 1 mm no pano (6 mm na `death`). Preso ao `Hips`, a saia tapa-o: 37 mm a andar, 98 a correr. O encaixe do `Hips` é ponto de
partida para classes sem saia comprida, **por provar no corpo de cada uma**. Não há tira de couro a segurar a argola.

**Dedos.** O raio do bojo (48 mm) é o do volume com que a `drink` foi feita. Com ele, as pontas do anelar e do mindinho entram 15 a 20 mm no bojo, e a do polegar 14 mm no
gargalo. É do fecho da mão, não do frasco; vê-se só de perto.

**Luz.** Como na Varinha: a imagem de luz já traz o vermelho; cor do material branca, força **1,0**. Metal só em parte (0,35).

## Matraca (`arma_matraca_t1`)
> **Fora do jogo desde 2026-12-25.** Os ficheiros ficam aqui, mas nada novo se faz para ela. O osso `sec_matraca_1` continua no `corpo.glb`, parado.

Arma curta, no encaixe `arma`: a mesma pega das outras (meio dela no mesmo ponto da mão), sem cabo comprido e sem sino. Desenho em
`design-armas-novas.md`, secção 2. Uma malha para os seis níveis. **Traz um osso novo**, `sec_matraca_1`, que abre a tábua de trás.

```
python3 kits/matraca.py --base <base.blend> --campos <campos>          # cheia, pintada
python3 kits/matraca.py --osso                                         # o osso nos dois corpo.glb (se já lá está, não faz nada)
python3 kits/matraca.py --leve --campos <campos> --receitas <receitas> # leve e imagens dos níveis; --provas <pasta> monta um .glb por nível
```

| | Triângulos | Teto | Textura |
|---|---|---|---|
| cheia, `glb/arma_matraca_t1.glb` | 3 914 | 4 200 | 1024 |
| leve, `glb_leve/arma_matraca_t1.glb` | 1 366 | 1 500 | 512 |

**O osso.** `corpo.glb` (cheio e leve) passou de 91 para 92 ossos: `sec_matraca_1` está no **fim** da lista, com um nó e um bloco de matrizes também no fim do
ficheiro. Malha, imagens, UV, ações e a ordem dos 91 de antes não mudaram um byte, e as outras peças continuam com os 91: a troca por nome não dá por
ele. Quem casar ossos **por número** só tem de ignorar o último. Se o `corpo.glb` cheio for refeito com `kits.py --corpo`, correr `--osso` a seguir (e antes do `leve.py --corpo`).

**Luz.** Como na Foice: imagem cinzenta dentro do `.glb`, com a **força a 0**. No 5, `#3DFFC4` com força 3,0; no 6, `#9A4DFF` com 3,5. Só acendem as
faces de dentro: fechada não se vê luz nenhuma. As rachas de fora do nível 6 são pintadas.

**Que ficheiro usa cada nível** (`glb_leve/niveis/arma_matraca_…`; cor a 512, brilho e metal a 256). O jogo não deve pedir os que faltam.

| Nível | Cor | Brilho e metal | Luz | Por fora | Dobradiça e pomo |
|---|---|---|---|---|---|
| 1 | a do `.glb` | a do `.glb` | força 0 | castanho cru, racha cosida a corda | bronze baço |
| 2 | `t2_cor.jpg` | `t2_orm.jpg` | força 0 | madeira escura, cinta de ferro, cera pingada | ferro |
| 3 | `t3_cor.jpg` | `t3_orm.jpg` | força 0 | madeira preta, cantos de aço | latão |
| 4 | `t4_cor.jpg` | `t3_orm.jpg` | força 0 | couro preto, trepadeira e cantos de ouro | ouro |
| 5 | `t5_cor.jpg` | `t5_orm.jpg` | `#3DFFC4`, 3,0 | madeira azulada, moldura de prata | prata |
| 6 | `t6_cor.jpg` | a do `.glb` | `#9A4DFF`, 3,5 | osso negro rachado | metal preto |

Por dentro é sempre madeira clara, menos no 5 (esmalte com escrita) e no 6 (roxo). Peso com os seis níveis: 461 KB (201 do `.glb` leve e 260 das oito imagens).

### Para quem anima a Matraca
**Medidas no osso `mixamorig:RightHand`** (metros, eixos do osso). A matraca aponta para +Z dele; a tábua fixa olha para (-0,73; +0,69; 0) e a de trás abre para o lado contrário.

| Ponto | No `RightHand` |
|---|---|
| meio da pega (igual a `props.PEGA_NO_OSSO`) | -0,034; 0,089; 0,012 |
| pino da dobradiça = origem do `sec_matraca_1` | -0,027; 0,083; 0,107 |
| meio das tábuas (onde estala) | -0,028; 0,083; 0,257 |
| ponto do efeito, na face da frente | -0,041; 0,096; 0,257 |
| topo das tábuas | -0,028; 0,083; 0,407 |

**Eixo:** só X local do `sec_matraca_1`. **Positivo abre**: 0 fechada (descanso), 58 aberta, **62 é o limite**. Nunca negativo: as tábuas entram uma na outra. É rotação
somada ao descanso (em Blender, `pose.bones["sec_matraca_1"].rotation_euler.x`). A cena `.blend` não tem o osso: `matraca.osso_na_cena(arm)` cria-o no lugar certo.
`acoes_novas.exportar` já grava o esqueleto com ele; o `acoes/venancio_acoes.glb` de hoje ainda tem 91 e nele a matraca fica fechada. O `medir-kits` só aceita a matraca com ações exportadas depois disto.

**Folga menor, em mm, da matraca inteira (cheia; a leve fica a 12 destes números, no máximo, quase sempre com mais folga).** Medida quadro a quadro, de meio em meio nos golpes, com a linha Do Claustro vestida:

| Ação | Ângulo | Antebraço (só a tábua que abre) | Capuz e mozeta | Colete de pelego | Saia | Tinteiro e pena | Livro | Chão |
|---|---|---|---|---|---|---|---|---|
| `idle-loop` | 0 / 58 / 62 | 94 / 86 / 85 | 152 / 126 / 125 | 152 / 122 / 122 | 185 / 171 / 171 | 175 | 608 | 1075 |
| `walk-loop` | 0 / 58 / 62 | 89 / 73 / 72 | 88 / 73 / 72 | 83 / 69 / 69 | 111 / 109 / 109 | 165 | 573 | 1054 |
| `attack_1` | 0 / 58 / 62 | 94 / 86 / 85 | 151 / 126 / 126 | 151 / 123 / 123 | 185 / 172 / 172 | 175 | 300 ou mais | 949 |
| `attack_2` | 0 / 58 / 62 | 94 / 86 / 75 | 153 / 51 / 47 | 152 / 101 / 85 | 186 / 127 / 113 | 175 | 300 ou mais | 950 |
| `attack_3` | 0 / 58 / 62 | 94 / 86 / 85 | 153 / 63 / 55 | 152 / 83 / 69 | 186 / 108 / 94 | 175 | 300 ou mais | 939 |

A parte fixa fica sempre a 49 do antebraço. O desenho pede 80 ao capuz no golpe: `attack_2` (quadro 20) e `attack_3` (quadro 25) não chegam lá com ela aberta, mas são golpes de arma comprida e não são para usar.

**Com os kits 1 a 6** manda a ombreira, sobretudo a do 6: parado 108 fechada e 69 aberta; a andar 26 (kit 6) e 25 (kit 3, aberta); `attack_1` 108 e 70. Aberta a 62, corta a ombreira num só
quadro de cada: `attack_2`, 23 (kit 6); `attack_3`, 28 (kits 2 e 6). **Nos golpes novos, contar com mais 55 mm** do que pede a linha Do Claustro, do lado de dentro.

**`run-loop` de hoje: não serve.** A mão esquerda vai no cabo comprido, exatamente onde agora está a tábua. A corrida tem 21 quadros:

| Ângulo | O que corta | Quadros | Troço da matraca (mm acima do meio da pega) |
|---|---|---|---|
| 0 | mão e punho esquerdos; terço | todos | 327 a 395; 355 a 391 |
| 0 | saia (só na cheia) | 5 | 355 a 361 |
| 58 | mão esquerda; saia e escapulário | todos | 327 a 395; 293 a 395 |
| 58 | capuz e mozeta; colete de pelego | todos | 232 a 355; 193 a 294 |
| 58 | manga esquerda | 1 a 9 e 12 a 21 | 171 a 232 |
| 58 | braço direito | 8 a 14 | 330 a 395 |
| 62 | o mesmo, mais o braço direito | 7 a 16, 19 e 20 | 304 a 395 |

Com a mão esquerda fora dali, fechada só toca na saia no quadro 5, e o colete fica a 52 e o capuz a 35. Aberta precisa de outro braço direito: corre-se com ela **fechada**.

**Arco livre do braço direito,** a partir do quadro 1 do `idle-loop`, corpo parado, de 15 em 15 graus, com 40 mm ou mais de folga a tudo (linha Do Claustro). Graus nos eixos do mundo: sobe é para cima e para a frente; dentro é para o lado esquerdo dele.

| Roda | Livre, fechada ou aberta a 62 |
|---|---|
| **ombro**, sobe -60 a +120 | de 75 para fora a 60 para dentro; com ele a -15 só vai até 45 para dentro |
| **cotovelo**, sobe -60 a +30 | de 90 para fora a 30 para dentro |
| **cotovelo**, sobe +45 a +75 | de 90 para fora a 45 para dentro |
| **cotovelo**, sobe +90 / +105 / +120 | de 75 para fora a 60 / 75 / 90 para dentro |

Quem limita é a mozeta e o colete, do lado de dentro, e a mozeta outra vez com o ombro todo para fora e a tábua aberta. A pena do tinteiro só conta com o antebraço
para baixo (-60) e para dentro: 52 fechada e 9 aberta aos 45. O livro nunca é o mais próximo. A pose do golpe pedida no desenho (braço à frente, à altura do peito) cabe com folga de 100 a 140.
O pano não foi simulado nestas poses: medir outra vez a ação feita.

## Manto de Finados (`<encaixe>_manto_t1`)
A armadura A da prancha `conceitos/manto_1_formas.png`: cinco peças por cima do `corpo.glb` de hoje, **um visual só**, sem níveis nem imagens em `niveis/`. Sem corpo, osso
nem ação novos. Fotografias: `conceitos/manto_2_modelo.png`. **O capuz foi refeito a 2026-12-27** (o arco de porta foi recusado): a forma é a de `conceitos/manto_capuz.py`
e a peça ao lado do desenho está em `conceitos/manto_capuz_final.jpg`.

```
python3 kits/manto.py --trab <pasta> --formas   # superfícies, pesos e malhas (com `--pecas cabeca` em tudo, refaz só o capuz sobre o formas.pkl que houver)
python3 kits/manto.py --trab <pasta> --pintar   # imagens
python3 kits/manto.py --trab <pasta> --gravar   # glb/ e glb_leve/
python3 kits/manto.py --trab <pasta> --folha    # conceitos/manto_2_modelo.png
```

| Peça | O que é | Cheia (triângulos, imagem, peso) | Leve (triângulos, imagem, peso) | Teto da leve |
|---|---|---|---|---|
| `cabeca_manto_t1` | capuz de pano, debrum, escrita acesa, fundo preto com as brasas e gola preta | 5 000, 1024, 491 KB | 1 684, 512, 145 KB | 1 850 |
| `peito_manto_t1` | manto, romeira, fecho das mãos, sete vértebras | 11 660, 2048, 1 942 KB | 4 226, 512, 260 KB | 4 950 |
| `bracos_manto_t1` | dois punhos | 3 424, 1024, 472 KB | 1 024, 256, 91 KB | 1 150 |
| `pernas_manto_t1` | duas abas sobre a saia | 3 072, 1024, 443 KB | 992, 256, 81 KB | 1 050 |
| `pes_manto_t1` | botas pretas de biqueira de ferro | 1 920, 512, 146 KB | 720, 256, 69 KB | 850 |
| soma | | 25 076 | 8 646, 648 KB | 9 850 |

Conjunto leve com o corpo (16 250) e a arma mais pesada (3 898): **28 794** de 30 000, 7 desenhos.

**Como é feito.** As funções da prancha são chamadas tal e qual e as superfícies ficam guardadas em grade. Cada ponto recebe, na pose parada, o peso do pano que tem por baixo e
volta à T-pose pela conta inversa. Cheia e leve são linhas e colunas da mesma grade, com o mesmo UV. O capuz é rígido na cabeça e só o pé segue a romeira; o manto leva
pouco peso dos braços, e atrás do ombro direito a romeira leva ainda menos, para não abrir em bico quando os braços sobem.
Atrás do ombro esquerdo a romeira leva os pesos do manto que tem por baixo e fica 8 mm por fora dele. O fundo preto do capuz fica 4 mm à frente do capuz de base, cheio e leve.
O pé do capuz foi pousado na romeira gravada em `glb/peito_manto_t1.glb`: refeita a romeira, refaz-se o capuz.

**Luz.** Acendem a escrita da beira (só na metade de cima) e as duas brasas: a imagem já traz a cor, com força **1,5**. Não multiplicar pela `#3DFFC4`.

**Os olhos na câmera do jogo.** A 42° a aba do capuz de base tapa os olhos do corpo. Dentro da boca há duas prateleiras pretas de 27 × 27 mm, cada uma com uma brasa na face de cima, inclinada 12° para
trás. De frente vêem-se os olhos do corpo; a partir de uns 15° de altura esses tapam-se e abrem-se as brasas, primeiro em risca. Nunca se vêem quatro olhos. Com a cabeça levantada
(`drink`, `ult_ossuary`) vêem-se os do corpo.

**Outras peças por cima e por baixo** (vistas só paradas): as cabeças 1 a 6 e a Do Claustro (`t1b`) assentam bem em cima do `peito_manto_t1`. O `cabeca_manto_t1` também fecha
sobre os peitos `t1`, `t3`, `t6` e `t1b`.

**Folgas das armas** (leve, a cada 0,05 s, todas as ações):

| Arma | Capuz | Manto e abas |
|---|---|---|
| compridas (`arma_t0`, `t1`, `t2`, `t3`, `t6`), em `pit` e `shroud` | não tocam | livres |
| compridas, nas outras ações (fora `*_light` e `wand_*`) | só a `run-loop`, quadros 10 a 13: `t0` 4 quadros, `t6` 3, `t2` 6, `t1` e `t3` 1. A `drink_run` herda-o se começar ou acabar aí | só o manto, `t0`, `t2` e `t6`, em quadros com corte a 30 por segundo: `order` 13 a 16 de 35; `scythe_spin` 9 a 11 de 35; `attack_3` 9 a 11 de 37; `snuff` 7 a 8 de 33; `attack_2` 4 a 7 de 30; `staff_bolt` 5 a 6 de 31; `shovel_smash` 5 de 39; `ult_tenebrae` 4 a 5 de 45; `attack_blade` 2 a 3 de 31; `attack` 2 de 37; `dash` 2 de 27, só a `t6`. Livre nas outras, entre elas `walk-loop`, `cast` e `attack_1`. As abas não foram medidas de novo |
| só o castiçal (`arma_t2`) | também um quadro de `attack_blade` (q 5) e dois de `dash` (q 5 e 6) | igual às outras |
| Foice, nas ações em que vale | toca em 2 quadros da `run-loop` (q 11 e 12) | corta a beira direita em `scythe_spin` (13 de 35 quadros) e `attack_blade` (2 de 31) |
| Varinha, nas ações em que vale | nunca | nunca, 13 mm ou mais |
| Grimório | na `run_light-loop` o livro toca na boca do capuz (10 de 20 quadros); com a `run_book-loop`, que é a dele, não | livre nos três ciclos `*_light` |

Os números do capuz são do capuz novo (leve, a 30 por segundo). Para fugir às hastes, a beira direita do manto recuou 45 mm face à prancha. Abaixo de 1,05 m, a primeira prega dessa beira está achatada
(`CANTO`, em `kits/manto.py`): a segunda, que dá o contorno, ficou igual. Na `idle-loop`, `walk-loop` e `run-loop` nenhuma arma comprida corta o manto, quadro a quadro.

**O que falta à animação, não à peça:** na `run-loop` a cabeça do cajado passa por dentro da beira esquerda do capuz (q 10 a 13): só saía daí com um recuo de uns 50 mm na beira (62 com todos os cajados),
que estragava a forma aprovada; na animação são uns 50 mm mais para a frente e para fora. A 42° não se vê, porque o cajado fica à frente. Na `death` e na `death_book` a beira do capuz entra 66 mm no chão
(o arco entrava 86 na leve; o capuz de base pára a 6 do chão): falta levantar a cabeça outro tanto. Na `dash`, em `attack_1` a `attack_3`, `attack_blade` e `scythe_spin` o braço esquerdo já fica à frente, dentro da abertura do manto: a manga não sai pela lateral nem fura a romeira.
A `attack` (as 10 ações do `corpo.glb`) não foi mexida.

## Da Cova (`<encaixe>_cova_t1`)
A armadura da prancha `conceitos/cova_1_conjunto.png`: cinco peças por cima do `corpo.glb` de hoje, **um visual só**, sem níveis. Sem corpo, osso nem ação novos.
Lado a lado com a prancha (moldura clara): `conceitos/cova_2_modelo.png`.

```
python3 kits/cova.py --trab <pasta> --formas   # superfícies, pesos e malhas (--pecas peito pes: só essas)
python3 kits/cova.py --trab <pasta> --pintar   # imagens
python3 kits/cova.py --trab <pasta> --gravar   # glb/ e glb_leve/
python3 kits/cova.py --trab <pasta> --folha    # conceitos/cova_2_modelo.png
```

| Peça | O que é | Cheia (triângulos, imagem, peso) | Leve (triângulos, imagem, peso) | Teto da leve |
|---|---|---|---|---|
| `cabeca_cova_t1` | capuz de couro pregado e cosido, corda cruzada, boca coberta | 4 997, 1024, 697 KB | 1 845, 512, 189 KB | 1 850 |
| `peito_cova_t1` | arreio em X, argola e ganchos, meada, ombreira de pregos, nó aceso, vértebras | 13 388, 1024, 1 079 KB | 4 853, 512, 329 KB | 4 950 |
| `bracos_cova_t1` | luvas de corda | 3 486, 1024, 540 KB | 1 059, 512, 152 KB | 1 150 |
| `pernas_cova_t1` | duas tampas de caixão com escrita acesa | 1 344, 1024, 425 KB | 656, 512, 127 KB | 1 050 |
| `pes_cova_t1` | tamancos de bico de ferro | 2 531, 512, 235 KB | 696, 256, 82 KB | 850 |
| soma | | 25 746 | 9 109, 879 KB | 9 850, 900 KB |

Conjunto leve com o corpo (16 250) e a arma mais pesada (3 898): **29 257** de 30 000, 7 desenhos.

**Como é feito.** Como o Manto. Mais três coisas: as cordas são cilindros lisos e a torção está na imagem; cada tampa é uma tábua, com os pesos calculados para a deixar pousada
na saia em todas as ações; o arreio não segue a cabeça e quase não segue os braços, para as tiras não esticarem.

**Luz.** Só acendem a escrita das tampas e o nó das costas: a imagem já traz a cor, com força **1,25**. Não multiplicar pela `#3DFFC4`.

**Outras linhas.** Vistas com `t1`, `t3`, `t6`, `t1b` e `manto_t1`, nos dois sentidos, em `idle-loop`, `scythe_spin` e `ult_tenebrae`: assentam. Com o `cabeca_manto_t1`, uma ponta
da tira aparece dentro da boca do capuz na `ult_tenebrae`.

**Folgas das armas** (leve, a cada 0,05 s): castiçal, Foice e Varinha não tocam no capuz, no arreio nem nas tampas, salvo o castiçal no capuz no primeiro instante da `drink_run`.
O mais perto é a haste do castiçal na `run-loop`, a cerca de 15 mm do arreio.

**O que se nota de perto:** com o braço esquerdo erguido (`attack`, `snuff`, `ult_tenebrae`) a mozeta dobra-se e tapa parte da meada; na `dash` (0,60 a 0,70 s) e na `death` a tampa
direita entra na saia: fica tapado até um quinto da frente na `dash` e um quarto na `death`.
