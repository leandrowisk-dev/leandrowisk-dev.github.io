# Vilar do Ermo: técnica

## Mapa (`projeto/`)
| Pasta | O que há |
|---|---|
| `cenas/aquecimento.gd` | Tela de carregamento: usa tudo uma vez antes da abertura (ver Aquecimento) |
| `cenas/principal.gd` | O jogo: abertura, pausa, mapa, bolsa, escolhas, vitória do vale, salvar. Cria a `Jornada` e entrega a tela, câmera e som |
| `jogo/` | Só regra (abaixo) |
| `mundo/` | Cenário, caminho, corrupção, mapa. Ver `mundo.md`. `cenas/mundo.tscn` é o campo de prova do cenário |
| `arte/` | Só desenho: `efeitos`, `tranqueira`, `anel`, `seta`, `sombra_simples`, `pedreiro` |
| `interface/` | `hud`, `medidor`, `botao_acao`, `barra_do_chefe` (também a do dobre), `numeros`, `ficha_do_heroi` (bolsa e nível), `escolha` (cartões), `conselhos` (avisos da primeira vez), `painel`, `sons_do_jogo` |
| `addons/pagina_leve/` | Só na exportação: encolhe as texturas do Venâncio |

Quem depende de quem em `jogo/`:
`Lutador` ← `Palco` ← `Frade`, `Lacaio`, `Campones` ← `Luta` ← `Bando` ← `Conquista` ← `Jornada` ← `Passeio` e `principal`.
| Arquivo | Faz |
|---|---|
| `jornada.gd` | O jogo no mundo aberto: marcos, ossário, morte, viagem, tributo, encontros, seta |
| `conquista.gd` | Uma por cidade: tranqueiras, quarteirões, sino, chefe, dobre com ondas |
| `bando.gd` | Um grupo: longe (só lista), dormindo, acordado, vencido |
| `heroi.gd`, `itens.gd` | Nível, pontos, peças e bolsa; todo número que cresce sai de `Heroi` |
| `despojos.gd` | Peças no chão, baús, prêmio de três, prêmio dos lugares |
| `guardar.gd` | O save único `user://mundo.json`: grava ao lado e troca; o ilegível vira cópia |
| `partida.gd` | A luta sem mundo: só campo de prova dos testes |

`arte.py` refaz as texturas, `sons.py` os sons.

## Dados
`regras.json` (luta básica), `rpg.json` (níveis, peças, inimigos), `mundo.json` (cidades, força, corrupção), `locais.json`.
A chave `_leia` explica as unidades. Posição = `(x, 0, -avanco)`. Save: `to_dict()` de `Jornada`, mais `conselhos` e `venceu`.

- Inimigo novo: uma linha em `rpg.json` com `base` e multiplicadores.
- Chefe de Pedralva: o Almotacé, com Domingos como par de elite (`junto`). Domingos sozinho de chefe repetiria a luta de Estêvão, sem ordem nem chamado.
- Botão novo: desenho em `interface/caras.gd`, para não gastar desenhos.

## O que mudou em `nucleo/`
- `ator.gd`: tempo da ação na física; `marco`, `soltar()`, `congelar()`, `levantar()` (sair da morte).
- `lutador.gd`: sem corpo de física; equipe e `livre_em`. `camera_jogo.gd`: `desvio` e `enquadrar_pelas_regras()`.
- `robo.gd`: dedo por `Input`; passos `espera`, `quando`, `piloto`, `cena`. `dados.gd` guarda os modelos lidos.

Servem para todo jogo: `ator.gd`, `robo.gd`, `enquadrar_pelas_regras()` e `interface/toque.gd` (o `Button` só ouve o primeiro dedo).

## Aquecimento (`cenas/aquecimento.gd`)
Na web, a placa só monta o sombreador (programa) quando o material é desenhado pela primeira vez, e o quadro espera. Por isso, antes da
abertura, tudo é desenhado uma vez por baixo do pano, na câmera e na luz do jogo, e os materiais ficam guardados (solto o último, o programa se perde).

- **Entra sozinho:** inimigo (`regras.json`, `rpg.json`), raridade, peça com modelo (`elenco.json`), som da pasta `sons/`, material de `Blocos`.
- **Entra à mão:** efeito novo em `Efeitos.ensaiar()`, pela função que o jogo usa; tela nova em `Hud.telas()` e `Hud.ensaiar()`; malha solta nova em `Aquecimento.lista()`.
- **Se alguém esquecer:** todo roteiro do robô falha com "fora do aquecimento: ..." (`principal.sem_aquecer()`), e `teste_aquecimento.gd` confere as listas.
- O relógio quase para no ensaio (`DEVAGAR`): com um quadro demorado, efeito curto sumiria sem ter sido desenhado.
- `Shader.new()` por objeto monta um programa por objeto. Divida um só, como `aviso_no_chao.gd`.
- O robô pula a espera (`Aquecimento.depressa`); o passo `{"carregando": true}` no roteiro a mostra no ritmo de verdade.

