import sqlite3
import bcrypt

DB_NAME = "Store.db"


def obtener_conexion():
    conexion = sqlite3.connect(DB_NAME, check_same_thread=False)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON")
    return conexion


def crear_tablas():
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS categorias (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE,
            precio FLOAT,
            categoria_id INTEGER NOT NULL,
            FOREIGN KEY (categoria_id) REFERENCES categorias(id)
        )
        """
    )

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            nombre TEXT NOT NULL,
            password TEXT NOT NULL,
            rol TEXT NOT NULL
        )
        """
    )

    # Crear usuario administrador si no existe
    cursor.execute(
        "SELECT id FROM usuarios WHERE username = ?",
        ("admin",)
    )

    if cursor.fetchone() is None:
        password_admin = bcrypt.hashpw(
            "admin123".encode(),
            bcrypt.gensalt()
        ).decode()

        cursor.execute(
            """
            INSERT INTO usuarios (username, nombre, password, rol)
            VALUES (?, ?, ?, ?)
            """,
            (
                "admin",
                "Administrador",
                password_admin,
                "admin"
            )
        )

    cursor.execute(
        "SELECT id FROM usuarios WHERE username = ?",
        ("ana",)
    )

    if cursor.fetchone() is None:
        password_ana = bcrypt.hashpw(
            "ana123".encode(),
            bcrypt.gensalt()
        ).decode()

        cursor.execute(
            """
            INSERT INTO usuarios (username, nombre, password, rol)
            VALUES (?, ?, ?, ?)
            """,
            (
                "ana",
                "Ana Cliente",
                password_ana,
                "cliente"
            )
        )

    conexion.commit()
    conexion.close()

    print(f"[BD] Tablas verificadas en {DB_NAME}")