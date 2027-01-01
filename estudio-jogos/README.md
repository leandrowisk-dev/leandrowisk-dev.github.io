# Estúdio de Jogos

O irmão do Estúdio de Personagens: uma equipe de agentes que faz jogos em Godot, inteira na
nuvem. Os personagens de `personagens/` entram nos jogos já animados e com os kits.

## Pedir um jogo
```
/novo-jogo <conte a ideia>
```
ou só diga na conversa o que quer. O jogo aparece jogável no **Painel do Estúdio de Jogos**,
que abre no celular.

## Equipe
Diretor → Game designer → Programador (fatia jogável) → Combate → Fases → Arte, Interface e Som →
Testador → aprovação. As instruções ficam em `.claude/agents/jogo-*.md`.

**Divisão:** personagem, animal, lacaio e qualquer criatura são feitos no Estúdio de Personagens.
Aqui se faz todo o resto. O que falta vai para `jogos/<slug>/encomendas.md`.

## Ferramentas
| Comando (`python3 estudio-jogos/...`) | Faz |
|---|---|
| `setup.py` | instala a Godot (as outras chamam sozinhas) |
| `novo_jogo.py <slug> "Nome" [--em-pe]` | abre `jogos/<slug>/` a partir de `base/` |
| `importar_personagem.py <jogo> <personagem>... [--kits 0,3,6]` | traz personagens, velocidades e tempo dos golpes |
| `importar_personagem.py <jogo> <personagem> --de <ramo> [--soltos flecha] [--sem work-loop] [--enxuto]` | o mesmo, lendo do git um personagem que ainda está no ramo do outro estúdio; o commit fica fixo em `elenco.json` |
| `sons.py <jogo>` | gera os efeitos sonoros básicos |
| `testar.py <jogo>` | importa, roda os testes e põe o robô para jogar em 3 telas, com fotos |
| `exportar.py <jogo>` | gera a versão de navegador e a confere num Chromium |
| `apk.py <jogo> --chave <arquivo> --senha-em <arquivo>` | gera o APK para Android, assinado. A chave e a senha ficam com o dono do jogo, nunca no git |
| `status.py <jogo> <setor> <estado> "nota"` | marca o andamento |
| `painel.py` | gera o painel para publicar |

O jogo `sala-de-teste` é o próprio projeto-base (`base/`): serve para ver um personagem
recém-chegado andando, batendo e trocando de equipamento.

Técnicas e ferramentas de fora (física, terreno, efeitos, inimigos), com o que serve para cada tipo de
jogo: `guias/ferramentas-externas.md`.

## Pasta de um jogo
```
jogos/<slug>/
├── ficha.md       ← resumo final      ├── arte.md, interface.md, som.md
├── pedido.md      ← pedido e log      ├── testes.md    ← veredito de cada rodada
├── gdd.md         ← regras            ├── status.json  ← andamento (painel)
├── fases.md, tecnica.md               └── projeto/     ← projeto Godot
```
Requer Python com `numpy` e `Pillow`, já presentes no ambiente da nuvem.
