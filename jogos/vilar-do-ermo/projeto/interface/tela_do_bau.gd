class_name TelaDoBau
extends TelaDoPatio
## O baú do mosteiro: a bolsa à esquerda, as 40 celas à direita, a peça por baixo.

var _bolsa := MonteDeCelas.new("Peça", int(Dados.tabela("ouro")["bolsa"]))
var _bau := MonteDeCelas.new("Guardada", int(Dados.tabela("ouro")["bau"]))
var _montes := HBoxContainer.new()
var _ordenar := FichaDoHeroi.botao("Ordenar", 27, Vector2(190, 76))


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
	var topo := _coluna.get_child(0)
	topo.add_child(_ordenar)
	topo.move_child(_ordenar, 0)
	_montes.add_theme_constant_override("separation", 26)
	_esquerda.add_child(_montes)
	for m: MonteDeCelas in [_bolsa, _bau]:
		_montes.add_child(m)
		m.tocou.connect(func(i: Dictionary, _q: int) -> void: escolher(i))


## Deitado os dois montes ficam lado a lado e a peça por baixo; em pé, um por cima do outro.
func _medir_montes(em_pe: bool, _largo: float) -> void:
	_corpo.vertical = true
	_direita.vertical = em_pe
	_fila.vertical = not em_pe
	_fazer.custom_minimum_size.y = 88.0 if em_pe else 80.0
	_trancar.custom_minimum_size.y = 88.0 if em_pe else 70.0
	var onde: Control = _esquerda if em_pe else _montes
	for m: MonteDeCelas in [_bolsa, _bau]:
		if m.get_parent() != onde:
			if m.get_parent():
				m.get_parent().remove_child(m)
			onde.add_child(m)
	_montes.visible = not em_pe
	_bolsa.medir(8 if em_pe else 6, 78.0 if em_pe else 70.0)
	_bau.medir(8, 78.0 if em_pe else 70.0)


func _por_montes() -> void:
	var r := Dados.tabela("ouro")
	_bolsa.por("Na bolsa: %d de %d" % [heroi.bolsa.size(), int(r["bolsa"])], heroi.bolsa, escolhida)
	_bau.por("No baú: %d de %d" % [heroi.bau.size(), int(r["bau"])], heroi.bau, escolhida)


func _por_a_peca() -> void:
	if escolhida.is_empty():
		return
	_texto.text = TextoDaPeca.das_linhas(heroi, escolhida, false)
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
