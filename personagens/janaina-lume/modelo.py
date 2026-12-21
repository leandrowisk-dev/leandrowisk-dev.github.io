"""Modelo 3D de Janaína Lume. Rodar: python3 personagens/janaina-lume/modelo.py"""
import sys, pathlib, math
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parents[1] / "estudio"))
from blender_lib import *

import bpy
from mathutils import Euler, Vector

design = carregar_design(AQUI)
preparar_cena()
m = materiais_da_paleta(design["paleta"], {
    "latao": {"metalico": 0.6, "rugosidade": 0.4},
    "ferro": {"metalico": 0.5, "rugosidade": 0.5},
    "branco_renda": {"rugosidade": 0.8},
})
# O globo do lampião é branco_renda SEM emissão: o material é compartilhado com renda,
# pena, bilhetes, gola e sola (um material por cor da paleta), e todos brilhariam juntos.

H = design["altura_m"]                         # 1.60 m
MARCO = design["proporcoes"]["marcos_altura_fracao_H"]
LARG = design["proporcoes"]["larguras_m"]
z = {k: v * H for k, v in MARCO.items()}       # marcos de altura em metros

R = math.radians
INCLINACAO = 7                                 # graus, tronco+cabeça para a frente (-Y)
PIVO = (0, 0, z["cintura_cinto"])              # gira em torno da cintura


def inclinado(p):
    """Ponto da pose neutra levado para a pose inclinada (para ligar peças de cima e de baixo)."""
    return girar_ponto(p, PIVO, INCLINACAO, "X")


def fita_continua(nome, pts, normais, largura, espessura, mat, extra=0.012):
    """Alça feita de várias fitas; cada trecho passa um pouco do ponto para fechar as dobras."""
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]), Vector(pts[i + 1])
        d = (b - a).normalized() * extra
        fita(f"{nome}_{i + 1}", tuple(a - d), tuple(b + d), largura, espessura, normais[i], mat)


def marca():
    """Nomes dos objetos já existentes (para saber o que foi criado depois)."""
    return set(bpy.data.objects.keys())


def novos_desde(antes):
    return [bpy.data.objects[n] for n in bpy.data.objects.keys() if n not in antes]


# ==========================================================================
# Medidas derivadas do design
# ==========================================================================
CABECA_ALT = z["topo_da_cabeca"] - z["queixo"]              # 0.264 m (≈ H/5.5 com cabelo)
CABECA_C = (0, 0, (z["topo_da_cabeca"] + z["queixo"]) / 2)
CAB_R = (0.95 * CABECA_ALT / 2, 0.90 * CABECA_ALT / 2, CABECA_ALT / 2)   # ~ (1, .95, 1.05)

OMBRO_Z = z["ombros"]
CINTURA_Z = z["cintura_cinto"]
BARRA_Z = z["barra_da_capa"]
CORPO_RX_OMBRO = LARG["ombros_da_capa"] / 2 - 0.02          # cone; os "ombros" arredondam até 0.19
CORPO_RX_CINTURA = 0.15
CORPO_FY = 0.72                                              # tronco achatado na profundidade
SAIA_R_TOPO = CORPO_RX_CINTURA
SAIA_R_BARRA = LARG["barra_da_capa_diametro"] / 2            # 0.26
SAIA_FY = 0.85
SAIA_VENTO = (0.03, 0.02)                                    # barra deslocada p/ +X (e um pouco p/ trás)


def corpo_rx(zz):
    t = (zz - CINTURA_Z) / (OMBRO_Z - CINTURA_Z)
    return CORPO_RX_CINTURA + (CORPO_RX_OMBRO - CORPO_RX_CINTURA) * max(0, min(1, t))


def frente_corpo(x, zz, folga=0.0):
    """Y da superfície frontal do corpo da capa (pose neutra) no ponto (x, z)."""
    rx = corpo_rx(zz)
    ry = rx * CORPO_FY
    return -ry * math.sqrt(max(0.0, 1 - (x / rx) ** 2)) - folga


