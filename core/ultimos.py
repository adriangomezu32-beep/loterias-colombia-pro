# core/ultimos.py
from typing import Tuple, Optional, List


def ultimo_sorteo_por_juego(registros: List[dict]) -> Tuple[Optional[str], Optional[str]]:
    """
    Dado registros de un juego (lista de dicts con fecha/numero),
    devuelve el último sorteo real.
    Regla: ordenar por (fecha, numero) y tomar el final.
    """
    if not registros:
        return None, None

    regs = [r for r in registros if r.get("fecha") and r.get("numero")]
    if not regs:
        return None, None

    regs.sort(key=lambda x: (x["fecha"], x["numero"]))
    ult = regs[-1]
    return ult["fecha"], ult["numero"]
