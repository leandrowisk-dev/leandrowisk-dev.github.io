extends Node
## Só os testes do mundo, para o ciclo rápido: godot --headless --path projeto --fixed-fps 60 res://testes/rodar_mundo.tscn [-- parte_do_nome]


func _ready() -> void:
	var filtro := "" if OS.get_cmdline_user_args().is_empty() else OS.get_cmdline_user_args()[0]
	for arquivo in DirAccess.get_files_at("res://testes"):
		if not (arquivo.begins_with("teste_mundo") and arquivo.ends_with(".gd")):
			continue
		var roteiro: GDScript = load("res://testes/" + arquivo)
		for metodo in roteiro.get_script_method_list():
			var nome: String = metodo["name"]
			if not nome.begins_with("teste_") or filtro != "" and filtro not in arquivo + nome:
				continue
			var caso: CasoDeTeste = roteiro.new()
			add_child(caso)
			var de := Time.get_ticks_msec()
			await caso.call(nome)
			print("%s %s (%d conferências, %d ms)" % ["ok    " if caso.erros.is_empty() else "FALHOU", nome, caso.conferencias, Time.get_ticks_msec() - de])
			for erro in caso.erros.slice(0, 8):
				print("    ", erro)
			caso.queue_free()
			await get_tree().process_frame
	Som.calar()
	for i in 5:
		await get_tree().process_frame
	get_tree().quit()
