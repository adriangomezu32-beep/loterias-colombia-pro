# core/baloto_historico_oficial.py
import re
import csv
from pathlib import Path
from datetime import date
import requests
from bs4 import BeautifulSoup

URL = "https://www.baloto.com/filtro-historico-de-resultados"

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Accept-Language": "es-CO,es;q=0.9,en;q=0.8",
    "Referer": "https://www.baloto.com/",
}

MESES = {
    "enero": "01", "febrero": "02", "marzo": "03", "abril": "04",
    "mayo": "05", "junio": "06", "julio": "07", "agosto": "08",
    "septiembre": "09", "setiembre": "09",
    "octubre": "10", "noviembre": "11", "diciembre": "12",
}

DATA_BALOTO = Path("data/baloto.csv")
DATA_REVANCHA = Path("data/baloto_revancha.csv")


def _fecha_espanol_a_iso(texto_fecha: str):
    """
    Ej: 'Miércoles 14 de Enero de 2026' -> '2026-01-14'
    """
    t = texto_fecha.strip().lower()
    m = re.search(r"(\d{1,2})\s+de\s+([a-záéíóúñ]+)\s+de\s+(\d{4})", t, re.IGNORECASE)
    if not m:
        return None
    dd, mes, yyyy = m.group(1), m.group(2), m.group(3)
    mm = MESES.get(mes)
    if not mm:
        return None
    return f"{yyyy}-{mm}-{dd.zfill(2)}"


def _leer_csv(path: Path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _escribir_csv(path: Path, filas: list[dict]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["fecha", "n1", "n2", "n3", "n4", "n5", "superbalota"])
        w.writeheader()
        w.writerows(filas)


def _upsert(path: Path, fecha_iso: str, nums5: list[int], sb: int):
    filas = _leer_csv(path)
    filas = [r for r in filas if r.get("fecha") != fecha_iso]
    filas.append({
        "fecha": fecha_iso,
        "n1": str(nums5[0]),
        "n2": str(nums5[1]),
        "n3": str(nums5[2]),
        "n4": str(nums5[3]),
        "n5": str(nums5[4]),
        "superbalota": str(sb),
    })
    filas.sort(key=lambda x: x["fecha"])
    _escribir_csv(path, filas)


def _extraer_todos_los_resultados(html: str):
    """
    Extrae múltiples sorteos si la página los trae repetidos.
    Busca todos los bloques que contengan:
      - 'Resultado sorteo'
      - 5 'yellow-ball' + 1 'red-ball' (Baloto)
      - 5 'yellow-ball' + 1 'red-ball' (Revancha)
    Retorna lista de dicts: [{fecha, baloto_nums, baloto_sb, revancha_nums, revancha_sb}, ...]
    """
    soup = BeautifulSoup(html, "lxml")
    texto = soup.get_text(" ", strip=True).lower()

    # Si ni siquiera aparece, salimos
    if "resultado sorteo" not in texto:
        return []

    # Trabajamos con HTML compactado para regex por bloques
    t = re.sub(r"\s+", " ", html)

    # Cortamos por cada "Resultado sorteo"
    partes = re.split(r"Resultado sorteo", t, flags=re.IGNORECASE)
    resultados = []

    # La parte [0] es lo anterior a la primera aparición
    for chunk in partes[1:]:
        bloque = "Resultado sorteo" + chunk
        # Tomar un pedazo razonable
        bloque = bloque[:30000]

        # Fecha
        m_fecha = re.search(r"(\d{1,2})\s+de\s+([A-Za-zÁÉÍÓÚÑáéíóúñ]+)\s+de\s+(\d{4})", bloque, re.IGNORECASE)
        if not m_fecha:
            continue
        fecha_iso = _fecha_espanol_a_iso(f"{m_fecha.group(1)} de {m_fecha.group(2)} de {m_fecha.group(3)}")
        if not fecha_iso:
            continue

        # Bolas
        amarillas = [int(x) for x in re.findall(r'yellow-ball[^>]*>\s*(\d{1,2})\s*<', bloque, re.IGNORECASE)]
        rojas = [int(x) for x in re.findall(r'red-ball[^>]*>\s*(\d{1,2})\s*<', bloque, re.IGNORECASE)]
        if len(amarillas) < 10 or len(rojas) < 2:
            continue

        b5 = amarillas[:5]
        r5 = amarillas[5:10]
        bsb = rojas[0]
        rsb = rojas[1]

        # Validaciones
        if len(set(b5)) != 5 or len(set(r5)) != 5:
            continue
        if any(not (1 <= n <= 43) for n in b5 + r5):
            continue
        if not (1 <= bsb <= 16 and 1 <= rsb <= 16):
            continue

        # No permitir fechas futuras
        try:
            if date.fromisoformat(fecha_iso) > date.today():
                continue
        except:
            continue

        resultados.append({
            "fecha": fecha_iso,
            "baloto_nums": b5,
            "baloto_sb": bsb,
            "revancha_nums": r5,
            "revancha_sb": rsb
        })

    # Quitar duplicados por fecha, quedarnos con el primero
    vistos = set()
    finales = []
    for r in resultados:
        if r["fecha"] in vistos:
            continue
        vistos.add(r["fecha"])
        finales.append(r)

    # Ordenar de más nuevo a más viejo
    finales.sort(key=lambda x: x["fecha"], reverse=True)
    return finales


def sync_baloto_historico(max_sorteos: int = 30):
    """
    Descarga la página oficial e intenta extraer varios sorteos.
    Inserta en baloto.csv y baloto_revancha.csv.
    Retorna resumen.
    """
    out = {"total_encontrados": 0, "insertados_baloto": 0, "insertados_revancha": 0, "errores": []}

    try:
        r = requests.get(URL, headers=HEADERS, timeout=30, allow_redirects=True)
        r.raise_for_status()

        resultados = _extraer_todos_los_resultados(r.text)
        out["total_encontrados"] = len(resultados)

        if not resultados:
            out["errores"].append("No pude extraer múltiples sorteos. (La página puede estar dinámica)")
            return out

        resultados = resultados[:max_sorteos]

        # Insertar
        for res in resultados:
            _upsert(DATA_BALOTO, res["fecha"], res["baloto_nums"], res["baloto_sb"])
            _upsert(DATA_REVANCHA, res["fecha"], res["revancha_nums"], res["revancha_sb"])
            out["insertados_baloto"] += 1
            out["insertados_revancha"] += 1

    except Exception as e:
        out["errores"].append(str(e))

    return out
