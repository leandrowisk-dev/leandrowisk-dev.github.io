# Besta do Ossário — Design

Segunda suprema do Venâncio Cardo. Nome na tela: **Besta do Ossário**; pasta e ficheiros continuam `gigante-do-ossario`.
**O modelo tem de ficar igual a `conceitos/proposta_2.png` e `conceitos/besta_frente_e_jogo.jpg`.** As formas exatas estão em `conceitos/gigante.py`, função `proposta_2`. Este texto só acrescenta o que o jogo pede.

Metros; frente = -Y, esquerda dela = +X, chão em z 0. Tempo do quadro q = (q - 1) / 30 s. Posições tiradas à mão do código do desenho (erro de uns 3 cm): **em dúvida, mandam a imagem e o código**. Nada foi renderizado para este documento.

**A ideia:** touro de carga do tamanho de uma casa, com argola na venta e corda no pescoço, que anda sobre os punhos como um gorila. Pesa à frente, afina atrás.

## 1. Medidas
| | Valor | Nota |
|---|---|---|
| Altura com a crista | **3,62** | ponta mais alta; dorso a 2,42 |
| Largura | **3,26** | de cotovelo a cotovelo; chifres 2,64; costelas e pernas 2,00 |
| Fundo na pose do desenho | **4,1** | só osso e chifre |
| Fundo com a cabeça a direito | **cerca de 3,7** | descanso e `walk-loop` |
| Punho | 0,62 de largo, 0,75 do chão ao pulso | |
| Crânio | 0,64 de largo na testa, 1,2 da nuca ao focinho | focinho a z 1,44 |

**Decisão: não encurtar nenhum osso.** O que faz os 4,1 é a cabeça virada 27°, que atira a ponta do chifre direito para y -2,58. Com a cabeça a direito, a ponta fica em -2,11 e a besta mede uns 3,7 sem perder nada. Descanso e andar usam a cabeça a direito; o `idle-loop` começa na pose do desenho. Os chifres passam a mais de 2,2 do chão: o que ocupa chão, na pose do desenho, são uns 3,0 de fundo, dos punhos aos calcanhares.

**Passagens de 2,4 m:** ela não empurra ninguém e só bate em paredes, com o círculo do jogo sob os ombros (y -0,69). A andar, os punhos juntam-se e a largura fica em 3,32: ainda entra cerca de 0,46 em cada parede. Aceita-se.

**Escala:** Venâncio 1,72 (capuz a ~1,65 parado, cajado a 2,15); Lacaio 1,62. Ela tem o dobro da altura deles. O focinho fica à altura dos ombros do Venâncio, o cajado não chega ao dorso, e o punho dela é mais largo que os ombros do Lacaio sem a capa.

## 2. Peças
Uma malha, um material opaco. Cada osso é rígido (100% de um osso do esqueleto), com as pontas enterradas na junta vizinha. Só a mortalha e a corda têm pesos misturados.

