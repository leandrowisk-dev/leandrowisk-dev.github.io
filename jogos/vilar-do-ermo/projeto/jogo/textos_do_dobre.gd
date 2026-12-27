class_name TextosDoDobre
extends RefCounted
## O que se lê no alto da tela enquanto ele dobra o sino da praça.


## Chegando a `precisa`, o número já não importa.
static func lacaios_na_praca(ha: int, precisa: int) -> String:
	return "Os seus seguram a praça" if ha >= precisa else ("Traga lacaios à praça: %d de %d" % [ha, precisa])


static func frases() -> Array[String]:
	return [lacaios_na_praca(1, 1), lacaios_na_praca(0, 1)]
