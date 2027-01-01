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
| `apk.py ... --endereco https://... --chave-da-atualizacao <arquivo>` | o mesmo, e o APK passa a atualizar-se sozinho daquela pasta (sem endereço, não pede internet) |
| `atualizacao.py <jogo> --chave-da-atualizacao <arquivo> --saida <pasta>` | gera a pasta que o servidor serve: `versao.json`, a assinatura e o pacote |
| `status.py <jogo> <setor> <estado> "nota"` | marca o andamento |
| `painel.py` | gera o painel para publicar |

### Atualizar sem instalar outra vez
1. Uma vez por jogo: `atualizacao.py --nova-chave-da-atualizacao <arquivo>`. A chave fica fora do git e fora do servidor, com uma cópia
   noutro lugar. Não é a chave do APK.
2. Uma vez: `apk.py` com `--endereco` e `--chave-da-atualizacao`, e instalar esse APK. O endereço é uma pasta `https` com certificado
   reconhecido (Let's Encrypt serve; um feito em casa não).
3. A cada versão: `atualizacao.py`, e copiar a pasta para o servidor: primeiro o `.pck`, `versao.json` no fim. Basta servir arquivos.

Mudou a Godot, o `project.godot` ou `nucleo/arranque.gd`? O `motor` muda e quem tem o APK antigo é avisado de que precisa do novo: gere e
entregue um APK. A versão é ano, mês, dia e hora (UTC): um pacote feito na mesma hora do APK não conta como mais novo.
Só `vilar-do-ermo` tem o recurso (`nucleo/arranque.gd`, `nucleo/atualizador.gd`); os porquês estão na `tecnica.md` dele.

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
