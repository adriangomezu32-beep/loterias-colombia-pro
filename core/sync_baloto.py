# core/sync_baloto.py
from core.actualizador_baloto_oficial import actualizar_baloto_oficial

def sync_baloto(dias: int = 30):
    """
    Por ahora: guarda el último oficial (1 registro).
    Dejamos lista la interfaz para cuando el sitio permita histórico por parámetros.
    """
    out = {"dias": dias, "insertados": 0, "errores": []}

    info = actualizar_baloto_oficial()
    if info.get("errores"):
        out["errores"].extend(info["errores"])
        return out

    # Si llegó baloto o revancha, consideramos 1 inserción (último)
    if info.get("baloto") or info.get("revancha"):
        out["insertados"] = 1

    return out


if __name__ == "__main__":
    import sys
    dias = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    print(sync_baloto(dias))
