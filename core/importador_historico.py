# core/importador_historico.py
from core.actualizador_datosgov import descargar_todo
from core.registrador import agregar_registros_lote


def importar_historico():
    """
    Descarga registros desde datos.gov.co y los inserta en lote (rápido).
    """
    registros = descargar_todo()  # ya imprime progreso de descarga
    print(f"Descarga lista. Registros a procesar: {len(registros)}")

    resumen = agregar_registros_lote(registros, mostrar_progreso=True)
    return resumen
