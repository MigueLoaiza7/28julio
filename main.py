from fastapi import FastAPI
from routers import productos
from routers import categoria
from routers import clientes
from routers import pedidos

app = FastAPI(
    title="API de la Tienda",
    description="CRUD de productos y categorias organizado en varios archivos",
    version="2.0.0"
)

app.include_router(productos.router)
app.include_router(categoria.router)
app.include_router(clientes.router)
app.include_router(pedidos.router)


@app.get("/", tags=["Inicio"])
def inicio():
    return {"Mensaje": "Api Tienda"}