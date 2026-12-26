# Gravar no vale: lista para o Programador (depois da 2b)

A regra está em `livro/lendarios-e-ultimate.md`, "O Livro de poderes e Gravar": no primeiro prêmio, os poderes das duas lendárias recusadas vão para o Livro. Preço e Ferro não mudam.

- **Correção do Diretor:** vale para o **primeiro prêmio escolhido depois de a regra existir**, guardado por uma marca no save, e não para "a primeira cidade". Assim, quem já tem um jogo salvo também ganha os dois poderes no próximo prêmio.
- `lendarios.json`: `cidade.primeira_ensina_as_outras` = true; `metas.so_grava_do_poder` 20 → 10; `metas.poderes_vestidos_depois_da_jornada` → [3, 4.5]; texto de `livro_de_poderes.entra`.
- Primeiro uso guiado: o Rui abre uma vez em Gravar, com peça e poder já escolhidos.
- `economia.py`: a regra, com os 3 poderes fixos do Casal; `DEPOIS` 9 → 18; "três horas" lê a 12ª visita. Depois, `--grava`.
- `simular.py`, `CASOS_2`: poderes em Vilar 2 → 3, no vale 3 → 4.
- Piloto: antes de vender uma Rara, contar o poder que se podia gravar nela; visitar o pátio depois da última cidade.
- Alinhar a regra 3 de "Lendários" e o critério 14.
- **Pronto quando:** em 32 jornadas com a visita final, 45% gravaram ao voltar de Vilar e 75% no vale, média de 1 a 2; mortes do Normal e do Difícil vigiadas.
