# Bruxa do Fogo: revisão

## Rodada 1 — 2027-01-01 (final)

**Veredito:** CORREÇÕES NECESSÁRIAS, só de texto. Modelo, armas, ações e imagens estão aprovados: nada a refazer.

### Inspeção do modelo
| | Cheia | Leve |
|---|---|---|
| Altura | 1,758 m | 1,751 m |
| Triângulos | 17 545 | 5 984 |
| Ossos; pesos por vértice | 64; 4 no máximo, nenhum solto | igual |
| Atlas; problemas | 2048; nenhum | 1024; nenhum |

### Checklist
| Item | Status | Observação |
|---|---|---|
| Ações e ossos | ✅ | 29 ações e 64 ossos, mesmos nomes em cheia, leve e `acoes/`, `.glb` e `.fbx`; nos `.glb`, mesmas durações e curvas (diferenças só de arredondamento) |
| `armas.json`, `bruxa_efeitos.json` | ✅ | nenhuma ação inexistente; 29 entradas de efeito; `onda` no `cast` e nos quatro `cast_*`; nenhum `aro` |
| `animacao.md` | ✅ | contagem, tempos, `onda` e orbe certos |
| `design.md`, `design.json` | ❌ | armas antigas (correção 1) |
| `armas.md` | ❌ | pega antiga da varinha (correção 3) |
| `modelo.md` | ⚠️ | tamanhos velhos (correção 4) |
| `roteiro.md` | ⚠️ | não diz qual das três imagens ficou (correção 5) |
| `licencas.md` | ❌ | faltam as texturas das armas (correção 2); o resto é CC0 |
| Caminhos de máquina, obras, atores | ✅ | nenhum encontrado, por busca de texto, também nos binários |
| Imagens | ✅ | nas folhas paradas: sem braço partido, arma no corpo, buraco ou plástico além do já aceite. Deslize de pés: pelos números de `animacao.md`, não medido de novo |

### Correções
1. **[Designer] Alta.** `design.md` secção 9 e `design.json` `pegas` ainda trazem mangual, tocha, bastão e frascos → varinha (direita), orbe (a flutuar na direita), livro (esquerda, chama da mão direita acesa) e cajado (duas mãos), com os encaixes a remeter para `armas.json`. Nos mesmos ficheiros:
   - secção 8: o fogo de golpe já não é "aro no chão", é a `onda`;
   - teto da cheia: 17 600 aqui, 17 800 em `modelo.md`; usar um só;
   - secção 12: tirar as dúvidas já decididas (mãos das armas, peças trocáveis).
2. **[Materiais] Alta.** `licencas.md` não cobre as armas → juntar madeira, carvão, ferro e folha (`armas_jogo.py`), e o cobre e o couro delas (`tinta.py`): gerados pelo estúdio, CC0, 2026-12-30.
3. **[Props] Média.** `armas.md`, "Encaixe", descreve a pega antiga da varinha (indicador quase esticado, 25 graus, `PEGA`) → punho fechado, `varinha_pega.json` e quadro 1 de `idle_wand-loop`, como em `armas.json`. Na guarda do cajado, tirar "ponto de partida para o Animador": as ações já existem.
4. **[Modelador] Baixa.** `modelo.md`: `.glb` de 5,2 e 1,7 MB → 7,0 e 3,6 MB, com as 29 ações dentro; remeter para `animacao.md` e `armas.md`.
5. **[Roteirista] Baixa.** `roteiro.md` ainda recomenda a imagem 1 → dizer que o usuário escolheu a 3 sem a cauda, com pés de fogo, e que o pano do pescoço deu lugar à gola.

### Observações menores (não bloqueiam)
- `renders/armas_modelo.jpg` mostra a pega antiga da varinha; a certa está em `animacoes/varinha_pegada_v2.jpg`. Basta uma nota em `armas.md`.
- `animacoes/orbe_rascunhos.gif` e `orbe_rascunhos_folha.jpg` são rascunhos já decididos: podem sair.
- Não há `referencias.md`, `silhueta.png`, `tpose.png` nem `rig_teste.png`. As provas em `renders/` e as folhas das ações cobrem a maior parte.
- `pedido.md` e `conceitos/` falam das armas antigas como histórico: fica.

### Aceite, não corrigir
- Coxa a passar a saia até 79 mm nos gestos agachados.
- Pé a deslizar 9 mm num quadro do `cast`.
- Varinha a 14° do centro da onda.
- Os outros limites escritos em `animacao.md`, entre eles o livro a entrar no joelho no `dash`, que o jogo tem de esconder ou fechar.

### Fecho do Diretor — 2027-01-01
As cinco correções de texto estão feitas. **Aprovada.**
