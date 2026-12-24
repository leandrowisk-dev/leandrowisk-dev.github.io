# Lacaio de elite: roçadoura grande

Código em `props_elite.py`, conferência em `props/rocadoura_elite.png` (com a comum ao lado). Medidas em mm. A roçadoura aprovada
(`props.py`, `props.md`, `props/rocadoura*.glb`) **não muda**. Regravar os avulsos: `python3 personagens/lacaio-do-ermo/props_elite.py`.

| Arquivo | Osso | Triângulos (teto) | Textura |
|---|---|---|---|
| `props/rocadoura_elite.glb` | `sec_arma` | **814** (840) | recorte do atlas de 1024 |
| `props/rocadoura_elite_leve.glb` | `sec_arma` | **270** (300) | recorte do atlas de 512 |

## A ideia
É a **mesma malha** da comum: mesmos triângulos, mesmas ilhas de UV. Só os vértices da lâmina foram levados para o contorno novo.
- **Cabo, encaixe e cravo são idênticos**, até s 1300. As pegas (`PEGAS`), as poses e o osso são os da comum.
- **O atlas do lacaio serve como está**: nada muda de lugar, nenhum pixel novo. Conferido: as UV batem com as do `.glb` pronto, cheia e leve.
- **Lê como metal pelo mesmo motivo que a comum**: cor quase lisa e metal 1,0, rugosidade de 0,15 a 0,40 e o relevo que faz o brilho andar pela
  face. Tudo vem no atlas.

## Uso
```python
import props, props_elite
rc = props_elite.rocadoura_elite(versao, m, uv_origem=(x / 1024, y / 1024))   # os argumentos de props.rocadoura
props.posicionar(rc, arm)
```

## Medidas
| | Comum | Design do elite | Malha |
|---|---|---|---|
| Total; lâmina | 1640; 340 | 1810; 510 | 1810; 510 |
| Largura: base, meio, antes da ponta | 62, 70, 45 | 66, 98, 60 | iguais |
| Bico; raio por dentro | 78; 95 | 128; 140 | iguais, fecha a 70° |
| Gancho | 48 × 26 | 66 × 42 | igual, a ponta a 122 do encaixe |
| Fio claro | 9 | 14 | 14, a afinar para o bico |
| Dentes no fio | 2,2 e 3 | | 3 e 4, na mesma ordem |

## Avisos
- **Densidade:** a lâmina fica a ~0,38 px/mm, contra 0,57 da comum. A dos 510 não cabe no bloco (256 px) à densidade da comum. Na câmera do jogo
  não se nota; muito de perto, as marcas de martelo ficam 1,5 vez maiores.
- **Alcance:** a ponta avança 170 e o bico mais 64 para a frente. O Animador confere chão no `attack` 20, `death` e `spawn`, e a perna no `run-loop`.
- Quem reassar o atlas: `pintura.rocadoura` mede tudo na lâmina comum, e é ela que deve ir ao forno.
