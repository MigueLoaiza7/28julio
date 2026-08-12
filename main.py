from fastapi import FastAPI
from routers import auth
from routers import productos
from routers import categoria
from routers import clientes
from routers import pedidos
from database.db import obtener_conexion, crear_tablas

app = FastAPI(
    title="API de la Tienda",
    description="CRUD de productos y categorías organizado en varios archivos",
    version="2.0.0"
)

crear_tablas()

conexion = obtener_conexion()


app.include_router(auth.router)
app.include_router(productos.router)
app.include_router(categoria.router)
app.include_router(clientes.router)
app.include_router(pedidos.router)


@app.get("/", tags=["Inicio"])
def inicio():
    return {"Mensaje": "API Tienda"}