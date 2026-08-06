from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
import seguridad

router = APIRouter(prefix="/categoria", tags=["Categorias"])


class CategoriaEntrada(BaseModel):
    nombre: str


categorias = [
    {"id": 1, "nombre": "Perifericos"},
    {"id": 2, "nombre": "Pantallas"},
    {"id": 3, "nombre": "Audio"},
]


# GET (Público)
@router.get("")
def listar_categorias():
    return categorias


# POST (Requiere autenticación)
@router.post("", status_code=201)
def crear_categoria(
    categoria: CategoriaEntrada,
    usuario: dict = Depends(seguridad.obtener_usuario_actual)
):

    for c in categorias:
        if c["nombre"].lower() == categoria.nombre.lower():
            raise HTTPException(
                status_code=400,
                detail="La categoria ya existe"
            )

    nueva = {
        "id": len(categorias) + 1,
        "nombre": categoria.nombre
    }

    categorias.append(nueva)

    return {
        "mensaje": "Categoria creada",
        "categoria": nueva,
        "creado_por": usuario["username"]
    }


# PUT (Requiere autenticación)
@router.put("/{categoria_id}")
def actualizar_categoria(
    categoria_id: int,
    categoria: CategoriaEntrada,
    usuario: dict = Depends(seguridad.obtener_usuario_actual)
):

    for c in categorias:
        if c["id"] == categoria_id:
            c["nombre"] = categoria.nombre

            return {
                "mensaje": "Categoria actualizada",
                "categoria": c,
                "actualizado_por": usuario["username"]
            }

    raise HTTPException(
        status_code=404,
        detail="Categoria no encontrada"
    )


# DELETE (Solo administrador)
@router.delete("/{categoria_id}")
def eliminar_categoria(
    categoria_id: int,
    admin: dict = Depends(seguridad.requerir_admin)
):

    for c in categorias:
        if c["id"] == categoria_id:
            categorias.remove(c)

            return {
                "mensaje": "Categoria eliminada",
                "eliminado_por": admin["username"]
            }

    raise HTTPException(
        status_code=404,
        detail="Categoria no encontrada"
    )