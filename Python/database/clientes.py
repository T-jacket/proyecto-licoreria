
from conexion import conectar


# ==========================================
# 1. CONSULTAR CLIENTES
# ==========================================

def obtener_clientes():
    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id_cliente,
                nombre,
                telefono,
                correo,
                fecha_registro,
                activo
            FROM CLIENTE
            ORDER BY nombre;
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Error al consultar clientes:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


# ==========================================
# 2. BUSCAR CLIENTE POR ID
# ==========================================

def obtener_cliente(id_cliente):
    if type(id_cliente) is not int or id_cliente <= 0:
        print("El ID del cliente no es valido.")
        return None

    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                id_cliente,
                nombre,
                telefono,
                correo,
                fecha_registro,
                activo
            FROM CLIENTE
            WHERE id_cliente = %s;
        """, (id_cliente,))

        return cursor.fetchone()

    except Exception as error:
        print("Error al buscar cliente:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()
