extends CasoDeJornada
## Quanto custa a horda às regras (--custo), quantos apanha cada golpe com 24 e 40 de pé (--alvos), e quanto tempo se anda fora
## da estrada até haver luta:
##   godot --headless --path projeto --fixed-fps 60 res://testes/medir_horda.tscn


func _ready() -> void:
	if "--custo" in OS.get_cmdline_user_args():
		await _custo()
	if "--alvos" in OS.get_cmdline_user_args():
		await _alvos_por_golpe()
	else:
		await _ate_ao_inimigo()
	get_tree().quit()


func _custo() -> void:
	for quantos: int in [0, 14, 24, 40, 60]:
		await _abrir()
		_sem_gente()
		_exercito(7)
		var p := Vector3(180, 0, -130)
		j.levar_para(p)
		j.frade.vida_maxima = 999999
		j.frade.vida = 999999
		for i in quantos:
			var c := _boneco(["vizinha", "ajudante", "restolha", "lobo", "cepo", "garca", "corredeira", "miliciano"][i % 8], p + Vector3(4.0 + i % 7, 0, 0).rotated(Vector3.UP, i * 0.7), false)
			c.vida_maxima = 999999
			c.vida = 999999
		for l in j.lacaios:
			l.vida_maxima = 999999
			l.vida = 999999
		await _passos(120)
		var tempos: Array[float] = []
		for i in 600:
			var de := Time.get_ticks_usec()
			await get_tree().physics_frame
			tempos.append((Time.get_ticks_usec() - de) / 1000.0)
		tempos.sort()
		print("CUSTO %d vivos: meio %.2f ms, 95%% %.2f ms, pior %.2f ms" % [quantos, tempos[300], tempos[570], tempos[-1]])
		await _fechar()


## Larga-o num ponto qualquer do campo e anda em frente, desviando do que houver, até ter alguém a lutar a menos de 9 m.
## Bandos de verdade à volta dele, que parado bate no mais perto. Ninguém cai: os vivos são sempre estes.
## `--golpe=<arma>:{"alcance":2.4}` mede só essa arma, com esses campos trocados.
func _alvos_por_golpe() -> void:
	var armas := {"cajado": "baculo", "tenebrario": "castical_de_trevas", "pa": "pa_de_cova"}
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--golpe="):
			var qual := arg.trim_prefix("--golpe=").get_slice(":", 0)
			(Dados.tabela("armas")[qual]["golpe"] as Dictionary).merge(JSON.parse_string(arg.trim_prefix("--golpe=%s:" % qual)), true)
			armas = {qual: armas[qual]}
	var receitas: Dictionary = Dados.tabela("horda")["receitas"]
	for quantos: int in [24, 40]:
		for familia: String in armas.values():
			await _abrir()
			_sem_gente()
			j.heroi.equipado["arma"] = Itens.feita("arma", 10, familia)
			j.aplicar_heroi()
			_exercito(5)
			var p := Vector3(180, 0, -130)
			j.levar_para(p)
			(j.frade as Frade).protegido = true
			var i := 0
			while j.camponeses.size() < quantos:
				var nome: String = ["milicia", "ceifa", "romaria", "matilha"][i % 4]
				for g in Bando.de_receita(receitas[nome], j.sorte, 4):
					if j.camponeses.size() < quantos:
						_boneco(g["tipo"], p + Vector3(9.0, 0, 0).rotated(Vector3.UP, i * 1.9 + j.sorte.randf() * 0.5), false)
				i += 1
			for c in j.camponeses:
				c.vida_maxima = 9999999
				c.vida = 9999999
			for l in j.lacaios:
				l.vida_maxima = 9999999
				l.vida = 9999999
			await _passos(240)
			var golpes := {}
			var ouvir := func(quem: Node3D, alvo: Node3D, _d: int) -> void:
				if quem == j.frade and alvo is Campones:
					(golpes.get_or_add(j.meu.golpe, {}) as Dictionary)[alvo] = true
			Eventos.golpe_acertou.connect(ouvir)
			for k in 60 * 25:
				if j.frade.livre() if j.frade.has_method("livre") else k % 40 == 0:
					j.frade.pedir("atacar")
				await _passos(1)
			Eventos.golpe_acertou.disconnect(ouvir)
			var soma := 0
			for g: Dictionary in golpes.values():
				soma += g.size()
			var a8 := j.camponeses.filter(func(c: Campones) -> bool: return c.distancia(j.frade) <= 8.0).size()
			print("ALVOS %d vivos, %s: %.2f por golpe em %d golpes (%d a menos de 8 m)" % [quantos, familia, float(soma) / maxi(golpes.size(), 1), golpes.size(), a8])
			await _fechar()


