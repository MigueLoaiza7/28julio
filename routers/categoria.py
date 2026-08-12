from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import seguridad
from database.db import obtener_conexion

router = APIRouter(
    prefix="/categoria",
    tags=["Categorias"]
)


class CategoriaEntrada(BaseModel):
    nombre: str


# ============================================================
# GET - Listar todas las categorías - Público
# ============================================================

@router.get("")
def listar_categorias():

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        SELECT id, nombre
        FROM categorias
        """
    )

    categorias = [
        dict(c)
        for c in cursor.fetchall()
    ]

    conexion.close()

    return categorias


# ============================================================
# GET - Obtener una categoría por ID - Público
# ============================================================

@router.get("/{categoria_id}")
def obtener_categoria(categoria_id: int):

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        SELECT id, nombre
        FROM categorias
        WHERE id = ?
        """,
        (categoria_id,)
    )

    categoria = cursor.fetchone()

    conexion.close()

    if categoria is None:
        raise HTTPException(
            status_code=404,
            detail="Categoria no encontrada"
        )

    return dict(categoria)


# ============================================================
# POST - Crear categoría - Requiere autenticación
# ============================================================

@router.post("", status_code=201)
def crear_categoria(
    categoria: CategoriaEntrada,
    usuario: dict = Depends(
        seguridad.obtener_usuario_actual
    )
):

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    # Comprobar si ya existe
    cursor.execute(
        """
        SELECT id
        FROM categorias
        WHERE LOWER(nombre) = LOWER(?)
        """,
        (categoria.nombre,)
    )

    if cursor.fetchone():
        conexion.close()

        raise HTTPException(
            status_code=400,
            detail="La categoria ya existe"
        )

    # Insertar categoría
    cursor.execute(
        """
        INSERT INTO categorias (nombre)
        VALUES (?)
        """,
        (categoria.nombre,)
    )

    conexion.commit()

    nueva_id = cursor.lastrowid

    nueva = {
        "id": nueva_id,
        "nombre": categoria.nombre
    }

    conexion.close()

    return {
        "mensaje": "Categoria creada",
        "categoria": nueva,
        "creado_por": usuario["username"]
    }


# ============================================================
# PUT - Actualizar categoría - Requiere autenticación
# ============================================================

@router.put("/{categoria_id}")
def actualizar_categoria(
    categoria_id: int,
    categoria: CategoriaEntrada,
    usuario: dict = Depends(
        seguridad.obtener_usuario_actual
    )
):

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    # Comprobar que existe
    cursor.execute(
        """
        SELECT id
        FROM categorias
        WHERE id = ?
        """,
        (categoria_id,)
    )

    if not cursor.fetchone():
        conexion.close()

        raise HTTPException(
            status_code=404,
            detail="Categoria no encontrada"
        )

    # Comprobar que el nuevo nombre no
    # pertenezca a otra categoría
    cursor.execute(
        """
        SELECT id
        FROM categorias
        WHERE LOWER(nombre) = LOWER(?)
        AND id != ?
        """,
        (categoria.nombre, categoria_id)
    )

    if cursor.fetchone():
        conexion.close()

        raise HTTPException(
            status_code=400,
            detail="La categoria ya existe"
        )

    # Actualizar
    cursor.execute(
        """
        UPDATE categorias
        SET nombre = ?
        WHERE id = ?
        """,
        (categoria.nombre, categoria_id)
    )

    conexion.commit()

    conexion.close()

    return {
        "mensaje": "Categoria actualizada",
        "categoria": {
            "id": categoria_id,
            "nombre": categoria.nombre
        },
        "actualizado_por": usuario["username"]
    }


# ============================================================
# DELETE - Eliminar categoría - Solo administrador
# ============================================================

@router.delete("/{categoria_id}")
def eliminar_categoria(
    categoria_id: int,
    admin: dict = Depends(
        seguridad.requerir_admin
    )
):

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    # Comprobar que existe
    cursor.execute(
        """
        SELECT id
        FROM categorias
        WHERE id = ?
        """,
        (categoria_id,)
    )

    if not cursor.fetchone():
        conexion.close()

        raise HTTPException(
            status_code=404,
            detail="Categoria no encontrada"
        )

    # Eliminar
    cursor.execute(
        """
        DELETE FROM categorias
        WHERE id = ?
        """,
        (categoria_id,)
    )

    conexion.commit()

    conexion.close()

    return {
        "mensaje": "Categoria eliminada",
        "eliminado_por": admin["username"]
    }


# ============================================================
# GET - Productos de una categoría mediante JOIN
# ============================================================

@router.get("/{categoria_id}/productos")
def productos_de_categoria(categoria_id: int):

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    # Comprobar que la categoría existe
    cursor.execute(
        """
        SELECT id, nombre
        FROM categorias
        WHERE id = ?
        """,
        (categoria_id,)
    )

    categoria = cursor.fetchone()

    if categoria is None:
        conexion.close()

        raise HTTPException(
            status_code=404,
            detail="Categoria no encontrada"
        )

    # JOIN entre categorias y productos
    cursor.execute(
        """
        SELECT
            productos.id,
            productos.nombre,
            productos.precio,
            categorias.nombre AS categoria
        FROM productos
        JOIN categorias
            ON productos.categoria_id = categorias.id
        WHERE categorias.id = ?
        """,
        (categoria_id,)
    )

    productos = [
        dict(producto)
        for producto in cursor.fetchall()
    ]

    conexion.close()

    return {
        "categoria": dict(categoria),
        "productos": productos
    }