from ports.formateo import FormateadorRecibo
from domain.modelos import RegistroPago

# Formatea un recibo de pago en texto plano.
class FormateadorTextoSimple(FormateadorRecibo):
    def a_texto(self, registro: RegistroPago) -> str:
        ts = registro.creado_en.strftime("%Y-%m-%d %H:%M:%S")
        monto_str = f"₡{registro.monto:,.2f}"
        return (
            f"[{ts}] Recibo #{registro.id}\n"
            f"Empleado: {registro.empleado_nombre}\n"
            f"Política: {registro.nombre_politica}\n"
            f"Monto:   {monto_str}\n"
            f"---------------------------------------"
        )