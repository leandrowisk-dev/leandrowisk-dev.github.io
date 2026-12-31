# Identidade: o vale é de todos, a luz é de cada um

Substitui, no que toca à pele, a frase de `nova/direcao.md` "cada tela é um lugar do mundo do Venâncio".
Disposição, tamanhos e regras de uso continuam os aprovados lá.

**A ideia:** um vale em guerra em 1350, com uma vila de porta fechada. Seis vilões querem abri-la.
O ferro, o carvalho, o couro, o papel e a cera são da vila e são iguais para todos. O vilão só traz a sua luz e as suas armas.

## Camada comum (nunca muda com a classe)

- **Materiais:** ferro negro forjado, carvalho velho, pedra, couro, pergaminho, cera vermelha, luz de vela.
- **Destaque:** ouro velho #E2B866 em aba aberta, plaquinha escolhida e aviso. O que está selecionado leva quatro cantos claros #FFD9A0.
- **"Melhor" nos números:** verde-folha #C2DE5C com seta para cima. "Pior": #FF9C86 com seta para baixo.
- **Proibido aqui:** osso, caveira, cruz, cova, verde-água e qualquer emblema de classe.
- **Lugares:** porta da vila (habilidades), muro com arco e prateleiras de carvalho (herói), mesa (mapa, missões, baús), sala dos pendões (início).

## Camada da classe (sete coisas, e só estas)

| | Necromante | Cavaleiro da Morte | Bruxa das Águas | Bruxa do Fogo | Clérigo Sombrio | Caçador Sombrio |
|---|---|---|---|---|---|---|
| **1. Luz** | #2FE0B0 | #7A4CFF | #23A3B8 | #DB1742 | #B92DBB | #E7F2FA |
| **2. Emblema** | caveira com chamas | escudo e lanças | tridente e ondas | chama com fechadura | espiga e rol | galhada e flecha |
| **3. Ponta do ferro e coroa da Suprema** | espinhos | lanças | ondas e farpas | labaredas | espigas | galhada |
| **4. Segundo globo** | Mana, azul | Fúria, roxa | Mana, azul | Mana, azul | Fé, púrpura | Energia, branca |
| **5. Peça do meio** | lacaios de pé | 4 soldados e o tambor, que acende na hora de bater | a maré: quanto falta e para que lado vira | seis lumes: quantos ardem | traços no rol, até 5 | ferros na mão e no chão |
| **6. Dentro do arco** | ossuário | tenda, lanças | barca e névoa | fornalha e porta fechada | tulha com sacos | mata ao luar |
| **7. Ícones** | os de hoje | feitos aqui: 13 | por fazer | feitos aqui: 7 | por fazer | por fazer |

O interior do arco está desenhado só para o Cavaleiro. Os outros cinco são proposta escrita.

### Regras da luz
1. A luz marca **o que é seu**: caminho comprado, Suprema pronta, aro do herói, seta no minimapa. Nunca botão, texto comum ou raridade.
2. No chão, é só o aro do herói: um fio marfim por dentro ("você") e o brilho da classe por fora. Nunca enche uma área: área cheia é perigo.
3. Mana é sempre azul. Recurso próprio usa a luz da classe.
4. Letra na cor da classe usa a versão clara. A luz pura é escura demais para ler.
5. A cor nunca vai sozinha: leva o emblema, o remate ou uma forma.

### As seis cores, medidas
Distância em OKLab ×100 (`fonte/medir_cores.py`). Abaixo de 10, confundem-se num relance.

| Vista | Par mais próximo entre classes | Mais próximo do resto |
|---|---|---|
| Normal | Cavaleiro e Clérigo, 16 | Fogo e perigo, 11 |
| Sem verde | Águas e Clérigo, 10 | Necromante e ouro comum, 9 |
| Sem vermelho | Cavaleiro e Clérigo, 11 | Necromante e ouro comum, 10 |
| Sem azul (rara) | Fogo e Clérigo, 12 | **Fogo e perigo, 4** |

O ponto fraco é o vermelho da Bruxa do Fogo junto do vermelho de perigo. O fio marfim e a regra 2 resolvem no chão.
No resto da tela, o perigo tem sempre triângulo e contorno. Se ainda confundir no celular, o Fogo vai mais para o carmim.

### O que mudei na sua decisão
- **Cavaleiro em roxo, e não em vermelho,** apesar dos olhos vermelhos do modelo: vermelho já é perigo e já é do Fogo, e raio é elemento dele no livro.
- **Árvore virou porta**, e não outra árvore. A porta fechada é o que as seis classes têm em comum, e a ferragem mantém os mesmos doze lugares e caminhos.

## Como entra uma classe nova

