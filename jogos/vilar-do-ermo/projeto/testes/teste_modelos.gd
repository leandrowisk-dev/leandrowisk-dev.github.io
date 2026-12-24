extends CasoDeTeste
## Modelo se pede por id, e o que ninguém mais usa sai da memória.

var _pedidos: Dictionary = {}
var _cenas: Dictionary = {}


## Os testes dividem o mesmo `Dados`: o vale que outro teste abriu continuaria pedindo tudo.
func _so_isto() -> void:
	_pedidos = Dados._pedidos
	_cenas = Dados._cenas
	Dados._pedidos = {}
	Dados._cenas = {}
	for id in Dados.modelos_de("venancio-cardo"):
		_cenas.erase(Dados.caminho_de(id))


func _como_estava() -> void:
	Dados._pedidos = _pedidos
	Dados._cenas = _cenas


func teste_todo_id_do_elenco_aponta_para_um_arquivo() -> void:
	for slug: String in Dados.tabela("elenco"):
		for id in Dados.modelos_de(slug):
			confere(ResourceLoader.exists(Dados.caminho_de(id)), "%s não tem arquivo" % id)
	confere(Dados.modelos_de("venancio-cardo").has("venancio-cardo/arma/3"), "peça de kit tem id")


func teste_solta_o_que_saiu_de_cena_e_guarda_o_que_outro_ainda_usa() -> void:
	_so_isto()
	Dados.precisar("vale_de_teste", ["venancio-cardo/peito/1", "venancio-cardo/peito/2"] as Array[String])
	Dados.precisar("mina_de_teste", ["venancio-cardo/peito/2"] as Array[String])
	var um: WeakRef = weakref(Dados.modelo("venancio-cardo/peito/1"))
	var dois: WeakRef = weakref(Dados.modelo("venancio-cardo/peito/2"))
	confere(um.get_ref() != null and dois.get_ref() != null, "os dois na memória")
	Dados.dispensar("vale_de_teste")
	confere(um.get_ref() == null, "o que só o vale usava continua na memória")
	confere(dois.get_ref() != null, "o que a mina ainda usa foi solto")
	Dados.precisar("mina_de_teste", ["venancio-cardo/peito/1"] as Array[String])
	confere(dois.get_ref() == null, "a lista nova não soltou a antiga")
	Dados.dispensar("mina_de_teste")
	_como_estava()


func teste_o_que_foi_pedido_nao_conta_como_atrasado() -> void:
	_so_isto()
	Dados.aqueceu = true
	Dados.precisar("outra_regiao", ["venancio-cardo/peito/1"] as Array[String])
	Dados.modelo("venancio-cardo/peito/1")
	igual(Dados.atrasados, [] as Array[String], "lidos no meio do jogo")
	Dados.dispensar("outra_regiao")
	Dados.modelo("venancio-cardo/peito/1")
	igual(Dados.atrasados.size(), 1, "sem pedir, acusa")
	Dados.aqueceu = false
	Dados.atrasados.clear()
	_como_estava()
