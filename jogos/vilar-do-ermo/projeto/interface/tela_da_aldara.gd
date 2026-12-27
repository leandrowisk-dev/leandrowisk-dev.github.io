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
## A bolsa ao lado da banca, enquanto nada está escolhido.
var _ao_lado := MonteDeCelas.new("Ao lado", int(Dados.tabela("ouro")["bolsa"]))
var _muitas := HBoxContainer.new()
var _botoes: Dictionary = {}


func _init() -> void:
	super("Aldara", [COMPRAR, VENDER, RECOMPRAR] as Array[String])


func _montar() -> void:
	for m: MonteDeCelas in [_banca, _vendidas, _bolsa]:
		_esquerda.add_child(m)
		m.tocou.connect(func(i: Dictionary, _q: int) -> void: escolher(i))
	_direita.add_child(_ao_lado)
	_ao_lado.tocou.connect(func(i: Dictionary, _q: int) -> void:
		mostrar_aba(VENDER)
		escolher(i))
	_muitas.add_theme_constant_override("separation", 10)
	_esquerda.add_child(_muitas)
	for par: Array in [["comum", "Vender Comuns"], ["magico", "Vender até Mágicos"]]:
		var b := FichaDoHeroi.botao(par[1], 24, Vector2(100, 78))
		b.clip_text = true
		b.resized.connect(Estilo.caber.bind(b))
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.tocado.connect(func() -> void:
			if not b.disabled:
				_vender_muitas(par[0]))
		_botoes[par[0]] = b
		_muitas.add_child(b)


func _medir_montes(em_pe: bool, largo: float) -> void:
	_banca.medir(3, 218.0 if em_pe else 196.0)
	_vendidas.medir(3, 218.0 if em_pe else 196.0)
	_bolsa.medir(6 if em_pe else 8, 105.0 if em_pe else (100.0 if largo > 1400.0 else 86.0))
	_ao_lado.medir(8 if em_pe else 6, 78.0 if em_pe else 86.0)


func _por_montes() -> void:
	var b := mosteiro.banca
	_banca.visible = aba == COMPRAR
	_vendidas.visible = aba == RECOMPRAR
	_bolsa.visible = aba == VENDER
	_muitas.visible = aba == VENDER
	_ao_lado.visible = aba == COMPRAR and escolhida.is_empty()
	_banca.por("Peças novas em %s" % TextosDosEventos.relogio(b.falta_s), b.pecas, escolhida, func(i: Dictionary) -> Array: return [str(Precos.compra(i)), cor_do_preco(Precos.compra(i))])
	_vendidas.por("As últimas que vendeu. Somem ao fechar.", b.vendidas.map(func(v: Dictionary) -> Dictionary: return v["item"]), escolhida,
		func(i: Dictionary) -> Array: return [str(Precos.venda(i)), cor_do_preco(Precos.venda(i))])
	_bolsa.por(_quantas(), heroi.bolsa, escolhida, func(i: Dictionary) -> Array: return [str(Precos.venda(i)) if not Itens.trancada(i) else "", Estilo.OURO])
	_ao_lado.por(_quantas(), heroi.bolsa, escolhida)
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
	if aba == VENDER:
		_botao("Vender por %d" % Precos.venda(escolhida), "Trancada: destranque para vender" if Itens.trancada(escolhida) else "")
		return
	var preco := Precos.compra(escolhida) if aba == COMPRAR else Precos.venda(escolhida)
	_botao("%s %d" % [aba, preco], falta_para_pagar(preco) if heroi.cabe_na_bolsa() else "A bolsa está cheia")


func _fazer_com_a_peca() -> void:
	var item := escolhida
	if aba == VENDER:
		if item["raridade"] in BOAS:
			perguntar("Vender %s, Poder %d, por %d?" % [Itens.nome(item), int(item["poder"]), Precos.venda(item)], "Vender", func() -> void: _feito(mosteiro.banca.vender(heroi, item) > 0))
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
