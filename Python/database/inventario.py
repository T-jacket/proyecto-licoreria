
from conexion import conectar


# ==========================================
# 1. OBTENER TODOS LOS PRODUCTOS
# ==========================================

def obtener_productos():
    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        consulta = """
            SELECT
                id_producto,
                nombre,
                categoria,
                precio_venta,
                stock_actual,
                stock_minimo,
                activo
            FROM PRODUCTO
            ORDER BY id_producto;
        """

        cursor.execute(consulta)
        productos = cursor.fetchall()

        return productos

    except Exception as error:
        print("Error al consultar productos:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


# ==========================================
# 2. OBTENER UN PRODUCTO POR SU ID
# ==========================================

def obtener_producto(id_producto):
    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        consulta = """
            SELECT
                id_producto,
                nombre,
                categoria,
                precio_venta,
                stock_actual,
                stock_minimo,
                activo
            FROM PRODUCTO
            WHERE id_producto = %s;
        """

        cursor.execute(consulta, (id_producto,))
        producto = cursor.fetchone()

        return producto

    except Exception as error:
        print("Error al consultar el producto:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


# OBTENER PRODUCTOS CON STOCK BAJO

def obtener_productos_bajo_minimo():
    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        consulta = """
            SELECT
                id_producto,
                nombre,
                categoria,
                precio_venta,
                stock_actual,
                stock_minimo
            FROM PRODUCTO
            WHERE stock_actual <= stock_minimo
              AND activo = 1
            ORDER BY stock_actual ASC;
        """

        cursor.execute(consulta)
        productos = cursor.fetchall()

        return productos

    except Exception as error:
        print("Error al consultar productos con stock bajo:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()
