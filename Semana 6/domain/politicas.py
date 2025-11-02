from abc import ABC, abstractmethod
from dataclasses import dataclass

# ----- POLÍTICAS DE CÁLCULO -----
# Principio O: se puede agregar una nueva política sin modificar las existentes.
# Principio L: todas cumplen el mismo contrato 'calcular(...) -> float'.

class PoliticaPago(ABC):
    @property
    @abstractmethod
    def nombre(self) -> str: ...
    @abstractmethod
    def calcular(self, horas: float, monto_ventas: float, salario_base: float, tasa_comision: float) -> float: ...

@dataclass(frozen=True)
class PoliticaAsalariado(PoliticaPago):
    """Pago solo por salario base."""
    def calcular(self, horas: float, monto_ventas: float, salario_base: float, tasa_comision: float) -> float:
        return max(0.0, salario_base)
    @property
    def nombre(self) -> str:
        return "Asalariado"

@dataclass(frozen=True)
class PoliticaComision(PoliticaPago):
    """Pago solo por comisión sobre ventas."""
    def calcular(self, horas: float, monto_ventas: float, salario_base: float, tasa_comision: float) -> float:
        tasa = max(0.0, tasa_comision)
        return max(0.0, monto_ventas * tasa)
    @property
    def nombre(self) -> str:
        return "Comisión"

@dataclass(frozen=True)
class PoliticaMixta(PoliticaPago):
    """Pago por salario base + comisión."""
    def calcular(self, horas: float, monto_ventas: float, salario_base: float, tasa_comision: float) -> float:
        tasa = max(0.0, tasa_comision)
        return max(0.0, salario_base) + max(0.0, monto_ventas * tasa)
    @property
    def nombre(self) -> str:
        return "Mixto"

# Decorador para añadir BONO sin modificar la política base (OCP)
@dataclass(frozen=True)
class PoliticaConBono(PoliticaPago):
    base: PoliticaPago
    umbral_bono: float
    monto_bono: float
    def calcular(self, horas: float, monto_ventas: float, salario_base: float, tasa_comision: float) -> float:
        monto = self.base.calcular(horas, monto_ventas, salario_base, tasa_comision)
        return monto + (self.monto_bono if monto >= self.umbral_bono else 0.0)
    @property
    def nombre(self) -> str:
        return f"{self.base.nombre}+Bono"
