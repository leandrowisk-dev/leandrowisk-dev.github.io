# Otimização: o que já fazemos, o que falta e a ordem

Pedido do usuário em 2026-12-27. Fontes: documentação da Godot (desempenho 3D, renderizadores) e relatos de fóruns, comparados com o que está em `tecnica.md`.

## Já temos
Multidão com poses assadas (MultiMesh), sombras e anéis num desenho só, golpe em área por lista, partes tapadas cortadas, aquecimento de efeitos, passada de profundidade desligada, sombra a 2048, ritmo automático de inimigos (40, 24, 14), textos em oito tamanhos, roupas lidas só ao vestir.

## Falta, por ordem de ganho
1. **Resolução do mundo que se ajusta sozinha.** Não existe no projeto. O mundo 3D passa a 100, 85 ou 70% da tela quando o celular aperta; botões e letras ficam sempre nítidos. Deve ser o primeiro degrau do ritmo automático, **antes** de tirar inimigos. Confirmar primeiro que `scaling_3d_scale` funciona no nosso modo na web, com foto em zoom. Pequeno.
2. **Imagens comprimidas dentro da placa.** Hoje vão em webp com perda e abrem sem compressão: são a maior parte da memória de vídeo. ETC2, ASTC ou Basis Universal gastam uma fração, mas podem engordar a página. Provar com duas imagens (um corpo e um chão) os três pesos: página, vídeo e tempo de abrir. Médio.
3. **Pensar menos vezes.** Quem está longe ou à espera decide 10 a 15 vezes por segundo, em vezes alternadas com os outros; golpe, aviso e movimento à vista continuam em todos os passos. Hoje são 2,4 ms por passo com 40 vivos no computador, e mais no celular. Médio.
4. **Regiões à parte** (já planeado em `tecnica.md`). Antes da segunda região. Grande.

## Não vale a pena agora
- **Esconder o que está atrás de paredes:** a câmera olha de cima, pouco fica tapado.
- **Luz assada no cenário:** engorda a página, e o que pesa é a gente, não a luz.
- **Modelos mais simples ao longe:** a câmera está sempre à mesma distância.

## Condição
Nada disto se decide bem sem um celular real. O item 1 traz também um mostrador de quadros por segundo nas Opções.
**Quando:** 1 junto com o próximo trabalho do Programador; 2 e 3 antes da Besta do Ossário; 4 antes da segunda região.
