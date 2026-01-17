# core/actualizador_baloto_oficial.py

import csv
import re
from pathlib import Path
from datetime import date
import requests

DATA_BALOTO = Path("data/baloto.csv")
DATA_REVANCHA = Path("data/baloto_revancha.csv")

URL_FILTRO = "https://www.baloto.com/filtro-historico-de-resultados"

MESES = {
    "enero": "01", "febrero": "02", "marzo": "03", "abril": "04",
    "mayo": "05", "junio": "06", "julio": "07", "agosto": "08",
    "septiembre": "09", "setiembre": "09",
    "octubre": "10", "noviembre": "11", "diciembre": "12",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-CO,es;q=0.9,en;q=0.8",
    "Referer": "https://www.baloto.com/",
}


def _fecha_espanol_a_iso(dd: str, mes: str, yyyy: str):
    mm = MESES.get(mes.strip().lower())
    if not mm:
        return None
    return f"{yyyy}-{mm}-{dd.zfill(2)}"


def _leer_csv(ruta: Path):
    if not ruta.exists():
        return []
    with ruta.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _es_fila_oficial(fila, fecha_iso, nums5, sb):
    try:
        if fila.get("fecha") != fecha_iso:
            return False
        nums = [int(fila["n1"]), int(fila["n2"]), int(fila["n3"]), int(fila["n4"]), int(fila["n5"])]
        superbalota = int(fila["superbalota"])
        return nums == nums5 and superbalota == sb
    except:
        return False


def _limpiar_y_guardar(ruta: Path, fecha_iso: str, nums5, sb):
    """
    Regla PRO:
    - Elimina cualquier fila con fecha > fecha_iso (manuales/futuras/no oficiales).
    - Elimina filas de fecha_iso que no coinciden con el oficial.
    - Inserta/asegura la fila oficial.
    """
    ruta.parent.mkdir(parents=True, exist_ok=True)

    filas = _leer_csv(ruta)

    # 1) Solo dejar fechas <= oficial
    filas = [f for f in filas if f.get("fecha") and f["fecha"] <= fecha_iso]

    # 2) Quitar filas con misma fecha que NO son oficiales
    filas = [f for f in filas if not (f.get("fecha") == fecha_iso and not _es_fila_oficial(f, fecha_iso, nums5, sb))]

    # 3) Quitar duplicados exactos de la oficial (por si está repetida)
    filas = [f for f in filas if not _es_fila_oficial(f, fecha_iso, nums5, sb)]

    # 4) Insertar la oficial
    filas.append({
        "fecha": fecha_iso,
        "n1": str(nums5[0]),
        "n2": str(nums5[1]),
        "n3": str(nums5[2]),
        "n4": str(nums5[3]),
        "n5": str(nums5[4]),
        "superbalota": str(sb),
    })

    # 5) Ordenar y guardar
    filas.sort(key=lambda x: x["fecha"])

    with ruta.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["fecha", "n1", "n2", "n3", "n4", "n5", "superbalota"]
        )
        w.writeheader()
        w.writerows(filas)


def _extraer_baloto_y_revancha(html: str):
    """
    Extrae Baloto y Revancha desde el HTML:
    - Fecha: 'Miércoles 14 de Enero de 2026'
    - Números: tags con clase yellow-ball y red-ball
      * Baloto: 5 amarillas + 1 roja
      * Revancha: 5 amarillas + 1 roja (siguiente bloque)
    """
    t = re.sub(r"\s+", " ", html)

    idx = t.lower().find("resultado sorteo")
    if idx == -1:
        return None

    bloque = t[idx: idx + 25000]

    m_fecha = re.search(
        r"(\d{1,2})\s+de\s+([A-Za-zÁÉÍÓÚÑáéíóúñ]+)\s+de\s+(\d{4})",
        bloque,
        re.IGNORECASE
    )
    if not m_fecha:
        return None

    dd, mes, yyyy = m_fecha.group(1), m_fecha.group(2), m_fecha.group(3)
    fecha_iso = _fecha_espanol_a_iso(dd, mes, yyyy)
    if not fecha_iso:
        return None

    amarillas = [int(x) for x in re.findall(r'yellow-ball[^>]*>\s*(\d{1,2})\s*<', bloque, re.IGNORECASE)]
    rojas = [int(x) for x in re.findall(r'red-ball[^>]*>\s*(\d{1,2})\s*<', bloque, re.IGNORECASE)]

    if len(amarillas) < 10 or len(rojas) < 2:
        return None

    b5 = amarillas[:5]
    r5 = amarillas[5:10]
    bsb = rojas[0]
    rsb = rojas[1]

    # Validaciones
    if len(set(b5)) != 5 or len(set(r5)) != 5:
        return None
    if any(not (1 <= n <= 43) for n in b5 + r5):
        return None
    if not (1 <= bsb <= 16 and 1 <= rsb <= 16):
        return None

    return fecha_iso, b5, bsb, r5, rsb


def actualizar_baloto_oficial():
    """
    Descarga el resultado más reciente desde baloto.com y actualiza:
    - data/baloto.csv
    - data/baloto_revancha.csv

    Además limpia datos manuales/futuros para que la app muestre SOLO lo oficial.
    """
    out = {"baloto": None, "revancha": None, "errores": []}

    try:
        r = requests.get(URL_FILTRO, headers=HEADERS, timeout=30, allow_redirects=True)
        r.raise_for_status()

        res = _extraer_baloto_y_revancha(r.text)
        if not res:
            raise RuntimeError("No pude extraer Baloto/Revancha desde clases yellow-ball/red-ball.")

        fecha_iso, b5, bsb, r5, rsb = res

        # Validar que NO sea futura respecto a hoy
        if date.fromisoformat(fecha_iso) > date.today():
            raise RuntimeError(f"Fecha futura detectada: {fecha_iso}")

        # ✅ Guardado con limpieza (elimina filas manuales futuras)
        _limpiar_y_guardar(DATA_BALOTO, fecha_iso, b5, bsb)
        _limpiar_y_guardar(DATA_REVANCHA, fecha_iso, r5, rsb)

        out["baloto"] = {"fecha": fecha_iso, "nums": b5, "sb": bsb}
        out["revancha"] = {"fecha": fecha_iso, "nums": r5, "sb": rsb}

    except Exception as e:
        out["errores"].append(str(e))

    return out
