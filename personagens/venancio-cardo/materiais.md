# Venâncio Cardo: materiais e texturas

**Um caminho só: cada peça é pintada na COR, em metros, num atlas próprio** (desenho do pano,
sombra da prega, AO por raio, trama fio a fio, quina gasta). O sistema antigo de variantes de
desgaste, lama e ladrilho por material saiu.

- `estudio/texturas.py`, seção 7: `pintar_pecas` (empacota → assa o AO → pinta), `trama_fios`,
  `beirada`, `relevo_vertice`, `assar_ao`, `ligar_pintura`.
- `personagens/venancio-cardo/materiais.py`: as cores (`COR`), quem pinta o quê
  (`itens_pintados`, `itens_armadura`) e os pintores (`pinta_*`).
- `licencas.md` é gerado a cada build (`escrever_licencas`). Só CC0 (Poly Haven) e procedural; inclui a pintura
  dos kits e a base humana do MakeHuman.

## Portador: por que há material `osso__...` em pano preto
A textura glTF só **escurece** a cor do material. Para ter desenho claro em pano escuro, o
material precisa de uma cor de base mais clara que o pano. Por isso o escapulário preto, a
túnica carvão, o capuz e o couro do cinto usam a cor `osso` como **teto** e a cor que se vê está
no atlas. O inspetor confere só o teto, **não a cor final**. A cor final é a da tabela.

| Material | Peça | Cor que se vê | Atlas | mm/texel |
|---|---|---|---|---|
| `osso__tunica` | saia e manga pendente | carvão frio #3B3B43; faixa #7F786A entre vivos #18171C | 2048 + normal 2048 | 1,0 |
| `osso__escapulario` | escapulário, frente e costas | preto #18171C; faixa dupla e bordado #8F8771 | 2048 + normal 2048 | 0,6 |
| `osso__la` | capuz e mozeta | cinza-osso quente #7A7367; debrum #201E23; pesponto #A29A86 | 2048 + normal 2048 | 0,6 |
| `habito` | tronco, manga direita, meias | carvão #3A393F (teto) | 1024 + normal | 1,5 |
| `habito__avesso`, `cinza_mortalha__avesso` | avessos | × 0,45 e × 0,42, mais AO | 512 | 3–4 |
| `tinta_preta` | forro do capuz, avesso do escapulário | quase preto | 512 | 2,6 |
| `osso__placa` | ombreiras | osso seco, veio, poro, fossa e quebra escuras | 1024 + ORM + normal | 0,6 |
| `ferro__negro` | moldura, rebite, fivela, argola, grade | #8A8C90 × ~0,25, quina × 0,6–0,9; metal 1; rug. 0,38 | 1024 + ORM + normal | 0,5 |
| `osso__correia` | cinto, correias, braçadeira | couro #4A352A × ~0,6, borda × 1,35, pesponto #8C7B5E, furos | 1024 + ORM + normal | 0,5 |
| `couro` | cordão da braçadeira | #4A352A | 256 | 0,5 |
| `ferro` | sino, corrente, ferragem do livro e do cajado | no cajado e no sino, ferro batido #4B4B50, óxido #5C361F só nas frestas, fio #8A8C90; no resto, pátina escura e quina clara | 1024 + ORM + normal | 0,35 |
| `cinza_mortalha__madeira` | haste, raízes e tutano do cajado | freixo queimado: fundo #0B0908, meio #2E251D, aresta #665944 | 1024 + ORM + normal | 0,7 |
| `cinza_mortalha__linho` | tira de mortalha na haste | #5A5347 encardido em #2F271E | 512 + normal | 0,3 |
| `cinza_mortalha__couro` | livro, amarras | #211A15 (capa do livro x 0,35), quina #5A4D3F; specular 0,13 | 1024 + ORM + normal | 0,7 |
| `osso` | crânio do abade e anel do Tomé, coluna das costas, franja, rosário | cavidade e fendas em #5A4E3A; no cajado, #241A10, e a luz das órbitas na emissão | 1024 + ORM + normal 512 + emissão | 0,5–0,7 |
| `osso__velho` | coluna do cajado e crânio do cinto | madeira que vira osso | 1024 + ORM + normal | 0,6 |
| `cinza_mortalha__corda` | corda | cinza, fundo escuro entre as pernas | 512 | 2,2 |
| `pele`, `necrose`, `cinza_mortalha__pelo` | corpo | rosto × 0,27 na sombra do capuz | 1024 / 512 | 0,5–0,9 |
| `olhos` | olhos | íris e anel acesos, branco escuro (emissão 2,0) | 256 | 0,4 |
| `espectral` | veias, órbitas, runa, tinteiro | #3DFFC4 na emissão (1,0), difusa quase zero; órbitas e anel do cajado em brasa (núcleo #EDFFF8, beira #0A5F49) | 512 | — |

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
- **Rodapé do escapulário:** `_regua_rodape` mede a altura no mundo (a barra pendurada é reta; a UV e a coluna `st`
  ondulam com as dobras). As lápides ficam entre os fios finos com a mesma folga dos dois lados; o canto da moldura é redondo.
