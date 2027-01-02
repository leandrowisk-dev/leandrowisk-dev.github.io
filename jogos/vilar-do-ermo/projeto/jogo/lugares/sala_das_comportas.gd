class_name SalaDasComportas
extends SalaDaMasmorra
## Abrir. O fundo que tapa a saída tem três medidas de água, e cada comporta manda uma para o seu tanque, por qualquer ordem. Ao girar cada
## uma entra um grupo, e mais um depois da primeira e da segunda; com muita gente de pé esperam na fila: girar a correr só gasta o chão.

## Quantas já trouxeram a sua gente.
var _contadas := 0


func passo(delta: float, sem_luta: float) -> void:
	super(delta, sem_luta)
	var r: Dictionary = regra["aguas"]
	while _contadas < giradas():
		fila.append(r["com"][_contadas])
		if _contadas < (r["seguem"] as Array).size():
			fila.append(r["seguem"][_contadas])
		_contadas += 1


func giradas() -> int:
	return agua.pares.filter(func(p: Dictionary) -> bool: return p["como"] != AguaDaMasmorra.Roda.PARADA).size()


func falta_girar() -> bool:
	return giradas() < agua.pares.size()


func feita() -> bool:
	return not falta_girar() and _contadas == agua.pares.size() and agua.filas[0]["aberta"] and super()


func frase() -> String:
	if not falta_girar():
		return "Limpe a sala: faltam %d" % (restam() + por_vir())
	return super() if agua.lembra() else "%s: %d de %d" % [regra["diz"], giradas(), agua.pares.size()]


## Enquanto houver quem lute, eles; depois, a comporta que falta mais perto.
func alvo() -> Vector3:
	return agua.sinal_de(agua.filas[0]) if falta_girar() and not luta.camponeses.any(func(c: Campones) -> bool: return c.na_luta()) else super()
