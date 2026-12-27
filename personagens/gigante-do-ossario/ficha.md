# Besta do Ossário — Ficha

![preview](preview.png)

**Status:** APROVADO (2026-12-27, 1 rodada de revisão)
**Conceito:** a suprema do Venâncio Cardo. Os ossos do ossário erguem-se numa besta de carga com cabeça de touro, punhos de gorila e argola na venta. Dura 12 s, é aliada dele e bate com um punho de cada vez.
**Escolha do usuário:** proposta 2 (`conceitos/proposta_2.png`).

## No jogo
- **Nome na tela:** Besta do Ossário. Pasta e ficheiros: `gigante-do-ossario`.
- **Espaço:** só esbarra em paredes, com um círculo de raio 1,0 m sob os ombros. Não empurra ninguém.
- **Dano:** roda de raio 3 m, centro 1,20 m à frente. A onda nasce no centro, o pó no punho.
- **Olhos:** o osso `olhos` encolhe na `death` e cresce no `spawn`; o jogo baixa e sobe também a emissão, para o brilho pintado sumir.
- **Tapa inimigos:** o jogo pontilha-a. O material é um só e opaco.

## Ficheiros
Esqueleto próprio de 41 ossos (não é Mixamo), uma malha, um material.

| Versão | Triângulos | Textura | Godot, web | Unity (*Rig = Generic*) |
|---|---|---|---|---|
| Leve (a do jogo) | 7 711 | 1024 | [.glb](gigante-do-ossario_leve.glb) | [.fbx](gigante-do-ossario_leve.fbx) |
| Cheia | 24 449 | 2048 | [.glb](gigante-do-ossario.glb) | [.fbx](gigante-do-ossario.fbx) |

3,62 m de altura.

## Ações
| Ação | Segundos | O que importa |
|---|---|---|
| `spawn` | 1,50 | começa no efeito de `ult_ossuary`; emenda em 2,533 s do golpe, sem mistura |
| `idle-loop` | 4,00 | |
| `walk-loop` | 1,20 | 1,6 m/s; aceita ritmo de 0,8 a 1,4 |
| `stomp-loop` | 3,00 | avisos 0,10–0,50 e 1,60–2,00; **acertos 0,70 e 2,20**; vindo de outra ação, entrar em 2,533 s com mistura de 0,15 a 0,20 |
| `death` | 2,20 | começa em 1,033 s do golpe; parada desde 1,80; o jogo afunda o monte |
| `hit` | 0,40 | somada, opcional |

Valores completos em [animacao.md](animacao.md).

## Documentos
[design.md](design.md) · [modelo.md](modelo.md) · [materiais.md](materiais.md) · [animacao.md](animacao.md) · [revisao.md](revisao.md) · [licencas.md](licencas.md) (tudo feito por código do estúdio, uso comercial livre)

## Ressalvas
- De perto, a leve mostra facetas nas vértebras e na mortalha, e o peito é vazado. Não se nota na câmera do jogo.
- No monte da `death` alguns ossos cruzam-se.
- Vista no Blender e em three.js; ainda não no Godot nem na Unity.
