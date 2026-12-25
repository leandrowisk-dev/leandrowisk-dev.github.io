# Elvira Moreiras: materiais (EM PAUSA desde 2026-12-25)

**A pintura final não está aplicada.** Os `.glb`, `.fbx` e as imagens da pasta são os do modelo aprovado, com a pintura provisória. Pausa pedida pelo Diretor.

## Feito
- `materiais.py`: rascunho completo dos pintores de todas as peças, da máscara e das variações. Só foi verificada a sintaxe: **nunca correu**, e nenhuma escolha abaixo foi vista em imagem.
- Conferido na leve: a UV que o modelo gera é a do `.glb` da pasta (diferença 5e-08), por isso a etapa `base` do comum serve para ela.

## Escolhas do rascunho, por provar
| Ponto pedido | O que o rascunho faz |
|---|---|
| Lenço lido como pele ou cabelo ruivo | base #93503C em vez de #A8705A (que passa a crista), trama de 1,9 mm, dobras fundas a sair do nó, ourela crua de 5 mm |
| Castanho igual ao da Guiomar | saia avelã #866A47 (design #7B6048), corpete mais fundo #694F37; a Guiomar é #665040 |
| Vassoura | ramos claros e escuros alternados por tufo, pontas #CDB37F gastas, dois cordéis cosidos, vime claro no atado |
| Rodilha | cordões torcidos, sulco fundo, buraco #33271E a escurecer para a beira |
| Barras do avental | trama canelada com picadas, beira fio a fio, bainha puída e com terra |
| Olhos da leve | uma amêndoa igual dos dois lados; o resto do buraco da malha fica pele |

**Variações: máscara**, sem mexer na UV. Vermelho = saia e corpete, verde = lenço, azul = riscas, vermelho e verde juntos = cabelo. Tons do `design.md`, secção 6, com os fatores recalculados para as bases novas.

## Falta
1. Etapa `base` das duas versões (a da leve foi interrompida e apagada; a da cheia não começou).
2. Pintar, ver e corrigir; aplicar; gravar as duas máscaras e fotografar variações.
3. Refazer `preview.png`, `vistas.png`, `rig_teste.png`, `tpose.png` e `tamanho_jogo.png` (42°, com Maria, Guiomar e Senhorinha); criar `materiais.png` e `licencas.md`.
4. Inspetor nas duas versões; comparar malha, UV, ossos e pesos com o modelo aprovado; `_leve.glb` com folga para sete ações até 1,2 MB.

Texturas de fora previstas, ainda não usadas (Poly Haven, CC0): `caban`, `hessian_230`, `fabric_leather_02`.

## Próximo passo
```
bash estudio/setup.sh
python3 personagens/camponeses/comum/materiais.py base   elvira-moreiras leve            # e depois cheia
python3 personagens/camponeses/comum/materiais.py pintar elvira-moreiras leve rapido     # primeira prova: corrigir o que falhar no rascunho
```
Só depois de vista e corrigida: `pintar` sem `rapido`, `aplicar`, e `materiais.py mascara`.
