# Kits: como as peças são feitas e trocadas

O desenho das peças está em `../kits.md` e `../kits.json`: a roupa não muda; trocam 5 encaixes de peças rígidas e a arma,
em 6 níveis. Aqui está a máquina. **Situação:** nível 6 pintado; os
outros em rascunho (cor por vértice).

## Gerar
```
VENANCIO_BLEND=/caminho/venancio.blend python3 ../modelo.py                 # uma vez: cena pronta do visual atual
python3 kits.py --base /caminho/venancio.blend --corpo --atual              # corpo.glb + peças do nível 0 (visual atual)
python3 kits.py --base /caminho/venancio.blend --nivel 1,2,3,4,5,6          # todas as peças (perto de 4 min)
python3 kits.py --base ... --nivel 4 --encaixes peito,cabeca --saida /tmp/x # teste rápido
python3 kits.py --base ... --nivel 4 --variante marfim                      # mesma forma, outra cor: <encaixe>_t4m.glb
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
cor por vértice (`COLOR_0`) nos níveis em rascunho e na textura nos pintados.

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
- **Superfície** (nome na paleta do `kits.json`) → pintor e parâmetros: `chapa_forjada` (martelo, fio gasto, fuligem na
  fresta), `osso_poroso` (fosco, grão ao longo do osso, poros), `luz_viva` (margem em brasa, núcleo claro). A cor vem do
  `kits.json`; `beira` e `sujo` são os tons do gasto e da sujeira.
- **Rachadura:** o gerador desenha as linhas com `C.rachaduras`, como sempre. Na hora de pintar, a tirinha acesa vira guia, some da
  malha (nomes em `TIRINHA`) e a chapa sai sem o sulco. A linha entorta com um ruído do espaço, igual nas placas vizinhas, e
  por isso continua de uma para a outra. `rachas_soltas` põe rachadura em peça que não tem linha desenhada.
- **Luz derramada** (`derrama`): só das frestas grandes, só no que está virado para elas.
- **AO:** raio dentro do encaixe, somado ao `ao` por vértice (que já conhece o pano por baixo).
- **Bater da luz** (1,2 s no nível 6): multiplicar a força da emissão no motor; o mapa já separa o que acende.