def saia_superficie(azimute_graus, zz):
    """Ponto na superfície da saia e normal horizontal para fora (azimute a partir de +X, anti-horário)."""
    t = (CINTURA_Z - zz) / (CINTURA_Z - BARRA_Z)
    r = SAIA_R_TOPO + (SAIA_R_BARRA - SAIA_R_TOPO) * t
    cx, cy = SAIA_VENTO[0] * t, SAIA_VENTO[1] * t
    a = R(azimute_graus)
    p = Vector((cx + r * math.cos(a), cy + SAIA_FY * r * math.sin(a), zz))
    n = Vector((math.cos(a), math.sin(a) / SAIA_FY, 0)).normalized()
    return p, n


SAIA_INCL = math.atan((SAIA_R_BARRA - SAIA_R_TOPO) / (CINTURA_Z - BARRA_Z))   # ~14°

# Braços em A-pose (25°): ponto ao longo do braço esquerdo (+X), t em metros a partir do ombro
BRACO_ANG = 25
OMBRO_PT = Vector((0.155, 0.0, OMBRO_Z - 0.026))
BRACO_DIR = Vector((math.sin(R(BRACO_ANG)), 0, -math.cos(R(BRACO_ANG))))


def braco(t):
    return tuple(OMBRO_PT + BRACO_DIR * t)


T_MANGA = 0.36      # fim da manga / punho dobrado (meio do antebraço)
T_PULSO = 0.46
T_MAO = 0.515

antes_superior = marca()   # tudo criado daqui até a "inclinação" gira com o tronco

# ==========================================================================
# CABEÇA
# ==========================================================================
esfera("cabeca", CABECA_C, CAB_R, m["pele"], segmentos=28, aneis=18)
cilindro("pescoco", (0, 0, OMBRO_Z + 0.05), 0.045, 0.12, m["pele"], vertices=16)

# Olhos (ovais verticais, um pouco afastados) na altura 0.89H
def sobre_cabeca(x, zz, folga=0.0):
    rx, ry, rz = CAB_R
    k = 1 - (x / rx) ** 2 - ((zz - CABECA_C[2]) / rz) ** 2
    return -ry * math.sqrt(max(0.0, k)) - folga

OLHO_X, OLHO_Z = 0.046, z["olhos"]
par(esfera, "olhos", (OLHO_X, sobre_cabeca(OLHO_X, OLHO_Z) + 0.004, OLHO_Z),
    (0.017, 0.008, 0.025), m["cabelo"], segmentos=12, aneis=8)
SOB_Z = OLHO_Z + 0.045
par(caixa, "sobrancelhas", (0.048, sobre_cabeca(0.048, SOB_Z) + 0.001, SOB_Z),
    (0.042, 0.008, 0.011), m["cabelo"], chanfro=0.003, rot=(0, R(-12), R(-8)))

