extends CasoDeJornada
## Sem luta: em cada 100 baús das Ondas, quantos trazem peça melhor do que a que ele veste, com a nota do piloto.
## godot --headless --path projeto --fixed-fps 60 res://testes/medir_baus.tscn -- [--vezes=100] [--arvores=manda,estoura,queima,aguenta]

const PILOTO := preload("res://testes/piloto_campo.gd")
## [degrau da partida, nível dele, Poder das seis peças, peças com poder]: o começo, e os estados por onde a carreira de uma hora passou.
const ESTADOS := [[1, 11, 30, 3], [4, 13, 35, 3], [4, 14, 36, 6], [7, 16, 40, 6], [10, 17, 43, 6]]
## A mesma de `medir_tormento.gd`.
const NOTA_SE := 1.0


func _ready() -> void:
	var op := {"vezes": "100", "arvores": ",".join(ArvoreDePiloto.todas().keys())}
	for arg in OS.get_cmdline_user_args():
		var par := arg.trim_prefix("--").split("=")
		if par.size() == 2:
			op[par[0]] = par[1]
	Ator.so_regras = true
	for a: String in (op["arvores"] as String).split(","):
		for e: Array in ESTADOS:
			await _abrir({"semente": 0})
			await vale_todo(e[1], ArvoreDePiloto.todas()[a], e[2], e[3])
			print("BAUS ", a, " ", e, " ", JSON.stringify(_contar(a, e[0], int(op["vezes"]))))
			await _fechar()
	get_tree().quit()


func _contar(a: String, degrau: int, vezes: int) -> Dictionary:
	var piloto := PILOTO.new()
	piloto.build = a
	add_child(piloto)
	piloto.preparar(j, "misturar", 0, 0.65, 1.0)
	piloto.set_physics_process(false)
	piloto._arvore = ArvoreDePiloto.todas()[a]
	var h := j.heroi
	var baus: Dictionary = Dados.tabela("ondas")["baus"]
	var conta := {"pecas": 0, "lendario": 0, "campo": 0}
	for i in vezes:
		h.bolsa.clear()
		j.despojos.bau_das_ondas("pecas", baus["pecas"], 3, degrau)
		piloto._cuidar_do_encaixe()
		conta["pecas"] += int(h.bolsa.any(func(p: Dictionary) -> bool: return piloto._vale_vestir(p) > NOTA_SE))
		j.despojos.bau_das_ondas("lendario", baus["lendario"], 3, degrau)
		conta["lendario"] += int((j.despojos.pendente["itens"] as Array).any(func(p: Dictionary) -> bool: return piloto._vale_vestir(p) > NOTA_SE))
		j.despojos.pendente = {}
		conta["campo"] += int(piloto._vale_vestir(j.despojos.sortear("comum", "", Dificuldade.do_degrau(degrau))) > NOTA_SE)
	piloto.queue_free()
	return conta
