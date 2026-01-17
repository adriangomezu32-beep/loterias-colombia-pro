# core/recomendador_baloto.py
import csv
from pathlib import Path
from collections import Counter

BALOTO_CSV = Path("data/baloto.csv")
REVANCHA_CSV = Path("data/baloto_revancha.csv")

MIN_SORTEOS_PARA_RECOMENDAR = 10  # puedes subirlo a 20 si quieres


def _leer(path: Path):
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _ultimo(filas):
    if not filas:
        return None
    filas.sort(key=lambda x: x["fecha"])
    u = filas[-1]
    nums = [u["n1"], u["n2"], u["n3"], u["n4"], u["n5"]]
    sb = u["superbalota"]
    return {"fecha": u["fecha"], "numero": f"{','.join(nums)}-{sb}"}


def recomendar_baloto(tipo="baloto", top=10):
    """
    tipo: 'baloto' o 'baloto_revancha'
    - Si hay poco histórico: muestra último oficial + aviso
    - Si hay suficiente: recomienda con mezcla (calientes + medios)
    """
    path = BALOTO_CSV if tipo == "baloto" else REVANCHA_CSV
    filas = _leer(path)

    if not filas:
        return {
            "ok": False,
            "msg": "No hay datos oficiales aún (CSV vacío). Pulsa 🎱 Actualizar Baloto Oficial.",
            "recomendado": None,
            "ultimo": None,
            "total_sorteos": 0,
        }

    ult = _ultimo(filas)

    # Si no hay suficiente, NO inventamos recomendación
    if len(filas) < MIN_SORTEOS_PARA_RECOMENDAR:
        return {
            "ok": False,
            "msg": f"Hay solo {len(filas)} sorteos oficiales. Mínimo {MIN_SORTEOS_PARA_RECOMENDAR} para recomendar con datos.",
            "recomendado": None,
            "ultimo": ult,
            "total_sorteos": len(filas),
        }

    nums = []
    sbs = []
    for r in filas:
        try:
            nums.extend([int(r["n1"]), int(r["n2"]), int(r["n3"]), int(r["n4"]), int(r["n5"])])
            sbs.append(int(r["superbalota"]))
        except:
            continue

    cnums = Counter(nums)
    csb = Counter(sbs)

    # Calientes (top 15)
    calientes = [n for n, _ in cnums.most_common(15)]
    # Medios (siguiente rango)
    medios = [n for n, _ in cnums.most_common()][15:45]

    recomendados = []

    # 3 calientes
    for n in calientes:
        if n not in recomendados:
            recomendados.append(n)
        if len(recomendados) == 3:
            break

    # 2 medios
    for n in medios:
        if n not in recomendados:
            recomendados.append(n)
        if len(recomendados) == 5:
            break

    recomendados = sorted(recomendados)
    sb = csb.most_common(1)[0][0]

    return {
        "ok": True,
        "msg": "Recomendación basada en frecuencias oficiales (calientes + medios).",
        "recomendado": f"{','.join(map(str, recomendados))}-{sb}",
        "ultimo": ult,
        "top_nums": cnums.most_common(top),
        "top_sb": csb.most_common(5),
        "total_sorteos": len(filas),
    }
