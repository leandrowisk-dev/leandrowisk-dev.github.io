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
  atrás da faixa sai da malha, para não a furar. A emissão a 52° fica com a mesma soma da cheia (até 5% de diferença nos kits inteiros).
- Rebite, runa, veia, linha de página e trama são pintura e relevo na textura, não malha.

| Arquivo | O que faz |
|---|---|
| `leve.py` | orçamento por peça, o que é visto em todas as ações, linha de comando |
| `leve_malha.py` | leitura do `.glb`, pose, redução que olha várias poses ao mesmo tempo, forro do pano (cópia da folha de fora, com os mesmos pesos: não a atravessa) |
| `leve_textura.py` | UV, leitura da cheia para a textura, gravação |
