"""Poses de prova das sete ações do design. São pontos de partida para o Animador, não animações."""
from __future__ import annotations

from animais.pose import Pose

MAO, PE = (-317., 32.), (317., 32.)                           # onde pousam a mão e o pé (cabeça dos dedos)


def _erro(p, **alvos):
    p.erro = {k: round(p.pata(k, *v), 1) for k, v in alvos.items()}
    return p


def descanso(o):
    return Pose(o)


def parada(o):
    p = Pose(o).gira(pescoco_1=22, pescoco_2=16, cabeca=-12, cauda_1=-6, orelha_E=-4, orelha_D=-4)
    return _erro(p, mao_E=((MAO[0] - 60, 32), 0), mao_D=((MAO[0] + 6, 32), 0), pe_E=((PE[0] + 14, 32), 0), pe_D=((PE[0] - 26, 32), 0))


def _nariz(p, y, z, ossos=("pescoco_1", "pescoco_2", "cabeca"), peso=.10):
    return p.mirar(lambda M: p.ponta("cabeca", M), (y, z), list(ossos), peso)


def bote_encolhido(o):
    p = Pose(o).gira(pelvis=(3, 0, 0), lombo=5, peito=0, pescoco_1=-8, pescoco_2=14, cabeca=6, cauda_1=62, cauda_2=14, cauda_3=8, orelha_E=(-70, 0, 0), orelha_D=(-70, 0, 0))
    p.move(pelvis=(0, 120, -108), escapula_E=(0, 6, 35), escapula_D=(0, 6, 35))
    _nariz(p, -620, 470)
    return _erro(p, mao_E=((MAO[0], 32), 0), mao_D=((MAO[0] + 40, 32), 0), pe_E=((PE[0] - 10, 32), 0), pe_D=((PE[0] - 40, 32), 0))


def bote_esticado(o):
    p = Pose(o).gira(pelvis=(-24, 0, 0), lombo=-7, peito=-3, pescoco_1=-4, pescoco_2=6, cabeca=12, queixo=26, cauda_1=34, cauda_2=10, orelha_E=(-70, 0, 0), orelha_D=(-70, 0, 0))
    p.move(pelvis=(0, -300, -80))
    p.mirar(lambda M: p.ponta("queixo", M), (-980, 905), ["pelvis", "lombo", "peito", "pescoco_1", "pescoco_2", "cabeca"], .3)
    p.gira(escapula_E=-10, escapula_D=-6, umero_E=-34, umero_D=-22, radio_E=-36, radio_D=-48, mao_E=62, mao_D=70, dedos_mao_E=20, dedos_mao_D=24)
    return _erro(p, pe_E=((PE[0] - 10, 61), 30), pe_D=((PE[0] - 45, 64), 34))


def galope_encolhido(o):
    p = Pose(o).gira(pelvis=(-12, 0, 0), lombo=18, peito=8, pescoco_1=4, pescoco_2=6, cabeca=-10, cauda_1=52, cauda_2=12, orelha_E=-25, orelha_D=-25)
    p.move(pelvis=(0, -20, 6))
    return _erro(p, mao_E=((-110, 118), 70), mao_D=((-60, 160), 80), pe_E=((-90, 95), 18), pe_D=((-20, 70), 10))


def galope_esticado(o):
    p = Pose(o).gira(pelvis=(8, 0, 0), lombo=-14, peito=-6, pescoco_1=22, pescoco_2=10, cabeca=-14, cauda_1=58, cauda_2=14, cauda_3=6, orelha_E=-25, orelha_D=-25)
    return _erro(p, mao_E=((-680, 190), -20), mao_D=((-600, 130), -14), pe_E=((665, 175), 75), pe_D=((620, 125), 70))


def trote(o):
    p = Pose(o).gira(pescoco_1=26, pescoco_2=16, cabeca=-14, cauda_1=14, cauda_2=6)
    return _erro(p, mao_E=((MAO[0] - 190, 34), -8), pe_D=((PE[0] - 170, 34), -4), mao_D=((MAO[0] + 130, 110), 62), pe_E=((PE[0] + 150, 78), 42))


def uivo(o):
    p = Pose(o).gira(pescoco_1=-34, pescoco_2=-24, cabeca=-18, queixo=12, orelha_E=-30, orelha_D=-30, cauda_1=-4)
    return _erro(p, mao_E=(MAO, 0), mao_D=((MAO[0] + 20, 32), 0), pe_E=(PE, 0), pe_D=((PE[0] - 30, 32), 0))


def deitado(o):
    """Sobre o lado esquerdo: a pelve deita-se, a coluna acompanha e a cabeça roda para o chão."""
    p = Pose(o).gira(pelvis=(0, -90, 0), lombo=5, peito=4, pescoco_1=(8, -6, 0), pescoco_2=(6, -8, 0), cabeca=(-2, -12, 0), queixo=4, orelha_E=(-65, 60, 0), orelha_D=(-20, 0, 0), cauda_1=(20, 0, 0), cauda_2=(8, 0, 0),
                     escapula_E=6, umero_E=-14, radio_E=-22, mao_E=34, dedos_mao_E=14, escapula_D=(-6, 0, 4), umero_D=(-12, 0, 8), radio_D=-34, mao_D=44, dedos_mao_D=14,
                     femur_E=-10, tibia_E=24, metatarso_E=-10, dedos_pe_E=18, femur_D=(-18, 0, 7), tibia_D=22, metatarso_D=-4, dedos_pe_D=20)
    p.move(pelvis=(0, 0, -500))
    alt = lambda osso, z, quem: p.mirar(lambda M: p.ponta(osso, M), z, quem, .04, 2, (2,))  # noqa: E731     altura do chão, pelo eixo Z
    alt("peito", 114, ["lombo", "peito"])
    alt("cabeca", 86, ["pescoco_1", "pescoco_2", "cabeca"])
    for lado, zm, zp in (("E", 52, 48), ("D", 108, 110)):
        alt("radio_" + lado, zm + 16, ["escapula_" + lado, "umero_" + lado])
        alt("mao_" + lado, zm, ["radio_" + lado, "mao_" + lado])
        alt("tibia_" + lado, zp + 14, ["femur_" + lado, "tibia_" + lado])
        alt("metatarso_" + lado, zp, ["metatarso_" + lado])
    alt("cauda_3", 45, ["cauda_1", "cauda_2", "cauda_3"])
    p.erro = {}
    return p


POSES = dict(parada=parada, bote_encolhido=bote_encolhido, bote_esticado=bote_esticado, galope_encolhido=galope_encolhido, galope_esticado=galope_esticado, trote=trote, uivo=uivo, deitado=deitado)
