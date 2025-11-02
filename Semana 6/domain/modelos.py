from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import uuid

# ----- ENTIDADES DEL DOMINIO -----

@dataclass(frozen=True)
class Empleado:
    id: str
    nombre: str

    @staticmethod
    def nuevo(nombre: str) -> "Empleado":
        """Crea un empleado con un ID único."""
        return Empleado(id=str(uuid.uuid4()), nombre=nombre)

@dataclass(frozen=True)
class SolicitudPago:
    """
    Datos de entrada para calcular el pago de un empleado.
    - horas: horas trabajadas (si aplica).
    - monto_ventas: ventas del periodo (si aplica).
    - salario_base: salario fijo del periodo (si aplica).
    - tasa_comision: fracción [0,1] para cálculo por comisión.
    """
    empleado: Empleado
    horas: float
    monto_ventas: float
    salario_base: float
    tasa_comision: float

@dataclass(frozen=True)
class RegistroPago:
    """
    Resultado del proceso de liquidación.
    - id: identificador único del recibo.
    - empleado_id / empleado_nombre: duplicamos nombre para consulta rápida.
    - monto: monto calculado y aprobado.
    - creado_en: timestamp del registro.
    - nombre_politica: etiqueta de la política aplicada (p.ej., 'Mixto+Bono').
    """
    id: str
    empleado_id: str
    empleado_nombre: str
    monto: float
    creado_en: datetime
    nombre_politica: str

    @staticmethod
    def nuevo(empleado: Empleado, monto: float, nombre_politica: str) -> "RegistroPago":
        return RegistroPago(
            id=str(uuid.uuid4()),
            empleado_id=empleado.id,
            empleado_nombre=empleado.nombre,
            monto=monto,
            creado_en=datetime.now(),
            nombre_politica=nombre_politica
        )
