from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import seguridad

router = APIRouter(prefix="/productos", tags=["Productos"])


class ProductosEntrada(BaseModel):
    nombre: str
    precio: float
    categoria: str


productos = [
    {"id": 1, "nombre": "Teclado mecanico", "precio": 120000, "categoria": "Perifericos"},
    {"id": 2, "nombre": "Mouse gamer", "precio": 85000, "categoria": "Perifericos"},
    {"id": 3, "nombre": "Monitor 24", "precio": 650000, "categoria": "Pantallas"}
]


# GET Público
@router.get("")
def listar_productos():
    return productos


# POST Requiere autenticación
@router.post("", status_code=201)
def ingresar_productos(
    datos: ProductosEntrada,
    usuario: dict = Depends(seguridad.obtener_usuario_actual)
):
    nuevo_producto = {
        "id": len(productos) + 1,
        "nombre": datos.nombre,
        "precio": datos.precio,
        "categoria": datos.categoria
    }

    productos.append(nuevo_producto)

    return {
        "mensaje": "Producto creado",
        "producto": nuevo_producto,
        "creado_por": usuario["username"]
    }


# PUT Requiere autenticación
@router.put("/{id_producto}")
def actualizar_productos(
    id_producto: int,
    datos: ProductosEntrada,
    usuario: dict = Depends(seguridad.obtener_usuario_actual)
):
    for producto in productos:
        if producto["id"] == id_producto:
            producto["nombre"] = datos.nombre
            producto["precio"] = datos.precio
            producto["categoria"] = datos.categoria

            return {
                "mensaje": "Producto actualizado",
                "producto": producto,
                "actualizado_por": usuario["username"]
            }

    raise HTTPException(
        status_code=404,
        detail="Producto no encontrado"
    )


# DELETE Solo administrador
@router.delete("/{id_producto}")
def eliminar_productos(
    id_producto: int,
    admin: dict = Depends(seguridad.requerir_admin)
):
    for producto in productos:
        if producto["id"] == id_producto:
            productos.remove(producto)

            return {
                "mensaje": "Producto eliminado",
                "producto": producto,
                "eliminado_por": admin["username"]
            }

    raise HTTPException(
        status_code=404,
        detail="Producto no encontrado"
    )