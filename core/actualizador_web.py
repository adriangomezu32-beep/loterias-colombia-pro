# core/actualizador_web.py

from datetime import date
import requests

# ------------------------------------------------------------------
# CONFIGURACIÓN
# ------------------------------------------------------------------

API_URL = "https://www.datos.gov.co/resource/xxxx-xxxx.json"  # deja tu endpoint real
HEADERS = {
    "User-Agent": "Mozilla/5.0",
}

# ------------------------------------------------------------------
# FUNCIÓN PRINCIPAL
# ------------------------------------------------------------------

def actualizar_desde_web(fecha=None, **kwargs):
    """
    Descarga y actualiza sorteos desde la web (datos.gov.co u otra fuente).

    Puede recibir:
    - fecha=None  -> usa la fecha de hoy
    - fecha='YYYY-MM-DD' -> usa esa fecha (usado por sync_web)
    """

    # 1) Resolver fecha
    if fecha is None:
        fecha = date.today().isoformat()
    else:
        fecha = str(fecha).strip()

    total_api = 0
    insertados = 0
    errores = []

    try:
        # 2) Parámetros de consulta (AJUSTA si tu API usa otro nombre)
        params = {
            "fecha_del_sorteo": fecha
        }

        # 3) Llamada a la API
        r = requests.get(API_URL, headers=HEADERS, params=params, timeout=30)
        r.raise_for_status()

        data = r.json()
        total_api = len(data)

        # 4) Procesar resultados
        for item in data:
            try:
                # AQUÍ va tu lógica real de guardado
                # (base de datos / CSV / lo que ya usas)
                insertados += 1
            except Exception as e:
                errores.append(str(e))

    except Exception as e:
        errores.append(str(e))

    # 5) Resultado final
    return {
        "fecha_usada": fecha,
        "total_api": total_api,
        "insertados": insertados,
        "errores": errores,
    }