| Peça | Forma e tamanho | Cor | Osso | Cheia | Leve |
|---|---|---|---|---|---|
| Crânio de auroque | testa larga e côncava, aro da órbita saltado (vão de 0,17), nariz aberto com dois ossos em bico | osso | `cabeca` | 2 800 | 900 |
| Queixo e dentes | aberto 17°; dentes da frente compridos | osso, dente | `queixo` | 1 200 | 300 |
| Olhos | disco aceso no fundo da órbita, com uma língua curta para cima | luz | `olhos` | 160 | 48 |
| Chifres (2) | saem de lado, avançam e sobem; Ø 0,25 na raiz, 0,17 a dois terços, ponta fina; anéis | chifre | `cabeca` | 1 600 | 480 |
| Punhos (2) | carpo, 4 dedos dobrados e polegar solto virado para dentro | osso | `mao_*`, `dedos_mao_*` | 4 600 | 1 760 |
| Crista: 5 pontas grandes | ver a tabela abaixo | osso | `crista_*`, `pescoco_1` | 1 000 | 300 |
| Vértebras (12) | carretéis; pontas pequenas na garupa e na nuca | osso | coluna | 1 700 | 420 |
| Costelas (6 pares) | fitas de 0,22 × 0,09 que quase se tocam em baixo, a z ~1,0; vãos abertos | osso | `lombo` (par 1), `costelas_*` (2 a 6) | 2 600 | 1 000 |
| Omoplatas (2) | lâminas de boi, 0,95 × 0,70, acima da linha do dorso | osso | `escapula_*` | 1 000 | 240 |
| Úmeros (2) | 0,90; pontas grossas, haste curta | osso | `umero_*` | 900 | 280 |
| Rádio e cúbito (2+2) | 0,76; torcidos, com vão à vista entre eles | osso | `radio_*`, `cubito_*` | 1 300 | 440 |
| Bacia | baixa, inclinada 52° | osso | `pelvis` | 800 | 200 |
| Fêmures (2) | 0,74 | osso | `femur_*` | 800 | 240 |
| Tíbia, fíbula e patela (2) | 0,73; vão entre as duas | osso | `tibia_*` | 1 100 | 320 |
| Pés (2) | 0,85 × 0,34, dedos com unha | osso | `pe_*`, `dedos_pe_*` | 1 000 | 280 |
| Argola e corrente | aro Ø 0,30, fio 0,04; 4 elos de 0,18, até z 0,66 | ferro | `sec_argola`, `sec_corrente_*` | 500 | 150 |
| Corda | 4 voltas de Ø 0,60, grossura 0,07; pontas de 0,72 e 0,46 | corda | `pescoco_1`, `sec_corda_*` | 400 | 100 |
| Mortalha | 2,30 × 1,55, caída na garupa, beira e rasgões **recortados na malha** | mortalha | `peito`, `lombo`, `pelvis`, `sec_mortalha_*` | 500 | 160 |
| Terra e raízes | torrões sob a espinha, 14 raízes | terra | `peito`, `lombo` | 300 | 0 |
| **Total previsto** | | | | **24 260** | **7 618** |
| **Total real** | | | | **24 449** | **7 711** |

**Crista.** Comprimento medido do centro da vértebra. Inclinação para trás e para o lado, a partir da vertical.
| Ponta | Base (y; z) | Comprimento | Para trás | Para o lado | Osso |
|---|---|---|---|---|---|
| 1, de trás | 0,37; 2,16 | 1,10 | 53° | 30° direita | `crista_1` |
| 2 | 0,18; 2,30 | 1,23 | 32° | 8° esquerda | `crista_1` |
| 3, a mais alta | -0,04; 2,37 | 1,30 | 24° | 10° direita | `crista_2` |
| 4 | -0,27; 2,42 | 1,25 | 17° | 20° esquerda | `crista_2` |
| 5, da frente | -0,49; 2,36 | 1,08 | 3° | 24° direita | `pescoco_1` |

Acerte a ponta 3 até o conjunto medir 3,62. O leque de lado é o do desenho, aberto mais 3° a 11° nas pontas 1 e 4 e fechado 3° na 2.

- **Gastar em:** crânio, chifres, punhos, crista e costelas (na leve, 62% do total).
- **Vira pintura na leve:** rachas, poros, dentes de trás, anéis dos chifres (ficam 3 ou 4 ressaltos no contorno), corpos das vértebras de baixo, terra, raízes, fios da corda, unhas.
- **Punho na leve (880 cada):** carpo num bloco de 80; metacarpos 4 × 60; primeiras falanges 4 × 60; as duas últimas de cada dedo juntas, 4 × 40; polegar 160.
- **Não simplificar:** vão entre rádio e cúbito, vãos entre costelas, polegar solto, órbita funda.
- O jogo pontilha a besta quando ela tapa alguém. Por isso não há transparência nem segundo material. A mortalha é folha simples, com o material de dupla face.

