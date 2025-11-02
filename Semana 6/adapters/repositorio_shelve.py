import shelve
from pathlib import Path
from typing import Iterable
from domain.modelos import RegistroPago, Empleado
from ports.repositorios import RepositorioRegistroPago, RepositorioEmpleado

# ----- ADAPTADORES A 'shelve' -----
# Persisten los datos cumpliendo las abstracciones (puertos).

RUTA_DATOS = Path("./datos")
RUTA_DATOS.mkdir(exist_ok=True)
DB_RECIBOS = str(RUTA_DATOS / "recibos.db")
DB_EMPLEADOS = str(RUTA_DATOS / "empleados.db")

class RepositorioShelveRegistro(RepositorioRegistroPago):
    def guardar(self, registro: RegistroPago) -> None:
        # 'shelve' almacena el objeto serializado con su ID como llave.
        with shelve.open(DB_RECIBOS) as db:
            db[registro.id] = registro

    def listar_todos(self) -> Iterable[RegistroPago]:
        with shelve.open(DB_RECIBOS) as db:
            return list(db.values())

class RepositorioShelveEmpleado(RepositorioEmpleado):
    def guardar(self, empleado: Empleado) -> None:
        # Indexar por nombre en minúsculas para búsquedas simples.
        with shelve.open(DB_EMPLEADOS) as db:
            db[empleado.nombre.lower()] = empleado

    def obtener_por_nombre(self, nombre: str) -> Empleado | None:
        with shelve.open(DB_EMPLEADOS) as db:
            return db.get(nombre.lower(), None)
