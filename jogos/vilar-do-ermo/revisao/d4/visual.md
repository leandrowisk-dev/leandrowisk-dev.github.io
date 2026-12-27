# Passo de imagem: as doze técnicas do vídeo que o usuário mandou

2026-12-27. Origem: vídeo de Marcos Vieira indicado pelo usuário (lemos o texto da publicação, não vimos o vídeo). Lá é three.js, gravado em qualidade máxima; o autor diz que ao vivo no navegador a imagem é mais simples. Aqui o alvo é celular, com 40 inimigos: serve a técnica barata que dá o mesmo efeito.

**Diagnóstico das nossas fotos (`mundo-locais`, `mundo-campo`):** as figuras e as telas já têm qualidade; o cenário não acompanha. Chão liso de uma cor só, pedras e tampas de oito lados, objetos pousados sem sombra de contato, campo vazio entre os lugares. É aqui que está a cara de papel.

| Técnica | Hoje | Decisão |
|---|---|---|
| 1. Ruído procedural | uma textura por chão | **Fazer:** misturar terra, erva, folhas e pedra por ruído e por distância à estrada |
| 2. Mapa de normais | nenhum no cenário | **Fazer:** chão, muro, telha, madeira; a luz rasa do sol passa a mostrar relevo |
| 3. Mapa de rugosidade | valor único | **Fazer:** num canal da mesma imagem; pedra molhada, poças, metal |
| 4. Oclusão de ambiente | não há | **Fazer assada:** escurecer cantos, pés de muro e de objetos na cor do vértice, sem custo por quadro |
| 5. Céu HDRI | cor lisa | **Versão leve:** luz de cima fria e de baixo quente, e uma imagem pequena de céu só para água e metal |
| 6. Sombras suaves | já temos | manter |
| 7. Reflexo planar | água sem reflexo | **Imitar** com a imagem do céu; o a sério desenha a cena duas vezes |
| 8. Dispersão de luz | não há | **Fazer nas folhas e nos panos** (luz que atravessa), barato |
| 9. Partículas | só nos golpes | **Fazer:** folhas ao vento, bruma rasteira, cinza, brasas, pó; poucas e num desenho só |
| 10. Luz volumétrica | não há | **Imitar:** feixes em malha na igreja, no bosque e na fogueira |
| 11. Desfoque de movimento | não há | **Não fazer:** pesa e apaga os avisos de golpe |
| 12. Correção de cor | uma só | **Fazer:** uma por lugar e por estado (vivo, tomado, evento) |

Mais duas, que não estão no vídeo e que as fotos pedem: **formas** (pedras, tampas e árvores com silhueta irregular) e **densidade** (erva, raízes, cercas, ruínas entre os lugares), as duas em MultiMesh.

**Ordem:** primeiro um só lugar, Covas dos Roçadores, com tudo, em antes e depois. Se convencer, o resto do vale.
**Limites:** 150 desenhos e 250 mil triângulos com 40 vivos; 165 MB de vídeo; página até 49 MB; texturas CC0 já permitidas (ambientCG, Poly Haven) ou por código. Por isso o item 1 de `otimizacao.md` (resolução que se ajusta) e a prova das imagens comprimidas vêm antes ou junto.
**Quando:** depois do equilíbrio de combate, ao mesmo tempo que a árvore livre (2 agentes: Arte e Programador).
