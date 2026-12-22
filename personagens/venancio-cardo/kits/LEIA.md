# Kits: como as peças são feitas e trocadas

O desenho das 36 peças está em `../kits.md` e `../kits.json`. Aqui está a máquina.

## Gerar
```
VENANCIO_BLEND=/caminho/venancio.blend python3 ../modelo.py        # uma vez (~10 min): cena pronta do nível 3
python3 kits.py --base /caminho/venancio.blend --corpo             # corpo.glb: o que nunca troca + animações
python3 kits.py --base /caminho/venancio.blend --nivel 4           # as 6 peças do nível 4
python3 kits.py --base ... --nivel 4 --encaixes peito --px 512 --saida /tmp/x   # teste rápido de uma peça
```

## O que sai
`glb/corpo.glb` e `glb/<encaixe>_t<nível>.glb`, com encaixe = `cabeca`, `peito`, `bracos`, `pernas`, `pes`, `arma`.
Todos trazem o MESMO esqueleto (mesmos nomes, mesma T-pose). Só o `corpo.glb` traz animação.

**Trocar uma peça** = tirar a malha do encaixe e pôr a outra no esqueleto do corpo. O pano, as correntes e as
placas mexem sozinhos, porque os ossos `sec_` já estão animados nos clipes do corpo.
- Godot: a malha (`MeshInstance3D`) entra como filha do `Skeleton3D` do corpo; a `Skin` casa os ossos por nome.
- Unity: `SkinnedMeshRenderer.bones` recebe os ossos do corpo com os mesmos nomes.
- three.js: `mesh.bind(new Skeleton(ossosDoCorpo, mesh.skeleton.boneInverses), new Matrix4())`.

## Escrever um nível (`nivel_<n>.py`)
Tudo é opcional; vazio = igual ao nível 3.

| Nome | O que é |
|---|---|
| `COR` | troca cores do `materiais.COR` (pano, faixa, linha, madeira...) |
| `LARG` | troca a largura (m) da faixa da beirada: `habito_saia`, `manga_esquerda`, `mozeta`, `capuz` |
| `TIRAR` | `{"peito": ["escapulario_franja", ...]}`: peças do nível 3 que somem |
| `aparar(ctx)` | mexe nas malhas já separadas: `ctx.ob["pernas"]` é a lista de objetos do encaixe |
| `modelar(ctx)` | devolve `{"peito": [objetos]}`: peças novas em T-pose, já pesadas (`humano.prender` ou `volume.vestir_na_pose`) |
| `PINTORES` | `{"<material>": dict(pintor=f, n=1024, n_nrm=1024, pal="#hex", emissao=None)}`; o valor pode ser `f(encaixe) -> dict` |

- Material novo: `ctx.material("ouro", "#E8C67A", metal=1)`; o `pal` é o TETO da cor, a pintura só escurece.
- Medir ou apoiar algo numa peça existente: `ctx.solta("mozeta")` devolve uma cópia só dela, com pesos.
- Pintores prontos em `pintura.py`: `metal`, `tingido`, `linho`, `luz`, `cristal`, e as réguas `painel`, `barra`, `curva`, `bordar`.
- Rígidas: `estudio/volume.py` (campo de distância), como o `armadura.py`. Nunca primitiva solta.