func _ate_ao_inimigo() -> void:
	var s := RandomNumberGenerator.new()
	s.seed = 11
	var tempos: Array[float] = []
	var fora := 0
	while tempos.size() < 60:
		await _abrir({"semente": s.randi() % 1000})
		_exercito(3)
		for vez in 6:
			var p := Vector3.INF
			var c := Vector2.ZERO
			while p == Vector3.INF:
				c = Vector2(s.randf_range(20, 360), -s.randf_range(20, 220))
				if j.regiao.uso_em(c) in [Regiao.Uso.NADA, Regiao.Uso.LAVOURA] and j.regiao.lugar_em(c) == null and c.distance_to(j.regiao.inicio) > 40.0 and j.terreno.folga(Regiao.em3(c)) > 0.6 and j.terreno.rumo(Regiao.em3(c), Regiao.em3(j.regiao.inicio)) != Regiao.em3(c):
					p = Regiao.em3(c)
			for q: Campones in j.camponeses.duplicate():
				j.camponeses.erase(q)
				q.queue_free()
			for b in j._todos_os_bandos():
				if b.fase != Bando.Fase.LONGE:
					b.dormir_de_novo()
			j.levar_para(p)
			var rumo := s.randf() * TAU
			var t := 0.0
			var chegou := false
			var passos := 0
			while t < 60.0 and passos < 9000 and not chegou:
				j.frade.vida = j.frade.vida_maxima
				var antes := j.frade.position
				var passo := Vector3.FORWARD.rotated(Vector3.UP, rumo) * j.passada() / 60.0
				j.frade.position = j.terreno.limitar(antes, antes + passo, 0.3)
				j.frade.olhar_para(j.frade.position + passo * 10.0)
				if j.frade.position.distance_to(antes) < 0.02:
					rumo += 0.5
				await _passos(1)
				if j.regiao.uso_em(Vector2(j.frade.position.x, j.frade.position.z)) in [Regiao.Uso.NADA, Regiao.Uso.LAVOURA]:  # na estrada, no rio e nas vilas o relógio para
					t += 1.0 / 60.0
				passos += 1
				chegou = j.camponeses.any(func(x: Campones) -> bool: return x.na_luta() and x.distancia(j.frade) < 9.0)
			tempos.append(t)
			var quem := ""
			for b in j._todos_os_bandos():
				if b.fase == Bando.Fase.ACORDADO:
					quem += "%s " % b.id
			print("VEIO %.1f s (%.1f s ao todo): %s" % [t, passos / 60.0, quem])
			if t > 15.0:
				print("LONGO %.0f s, de %s a %s, pode %s, uso %d, anda_so %.1f, vida %d/%d, mato %s" % [t, c, j.frade.position, j._pode_vir_do_mato(), j.regiao.uso_em(Vector2(j.frade.position.x, j.frade.position.z)), j.horda.get("_anda_so"), j.frade.vida, j.frade.vida_maxima, j.horda.do_mato])
			fora += int(t <= 15.0)
		await _fechar()
	tempos.sort()
	print("CAMPO %d saídas: meio %.1f s, 90%% até %.1f s, pior %.1f s; %d%% em 15 s ou menos" % [tempos.size(), tempos[tempos.size() / 2], tempos[tempos.size() * 9 / 10], tempos[-1], fora * 100 / tempos.size()])
