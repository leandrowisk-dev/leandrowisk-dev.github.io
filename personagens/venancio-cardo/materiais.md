# Venâncio Cardo: materiais e texturas

**Um caminho só: cada peça é pintada na COR, em metros, num atlas próprio** (desenho do pano,
sombra da prega, AO por raio, trama fio a fio, quina gasta). O sistema antigo de variantes de
desgaste, lama e ladrilho por material saiu.

- `estudio/texturas.py`, seção 7: `pintar_pecas` (empacota → assa o AO → pinta), `trama_fios`,
  `beirada`, `relevo_vertice`, `assar_ao`, `ligar_pintura`.
- `personagens/venancio-cardo/materiais.py`: as cores (`COR`), quem pinta o quê
  (`itens_pintados`, `itens_armadura`) e os pintores (`pinta_*`).
- `licencas.md` é gerado a cada build. Só CC0 (Poly Haven) e procedural.

## Portador: por que há material `osso__...` em pano preto
A textura glTF só **escurece** a cor do material. Para ter desenho claro em pano escuro, o
material precisa de uma cor de base mais clara que o pano. Por isso o escapulário preto, a
túnica carvão, o capuz e o couro do cinto usam a cor `osso` como **teto** e a cor que se vê está
no atlas. O inspetor confere só o teto, **não a cor final**. A cor final é a da tabela.

| Material | Peça | Cor que se vê | Atlas | mm/texel |
|---|---|---|---|---|
| `osso__tunica` | saia e manga pendente | carvão frio #3B3B43; faixa #7F786A entre vivos #18171C | 2048 + normal 2048 | 1,0 |
| `osso__escapulario` | escapulário, frente e costas | preto #18171C; faixa dupla e bordado #8F8771 | 2048 + normal 2048 | 0,6 |
| `osso__la` | capuz, cauda e mozeta | cinza-osso quente #7A7367; debrum #201E23; pesponto #A29A86 | 2048 + normal 2048 | 0,6 |
| `habito` | tronco, manga direita, meias | carvão #3A393F (teto) | 1024 + normal | 1,5 |
| `habito__avesso`, `cinza_mortalha__avesso` | avessos | × 0,45 e × 0,42, mais AO | 512 | 3–4 |
| `tinta_preta` | forro do capuz, avesso do escapulário | quase preto | 512 | 2,6 |
| `osso__placa` | ombreiras | osso seco, veio, poro, fossa e quebra escuras | 1024 + ORM + normal | 0,6 |
| `ferro__negro` | moldura, rebite, fivela, argola, grade | #8A8C90 × ~0,25, quina × 0,6–0,9; metal 1; rug. 0,38 | 1024 + ORM + normal | 0,5 |
| `osso__correia` | cinto, correias, braçadeira | couro #4A352A × ~0,6, borda × 1,35, pesponto #8C7B5E, furos | 1024 + ORM + normal | 0,5 |
| `couro` | cordão da braçadeira | #4A352A | 256 | 0,5 |
| `ferro` | sino, corrente, ferragem do livro e do cajado | pátina escura metálica, quina clara | 1024 + ORM + normal | 0,4 |
| `cinza_mortalha__madeira` | haste | freixo queimado, veio, sulco | 1024 + ORM + normal | 0,6 |
| `cinza_mortalha__couro` | livro, amarras | #211A15, quina #5A4D3F | 1024 + ORM + normal | 0,7 |
| `osso`, `osso__velho` | crânios, coluna, franja, rosário | cavidade e fendas em #5A4E3A | 1024 / 512 | 0,5–0,7 |
| `cinza_mortalha__corda` | corda | cinza, fundo escuro entre as pernas | 512 | 2,2 |
| `pele`, `necrose`, `cinza_mortalha__pelo` | corpo | rosto × 0,27 na sombra do capuz | 1024 / 512 | 0,5–0,9 |
| `olhos` | olhos | íris e anel acesos, branco escuro (emissão 2,0) | 256 | 0,4 |
| `espectral` | veias, órbitas, runa, tinteiro | #3DFFC4 na emissão (1,0), difusa quase zero | 256 | — |
| `espectral__alma` | almas | núcleo claro → verde → ponta transparente (emissão 1,25) | 256 PNG com alfa | — |

Ladrilho, como antes: `cinza_mortalha` (linho dos pés e da faixa do braço), chifre, pena,
folhas do livro, fita, pontas dos dedos.

**Panos:** rugosidade 0,96 constante (sem mapa) e especular × 0,25 (`KHR_materials_specular`,
gravado no `.glb`).

**Emissão:** o design pede 16 (olhos) e 5 (espectral). Sem tone mapping isso estoura dois canais
e o verde vira ciano ou branco, então o `materiais.py` baixa. Em engine com bloom, suba lá.

## O desenho no pano
- **Saia e manga pendente:** faixa cinza-osso de 4,6 / 3,4 cm entre vivos pretos, pesponto em cima
  e embaixo, fio solto a 6,4 cm; costura das costas e 4 nesgas; sarja em espinha-de-peixe.
- **Escapulário:** faixa dupla no contorno (1 cm e 3 mm) e, no rodapé, lápides com **um traço por
  irmão enterrado: 7 × 3 na frente + 5 × 4 atrás = 41** (roteiro).
- **Capuz e mozeta:** debrum preto com pesponto claro, costura do meio rebatida.
- **Prega:** × (1 − 0,34·(1 − `pano_prega`)), crista × 1,10. Sem o atributo, usa o relevo medido na malha.

## Atributos usados (nenhum número de vértice, nenhuma coordenada fixa)
`peca`, `pano_folha`, `pano_borda`, `pano_barra`, `pano_st`, `pano_m`, `pano_perim`, `pano_prega`;
na armadura, `quina`, `cavidade`, `ao`, `carta_a`, `carta_b`. Aceita ainda `placa_borda` e
`placa_s` (m). Faltando um deles, só o detalhe que depende dele some.

O UV: a 1ª camada é o atlas; a 2ª (`UV_metros`) tem 1 unidade = 1 m, para detail map no motor.

## Trocar
- **Cor:** dicionário `COR`. Nada pode passar do teto; o log mostra `acima_do_teto` por material.
- **Desenho:** a função `pinta_*` da peça. **Resolução:** `n` e `n_nrm` em `itens_pintados`.
- **Peça nova:** crie o material `<cor da paleta>__<nome>` e acrescente um item com um pintor.
