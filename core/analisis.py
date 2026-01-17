import json
from datetime import date
from collections import Counter

RUTA = "data/sorteos.json"

def cargar_sorteos():
    try:
        with open(RUTA, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def guardar_sorteos(datos):
    with open(RUTA, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)

def agregar_sorteo(juego, numero):
    hoy = date.today().isoformat()
    datos = cargar_sorteos()

    if juego not in datos:
        datos[juego] = []

    datos[juego].append({
        "fecha": hoy,
        "numero": numero
    })

    guardar_sorteos(datos)

def numeros_mas_repetidos(juego, top=5):
    datos = cargar_sorteos()
    if juego not in datos:
        return []

    numeros = [s["numero"] for s in datos[juego]]
    conteo = Counter(numeros)
    return conteo.most_common(top)
def verificar_numero_hoy(juego, numero):
    hoy = date.today().isoformat()
    datos = cargar_sorteos()

    if juego not in datos:
        return False

    for sorteo in datos[juego]:
        if sorteo["fecha"] == hoy and sorteo["numero"] == numero:
            return True

    return False
from collections import Counter

def frecuencia_numeros(juego):
    datos = cargar_sorteos()

    if juego not in datos:
        return {}

    numeros = [s["numero"] for s in datos[juego]]
    return Counter(numeros)
def predecir_numeros(juego, top=5):
    frecuencias = frecuencia_numeros(juego)

    if not frecuencias:
        return []

    return [numero for numero, _ in frecuencias.most_common(top)]
