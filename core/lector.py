# core/lector.py
import csv
from pathlib import Path
from datetime import date

RUTA_CHANCE = Path("data/sorteos.csv")
RUTA_BALOTO = Path("data/baloto.csv")


def leer_chance():
    datos = []
    if not RUTA_CHANCE.exists():
        return datos

    with RUTA_CHANCE.open(newline="", encoding="utf-8") as f:
        lector = csv.DictReader(f)
        for fila in lector:
            fecha = fila.get("fecha")
            juego = fila.get("juego")
            numero = fila.get("numero")

            if fecha and juego and numero:
                datos.append({
                    "fecha": fecha.strip(),
                    "juego": juego.strip(),
                    "numero": str(numero).strip()
                })
    return datos


def _parse_fecha_iso(s: str):
    try:
        return date.fromisoformat(s.strip())
    except:
        return None


def leer_baloto():
    """
    Lee data/baloto.csv con formato:
    fecha,n1,n2,n3,n4,n5,superbalota

    - Convierte a 'n1,n2,n3,n4,n5-superbalota'
    - NO reordena números
    - IGNORA fechas futuras (para que coincida con lo real)
    """
    datos = []
    if not RUTA_BALOTO.exists():
        return datos

    hoy = date.today()

    with RUTA_BALOTO.open(newline="", encoding="utf-8") as f:
        lector = csv.DictReader(f)
        for fila in lector:
            fecha_txt = fila.get("fecha")
            if not fecha_txt:
                continue

            fecha = _parse_fecha_iso(fecha_txt)
            if not fecha:
                continue

            # ✅ Ignorar fechas futuras
            if fecha > hoy:
                continue

            nums = [fila.get("n1"), fila.get("n2"), fila.get("n3"), fila.get("n4"), fila.get("n5")]
            sb = fila.get("superbalota")

            if not all(nums) or not sb:
                continue

            numero = f"{','.join(str(x).strip() for x in nums)}-{str(sb).strip()}"

            datos.append({"fecha": fecha_txt.strip(), "juego": "baloto", "numero": numero})
            datos.append({"fecha": fecha_txt.strip(), "juego": "baloto_revancha", "numero": numero})

    return datos


def leer_datos():
    """
    Devuelve TODOS los datos:
    - Chance (3 y 4 cifras)
    - Baloto
    - Baloto Revancha
    """
    datos = []
    datos.extend(leer_chance())
    datos.extend(leer_baloto())
    return datos
