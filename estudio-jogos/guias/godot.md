# Godot neste estúdio

Godot 4.7.2, GDScript tipado, renderizador *Compatibility* (o único que roda na web).
Conferido na nuvem com o projeto-base; o que não foi conferido está dito.

## O que já vem em `projeto/nucleo/`
| Arquivo | Serve para |
|---|---|
| `ator.gd` (`Ator`) | corpo animado: `carregar(slug)`, `locomover(velocidade)`, `agir("attack")`, `equipar(encaixe, nivel)`; sinais `impacto` e `terminou` |
| `lutador.gd` (`Lutador`) | anda, ataca, apanha e morre; quem comanda preenche `direcao` e chama `atacar()` |
| `camera_jogo.gd` (`CameraJogo`) | isométrica que segue e treme; `no_chao(controle)` vira o direcional para o chão |
| `direcional.gd` (`Direcional`) | controle de polegar; alimenta as mesmas ações do teclado |
| `Eventos`, `Dados`, `Som` | avisos do jogo, tabelas e progresso salvo, efeitos e música |
| `Robo` | joga sozinho nos testes; não faz nada no jogo normal |

## Personagens
- O modelo olha para **+Z** e mede em metros.
- A importação **corta o `-loop`** do nome: `idle-loop.glb` vira `idle`, já em repetição.
- `remove_immutable_tracks` fica desligado, senão o pano entorta ao trocar de ação. O
  `importar_personagem.py` cuida disso: não importe `.glb` à mão.
- As animações são no lugar. O `Ator` ajusta o ritmo para o pé acompanhar a velocidade, entre
  0,5× e 2×: velocidade muito acima do dobro da corrida faz o pé patinar.
- Personagem que ainda está no ramo do outro estúdio: `importar_personagem.py <jogo> <personagem> --de origin/<ramo>`. Lê pelo git,
  sem trocar de ramo nem tocar em `personagens/`, e fixa o commit em `elenco.json`; quem sincroniza depois recebe os mesmos arquivos.
  `--soltos flecha` traz um objeto de `props/` (em `ficha["soltos"]`), `--sem work-loop` deixa de fora ação que o jogo não usa,
  `--enxuto` tira as malhas de longe e de sombra (só com câmera fixa e sombra simples).
  `--acoes attack_1,order` cola no corpo ações entregues em `acoes/*.glb`; `--modelo nome` escolhe outro `.glb` da pasta (ex.: o de várias malhas).
  Kits: `kits/glb_leve/` tem preferência sobre `kits/glb/` (`--cheia` inverte).
- Trocar a animação sem mexer na luta: `Ator.agir(nome, ritmo, marcos, mistura, {"anim": gesto})` (em `vilar-do-ermo`). A regra segue o tempo de `nome`; só o desenho muda.
- Golpe ligeiro demais para se ler: `Ator.segurar(pose, segundos)` para o corpo na antecipação e solta no ritmo de sempre. É melhor que câmera lenta.
- Kits: toda peça usa o esqueleto do corpo. O nível 0 é o visual de origem.
- `projeto/elenco/` é cópia e não vai para o git. Texturas viram Basis Universal, que ocupam
  pouco na memória de vídeo.

## Peso
| Item | Medido |
|---|---|
| Personagem leve (textura 512) | 5 mil triângulos, 1 material, 1,5 MB |
| Venâncio leve com kits | até 29.850 triângulos, 7 desenhos |
| Godot na web | 9 MB de download antes do jogo |

Teto: 150 desenhos e 250 mil triângulos por quadro; página até 50 MB. Sombra dobra a conta.
Fps em celular real não foi medido: aqui o desenho é feito pelo processador.

O que pesa na página e como se emagreceu: `peso-da-pagina.md`.

## Armadilhas já pagas
- `Control` em tela cheia por código: `set_anchors_and_offsets_preset`. Com
  `set_anchors_preset` o tamanho é zero e o toque não chega.
- Teste que só aperta ações não prova o toque: use `arrastar` e `tocar` no roteiro.
- Rodadas em paralelo precisam de pasta de usuário própria (`testar.py` já faz).
- Som tocando na saída aparece como vazamento: chame `Som.calar()`.
- `.wasm`, `.pck` e `.glb` não são servidos na página do Claude: `exportar.py` os converte.

- O `Button` da Godot só ouve o primeiro dedo: com o polegar no direcional, os outros botões não
  respondem. Copie `interface/toque.gd` e `nucleo/robo.gd` de `jogos/vilar-do-ermo/projeto/`.

## Pacote separado na web, sem threads (provado no Chromium)
Um `.pck` pode ser baixado e aberto com o jogo rodando, e os modelos dele entram em cena:
1. Segunda predefinição em `export_presets.cfg` com `export_filter="resources"` e só os arquivos do pacote; a principal os exclui. `godot --export-pack Nome saida.pck`.
2. `HTTPRequest` baixa sem prender o jogo; grave em `user://` e chame `ProjectSettings.load_resource_pack(caminho, true)`. Com `false`, abre mas enche o registro de avisos de UID.
3. A página do Claude não serve `.pck`: vai como `.json` (base64 de gzip; `exportar.py` já usa um texto denso, 13 bits em 2 letras, 23% de sobra em vez de 33%), e o jogo desfaz com `Marshalls.base64_to_raw(...).decompress(tamanho, FileAccess.COMPRESSION_GZIP)`.

Medido aqui com um modelo (pacote de 2,4 MB, 3,2 em `.json`): desfazer prende 0,32 s, abrir 0, ler o modelo 0,13 s. Parta em pedaços pequenos, atrás de uma tela.
O pacote tem de sair da mesma exportação que o jogo: guarde a versão no nome dele.

## Android
Ainda não montado: precisa do Android SDK, e o site dele (`dl.google.com`) está fora da rede
deste ambiente. Até lá, o jogo no celular é pela página.
