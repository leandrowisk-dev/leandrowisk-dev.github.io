extends Node
## Sorteia os seis tipos com várias sementes e diz quanto custou e quantas tentativas.
##   godot --headless --path projeto res://testes/medir_mundo.tscn -- --sementes=5


func _ready() -> void:
	var n := 3
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--sementes="):
			n = int(arg.trim_prefix("--sementes="))
	for tipo: String in Dados.tabela("mundo")["tipos_de_lugar"]:
		for s in n:
			var de := Time.get_ticks_usec()
			var p := Gerador.lugar(tipo, Vector2.ZERO, 100 * s + 7)
			print("%-16s semente %d: %d casas, %d tentativas, %d defensores, %d ms" % [tipo, 100 * s + 7, p.casas.size(), p.tentativas, p.defensores(), (Time.get_ticks_usec() - de) / 1000])
			if s == 0:
				_despejar(p)
	get_tree().quit()


## Planta em texto, para desenhar fora da Godot (--planta=<pasta>).
func _despejar(p: Planta) -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--planta="):
			var tudo := {"tipo": p.tipo, "tamanho": [p.tamanho.x, p.tamanho.y], "pecas": p.pecas.map(func(q: Dictionary) -> Array:
				return [q["oque"], q["c"].x, q["c"].y, q["meia"].x, q["meia"].y, q["giro"], q.get("q", -1)])}
			tudo["ruas"] = p.ruas.map(func(r: Dictionary) -> Array: return [r["larg"], Array(r["pontos"]).map(func(c: Vector2) -> Array: return [c.x, c.y])])
			tudo["grupos"] = []
			for q in p.quarteiroes:
				for g: Dictionary in q["grupos"]:
					tudo["grupos"].append((g["membros"] as Array).map(func(m: Dictionary) -> Array: return [m["c"].x, m["c"].y]))
			FileAccess.open(arg.trim_prefix("--planta=").path_join(p.tipo + ".json"), FileAccess.WRITE).store_string(JSON.stringify(tudo))
