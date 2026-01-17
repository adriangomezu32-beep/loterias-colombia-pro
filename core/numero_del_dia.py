# core/numero_del_dia.py
from collections import Counter
from datetime import date
import random


def _hoy_semana():
    # 0=lunes ... 6=domingo
    return date.today().weekday()


def _filtrar_mismo_dia_semana(registros):
    hoy = _hoy_semana()
    out = []
    for r in registros:
        try:
            y, m, d = map(int, r["fecha"].split("-"))
            if date(y, m, d).weekday() == hoy:
                out.append(r)
        except:
            continue
    return out


def numero_del_dia(juego: str, registros: list, top_n: int = 5):
    """
    Retorna:
      {
        "principal": "1234",
        "top": ["1234","5678",...],
        "explicacion": "..."
      }
    Estrategia:
      - usa últimos 200 registros del juego (si existen)
      - pondera más fuerte los del mismo día de semana
      - combina números calientes + terminaciones calientes
    """
    if not registros:
        return {"principal": None, "top": [], "explicacion": "No hay datos para este juego."}

    # ordenar por fecha (string ISO ordena bien)
    registros_orden = sorted(registros, key=lambda x: x["fecha"])
    ultimos = registros_orden[-200:] if len(registros_orden) > 200 else registros_orden

    mismos_dias = _filtrar_mismo_dia_semana(ultimos)
    base = mismos_dias if len(mismos_dias) >= 30 else ultimos

    numeros = [r["numero"] for r in base if r.get("numero")]
    if not numeros:
        return {"principal": None, "top": [], "explicacion": "No hay números válidos para análisis."}

    conteo = Counter(numeros)

    # terminaciones
    terminaciones = [n[-2:] for n in numeros if len(n) >= 2]
    term_cont = Counter(terminaciones)
    top_terms = [t for t, _ in term_cont.most_common(5)] or []

    # candidatos por frecuencia
    calientes = [n for n, _ in conteo.most_common(20)]
    if not calientes:
        calientes = list(set(numeros))

    # preferir números con terminaciones calientes
    candidatos = [n for n in calientes if (len(n) >= 2 and n[-2:] in top_terms)]
    if not candidatos:
        candidatos = calientes

    # escoger principal con un poco de aleatoriedad
    principal = random.choice(candidatos[:10]) if len(candidatos) >= 10 else random.choice(candidatos)

    # top sugeridos
    top = [n for n, _ in conteo.most_common(top_n)]
    if principal not in top:
        top = [principal] + top
        top = top[:top_n]

    explicacion = (
        f"Basado en {'mismo día de la semana' if base is mismos_dias else 'últimos sorteos'}.\n"
        f"Terminaciones más comunes: {', '.join(top_terms[:3]) if top_terms else 'N/A'}.\n"
        f"Números calientes analizados: {len(calientes)}"
    )

    return {"principal": principal, "top": top, "explicacion": explicacion}
