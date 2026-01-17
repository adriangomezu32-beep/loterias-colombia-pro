# core/analisis_baloto.py

from collections import Counter


def analizar_baloto(juego, numero_ingresado, registros):
    """
    Analiza Baloto y Baloto Revancha
    Formato: 1,2,3,4,5-6
    """

    salida = [f"🎰 Análisis: {juego.upper()}"]

    try:
        nums_usr, sb_usr = numero_ingresado.split("-")
        nums_usr = set(map(int, nums_usr.split(",")))
        sb_usr = int(sb_usr)
    except:
        return "❌ Formato inválido. Usa: 1,2,3,4,5-6"

    coincidencias = []
    superbalotas = []

    for r in registros:
        try:
            nums, sb = r["numero"].split("-")
            nums = set(map(int, nums.split(",")))
            sb = int(sb)

            aciertos = len(nums_usr & nums)
            if aciertos > 0:
                coincidencias.append(aciertos)

            superbalotas.append(sb)
        except:
            continue

    if not coincidencias:
        salida.append("\n❌ No hubo coincidencias históricas")
    else:
        salida.append("\n🎯 Coincidencias históricas:")
        for k, v in Counter(coincidencias).most_common():
            salida.append(f" - {k} aciertos → {v} veces")

    salida.append("\n🎱 Superbalotas más frecuentes:")
    for sb, v in Counter(superbalotas).most_common(5):
        salida.append(f" - {sb} → {v} veces")

    salida.append("\n🔮 Recomendación:")
    salida.append(" - Mezcla números frecuentes y poco frecuentes")
    salida.append(" - Evita secuencias y patrones simples")

    return "\n".join(salida)
