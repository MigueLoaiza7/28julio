from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/clientes", tags=["Clientes"])


class ClienteEntrada(BaseModel):
    nombre: str
    correo: str


clientes = [
    {"id": 1, "nombre": "Juan Perez", "correo": "juan@gmail.com"},
    {"id": 2, "nombre": "Maria Lopez", "correo": "maria@gmail.com"}
]


@router.get("")
def listar_clientes():
    return clientes


@router.post("", status_code=201)
def crear_cliente(cliente: ClienteEntrada):

    for c in clientes:
        if c["correo"].lower() == cliente.correo.lower():
            raise HTTPException(status_code=404, detail="El cliente ya existe")

    nuevo = {
        "id": len(clientes) + 1,
        "nombre": cliente.nombre,
        "correo": cliente.correo
    }

    clientes.append(nuevo)

    return nuevo


@router.put("/{cliente_id}")
def actualizar_cliente(cliente_id: int, cliente: ClienteEntrada):

    for c in clientes:
        if c["id"] == cliente_id:
            c["nombre"] = cliente.nombre
            c["correo"] = cliente.correo
            return c

    raise HTTPException(status_code=404, detail="Cliente no encontrado")


@router.delete("/{cliente_id}")
def eliminar_cliente(cliente_id: int):

    for c in clientes:
        if c["id"] == cliente_id:
            clientes.remove(c)
            return {"mensaje": "Cliente eliminado"}

    raise HTTPException(status_code=404, detail="Cliente no encontrado")