# ==========================================================================
# CABELO — elemento marcante: nuvem de cachos soprada para +X
# ==========================================================================
cx, cy, cz = CABECA_C
esfera("cabelo_calota", (0.012, 0.035, cz + 0.042), (0.137, 0.127, 0.128), m["cabelo"])
esfera("cabelo_nuca", (0.01, 0.065, cz - 0.06), (0.105, 0.07, 0.085), m["cabelo"], segmentos=20, aneis=12)
# Cachos: sobem à medida que se afastam; o mais externo sai ~0.22 m além da cabeça.
ALEM = LARG["cabelo_alem_da_cabeca_para_mais_x"]
cachos = [  # (x, y, dz acima do centro da cabeça, raio)
    # nuvem principal, subindo à medida que se afasta
    (0.120, 0.040, 0.040, 0.090),
    (0.195, 0.055, 0.072, 0.085),
    (CAB_R[0] + ALEM - 0.075, 0.065, 0.095, 0.075),   # o mais externo: sai ALEM além da cabeça
    # cachos menores nas bordas da nuvem (contorno ondulado = cacheado)
    (0.235, 0.065, 0.010, 0.060),
    (0.300, 0.075, 0.035, 0.050),
    (0.165, 0.065, 0.110, 0.062),
    (0.245, 0.075, 0.125, 0.050),
    (0.140, 0.080, -0.035, 0.065),                     # cacho baixo, perto da orelha
    (0.200, 0.085, -0.040, 0.045),
    # volume de cima e de trás
    (0.060, 0.080, 0.105, 0.072),
    (-0.030, 0.100, 0.030, 0.085),
    (0.020, 0.120, -0.040, 0.065),
    # lado -X: só cachos pequenos colados (nunca simétrico)
    (-0.105, 0.055, 0.020, 0.058),
    (-0.085, 0.045, 0.085, 0.052),
    (-0.020, 0.040, 0.125, 0.050),
]
for i, (x, y, dz, r) in enumerate(cachos, 1):
    esfera(f"cabelo_cacho_{i}", (x, y, cz + dz), (r, r * 0.95, r * 0.92), m["cabelo"],
           segmentos=14, aneis=10)
# Franja em cone deitado varrida para +X (fina em -X, grossa em +X)
segmento("cabelo_franja", (-0.075, -0.080, cz + 0.105), (0.105, -0.060, cz + 0.078),
         0.012, 0.045, m["cabelo"], vertices=14)

# ==========================================================================
# TRONCO — capa (corpo, ombros, gola, capuz, botões) e camiseta
# ==========================================================================
corpo = cone("capa_corpo", (0, 0, (CINTURA_Z + OMBRO_Z) / 2), CORPO_RX_CINTURA, CORPO_RX_OMBRO,
             OMBRO_Z - CINTURA_Z, m["capa_ambar"], vertices=28)
corpo.scale = (1, CORPO_FY, 1)
# Ombros caídos e largos (capa grande demais)
esfera("capa_corpo_ombros", (0, 0.005, OMBRO_Z - 0.011), (LARG["ombros_da_capa"] / 2, 0.118, 0.055),
       m["capa_ambar"], segmentos=28, aneis=14)

# Gola da camiseta: trapézio branco no V da capa (cone truncado achatado)
gola = cone("camiseta_gola", (0, frente_corpo(0, 1.165) + 0.010, 1.165), 0.030, 0.070, 0.13,
            m["branco_renda"], vertices=16)
gola.scale = (1, 0.25, 1)

# Gola da capa: duas caixas finas em V aberto, levantadas
par(fita, "capa_gola", (0.026, frente_corpo(0.026, 1.11, 0.010), 1.11), (0.088, -0.050, 1.300),
    0.048, 0.014, (0.45, -1, 0.2), m["capa_ambar"], chanfro=0.004)

# Capuz caído nas costas
esfera("capa_capuz", (0, 0.118, OMBRO_Z - 0.045), (0.125, 0.058, 0.085), m["capa_ambar"],
       segmentos=20, aneis=12)

# Botões (abaixo da chave, abaixo da alça)
for i, zz in enumerate((1.035, 0.997, 0.960), 1):
    esfera(f"capa_botoes_{i}", (0, frente_corpo(0, zz, 0.002), zz), (0.012, 0.008, 0.012),
           m["ferro"], segmentos=12, aneis=8)

