# core/actualizador_datosgov.py

import requests
from datetime import datetime

from core.limpiador_numero import limpiar_numero_chance


URL = "https://www.datos.gov.co/resource/gt2j-8ykr.json"


def descargar_todo(limit=5000):
    """
    Descarga datos históricos desde datos.gov.co
    """
    offset = 0
    todos = []

    while True:
        params = {
            "$limit": limit,
            "$offset": offset
        }

        r = requests.get(URL, params=params, timeout=30)
        r.raise_for_status()
        lote = r.json()

        if not lote:
            break

        todos.extend(lote)
        offset += limit

        print(f"Descargados: {len(todos)} registros")

    return todos


def construir_registro(item):
    """
    Construye un registro SIN alterar el orden del número ganador
    """
    fecha = item.get("fecha_del_sorteo")
    juego = item.get("loter_a")

    # número ganador crudo
    valor = item.get("numero_billete_ganador")

    if not fecha or not juego or not valor:
        return None

    # definir 3 o 4 cifras
    digitos = 4 if juego.endswith("_4") else 3

    # 🔒 LIMPIAR SIN DESORDENAR
    numero = limpiar_numero_chance(valor, digitos)

    return fecha, juego, numero


def descargar_y_construir():
    datos = descargar_todo()
    registros = []

    for item in datos:
        r = construir_registro(item)
        if r:
            registros.append(r)

    return registros