- **Capuz e mozeta:** debrum preto com pesponto claro, costura do meio rebatida, da barra da mozeta até o debrum da testa.
- **Prega:** × (1 − 0,34·(1 − `pano_prega`)), crista × 1,10. Sem o atributo, usa o relevo medido na malha.
- **Dobra gravada (saia, manga pendente, escapulário):** `_dobra` soma o `pano_prega` ao relevo da folha de fora em duas escalas
  (`DOBRAS`). `CONTRASTE` dá o fator e o matiz do fundo (escuro, frio) e da crista (clara, quente); `NIVEL` mantém a cor média à vista a
  menos de 5% do que era. Crista um pouco puída e poeira leve nos ~13 cm da barra (`COR["poeira"]`).
- **Capuz e mozeta:** só a prega acima e `_vinco`, uma sombra fraca (até −24%) onde a malha afunda mais de 4 mm em 8 cm. Não use
  `_dobra` neles: esticado até a amplitude cheia, o relevo pequeno vira mancha.

## O cajado (Báculo da Espinha)
A pintura sai das **mesmas fórmulas da forma** (`cajado.py`): cada vértice guarda a posição de desenho.
- **Madeira:** o veio segue a fase torcida dos sulcos e desvia dos nós; o mapa de raios denso da haste vira
  sombra, aresta e normal. Polida até ~6 cm da pega.
- **41 talhos:** só na textura (`cajado.talhos_tabela`): fundo preto abaixo do meio, face de cima clara,
  comprimento, altura e ângulo variando; o 10º de cada dezena é mais comprido.
- **Madeira → osso:** `OSSO_DA_VERTEBRA` (0,10 / 0,34 / 0,58 / 0,80 / 0,95 / 1...) diz quanto cada vértebra já é osso. O
  preto entra em línguas ao longo do corpo, primeiro pelas cavidades; a crista e a ponta clareiam antes.
- **Cada vértebra** sorteia o seu amarelo e a sua sujeira. Trinca grande só em `RACHADAS` (4, 6 e 9).
- **Luz derramada:** cada lente clareia, na emissão do `osso`, só o que está virado para ela, até ~2 cm.
- **Ferro:** `_ferro_forjado` cobre ponteira, virola, gancho, cravos e sino. Livro e corrente seguem como antes.

**Outro tom:** cada cor é uma entrada em `COR`. Quem troca a madeira troca também `madeira_mao` e
`madeira_talho`; para outra luz, `brasa_nucleo`, `brasa` e `brasa_beira` (o verde das veias acompanha `brasa`).
Os níveis 1 a 6 do `kits/kits.py` têm pintores próprios (`kits/pintura.py`, seção abaixo); o nível 0
(`--atual`) leva o cajado com esta pintura. Peça sem os atributos (`caj_v` = 0): madeira com veio no eixo
comprido, osso comum. Vértebra que não nasce de madeira: `cajado.vertebra(..., ordem=6)` ou mais.

