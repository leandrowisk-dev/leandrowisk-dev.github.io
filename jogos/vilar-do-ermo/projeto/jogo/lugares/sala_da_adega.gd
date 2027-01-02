class_name SalaDaAdega
extends SalaDaForja
## A dupla no fim das Adegas: o Cepo e a Restolha, com a guarda. Uma pipa que o apanhe a ele, solta ou empurrada, deixa-o descoberto, uma
## vez de tempos a tempos. Caindo um, o outro bate mais seguido. Sem pipa nenhuma também se vence.


func _por_os_chefes(b: Bando, em: Vector2) -> void:
	super(b, em)
	var junto: Dictionary = Dados.tabela("rpg")["inimigos"][regra["chefe"]["quem"]]["junto"]
	b.por(junto["tipo"], em + Vector2(1.6, 0.4))
	var i := b.membros.size() - 1
	b.membros[i - 1].merge({"par": i, "ao_cair_um": junto["ao_cair_um"]})
	b.membros[i].merge({"par": i - 1, "ao_cair_um": junto["ao_cair_um"]})


## Aqui a pedra só cai pela regra da vez, como nas outras salas, e não o abre.
func da_pedra() -> Dictionary:
	return m.da_regra("pedra_solta")["pedra"] if "pedra_solta" in m.regras() else {}


func _cai_pedra() -> bool:
	return pipas.solta.is_empty() and luta.camponeses.any(func(c: Campones) -> bool: return c.na_luta())


func _apanha_com_a_pedra(_c: Campones) -> bool:
	return true


## Uma pipa que o apanhe agora abre-o?
func abre() -> bool:
	return _descanso <= 0.0


## Ele bate de longe, com o machado: quem o leva à faixa fica depois dela, e ele para à beira. Conta na mesma.
func folga_da_pipa(c: Campones) -> float:
	return float(pipas.r["abre"]["folga_m"]) if c.tipo == regra["chefe"]["quem"] else 0.0


func apanha_com_a_pipa(c: Campones) -> void:
	if c.tipo != regra["chefe"]["quem"] or not abre():
		return
	var r: Dictionary = pipas.r["abre"]
	_descanso = float(r["outra_vez_s"])
	acertos += 1
	c.expor(float(r["expoe_s"]), float(r["expoe_vezes"]))
	Eventos.no_lugar.emit("veio_racha", c.position)


func frase() -> String:
	var c := chefe()
	if c == null and luta.camponeses.any(func(q: Campones) -> bool: return q.tipo == "constanca" and q.vivo()):
		return "Falta a Restolha"
	return super()
