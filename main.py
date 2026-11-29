from datetime import datetime
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient

app = FastAPI()

# Configuración de CORS para permitir peticiones desde cualquier cliente
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# ==========================================
# Configuración de Base de Datos
# ==========================================

# NOTA: Para despliegue, utilice la variable de entorno MONGO_URI:
client = MongoClient(os.environ["MONGO_URI"])

# TODO: Conectarse al cluster Admonsis para desarrollo local
# client = MongoClient("mongodb://<usuario>:<contraseña>@157.253.236.88:8087")
# client = MongoClient("mongodb://ISIS2304F10202620:jCsfPrNyDaHm@157.253.236.88:8087")

# TODO: Especificar el nombre de la base de datos asignada
# db = client["ISIS*******"]
db = client["ISIS2304F10202620"]
coleccion_comentarios = db["comentarios"]
coleccion_eventos = db["eventos"]

# ==========================================
# Endpoints
# ==========================================

@app.get("/")
def inicio():
    """Endpoint de verificación de estado."""
    return {"estado": "API funcionando correctamente"}

@app.get('/bares/{bar_id}/comentarios')
def get_comentarios(bar_id: int):
    """Retorna la lista de comentarios asociados a un bar."""
    documento = coleccion_comentarios.find_one({"id_bar": bar_id}, {"_id": 0, "comentarios": 1})
    comentarios = documento.get("comentarios", []) if documento else []
    return comentarios

@app.post('/bares/{bar_id}/comentarios')
def post_comentario(bar_id: int, datos: dict):
    """Crea un nuevo comentario para un bar específico."""
    datos['bar_id'] = bar_id
    datos['fecha'] = datetime.now().isoformat()

    coleccion_comentarios.update_one(
            {"id_bar": bar_id},
            {"$push": {"comentarios": datos}},
            upsert=True,
        )
    return {'mensaje': 'Comentario guardado'}


@app.get('/bares/{bar_id}/eventos')
def get_eventos(bar_id: int):
    """Retorna todos los eventos de un bar"""
    documento = coleccion_eventos.find_one({"id_bar": str(bar_id)}, {"_id": 0, "eventos": 1})
    eventos = documento.get("eventos", []) if documento else []
    return eventos


@app.post('/bares/{bar_id}/eventos')
def post_evento(bar_id: int, datos: dict):
    """Inserta un evento"""
    datos['bar_id'] = bar_id
    datos['fecha_creacion'] = datetime.now().isoformat()
    coleccion_eventos.update_one(
        {"id_bar": str(bar_id)},
        {"$push": {"eventos": datos}},
        upsert=True,
    )
    return {'mensaje': 'Evento guardado'}