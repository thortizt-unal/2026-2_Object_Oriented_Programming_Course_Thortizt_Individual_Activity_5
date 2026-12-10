import os
import tkinter as tk
from enum import Enum
from tkinter import filedialog, messagebox, ttk

# MODELO

class TipoCargo(Enum):
    """Cargos posibles de un empleado."""
    DIRECTIVO = "Directivo"
    ESTRATEGICO = "Estratégico"
    OPERATIVO = "Operativo"


class TipoGenero(Enum):
    """Géneros posibles de un empleado."""
    MASCULINO = "Masculino"
    FEMENINO = "Femenino"


class Empleado:
    """Modela un empleado de la empresa."""

    def __init__(self, nombre, apellidos, cargo, genero, salario_dia,
                 dias_trabajados, otros_ingresos, pagos_salud,
                 aporte_pensiones):
        self.nombre = nombre
        self.apellidos = apellidos
        self.cargo = cargo                      # TipoCargo
        self.genero = genero                    # TipoGenero
        self.salario_dia = salario_dia
        self.dias_trabajados = dias_trabajados
        self.otros_ingresos = otros_ingresos
        self.pagos_salud = pagos_salud
        self.aporte_pensiones = aporte_pensiones

    def calcular_salario_mensual(self):
        """Salario = (días * sueldo por día) + otros ingresos
                     - pagos por salud - aporte pensiones."""
        return (self.dias_trabajados * self.salario_dia
                + self.otros_ingresos
                - self.pagos_salud
                - self.aporte_pensiones)


class ListaEmpleados:
    """Almacena los empleados y calcula el total de la nómina."""

    def __init__(self):
        self.empleados = []

    def agregar(self, empleado):
        """Agrega un empleado a la lista."""
        self.empleados.append(empleado)

    def total_nomina(self):
        """Suma de los salarios mensuales de todos los empleados."""
        return sum(e.calcular_salario_mensual() for e in self.empleados)



# VISTA

class VentanaAgregarEmpleado(tk.Toplevel):
    """Cuadro de diálogo modal para ingresar los datos de un empleado."""

    def __init__(self, padre, lista):
        super().__init__(padre)
        self.lista = lista
        self.title("Agregar empleado")
        self.resizable(False, False)
        self.transient(padre)      # Depende de la ventana principal
        self.grab_set()            # Lo hace modal (bloquea las demás ventanas)

        # Variables asociadas a los componentes
        self.nombre = tk.StringVar()
        self.apellidos = tk.StringVar()
        self.genero = tk.StringVar(value=TipoGenero.MASCULINO.value)
        self.salario_dia = tk.StringVar()
        self.dias = tk.IntVar(value=1)
        self.otros = tk.StringVar(value="0")
        self.salud = tk.StringVar(value="0")
        self.pensiones = tk.StringVar(value="0")

        marco = ttk.Frame(self, padding=15)
        marco.pack()

        # Campos de texto (fila, etiqueta, variable)
        campos = [("Nombre:", self.nombre), ("Apellidos:", self.apellidos)]
        for fila, (texto, var) in enumerate(campos):
            ttk.Label(marco, text=texto).grid(row=fila, column=0, sticky="w", pady=3)
            ttk.Entry(marco, textvariable=var, width=25).grid(row=fila, column=1, pady=3)

        # Cargo: lista de selección
        ttk.Label(marco, text="Cargo:").grid(row=2, column=0, sticky="nw", pady=3)
        self.lista_cargo = tk.Listbox(marco, height=3, exportselection=False)
        for cargo in TipoCargo:
            self.lista_cargo.insert(tk.END, cargo.value)
        self.lista_cargo.selection_set(0)
        self.lista_cargo.grid(row=2, column=1, sticky="we", pady=3)

        # Género: botones de opción (solo se puede elegir uno)
        ttk.Label(marco, text="Género:").grid(row=3, column=0, sticky="w", pady=3)
        marco_genero = ttk.Frame(marco)
        marco_genero.grid(row=3, column=1, sticky="w")
        for g in TipoGenero:
            ttk.Radiobutton(marco_genero, text=g.value, value=g.value,
                            variable=self.genero).pack(side="left", padx=5)

        # Salario por día
        ttk.Label(marco, text="Salario por día:").grid(row=4, column=0, sticky="w", pady=3)
        ttk.Entry(marco, textvariable=self.salario_dia, width=25).grid(row=4, column=1, pady=3)

        # Días trabajados: spinner de 1 a 31
        ttk.Label(marco, text="Días trabajados:").grid(row=5, column=0, sticky="w", pady=3)
        tk.Spinbox(marco, from_=1, to=31, textvariable=self.dias,
                   width=5).grid(row=5, column=1, sticky="w", pady=3)

        # Otros valores numéricos
        otros = [("Otros ingresos:", self.otros),
                 ("Pagos por salud:", self.salud),
                 ("Aporte pensiones:", self.pensiones)]
        for i, (texto, var) in enumerate(otros, start=6):
            ttk.Label(marco, text=texto).grid(row=i, column=0, sticky="w", pady=3)
            ttk.Entry(marco, textvariable=var, width=25).grid(row=i, column=1, pady=3)

        # Botones
        botones = ttk.Frame(marco)
        botones.grid(row=9, column=0, columnspan=2, pady=(12, 0))
        ttk.Button(botones, text="Aceptar", command=self.aceptar).pack(side="left", padx=5)
        ttk.Button(botones, text="Cancelar", command=self.destroy).pack(side="left", padx=5)

    def aceptar(self):
        """Valida los datos, crea el empleado y lo agrega a la lista."""
        nombre = self.nombre.get().strip()
        apellidos = self.apellidos.get().strip()
        if not nombre or not apellidos:
            messagebox.showerror("Error", "El nombre y los apellidos son obligatorios.",
                                 parent=self)
            return

        try:
            salario_dia = float(self.salario_dia.get())
            otros = float(self.otros.get())
            salud = float(self.salud.get())
            pensiones = float(self.pensiones.get())
            dias = int(self.dias.get())
        except (ValueError, tk.TclError):
            messagebox.showerror("Error", "Los valores numéricos no son válidos.",
                                 parent=self)
            return

        if not 1 <= dias <= 31:
            messagebox.showerror("Error", "Los días trabajados deben estar entre 1 y 31.",
                                 parent=self)
            return

        cargo = list(TipoCargo)[self.lista_cargo.curselection()[0]]
        genero = TipoGenero(self.genero.get())

        self.lista.agregar(Empleado(nombre, apellidos, cargo, genero, salario_dia,
                                    dias, otros, salud, pensiones))
        messagebox.showinfo("Empleado agregado",
                            f"Se agregó a {nombre} {apellidos}.", parent=self)
        self.destroy()


