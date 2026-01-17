# core/registrador.py
import csv
from pathlib import Path
from typing import Set, Tuple

RUTA = Path("data/sorteos.csv")


def asegurar_csv():
    RUTA.parent.mkdir(parents=True, exist_ok=True)
    if not RUTA.exists():
        with open(RUTA, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["fecha", "juego", "numero"])


def cargar_existentes() -> Set[Tuple[str, str, str]]:
    """
    Carga TODO el CSV en memoria como un set para deduplicar rápido.
    """
    asegurar_csv()
    existentes: Set[Tuple[str, str, str]] = set()

    with open(RUTA, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            existentes.add((row["fecha"], row["juego"], row["numero"]))

    return existentes


def agregar_registros_lote(registros, mostrar_progreso: bool = True) -> dict:
    """
    Inserta muchos registros en una sola pasada (rápido).
    registros: iterable de (fecha, juego, numero)
    """
    asegurar_csv()
    existentes = cargar_existentes()

    nuevos = []
    repetidos = 0
    total = 0

    for fecha, juego, numero in registros:
        total += 1
        key = (fecha, juego, numero)
        if key in existentes:
            repetidos += 1
        else:
            existentes.add(key)
            nuevos.append(key)

        if mostrar_progreso and total % 2000 == 0:
            print(f"Procesados: {total} | nuevos: {len(nuevos)} | repetidos: {repetidos}")

    if nuevos:
        with open(RUTA, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            for fecha, juego, numero in nuevos:
                w.writerow([fecha, juego, numero])

    return {
        "total": total,
        "insertados": len(nuevos),
        "repetidos": repetidos
    }