## 3. Esqueleto próprio: 41 ossos
Nomes e eixos como no lobo: X da direita para a esquerda dela; +X baixa o focinho e leva a ponta do membro para trás. Posições no `design.json`.
```
root > pelvis > lombo > peito > costelas_E/D, crista_1, crista_2
                        peito > pescoco_1 > pescoco_2 > cabeca > queixo
                                                            cabeca > olhos
                        peito > escapula > umero > radio > mao > dedos_mao   (E/D)
                                           umero > cubito                    (E/D)
       pelvis > femur > tibia > pe > dedos_pe                                (E/D)
sec_argola > sec_corrente_1 > sec_corrente_2     (pai: cabeca)
sec_corda_1, sec_corda_2 (pai: pescoco_1)   sec_mortalha_1 (pelvis), _E e _D (lombo)
```
- **Descanso para os pesos:** a pose do desenho tornada simétrica: cabeça a direito, punhos no chão em (±1,30; -1,08), tornozelos em (±0,70; 1,05), queixo aberto 17°. Não é T-pose. No desenho os braços e as pernas não têm o mesmo comprimento dos dois lados; aqui valem as médias.
- **Costelas:** rígidas; cada lado abre no máximo 2° a respirar.
- **Omoplatas soltas:** deslizam até 0,06 e giram até 12°. É o que mostra o peso a passar de um punho para o outro.
- **Cúbito:** a ponta de baixo segue o pulso; resolver por restrição e gravar.
- **Posição animada:** só `pelvis` e omoplatas. Em `spawn` e `death`, qualquer osso.
- **Escala animada:** só `olhos`: cresce no `spawn` e encolhe na `death`.
- **Limites:** cabeça ±30° para os lados; queixo de -17° (fechado) a +20°; dedos abrem até 35°.
- Sem a chave `rig` no JSON: o inspetor só conhece Mixamo. Conferir à parte ossos, pesos e influências.

## 4. Ações
Todas no lugar: a `root` não anda. Os `sec_*` vão gravados.

| Ação | Quadros | Segundos | Resumo |
|---|---|---|---|
| `spawn` | 46 | 1,50 | rompe o chão: pontas, punhos, cabeça, ancas |
| `idle-loop` | 121 | 4,00 | a pose do desenho, a respirar |
| `walk-loop` | 37 | 1,20 | passo de gorila, **1,6 m/s** |
| `stomp-loop` | 91 | 3,00 | punho direito em **0,70**, esquerdo em **2,20** |
| `death` | 67 | 2,20 | desfaz-se em ossos |
| `hit` (opcional) | 13 | 0,40 | somada: cabeça e peito recuam 8°, os apoios não mexem |

### `stomp-loop`
**Como não cai:** o punho que acabou de bater fica no chão e vira o pilar do golpe seguinte. Os dois batem perto do meio, em **(-0,60; -1,20) e (0,60; -1,20)**. Enquanto um braço sobe, ela **senta-se nas ancas**: três apoios largos (o outro punho e os dois pés inteiros). O peso, estimado, recua para (0,10; 0), uns 0,35 para dentro da linha entre o pilar e o pé contrário. O recuo tem de se ver; é ele que explica por que não cai.

| q | Tempo | O que acontece | Bacia (y; z) | Peito |
|---|---|---|---|---|
| 1 | 0,00 | punho direito quase no alto | 1,38; 0,86 | +21° para cima |
| **4–16** | **0,10–0,50** | **aviso: parada 0,40 s.** Centro do punho em (-1,80; 0,15; 3,42), punho fechado, cabeça virada 27° para a esquerda, queixo aberto. Só tremem corrente e mortalha, e o punho sobe 0,07 | 1,41; 0,83 | +27°, tomba 15° para o pilar |
| 17–21 | 0,53–0,67 | cai por fora do chifre: x não passa de -1,34 para dentro até z 2,2; depois entra | desce para a frente | -5° |
| **22** | **0,70** | **bate** com os nós dos dedos; o queixo fecha | 1,12; 1,08 | -5° (ombros a z ~1,8) |
| 23–24 | 0,77 | o corpo afunda mais 0,05; a crista chicoteia 6° | | |
| 25–32 | 0,80–1,03 | assenta; os dois punhos no chão | 1,14; 1,06 | 0° |
| 32–49 | 1,03–1,60 | o peso passa para o punho direito; o esquerdo sai por fora do chifre e sobe | recua para 1,41; 0,83 | |
| **49–61** | **1,60–2,00** | **aviso do esquerdo:** os mesmos tempos, gesto diferente (`animacao.md`) | | |
| **67** | **2,20** | **bate o esquerdo** | | |
| 77–91 | 2,53–3,00 | o direito levanta-se; o 91 é igual ao 1 | | |

