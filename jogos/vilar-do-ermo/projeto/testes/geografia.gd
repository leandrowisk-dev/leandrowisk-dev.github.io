extends Node
## A planta do vale em JSON, para pintar o mapa: godot --headless --path projeto res://testes/geografia.tscn -- --para=/caminho/vale.json
## Rode, e depois `python3 interface/fonte/mapa.py /caminho/vale.json`, sempre que `mundo.json` mudar de lugar alguma coisa.


func _ready() -> void:
	var r := Regiao.criar()
	var pontos := func(p: PackedVector2Array) -> Array: return Array(p).map(func(c: Vector2) -> Array: return [c.x, c.y])
	var tudo := {"tamanho": [r.tamanho.x, r.tamanho.y], "inicio": [r.inicio.x, r.inicio.y], "rio": pontos.call(r.rio), "rio_largura": r.rio_largura,
		"estradas": r.estradas.map(func(e: Dictionary) -> Dictionary: return {"larg": e["larg"], "pontos": pontos.call(e["pontos"])}),
		"travessias": (r.dados["travessias"] as Array).map(func(t: Dictionary) -> Array: return [t["x"], r.rio_em(float(t["x"])), t["largura"]]),
		"locais": r.locais.lista.map(func(l: Dictionary) -> Array: return [l["id"], l["tipo"], l["nome"], l["c"].x, l["c"].y]),
		"lugares": r.lugares.map(func(l: Planta) -> Dictionary: return {"id": l.id, "praca": [l.praca["c"].x, l.praca["c"].y, l.praca["r"]],
			"ruas": l.ruas.map(func(q: Dictionary) -> Dictionary: return {"larg": q["larg"], "pontos": pontos.call(q["pontos"])}),
			"casas": l.casas.map(func(c: Dictionary) -> Array: return [c["c"].x, c["c"].y, c["meia"].x, c["meia"].y, c["giro"]])})}
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--para="):
			FileAccess.open(arg.trim_prefix("--para="), FileAccess.WRITE).store_string(JSON.stringify(tudo))
	get_tree().quit()
