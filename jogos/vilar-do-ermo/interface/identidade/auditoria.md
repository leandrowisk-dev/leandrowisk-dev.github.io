# O que hoje é do Necromante e devia ser de todos

Lido no código, nos textos, nos sons e nas imagens. Caminhos a partir de `projeto/`.
**Comum** = passa a ser igual para as seis classes. **Classe** = passa a vir da ficha da classe e só ele guarda o que tem hoje.

A origem é uma frase de `interface/nova/direcao.md`: "cada tela é um lugar do mundo do Venâncio".

## Cor

| Hoje | Onde | Passa a ser |
|---|---|---|
| Verde-água `VERDE` #5FE6B8 e `LUZ` #37FFC0 para tudo o que está escolhido, ganho ou aceso | `interface/estilo.gd:20-21`; usadas em cerca de 30 arquivos de `interface/`, `arte/`, `mundo/`, `cenas/` | **Comum:** ouro velho no escolhido e no aceso. **Classe:** a luz da classe, lida num só lugar |
| Verde-água para "melhor" nos números | `comparacao.gd`, `ficha_do_heroi.gd`, `texto_da_peca.gd`, `escolha.gd` | **Comum:** verde-folha #C2DE5C, sempre com a seta para cima |
| Aba aberta em branco esverdeado, com risco verde | `estilo.gd:11`, `risco_da_aba.gd` | **Comum:** osso claro com risco de ouro |
| Aro do herói no chão | `arte/aro_de_quem.gd:6` | **Comum:** fio marfim ("você"). **Classe:** o brilho por fora |
| Halo da Suprema pronta | `interface/botao_acao.gd:233-280` | **Classe:** a cor da luz |
| Verde solto, fora do `Estilo` | `medidor_do_evento.gd:6`, `ponta_do_evento.gd:5`, `galhos_da_arvore.gd:6`, `arte/anel.gd:5`, `arte/efeitos.gd:7`, `arte/sinais_do_evento.gd:6`, `arte/sinais_dos_lugares.gd:112`, `jogo/eventos/transbordo.gd:271`, `jogo/lugares/atividade.gd:13` | **Comum:** ouro velho em convite, evento e lugar. Tudo passa a ler o `Estilo` |
| Verde no mapa e no minimapa | `mundo/mapa.gd`, `mundo/folha_do_mapa.gd:200,247`, `interface/minimapa.gd:135` | **Comum:** ouro velho no caminho; o herói leva a cor da classe |

## Desenho

| Hoje | Onde | Passa a ser |
|---|---|---|
| Haste do HUD é o báculo dele, com três unhas | `interface/baculo.gd`, folha `luta.png` | **Comum:** barra de ferro lisa. **Classe:** o remate da ponta |
| Suprema com garras | `luta.png`, `botao_acao.gd` | **Comum:** aro com quatro cravos. **Classe:** a coroa |
| Caveirinhas dos lacaios no meio | `interface/esferas.gd` (`_caveiras`, `contas_mudaram`) | **Classe:** a peça da classe |
| Segundo globo é sempre mana | `esferas.gd`, `orbe_mana` | **Classe:** a cor do recurso; mana fica azul |
| Caveira riscada em "falta corpo" | `botao_acao.gd` | **Classe:** só ele tem essa falta; as outras usam o sinal da sua peça |
| Botão do livro é o livro do Venâncio | `interface/botao_do_livro.gd` | **Comum:** bolsa de couro com fivela |
| Herói aparece na cripta de São Romão, com crânios nas prateleiras | `cripta.jpg`, `sem_corpo.png` | **Comum:** parede, arco e prateleiras. **Classe:** o que se vê dentro do arco |
| Árvore é um castanheiro morto num cemitério | `arvore.jpg`, `arvore_seiva.jpg`, `arvore_quem.png`, `ramo*.jpg` | **Comum:** a porta ferrada da vila. **Classe:** a luz que passa por ela |
| Janela do início com crânio no topo e boneco dele lá dentro | `interface/tela_de_inicio.gd`, folha `telas.png` | A moldura de ferro (`amendoa.png`) já é neutra e fica. **Comum:** viga e pendões ao escolher. **Classe:** emblema no lugar do crânio |
| Certo de "tem", moldura acesa e brilho em verde-água | folha `telas.png`; `ramo.jpg` e `ramo_seiva.jpg` | **Comum:** peças em cinza, tingidas por código; o ramo vira ferragem da porta |
| Rui, o ferreiro, é um esqueleto com luz verde | `rui.png`, `interface/tela_do_rui.gd` | É personagem: fica como está. Quem forja para as outras classes é decisão de história |
| Caveira para dizer "difícil", "chefe" e "Exército" | `tela_de_inicio.gd`, `cartao.gd:40`, `janela_de_quem.gd:73`, `tela_das_ondas.gd:236` | **Comum:** duas lâminas cruzadas (dificuldade), coroa de ferro (chefe). **Classe:** caveira só no Exército dele |
| Mapa com caveira a segurar o canto e lacre preto do mosteiro dele | `mapa.jpg`, `lacre_mosteiro` | **Comum:** uma pedra a segurar o canto; a casa leva o emblema da classe |

