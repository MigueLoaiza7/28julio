import sqlite3

DB_NAME = "taller.db"


def obtener_conexion():
    conexion = sqlite3.connect(DB_NAME)
    conexion.row_factory = sqlite3.Row
    return conexion


# 1. Crear la tabla estudiantes
def crear_tabla():

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS estudiantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            edad INTEGER,
            promedio REAL
        )
        """
    )

    conexion.commit()
    conexion.close()

    print("=== TABLA CREADA ===")


# 2. Insertar estudiantes
def insertar_estudiantes():

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    estudiantes = [
        ("Miguel", 20, 4.2),
        ("Ana", 22, 4.5),
        ("Carlos", 19, 3.8),
        ("Laura", 21, 4.7),
        ("Mateo", 23, 3.9)
    ]

    cursor.executemany(
        """
        INSERT INTO estudiantes (nombre, edad, promedio)
        VALUES (?, ?, ?)
        """,
        estudiantes
    )

    conexion.commit()
    conexion.close()

    print("=== ESTUDIANTES INSERTADOS ===")


# 3. Consultar todos los estudiantes
def consultar_estudiantes():

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM estudiantes")

    estudiantes = cursor.fetchall()

    print("\n=== TODOS LOS ESTUDIANTES ===")

    for estudiante in estudiantes:
        print(dict(estudiante))

    conexion.close()


# 4. Consultar estudiantes mayores de 20
def consultar_por_edad():

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        SELECT *
        FROM estudiantes
        WHERE edad > ?
        """,
        (20,)
    )

    estudiantes = cursor.fetchall()

    print("\n=== ESTUDIANTES MAYORES DE 20 ===")

    for estudiante in estudiantes:
        print(dict(estudiante))

    conexion.close()


# 5. Ordenar por promedio
def ordenar_por_promedio():

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        SELECT *
        FROM estudiantes
        ORDER BY promedio DESC
        """
    )

    estudiantes = cursor.fetchall()

    print("\n=== ORDENADOS POR PROMEDIO ===")

    for estudiante in estudiantes:
        print(dict(estudiante))

    conexion.close()


# 6. Mostrar los 3 mejores
def tres_mejores():

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        SELECT *
        FROM estudiantes
        ORDER BY promedio DESC
        LIMIT 3
        """
    )

    estudiantes = cursor.fetchall()

    print("\n=== TRES MEJORES ===")

    for estudiante in estudiantes:
        print(dict(estudiante))

    conexion.close()


# 7. Usar fetchone()
def buscar_uno():

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        SELECT *
        FROM estudiantes
        WHERE id = ?
        """,
        (1,)
    )

    estudiante = cursor.fetchone()

    print("\n=== FETCHONE ===")

    if estudiante:
        print(dict(estudiante))

    conexion.close()


# 8. UPDATE
def actualizar_estudiante():

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        UPDATE estudiantes
        SET promedio = ?
        WHERE id = ?
        """,
        (4.8, 1)
    )

    conexion.commit()

    print("\n=== ESTUDIANTE ACTUALIZADO ===")
    print("Filas modificadas:", cursor.rowcount)

    conexion.close()


# 9. DELETE
def eliminar_estudiante():

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        DELETE FROM estudiantes
        WHERE id = ?
        """,
        (5,)
    )

    conexion.commit()

    print("\n=== ESTUDIANTE ELIMINADO ===")
    print("Filas eliminadas:", cursor.rowcount)

    conexion.close()


# 10. Consulta vulnerable a inyección SQL
def consulta_insegura(nombre):

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    consulta = f"SELECT * FROM estudiantes WHERE nombre = '{nombre}'"

    print("\n=== CONSULTA INSEGURA ===")
    print("SQL:", consulta)

    cursor.execute(consulta)

    resultados = cursor.fetchall()

    for estudiante in resultados:
        print(dict(estudiante))

    conexion.close()


# 11. Consulta segura usando parámetros
def consulta_segura(nombre):

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    consulta = "SELECT * FROM estudiantes WHERE nombre = ?"

    print("\n=== CONSULTA SEGURA ===")
    print("SQL:", consulta)

    cursor.execute(
        consulta,
        (nombre,)
    )

    resultados = cursor.fetchall()

    for estudiante in resultados:
        print(dict(estudiante))

    conexion.close()


if __name__ == "__main__":

    crear_tabla()

    # No se ejecuta nuevamente para evitar duplicar estudiantes
    # insertar_estudiantes()

    consultar_estudiantes()
    consultar_por_edad()
    ordenar_por_promedio()
    tres_mejores()
    buscar_uno()
    actualizar_estudiante()
    eliminar_estudiante()

    consulta_segura("' OR '1'='1")