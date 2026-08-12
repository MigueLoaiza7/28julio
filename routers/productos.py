from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import seguridad

from database.db import obtener_conexion


router = APIRouter(
    prefix="/productos",
    tags=["Productos"]
)


class ProductosEntrada(BaseModel):
    nombre: str
    precio: float
    categoria_id: int

@router.get("")
def listar_productos():

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            p.id,
            p.nombre,
            p.precio,
            p.categoria_id,
            c.nombre AS categoria
        FROM productos p
        INNER JOIN categorias c
            ON p.categoria_id = c.id
    """)

    productos = [dict(producto) for producto in cursor.fetchall()]

    conexion.close()

    return productos

@router.get("/{id_producto}")
def obtener_producto(id_producto: int):

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT
            p.id,
            p.nombre,
            p.precio,
            p.categoria_id,
            c.nombre AS categoria
        FROM productos p
        INNER JOIN categorias c
            ON p.categoria_id = c.id
        WHERE p.id = ?
    """, (id_producto,))

    producto = cursor.fetchone()

    conexion.close()

    if producto is None:
        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado"
        )

    return dict(producto)


@router.post("", status_code=201)
def ingresar_producto(
    datos: ProductosEntrada,
    usuario: dict = Depends(seguridad.obtener_usuario_actual)
):

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT id FROM categorias WHERE id = ?",
        (datos.categoria_id,)
    )

    categoria = cursor.fetchone()

    if categoria is None:
        conexion.close()

        raise HTTPException(
            status_code=400,
            detail="La categoria no existe"
        )

    cursor.execute(
        "SELECT id FROM productos WHERE LOWER(nombre) = LOWER(?)",
        (datos.nombre,)
    )

    if cursor.fetchone():
        conexion.close()

        raise HTTPException(
            status_code=400,
            detail="El producto ya existe"
        )

    cursor.execute(
        """
        INSERT INTO productos (nombre, precio, categoria_id)
        VALUES (?, ?, ?)
        """,
        (
            datos.nombre,
            datos.precio,
            datos.categoria_id
        )
    )

    conexion.commit()

    nuevo_id = cursor.lastrowid

    cursor.execute(
        "SELECT nombre FROM categorias WHERE id = ?",
        (datos.categoria_id,)
    )

    categoria_creada = cursor.fetchone()

    nuevo_producto = {
        "id": nuevo_id,
        "nombre": datos.nombre,
        "precio": datos.precio,
        "categoria_id": datos.categoria_id,
        "categoria": categoria_creada["nombre"]
    }

    conexion.close()

    return {
        "mensaje": "Producto creado",
        "producto": nuevo_producto,
        "creado_por": usuario["username"]
    }


@router.put("/{id_producto}")
def actualizar_producto(
    id_producto: int,
    datos: ProductosEntrada,
    usuario: dict = Depends(seguridad.obtener_usuario_actual)
):

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        "SELECT id FROM productos WHERE id = ?",
        (id_producto,)
    )

    producto = cursor.fetchone()

    if producto is None:
        conexion.close()

        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado"
        )

    cursor.execute(
        "SELECT id FROM categorias WHERE id = ?",
        (datos.categoria_id,)
    )

    categoria = cursor.fetchone()

    if categoria is None:
        conexion.close()

        raise HTTPException(
            status_code=400,
            detail="La categoria no existe"
        )

    cursor.execute(
        """
        SELECT id
        FROM productos
        WHERE LOWER(nombre) = LOWER(?)
        AND id != ?
        """,
        (
            datos.nombre,
            id_producto
        )
    )

    if cursor.fetchone():
        conexion.close()

        raise HTTPException(
            status_code=400,
            detail="El producto ya existe"
        )

    cursor.execute(
        """
        UPDATE productos
        SET nombre = ?,
            precio = ?,
            categoria_id = ?
        WHERE id = ?
        """,
        (
            datos.nombre,
            datos.precio,
            datos.categoria_id,
            id_producto
        )
    )

    conexion.commit()

    cursor.execute(
        """
        SELECT
            p.id,
            p.nombre,
            p.precio,
            p.categoria_id,
            c.nombre AS categoria
        FROM productos p
        INNER JOIN categorias c
            ON p.categoria_id = c.id
        WHERE p.id = ?
        """,
        (id_producto,)
    )

    producto_actualizado = cursor.fetchone()

    conexion.close()

    return {
        "mensaje": "Producto actualizado",
        "producto": dict(producto_actualizado),
        "actualizado_por": usuario["username"]
    }

@router.delete("/{id_producto}")
def eliminar_producto(
    id_producto: int,
    admin: dict = Depends(seguridad.requerir_admin)
):

    conexion = obtener_conexion()
    cursor = conexion.cursor()

    cursor.execute(
        """
        SELECT
            p.id,
            p.nombre,
            p.precio,
            p.categoria_id,
            c.nombre AS categoria
        FROM productos p
        INNER JOIN categorias c
            ON p.categoria_id = c.id
        WHERE p.id = ?
        """,
        (id_producto,)
    )

    producto = cursor.fetchone()

    if producto is None:
        conexion.close()

        raise HTTPException(
            status_code=404,
            detail="Producto no encontrado"
        )

    cursor.execute(
        "DELETE FROM productos WHERE id = ?",
        (id_producto,)
    )

    conexion.commit()

    conexion.close()

    return {
        "mensaje": "Producto eliminado",
        "producto": dict(producto),
        "eliminado_por": admin["username"]
    }