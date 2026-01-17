# core/normalizador.py
import re
from collections import defaultdict
from core.lector import leer_datos
from core.registrador import agregar_registros_lote

def _solo_digitos(txt: str) -> str:
    return "".join(re.findall(r"\d", txt or ""))

def construir_registros_chance_desde_loterias():
    """
    Lee data/sorteos.csv (histórico importado) y genera:
      loteria_xxx_4 = últimas 4 cifras del numero
      loteria_xxx_3 = últimas 3 cifras del numero
    Retorna resumen de inserción.
    """
    datos = leer_datos()
    nuevos = []

    for d in datos:
        fecha = d["fecha"]
        juego = d["juego"]           # ej: loteria_de_boyaca
        numero_raw = d["numero"]     # ej: 01234 o 9036 o texto

        # ignorar si ya es un juego chance o baloto que ya manejamos
        if juego.endswith("_3") or juego.endswith("_4") or juego.startswith("baloto"):
            continue

        dig = _solo_digitos(numero_raw)
        if len(dig) < 3:
            continue

        ult3 = dig[-3:].zfill(3)
        ult4 = dig[-4:].zfill(4) if len(dig) >= 4 else dig[-3:].zfill(4)

        nuevos.append((fecha, f"{juego}_3", ult3))
        nuevos.append((fecha, f"{juego}_4", ult4))

    return agregar_registros_lote(nuevos, mostrar_progreso=True)
