
import customtkinter as ctk
from tkinter import ttk

from database.inventario import (
    obtener_productos,
    obtener_productos_bajo_minimo
)

class PantallaInventario(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.crear_encabezado()
        self.crear_resumen()
        self.crear_tabla()

        self.cargar_productos()

    def crear_encabezado(self):

        encabezado = ctk.CTkFrame(self, fg_color="transparent")
        encabezado.grid(row=0, column=0, sticky="ew", pady=(10, 20))

        titulo = ctk.CTkLabel(
            encabezado,
            text="Inventario de productos",
            font=("Arial", 27, "bold")
        )
        titulo.pack(side="left")

        boton_actualizar = ctk.CTkButton(
            encabezado,
            text="Actualizar",
            width=120,
            command=self.cargar_productos
        )
        boton_actualizar.pack(side="right")

    def crear_resumen(self):

        self.resumen = ctk.CTkFrame(self, corner_radius=10)
        self.resumen.grid(row=1, column=0, sticky="ew", pady=(0, 20))

        self.resumen.grid_columnconfigure((0, 1, 2), weight=1)

        self.total_label = self.crear_tarjeta(
            "Total de productos", "0", 0
        )

        self.activos_label = self.crear_tarjeta(
            "Productos activos", "0", 1
        )

        self.stock_bajo_label = self.crear_tarjeta(
            "Stock bajo", "0", 2
        )

    def crear_tarjeta(self, titulo, valor, columna):

        tarjeta = ctk.CTkFrame(
            self.resumen,
            fg_color="transparent"
        )
        tarjeta.grid(
            row=0,
            column=columna,
            padx=15,
            pady=15,
            sticky="ew"
        )

        ctk.CTkLabel(
            tarjeta,
            text=titulo,
            font=("Arial", 13),
            text_color="gray"
        ).pack()

        etiqueta_valor = ctk.CTkLabel(
            tarjeta,
            text=valor,
            font=("Arial", 24, "bold")
        )
        etiqueta_valor.pack(pady=(5, 0))

        return etiqueta_valor

    def crear_tabla(self):

        contenedor = ctk.CTkFrame(self, corner_radius=10)
        contenedor.grid(row=2, column=0, sticky="nsew")

        contenedor.grid_columnconfigure(0, weight=1)
        contenedor.grid_rowconfigure(0, weight=1)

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

        estilo.map(
            "Treeview",
            background=[("selected", "#1F6AA5")],
            foreground=[("selected", "white")]
        )

        columnas = (
            "id",
            "nombre",
            "categoria",
            "precio",
            "stock",
            "minimo",
            "estado"
        )

        self.tabla = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings"
        )

        encabezados = {
            "id": "ID",
            "nombre": "Producto",
            "categoria": "Categoría",
            "precio": "Precio",
            "stock": "Existencias",
            "minimo": "Mínimo",
            "estado": "Estado"
        }

        anchos = {
            "id": 50,
            "nombre": 260,
            "categoria": 120,
            "precio": 100,
            "stock": 100,
            "minimo": 90,
            "estado": 100
        }

        for columna in columnas:
            self.tabla.heading(
                columna,
                text=encabezados[columna]
            )
            self.tabla.column(
                columna,
                width=anchos[columna],
                anchor="center"
            )

        self.tabla.tag_configure(
            "stock_bajo",
            foreground="#FF7777"
        )

        scrollbar = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self.tabla.yview
        )

        self.tabla.configure(yscrollcommand=scrollbar.set)

        self.tabla.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(10, 0),
            pady=10
        )

        scrollbar.grid(
            row=0,
            column=1,
            sticky="ns",
            padx=(0, 10),
            pady=10
        )

    def cargar_productos(self):

        for elemento in self.tabla.get_children():
            self.tabla.delete(elemento)

        try:
            productos = obtener_productos()
            productos_bajos = obtener_productos_bajo_minimo()

            if productos is None:
                raise Exception("No fue posible consultar los productos.")

            ids_stock_bajo = {
                producto["id_producto"]
                for producto in productos_bajos
            }

            activos = 0

            for producto in productos:

                id_producto = producto["id_producto"]
                stock_bajo = id_producto in ids_stock_bajo

                if producto["activo"]:
                    activos += 1

                estado = (
                    "Stock bajo" if stock_bajo else
                    "Disponible" if producto["activo"] else
                    "Inactivo"
                )

                etiqueta = (
                    "stock_bajo" if stock_bajo else ""
                )

                self.tabla.insert(
                    "",
                    "end",
                    values=(
                        id_producto,
                        producto["nombre"],
                        producto["categoria"],
                        f"${producto['precio_venta']:.2f}",
                        producto["stock_actual"],
                        producto["stock_minimo"],
                        estado
                    ),
                    tags=(etiqueta,)
                )

            self.total_label.configure(text=str(len(productos)))
            self.activos_label.configure(text=str(activos))
            self.stock_bajo_label.configure(
                text=str(len(productos_bajos))
            )

        except Exception as error:

            ctk.CTkMessagebox if False else None

            self.total_label.configure(text="Error")
            self.activos_label.configure(text="Error")
            self.stock_bajo_label.configure(text="Error")

            print("Error al cargar inventario:", error)