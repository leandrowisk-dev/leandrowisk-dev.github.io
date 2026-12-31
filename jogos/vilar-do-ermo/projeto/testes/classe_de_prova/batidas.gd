extends PecaDoMeio
## O meio de um Cavaleiro a fingir: o tambor que bate no compasso, e um escudo por batida certa. Prova de que o nicho é de cada classe.

const COMPASSO := 0.8

var certas := 3
var _t := 0.0


func _process(delta: float) -> void:
	_t = fmod(_t + delta, COMPASSO)
	queue_redraw()


func _draw() -> void:
	var c := size / 2.0
	var folha := Folhas.da_classe()
	var i := 0
	for x: float in [-78.0, -45.0, 45.0, 78.0]:
		Folhas.no_meio(self, folha, "conta" if i < certas else "conta_vaga", c + Vector2(x, 0), 32.0)
		i += 1
	var bate := _t < 0.25
	Folhas.no_meio(self, folha, "tambor_bate" if bate else "tambor", c, 58.0 if bate else 50.0)
