extends Node
## As regras da multidão, sem mundo nem desenho.   godot --headless --path projeto res://horda/teste.tscn

const D := 1.0 / 30.0
var _falhas := 0
var _r: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://horda/horda.json"))


func _ready() -> void:
	_acordar_em_cadeia()
	_vez_de_atacar()
	_area_de_vinte()
	_corpo_que_se_ergue()
	_nao_se_amontoam()
	print("TESTES: %d falhas" % _falhas)
	get_tree().quit(int(_falhas > 0))


func _nova() -> Multidao:
	var m := Multidao.new(_r, null, 5)
	for nome: String in _r["gente"]:
		m.novo_tipo(_r["gente"][nome], Assado.de(_r["gente"][nome]["modelo"]).clipes)
	return m


func _gente(quantos: int, quem := "ceifeira", papel := "fraco") -> Array:
	var t: int = (_r["gente"] as Dictionary).keys().find(quem)
	return range(quantos).map(func(_i: int) -> Array: return [t, papel])


func _certo(sim: bool, o_que: String) -> void:
	print(("ok      " if sim else "FALHOU  ") + o_que)
	_falhas += int(not sim)


func _acordar_em_cadeia() -> void:
	var m := _nova()
	m.por_bando(_gente(6), Vector2(7, 0), true)
	m.por_bando(_gente(6), Vector2(14, 0), true)
	m.por_bando(_gente(6), Vector2(40, 0), true)
	for i in 8:
		m.passo(D)
	_certo(m.bandos[0]["acordado"] and not m.bandos[1]["acordado"], "quem vê acorda primeiro, o vizinho ainda não")
	for i in 60:
		m.passo(D)
	_certo(m.bandos[1]["acordado"] and not m.bandos[2]["acordado"], "o vizinho acorda depois; o bando longe dorme")


func _vez_de_atacar() -> void:
	var m := _nova()
	for k in 4:
		m.por_bando(_gente(8) + _gente(2, "lenhador", "pesado"), Vector2.from_angle(k * TAU / 4) * 6.0, false)
	var teto := 0
	var grandes := 0
	for i in 400:
		m.passo(D)
		teto = maxi(teto, m.atacando())
		var g := 0
		for j in m.maximo:
			g += int(m.tem_vez[j] and m.tipos[m.tipo[j]]["grande"])
		grandes = maxi(grandes, g)
	_certo(teto >= 5 and teto <= 8, "com 40 vivos, no máximo 8 atacam o herói (foram %d)" % teto)
	_certo(grandes <= 2, "no máximo 2 golpes grandes de cada vez (foram %d)" % grandes)


func _area_de_vinte() -> void:
	var m := _nova()
	m.por_bando(_gente(24), Vector2(3, 0), false)
	var n := m.atingir(Vector2(3, 0), 6.0, 99.0, 5.0)
	_certo(n == 24 and m.caidos == 24 and m.vivos == 0, "um golpe derruba 24 de uma vez")
	var antes := m.lugar[0]
	for i in 90:
		m.passo(D)
	_certo(m.lugar[0].distance_to(antes) > 0.4, "quem cai é empurrado")
	_certo(m.corpos() == 24, "ficam os corpos")
	m.arrumar_corpos()
	_certo(m.corpos() == int(_r["queda"]["corpos_maximo"]), "os mais antigos descem quando passam do teto")


func _corpo_que_se_ergue() -> void:
	var m := _nova()
	m.por_bando(_gente(1), Vector2(2, 0), false)
	m.ferir(0, 999.0)
	for i in 70:
		m.passo(D)
	var c := m.corpo_perto(Vector2.ZERO, 5.0)
	_certo(c == 0, "o corpo está lá para erguer")
	m.afundar(c)
	_certo(m.corpo_perto(Vector2.ZERO, 5.0) == Multidao.NADA, "erguido, ninguém o ergue outra vez")


func _nao_se_amontoam() -> void:
	var m := _nova()
	for k in 4:
		m.por_bando(_gente(10), Vector2.from_angle(k * TAU / 4) * 7.0, false)
	for i in 300:
		m.passo(D)
	var colados := 0
	for i in m.maximo:
		for j in i:
			colados += int(m.em_pe(i) and m.em_pe(j) and m.lugar[i].distance_to(m.lugar[j]) < 0.4)
	_certo(colados <= 2, "40 em volta dele sem se atravessarem (pares colados: %d)" % colados)
