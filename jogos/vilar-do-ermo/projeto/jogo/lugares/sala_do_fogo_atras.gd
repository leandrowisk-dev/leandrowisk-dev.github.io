class_name SalaDoFogoAtras
extends SalaDaMasmorra
## Avançar. Duas filas cortam a sala em três faixas, a porta fecha-se, e o chão atrás dele arde a horas certas. Cada fila acende-se sozinha
## a tempo de haver por onde sair; quem a acende antes junta dois grupos e ganha vagar. A faixa do fundo nunca arde.

var _t := 0.0


func comecar() -> void:
	m.fechar_porta("sul_%d" % n)


func _mais_grupos() -> void:
	var caixa: Rect2 = planta["caixa"]
	for f: Dictionary in regra["fogo_atras"]["faixas"]:
		var ao_sul := m.galeria.na_sala(n, 0, float(f["de"])).y
		var ao_norte := m.galeria.na_sala(n, 0, float(f["ate"])).y
		fardos.faixas.append({"caixa": Rect2(caixa.position.x, ao_norte, caixa.size.x, ao_sul - ao_norte), "como": FardosDaMasmorra.Troco.DE_PE, "t": 0.0,
			"aviso_s": float(regra["fogo_atras"]["aviso_s"]), "dura_s": float(regra["fogo_atras"]["dura_s"]), "aos_s": float(f["aos_s"])})


func passo(delta: float, sem_luta: float) -> void:
	if m.fase == Masmorra.Fase.SALA and m.por_fechar == "":  # o relógio conta de quando ele entra
		_t += delta
		for i in fardos.faixas.size():
			var f := fardos.faixas[i]
			if _t >= float(f["aos_s"]) - float(regra["fogo_atras"]["abre_antes_s"]):
				fardos.acender(i, true)
			if f["como"] == FardosDaMasmorra.Troco.DE_PE and _t >= float(f["aos_s"]) - float(f["aviso_s"]):
				fardos.avisar_faixa(i)
	super(delta, sem_luta)


## A faixa que vem a seguir, se ainda não arde. -1 = já arderam todas.
func a_seguir() -> int:
	return fardos.faixas.find_custom(func(f: Dictionary) -> bool: return f["como"] in [FardosDaMasmorra.Troco.DE_PE, FardosDaMasmorra.Troco.AVISA])


func falta_para_arder() -> float:
	return maxf(float(fardos.faixas[a_seguir()]["aos_s"]) - _t, 0.0) if a_seguir() >= 0 else INF


## As bocas dão para a faixa do meio: enquanto ela avisa ou arde não entra ninguém.
func _vagas_podem() -> bool:
	return fardos.filas[0]["aberta"] and fardos.faixas[-1]["como"] not in [FardosDaMasmorra.Troco.AVISA, FardosDaMasmorra.Troco.ARDE]


func frase() -> String:
	if fardos.lembra():
		return super()
	return "%s em %d s" % [regra["diz"], ceili(falta_para_arder())] if a_seguir() >= 0 else "Limpe a sala: faltam %d" % (restam() + por_vir())


## Com o chão dele quase a arder, a seta mostra por onde se sai.
func alvo() -> Vector3:
	var i := a_seguir()
	if i >= 0 and falta_para_arder() <= float(regra["fogo_atras"]["abre_antes_s"]) and luta.heroi_perto(planta["centro"]).position.z > (fardos.faixas[i]["caixa"] as Rect2).position.y:
		return fardos.candeia_de(fardos.filas[i])
	return super()