1. `dados/classes/<id>.json` ganha o bloco `cara`: `luz`, `clara`, `emblema`, `frase`, `peca_do_meio`, `cor_do_recurso`.
2. Uma folha `classe_<id>.webp`: ponta, coroa, contas, globo e emblema.
3. Uma imagem do interior do arco, os ícones e um pendão.
4. Uma cena pequena para a peça do meio, só se ela não couber nos três moldes: **contas** (Necromante, Fogo, Clérigo, Caçador), **contas com batida** (Cavaleiro) e **barra com sentido** (Águas).

Nada das telas comuns é tocado. Uma expansão de lugar troca só imagens de lugar; nunca a camada da classe.
Com oito classes ou mais, os pendões passam a deslizar para o lado.

## Construção

### Passa a tingir por código
- **A cor num só sítio:** `Classe.atual()["cara"]["luz"]`, lida por `Estilo.luz()` e `Estilo.luz_clara()`. As constantes `VERDE` e `LUZ` acabam; as cores soltas da auditoria passam a chamar o `Estilo`.
- **Árvore:** `galhos_da_arvore.gd` já acende por uma máscara de um só canal. Trocam-se as imagens e a cor passa a vir da classe.
- **Peças claras em cinza** (halo da Suprema, certo de "tem", aro do herói, seta do minimapa): uma só imagem, tingida.

### Troca de textura

| Imagem | Hoje | Nova, medida no mesmo tamanho |
|---|---|---|
| Fundo das habilidades | 231 KB | 196 KB |
| Luz do caminho | 110 KB | 43 KB |
| Fundo do herói | 223 KB | 199 KB, com o Cavaleiro ainda dentro |
| Sala dos pendões | não há | 214 KB |
| Ferro da luta, solto | 118 KB | 106 KB |
| Canto do minimapa e bolsa | dentro da folha | 16 KB |
| **Por classe:** ponta, coroa, contas, globo | | 39 a 42 KB |
| **Por classe:** emblema | | 23 KB |
| **Por classe:** interior do arco | | 89 KB |
| **Por classe:** ícones | | 30 KB (7) a 72 KB (13) |

- **Página:** a camada comum soma perto de 0,2 MB ao que há hoje, quase tudo da sala dos pendões. Cada classe soma 0,2 a 0,25 MB de interface. De 47,2 MB fica perto de 47,7 MB com uma classe. O peso que ameaça os 49 MB são os modelos, não isto.
- **Vídeo:** carrega-se só a folha da classe em jogo, estimada em 2 a 3 MB. A sala dos pendões sai da memória ao começar. O teto de 155 MB já foi passado na pior luta (157): esse corte tem de vir antes, de outro lado.
- **Desenhos:** a folha da classe é outra textura, por isso conto 2 ou 3 a mais na luta. É estimativa; mede-se com `testar.py` contra o teto de 150.

### Ordem
1. `Estilo.luz()` e o bloco `cara` do Necromante. Nada muda à vista, mas a cor já vem de um só sítio.
2. Destaques comuns em ouro velho; ferro liso; remate dele separado. O HUD deixa de ser só dele.
3. Porta no lugar da árvore, com a mesma máscara; o ramo de cada habilidade refeito em ferragem.
4. Muro e arco; sala dos pendões; textos e sons da auditoria.
5. Peça do meio como cena trocável. Só então entra a segunda classe.

## Imagens desta pasta
- `1-luta-tres-classes.jpg` (e as telas inteiras `1a`, `1b`, `1c`), `2-emblemas.jpg`, `3-arvore.jpg` (e `3a`, tela inteira), `4-inicio.jpg`, `5-heroi.jpg`, `6-capa.jpg`.
- O Cavaleiro e a Bruxa do Fogo são os modelos do Estúdio de Personagens, ainda à espera do sim do usuário. Entraram na foto da luta por montagem; no jogo só há o Necromante.
- Vida, dano, peças e nomes de builds são exemplos.
- Fonte em `fonte/`, com o motor de `nova/fonte/`. A pasta de trabalho vem de `NOVA_TMP`; os modelos, de `EST`.

## Decisões do Diretor (2026-12-31)
1. **Lugares do vale servem às seis classes.** Tudo o que hoje pede lacaio (lajes da anta, comporta do moinho, tranqueira de lenha, praça do dobre) passa a funcionar com o herói sozinho; os ajudantes da classe só o fazem mais depressa. Prêmio "um lacaio de elite" vira "um reforço da sua classe". Entra antes da segunda classe.
2. **Nomes comuns:** "Maré dos mortos" passa a "Maré Negra"; "Almas", nas Ondas, passa a "Brasas", com a chama em ouro velho. "Soltar a Maré dos mortos" vira "Soltar a Maré Negra".
3. **Rui** continua a forjar para todos por agora; a luz dele é personagem e fica para o outro estúdio.
4. **Bruxa do Fogo e perigo:** a cor dela só fica fechada depois da prova no jogo, com a vista sem azul. Área no chão continua a ser só perigo.
5. **Capa:** aprovada a composição; por melhorar o pano dos pendões (parece madeira) e o fogo.
