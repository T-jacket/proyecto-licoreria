
import customtkinter as ctk
from tkinter import ttk, messagebox

from database.ventas import (
    obtener_productos_venta,
    registrar_venta
)
from database.clientes import obtener_clientes
from database.empleados import obtener_empleados


class PantallaVentas(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.productos = []
        self.clientes = []
        self.empleados = []
        self.carrito = {}

        self.mapa_productos = {}
        self.mapa_clientes = {}
        self.mapa_empleados = {}

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.crear_encabezado()
        self.crear_seleccion()
        self.crear_carrito()

        self.cargar_datos()

    def crear_encabezado(self):

        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.grid(row=0, column=0, sticky="ew", pady=(10, 20))

        titulo = ctk.CTkLabel(
            encabezado,
            text="Registro de ventas",
            font=("Arial", 27, "bold")
        )
        titulo.pack(side="left")

    def crear_seleccion(self):

        contenedor = ctk.CTkFrame(self, corner_radius=10)
        contenedor.grid(row=1, column=0, sticky="ew", pady=(0, 15))

        contenedor.grid_columnconfigure((0, 1), weight=1)

        # Cliente
        ctk.CTkLabel(
            contenedor,
            text="Cliente",
            font=("Arial", 13, "bold")
        ).grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        self.combo_cliente = ctk.CTkComboBox(
            contenedor,
            values=["Venta anónima"],
            state="readonly"
        )
        self.combo_cliente.grid(
            row=1, column=0, padx=15, pady=(0, 15), sticky="ew"
        )

        # Empleado
        ctk.CTkLabel(
            contenedor,
            text="Empleado responsable",
            font=("Arial", 13, "bold")
        ).grid(row=0, column=1, padx=15, pady=(15, 5), sticky="w")

        self.combo_empleado = ctk.CTkComboBox(
            contenedor,
            values=["Cargando..."],
            state="readonly"
        )
        self.combo_empleado.grid(
            row=1, column=1, padx=15, pady=(0, 15), sticky="ew"
        )

        # Producto
        ctk.CTkLabel(
            contenedor,
            text="Producto",
            font=("Arial", 13, "bold")
        ).grid(row=2, column=0, padx=15, pady=(5, 5), sticky="w")

        self.combo_producto = ctk.CTkComboBox(
            contenedor,
            values=["Cargando..."],
            state="readonly"
        )
        self.combo_producto.grid(
            row=3, column=0, padx=15, pady=(0, 15), sticky="ew"
        )

        # Cantidad
        ctk.CTkLabel(
            contenedor,
            text="Cantidad",
            font=("Arial", 13, "bold")
        ).grid(row=2, column=1, padx=15, pady=(5, 5), sticky="w")

        self.entrada_cantidad = ctk.CTkEntry(
            contenedor,
            placeholder_text="Ejemplo: 2"
        )
        self.entrada_cantidad.grid(
            row=3, column=1, padx=15, pady=(0, 15), sticky="ew"
        )
        self.entrada_cantidad.insert(0, "1")

        boton_agregar = ctk.CTkButton(
            contenedor,
            text="Agregar al carrito",
            command=self.agregar_producto
        )
        boton_agregar.grid(
            row=4, column=0, columnspan=2,
            padx=15, pady=(0, 15), sticky="ew"
        )

    def crear_carrito(self):

        contenedor = ctk.CTkFrame(self, corner_radius=10)
        contenedor.grid(row=2, column=0, sticky="nsew")

        contenedor.grid_columnconfigure(0, weight=1)
        contenedor.grid_rowconfigure(0, weight=1)

        columnas = (
            "id",
            "producto",
            "cantidad",
            "precio",
            "subtotal"
        )

        estilo = ttk.Style()
        estilo.theme_use("default")

        estilo.configure(
            "Treeview",
            background="#242424",
            foreground="white",
            fieldbackground="#242424",
            rowheight=32,
            font=("Arial", 11)
        )

        estilo.configure(
            "Treeview.Heading",
            background="#343638",
            foreground="white",
            font=("Arial", 11, "bold")
        )

        self.tabla = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            height=8
        )

        encabezados = {
            "id": "ID",
            "producto": "Producto",
            "cantidad": "Cantidad",
            "precio": "Precio unitario",
            "subtotal": "Subtotal"
        }

        anchos = {
            "id": 50,
            "producto": 300,
            "cantidad": 90,
            "precio": 130,
            "subtotal": 130
        }

        for columna in columnas:
            self.tabla.heading(columna, text=encabezados[columna])
            self.tabla.column(
                columna,
                width=anchos[columna],
                anchor="center"
            )

        self.tabla.grid(
            row=0, column=0, sticky="nsew",
            padx=10, pady=10
        )

        # Controles inferiores
        inferior = ctk.CTkFrame(
            contenedor,
            fg_color="transparent"
        )
        inferior.grid(
            row=1, column=0, sticky="ew",
            padx=15, pady=(0, 15)
        )

        inferior.grid_columnconfigure(0, weight=1)

        self.etiqueta_total = ctk.CTkLabel(
            inferior,
            text="TOTAL: $0.00",
            font=("Arial", 22, "bold")
        )
        self.etiqueta_total.grid(
            row=0, column=0, sticky="w", pady=10
        )

        boton_quitar = ctk.CTkButton(
            inferior,
            text="Quitar producto",
            fg_color="#8B3030",
            hover_color="#682222",
            command=self.quitar_producto
        )
        boton_quitar.grid(row=0, column=1, padx=5)

        boton_limpiar = ctk.CTkButton(
            inferior,
            text="Vaciar carrito",
            fg_color="#555555",
            hover_color="#383838",
            command=self.vaciar_carrito
        )
        boton_limpiar.grid(row=0, column=2, padx=5)

        boton_confirmar = ctk.CTkButton(
            inferior,
            text="Confirmar venta",
            height=40,
            command=self.confirmar_venta
        )
        boton_confirmar.grid(
            row=1, column=0, columnspan=3,
            sticky="ew", pady=(10, 0)
        )

    def cargar_datos(self):

        try:
            self.productos = obtener_productos_venta() or []
            self.clientes = obtener_clientes() or []
            self.empleados = obtener_empleados() or []

            # Productos
            self.mapa_productos = {}
            opciones_productos = []

            for producto in self.productos:

                etiqueta = (
                    f'{producto["id_producto"]} - '
                    f'{producto["nombre"]}'
                )

                self.mapa_productos[etiqueta] = producto
                opciones_productos.append(etiqueta)

            if opciones_productos:
                self.combo_producto.configure(values=opciones_productos)
                self.combo_producto.set(opciones_productos[0])
            else:
                self.combo_producto.configure(
                    values=["Sin productos disponibles"]
                )
                self.combo_producto.set("Sin productos disponibles")

            # Clientes
            opciones_clientes = ["Venta anónima"]
            self.mapa_clientes = {"Venta anónima": None}

            for cliente in self.clientes:

                if not cliente["activo"]:
                    continue

                etiqueta = (
                    f'{cliente["id_cliente"]} - {cliente["nombre"]}'
                )

                self.mapa_clientes[etiqueta] = cliente["id_cliente"]
                opciones_clientes.append(etiqueta)

            self.combo_cliente.configure(values=opciones_clientes)
            self.combo_cliente.set("Venta anónima")

            # Empleados
            opciones_empleados = []
            self.mapa_empleados = {}

            for empleado in self.empleados:

                if not empleado["activo"]:
                    continue

                etiqueta = (
                    f'{empleado["id_empleado"]} - '
                    f'{empleado["nombre"]}'
                )

                self.mapa_empleados[etiqueta] = empleado["id_empleado"]
                opciones_empleados.append(etiqueta)

            if opciones_empleados:
                self.combo_empleado.configure(values=opciones_empleados)
                self.combo_empleado.set(opciones_empleados[0])
            else:
                self.combo_empleado.configure(
                    values=["Sin empleados activos"]
                )
                self.combo_empleado.set("Sin empleados activos")

        except Exception as error:
            messagebox.showerror(
                "Error al cargar datos",
                f"No fue posible cargar los datos:\n{error}"
            )

    def agregar_producto(self):

        etiqueta = self.combo_producto.get()

        if etiqueta not in self.mapa_productos:
            messagebox.showwarning(
                "Producto",
                "Selecciona un producto válido."
            )
            return

        try:
            cantidad = int(self.entrada_cantidad.get())

            if cantidad <= 0:
                raise ValueError

        except ValueError:
            messagebox.showwarning(
                "Cantidad",
                "Introduce una cantidad entera mayor que cero."
            )
            return

        producto = self.mapa_productos[etiqueta]

        id_producto = producto["id_producto"]
        stock = producto["stock_actual"]

        cantidad_actual = self.carrito.get(
            id_producto, {}
        ).get("cantidad", 0)

        nueva_cantidad = cantidad_actual + cantidad

        if nueva_cantidad > stock:
            messagebox.showwarning(
                "Existencias insuficientes",
                f"Stock disponible: {stock}\n"
                f"Cantidad solicitada en el carrito: {nueva_cantidad}"
            )
            return

        self.carrito[id_producto] = {
            "id_producto": id_producto,
            "nombre": producto["nombre"],
            "cantidad": nueva_cantidad,
            "precio": float(producto["precio_venta"])
        }

        self.actualizar_carrito()
        self.entrada_cantidad.delete(0, "end")
        self.entrada_cantidad.insert(0, "1")

    def actualizar_carrito(self):

        for elemento in self.tabla.get_children():
            self.tabla.delete(elemento)

        total = 0

        for producto in self.carrito.values():

            subtotal = producto["cantidad"] * producto["precio"]
            total += subtotal

            self.tabla.insert(
                "",
                "end",
                iid=str(producto["id_producto"]),
                values=(
                    producto["id_producto"],
                    producto["nombre"],
                    producto["cantidad"],
                    f'${producto["precio"]:.2f}',
                    f"${subtotal:.2f}"
                )
            )

        self.etiqueta_total.configure(
            text=f"TOTAL: ${total:.2f}"
        )

    def quitar_producto(self):

        seleccionado = self.tabla.selection()

        if not seleccionado:
            messagebox.showwarning(
                "Carrito",
                "Selecciona un producto de la tabla."
            )
            return

        id_producto = int(seleccionado[0])

        if id_producto in self.carrito:
            del self.carrito[id_producto]

        self.actualizar_carrito()

    def vaciar_carrito(self):

        if not self.carrito:
            return

        confirmar = messagebox.askyesno(
            "Vaciar carrito",
            "¿Deseas quitar todos los productos del carrito?"
        )

        if confirmar:
            self.carrito.clear()
            self.actualizar_carrito()

    def confirmar_venta(self):

        if not self.carrito:
            messagebox.showwarning(
                "Venta",
                "Agrega al menos un producto al carrito."
            )
            return

        etiqueta_empleado = self.combo_empleado.get()
        etiqueta_cliente = self.combo_cliente.get()

        if etiqueta_empleado not in self.mapa_empleados:
            messagebox.showwarning(
                "Empleado",
                "Selecciona un empleado válido."
            )
            return

        if etiqueta_cliente not in self.mapa_clientes:
            messagebox.showwarning(
                "Cliente",
                "Selecciona un cliente válido."
            )
            return

        id_empleado = self.mapa_empleados[etiqueta_empleado]
        id_cliente = self.mapa_clientes[etiqueta_cliente]

        productos = [
            {
                "id_producto": producto["id_producto"],
                "cantidad": producto["cantidad"]
            }
            for producto in self.carrito.values()
        ]

        total = sum(
            producto["cantidad"] * producto["precio"]
            for producto in self.carrito.values()
        )

        confirmar = messagebox.askyesno(
            "Confirmar venta",
            f"Total de la venta: ${total:.2f}\n\n"
            "¿Deseas registrar esta venta?\n"
            "Esta operación modificará las existencias reales."
        )

        if not confirmar:
            return

        resultado = registrar_venta(
            id_cliente=id_cliente,
            id_empleado=id_empleado,
            productos=productos
        )

        if resultado is None:
            messagebox.showerror(
                "Venta no registrada",
                "No fue posible registrar la venta.\n"
                "Comprueba las existencias y los datos."
            )
            return

        messagebox.showinfo(
            "Venta registrada",
            f'Venta registrada correctamente.\n\n'
            f'Número de venta: {resultado["id_venta"]}\n'
            f'Total: ${resultado["total"]:.2f}'
        )

        self.carrito.clear()
        self.actualizar_carrito()
        self.cargar_datos()