- A cabeça vira **para o lado do braço de apoio**: tira o chifre do caminho do punho e é a pose do desenho.
- **Dano:** roda de raio 3, centro (0; -1,20), aos 0,70 e 2,20 s. O punho cai a 0,60 do centro: a onda nasce no centro da roda, o pó e as lascas no punho.
- **Entrada:** de `idle-loop` ou `walk-loop`, começar em **2,53 s (q 77)**, com mistura de 0,15 a 0,20 s. O golpe vem 1,17 s depois. Entrar no q 1 daria um salto do chão ao alto.

### `walk-loop`
Passada de 1,92 em 1,20 s. Pousam: pé E q 1, punho E q 10, pé D q 19, punho D q 28. Cada um fica 23 quadros no chão, por isso há sempre dois ou três apoios. O punho pousa com a primeira falange e rola sobre os nós. Punhos em x ±1,00 e pés em ±0,60; punho sobe 0,25, pé 0,15. Peito cai 0,045 a cada punho e a cabeça, a direito, responde 6°. O jogo pode tocar de 0,8 a 1,4 (1,3 a 2,2 m/s).

### `idle-loop`
q 1 = o desenho: punhos em (-1,34; -1,32) e (1,28; -0,78), tornozelos em y 0,92 (E) e 1,18 (D), cabeça a 27° para a esquerda e tombada 8°. Duas respirações (peito 0,025, costelas 2°). A cabeça varre até 10° para a direita no q 60 e volta; o queixo bate no q 84. Apoios parados.

### `spawn`
Começa quando a ação do dono, `ult_ossuary`, chega ao efeito (0,90 s).
| q | O que acontece |
|---|---|
| 1 | tudo abaixo do chão |
| 1–8 | as cinco pontas furam a terra, até z ~0,9 |
| 8–14 | o punho direito rompe e crava-se (q 10); o esquerdo no 14 |
| 14–30 | iça-se nos braços: dorso, chifres, crânio; os olhos acendem no 24 |
| 30–38 | pés no chão no 32 e no 35; sacode a terra, queixo aberto |
| 38–46 | assenta na pose do q 77 do `stomp-loop`, para emendar sem mistura |

**Conta dos 12 s:** nasce em 0; primeiro golpe em 2,67 s e depois a cada 1,5 s; o sétimo e último cai em 11,67 s; a `death` começa em 12,0, com os dois punhos no chão.

### `death`
| q | O que acontece |
|---|---|
| 1 | igual ao q 32 do `stomp-loop` |
| 1–6 | fica imóvel; os olhos apagam até ao 8 |
| 6–20 | a cabeça solta-se, cai e tomba sobre um chifre (chão no 20) |
| 14–28 | omoplatas escorregam, braços desmontam-se; o peito bate no 28 |
| 28–40 | costelas abrem para os lados, a crista cai, a bacia senta-se no 34 |
| 40–55 | corda, corrente e mortalha pousam por cima |
| 55–67 | parado: monte de 0,93 de alto, com um chifre a 1,21, em 3,35 × 3,25 |

Só o osso `olhos` encolhe; nenhum outro some: o jogo afunda o monte. **Os olhos e o brilho apagam-se pela força de emissão do material**, que o jogo baixa a zero em 0,27 s; no `spawn` sobe entre 0,63 e 0,77 s.

