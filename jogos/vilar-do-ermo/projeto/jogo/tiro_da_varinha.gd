class_name TiroDaVarinha
extends BolaDoCajado
## O golpe da Varinha: uma lasca de osso que sai da ponta e corre reta. As três primeiras param em quem acertam; a quarta, mais
## forte, atravessa os que estão em fila e deixa-os Vulneráveis.

var forte := false


static func novo(palco: Palco, quem: Frade, golpe: Dictionary, vezes: float, critico: bool, e_o_forte: bool) -> TiroDaVarinha:
	var t := TiroDaVarinha.new()
	var regra: Dictionary = golpe["tiro"].duplicate()
	if e_o_forte:
		regra.merge(golpe["forte"], true)
	t._preparar(palco, quem, regra, vezes, critico)
	t.forte = e_o_forte
	t._elemento = quem.elemento_do_tiro()
	t.cor = Color(String(regra["cor"])) if t._elemento == "" else Color(String(Dados.tabela("elementos")["elementos"][t._elemento]["borda"]))
	t._desenho = desenho("tiro_forte" if e_o_forte else "tiro", float(ArcoDoGolpe.tinta_de(golpe, t._elemento)["de_que"]))
	t.add_child(t._desenho)
	return t


func _pegar(c: Campones) -> bool:
	de.comando.golpe = _golpe
	if pegos.is_empty():
		de.golpe_pegou(c)
		_palco.mirar_em(c, de)
	pegos.append(c)
	var onde := c.global_position + Vector3(0, ALTURA, 0)
	var saiu := de.comando.critico_em(c, _critico)
	de.ferir_com(c, de.comando.golpe_em(c, _vezes, saiu, _elemento), _elemento, "golpe", saiu)
	if c.vivo() and _regra.has("estado"):
		c.por_estado(_regra["estado"], 0, de)
	if c.vivo() or not forte:
		c.empurrar(rumo * float(_regra["empurra_m"]) * float(c.ficha["empurrao"]))
	Eventos.tiro_pegou.emit(onde, rumo, forte, cor)
	_furou += 1
	return _furou >= int(_regra["atravessa"])


## O fim do alcance ou a parede: não rebenta em ninguém.
func _acabar(onde: Vector3) -> void:
	if pegos.is_empty():
		_palco.golpe_no_vazio(onde)
