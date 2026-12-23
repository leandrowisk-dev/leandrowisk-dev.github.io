# Vilar do Ermo: técnica

## Mapa (`projeto/`)
| Pasta | O que há |
|---|---|
| `cenas/principal.gd` | Junta tudo; fases da tela (abertura, jogando, pausa, vitória, derrota); salva o progresso |
| `jogo/` | Só regra. `palco.gd` (o que todos enxergam) ← `frade`, `lacaio`, `campones` ← `grupo` ← `luta.gd` (regras de luta, sem saber de fase) ← `partida.gd` (ponte, vitória, derrota). `terreno.gd` (onde se pisa), `vez.gd` (quem pode atacar), `corpo.gd`, `controle.gd` |
| `arte/` | Só desenho. `cenario_ponte`, `tranqueira`, `efeitos`, `anel`, `seta`, `sombra_simples`; `pedreiro.gd` junta peças numa malha por material |
| `interface/` | `hud`, `medidor`, `botao_acao`, `painel`, `estilo` (cores), `sons_do_jogo` (qual aviso toca qual som) |
| `addons/pagina_leve/` | Só na exportação: encolhe as texturas do Venâncio |
| `nucleo/` | Cópia alterada do projeto-base (abaixo) |

Arte e Interface escutam `nucleo/eventos.gd`: dá para trocar as duas sem tocar em `jogo/`.
`arte.py` refaz as texturas, `sons.py` os sons, `medir.py` mede o equilíbrio.

## Dados
`dados/regras.json` manda; a chave `_leia` explica as unidades. Posição = `(x, 0, -avanco)`.
Progresso (`user://progresso.json`): `kit`, `bairros` (lista), `melhor_tempo` (por bairro).

Campos novos: `controle.zona_morta`, `medo.desistir_s` (larga a perseguição e passa a vez),
`medo.entra_de_longe` (de onde o reforço vem andando) e `separacao`, que absorveu `medo.separacao_minima`.
**Números do GDD alterados:** `dano` do Cepo (25 → 18) e da Restolha (10 → 7), pelo Diretor.

**Luta fora da ponte:** estenda `Luta`, chame `passo_da_luta(delta)` e `definir_contas(n)`, e sobrescreva `queda_na_vila`,
`virar_corpo` e `chamar_reforco` como a `Partida` faz. Os números e o porquê de cada um estão em `combate.md`.
Os botões e contas saem de uma folha só (`interface/caras.gd`): desenho novo de botão entra ali, para não gastar desenhos.

## O que mudou em `nucleo/`
- `ator.gd`: o tempo da ação é contado na física, não no AnimationPlayer; `agir(nome, ritmo, marcos)`
  avisa momentos no sinal `marco`; `soltar()` cancela com mistura; `congelar()` segura só o desenho.
- `lutador.gd`: sem corpo de física; tem equipe e `livre_em`; `_medir` e `_deve_tropecar` são trocáveis.
- `robo.gd`: o dedo entra por `Input`, como no aparelho; passos `espera`, `quando` e `piloto`.
- `dados.gd` guarda os modelos lidos; `camera_jogo.gd` tem `desvio`; `direcional.gd` solta ao esconder.

Servem para todo jogo: `ator.gd`, `robo.gd` e o toque com qualquer dedo (`interface/toque.gd`). O `Button`
da Godot só ouve o primeiro dedo: com o polegar no direcional, nenhum botão funcionaria.

## Armadilha
A Godot 4.7.2 acusa "resources still in use" ao sair quando scripts se citam em círculo, ou quando uma classe
e a filha dela são usadas em certa ordem. Por isso existe `Palco`, e `BotaoAcao` não herda de `BotaoToque`.

## Robô: o que ele pode chamar na cena principal
`estado zona calor lacaios inimigos corpos kit andou pode_andar golpeando chamando chamado_no_auge
corpo_ao_alcance luta_cheia` (conferir) e `zerar_progresso montar_pior_quadro` (chamar).

## Piloto (`testes/piloto.gd`)
Pensa a cada 0,1 s. Reage aos golpes 0,25 s depois do início e desvia de uma parte deles (`esquiva`). Bate no
mais perto, preferindo o Cepo com a lâmina presa. Usa corpo quando ninguém tem a vez contra ele por perto.
`vagar` é a demora humana: entre golpes, diante do corpo e antes de seguir.
- Misturar: ergue se sobrarem 55 de calor (35 se for Restolha); senão colhe.
- Melhor que gente: sabe a distância exata, nunca erra o botão e não se perde.
- Pior que gente: não usa lacaio de isca, não protege o exército e não separa o grupo.

## Equilíbrio medido com os números originais (`dano` 25 e 10)
| Piloto | Misturar | Só colher | Só erguer | Duração |
|---|---|---|---|---|
| Mediano (esquiva 0,65, vagar 1), 120 partidas | 78% | 66% | 28% | 87 s (74 a 101) |
| Lento (0,5 e 1,5), 40 partidas | 50% | 25% | 0% | 95 s |
| Aprendendo (0,35 e 2), 40 partidas | 12% | 8% | 2% | 105 s |

Duração de misturar, só nas vitórias. Calor final do mediano: 67, 66 e 11.

Tentado, na ordem do GDD, com 40 partidas cada, e desfeito:
| Mudança | Misturar | Colher | Erguer | Duração |
|---|---|---|---|---|
| `dano` 30 e 12 | 62% | 38% | 30% | 86 s |
| `dano` 22 e 8 | 90% | 90% | 35% | 86 s |
| `dano` 20 e 8, `calor_do_corpo` 25 e 12 | 72% | 80% | 35% | 87 s |

**A partida fica abaixo dos 2 a 3 min.** `dano` e `calor_do_corpo` não mexem na duração; `custo_calor` 12 (junto de
`dano` 30 e 12 e reforços espaçados) também não. O que alonga é mais camponeses ou mais vida, e isso muda as seções 6 e 9
e o critério 8 do GDD: decisão do Game designer.

**Valores em uso (`dano` 18 e 7), decididos pelo Diretor:**
| Piloto | Misturar | Só colher | Só erguer | Duração |
|---|---|---|---|---|
| Mediano, 40 partidas | 95% | 98% | 50% | 87 s |
| Aprendendo, 20 partidas | 50% | 25% | 0% | 103 s |

Aberto: para quem já joga bem, só colher rende tanto quanto misturar. Falta motivo para ter lacaios.

## Peso
- Pior quadro permitido (roteiro `peso`: kit 1, 3 lacaios, 5 camponeses, 4 corpos): 125 desenhos e 189 mil triângulos.
- Página: 40 MB. Sem `addons/pagina_leve` seriam 76: ele encolhe as texturas do Venâncio para 256 pixels, só no pacote
  exportado. As fotos do robô usam as de 512. Com a versão leve do Venâncio, apague a pasta.
- `lod_bias` alto em `sombra_simples.gd`: sem ele, em tela pequena o forro do capuz fura o pano.
