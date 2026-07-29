from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/pedidos", tags=["Pedidos"])


class PedidoEntrada(BaseModel):
    cliente: str
    producto: str
    cantidad: int


pedidos = [
    {
        "id": 1,
        "cliente": "Juan Perez",
        "producto": "Teclado mecanico",
        "cantidad": 1
    }
]


@router.get("")
def listar_pedidos():
    return pedidos


@router.post("", status_code=201)
def crear_pedido(pedido: PedidoEntrada):

    nuevo = {
        "id": len(pedidos) + 1,
        "cliente": pedido.cliente,
        "producto": pedido.producto,
        "cantidad": pedido.cantidad
    }

    pedidos.append(nuevo)

    return nuevo


@router.put("/{pedido_id}")
def actualizar_pedido(pedido_id: int, pedido: PedidoEntrada):

    for p in pedidos:
        if p["id"] == pedido_id:
            p["cliente"] = pedido.cliente
            p["producto"] = pedido.producto
            p["cantidad"] = pedido.cantidad
            return p

    raise HTTPException(status_code=404, detail="Pedido no encontrado")


@router.delete("/{pedido_id}")
def eliminar_pedido(pedido_id: int):

    for p in pedidos:
        if p["id"] == pedido_id:
            pedidos.remove(p)
            return {"mensaje": "Pedido eliminado"}

    raise HTTPException(status_code=404, detail="Pedido no encontrado")