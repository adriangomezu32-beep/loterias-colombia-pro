# core/exportador_excel.py
from datetime import datetime
from pathlib import Path
from openpyxl import Workbook


def exportar_recomendado_excel(
    ranking: list,
    recomendacion: dict
):
    """
    Exporta Excel en la carpeta DESCARGAS del usuario
    """

    # Ruta Descargas (Windows)
    ruta_descargas = Path.home() / "Downloads"
    ruta_descargas.mkdir(parents=True, exist_ok=True)

    nombre = f"recomendado_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    archivo = ruta_descargas / nombre

    wb = Workbook()

    # -----------------------
    # Hoja 1: Ranking
    # -----------------------
    ws1 = wb.active
    ws1.title = "Ranking"
    ws1.append(["#", "Juego", "Score", "Recomendado", "Top 5"])

    for i, r in enumerate(ranking, start=1):
        ws1.append([
            i,
            r.get("juego", ""),
            r.get("score", ""),
            r.get("recomendado", ""),
            ", ".join(r.get("top5", []) or [])
        ])

    # -----------------------
    # Hoja 2: Recomendación
    # -----------------------
    ws2 = wb.create_sheet("Recomendacion")
    ws2.append(["Campo", "Valor"])
    ws2.append(["Juego seleccionado", recomendacion.get("juego", "")])
    ws2.append(["Numero recomendado", recomendacion.get("principal", "")])
    ws2.append(["Top sugeridos", ", ".join(recomendacion.get("top", []) or [])])
    ws2.append(["Explicacion", recomendacion.get("explicacion", "")])

    wb.save(archivo)
    return str(archivo)
