extends Node
## Roda todo método teste_* de res://testes/teste_*.gd. Uma linha por falha; sai com 1 se houver.
## Um só, enquanto se conserta: `-- --so=defesas` (parte do nome do arquivo ou do método).


func _ready() -> void:
	Guardar.apagar()  # um save esquecido por outra vez abria-se nos testes que carregam o jogo inteiro
	var total := 0
	var falhas := 0
	var so := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--so="):
			so = arg.trim_prefix("--so=")
	for arquivo in DirAccess.get_files_at("res://testes"):
		if not (arquivo.begins_with("teste_") and arquivo.ends_with(".gd")):
			continue
		var roteiro: GDScript = load("res://testes/" + arquivo)
		if roteiro == null or not roteiro.can_instantiate():
			print("FALHOU %s: não compila" % arquivo)
			falhas += 1
			continue
		for metodo in roteiro.get_script_method_list():
			var nome: String = metodo["name"]
			if not nome.begins_with("teste_") or so != "" and not (arquivo + nome).contains(so):
				continue
			var caso: CasoDeTeste = roteiro.new()
			add_child(caso)
			await caso.call(nome)
			total += 1
			if caso.conferencias == 0:
				caso.erros.append("não conferiu nada")
			for erro in caso.erros:
				print("FALHOU %s.%s: %s" % [arquivo, nome, erro])
			falhas += 1 if caso.erros.size() else 0
			caso.queue_free()
			await get_tree().process_frame
	Som.calar()  # som tocando na saída vira falso alarme de vazamento
	for i in 5:
		await get_tree().process_frame
	OS.delay_msec(100)
	print("TESTES %d, FALHAS %d" % [total, falhas])
	get_tree().quit(1 if falhas or total == 0 else 0)
