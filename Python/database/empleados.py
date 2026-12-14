
from conexion import conectar
from datetime import datetime

# ==========================================
# 1. CONSULTAR EMPLEADOS
# ==========================================

def obtener_empleados():
    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id_empleado,
                nombre,
                telefono,
                correo,
                puesto,
                fecha_contratacion,
                activo
            FROM EMPLEADO
            ORDER BY nombre;
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Error al consultar empleados:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()

# ==========================================
# 2. BUSCAR EMPLEADO POR ID
# ==========================================

def obtener_empleado(id_empleado):
    if type(id_empleado) is not int or id_empleado <= 0:
        print("El ID del empleado no es valido.")
        return None

    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id_empleado,
                nombre,
                telefono,
                correo,
                puesto,
                fecha_contratacion,
                activo
            FROM EMPLEADO
            WHERE id_empleado = %s;
        """, (id_empleado,))

        return cursor.fetchone()

    except Exception as error:
        print("Error al buscar empleado:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()

# ==========================================
# 3. VALIDAR DATOS DEL EMPLEADO
# ==========================================

def validar_datos_empleado(
    nombre,
    telefono,
    correo,
    puesto,
    fecha_contratacion
):
    nombre = nombre.strip() if isinstance(nombre, str) else ""
    telefono = telefono.strip() if isinstance(telefono, str) else ""
    correo = correo.strip() if isinstance(correo, str) else ""
    puesto = puesto.strip() if isinstance(puesto, str) else ""

    if not nombre:
        return False, "El nombre del empleado es obligatorio."

    if len(nombre) > 100:
        return False, "El nombre no puede superar los 100 caracteres."

    if len(telefono) > 20:
        return False, "El telefono no puede superar los 20 caracteres."

    if len(correo) > 100:
        return False, "El correo no puede superar los 100 caracteres."

    if correo and (
        "@" not in correo or
        correo.startswith("@") or
        correo.endswith("@") or
        "." not in correo.split("@")[-1]
    ):
        return False, "El formato del correo electronico no es valido."

    if not puesto:
        return False, "El puesto del empleado es obligatorio."

    if len(puesto) > 50:
        return False, "El puesto no puede superar los 50 caracteres."

    if fecha_contratacion:
        try:
            datetime.strptime(fecha_contratacion, "%Y-%m-%d")
        except (ValueError, TypeError):
            return False, "La fecha debe tener el formato AAAA-MM-DD."

    return True, "Datos validos."

# ==========================================
# 4. REGISTRAR NUEVO EMPLEADO
# ==========================================

def registrar_empleado(
    nombre,
    telefono="",
    correo="",
    puesto="Empleado",
    fecha_contratacion=None
):
    valido, mensaje = validar_datos_empleado(
        nombre,
        telefono,
        correo,
        puesto,
        fecha_contratacion
    )

    if not valido:
        print(mensaje)
        return False

    conexion = conectar()

    if conexion is None:
        return False

    cursor = None

    try:
        cursor = conexion.cursor()

        cursor.execute("""
            INSERT INTO EMPLEADO (
                nombre,
                telefono,
                correo,
                puesto,
                fecha_contratacion,
                activo
            )
            VALUES (%s, %s, %s, %s, %s, 1);
        """, (
            nombre.strip(),
            telefono.strip() or None,
            correo.strip() or None,
            puesto.strip(),
            fecha_contratacion or None
        ))

        conexion.commit()

        print("Empleado registrado correctamente.")
        return True

    except Exception as error:
        conexion.rollback()
        print("Error al registrar empleado:", error)
        return False

    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()

# ==========================================
# 5. ACTUALIZAR EMPLEADO
# ==========================================

def actualizar_empleado(
    id_empleado,
    nombre,
    telefono="",
    correo="",
    puesto="Empleado",
    fecha_contratacion=None
):
    if type(id_empleado) is not int or id_empleado <= 0:
        print("El ID del empleado no es valido.")
        return False

    valido, mensaje = validar_datos_empleado(
        nombre,
        telefono,
        correo,
        puesto,
        fecha_contratacion
    )

    if not valido:
        print(mensaje)
        return False

    conexion = conectar()

    if conexion is None:
        return False

    cursor = None

    try:
        cursor = conexion.cursor()

        cursor.execute("""
            UPDATE EMPLEADO
            SET
                nombre = %s,
                telefono = %s,
                correo = %s,
                puesto = %s,
                fecha_contratacion = %s
            WHERE id_empleado = %s;
        """, (
            nombre.strip(),
            telefono.strip() or None,
            correo.strip() or None,
            puesto.strip(),
            fecha_contratacion or None,
            id_empleado
        ))

        if cursor.rowcount == 0:
            conexion.rollback()
            print("No se encontro el empleado indicado.")
            return False

        conexion.commit()

        print("Empleado actualizado correctamente.")
        return True

    except Exception as error:
        conexion.rollback()
        print("Error al actualizar empleado:", error)
        return False

    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()

# ==========================================
# 6. CAMBIAR ESTADO DEL EMPLEADO
# ==========================================

def cambiar_estado_empleado(id_empleado, activo):
    if type(id_empleado) is not int or id_empleado <= 0:
        print("El ID del empleado no es valido.")
        return False

    if activo not in (0, 1, False, True):
        print("El estado debe ser activo (1) o inactivo (0).")
        return False

    conexion = conectar()

    if conexion is None:
        return False

    cursor = None

    try:
        cursor = conexion.cursor()

        cursor.execute("""
            UPDATE EMPLEADO
            SET activo = %s
            WHERE id_empleado = %s;
        """, (int(activo), id_empleado))

        if cursor.rowcount == 0:
            conexion.rollback()
            print("No se encontro el empleado indicado.")
            return False

        conexion.commit()

        print("Estado del empleado actualizado correctamente.")
        return True

    except Exception as error:
        conexion.rollback()
        print("Error al cambiar el estado del empleado:", error)
        return False

    finally:
        if cursor is not None:
            cursor.close()
        conexion.close()