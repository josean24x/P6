# Pequeñas utilidades para robustecer entradas de la GUI.

def a_float(valor: str, por_defecto: float = 0.0) -> float:
    try:
        return float(valor)
    except (TypeError, ValueError):
        return por_defecto

def a_tasa(valor: str, por_defecto: float = 0.0) -> float:
    x = a_float(valor, por_defecto)
    # Limita la tasa al rango [0, 1]
    return max(0.0, min(1.0, x))