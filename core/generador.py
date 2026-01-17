# core/generador.py
import random
from collections import Counter
from typing import List, Optional

from core.modalidades import MODALIDADES


def _chance_random(digitos: int) -> str:
    return "".join(str(random.randint(0, 9)) for _ in range(digitos))


def _generar_chance(digitos: int, registros: List[dict]) -> str:
    """
    Genera un número de chance basado en frecuencia si hay datos,
    si no, genera aleatorio.
    """
    numeros = [r.get("numero") for r in registros if r.get("numero")]
    if not numeros:
        return _chance_random(digitos).zfill(digitos)

    conteo = Counter(numeros)
    top = [n for n, _ in conteo.most_common(20)]
    elegido = random.choice(top) if top else random.choice(numeros)

    # asegurar tamaño correcto
    elegido = "".join(ch for ch in str(elegido) if ch.isdigit())
    if len(elegido) >= digitos:
        elegido = elegido[-digitos:]
    return elegido.zfill(digitos)


def _generar_baloto(registros: List[dict]) -> str:
    """
    Formato: 1,2,3,4,5-6
    """
    base_nums = []
    super_nums = []

    for r in registros:
        try:
            b, sb = str(r["numero"]).split("-")
            nums = list(map(int, b.split(",")))
            base_nums.extend(nums)
            super_nums.append(int(sb))
        except:
            continue

    # fallback si hay pocos datos
    if len(set(base_nums)) < 10:
        nums = random.sample(range(1, 44), 5)
    else:
        calientes = [n for n, _ in Counter(base_nums).most_common(20)]
        nums = random.sample(calientes, 5)

    sb = Counter(super_nums).most_common(1)
    sb = sb[0][0] if sb else random.randint(1, 16)

    nums.sort()
    return f"{','.join(map(str, nums))}-{sb}"


def generar_jugada(juego: str, registros: List[dict]) -> Optional[str]:
    """
    ✅ Nunca debe lanzar KeyError.
    Reglas:
    - si está en MODALIDADES -> usa reglas de modalidad
    - si termina en _3 o _4 -> chance dinámico
    - si no -> None
    """
    modalidad = MODALIDADES.get(juego)

    # Caso modalidad definida
    if modalidad:
        if modalidad.get("tipo") == "chance":
            return _generar_chance(int(modalidad.get("digitos", 4)), registros)

        if modalidad.get("tipo") == "baloto":
            return _generar_baloto(registros)

        return None

    # Caso dinámico por sufijo
    if juego.endswith("_3"):
        return _generar_chance(3, registros)

    if juego.endswith("_4"):
        return _generar_chance(4, registros)

    return None
