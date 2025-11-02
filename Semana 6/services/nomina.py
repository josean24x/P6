from domain.modelos import SolicitudPago, RegistroPago, Empleado
from domain.politicas import PoliticaPago
from ports.repositorios import RepositorioRegistroPago, RepositorioEmpleado
from ports.formateo import FormateadorRecibo

# ----- CASO DE USO (SERVICIO DE NEGOCIO) -----
# Principio S: una responsabilidad (liquidar y emitir recibos).
# Principio D: depende de puertos (abstracciones), no de detalles.
# Ley de Deméter: expone métodos simples sin encadenamientos de objetos.

class ServicioNomina:
    def __init__(
        self,
        repo_recibo: RepositorioRegistroPago,
        repo_empleado: RepositorioEmpleado,
        formateador: FormateadorRecibo
    ) -> None:
        self._repo_recibo = repo_recibo
        self._repo_empleado = repo_empleado
        self._formateador = formateador

    def asegurar_empleado(self, nombre: str) -> Empleado:
        """Obtiene un empleado por nombre o lo crea si no existe."""
        existente = self._repo_empleado.obtener_por_nombre(nombre)
        if existente:
            return existente
        nuevo = Empleado.nuevo(nombre=nombre)
        self._repo_empleado.guardar(nuevo)
        return nuevo

    def liquidar(self, politica: PoliticaPago, solicitud: SolicitudPago) -> RegistroPago:
        """
        Calcula el pago usando la política provista y persiste el registro.
        """
        monto = politica.calcular(
            horas=solicitud.horas,
            monto_ventas=solicitud.monto_ventas,
            salario_base=solicitud.salario_base,
            tasa_comision=solicitud.tasa_comision
        )
        registro = RegistroPago.nuevo(
            empleado=solicitud.empleado,
            monto=monto,
            nombre_politica=politica.nombre
        )
        self._repo_recibo.guardar(registro)
        return registro

    def recibo_texto(self, registro: RegistroPago) -> str:
        """Devuelve el texto del recibo formateado."""
        return self._formateador.a_texto(registro)

    def listar(self) -> list[RegistroPago]:
        """Lista todos los registros de pago."""
        return list(self._repo_recibo.listar_todos())
