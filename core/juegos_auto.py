# core/juegos_auto.py
from core.lector import leer_datos
from config import LOTERIAS as LOTERIAS_CONFIG


def cargar_juegos_disponibles():
    """
    Retorna lista de juegos disponibles:
    - los de config.py
    - + los que existan en data/sorteos.csv
    """
    juegos = set(LOTERIAS_CONFIG)

    datos = leer_datos()
    for d in datos:
        juegos.add(d["juego"])

    return sorted(juegos)
