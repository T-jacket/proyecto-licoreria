
import customtkinter as ctk
from tkinter import ttk, messagebox

from database.reportes import (
    obtener_resumen_ventas,
    obtener_productos_mas_vendidos,
    obtener_movimientos_inventario
)


class PantallaReportes(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.crear_encabezado()
        self.crear_contenido()
        self.cargar_reportes()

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
            text="Reportes y estadísticas",
            font=("Arial", 27, "bold")
        )
        titulo.grid(row=0, column=0, sticky="w")

        boton_actualizar = ctk.CTkButton(
            encabezado,
            text="Actualizar",
            width=110,
            command=self.cargar_reportes
        )
        boton_actualizar.grid(row=0, column=1, padx=5)

    def crear_contenido(self):

        self.contenido = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent"
        )
        self.contenido.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        self.contenido.grid_columnconfigure(0, weight=1)

        self.crear_resumen()
        self.crear_tabla_productos()
        self.crear_tabla_movimientos()

    def crear_resumen(self):

        titulo = ctk.CTkLabel(
            self.contenido,
            text="Resumen de ventas",
            font=("Arial", 18, "bold")
        )
        titulo.grid(
            row=0,
            column=0,
            sticky="w",
            pady=(5, 10)
        )

        contenedor = ctk.CTkFrame(
            self.contenido,
            fg_color="transparent"
        )
        contenedor.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 20)
        )

        for columna in range(3):
            contenedor.grid_columnconfigure(
                columna,
                weight=1
            )

        self.tarjeta_ventas = self.crear_tarjeta(
            contenedor,
            "Ventas registradas",
            "0",
            0
        )

        self.tarjeta_unidades = self.crear_tarjeta(
            contenedor,
            "Unidades vendidas",
            "0",
            1
        )

        self.tarjeta_ingresos = self.crear_tarjeta(
            contenedor,
            "Ingresos totales",
            "$0.00",
            2
        )

    def crear_tarjeta(self, master, titulo, valor, columna):

        tarjeta = ctk.CTkFrame(
            master,
            corner_radius=10
        )
        tarjeta.grid(
            row=0,
            column=columna,
            sticky="nsew",
            padx=5
        )

        etiqueta_titulo = ctk.CTkLabel(
            tarjeta,
            text=titulo,
            font=("Arial", 13),
            text_color="gray"
        )
        etiqueta_titulo.pack(
            pady=(15, 5)
        )

        etiqueta_valor = ctk.CTkLabel(
            tarjeta,
            text=valor,
            font=("Arial", 25, "bold")
        )
        etiqueta_valor.pack(
            pady=(0, 15)
        )

        return etiqueta_valor

    def crear_tabla_productos(self):

        titulo = ctk.CTkLabel(
            self.contenido,
            text="Productos más vendidos",
            font=("Arial", 18, "bold")
        )
        titulo.grid(
            row=2,
            column=0,
            sticky="w",
            pady=(5, 10)
        )

        contenedor = ctk.CTkFrame(self.contenido)
        contenedor.grid(
            row=3,
            column=0,
            sticky="ew",
            pady=(0, 20)
        )

        contenedor.grid_columnconfigure(0, weight=1)

        columnas = (
            "id_producto",
            "nombre",
            "unidades_vendidas"
        )

        self.tabla_productos = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            height=6
        )

        self.tabla_productos.heading(
            "id_producto",
            text="ID"
        )
        self.tabla_productos.heading(
            "nombre",
            text="Producto"
        )
        self.tabla_productos.heading(
            "unidades_vendidas",
            text="Unidades vendidas"
        )

        self.tabla_productos.column(
            "id_producto",
            width=70,
            anchor="center"
        )
        self.tabla_productos.column(
            "nombre",
            width=350,
            anchor="w"
        )
        self.tabla_productos.column(
            "unidades_vendidas",
            width=150,
            anchor="center"
        )

        self.tabla_productos.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=10,
            pady=10
        )

    def crear_tabla_movimientos(self):

        titulo = ctk.CTkLabel(
            self.contenido,
            text="Movimientos de inventario",
            font=("Arial", 18, "bold")
        )
        titulo.grid(
            row=4,
            column=0,
            sticky="w",
            pady=(5, 10)
        )

        contenedor = ctk.CTkFrame(self.contenido)
        contenedor.grid(
            row=5,
            column=0,
            sticky="ew",
            pady=(0, 15)
        )

        contenedor.grid_columnconfigure(0, weight=1)

        columnas = (
            "id_movimiento",
            "producto",
            "tipo_movimiento",
            "cantidad",
            "stock_anterior",
            "stock_nuevo",
            "fecha_movimiento",
            "motivo"
        )

        self.tabla_movimientos = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            height=8
        )

        encabezados = {
            "id_movimiento": "ID",
            "producto": "Producto",
            "tipo_movimiento": "Tipo",
            "cantidad": "Cantidad",
            "stock_anterior": "Stock anterior",
            "stock_nuevo": "Stock nuevo",
            "fecha_movimiento": "Fecha",
            "motivo": "Motivo"
        }

        anchos = {
            "id_movimiento": 55,
            "producto": 190,
            "tipo_movimiento": 90,
            "cantidad": 75,
            "stock_anterior": 100,
            "stock_nuevo": 100,
            "fecha_movimiento": 145,
            "motivo": 190
        }

        for columna, texto in encabezados.items():

            self.tabla_movimientos.heading(
                columna,
                text=texto
            )

            self.tabla_movimientos.column(
                columna,
                width=anchos[columna],
                anchor="center"
            )

        barra_vertical = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self.tabla_movimientos.yview
        )

        barra_horizontal = ttk.Scrollbar(
            contenedor,
            orient="horizontal",
            command=self.tabla_movimientos.xview
        )

        self.tabla_movimientos.configure(
            yscrollcommand=barra_vertical.set,
            xscrollcommand=barra_horizontal.set
        )

        self.tabla_movimientos.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(10, 0),
            pady=(10, 0)
        )

        barra_vertical.grid(
            row=0,
            column=1,
            sticky="ns",
            padx=(0, 10),
            pady=(10, 0)
        )

        barra_horizontal.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=10,
            pady=(0, 10)
        )

    def cargar_reportes(self):

        try:
            resumen = obtener_resumen_ventas()
            productos = obtener_productos_mas_vendidos()
            movimientos = obtener_movimientos_inventario()

            if resumen is None:
                messagebox.showerror(
                    "Error",
                    "No fue posible obtener el resumen de ventas."
                )
                return

            self.tarjeta_ventas.configure(
                text=str(resumen.get("total_ventas", 0))
            )

            self.tarjeta_unidades.configure(
                text=str(resumen.get("unidades_vendidas", 0))
            )

            ingresos = resumen.get("ingresos_totales") or 0

            self.tarjeta_ingresos.configure(
                text=f"${float(ingresos):,.2f}"
            )

            self.limpiar_tabla(self.tabla_productos)

            for producto in productos or []:

                self.tabla_productos.insert(
                    "",
                    "end",
                    values=(
                        producto.get("id_producto", ""),
                        producto.get("nombre", ""),
                        producto.get("unidades_vendidas", 0)
                    )
                )

            self.limpiar_tabla(self.tabla_movimientos)

            for movimiento in movimientos or []:

                fecha = movimiento.get("fecha_movimiento") or ""
                motivo = movimiento.get("motivo") or "Sin motivo"

                self.tabla_movimientos.insert(
                    "",
                    "end",
                    values=(
                        movimiento.get("id_movimiento", ""),
                        movimiento.get("producto", ""),
                        movimiento.get("tipo_movimiento", ""),
                        movimiento.get("cantidad", 0),
                        movimiento.get("stock_anterior", 0),
                        movimiento.get("stock_nuevo", 0),
                        fecha,
                        motivo
                    )
                )

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"No fue posible cargar los reportes:\n{error}"
            )

    def limpiar_tabla(self, tabla):

        for elemento in tabla.get_children():
            tabla.delete(elemento)
