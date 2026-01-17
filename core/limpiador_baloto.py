import csv
from pathlib import Path


def limpiar_csv_baloto(ruta_csv: str, fecha_oficial: str, numeros_oficiales: list[int], sb_oficial: int):
    """
    Deja el CSV con:
    - Todas las filas con fecha <= fecha_oficial
    - Y garantiza que la fila de fecha_oficial tenga los números oficiales.
    - Elimina filas "manuales" más nuevas o inconsistentes.
    """
    p = Path(ruta_csv)
    filas = []

    if p.exists():
        with p.open(newline="", encoding="utf-8") as f:
            filas = list(csv.DictReader(f))

    # Filtrar: solo fechas <= oficial
    filas_filtradas = [r for r in filas if r.get("fecha") and r["fecha"] <= fecha_oficial]

    # Reemplazar / insertar la oficial
    fila_oficial = {
        "fecha": fecha_oficial,
        "n1": str(numeros_oficiales[0]),
        "n2": str(numeros_oficiales[1]),
        "n3": str(numeros_oficiales[2]),
        "n4": str(numeros_oficiales[3]),
        "n5": str(numeros_oficiales[4]),
        "superbalota": str(sb_oficial),
    }

    # Quitar cualquier registro con esa fecha y volver a poner el oficial
    filas_filtradas = [r for r in filas_filtradas if r["fecha"] != fecha_oficial]
    filas_filtradas.append(fila_oficial)

    # Ordenar por fecha
    filas_filtradas.sort(key=lambda x: x["fecha"])

    # Guardar
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["fecha", "n1", "n2", "n3", "n4", "n5", "superbalota"])
        writer.writeheader()
        writer.writerows(filas_filtradas)

    return {"ruta": str(p), "filas_finales": len(filas_filtradas)}