Já são neutros e ficam: a mesa e os papéis das Missões, os baús, a bolsa de couro, o lacre de cera, as placas de ferro e a barra do chefe.

## Texto

| Hoje | Onde | Passa a ser |
|---|---|---|
| "Quem você derruba se levanta e luta por você." | `tela_de_inicio.gd:137` | **Classe:** uma frase por classe; esta é só dele |
| Nome "Venâncio" gravado por padrão | `nucleo/guardar.gd:14` | **Classe:** nome de quem foi escolhido |
| Dicas com lacaio, exército e corpo | `interface/conselhos.gd:10,12,17,33,34,44` | **Classe:** cada classe tem as suas; as de esquiva, poção e mapa ficam comuns |
| Lugares que só se abrem com lacaio: lajes da anta, comporta do moinho, tranqueira de lenha, praça do dobre | `textos_dos_lugares.gd:9,13,36`, `atividade_anta.gd:202`, `atividade_moinho.gd:87-92`, `conselhos.gd:17,33`, `textos_do_dobre.gd:8` | **É regra, não é pele: ver abaixo** |
| Prêmio "um lacaio de elite" | `textos_dos_lugares.gd:7`, `despojos.gd:304`, `textos_dos_eventos.gd:90` | **É regra, não é pele** |
| "Maré dos mortos", "Soltar a Maré dos mortos", "Dar nomes às covas" | `medidor_do_evento.gd:34`, `ponta_do_evento.gd:30`, `textos_dos_eventos.gd`, `textos_do_santuario.gd:9` | **Comum:** precisa de outro nome. Proposta: "A Maré" |
| "Almas" e "Campas abertas" nas Ondas | `tela_das_ondas.gd`, `dados/ondas.json:205` | **Comum:** "Moedas do adro" ou outro nome seu; a mecânica não muda |
| "mande os mortos na frente" | `jogo/noticias.gd:9` | **Classe:** variante por classe |
| Número "Exército" na ficha | `ficha_do_heroi.gd`, `pagina_do_heroi.gd` | **Classe:** a linha da peça da classe |
| "Acordando os mortos…" ao carregar | `cenas/aquecimento.gd` | **Comum:** "Abrindo o vale…" |
| "Sua casa" em São Romão; "Os mortos contaram" | `mundo/mapa.gd:254,327` | **Classe:** a casa de cada um. **Comum:** "Correu a notícia" |

## Som

| Hoje | Onde | Passa a ser |
|---|---|---|
| Ossos, cova e campainha tocam também em coisas comuns: todo golpe crítico, por exemplo, estala ossos (linha 29) | `interface/sons_do_jogo.gd:28-30,52,58,92-96,168-201` | **Comum:** ferro, madeira, couro e cera. **Classe:** os dele ficam nas habilidades dele |

Só li o código dos sons; não os ouvi.

## Fora da interface

- **Capa** (`capa.png`): foto de uma luta com a Besta do Ossário, lacaios e cruzeiro. Passa a mostrar o vale e seis estandartes.
- **Quatro coisas do mundo pedem lacaios para funcionar:** as lajes da anta, a comporta do moinho, a tranqueira de lenha e a praça do dobre. Trocar o texto não resolve: um Cavaleiro ou uma Bruxa não consegue abrir a comporta nem baixar as lajes. Precisa de decisão de jogo antes da segunda classe entrar.
- `dados/classes/necromante.json` é a única classe com dados. As outras cinco estão no livro.
