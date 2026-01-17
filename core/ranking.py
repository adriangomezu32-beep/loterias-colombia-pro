# core/ranking.py
from collections import Counter
from datetime import date
from typing import List, Dict, Any

from core.numero_del_dia import numero_del_dia


def _weekday(fecha_iso: str) -> int:
    try:
        y, m, d = map(int, fecha_iso.split("-"))
        return date(y, m, d).weekday()
    except:
        return -1


def _score_juego(registros: List[dict]) -> float:
    """
    Considera solo últimos 60 sorteos y calcula un score de "señal".
    No predice el ganador, solo mide patrones estadísticos.
    """
    if len(registros) < 20:
        return 0.0

    regs = sorted(registros, key=lambda x: x["fecha"])[-60:]
    nums = [r["numero"] for r in regs if r.get("numero")]

    if len(nums) < 20:
        return 0.0

    conteo = Counter(nums)

    # 1) Fuerza de calientes: top1 vs promedio
    top1 = conteo.most_common(1)[0][1]
    avg = len(nums) / max(1, len(conteo))
    fuerza_calientes = (top1 / avg) if avg > 0 else 0

    # 2) Terminaciones: concentración de últimos 2 dígitos
    terms = [n[-2:] for n in nums if len(n) >= 2]
    term_c = Counter(terms)
    term_top = term_c.most_common(1)[0][1] if term_c else 0
    term_avg = len(terms) / max(1, len(term_c))
    fuerza_terminaciones = (term_top / term_avg) if term_avg > 0 else 0

    # 3) Consistencia por día de semana (hoy)
    hoy = date.today().weekday()
    mismos = [r for r in regs if _weekday(r["fecha"]) == hoy]
    consistencia = min(1.0, len(mismos) / 20.0)  # 0..1

    # Score total ponderado
    score = (fuerza_calientes * 0.45) + (fuerza_terminaciones * 0.45) + (consistencia * 0.10)
    return round(score, 3)


def ranking_loterias(datos: List[dict], top: int = 10) -> List[Dict[str, Any]]:
    """
    Retorna lista con:
      - juego
      - score
      - recomendado (numero del día)
      - top5 (sugeridos)
    """
    por_juego = {}
    for d in datos:
        j = d["juego"]
        por_juego.setdefault(j, []).append(d)

    # Solo juegos chance (_3/_4), ignorar baloto en ranking general
    candidatos = {j: regs for j, regs in por_juego.items() if j.endswith("_3") or j.endswith("_4")}

    ranking = []
    for juego, regs in candidatos.items():
        score = _score_juego(regs)
        if score <= 0:
            continue

        info = numero_del_dia(juego, regs, top_n=5)
        ranking.append({
            "juego": juego,
            "score": score,
            "recomendado": info.get("principal"),
            "top5": info.get("top", [])
        })

    ranking.sort(key=lambda x: x["score"], reverse=True)
    return ranking[:top]
