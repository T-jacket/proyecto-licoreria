
from conexion import conectar


# ==========================================
# 1. RESUMEN DE VENTAS
# ==========================================

def obtener_resumen_ventas():
    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                COUNT(*) AS total_ventas,
                COALESCE(SUM(unidades_vendidas), 0) AS unidades_vendidas,
                COALESCE(SUM(total_venta), 0) AS ingresos_totales
            FROM vista_resumen_ventas;
        """)

        return cursor.fetchone()

    except Exception as error:
        print("Error al obtener resumen de ventas:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


# ==========================================
# 2. PRODUCTOS MAS VENDIDOS
# ==========================================

def obtener_productos_mas_vendidos():
    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                p.id_producto,
                p.nombre,
                SUM(dv.cantidad) AS unidades_vendidas
            FROM DETALLE_VENTA dv
            INNER JOIN PRODUCTO p
                ON dv.id_producto = p.id_producto
            GROUP BY
                p.id_producto,
                p.nombre
            ORDER BY unidades_vendidas DESC;
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Error al consultar productos mas vendidos:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()


# ==========================================
# 3. HISTORIAL DE MOVIMIENTOS
# ==========================================

def obtener_movimientos_inventario():
    conexion = conectar()

    if conexion is None:
        return None

    cursor = None

    try:
        cursor = conexion.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                m.id_movimiento,
                p.nombre AS producto,
                m.tipo_movimiento,
                m.cantidad,
                m.stock_anterior,
                m.stock_nuevo,
                m.fecha_movimiento,
                m.motivo
            FROM MOVIMIENTO_INVENTARIO m
            INNER JOIN PRODUCTO p
                ON m.id_producto = p.id_producto
            ORDER BY m.fecha_movimiento DESC,
                     m.id_movimiento DESC
            LIMIT 20;
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Error al consultar movimientos:", error)
        return None

    finally:
        if cursor is not None:
            cursor.close()

        conexion.close()
