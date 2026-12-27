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
	_cercam_o_heroi()
	_seta_e_pedra()
	_estados()
	_sombra()
	_ritmo()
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


func _cercam_o_heroi() -> void:
	var m := _nova()
	m.por_bando(_gente(14), Vector2(0, -9), false)
	for i in 210:
		m.passo(D)
	var oitavos := {}
	for i in m.maximo:
		if m.em_pe(i):
			oitavos[int((m.lugar[i].angle() + PI) / TAU * 8.0) % 8] = true
	_certo(oitavos.size() >= 7, "um bando que vem de um lado só fecha a roda em 7 s (oitavos com gente: %d)" % oitavos.size())
	# sete lacaios à frente dele não prendem o bando inteiro
	m = _nova()
	var a := PackedVector2Array([Vector2.ZERO])
	for k in 7:
		a.append(Vector2.from_angle(-PI / 2 + (k - 3) * 0.3) * 2.5)
	m.alvos = a
	m.alvo_vivo = PackedByteArray([1, 1, 1, 1, 1, 1, 1, 1])
	m.por_bando(_gente(20), Vector2(0, -9), false)
	var pior := 0
	for i in 240:
		m.passo(D)
		var presos := 0
		for j in m.maximo:
			presos += int(m.em_pe(j) and m.alvo[j] != 0)
		pior = maxi(pior, presos)
	var atras := 0
	for i in m.maximo:
		atras += int(m.em_pe(i) and m.lugar[i].y > 0.5)
	_certo(pior <= 7, "sete lacaios prendem no máximo 5 a 7 de 20 (foram %d)" % pior)
	_certo(atras >= 4, "os outros contornam-nos e chegam às costas do herói (%d)" % atras)


func _seta_e_pedra() -> void:
	var m := _nova()
	m.por_bando(_gente(1, "arqueira", "atira"), Vector2(6, 0), false)
	var levou := [0]
	m.golpeou.connect(func(_q: int, _a: int, _d: int) -> void: levou[0] += 1)
	var voou := 0
	for i in 200:
		m.passo(D)
		voou = maxi(voou, m.tiros.size())
		if voou > 0 and levou[0] == 0 and m.tiros.is_empty():
			break
		if levou[0] > 0:
			break
	_certo(voou > 0 and levou[0] == 1, "a seta voa e só fere quando chega")
	m = _nova()
	m.por_bando(_gente(1, "pastor", "atira"), Vector2(5.5, 0), false)
	levou[0] = 0
	m.golpeou.connect(func(_q: int, _a: int, _d: int) -> void: levou[0] += 1)
	var saiu := false
	for i in 200:
		m.passo(D)
		if not m.tiros.is_empty() and not saiu:
			saiu = true
			m.alvos[0] = Vector2(0, 2.5)
		if saiu and m.tiros.is_empty():
			break
	_certo(saiu and levou[0] == 0, "quem sai da frente da pedra não leva")


func _estados() -> void:
	var m := _nova()
	m.por_bando(_gente(1, "lenhador", "pesado"), Vector2(3, 0), false)
	m.por_estado(0, "gelo", 10.0)
	_certo(m.marcas(0) == 1, "o primeiro gelo deixa lento")
	m.por_estado(0, "gelo", 10.0)
	var parado := m.seg[0]
	for i in 10:
		m.passo(D)
	_certo(m.marcas(0) & 2 == 2 and is_equal_approx(m.seg[0], parado), "o segundo prende-o: nem anda nem mexe")
	m.por_estado(0, "brasa", 30.0)
	_certo(m.marcas(0) == 4, "a brasa derrete o gelo")
	var antes := m.vida[0]
	var avisos := [0]
	m.feriu.connect(func(_i: int, _d: int) -> void: avisos[0] += 1)
	for i in 100:
		m.passo(D)
	_certo(absf(antes - m.vida[0] - 9.0) < 1.6 and avisos[0] == 0, "arde 30%% do golpe em 3 s, calada (tirou %.1f de 9)" % (antes - m.vida[0]))
	m.vida[0] = 0.5
	m.por_estado(0, "sangramento", 30.0)
	for i in 40:
		m.passo(D)
	_certo(m.estado[0] >= Multidao.E.CAI and m.vivos == 0, "a ferida também mata, e ele cai como os outros")


