
import customtkinter as ctk
from tkinter import messagebox

from interfaz.inventario import PantallaInventario
from interfaz.ventas import PantallaVentas
from interfaz.pedidos import PantallaPedidos
from interfaz.clientes import PantallaClientes
from interfaz.empleados import PantallaEmpleados
from interfaz.reportes import PantallaReportes

from database.reportes import obtener_resumen_ventas
from database.inventario import obtener_productos_bajo_minimo


class VentanaPrincipal(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Sistema de Licorería")
        self.geometry("1100x650")
        self.minsize(900, 550)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.menu_lateral = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0
        )
        self.menu_lateral.grid(
            row=0,
            column=0,
            sticky="nsew"
        )
        self.menu_lateral.grid_propagate(False)

        self.area_principal = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color="transparent"
        )
        self.area_principal.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=20,
            pady=20
        )

        self.area_principal.grid_columnconfigure(0, weight=1)
        self.area_principal.grid_rowconfigure(1, weight=1)

        self.crear_menu()
        self.mostrar_inicio()

    def crear_menu(self):

        titulo = ctk.CTkLabel(
            self.menu_lateral,
            text="LICORERÍA",
            font=("Arial", 24, "bold")
        )
        titulo.pack(pady=(30, 5))

        subtitulo = ctk.CTkLabel(
            self.menu_lateral,
            text="Sistema de gestión",
            font=("Arial", 12),
            text_color="gray"
        )
        subtitulo.pack(pady=(0, 30))

        opciones = [
            "Inicio",
            "Inventario",
            "Ventas",
            "Pedidos",
            "Clientes",
            "Empleados",
            "Reportes"
        ]

        for opcion in opciones:
            boton = ctk.CTkButton(
                self.menu_lateral,
                text=opcion,
                height=40,
                anchor="w",
                command=lambda nombre=opcion: self.navegar(nombre)
            )
            boton.pack(fill="x", padx=15, pady=5)

        pie = ctk.CTkLabel(
            self.menu_lateral,
            text="Sistema de Licorería\nVersión 1.0",
            font=("Arial", 11),
            text_color="gray"
        )
        pie.pack(side="bottom", pady=20)

    def limpiar_area(self):

        for widget in self.area_principal.winfo_children():
            widget.destroy()

    def navegar(self, seccion):

        self.limpiar_area()

        if seccion == "Inicio":
            self.mostrar_inicio()
            return

        if seccion == "Inventario":
            pantalla = PantallaInventario(self.area_principal)
            pantalla.grid(row=0, column=0, sticky="nsew")
            return

        if seccion == "Ventas":
            pantalla = PantallaVentas(self.area_principal)
            pantalla.grid(row=0, column=0, sticky="nsew")
            return

        if seccion == "Pedidos":
            pantalla = PantallaPedidos(self.area_principal)
            pantalla.grid(row=0, column=0, sticky="nsew")
            return

        if seccion == "Clientes":
            pantalla = PantallaClientes(self.area_principal)
            pantalla.grid(row=0, column=0, sticky="nsew")
            return

        if seccion == "Empleados":
            pantalla = PantallaEmpleados(self.area_principal)
            pantalla.grid(row=0, column=0, sticky="nsew")
            return

        if seccion == "Reportes":
            pantalla = PantallaReportes(self.area_principal)
            pantalla.grid(row=0, column=0, sticky="nsew")
            return

    def crear_tarjeta(self, padre, titulo, valor, descripcion):

        tarjeta = ctk.CTkFrame(
            padre,
            corner_radius=12
        )

        tarjeta.grid_columnconfigure(0, weight=1)

        etiqueta_titulo = ctk.CTkLabel(
            tarjeta,
            text=titulo,
            font=("Arial", 13),
            text_color="gray"
        )
        etiqueta_titulo.grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=(15, 5)
        )

        etiqueta_valor = ctk.CTkLabel(
            tarjeta,
            text=valor,
            font=("Arial", 25, "bold")
        )
        etiqueta_valor.grid(
            row=1,
            column=0,
            sticky="w",
            padx=15,
            pady=5
        )

        etiqueta_descripcion = ctk.CTkLabel(
            tarjeta,
            text=descripcion,
            font=("Arial", 11),
            text_color="gray"
        )
        etiqueta_descripcion.grid(
            row=2,
            column=0,
            sticky="w",
            padx=15,
            pady=(0, 15)
        )

        return tarjeta

    def mostrar_inicio(self):

        self.limpiar_area()

        encabezado = ctk.CTkFrame(
            self.area_principal,
            fg_color="transparent"
        )
        encabezado.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 15)
        )
        encabezado.grid_columnconfigure(0, weight=1)

        titulo = ctk.CTkLabel(
            encabezado,
            text="Panel principal",
            font=("Arial", 28, "bold")
        )
        titulo.grid(row=0, column=0, sticky="w")

        boton_actualizar = ctk.CTkButton(
            encabezado,
            text="Actualizar datos",
            width=130,
            command=self.mostrar_inicio
        )
        boton_actualizar.grid(row=0, column=1, padx=(10, 0))

        contenido = ctk.CTkScrollableFrame(
            self.area_principal,
            corner_radius=10
        )
        contenido.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        contenido.grid_columnconfigure(
            (0, 1),
            weight=1
        )

        subtitulo = ctk.CTkLabel(
            contenido,
            text="Resumen general de la licorería",
            font=("Arial", 17, "bold")
        )
        subtitulo.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="w",
            padx=10,
            pady=(10, 15)
        )

        try:
            resumen = obtener_resumen_ventas()
            productos_bajos = obtener_productos_bajo_minimo()

            if resumen is None:
                raise ValueError(
                    "No fue posible obtener el resumen de ventas."
                )

            total_ventas = resumen["total_ventas"]
            unidades = resumen["unidades_vendidas"]
            ingresos = resumen["ingresos_totales"]

            tarjetas = [
                (
                    "Ventas registradas",
                    str(total_ventas),
                    "Operaciones registradas"
                ),
                (
                    "Ingresos acumulados",
                    f"${ingresos:,.2f}",
                    "Importe total de ventas"
                ),
                (
                    "Unidades vendidas",
                    str(unidades),
                    "Productos vendidos"
                ),
                (
                    "Existencias bajas",
                    str(len(productos_bajos)),
                    "Productos en nivel mínimo o inferior"
                )
            ]

            for indice, datos in enumerate(tarjetas):
                fila = (indice // 2) + 1
                columna = indice % 2

                tarjeta = self.crear_tarjeta(
                    contenido,
                    datos[0],
                    datos[1],
                    datos[2]
                )

                tarjeta.grid(
                    row=fila,
                    column=columna,
                    sticky="ew",
                    padx=8,
                    pady=8
                )

            fila_alertas = 3

            titulo_alertas = ctk.CTkLabel(
                contenido,
                text="Alertas de inventario",
                font=("Arial", 17, "bold")
            )
            titulo_alertas.grid(
                row=fila_alertas,
                column=0,
                columnspan=2,
                sticky="w",
                padx=10,
                pady=(20, 10)
            )

            panel_alertas = ctk.CTkFrame(
                contenido,
                corner_radius=10
            )
            panel_alertas.grid(
                row=fila_alertas + 1,
                column=0,
                columnspan=2,
                sticky="ew",
                padx=8,
                pady=(0, 15)
            )
            panel_alertas.grid_columnconfigure(0, weight=1)

            if productos_bajos:

                for indice, producto in enumerate(productos_bajos):

                    texto = (
                        f'{producto["nombre"]}  |  '
                        f'Stock: {producto["stock_actual"]}  |  '
                        f'Mínimo: {producto["stock_minimo"]}'
                    )

                    etiqueta = ctk.CTkLabel(
                        panel_alertas,
                        text=texto,
                        font=("Arial", 12),
                        anchor="w"
                    )
                    etiqueta.grid(
                        row=indice,
                        column=0,
                        sticky="ew",
                        padx=15,
                        pady=7
                    )

            else:

                etiqueta = ctk.CTkLabel(
                    panel_alertas,
                    text="No hay productos con existencias bajas.",
                    font=("Arial", 12),
                    text_color="gray"
                )
                etiqueta.grid(
                    row=0,
                    column=0,
                    sticky="w",
                    padx=15,
                    pady=15
                )

            fila_accesos = fila_alertas + 2

            titulo_accesos = ctk.CTkLabel(
                contenido,
                text="Accesos rápidos",
                font=("Arial", 17, "bold")
            )
            titulo_accesos.grid(
                row=fila_accesos,
                column=0,
                columnspan=2,
                sticky="w",
                padx=10,
                pady=(15, 10)
            )

            accesos = [
                ("Registrar venta", "Ventas"),
                ("Consultar inventario", "Inventario"),
                ("Consultar pedidos", "Pedidos"),
                ("Ver reportes", "Reportes")
            ]

            for indice, (texto, seccion) in enumerate(accesos):

                boton = ctk.CTkButton(
                    contenido,
                    text=texto,
                    height=38,
                    command=lambda nombre=seccion: self.navegar(nombre)
                )

                boton.grid(
                    row=fila_accesos + 1 + (indice // 2),
                    column=indice % 2,
                    sticky="ew",
                    padx=8,
                    pady=6
                )

        except Exception as error:

            mensaje_error = ctk.CTkLabel(
                contenido,
                text=(
                    "No fue posible cargar los datos del panel.\n\n"
                    f"Detalle: {error}"
                ),
                font=("Arial", 13),
                text_color="#E57373",
                wraplength=650
            )
            mensaje_error.grid(
                row=1,
                column=0,
                columnspan=2,
                padx=15,
                pady=30
            )


if __name__ == "__main__":
    aplicacion = VentanaPrincipal()
    aplicacion.mainloop()