Medir na página exportada, no Chromium: `python3 jogos/vilar-do-ermo/medir_primeiro_uso.py [--nome depois] [--so jogando]`; `--comparar antes,depois`.
O que vale em qualquer aparelho é a conta de programas montados durante o jogo, que tem de ser 0. Os milissegundos são do desenho por processador.

| Chromium daqui, desenho por processador | Antes | Depois |
|---|---|---|
| 200 s de partida de verdade, com o piloto: programas montados | 46 | 0 |
| A mesma partida: quadros acima de 200 ms, e o pior | 5, 661 ms | 0, 175 ms |
| 128 primeiras vezes: programas montados | 111 | 0 |
| Pior quadro: erguer; quarteirão cai; golpe pesado do Cepo | 2150; 2450; 752 ms | 110; 83; 128 ms |
| Página aberta até poder tocar em Começar | 9,3 s | 15,5 s |

Quadro comum nessas rodadas: 90 a 210 ms, porque quem desenha é o processador.

Medido e não feito: reserva de figuras prontas. Um grupo de 6 entra em cena em 4 a 17 ms; o sombreador custava de 250 a 2.000.

## Armadilhas
- Scripts que se citam em círculo vazam ao sair ("resources still in use"). Respeite a ordem acima.
- Mudou `encolher.gd`? Apague `projeto/.godot/exported`: a Godot reaproveita a cena velha.
- Vão entre casas em que se cabe mas não se chega: `TerrenoMundo.fechar_bolsoes` tira do caminho. Sem isso um inimigo empurrado
  para lá travava o quarteirão para sempre.

## Robô: o que ele pode chamar na cena principal
- **Conferir:** `estado` (aquecendo, abertura, jogando, pausa, mapa, ficha, escolha, vitoria), `calor`, `calor_maximo`, `lacaios`, `contas`, `inimigos`, `corpos`,
  `nivel`, `pontos`, `pecas_no_corpo`, `pecas_na_bolsa`, `conquistas`, `etapa_do_casal`, `faltam(lugar)`, `onde_estou`, `marco`, `mortes`, `uso`,
  `destino_marcado`, `comecou`, `andou`, `pode_andar`, `golpeando`, `chamando`, `corpo_ao_alcance`, `inimigo_perto`, `luta_cheia`, `avancando`, `estourou`.
- **Chamar:** `dar_exercito(n)`, `dar_niveis(n)`, `dar_peca(encaixe, nivel, raridade)`, `por_em(x, avanco)`, `ir_para_lugar(id)`,
  `ir_para_quarteirao(id, i)`, `vencer_quarteiroes(id)`, `vencer_chefe(id)`, `encher_dobre`, `tomar(id)`, `matar`, `perder_calor(n)`,
  `montar_roda(n, lacaios)`, `montar_pior_quadro`, `fechar_e_abrir`, `zerar_progresso`.
- Botões por nome: `Atacar Corpo Avançar Estalar Cortejo Uso Pausa Mapa Bolsa`, `Peça N`, `Vestir`, `Desfazer`, `Aba Nível`, `Ponto <nome>`, `Opção N`.

## Piloto (`testes/piloto_mundo.gd`) e medida
`python3 jogos/vilar-do-ermo/medir_jornada.py --jornadas 16 [--ordens CVP] [--ajuste mundo:dificuldade/dano_por_forca:0.2]`
Vai à cidade da vez, busca lacaios no marco, abre lenha, toca o dobre, veste e gasta pontos. Uma tentativa acaba quando o quarteirão cai ou ele morre.
Joga melhor que gente: sabe a distância exata e nunca se perde.

Mediano misturando, 16 jornadas por ordem, 48 ao todo, nenhuma travada (C = Casal, V = Vilar, P = Pedralva):
| Ordem | Pior quarteirão | Pior chefe | Minutos | Nível ao fim | Calor médio ao fim de cada parte |
|---|---|---|---|---|---|
| C, V, P | 100% | 100% | 2,2 + 4,7 + 7,7 | 8 | 92, 80 e 71% |
| C, P, V | 100% | 100% | 2,2 + 7,3 + 4,8 | 8 | 93, 67 e 66% |
| V, C, P | 89% (Vilar) | 100% | 5,4 + 2,7 + 7,4 | 8 | 77, 78 e 68% |

| Outro piloto | Resultado |
|---|---|
| Só colhe, sem os lacaios de graça do ossário (8) | Nenhum lugar: sem lacaio não há dobre |
| Só colhe, mas usa os do ossário (8) | Casal e Vilar sim (Vilar em 8,3 min, contra 4,7), Pedralva nunca em 20 min |
| Aprendendo, esquiva 0,35 e vagar 2, só o Casal (12) | 100% tomam, em 2,6 min |

Tentado: `dano_por_forca` 0,28 com 4 pessoas de casa em Pedralva derruba um quarteirão para 53%; 0,14 deixa tudo em 100% e folgado.

## Peso
- Pior quadro permitido (roteiro `peso`): 120 desenhos e 204 mil triângulos.
- Página: 45,3 MB. `addons/pagina_leve` encolhe as texturas do Venâncio para 256 pixels (brilho e metal, 128), só no pacote exportado.
- `lod_bias` alto em `sombra_simples.gd`: sem ele, em tela pequena o forro do capuz fura o pano.
