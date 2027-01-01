# Ferramentas de fora: o que usar, em que jogo

Consulte antes de começar um jogo novo ou de criar um sistema grande. Conferido em 2026-12-31, na documentação de cada projeto; confira de novo antes de instalar, porque muda.

**Primeira pergunta: onde o jogo vai rodar?** No navegador a Godot só desenha com WebGL 2 (Compatibility) e todo plugin nativo (GDExtension) precisa de três coisas: versão compilada para a web, "Extension Support" ligado na exportação e, diz a documentação da Godot, cabeçalhos de isolamento (cross-origin isolation) no servidor. A página do estúdio e o GitHub Pages não deixam escolher cabeçalhos: conte com hospedagem própria. Não foi experimentado. Num jogo instalado (computador, Android, iPhone) isso não pesa.

| Técnica | Ferramenta | Licença | Navegador | Jogo instalado | Serve para |
|---|---|---|---|---|---|
| Física de corpos | Jolt, já dentro da Godot e padrão em projeto novo | MIT | sim, pesa no celular | sim | carro, destruição, quebra-cabeça de empurrar, corpo que cai mole |
| Inimigo acha caminho e desvia | Recast, já dentro da Godot (`NavigationServer`, `NavigationAgent3D` com `avoidance_enabled`) | zlib | sim | sim | qualquer jogo com inimigos em terreno livre |
| Caminho em mapa de casas | `AStarGrid2D`, da própria Godot | MIT | sim | sim | muita gente em mapa plano; é o do Vilar do Ermo |
| Multidão desenhada de uma vez | `estudio-jogos/multidao/` (nosso) | nossa | sim | sim | hordas |
| Modelo mais leve | meshoptimizer, já dentro da Godot; `gltfpack` fora dela | MIT | sim | sim | todo jogo |
| Mundo enorme com relevo | Terrain3D (Tokisan) | MIT | tem versão, "very experimental", dizem eles | sim | mundo aberto a pé, a cavalo ou de carro |
| Editor visual de efeitos | Effekseer (`EffekseerForGodot4`) | MIT | o `.gdextension` aponta uma versão web; não experimentada | sim | jogo cheio de magia, feito por gente num editor |
| Cavar e construir | Voxel Tools (Zylann) | MIT | experimentar antes: as threads podem falhar | sim | sobrevivência, mineração, túneis |
| Cabeça dos inimigos em árvore de decisão | LimboAI | MIT | experimentar antes | sim | chefes e inimigos com muitos comportamentos |

## Regras
- O que a Godot já traz vem primeiro: não acrescenta peso nem versão para manter.
- Plugin novo só entra depois de uma prova pequena: abrir na página exportada e medir peso, tempo de carregar e memória.
- Uma ferramenta não dá qualidade sozinha: luz, ritmo da luta e telas são trabalho nosso.

Origem: um reel do Facebook (Emric) que cita Jolt, Terrain3D, Effekseer, Voxel Tools e Recast. As outras cinco ferramentas dele não têm nome na legenda. LimboAI e gltfpack são acréscimos nossos.

## Receita de golpe forte (para todos os jogos)

Ideia tirada da capa de um vídeo mandado pelo usuário (Mottion, "Crea efectos visuales y de sonido para tu juego con Claude"; o vídeo em si não abriu aqui, só a capa e três quadros). Um golpe que se lê de longe tem camadas, não uma cor só:

1. Corpo escuro do rasto, da cor do elemento.
2. Fio de luz quase branco só na beira de fora.
3. Riscos finos soltos, no sentido do movimento, que somem antes do corpo.
4. Batida no chão: clarão curto, lascas para fora, mancha que fica um instante.
5. Som em camadas no mesmo instante: o ar, a batida, o resto. O som e o clarão caem no quadro em que o dano entra.

Modelo simples e efeito caprichado: visto de cima e de longe, é o efeito que dá a força. A forma e a cor são da classe e do elemento, nunca copiadas da referência. Cabe no teto de desenhos e entra no ensaio de arranque.
