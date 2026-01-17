# core/sync_web.py
import sys
from datetime import date, timedelta

from core.actualizador_web import actualizar_desde_web


def sync_ultimos_dias(dias: int = 7):
    """
    Sincroniza N días hacia atrás usando actualizar_desde_web(fecha=YYYY-MM-DD)
    Devuelve resumen dict.
    """
    dias = int(dias)
    if dias < 1:
        dias = 1

    total_insertados = 0
    dias_con_datos = 0
    dias_con_error = 0
    errores = []

    hoy = date.today()

    for i in range(dias):
        f = (hoy - timedelta(days=i)).isoformat()
        try:
            info = actualizar_desde_web(fecha=f)  # debe existir en tu actualizador_web.py
            insertados = int(info.get("insertados", 0) or 0)
            total_api = int(info.get("total_api", 0) or 0)

            if total_api > 0:
                dias_con_datos += 1
            total_insertados += insertados

            # SIN emojis para evitar UnicodeEncodeError en Windows cp1252
            print(f"[{i+1}/{dias}] {f} -> api:{total_api} insertados:{insertados}")

        except Exception as e:
            dias_con_error += 1
            msg = f"{f}: {e}"
            errores.append(msg)
            print(f"[{i+1}/{dias}] {f} -> ERROR: {e}")

    print("")  # línea en blanco
    print("Sync terminado")
    print(f"Dias con datos: {dias_con_datos}/{dias}")
    print(f"Total insertados: {total_insertados}")
    print(f"Dias con error: {dias_con_error}")

    return {
        "dias": dias,
        "dias_con_datos": dias_con_datos,
        "total_insertados": total_insertados,
        "dias_con_error": dias_con_error,
        "errores": errores,
    }


def main():
    # python -m core.sync_web 30
    dias = 7
    if len(sys.argv) >= 2:
        try:
            dias = int(sys.argv[1])
        except:
            dias = 7

    sync_ultimos_dias(dias)


if __name__ == "__main__":
    main()
