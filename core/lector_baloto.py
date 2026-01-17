# core/lector_baloto.py
import csv
from pathlib import Path

BALOTO = Path("data/baloto.csv")
REVANCHA = Path("data/baloto_revancha.csv")

def _leer_csv(ruta: Path):
    if not ruta.exists():
        return []
    with ruta.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def ultimo_baloto(tipo: str):
    """
    tipo: 'baloto' o 'baloto_revancha'
    Retorna (fecha, 'n1,n2,n3,n4,n5-sb') o (None, None)
    """
    ruta = BALOTO if tipo == "baloto" else REVANCHA
    filas = _leer_csv(ruta)
    if not filas:
        return None, None

    filas.sort(key=lambda x: x["fecha"])
    ult = filas[-1]
    nums = [ult["n1"], ult["n2"], ult["n3"], ult["n4"], ult["n5"]]
    sb = ult["superbalota"]
    return ult["fecha"], f"{','.join(nums)}-{sb}"
