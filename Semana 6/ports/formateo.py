from typing import Protocol
from domain.modelos import RegistroPago

# Abstracción de formateo para emitir una representación de recibo.
class FormateadorRecibo(Protocol):
    def a_texto(self, registro: RegistroPago) -> str: ...