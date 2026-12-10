
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, simpledialog, ttk

FORMATO_FECHA = "%d/%m/%Y"


def leer_fecha(texto):
    """Convierte un texto dd/mm/aaaa en datetime. Retorna None si es inválido."""
    try:
        return datetime.strptime(texto.strip(), FORMATO_FECHA)
    except ValueError:
        return None


# MODELO

class Huesped:
    """Persona que se aloja en una habitación."""

    def __init__(self, nombres, apellidos, documento, fecha_ingreso):
        self.nombres = nombres
        self.apellidos = apellidos
        self.documento = documento
        self.fecha_ingreso = fecha_ingreso      # datetime


class Habitacion:
    """Habitación del hotel que puede ser ocupada y desocupada."""

    def __init__(self, numero, precio_dia):
        self.numero = numero
        self.precio_dia = precio_dia
        self.huesped = None                     # None = disponible

    @property
    def disponible(self):
        return self.huesped is None

    def ocupar(self, huesped):
        """Asigna un huésped a la habitación."""
        self.huesped = huesped

    def desocupar(self):
        """Deja la habitación disponible."""
        self.huesped = None


class Hotel:
    """Conjunto de diez habitaciones."""

    def __init__(self):
        # Habitaciones 1-5 a 120.000 y 6-10 a 160.000
        self.habitaciones = [
            Habitacion(n, 120000 if n <= 5 else 160000) for n in range(1, 11)
        ]

    def buscar(self, numero):
        """Retorna la habitación con ese número o None si no existe."""
        for h in self.habitaciones:
            if h.numero == numero:
                return h
        return None


