
import customtkinter as ctk
from tkinter import ttk, messagebox

from database.empleados import (
    obtener_empleados,
    obtener_empleado,
    registrar_empleado,
    actualizar_empleado,
    cambiar_estado_empleado,
    validar_datos_empleado
)


class PantallaEmpleados(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.empleado_seleccionado = None
        self.empleado_actual = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self.crear_encabezado()
        self.crear_tabla()
        self.crear_detalles()
        self.cargar_empleados()

    # ==========================================
    # 1. ENCABEZADO
    # ==========================================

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
            text="Gestión de empleados",
            font=("Arial", 27, "bold")
        )
        titulo.grid(row=0, column=0, sticky="w")

        botones = ctk.CTkFrame(
            encabezado,
            fg_color="transparent"
        )
        botones.grid(row=0, column=1, sticky="e")

        ctk.CTkButton(
            botones,
            text="Nuevo empleado",
            width=125,
            command=self.abrir_formulario_nuevo
        ).grid(row=0, column=0, padx=5)

        ctk.CTkButton(
            botones,
            text="Actualizar",
            width=110,
            command=self.cargar_empleados
        ).grid(row=0, column=1, padx=5)

    # ==========================================
    # 2. TABLA DE EMPLEADOS
    # ==========================================

    def crear_tabla(self):

        etiqueta = ctk.CTkLabel(
            self,
            text="Empleados registrados",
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
            "id_empleado",
            "nombre",
            "puesto",
            "estado"
        )

        self.tabla_empleados = ttk.Treeview(
            contenedor,
            columns=columnas,
            show="headings",
            height=10
        )

        self.tabla_empleados.heading(
            "id_empleado",
            text="ID"
        )
        self.tabla_empleados.heading(
            "nombre",
            text="Nombre"
        )
        self.tabla_empleados.heading(
            "puesto",
            text="Puesto"
        )
        self.tabla_empleados.heading(
            "estado",
            text="Estado"
        )

        self.tabla_empleados.column(
            "id_empleado",
            width=70,
            anchor="center"
        )
        self.tabla_empleados.column(
            "nombre",
            width=220,
            anchor="w"
        )
        self.tabla_empleados.column(
            "puesto",
            width=150,
            anchor="center"
        )
        self.tabla_empleados.column(
            "estado",
            width=100,
            anchor="center"
        )

        barra = ttk.Scrollbar(
            contenedor,
            orient="vertical",
            command=self.tabla_empleados.yview
        )

        self.tabla_empleados.configure(
            yscrollcommand=barra.set
        )

        self.tabla_empleados.grid(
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

        self.tabla_empleados.bind(
            "<<TreeviewSelect>>",
            self.seleccionar_empleado
        )

    # ==========================================
    # 3. PANEL DE DETALLES
    # ==========================================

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
            text="Información del empleado seleccionado",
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
            text="Selecciona un empleado de la tabla para consultar su información.",
            font=("Arial", 13),
            text_color="gray",
            justify="left"
        )
        self.etiqueta_detalles.grid(
            row=1,
            column=0,
            sticky="w",
            padx=15,
            pady=(0, 10)
        )

        acciones = ctk.CTkFrame(
            self.panel_detalles,
            fg_color="transparent"
        )
        acciones.grid(
            row=2,
            column=0,
            sticky="w",
            padx=15,
            pady=(0, 12)
        )

        self.boton_editar = ctk.CTkButton(
            acciones,
            text="Editar seleccionado",
            width=145,
            command=self.abrir_formulario_edicion,
            state="disabled"
        )
        self.boton_editar.grid(
            row=0,
            column=0,
            padx=(0, 8)
        )

        self.boton_estado = ctk.CTkButton(
            acciones,
            text="Cambiar estado",
            width=130,
            command=self.alternar_estado,
            state="disabled",
            fg_color="#555555",
            hover_color="#444444"
        )
        self.boton_estado.grid(
            row=0,
            column=1,
            padx=5
        )

    # ==========================================
    # 4. CARGAR EMPLEADOS
    # ==========================================

    def cargar_empleados(self):

        self.limpiar_tabla()

        self.empleado_seleccionado = None
        self.empleado_actual = None

        self.etiqueta_detalles.configure(
            text="Selecciona un empleado de la tabla para consultar su información."
        )

        self.boton_editar.configure(state="disabled")
        self.boton_estado.configure(state="disabled")

        try:
            empleados = obtener_empleados()

            if empleados is None:
                messagebox.showerror(
                    "Error",
                    "No fue posible consultar los empleados."
                )
                return

            for empleado in empleados:

                estado = (
                    "Activo"
                    if empleado.get("activo")
                    else "Inactivo"
                )

                self.tabla_empleados.insert(
                    "",
                    "end",
                    values=(
                        empleado.get("id_empleado", ""),
                        empleado.get("nombre", ""),
                        empleado.get("puesto") or "No especificado",
                        estado
                    )
                )

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"No fue posible cargar los empleados:\n{error}"
            )

    # ==========================================
    # 5. SELECCIONAR EMPLEADO
    # ==========================================

    def seleccionar_empleado(self, evento=None):

        seleccion = self.tabla_empleados.selection()

        if not seleccion:
            return

        valores = self.tabla_empleados.item(
            seleccion[0],
            "values"
        )

        id_empleado = int(valores[0])

        self.empleado_seleccionado = id_empleado

        try:
            empleado = obtener_empleado(id_empleado)

            if not empleado:
                messagebox.showwarning(
                    "Información",
                    "No se encontró el empleado seleccionado."
                )
                return

            self.empleado_actual = empleado

            estado = (
                "Activo"
                if empleado.get("activo")
                else "Inactivo"
            )

            telefono = empleado.get("telefono") or "No registrado"
            correo = empleado.get("correo") or "No registrado"
            puesto = empleado.get("puesto") or "No especificado"

            fecha = empleado.get("fecha_contratacion")

            if fecha:
                if hasattr(fecha, "strftime"):
                    fecha = fecha.strftime("%d/%m/%Y")
                else:
                    fecha = str(fecha)
            else:
                fecha = "No registrada"

            informacion = (
                f"ID: {empleado.get('id_empleado')}\n"
                f"Nombre: {empleado.get('nombre')}\n"
                f"Teléfono: {telefono}\n"
                f"Correo: {correo}\n"
                f"Puesto: {puesto}\n"
                f"Fecha de contratación: {fecha}\n"
                f"Estado: {estado}"
            )

            self.etiqueta_detalles.configure(
                text=informacion,
                text_color=("gray10", "gray90")
            )

            self.boton_editar.configure(state="normal")
            self.boton_estado.configure(
                state="normal",
                text=(
                    "Desactivar empleado"
                    if empleado.get("activo")
                    else "Activar empleado"
                )
            )

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"No fue posible consultar el empleado:\n{error}"
            )

    # ==========================================
    # 6. FORMULARIO DE EMPLEADO
    # ==========================================

    def abrir_formulario_nuevo(self):

        self.mostrar_formulario()

    def abrir_formulario_edicion(self):

        if not self.empleado_seleccionado or not self.empleado_actual:
            messagebox.showwarning(
                "Atención",
                "Primero selecciona un empleado."
            )
            return

        self.mostrar_formulario(self.empleado_actual)

    def mostrar_formulario(self, empleado=None):

        es_edicion = empleado is not None

        ventana = ctk.CTkToplevel(self)
        ventana.title(
            "Editar empleado" if es_edicion else "Registrar empleado"
        )
        ventana.geometry("440x570")
        ventana.resizable(False, False)
        ventana.transient(self.winfo_toplevel())
        ventana.grab_set()

        ventana.grid_columnconfigure(0, weight=1)

        titulo = ctk.CTkLabel(
            ventana,
            text=(
                "Editar empleado"
                if es_edicion
                else "Registrar nuevo empleado"
            ),
            font=("Arial", 23, "bold")
        )
        titulo.grid(
            row=0,
            column=0,
            padx=25,
            pady=(22, 18)
        )

        formulario = ctk.CTkFrame(
            ventana,
            fg_color="transparent"
        )
        formulario.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=30
        )

        formulario.grid_columnconfigure(0, weight=1)

        campos = [
            ("Nombre completo", "nombre"),
            ("Teléfono", "telefono"),
            ("Correo electrónico", "correo"),
            ("Puesto", "puesto"),
            ("Fecha de contratación (AAAA-MM-DD)", "fecha")
        ]

        entradas = {}

        valores_iniciales = {
            "nombre": empleado.get("nombre", "") if empleado else "",
            "telefono": empleado.get("telefono") or "" if empleado else "",
            "correo": empleado.get("correo") or "" if empleado else "",
            "puesto": empleado.get("puesto") or "Empleado" if empleado else "Empleado",
            "fecha": (
                empleado.get("fecha_contratacion").strftime("%Y-%m-%d")
                if empleado and empleado.get("fecha_contratacion")
                and hasattr(empleado.get("fecha_contratacion"), "strftime")
                else str(empleado.get("fecha_contratacion") or "")
                if empleado else ""
            )
        }

        for indice, (etiqueta, clave) in enumerate(campos):

            ctk.CTkLabel(
                formulario,
                text=etiqueta,
                font=("Arial", 13, "bold")
            ).grid(
                row=indice * 2,
                column=0,
                sticky="w",
                pady=(5, 3)
            )

            entrada = ctk.CTkEntry(
                formulario,
                height=35,
                placeholder_text=etiqueta
            )
            entrada.grid(
                row=indice * 2 + 1,
                column=0,
                sticky="ew",
                pady=(0, 7)
            )

            entrada.insert(0, valores_iniciales[clave])
            entradas[clave] = entrada

        # --------------------------------------
        # GUARDAR FORMULARIO
        # --------------------------------------

        def guardar():

            nombre = entradas["nombre"].get().strip()
            telefono = entradas["telefono"].get().strip()
            correo = entradas["correo"].get().strip()
            puesto = entradas["puesto"].get().strip()
            fecha = entradas["fecha"].get().strip() or None

            valido, mensaje = validar_datos_empleado(
                nombre,
                telefono,
                correo,
                puesto,
                fecha
            )

            if not valido:
                messagebox.showwarning(
                    "Datos incorrectos",
                    mensaje,
                    parent=ventana
                )
                return

            if es_edicion:

                resultado = actualizar_empleado(
                    empleado["id_empleado"],
                    nombre,
                    telefono,
                    correo,
                    puesto,
                    fecha
                )

                titulo_mensaje = "Empleado actualizado"

            else:

                resultado = registrar_empleado(
                    nombre,
                    telefono,
                    correo,
                    puesto,
                    fecha
                )

                titulo_mensaje = "Empleado registrado"

            if resultado:

                messagebox.showinfo(
                    "Operación completada",
                    f"{titulo_mensaje} correctamente.",
                    parent=ventana
                )

                ventana.destroy()
                self.cargar_empleados()

            else:
                messagebox.showerror(
                    "Error",
                    "No fue posible guardar los cambios. "
                    "Verifica la conexión y los permisos de MySQL.",
                    parent=ventana
                )

        # --------------------------------------
        # BOTONES
        # --------------------------------------

        botones = ctk.CTkFrame(
            ventana,
            fg_color="transparent"
        )
        botones.grid(
            row=2,
            column=0,
            pady=20
        )

        ctk.CTkButton(
            botones,
            text="Guardar",
            width=140,
            height=38,
            command=guardar
        ).grid(
            row=0,
            column=0,
            padx=6
        )

        ctk.CTkButton(
            botones,
            text="Cancelar",
            width=110,
            height=38,
            fg_color="#555555",
            hover_color="#444444",
            command=ventana.destroy
        ).grid(
            row=0,
            column=1,
            padx=6
        )

    # ==========================================
    # 7. CAMBIAR ESTADO
    # ==========================================

    def alternar_estado(self):

        if not self.empleado_actual:
            return

        id_empleado = self.empleado_actual["id_empleado"]

        estado_actual = int(self.empleado_actual.get("activo", 0))
        nuevo_estado = 0 if estado_actual else 1

        accion = "desactivar" if estado_actual else "activar"

        confirmar = messagebox.askyesno(
            "Confirmar operación",
            f"¿Deseas {accion} a "
            f"{self.empleado_actual.get('nombre')}?"
        )

        if not confirmar:
            return

        resultado = cambiar_estado_empleado(
            id_empleado,
            nuevo_estado
        )

        if resultado:

            messagebox.showinfo(
                "Operación completada",
                f"El empleado fue {'desactivado' if nuevo_estado == 0 else 'activado'} correctamente."
            )

            self.cargar_empleados()

        else:
            messagebox.showerror(
                "Error",
                "No fue posible cambiar el estado del empleado."
            )

    # ==========================================
    # 8. LIMPIAR TABLA
    # ==========================================

    def limpiar_tabla(self):

        for elemento in self.tabla_empleados.get_children():
            self.tabla_empleados.delete(elemento)
