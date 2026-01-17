import csv
from pathlib import Path
from collections import Counter

RUTA_BALOTO = Path("data/baloto.csv")


def leer_baloto():
    if not RUTA_BALOTO.exists():
        return []

    datos = []
    with open(RUTA_BALOTO, newline="", encoding="utf-8") as f:
        lector = csv.DictReader(f)
        for fila in lector:
            datos.append({
                "fecha": fila["fecha"],
                "numeros": [
                    int(fila["n1"]),
                    int(fila["n2"]),
                    int(fila["n3"]),
                    int(fila["n4"]),
                    int(fila["n5"]),
                ],
                "superbalota": int(fila["superbalota"])
            })
    return datos


def analizar_baloto():
    datos = leer_baloto()
    if not datos:
        return "No hay datos de Baloto."

    todos = []
    super_b = []

    for d in datos:
        todos.extend(d["numeros"])
        super_b.append(d["superbalota"])

    conteo = Counter(todos)
    conteo_super = Counter(super_b)

    salida = []
    salida.append("🎯 BALOTO – ANÁLISIS ESTADÍSTICO\n")

    salida.append("🔥 Números más frecuentes:")
    for n, v in conteo.most_common(5):
        salida.append(f" - {n} → {v} veces")

    salida.append("\n❄️ Números menos frecuentes:")
    for n, v in conteo.most_common()[-5:]:
        salida.append(f" - {n} → {v} veces")

    salida.append("\n🔵 Súper Balota más frecuente:")
    sb, veces = conteo_super.most_common(1)[0]
    salida.append(f" - {sb} → {veces} veces")

    salida.append("\n🔮 Sugerencia estadística:")
    sugeridos = [n for n, _ in conteo.most_common(5)]
    sb_sugerida = conteo_super.most_common(1)[0][0]
    salida.append(f" 👉 Números: {sugeridos}")
    salida.append(f" 👉 Súper Balota: {sb_sugerida}")

    return "\n".join(salida)
