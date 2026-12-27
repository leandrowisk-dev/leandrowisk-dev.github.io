class_name TelaDoBau
extends TelaDoPatio
## O baú do mosteiro: a bolsa e o baú lado a lado, a peça à direita. Um toque escolhe, o osso muda-a de lugar.

var _bolsa := MonteDeCelas.new("Peça", int(Dados.tabela("ouro")["bolsa"]))
var _bau := MonteDeCelas.new("Guardada", int(Dados.tabela("ouro")["bau"]))
var _ordenar := FichaDoHeroi.botao("Ordenar", 27, Vector2(190, 70))
var _lado_a_lado := HBoxContainer.new()


func _init() -> void:
	super("Baú", [] as Array[String])


func _montar() -> void:
	_ordenar.name = "Ordenar"
	_ordenar.tocado.connect(func() -> void:
		heroi.ordenar(heroi.bolsa)
		heroi.ordenar(heroi.bau)
		Som.tocar("vestir", -8.0)
		mexeu.emit()
		atualizar())
	add_child(_ordenar)
	_rolo_dos_montes.hide()
	_lado_a_lado.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_lado_a_lado.add_theme_constant_override("separation", 20)
	_montes.add_child(_lado_a_lado)
	for m: MonteDeCelas in [_bolsa, _bau]:
		var r := Rolo.new()
		r.dentro.add_child(m)
		_lado_a_lado.add_child(r)
		m.tocou.connect(func(i: Dictionary, _q: int) -> void: escolher(i))


func _medir_montes(em_pe: bool, r: Vector2) -> void:
	var lado := floorf(((r.x - 20.0) / 2.0 - 18.0) / 4.0)
	_bolsa.medir(4, lado, 6.0)
	_bau.medir(4, lado, 6.0)
	_ordenar.size = _ordenar.custom_minimum_size
	_ordenar.position = Vector2(_moedas.position.x + 230.0, 4) if em_pe else Vector2(22, 5)


func _por_montes() -> void:
	var r := Dados.tabela("ouro")
	_bolsa.por("Bolsa: %d de %d" % [heroi.bolsa.size(), int(r["bolsa"])], heroi.bolsa, escolhida)
	_bau.por("Baú: %d de %d" % [heroi.bau.size(), int(r["bau"])], heroi.bau, escolhida)


func _por_a_peca() -> void:
	if escolhida.is_empty():
		return
	_por_a_comparacao()
	if heroi.onde_esta(escolhida, heroi.bolsa) >= 0:
		_botao("Guardar", "" if heroi.cabe_no_bau() else "O baú está cheio")
	else:
		_botao("Tirar", "" if heroi.cabe_na_bolsa() else "A bolsa está cheia")


func _fazer_com_a_peca() -> void:
	if heroi.mudar_de_monte(escolhida):
		Som.tocar("vestir", -4.0)
		escolhida = {}
		mexeu.emit()
	atualizar()
