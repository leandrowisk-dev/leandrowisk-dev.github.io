# Kits: como as peças são feitas e trocadas

O desenho das peças está em `../kits.md` e `../kits.json`: a roupa não muda; trocam 5 encaixes de peças rígidas e a arma,
em 6 níveis. Aqui está a máquina. **Situação: rascunho** (formas e materiais; sem textura pintada).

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
cor por vértice (`COLOR_0`).

## Arquivos
| Arquivo | O que faz |
|---|---|
| `kits.py` | abre a cena, separa as peças atuais, chama os geradores, leva a arma para a mão e exporta |
| `comum.py` | caixa de ferramentas: materiais do `kits.json`, `folha` (placa por campo de distância), `cinta`, `varrer`, `cristal`, `vela`, `corda`, `rebites`, pesos, `Contexto` |
| `cabeca.py`, `peito.py`, `bracos.py`, `pernas.py`, `pes.py` | um gerador por encaixe |
| `arma.py` | setor Props: `modelar(nivel, contexto)` devolve `{parte: [objetos]}` no referencial da pega |
| `pintura.py` | pintores de textura, para o acabamento |

## Escrever uma peça
`modelar(nivel, ctx)` devolve a lista de malhas em T-pose, já pesadas.
- `ctx.mat("ouro")`: material do nível, pelo nome na paleta do `kits.json`. Um material por malha.
- `ctx.arvore("capuz")`: superfície de uma peça do corpo, para apoiar e medir. `ctx.posar()` volta à T-pose.
- Peso: `prender_na_pose` (rígida num osso), `prender_ponto` (rígida, com os pesos de um ponto do pano), `espelhar`.
- Camadas longas sobrepostas (aro, friso, faixa acesa) saem de `cinta`, com a mesma divisão; reduzidas em separado, uma fura a outra.