# ----------------------------------------------------------------------
# VISTA
# ----------------------------------------------------------------------
class VentanaHabitaciones(tk.Toplevel):
    """Muestra las habitaciones (en cuadrícula) y permite elegir una."""

    def __init__(self, padre, hotel):
        super().__init__(padre)
        self.hotel = hotel
        self.title("Habitaciones del hotel")
        self.resizable(False, False)

        ttk.Label(self, text="Seleccione la habitación a ocupar",
                  font=("Arial", 11, "bold")).pack(pady=10)

        # Cuadrícula de 2 filas x 5 columnas, una celda por habitación
        cuadricula = ttk.Frame(self, padding=10)
        cuadricula.pack()
        for i, hab in enumerate(hotel.habitaciones):
            estado = "Disponible" if hab.disponible else "No disponible"
            texto = f"Habitación {hab.numero}\n${hab.precio_dia:,.0f}\n{estado}"
            tk.Button(cuadricula, text=texto, width=15, height=4,
                      bg="#c8f0c8" if hab.disponible else "#f0c8c8",
                      command=lambda h=hab: self.seleccionar(h)
                      ).grid(row=i // 5, column=i % 5, padx=4, pady=4)

        ttk.Button(self, text="Cerrar", command=self.destroy).pack(pady=(0, 10))

    def seleccionar(self, habitacion):
        """Si la habitación está libre abre el registro; si no, muestra error."""
        if not habitacion.disponible:
            messagebox.showerror("Error", f"La habitación {habitacion.numero} "
                                 "no está disponible.", parent=self)
            return
        VentanaIngreso(self, habitacion)


class VentanaIngreso(tk.Toplevel):
    """Formulario para registrar el ingreso de un huésped."""

    def __init__(self, padre, habitacion):
        super().__init__(padre)
        self.habitacion = habitacion
        self.title(f"Ingreso - Habitación {habitacion.numero}")
        self.resizable(False, False)
        self.grab_set()

        self.fecha = tk.StringVar(value=datetime.now().strftime(FORMATO_FECHA))
        self.nombres = tk.StringVar()
        self.apellidos = tk.StringVar()
        self.documento = tk.StringVar()

        marco = ttk.Frame(self, padding=15)
        marco.pack()
        campos = [("Fecha de ingreso (dd/mm/aaaa):", self.fecha),
                  ("Nombres:", self.nombres),
                  ("Apellidos:", self.apellidos),
                  ("Documento de identidad:", self.documento)]
        for fila, (texto, var) in enumerate(campos):
            ttk.Label(marco, text=texto).grid(row=fila, column=0, sticky="w", pady=4)
            ttk.Entry(marco, textvariable=var, width=22).grid(row=fila, column=1, pady=4)

        ttk.Button(marco, text="Registrar", command=self.registrar
                   ).grid(row=4, column=0, columnspan=2, pady=(10, 0))

    def registrar(self):
        """Valida los campos obligatorios y registra al huésped."""
        nombres = self.nombres.get().strip()
        apellidos = self.apellidos.get().strip()
        documento = self.documento.get().strip()
        fecha = leer_fecha(self.fecha.get())

        if not nombres or not apellidos or not documento:
            messagebox.showerror("Error", "Todos los campos son obligatorios.", parent=self)
            return
        if not documento.isdigit():
            messagebox.showerror("Error", "El documento debe ser numérico.", parent=self)
            return
        if fecha is None:
            messagebox.showerror("Error", "Fecha inválida. Use dd/mm/aaaa.", parent=self)
            return

        self.habitacion.ocupar(Huesped(nombres, apellidos, int(documento), fecha))
        messagebox.showinfo("Registro exitoso",
                            f"{nombres} {apellidos} fue registrado en la "
                            f"habitación {self.habitacion.numero}.", parent=self)
        self.destroy()


class VentanaSalida(tk.Toplevel):
    """Registra la salida de un huésped y calcula el valor a pagar."""

    def __init__(self, padre, habitacion):
        super().__init__(padre)
        self.habitacion = habitacion
        self.dias = 0
        self.title(f"Salida - Habitación {habitacion.numero}")
        self.resizable(False, False)
        self.grab_set()

        self.fecha_salida = tk.StringVar()
        h = habitacion.huesped

        marco = ttk.Frame(self, padding=15)
        marco.pack()
        ttk.Label(marco, text=f"Habitación: {habitacion.numero}",
                  font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=2, pady=4)
        ttk.Label(marco, text=f"Huésped: {h.nombres} {h.apellidos}"
                  ).grid(row=1, column=0, columnspan=2, pady=2)
        ttk.Label(marco, text=f"Fecha de ingreso: {h.fecha_ingreso.strftime(FORMATO_FECHA)}"
                  ).grid(row=2, column=0, columnspan=2, pady=2)

        ttk.Label(marco, text="Fecha de salida (dd/mm/aaaa):"
                  ).grid(row=3, column=0, sticky="w", pady=6)
        ttk.Entry(marco, textvariable=self.fecha_salida, width=14
                  ).grid(row=3, column=1, pady=6)

        # Los botones se habilitan en orden: validar -> calcular -> registrar
        self.btn_validar = ttk.Button(marco, text="Validar fecha", command=self.validar_fecha)
        self.btn_validar.grid(row=4, column=0, columnspan=2, pady=3)
        self.btn_calcular = ttk.Button(marco, text="Calcular total", state="disabled",
                                       command=self.calcular_total)
        self.btn_calcular.grid(row=5, column=0, columnspan=2, pady=3)

        self.lbl_dias = ttk.Label(marco, text="Días de alojamiento: -")
        self.lbl_dias.grid(row=6, column=0, columnspan=2, pady=2)
        self.lbl_total = ttk.Label(marco, text="Total a pagar: -", font=("Arial", 11, "bold"))
        self.lbl_total.grid(row=7, column=0, columnspan=2, pady=2)

        self.btn_registrar = ttk.Button(marco, text="Registrar salida", state="disabled",
                                        command=self.registrar_salida)
        self.btn_registrar.grid(row=8, column=0, columnspan=2, pady=(10, 0))

    def validar_fecha(self):
        """La fecha de salida debe ser mayor a la de ingreso."""
        fecha = leer_fecha(self.fecha_salida.get())
        if fecha is None:
            messagebox.showerror("Error", "Fecha inválida. Use dd/mm/aaaa.", parent=self)
            return
        if fecha <= self.habitacion.huesped.fecha_ingreso:
            messagebox.showerror("Error", "La fecha de salida debe ser mayor a la "
                                 "fecha de ingreso.", parent=self)
            return
        self.dias = (fecha - self.habitacion.huesped.fecha_ingreso).days
        self.btn_calcular.config(state="normal")
        messagebox.showinfo("Fecha válida", "Ya puede calcular el total.", parent=self)

    def calcular_total(self):
        """Muestra los días de alojamiento y el total a pagar."""
        total = self.dias * self.habitacion.precio_dia
        self.lbl_dias.config(text=f"Días de alojamiento: {self.dias}")
        self.lbl_total.config(text=f"Total a pagar: ${total:,.0f}")
        self.btn_registrar.config(state="normal")

    def registrar_salida(self):
        """Deja la habitación disponible."""
        self.habitacion.desocupar()
        messagebox.showinfo("Salida registrada",
                            f"La habitación {self.habitacion.numero} quedó disponible.",
                            parent=self)
        self.destroy()


class VentanaPrincipal(tk.Tk):
    """Ventana principal con el menú del hotel."""

    def __init__(self):
        super().__init__()
        self.title("Hotel")
        self.geometry("380x200")
        self.hotel = Hotel()

        barra = tk.Menu(self)
        barra.add_command(label="Consultar habitaciones", command=self.consultar)
        barra.add_command(label="Salida de huéspedes", command=self.salida)
        self.config(menu=barra)

        ttk.Label(self, text="Gestión del hotel\nUse el menú superior para comenzar.",
                  justify="center", font=("Arial", 12)).pack(expand=True)

    def consultar(self):
        """Abre la ventana con las habitaciones."""
        VentanaHabitaciones(self, self.hotel)

    def salida(self):
        """Pide el número de habitación y abre la ventana de salida."""
        texto = simpledialog.askstring("Salida de huéspedes",
                                       "Número de habitación a entregar:", parent=self)
        if texto is None:       # Canceló
            return
        if not texto.strip().isdigit():
            messagebox.showerror("Error", "Debe ingresar un número válido.")
            return
        habitacion = self.hotel.buscar(int(texto))
        if habitacion is None:
            messagebox.showerror("Error", "La habitación no existe (1 a 10).")
        elif habitacion.disponible:
            messagebox.showerror("Error", "La habitación no está ocupada.")
        else:
            VentanaSalida(self, habitacion)



# PROGRAMA PRINCIPAL

if __name__ == "__main__":
    VentanaPrincipal().mainloop()