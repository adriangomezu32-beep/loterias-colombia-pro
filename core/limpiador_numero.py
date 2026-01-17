# core/limpiador_numero.py

def limpiar_numero_chance(valor, digitos: int):
    """
    Limpia el número del sorteo SIN alterar el orden.
    - Mantiene los dígitos en el orden original
    - Elimina caracteres que no sean números
    - Rellena con ceros a la izquierda si hace falta
    """
    s = "" if valor is None else str(valor)
    s = "".join(c for c in s if c.isdigit())  # NO reordena
    if not s:
        return None
    return s.zfill(digitos)
