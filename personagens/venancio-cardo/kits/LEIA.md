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