# ==========================================================================
# BRAÇOS — mangas largas, punhos dobrados, antebraços e mãos
# ==========================================================================
par(segmento, "capa_mangas", braco(0.0), braco(T_MANGA), 0.058, 0.066, m["capa_ambar"], vertices=20)
par(esfera, "capa_mangas_ombro", braco(0.0), 0.058, m["capa_ambar"], segmentos=16, aneis=10)
par(toro, "capa_punhos", braco(T_MANGA), 0.064, 0.024, m["capa_ambar"], rot=(0, R(-BRACO_ANG), 0))
par(capsula, "antebracos", braco(T_MANGA - 0.03), braco(T_PULSO), 0.030, m["pele"])
par(esfera, "maos", braco(T_MAO), (0.040, 0.032, 0.052), m["pele"], segmentos=16, aneis=10,
    rot=(0, R(-BRACO_ANG), 0))

# Lenço de renda no pulso DIREITO (-X) com 2 pontas sopradas para +X (e para trás)
pl = Vector(braco(0.42)); pl.x = -pl.x
toro("lenco_renda", tuple(pl), 0.036, 0.010, m["branco_renda"], rot=(0, R(BRACO_ANG), 0))
for i, (dx, dy, dz) in enumerate(((0.085, 0.095, 0.000), (0.065, 0.105, -0.050)), 1):
    a = pl + Vector((0.010, 0.025, 0.004 * (1 if i == 1 else -1)))
    b = a + Vector((dx, dy, dz))
    fita(f"lenco_renda_ponta_{i}", tuple(a), tuple(b), 0.040, 0.009, (0, 0, 1), m["branco_renda"])

# ==========================================================================
# OBJETO-CHAVE — chave do farol no peito + cordão vermelho
# ==========================================================================
CH_Z = z["chave_no_peito"]                       # 1.12
CH_Y = frente_corpo(0, CH_Z) - 0.036     # à frente da gola, da alça e dos botões
ANEL_C = (0, CH_Y, CH_Z + 0.045)
toro("chave_anel", ANEL_C, 0.025, 0.0075, m["ferro"], rot=(R(90), 0, 0))
cilindro("chave_haste", (0, CH_Y, CH_Z - 0.0175), 0.0085, 0.08, m["ferro"], vertices=12)
caixa("chave_dente_1", (0.014, CH_Y, CH_Z - 0.050), (0.022, 0.010, 0.012), m["ferro"])
caixa("chave_dente_2", (0.012, CH_Y, CH_Z - 0.030), (0.018, 0.010, 0.010), m["ferro"])

PESC_Z = OMBRO_Z + 0.052
toro("chave_cordao", (0, 0.002, PESC_Z), 0.052, 0.007, m["vermelho_farol"])
anel_topo = (0, CH_Y, ANEL_C[2] + 0.025)
for lado in (1, -1):
    s = "_E" if lado > 0 else "_D"
    p0 = (lado * 0.042, -0.030, PESC_Z - 0.002)
    p1 = (lado * 0.030, -0.106, PESC_Z - 0.028)
    segmento("chave_cordao_a" + s, p0, p1, 0.007, 0.007, m["vermelho_farol"], vertices=10)
    segmento("chave_cordao_b" + s, p1, anel_topo, 0.007, 0.007, m["vermelho_farol"], vertices=10)
    esfera("chave_cordao_no" + s, p1, 0.007, m["vermelho_farol"], segmentos=10, aneis=6)

# ==========================================================================
# ALÇA DA BOLSA (parte de cima, gira com o tronco) + PENA
# ==========================================================================
ALCA_L, ALCA_E = 0.045, 0.007
alca_pts = [
    (0.115, 0.070, 1.236),                                  # costas, sobre o ombro esquerdo
    (0.115, -0.015, 1.262),                                 # topo do ombro
    (0.100, frente_corpo(0.100, 1.20, 0.016), 1.200),       # frente do ombro (pena presa aqui)
    (0.000, frente_corpo(0.000, 1.10, 0.020), 1.100),       # centro do peito, atrás da chave
]
alca_normais = [(0, 0.3, 1), (0, -1, 1.2), (0.2, -1, 0.2)]
fita_continua("bolsa_alca", alca_pts, alca_normais, ALCA_L, ALCA_E, m["azul_mar"])