class VentanaNomina(tk.Toplevel):
    """Muestra en una tabla la nómina de los empleados y el total."""

    def __init__(self, padre, lista):
        super().__init__(padre)
        self.title("Nómina")
        self.geometry("520x320")

        # Tabla: una fila por empleado
        columnas = ("nombre", "apellidos", "sueldo")
        tabla = ttk.Treeview(self, columns=columnas, show="headings")
        for col, titulo in zip(columnas, ("Nombre", "Apellidos", "Sueldo")):
            tabla.heading(col, text=titulo)
            tabla.column(col, width=160, anchor="center")
        for e in lista.empleados:
            tabla.insert("", tk.END, values=(e.nombre, e.apellidos,
                                             f"${e.calcular_salario_mensual():,.2f}"))
        tabla.pack(fill="both", expand=True, padx=10, pady=10)

        # Total de la nómina en la parte inferior
        ttk.Label(self, text=f"Total nómina: ${lista.total_nomina():,.2f}",
                  font=("Arial", 11, "bold")).pack(pady=(0, 10))


class VentanaPrincipal(tk.Tk):
    """Ventana principal con la barra de menús."""

    def __init__(self):
        super().__init__()
        self.title("Nómina de empleados")
        self.geometry("400x200")
        self.lista = ListaEmpleados()

        # Barra de menús con las tres opciones pedidas
        barra = tk.Menu(self)
        barra.add_command(label="Agregar empleado", command=self.agregar_empleado)
        barra.add_command(label="Calcular nómina", command=self.calcular_nomina)
        barra.add_command(label="Guardar archivo", command=self.guardar_archivo)
        self.config(menu=barra)

        ttk.Label(self, text="Sistema de nómina\nUse el menú superior para comenzar.",
                  justify="center", font=("Arial", 12)).pack(expand=True)

    def agregar_empleado(self):
        """Abre el formulario de ingreso de un empleado."""
        VentanaAgregarEmpleado(self, self.lista)

    def calcular_nomina(self):
        """Abre la ventana con la tabla de la nómina."""
        if not self.lista.empleados:
            messagebox.showwarning("Sin datos", "Aún no hay empleados registrados.")
            return
        VentanaNomina(self, self.lista)

    def guardar_archivo(self):
        """Pide una carpeta y genera allí el archivo Nómina.txt."""
        if not self.lista.empleados:
            messagebox.showwarning("Sin datos", "Aún no hay empleados registrados.")
            return
        carpeta = filedialog.askdirectory(title="Seleccione la carpeta de destino")
        if not carpeta:      # El usuario canceló
            return

        ruta = os.path.join(carpeta, "Nómina.txt")
        try:
            with open(ruta, "w", encoding="utf-8") as archivo:
                for e in self.lista.empleados:
                    archivo.write(f"Nombre: {e.nombre}\n")
                    archivo.write(f"Apellidos: {e.apellidos}\n")
                    archivo.write(f"Cargo: {e.cargo.value}\n")
                    archivo.write(f"Género: {e.genero.value}\n")
                    archivo.write(f"Salario por día: {e.salario_dia:,.2f}\n")
                    archivo.write(f"Días trabajados: {e.dias_trabajados}\n")
                    archivo.write(f"Otros ingresos: {e.otros_ingresos:,.2f}\n")
                    archivo.write(f"Pagos por salud: {e.pagos_salud:,.2f}\n")
                    archivo.write(f"Aporte pensiones: {e.aporte_pensiones:,.2f}\n")
                    archivo.write(f"Sueldo mensual: {e.calcular_salario_mensual():,.2f}\n")
                    archivo.write("-" * 40 + "\n")
                archivo.write(f"TOTAL NÓMINA: {self.lista.total_nomina():,.2f}\n")
            messagebox.showinfo("Archivo guardado", f"Archivo generado en:\n{ruta}")
        except OSError as error:
            messagebox.showerror("Error", f"No se pudo guardar el archivo:\n{error}")


# PROGRAMA PRINCIPAL

if __name__ == "__main__":
    VentanaPrincipal().mainloop()