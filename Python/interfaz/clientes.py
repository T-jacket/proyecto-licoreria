
import customtkinter as ctk
from tkinter import ttk, messagebox

from database.clientes import obtener_clientes, obtener_cliente


class PantallaClientes(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.cliente_seleccionado = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.crear_encabezado()
        self.crear_tabla()
        self.crear_detalles()
        self.cargar_clientes()

    def crear_encabezado(self):

        encabezado = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )
        encabezado.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(5, 15)
        )

        encabezado.grid_columnconfigure(0, weight=1)

        titulo = ctk.CTkLabel(
            encabezado,
            text="Gestión de clientes",
            font=("Arial", 27, "bold")
        )
        titulo.grid(row=0, column=0, sticky="w")

        boton_actualizar = ctk.CTkButton(
            encabezado,
            text="Actualizar",
            width=110,
            command=self.cargar_clientes
        )
        boton_actualizar.grid(row=0, column=1, padx=5)

    def crear_tabla(self):

        etiqueta = ctk.CTkLabel(
            self,
            text="Clientes registrados",
            font=("Arial", 17, "bold")
        )
        etiqueta.grid(
            row=1,
            column=0,
            sticky="w",
            pady=(5, 8)
        )

        contenedor = ctk.CTkFrame(self)
        contenedor.grid(
            row=2,
            column=0,
            sticky="nsew",
            pady=(0, 15)
        )

        contenedor.grid_columnconfigure(0, weight=1)
        contenedor.grid_rowconfigure(0, weight=1)

        columnas = (
            "id_cliente",
            "nombre",
            "telefono",
            "correo",
            "activo"
        )

        self.tabla_clientes = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            height=10
        )

        encabezados = {
            "id_cliente": "ID",
            "nombre": "Nombre",
            "telefono": "Teléfono",
            "correo": "Correo electrónico",
            "activo": "Estado"
        }

        for columna, texto in encabezados.items():
            self.tabla_clientes.heading(
                columna,
                text=texto
            )

        self.tabla_clientes.column(
            "id_cliente",
            width=60,
            anchor="center"
        )
        self.tabla_clientes.column(
            "nombre",
            width=190,
            anchor="w"
        )
        self.tabla_clientes.column(
            "telefono",
            width=130,
            anchor="center"
        )
        self.tabla_clientes.column(
            "correo",
            width=220,
            anchor="w"
        )
        self.tabla_clientes.column(
            "activo",
            width=100,
            anchor="center"
        )

        barra = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self.tabla_clientes.yview
        )

        self.tabla_clientes.configure(
            yscrollcommand=barra.set
        )

        self.tabla_clientes.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(10, 0),
            pady=10
        )

        barra.grid(
            row=0,
            column=1,
            sticky="ns",
            padx=(0, 10),
            pady=10
        )

        self.tabla_clientes.bind(
            "<<TreeviewSelect>>",
            self.seleccionar_cliente
        )

    def crear_detalles(self):

        self.panel_detalles = ctk.CTkFrame(
            self,
            corner_radius=10
        )
        self.panel_detalles.grid(
            row=3,
            column=0,
            sticky="ew"
        )

        self.panel_detalles.grid_columnconfigure(0, weight=1)

        titulo = ctk.CTkLabel(
            self.panel_detalles,
            text="Información del cliente seleccionado",
            font=("Arial", 17, "bold")
        )
        titulo.grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=(12, 8)
        )

        self.etiqueta_detalles = ctk.CTkLabel(
            self.panel_detalles,
            text="Selecciona un cliente de la tabla para consultar su información.",
            font=("Arial", 13),
            text_color="gray",
            justify="left"
        )
        self.etiqueta_detalles.grid(
            row=1,
            column=0,
            sticky="w",
            padx=15,
            pady=(0, 15)
        )

    def cargar_clientes(self):

        self.limpiar_tabla()

        self.cliente_seleccionado = None

        self.etiqueta_detalles.configure(
            text="Selecciona un cliente de la tabla para consultar su información."
        )

        try:
            clientes = obtener_clientes()

            if clientes is None:
                messagebox.showerror(
                    "Error",
                    "No fue posible consultar los clientes."
                )
                return

            for cliente in clientes:

                estado = (
                    "Activo"
                    if cliente.get("activo")
                    else "Inactivo"
                )

                self.tabla_clientes.insert(
                    "",
                    "end",
                    values=(
                        cliente.get("id_cliente", ""),
                        cliente.get("nombre", ""),
                        cliente.get("telefono") or "No registrado",
                        cliente.get("correo") or "No registrado",
                        estado
                    )
                )

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"No fue posible cargar los clientes:\n{error}"
            )

    def seleccionar_cliente(self, evento=None):

        seleccion = self.tabla_clientes.selection()

        if not seleccion:
            return

        valores = self.tabla_clientes.item(
            seleccion[0],
            "values"
        )

        id_cliente = int(valores[0])

        self.cliente_seleccionado = id_cliente

        try:
            cliente = obtener_cliente(id_cliente)

            if not cliente:
                messagebox.showwarning(
                    "Información",
                    "No se encontró el cliente seleccionado."
                )
                return

            estado = (
                "Activo"
                if cliente.get("activo")
                else "Inactivo"
            )

            telefono = cliente.get("telefono") or "No registrado"
            correo = cliente.get("correo") or "No registrado"
            fecha = cliente.get("fecha_registro") or "No registrada"

            informacion = (
                f"ID: {cliente.get('id_cliente')}\n"
                f"Nombre: {cliente.get('nombre')}\n"
                f"Teléfono: {telefono}\n"
                f"Correo: {correo}\n"
                f"Fecha de registro: {fecha}\n"
                f"Estado: {estado}"
            )

            self.etiqueta_detalles.configure(
                text=informacion,
                text_color=("gray10", "gray90")
            )

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"No fue posible consultar el cliente:\n{error}"
            )

    def limpiar_tabla(self):

        for elemento in self.tabla_clientes.get_children():
            self.tabla_clientes.delete(elemento)
