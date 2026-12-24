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
- Golpe ligeiro demais para se ler: `Ator.segurar(pose, segundos)` para o corpo na antecipação e solta no ritmo de sempre. É melhor que câmera lenta.
- Kits: toda peça usa o esqueleto do corpo. O nível 0 é o visual de origem.
- `projeto/elenco/` é cópia e não vai para o git. Texturas viram Basis Universal, que ocupam
  pouco na memória de vídeo.

## Peso
| Item | Medido |
|---|---|
| Personagem leve (textura 512) | 5 mil triângulos, 1 material, 1,5 MB |
| Venâncio com kits (cheio, sem versão leve) | dezenas de materiais; sozinho usa a maior parte do teto de desenhos |
| Godot na web | 13 MB de download antes do jogo |

Teto: 150 desenhos e 250 mil triângulos por quadro; página até 50 MB. Sombra dobra a conta.
Fps em celular real não foi medido: aqui o desenho é feito pelo processador.

## Armadilhas já pagas
- `Control` em tela cheia por código: `set_anchors_and_offsets_preset`. Com
  `set_anchors_preset` o tamanho é zero e o toque não chega.
- Teste que só aperta ações não prova o toque: use `arrastar` e `tocar` no roteiro.
- Rodadas em paralelo precisam de pasta de usuário própria (`testar.py` já faz).
- Som tocando na saída aparece como vazamento: chame `Som.calar()`.
- `.wasm`, `.pck` e `.glb` não são servidos na página do Claude: `exportar.py` os converte.

- O `Button` da Godot só ouve o primeiro dedo: com o polegar no direcional, os outros botões não
  respondem. Copie `interface/toque.gd` e `nucleo/robo.gd` de `jogos/vilar-do-ermo/projeto/`.

## Android
Ainda não montado: precisa do Android SDK, e o site dele (`dl.google.com`) está fora da rede
deste ambiente. Até lá, o jogo no celular é pela página.