func _sombra() -> void:
	var casa: Array[Dictionary] = [{"oque": "muralha", "c": Vector2(10, -10), "meia": Vector2(2, 2), "giro": 0.0, "alto": 4.0}]
	var s := SombraDasCasas.new(Vector2(20, 20), casa, Vector3(1, 1, 0).normalized())
	_certo(s.tapa(Vector3(6, 0, -10)) and not s.tapa(Vector3(14, 0, -10)), "à sombra do lado contrário ao sol, e só desse")
	_certo(s.tapa(Vector3(5, 1, -10)) and not s.tapa(Vector3(5, 3.0, -10)), "a sombra tem altura: pés na sombra, cabeça ao sol")


## Finge os quadros de um celular: `ms(vivos)` por quadro durante `segundos`, chamando bandos a cada `bando_s`. Devolve quantas vezes o teto mudou.
func _correr(x: RitmoDaHorda, ms: Callable, segundos: float, bando_s := 5.0) -> int:
	var t := 0.0
	var bando := 0.0
	var mudou := 0
	while t < segundos:
		var u := float(ms.call(x.teto()))
		x.quadro(int(u * 1000.0), x.teto())
		t += u / 1000.0
		bando += u / 1000.0
		if bando > bando_s:
			bando = 0.0
			mudou += int(x.entre_bandos())
	return mudou


func _ritmo() -> void:
	var regra: Dictionary = _r["ritmo_automatico"]
	var x := RitmoDaHorda.new(regra)
	_correr(x, func(_v: int) -> float: return 16.7, 60)
	_certo(x.teto() == 40, "a 60 por segundo fica nos 40")
	x = RitmoDaHorda.new(regra)
	_correr(x, func(_v: int) -> float: return 1000.0 / 29.7, 60)
	_certo(x.teto() == 40, "um celular preso aos 30 não cai por um fio")
	x = RitmoDaHorda.new(regra)
	for i in 300:
		x.quadro(50000, 40)
	_certo(x.teto() == 40 and x.quer_mudar(), "a 20 por segundo pede para descer, mas só muda entre bandos")
	_certo(x.entre_bandos() and x.teto() == 24, "no bando seguinte desce um degrau")
	x = RitmoDaHorda.new(regra)
	_correr(x, func(_v: int) -> float: return 55.0, 60)
	_certo(x.teto() == 14, "se nem assim chega, desce até 14 e fica")
	x = RitmoDaHorda.new(regra)
	for i in 400:
		x.quadro(120000 if i % 60 == 0 else 17000, 40)
	x.entre_bandos()
	_certo(x.teto() == 40, "um tranco de vez em quando não conta")
	x = RitmoDaHorda.new(regra)
	_correr(x, func(_v: int) -> float: return 45.0, 20)
	var baixo := x.teto()
	_correr(x, func(_v: int) -> float: return 16.7, 120)
	_certo(baixo < 40 and x.teto() == 40, "passado o aperto, volta a subir até 40")
	# o caso do vaivém: folgado com 24, a afogar com 40
	x = RitmoDaHorda.new(regra)
	var mudou := _correr(x, func(v: int) -> float: return 40.0 if v >= 40 else 17.0, 600)
	_certo(mudou <= 11, "folgado aos 24 e afogado aos 40: em 10 minutos muda %d vezes" % mudou)
	x = RitmoDaHorda.new(regra)
	for i in 300:
		x.quadro(50000, 40)
	x.entre_bandos()
	for i in 200:
		x.quadro(50000, 40)
	_certo(not x.quer_mudar(), "com a gente do teto antigo ainda em pé, não desce outro degrau")
	x = RitmoDaHorda.new(regra, 2)
	for i in 4000:
		x.quadro(16700, 3)
	_certo(not x.quer_mudar(), "com a cena quase vazia, folga não prova nada")
	x = RitmoDaHorda.new(regra)
	for i in 20:
		x.quadro(5000000, 40)
	_certo(not x.quer_mudar(), "trocar de aba não é lentidão")
