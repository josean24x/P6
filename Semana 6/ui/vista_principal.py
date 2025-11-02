import tkinter as tk
from tkinter import ttk, messagebox
from domain.modelos import SolicitudPago
from domain.politicas import (
    PoliticaAsalariado,
    PoliticaComision,
    PoliticaMixta,
    PoliticaConBono,
    PoliticaPago
)
from services.nomina import ServicioNomina
from adapters.repositorio_shelve import RepositorioShelveRegistro, RepositorioShelveEmpleado
from adapters.formateador_texto import FormateadorTextoSimple
from utils.validacion import a_float, a_tasa

# Opciones visibles para el usuario (combobox)
OPCIONES_POLITICA = ("Asalariado", "Comisión", "Mixto")

def construir_politica(nombre: str, usar_bono: bool, umbral_bono: float, monto_bono: float) -> PoliticaPago:
    """Crea la política de pago (y la decora con bono si corresponde)."""
    base: PoliticaPago
    if nombre == "Asalariado":
        base = PoliticaAsalariado()
    elif nombre == "Comisión":
        base = PoliticaComision()
    else:
        base = PoliticaMixta()
    return PoliticaConBono(base, umbral_bono, monto_bono) if usar_bono else base

class VentanaPrincipal(tk.Tk):
    """Interfaz gráfica principal (S: solo UI)."""
    def __init__(self) -> None:
        super().__init__()
        self.title("Nómina SOLID (Tkinter + Shelve)")
        self.geometry("780x580")
        self.resizable(False, False)

        # ----- Servicios (inyectamos adaptadores concretos) -----
        self.servicio = ServicioNomina(
            repo_recibo=RepositorioShelveRegistro(),
            repo_empleado=RepositorioShelveEmpleado(),
            formateador=FormateadorTextoSimple()
        )

        # ----- Construcción de UI -----
        marco = ttk.Frame(self, padding=12)
        marco.pack(fill="both", expand=True)

        # --- Datos del empleado ---
        ttk.Label(marco, text="Nombre del empleado:").grid(row=0, column=0, sticky="w")
        self.ent_nombre = ttk.Entry(marco, width=30)
        self.ent_nombre.grid(row=0, column=1, sticky="w")

        ttk.Label(marco, text="Política de pago:").grid(row=1, column=0, sticky="w")
        self.cmb_politica = ttk.Combobox(marco, values=OPCIONES_POLITICA, state="readonly", width=27)
        self.cmb_politica.set(OPCIONES_POLITICA[0])
        self.cmb_politica.grid(row=1, column=1, sticky="w")

        # --- Parámetros de cálculo ---
        fila = 2
        ttk.Label(marco, text="Horas trabajadas:").grid(row=fila, column=0, sticky="w"); fila += 1
        self.ent_horas = ttk.Entry(marco, width=20); self.ent_horas.insert(0, "0")
        self.ent_horas.grid(row=fila-1, column=1, sticky="w")

        ttk.Label(marco, text="Monto de ventas (₡):").grid(row=fila, column=0, sticky="w"); fila += 1
        self.ent_monto_ventas = ttk.Entry(marco, width=20); self.ent_monto_ventas.insert(0, "0")
        self.ent_monto_ventas.grid(row=fila-1, column=1, sticky="w")

        ttk.Label(marco, text="Salario base (₡):").grid(row=fila, column=0, sticky="w"); fila += 1
        self.ent_salario_base = ttk.Entry(marco, width=20); self.ent_salario_base.insert(0, "0")
        self.ent_salario_base.grid(row=fila-1, column=1, sticky="w")

        ttk.Label(marco, text="Tasa de comisión (0–1):").grid(row=fila, column=0, sticky="w"); fila += 1
        self.ent_tasa_comision = ttk.Entry(marco, width=20); self.ent_tasa_comision.insert(0, "0.03")
        self.ent_tasa_comision.grid(row=fila-1, column=1, sticky="w")

        # --- Bono (decorador opcional) ---
        ttk.Label(marco, text="Bono (opcional): aplicar si el monto ≥ umbral").grid(row=fila, column=0, sticky="w"); fila += 1
        self.var_bono = tk.BooleanVar(value=False)
        chk_bono = ttk.Checkbutton(marco, variable=self.var_bono, text="Activar bono")
        chk_bono.grid(row=fila-1, column=1, sticky="w")

        ttk.Label(marco, text="Umbral bono (₡):").grid(row=fila, column=0, sticky="w"); fila += 1
        self.ent_umbral_bono = ttk.Entry(marco, width=20); self.ent_umbral_bono.insert(0, "100000")
        self.ent_umbral_bono.grid(row=fila-1, column=1, sticky="w")

        ttk.Label(marco, text="Monto bono (₡):").grid(row=fila, column=0, sticky="w"); fila += 1
        self.ent_monto_bono = ttk.Entry(marco, width=20); self.ent_monto_bono.insert(0, "10000")
        self.ent_monto_bono.grid(row=fila-1, column=1, sticky="w")

        # --- Botones de acción ---
        caja_botones = ttk.Frame(marco)
        caja_botones.grid(row=fila, column=0, columnspan=2, pady=10, sticky="w"); fila += 1

        ttk.Button(caja_botones, text="Calcular y Guardar", command=self.accion_calcular).pack(side="left", padx=4)
        ttk.Button(caja_botones, text="Listar recibos", command=self.accion_listar).pack(side="left", padx=4)
        ttk.Button(caja_botones, text="Limpiar", command=self.accion_limpiar).pack(side="left", padx=4)

        # --- Salida (recibo / listado) ---
        self.txt_salida = tk.Text(marco, width=94, height=18)
        self.txt_salida.grid(row=fila, column=0, columnspan=2, pady=8)

        # Pequeños ajustes visuales monospace en entradas/combos
        for hijo in marco.winfo_children():
            if isinstance(hijo, ttk.Entry) or isinstance(hijo, ttk.Combobox):
                hijo.configure(font=("Consolas", 10))

    # ---- Acciones de la UI ----

    def accion_limpiar(self) -> None:
        self.txt_salida.delete("1.0", tk.END)

    def accion_listar(self) -> None:
        self.accion_limpiar()
        registros = self.servicio.listar()
        if not registros:
            self.txt_salida.insert(tk.END, "No hay recibos guardados.\n")
            return
        for r in registros:
            self.txt_salida.insert(tk.END, self.servicio.recibo_texto(r) + "\n")

    def accion_calcular(self) -> None:
        nombre = self.ent_nombre.get().strip()
        if not nombre:
            messagebox.showerror("Error", "Ingrese el nombre del empleado.")
            return

        nombre_politica = self.cmb_politica.get()
        horas = a_float(self.ent_horas.get(), 0.0)
        monto_ventas = a_float(self.ent_monto_ventas.get(), 0.0)
        salario_base = a_float(self.ent_salario_base.get(), 0.0)
        tasa_comision = a_tasa(self.ent_tasa_comision.get(), 0.0)

        usar_bono = self.var_bono.get()
        umbral_bono = a_float(self.ent_umbral_bono.get(), 0.0)
        monto_bono = a_float(self.ent_monto_bono.get(), 0.0)

        empleado = self.servicio.asegurar_empleado(nombre)
        solicitud = SolicitudPago(
            empleado=empleado,
            horas=horas,
            monto_ventas=monto_ventas,
            salario_base=salario_base,
            tasa_comision=tasa_comision
        )

        politica = construir_politica(nombre_politica, usar_bono, umbral_bono, monto_bono)
        registro = self.servicio.liquidar(politica, solicitud)

        self.accion_limpiar()
        self.txt_salida.insert(tk.END, self.servicio.recibo_texto(registro) + "\n")
        messagebox.showinfo("OK", "Recibo calculado y guardado.")

def ejecutar_app() -> None:
    app = VentanaPrincipal()
    app.mainloop()