# Pena de gaivota presa na alça perto do ombro esquerdo, ponta acima do ombro
pena = segmento("bolsa_pena", (0.112, -0.112, 1.195), (0.255, -0.100, 1.355), 0.019, 0.003,
                m["branco_renda"], vertices=10)
pena.scale = (1, 0.3, 1)
segmento("bolsa_pena_haste", (0.100, -0.114, 1.180), (0.125, -0.112, 1.215), 0.003, 0.003,
         m["branco_renda"], vertices=6)

superior = novos_desde(antes_superior)
girar(superior, PIVO, INCLINACAO, "X")

# ==========================================================================
# CINTURA E SAIA DA CAPA (não giram: a inclinação parte da cintura)
# ==========================================================================
saia = cone("capa_saia", (0, 0, (CINTURA_Z + BARRA_Z) / 2), SAIA_R_BARRA, SAIA_R_TOPO,
            CINTURA_Z - BARRA_Z, m["capa_ambar"], vertices=32)
for v in saia.data.vertices:          # achata em Y e empurra a barra com o vento (+X)
    v.co.y *= SAIA_FY
    if v.co.z < 0:
        v.co.x += SAIA_VENTO[0]
        v.co.y += SAIA_VENTO[1]

cinto = toro("cinto", (0, 0, CINTURA_Z), SAIA_R_TOPO + 0.004, 0.022, m["azul_mar"])
cinto.scale = (1, SAIA_FY, 1)
FIVELA_Y = -(SAIA_R_TOPO + 0.004) * SAIA_FY - 0.020
caixa("cinto_fivela", (0, FIVELA_Y, CINTURA_Z), (0.052, 0.012, 0.042), m["ferro"], chanfro=0.004)

# ==========================================================================
# PERNAS — calça corsário, canelas, tênis
# ==========================================================================
PERNA_X = 0.078
BARRA_CALCA_Z = z["barra_da_calca"]
TENIS_TOPO = z["topo_do_tenis"]
par(segmento, "calca", (PERNA_X - 0.005, 0, CINTURA_Z - 0.10), (PERNA_X, 0, BARRA_CALCA_Z),
    0.058, 0.045, m["azul_mar"], vertices=16)
par(toro, "calca_barra", (PERNA_X, 0, BARRA_CALCA_Z + 0.004), 0.046, 0.013, m["azul_mar"])
par(cilindro, "canelas", (PERNA_X, 0, (TENIS_TOPO + BARRA_CALCA_Z) / 2), 0.035,
    BARRA_CALCA_Z - TENIS_TOPO + 0.02, m["pele"], vertices=14)
SOLA_ALT = 0.024
TENIS_BASE = SOLA_ALT / 2          # a parte de baixo arredondada do tênis fica enterrada na sola
par(caixa, "tenis", (PERNA_X + 0.004, -0.035, (TENIS_BASE + TENIS_TOPO) / 2),
    (0.100, 0.240, TENIS_TOPO - TENIS_BASE), m["vermelho_farol"], chanfro=0.03)
par(caixa, "tenis_sola", (PERNA_X + 0.004, -0.035, SOLA_ALT / 2), (0.104, 0.246, SOLA_ALT),
    m["branco_renda"], chanfro=0.010)

# ==========================================================================
# LAMPIÃO — quadril ESQUERDO (+X), um pouco à frente, por fora da saia
# ==========================================================================
LAMP_AZ = -38
LAMP_BASE_Z = CINTURA_Z - 0.185
p, n = saia_superficie(LAMP_AZ, LAMP_BASE_Z)
L = p + n * 0.058                  # eixo do lampião (vertical), afastado da saia
cilindro("lampiao_base", (L.x, L.y, LAMP_BASE_Z + 0.0125), 0.050, 0.025, m["latao"])
esfera("lampiao_globo", (L.x, L.y, LAMP_BASE_Z + 0.072), (0.040, 0.040, 0.050), m["branco_renda"],
       segmentos=20, aneis=12)