## Kits de armadura (níveis 1 a 6)
Pintados por `kits/pintura.py`, tudo gerado pelo estúdio (nenhuma textura baixada). Um material por encaixe,
`kit<nível>_<encaixe>`: cor, ORM, normal e emissão. Pintores e parâmetros em `kits/LEIA.md`, "Pintar um nível".

| Nível | Superfícies | Escala do detalhe |
|---|---|---|
| 1 Couro | couro, corda, bronze, osso cru, madeira | grão de 3,4 mm, fio da corda 2,6 mm, veio 5,5 mm esticado 14 vezes |
| 2 Ferro | ferro batido, rebite, cera, pavio, couro, osso | martelada 16 mm, ferrugem a até 3 mm da junta |
| 3 Aço | aço, latão, couro, osso polido, tinta | barba da pena a cada 4,6 mm (8,5 nas chapas) |
| 4 Gravado | aço escurecido com trepadeira de ouro, ouro, osso, pergaminho | ladrilho de 92 mm, reduzido por peça (0,36 a 0,92); relevo ~1 mm |
| 5 Encantado | prata, esmalte com letras acesas, cristal, 3 ossos | letra de 14 a 21 mm, traço de ~3 mm |
| 6 Abismo | metal preto, osso negro, luz, núcleo | martelada 17 mm, rachadura de 2 a 5 mm |

| Encaixe | Lado | Texel | `.glb`, níveis 1 a 6 (MB) |
|---|---|---|---|
| peito | 1024 | ~1 mm | 2,5 a 3,0 (rascunho: 1,2 a 1,6) |
| arma | 1024 | 0,9 a 1,3 mm | 1,7 a 2,4 (0,8 a 1,5) |
| cabeça | 1024 | 0,5 a 0,7 mm | 1,0 a 1,7 (0,2 a 0,4) |
| braços, pernas, pés | 512 | 0,8 a 1,1 mm | 0,3 a 0,8 cada |
| **conjunto** | | | 6,9 a 8,8 (3,1 a 4,0) |

**Trocar:** cor → `kits.json`; gasto e sujeira → `NIVEIS` em `pintura.py`; depois `kits.py --nivel N`. O `corpo.glb` não muda.

**Sombra no pano:** `ao_sem_trocaveis` assa o AO dos panos sem as peças que trocam (`TROCAVEIS`) e devolve só 30%
(`CONTATO`) da sombra delas, borrada. Vale no próximo `modelo.py`.
Saia, manga, capuz e mozeta (`SOLTOS`) usam o AO do próprio pano: a sombra do escapulário, do livro e do crânio ficava em blocos na
saia e saía do lugar no andar. Restam 35% dela, bem borrada (`CONTATO_SOLTO`).

**Teste em cópia:** copie a pasta `estudio/` de verdade. Com link simbólico, a cópia grava as imagens na mesma pasta
`estudio/vendor/texturas/gerado/` do projeto, e as cenas `.blend` guardadas passam a mostrar o teste.

## Atributos usados (nenhum número de vértice, nenhuma coordenada fixa)
`peca`, `pano_folha`, `pano_borda`, `pano_barra`, `pano_st`, `pano_m`, `pano_perim`, `pano_prega`;
no cajado, `caj_p`, `caj_c`, `caj_l`, `caj_v` (ver o topo do `cajado.py`), `quina`, `cavidade`; na armadura, `quina`, `cavidade`, `ao`, `carta_a`, `carta_b`. Aceita ainda `placa_borda` e
`placa_s` (m). Faltando um deles, só o detalhe que depende dele some.

O UV: a 1ª camada é o atlas; a 2ª (`UV_metros`) tem 1 unidade = 1 m, para detail map no motor.

## Trocar
- **Cor:** dicionário `COR`. Nada pode passar do teto; o log mostra `acima_do_teto` por material.
- **Desenho:** a função `pinta_*` da peça. **Resolução:** `n` e `n_nrm` em `itens_pintados`.
- **Peça nova:** crie o material `<cor da paleta>__<nome>` e acrescente um item com um pintor.
