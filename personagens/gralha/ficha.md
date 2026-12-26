# Gralha-preta — Ficha do personagem

![preview](preview.png)

**Status:** APROVADO (2026-12-26, 2 rodadas de revisão)
**Conceito:** a ave preta que anda em bando pelo ermo, bica o que os outros deixam e se cala quando alguém chega.

## No jogo
- **Papel:** animal miúdo. Avisa que há gente por perto e marca a terra que Venâncio já tomou.
- **Silhueta:** pousada, uma gota de bico curto; a voar, uma cruz larga com dedos na ponta da asa.

## Modelo 3D
Duas formas no mesmo arquivo, sem esqueleto: `pousada` (142 triângulos) e `voando` (150). Um material, textura de 64 × 64.
O movimento sai de um shader, que lê a marca guardada na cor dos vértices: bater as asas, planar, bicar o chão e esticar o pescoço em alerta. Assim um bando inteiro custa muito pouco.

| Uso | Arquivo |
|---|---|
| Godot, web | [gralha.glb](gralha.glb) · [gralha_voando.gdshader](gralha_voando.gdshader) · [gralha_pousada.gdshader](gralha_pousada.gdshader) |
| Unity | [gralha.fbx](gralha.fbx) (o shader tem de ser escrito lá) |

**No jogo:** a receita do bando está pronta a copiar em [modelo.md](modelo.md), testada no Godot 4.7.2. Prévias em [animacoes/](animacoes/).

## Arquivos
- Design: [design.md](design.md) · [design.json](design.json) · [referencias.md](referencias.md) · [prompts-imagem.md](prompts-imagem.md)
- Notas: [modelo.md](modelo.md) · Licenças: [licencas.md](licencas.md) · Revisão: [revisao.md](revisao.md)

## Ressalvas
- Pousada, de frente e em chão escuro, ao longe é só um ponto. Pôr o bando em chão claro ou de lado.
- De perto, a pele do pescoço estica na bicada; na câmera do jogo não se vê.

Ainda não foi vista num telemóvel nem na Unity.
