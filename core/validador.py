# core/validador.py

from core.modalidades import MODALIDADES


def validar_numero(juego, numero):
    """
    Valida el número según la modalidad del juego
    Retorna (True, "") si es válido
    Retorna (False, "mensaje de error") si no lo es
    """

    if juego not in MODALIDADES:
        return False, "Juego no reconocido"

    modalidad = MODALIDADES[juego]

    # -----------------------
    # CHANCE
    # -----------------------
    if modalidad["tipo"] == "chance":
        digitos = modalidad["digitos"]

        if not numero.isdigit():
            return False, "El número debe ser numérico"

        if len(numero) != digitos:
            return False, f"Debe tener exactamente {digitos} dígitos"

        return True, ""

    # -----------------------
    # BALOTO
    # -----------------------
    if modalidad["tipo"] == "baloto":
        try:
            partes = numero.split("-")
            if len(partes) != 2:
                return False, "Formato incorrecto. Ej: 1,2,3,4,5-6"

            nums = list(map(int, partes[0].split(",")))
            superbalota = int(partes[1])

            if len(nums) != modalidad["numeros"]:
                return False, "Debes ingresar 5 números"

            r_min, r_max = modalidad["rango"]
            for n in nums:
                if not r_min <= n <= r_max:
                    return False, f"Números entre {r_min} y {r_max}"

            sb_min, sb_max = modalidad["superbalota"]
            if not sb_min <= superbalota <= sb_max:
                return False, f"Superbalota entre {sb_min} y {sb_max}"

            return True, ""

        except:
            return False, "Formato inválido para Baloto"

    return False, "Modalidad no soportada"