cone("lampiao_tampa", (L.x, L.y, LAMP_BASE_Z + 0.135), 0.050, 0.016, 0.035, m["latao"])
ALCA_C = Vector((L.x, L.y, LAMP_BASE_Z + 0.172))
toro("lampiao_alca", tuple(ALCA_C), 0.024, 0.0045, m["ferro"], rot=(R(90), 0, R(LAMP_AZ)))
# gancho de ferro ligando a alça ao cinto
pc, nc = saia_superficie(LAMP_AZ, CINTURA_Z)
gancho_a = ALCA_C + Vector((0, 0, 0.024))
gancho_b = pc + nc * 0.020 + Vector((0, 0, 0.012))
segmento("lampiao_alca_gancho", tuple(gancho_a), tuple(gancho_b), 0.0045, 0.0045, m["ferro"], vertices=8)

# ==========================================================================
# BOLSA — quadril DIREITO (-X), por cima da capa, + bilhetes + fim da alça
# ==========================================================================
BOLSA_AZ = 230
BOLSA_DIM = (0.22, 0.08, 0.18)
BOLSA_Z = CINTURA_Z - 0.150
p, n = saia_superficie(BOLSA_AZ, BOLSA_Z)
BC = p + n * (BOLSA_DIM[1] / 2 + 0.016)
rot_bolsa = (SAIA_INCL, 0, math.atan2(n.y, n.x) - math.pi / 2)
RB = Euler(rot_bolsa).to_matrix()


def na_bolsa(lx, ly, lz):
    """Local da bolsa (x = largura, y = para fora, z = para cima) -> mundo."""
    return tuple(BC + RB @ Vector((lx, ly, lz)))


caixa("bolsa", tuple(BC), BOLSA_DIM, m["azul_mar"], chanfro=0.018, rot=rot_bolsa)
caixa("bolsa_aba", na_bolsa(0, BOLSA_DIM[1] / 2 + 0.004, BOLSA_DIM[2] / 2 - 0.045),
      (BOLSA_DIM[0] + 0.006, 0.010, 0.095), m["azul_mar"], chanfro=0.004, rot=rot_bolsa)
caixa("bolsa_aba_topo", na_bolsa(0, 0.004, BOLSA_DIM[2] / 2 + 0.002),
      (BOLSA_DIM[0] + 0.006, BOLSA_DIM[1] + 0.006, 0.010), m["azul_mar"], chanfro=0.004, rot=rot_bolsa)
# 3 rolinhos saindo de dentro da bolsa, por baixo da aba, abertos em leque
for i, ang in enumerate((-30, 0, 30), 1):
    base = Vector(na_bolsa(-0.040 + 0.040 * (i - 1), 0.022, 0.050))
    d = RB @ Vector((math.sin(R(ang)), 0.40, math.cos(R(ang)))).normalized()
    a = base
    b = base + d * 0.100
    segmento(f"bolsa_bilhetes_{i}", tuple(a), tuple(b), 0.012, 0.012, m["branco_renda"], vertices=10)

# Fim da alça: do quadril até o topo da bolsa (liga peça girada com não girada)
p_cinto, n_cinto = saia_superficie(BOLSA_AZ, CINTURA_Z)
alca_baixo = [
    inclinado(alca_pts[-1]),
    tuple(p_cinto + n_cinto * 0.034 + Vector((0, 0, 0.006))),   # passa por fora do cinto
    na_bolsa(0.0, -0.004, BOLSA_DIM[2] / 2 + 0.004),            # entra no topo da bolsa
]
fita_continua("bolsa_alca_baixo", alca_baixo, [(-0.3, -1, 0), tuple(n_cinto)], ALCA_L, ALCA_E,
              m["azul_mar"])

# ==========================================================================
gerar_saidas(AQUI, design["nome"])
