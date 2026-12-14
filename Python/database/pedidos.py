
from conexion import conectar


# ==========================================
# 1. CONSULTAR PEDIDOS
# ==========================================

def obtener_pedidos():
    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT *
            FROM PEDIDO
            ORDER BY fecha_pedido DESC;
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Error al consultar pedidos:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


# ==========================================
# 2. CONSULTAR DETALLES DE UN PEDIDO
# ==========================================

def obtener_detalles_pedido(id_pedido):
    if type(id_pedido) is not int or id_pedido <= 0:
        print("El ID del pedido no es valido.")
        return None

    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                dp.*,
                p.nombre AS nombre_producto
            FROM DETALLE_PEDIDO dp
            INNER JOIN PRODUCTO p
                ON dp.id_producto = p.id_producto
            WHERE dp.id_pedido = %s;
        """, (id_pedido,))

        return cursor.fetchall()

    except Exception as error:
        print("Error al consultar detalles del pedido:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


# ==========================================
# 3. RECIBIR UN PEDIDO
# ==========================================

def recibir_pedido(id_pedido):
    if type(id_pedido) is not int or id_pedido <= 0:
        print("El ID del pedido no es valido.")
        return False

    conexion = conectar()

    if conexion is None:
        return False

    cursor = None

    try:
        cursor = conexion.cursor()

        cursor.callproc(
            "sp_recibir_pedido",
            [id_pedido]
        )

        # Consumir los posibles resultados del procedimiento
        for resultado in cursor.stored_results():
            resultado.fetchall()

        print("Pedido recibido correctamente.")
        return True

    except Exception as error:
        print("Error al recibir el pedido:", error)
        return False

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()
