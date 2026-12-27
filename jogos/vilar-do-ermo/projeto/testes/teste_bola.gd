extends "res://testes/caso_de_partida.gd"
## O tiro do Cajado: linha reta, até 7 m, para na parede, rebenta em até cinco. Números do livro, em armas.json.

var f: Frade


func _abre(com := {}) -> void:
	await abrir(com)
	f = p.frade as Frade
	p.meu.critico._borda = INF


func _saco(em: Vector3) -> Campones:
	var c := p.criar_campones("restolha", f.position + em, true)
	c.vida = 5000
	c.vida_maxima = 5000
	return c


func _perdeu(c: Campones) -> int:
	return 5000 - c.vida


func teste_fere_inteiro_um_e_quatro_quintos_em_volta_ate_cinco() -> void:
	await _abre()
	var meio := _saco(Vector3(0, 0, -4))
	var volta: Array[Campones] = []
	for i in 6:
		volta.append(_saco(Vector3(0, 0, -5.0) + Vector3(0.35 * (i - 2.5), 0, -0.02 * i)))
	var longe := _saco(Vector3(0, 0, -6.5))
	f.mana = 0.0
	f.pedir("atacar")
	await ate(func() -> bool: return meio.vida < 5000, 2.0)
	var um := roundi(f.dano * 1.25)
	igual(_perdeu(meio), um, "o atingido")
	var pegos := volta.filter(func(c: Campones) -> bool: return c.vida < 5000)
	igual(pegos.size(), 4, "mais quatro")
	confere(pegos.all(func(c: Campones) -> bool: return absi(_perdeu(c) - roundi(um * 0.8)) <= 1), "quatro quintos: %d de %d" % [_perdeu(pegos[0]), um])
	igual(longe.vida, 5000, "a mais de 1,6 m do estouro")
	confere(f.mana >= 9.0 and f.mana < 11.0, "9 de mana, uma vez só: %.1f" % f.mana)
	igual([meio.estado, (pegos[0] as Campones).estado == Campones.Estado.TROPECA], [Campones.Estado.TROPECA, false], "só o atingido é interrompido")
	await fechar()


## A regra do golpe que limpa: sem nível nem peça, o estouro derruba a gente mais fraca que está em volta do atingido.
func teste_o_estouro_derruba_a_vizinha_que_nao_foi_atingida() -> void:
	await _abre()
	p.meu.critico._borda = INF
	var meio := _saco(Vector3(0, 0, -4))
	var fracas: Array[Campones] = []
	for x: float in [-0.9, 0.9]:
		fracas.append(p.criar_campones("vizinha", f.position + Vector3(x, 0, -4.4), true))
	f.pedir("atacar")
	await ate(func() -> bool: return meio.vida < 5000, 2.0)
	igual(fracas.map(func(c: Campones) -> bool: return c.vivo()), [false, false], "um golpe, duas a menos")
	await fechar()


func teste_chega_a_sete_metros_e_nao_passa() -> void:
	await _abre()
	var c := _saco(Vector3(0, 0, -6.8))
	f.pedir("atacar")
	confere(await ate(func() -> bool: return c.vida < 5000, 2.0), "a 6,8 m devia chegar")
	await jogar(1.0)
	c.position = f.position + Vector3(0, 0, -9.8)
	var antes := c.vida
	f.mana = 0.0
	f.olhar_para(c.position)
	f.pedir("atacar")
	await jogar(1.0)
	igual(c.vida, antes, "a 9,8 m não chega")
	confere(f.mana < 4.0, "tiro no vazio não gera mana")
	await fechar()


func teste_no_chao_fere_so_quem_esta_em_volta() -> void:
	await _abre()
	var c := _saco(Vector3(1.2, 0, -6.6))
	f.olhar_para(f.position + Vector3(0, 0, -7))
	p.atirar_bola(f, f.golpe_de_agora, 1.25, false)
	await jogar(0.8)
	confere(absi(_perdeu(c) - roundi(f.dano * 1.25 * 0.8)) <= 1, "quatro quintos: %d" % _perdeu(c))
	confere(c.estado != Campones.Estado.TROPECA, "o chão não interrompe")
	await fechar()


func teste_quem_ja_passou_a_ponta_do_cajado_tambem_leva() -> void:
	await _abre()
	f._cabo_s = 9.0
	var c := _saco(Vector3(0, 0, -0.9))
	f.pedir("atacar")
	await jogar(0.4)
	confere(c.vida < 5000, "a bola nasceu para lá dele")
	await fechar()


func teste_para_na_parede_e_nao_rebenta_do_outro_lado() -> void:
	await _abre()
	p.terreno = Muro.new(f.position.z - 3.0)
	f.terreno = p.terreno
	var c := _saco(Vector3(0, 0, -3.6))
	igual(f._mirar_golpe(7.0, true), null, "não mira através da parede")
	f.olhar_para(c.position)
	f.pedir("atacar")
	await jogar(1.0)
	igual(c.vida, 5000, "o tiro passou a parede")
	var deste := _saco(Vector3(0, 0, -2.4))
	f.pedir("atacar")
	await jogar(1.0)
	confere(deste.vida < 5000, "deste lado acerta")
	igual(c.vida, 5000, "o estouro passou a parede")
	await fechar()


func teste_so_mira_em_quem_esta_na_tela() -> void:
	await _abre()
	_saco(Vector3(0, 0, 5.5))
	igual(f._mirar_golpe(7.0, true), null, "5,5 m para baixo está fora do quadro")
	var a_vista := _saco(Vector3(0, 0, -6.0))
	igual(f._mirar_golpe(7.0, true), a_vista, "o que se vê, mesmo mais longe")
	await fechar()


## Uma parede de lado a lado, a tantos metros.
class Muro extends Terreno:
	var _z := 0.0

	func _init(z: float) -> void:
		_z = z

	func limitar(de: Vector3, ate: Vector3, _raio: float) -> Vector3:
		return ate if (de.z > _z) == (ate.z > _z) else Vector3(ate.x, ate.y, _z + (0.01 if de.z > _z else -0.01))

	func em_reta(de: Vector3, ate: Vector3) -> bool:
		return (de.z > _z) == (ate.z > _z)
