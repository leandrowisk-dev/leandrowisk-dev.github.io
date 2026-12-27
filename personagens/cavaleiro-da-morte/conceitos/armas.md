# As quatro armas do Cavaleiro da Morte (conceito)

Aprovadas pelo usuário, menos a espada: pediu uma **grande e bem imponente**. A nova está em `espada_grande.jpg`, por aprovar; `armas.jpg` mostra ainda a anterior (`espada_antiga` no código). Formas em `armas.py`, uma função por peça. É desenho: não há `.glb`.

**O que as une:** o corpo negro da forja com o fio limpo ("o fio sempre limpo e o resto por limpar"), osso do mesmo cavalo preso com ferro, pega de couro. Brasa só em duas, pequena: na raiz da espada e dentro da maça.

| | Ideia | Medidas (m) | Como bate |
|---|---|---|---|
| **Espada** | a guarda é uma **ferradura** aberta para a ponta; os talões dela seguram os **ombros** da lâmina | 1,44 no total; lâmina 1,15 × 0,15 nos ombros, 0,13 na cintura, 0,14 antes da ponta; grossa 0,02 | corte largo de cima e revés, uma mão |
| **Escudo** | amêndoa de cavaleiro com a **queixada do cavalo**, dentes para fora | 0,78 × 0,51; a chapa fica 0,14 à frente do antebraço | apara à altura do peito; pancada com a beira |
| **Machado de guerra** | **meia-lua** que desce e volta ao cabo, com martelo atrás | 1,56; gume 0,58 de alto; cabeça 0,36 de largo | dois cortes largos e um de cima, com o corpo todo |
| **Lança** | folha larga cravada na **canela do cavalo**, gola de **crina** | 2,41; folha 0,54 × 0,15 | estocada alta, estocada baixa, varrida |
| **Maça** | **seis abas** com bico, fechadas sobre a brasa | 0,92; cabeça 0,25 × 0,27 | de cima e de lado, curta e seca; esquerda livre |

**De longe:** a espada é um risco claro com um arco; o machado, uma meia-lua; a lança, uma linha comprida com uma mancha preta; a maça, um bloco escuro com um ponto vermelho.

**A queixada do escudo** é a que falta ao crânio que ele traz na cabeça: por isso a dele é de ferro (novo).

## Para o modelo
- Origem no meio da pega da direita, +Z para o polegar, gume em X. Cabo de 0,040 a 0,046 com o couro.
- Mão esquerda: no machado, a 0,49 abaixo da direita; na lança, a 0,60 à frente. Os dois troços são lisos e forrados.
- Escudo no antebraço esquerdo, a 68% do cotovelo ao punho. **Teve de sair mais 0,05 do que o design previa:** a asa do cotovelo furava a chapa. O alto fica por baixo da beira da ombreira; tapa o lado esquerdo do peito e da anca, e deixa livres cabeça, ombro e o resto das costelas.
- A crina da lança pede dois ossos de balanço, ou fica rígida na versão leve.
- É malha: ferradura com os vãos, dentes, vão da barba do machado, abas da maça. É pintura: cravos, riscos, martelado, rachas.

## Espada grande: encaixe e ações
Medido nas nove ações de uma mão, com 1,25 m da pega à ponta e 0,19 m da pega ao fim do pomo.
- **Encaixe:** o mesmo ponto da mão, com a lâmina **rodada 30° à volta do punho** (`RODA` em `armas.py`). Com o fio nos nós dos dedos, de costas via-se de perfil (7% da largura no parado; agora 55%, e 79% de frente). O gume também fica mais perto da direção do corte no `attack_1` e no `attack_3`.
- **Chão nos golpes: não toca.** O ponto mais baixo fica a 0,64 m no `attack_1` e a 0,48 m no `attack_3`. Alcance da ponta, da raiz: 1,9 m, 1,9 m e 2,2 m nos ataques 1, 2 e 3.
- **O pomo toca na coxa ou na anca** e pede ajuste. No parado, basta a mão sair 4 cm para fora, 3 para a frente e 2 para cima: é a pose da imagem (`AFASTA`). As ações que partem dele e voltam a ele herdam a mudança. Ficam por rever o `attack_1` (quadros 11 a 16), o `attack_3` (26 a 30), o `walk-loop` (4 a 10) e o `hit` (6 a 10).
- **`death`:** a espada deitada entra até 6 cm no chão; a mão tem de assentar mais acima.
- **`attack_2`:** já batia de chapa com a espada anterior (60 a 75° fora do corte). Tem de se rodar o punho.
- É malha: contorno com as mossas grandes, ombros, caneluras, ferradura com os vãos, pomo de oito faces. É pintura: brasa, picado, riscos, falhas miúdas, geada.

## Riscos
- **Espessuras de jogo**, duas a três vezes as reais, para se verem a 14 m. Feitas de verdade, pesariam cerca de 26 kg (espada), 12 (lança), 26 (machado), 32 (maça) e 38 (escudo). Têm de se mexer como pesadas.
- **Lança de costas** fica quase de perfil e afina: as ações têm de rodar a chapa para a câmera. Na espada, resolve-o o encaixe (acima).
- **Espada com a ponta para baixo** parte o punho: experimentei e desisti. No parado, a ponta fica para fora e um pouco acima da mão. O design pedia arma baixa.
- **Escudo:** é a peça com mais malha (dentes). Na leve, os molares podem ser um bloco por lado.
- **Maça:** a brasa vê-se por três vãos; não passar da força da imagem, para não ler lanterna.
- As folgas foram vistas nas imagens, numa pose por arma. Falta provar golpes, corrida e bloqueio.