## 5. Cores e materiais
| Chave | Hex | Uso | Aspereza |
|---|---|---|---|
| `osso` | #DDD0AE | **dominante**, metade da área; quinas gastas #F3EBD3 | 0,48–0,72 |
| `osso_mel` | #A0835A | manchas largas e veio #7E6644, perto das juntas | 0,65 |
| `racha` | #1E150E | rachas compridas e poucas, covas #241810, poros #3A2A1B | 0,80 |
| `chifre` | #6B5038 | vale dos anéis; crista dos anéis #B9A27C, ponta #4A3526 | 0,50 |
| `ferro` | #5E4238 | ferrugem; metal à vista só nas quinas, #7C756C | 0,42–0,90 |
| `corda` | #8D7850 | entre os fios #4E3D27 | 0,90 |
| `mortalha` | #4A4038 | dobras claras #8A7C6C, beira #15110E | 0,92 |
| `terra` | #33271C | torrões e raízes; punhos e pés sujos #4A3A29 até z 0,55 | 0,96 |
| `luz` | #3DFFC4 | só olhos e o brilho que derramam | emissão |

- Metálico só nas quinas do ferro. Dentes: #EDE3C4 com manchas #A88A55.
- **Brilho derramado** (há na imagem): pintar no mapa de emissão, a 10–20% da força dos olhos, no aro da órbita, na face de dentro das costelas da frente, na beira das omoplatas e na corda, a sumir em 0,6. Nunca nas juntas, na crista ou nos punhos.
- **Contraste** (luminância calculada): chão 0,01 a 0,04; osso 0,64; mel 0,24; mortalha 0,05; terra 0,02. O osso lê-se sozinho; a mortalha e a terra servem de fundo escuro às costelas.
- **Ponta do chifre:** #4A3526 dá 0,04 e some no chão. Escurecer só os últimos 0,15 e deixar um fio gasto #8C7150 na quina de cima.
- **Sombra na raiz:** escurecer o pé de cada ponta da crista e de cada costela, para as formas se separarem.
- **Atlas** (2048 cheia, 1024 leve), em %: crânio 20, punhos 18, costelas 14, crista e vértebras 12, chifres 8, braços 8, pernas e pés 8, omoplatas 6, resto 6. Punhos, costelas e pernas partilham o espaço dos dois lados; crânio e omoplatas não. Mapas: cor, normal, oclusão/aspereza/metal, emissão.

## 6. Leitura no jogo
Câmera a 42°, campo de 32°, a 14 m: uns 90 px por metro em 720p. Prova dura: a besta inteira em 64 px de alto (uns 80 mm por px).

| Lê-se, por ordem | 720p | Em 64 px |
|---|---|---|
| 1. Chifres largos com dois olhos acesos | 237 px; órbita 15 | 33 px; 2 |
| 2. Dois punhos enormes à frente | 56 px cada | 8 px |
| 3. Leque da crista | de frente, 10 a 36 px entre pontas; as duas mais juntas têm alturas bem diferentes | 1 a 5 px |

**Para a crista não virar feixe de frente:**
1. As pontas alternam de lado; vistas de frente, caem em x -0,55, -0,45, -0,23, 0,18 e 0,44.
2. Alturas em escada: a de trás fica a z ~2,8, a da frente a ~3,35 e as do meio entre 3,3 e 3,62.
3. No desenho são lâminas finas de frente (0,10). Engrossar para **0,15 na base e 0,11 a meio**; o fundo (0,24) fica igual.
4. Raiz escura, ponta clara.

**Seis ângulos:** frente e diagonais da frente mostram a máscara e os punhos; de lado, a corcova e o leque; das costas, o leque, a mortalha escura e as pontas dos chifres dos dois lados. Se de costas os chifres sumirem atrás das omoplatas, baixe as omoplatas 0,05 e não mexa nos chifres.
**Aviso do golpe:** o punho no alto tem de ser uma mancha clara separada da crista e do chifre nos seis ângulos. Se falhar num, mude o x e o y do punho, nunca o tempo.

## 7. Notas para o Modelador
**Essencial, por ordem:** chifres e testa; punhos de gorila; dorso alto e ancas baixas; leque da crista; peito fundo com vãos; argola e corrente.
**Não incluir:** sangue, crânio humano, símbolo religioso, luz nas juntas ou no peito, ossinhos a encher os vãos, pelo ou pele, armas.
**Conferir antes de entregar:** ao lado da imagem, na mesma câmera; de frente a 42°; de costas; e com o braço erguido do q 4.
