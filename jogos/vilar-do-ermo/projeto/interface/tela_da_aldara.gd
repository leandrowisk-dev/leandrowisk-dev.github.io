class_name TelaDaAldara
extends TelaDoPatio
## A banca: comprar, vender e recomprar.

const COMPRAR := "Comprar"
const VENDER := "Vender"
const RECOMPRAR := "Recomprar"
## Estas pedem a certeza mesmo sozinhas.
const BOAS: Array[String] = ["raro", "lendario"]

var _banca := MonteDeCelas.new("Banca", 6, Itens.ENCAIXES)
var _vendidas := MonteDeCelas.new("Vendida", 6)
var _bolsa := MonteDeCelas.new("Peça", int(Dados.tabela("ouro")["bolsa"]))
var _muitas := VBoxContainer.new()
var _botoes: Dictionary = {}


func _init() -> void:
	super("Aldara", [COMPRAR, VENDER, RECOMPRAR] as Array[String])


func _montar() -> void:
	for m: MonteDeCelas in [_banca, _vendidas, _bolsa]:
		m.preco_por_baixo = m != _bolsa
		_rolo_dos_montes.dentro.add_child(m)
		m.tocou.connect(func(i: Dictionary, _q: int) -> void: escolher(i))
	_montes.add_child(_muitas)
	for par: Array in [["comum", "Vender Comuns"], ["magico", "Vender até Mágicos"]]:
		var b := FichaDoHeroi.botao(par[1], 24, Vector2(100, 62))
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.tocado.connect(func() -> void:
			if not b.disabled:
				_vender_muitas(par[0]))
		_botoes[par[0]] = b
		_muitas.add_child(b)


func _medir_montes(em_pe: bool, r: Vector2) -> void:
	var filas := 2 if em_pe else 3
	var colunas := 3 if em_pe else 2
	var lado := floorf(minf(118.0, (r.y - 44.0) / filas - MonteDeCelas.DO_PRECO - 10.0))
	for m: MonteDeCelas in [_banca, _vendidas]:
		m.medir(colunas, lado, 12.0)
		m._grade.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_bolsa.medir(6 if em_pe else 3, floorf((r.x - 8.0 * (5 if em_pe else 2)) / (6 if em_pe else 3)))


func _por_montes() -> void:
	var b := mosteiro.banca
	_banca.visible = aba == COMPRAR
	_vendidas.visible = aba == RECOMPRAR
	_bolsa.visible = aba == VENDER
	_muitas.visible = aba == VENDER
	_banca.por("Peças novas em %s" % TextosDosEventos.relogio(b.falta_s), b.pecas, escolhida, func(i: Dictionary) -> Array: return [str(Precos.compra(i)), cor_do_preco(Precos.compra(i))])
	for i in _banca.celas.size():
		_banca.celas[i].melhor = not _banca.celas[i].item.is_empty() and FichaDoHeroi.melhora(heroi, _banca.celas[i].item)
	_vendidas.por("Somem ao fechar", b.vendidas.map(func(v: Dictionary) -> Dictionary: return v["item"]), escolhida,
		func(i: Dictionary) -> Array: return [str(Precos.venda(i)), cor_do_preco(Precos.venda(i))])
	_bolsa.por(_quantas(), heroi.bolsa, escolhida, func(i: Dictionary) -> Array: return [str(Precos.venda(i)) if not Itens.trancada(i) else "", Estilo.OURO])
	for r: String in _botoes:
		(_botoes[r] as Button).disabled = heroi.soltas_ate(r).is_empty()


func _quantas() -> String:
	return "Na bolsa: %d de %d" % [heroi.bolsa.size(), int(Dados.tabela("ouro")["bolsa"])]


func _sem_peca() -> String:
	match aba:
		COMPRAR:
			return "Toque numa peça da banca"
		RECOMPRAR:
			return "Toque na que quer de volta" if not mosteiro.banca.vendidas.is_empty() else "Ainda não vendeu nada nesta visita"
	return "Toque na que quer vender" if not heroi.bolsa.is_empty() else "A bolsa está vazia"


func _por_a_peca() -> void:
	if escolhida.is_empty():
		return
	_trancar.visible = aba == VENDER
	_por_a_comparacao()
	if aba == VENDER:
		_custa(Precos.venda(escolhida), 0, true)
		_botao("Vender", "Trancada: destranque para vender" if Itens.trancada(escolhida) else "")
		return
	var preco := Precos.compra(escolhida) if aba == COMPRAR else Precos.venda(escolhida)
	_custa(preco)
	_botao(aba, falta_para_pagar(preco) if heroi.cabe_na_bolsa() else "A bolsa está cheia")


func _fazer_com_a_peca() -> void:
	var item := escolhida
	if aba == VENDER:
		var usa := TextoDaPeca.da_build(heroi, item)
		if item["raridade"] in BOAS or usa != "":
			perguntar(("Vender %s, Poder %d, por %d?\n%s" % [Itens.nome(item), int(item["poder"]), Precos.venda(item), usa]).strip_edges(), "Vender", func() -> void: _feito(mosteiro.banca.vender(heroi, item) > 0))
		else:
			_feito(mosteiro.banca.vender(heroi, item) > 0)
	elif aba == COMPRAR:
		_feito(mosteiro.banca.comprar(heroi, mosteiro.banca.pecas.find_custom(func(p: Dictionary) -> bool: return is_same(p, item))))
	else:
		_feito(mosteiro.banca.recomprar(heroi, mosteiro.banca.vendidas.find_custom(func(v: Dictionary) -> bool: return is_same(v["item"], item))))


func _vender_muitas(ate: String) -> void:
	var quais := heroi.soltas_ate(ate)
	var rende := 0
	for i in quais:
		rende += Precos.venda(i)
	perguntar("Vender %d %s %s por %d?\nAs trancadas ficam." % [quais.size(), "peça" if quais.size() == 1 else "peças", "Comuns" if ate == "comum" else "até Mágicas", rende], "Vender", func() -> void: _feito(mosteiro.banca.vender_ate(heroi, ate) > 0))


func _feito(sim: bool) -> void:
	Som.tocar("moedas" if sim else "recusa", -4.0)
	escolhida = {}
	if sim:
		mexeu.emit()
	atualizar()


func fechar_tela() -> void:
	mosteiro.banca.vendidas.clear()
	super()
