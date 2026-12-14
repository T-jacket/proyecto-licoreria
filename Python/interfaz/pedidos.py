
import customtkinter as ctk
from tkinter import ttk, messagebox

from database.pedidos import (
    obtener_pedidos,
    obtener_detalles_pedido,
    recibir_pedido
)


class PantallaPedidos(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.pedido_seleccionado = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.grid_rowconfigure(4, weight=1)

        self.crear_encabezado()
        self.crear_tabla_pedidos()
        self.crear_detalles()
        self.cargar_pedidos()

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
            text="Gestión de pedidos",
            font=("Arial", 27, "bold")
        )
        titulo.grid(row=0, column=0, sticky="w")

        boton_actualizar = ctk.CTkButton(
            encabezado,
            text="Actualizar",
            width=110,
            command=self.cargar_pedidos
        )
        boton_actualizar.grid(row=0, column=1, padx=5)

        self.boton_recibir = ctk.CTkButton(
            encabezado,
            text="Recibir pedido",
            width=130,
            fg_color="#187A45",
            hover_color="#126338",
            command=self.confirmar_recepcion,
            state="disabled"
        )
        self.boton_recibir.grid(row=0, column=2, padx=5)

    def crear_tabla_pedidos(self):

        etiqueta = ctk.CTkLabel(
            self,
            text="Pedidos registrados",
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
            "id_pedido",
            "id_proveedor",
            "fecha_pedido",
            "estado"
        )

        self.tabla_pedidos = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            height=7
        )

        self.tabla_pedidos.heading(
            "id_pedido",
            text="ID pedido"
        )
        self.tabla_pedidos.heading(
            "id_proveedor",
            text="ID proveedor"
        )
        self.tabla_pedidos.heading(
            "fecha_pedido",
            text="Fecha"
        )
        self.tabla_pedidos.heading(
            "estado",
            text="Estado"
        )

        self.tabla_pedidos.column(
            "id_pedido",
            width=100,
            anchor="center"
        )
        self.tabla_pedidos.column(
            "id_proveedor",
            width=120,
            anchor="center"
        )
        self.tabla_pedidos.column(
            "fecha_pedido",
            width=180,
            anchor="center"
        )
        self.tabla_pedidos.column(
            "estado",
            width=150,
            anchor="center"
        )

        barra = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self.tabla_pedidos.yview
        )

        self.tabla_pedidos.configure(
            yscrollcommand=barra.set
        )

        self.tabla_pedidos.grid(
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

        self.tabla_pedidos.bind(
            "<<TreeviewSelect>>",
            self.seleccionar_pedido
        )

    def crear_detalles(self):

        etiqueta = ctk.CTkLabel(
            self,
            text="Productos del pedido seleccionado",
            font=("Arial", 17, "bold")
        )
        etiqueta.grid(
            row=3,
            column=0,
            sticky="w",
            pady=(0, 8)
        )

        contenedor = ctk.CTkFrame(self)
        contenedor.grid(
            row=4,
            column=0,
            sticky="nsew"
        )

        contenedor.grid_columnconfigure(0, weight=1)
        contenedor.grid_rowconfigure(0, weight=1)

        columnas = (
            "id_producto",
            "nombre_producto",
            "cantidad",
            "costo_unitario"
        )

        self.tabla_detalles = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            height=5
        )

        self.tabla_detalles.heading(
            "id_producto",
            text="ID producto"
        )
        self.tabla_detalles.heading(
            "nombre_producto",
            text="Producto"
        )
        self.tabla_detalles.heading(
            "cantidad",
            text="Cantidad"
        )
        self.tabla_detalles.heading(
            "costo_unitario",
            text="Costo unitario"
        )

        self.tabla_detalles.column(
            "id_producto",
            width=100,
            anchor="center"
        )
        self.tabla_detalles.column(
            "nombre_producto",
            width=350,
            anchor="w"
        )
        self.tabla_detalles.column(
            "cantidad",
            width=100,
            anchor="center"
        )
        self.tabla_detalles.column(
            "costo_unitario",
            width=140,
            anchor="center"
        )

        barra = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self.tabla_detalles.yview
        )

        self.tabla_detalles.configure(
            yscrollcommand=barra.set
        )

        self.tabla_detalles.grid(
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

    def cargar_pedidos(self):

        self.limpiar_tabla_pedidos()
        self.limpiar_tabla_detalles()

        self.pedido_seleccionado = None
        self.boton_recibir.configure(state="disabled")

        try:
            pedidos = obtener_pedidos()

            if pedidos is None:
                messagebox.showerror(
                    "Error",
                    "No fue posible consultar los pedidos."
                )
                return

            for pedido in pedidos:

                self.tabla_pedidos.insert(
                    "",
                    "end",
                    values=(
                        pedido.get("id_pedido", ""),
                        pedido.get("id_proveedor", ""),
                        pedido.get("fecha_pedido", ""),
                        pedido.get("estado", "")
                    )
                )

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"No fue posible cargar los pedidos:\n{error}"
            )

    def seleccionar_pedido(self, evento=None):

        seleccion = self.tabla_pedidos.selection()

        self.limpiar_tabla_detalles()

        if not seleccion:
            self.pedido_seleccionado = None
            self.boton_recibir.configure(state="disabled")
            return

        valores = self.tabla_pedidos.item(
            seleccion[0],
            "values"
        )

        id_pedido = int(valores[0])
        estado = str(valores[3]).strip().lower()

        self.pedido_seleccionado = id_pedido

        if estado == "pendiente":
            self.boton_recibir.configure(state="normal")
        else:
            self.boton_recibir.configure(state="disabled")

        try:
            detalles = obtener_detalles_pedido(id_pedido)

            if detalles is None:
                messagebox.showerror(
                    "Error",
                    "No fue posible consultar los detalles del pedido."
                )
                return

            for detalle in detalles:

                costo = detalle.get("costo_unitario", 0)

                self.tabla_detalles.insert(
                    "",
                    "end",
                    values=(
                        detalle.get("id_producto", ""),
                        detalle.get("nombre_producto", ""),
                        detalle.get("cantidad", ""),
                        f"${float(costo):,.2f}"
                    )
                )

            if not detalles:
                messagebox.showinfo(
                    "Información",
                    "Este pedido no tiene productos registrados."
                )

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"No fue posible cargar los detalles:\n{error}"
            )

    def confirmar_recepcion(self):

        if self.pedido_seleccionado is None:
            messagebox.showwarning(
                "Atención",
                "Selecciona un pedido primero."
            )
            return

        id_pedido = self.pedido_seleccionado

        confirmar = messagebox.askyesno(
            "Confirmar recepción",
            f"¿Deseas recibir el pedido #{id_pedido}?\n\n"
            "Esta operación cambiará su estado y aumentará "
            "las existencias del inventario.\n\n"
            "Esta acción no debe repetirse."
        )

        if not confirmar:
            return

        resultado = recibir_pedido(id_pedido)

        if resultado:
            messagebox.showinfo(
                "Recepción completada",
                f"El pedido #{id_pedido} fue recibido correctamente."
            )
            self.cargar_pedidos()

        else:
            messagebox.showerror(
                "Error",
                "No fue posible recibir el pedido.\n\n"
                "Comprueba que siga pendiente y que no haya sido "
                "recibido anteriormente."
            )

    def limpiar_tabla_pedidos(self):

        for elemento in self.tabla_pedidos.get_children():
            self.tabla_pedidos.delete(elemento)

    def limpiar_tabla_detalles(self):

        for elemento in self.tabla_detalles.get_children():
            self.tabla_detalles.delete(elemento)
