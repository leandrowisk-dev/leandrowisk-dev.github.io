# O mundo aberto: como está feito

Cena para andar: `projeto/cenas/mundo.tscn` (script `mundo/passeio.gd`). O jogo de luta (`cenas/principal.tscn`) não mudou.
Números em `dados/mundo.json` e `dados/locais.json`. Coordenadas: `Vector2(x, z)` com `z = -avanço`; `Regiao.em3(c)` vira `Vector3`.

## Arquivos em `projeto/mundo/`
| Arquivo | Faz |
|---|---|
| `gerador.gd`, `planta.gd` | Sorteia um lugar (6 traçados) e guarda casas, ruas, quarteirões, grupos, portas, chefe |
| `regiao.gd` | Junta lugares, rio, estradas, paisagens, lavouras, locais e encontros da região |
| `locais.gd` | Os 7 locais. Tipo novo = uma função registrada em `tipos` |
| `terreno_mundo.gd` | Onde se pisa e por onde se vai. Mesma interface de `Terreno` |
| `blocos.gd`, `chao.gd` | Põe em cena só os blocos de 20 m por perto; baixa a casa que tapa alguém |
| `casario.gd`, `casario_do_campo.gd`, `pedreiro_mundo.gd` | Desenho de cada peça (função `_nome` = campo `oque`) |
| `corrupcao.gd`, `ceu.gd` | A mancha (textura que todo sombreador lê) e a luz em 4 passos |
| `estado_do_mundo.gd` | O que foi tomado e descoberto, força, aviso, viagem, guardar |
| `cortejo.gd`, `lacaio_do_mundo.gd` | Exército em filas de 3; fila única onde não cabe |
| `mapa.gd`, `folha_do_mapa.gd`, `seta_do_mundo.gd`, `tela_do_mundo.gd` | Mapa, seta e tela do passeio |
| `ritmo_de_animacao.gd` | Anima quem está longe em quadros alternados |

## Ligar a luta
```gdscript
var regiao := Regiao.criar()
var mancha := Corrupcao.new(regiao)          # chame mancha.passo(delta) a cada passo
var estado := EstadoDoMundo.new(regiao, mancha, ceu)
var blocos := Blocos.new(regiao, mancha)     # blocos.foco e blocos.observados
partida.terreno = regiao.terreno             # serve a Frade, Lacaio e Campones
```
- **Grupos:** `lugar.quarteiroes[i]["grupos"]` = `{id, posto, membros: [{c, capataz}], portas}`. `portas` é por onde sai o reforço.
- **Outros pontos:** `quarteiroes[i]` tem `c` (marco), `sino` (`Vector2.INF` se não há) e `bau`. O lugar tem `chefe` `{tipo, c, guarda}`,
  `praca` `{c, r}` e `tranqueiras` `{id, c, giro, larg, vida}`. Na estrada: `regiao.encontros`.
- **Tranqueira sem vida:** `blocos.abrir_tranqueira(id)` abre o caminho e rola a lenha.
- **Quarteirão tomado:** `estado.corromper(lugar, quarteirao)`. **Dobre completo:** `estado.tomar(lugar, escolha)`. **Retomada:** `estado.perder(lugar)`.
- **Chão frio:** `estado.quarteirao_e_dele(c)`. **Força e aviso:** `estado.forca(lugar)`, `estado.aviso(lugar, contas_ganhas)`.
- **Guardar:** `estado.to_dict()` e `estado.from_dict(d)`.

## Ligar as atividades dos locais
- `estado.andar(posicao)` a cada passo descobre a 30 m e dá os sinais `local_descoberto`, `entrou_no_local` e `saiu_do_local`.
- `estado.usar(posicao)` dá `usou_no_local(local, ponto, onde)`; `ponto` é `cova`, `laje`, `vela`, `forno`, `comporta`, `bau` ou `usar`.
- `local["pontos"]` tem todas as posições; `local["regra"]` é a linha do tipo em `locais.json`.
- Sem modelo nenhum, só marcados: `regiao.animais` (por bicho), `regiao.gente`, `regiao.nomes`.

## Conferir
- Rápido, só o mundo: `godot --headless --path projeto --fixed-fps 60 res://testes/rodar_mundo.tscn [-- parte_do_nome]`.
- Custos: `testes/medir_blocos.tscn`, `testes/medir_mundo.tscn` e `testes/medir_multidao.tscn`.
- Fotos: roteiros `mundo-*.json`. O passo `{"cena": "cenas/mundo"}` do robô troca de cena; `testes/vista.tscn` mostra os seis tipos de cima.

## Medidas (nesta máquina, sem celular de verdade)
| O quê | Medido | Teto |
|---|---|---|
| Só cenário, pior das 7 cenas medidas | 33 desenhos, 14 mil triângulos | 45 e 45 mil |
| Praça de Pedralva: Venâncio, 7 lacaios, 8 inimigos, 3 corpos | 107 desenhos, 206 mil triângulos | 150 e 250 mil |
| Animar 18 figuras, por quadro | 0,37 ms; com quadros alternados, 0,31 ms | |
| Criar a região inteira | 0,5 s | |
| Montar um bloco, repartido em fatias de 2,2 ms | metade até 7 ms, pior 15 ms | |
