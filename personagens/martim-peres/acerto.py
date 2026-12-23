"""Acerto final da malha do Martim, só movendo vértices (ver comum/acerto.py).

  - cheia e leve, dos dois lados: a borda do branco do olho vai 4 a 6 mm para fora e para trás, por baixo do canto da pálpebra. O canto abria
    além do olho e mostrava o escuro de dentro da cabeça. A pele do rosto não muda;
  - cheia, olho esquerdo: um ponto da pálpebra de baixo, junto ao canto de fora, sobe 3 mm e fica na linha dos vizinhos.
"""
from comum import acerto as _A

TABELA = {
    "cheia": """
        4281 -12615 173631 4650 -12150 173550; -4281 -12615 173631 -4650 -12150 173550; 4111 -12615 172667 4450 -12250
        172450; -4111 -12615 172667 -4450 -12250 172450; 3869 -13479 172439 3870 -13600 172730""",
    "leve": """
        4106 -12665 172670 4750 -12150 172750; -4106 -12665 172670 -4750 -12150 172750; 4106 -12665 174094 4750 -12150
        173800; -4106 -12665 174094 -4750 -12150 173800""",
}


def acertar(ob, versao):
    """Vértices movidos (0 se não há o que acertar ou se já estava feito)."""
    return _A.aplicar(ob, TABELA[versao], "martim-peres, " + versao) if versao in TABELA else 0
