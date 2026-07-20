import os
import sys
import logging
import asyncio
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from dotenv import load_dotenv

# Asegurar que podemos importar módulos locales
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Intentar importar el cliente de notificaciones de raphiia-openai de manera dinámica
sys.path.append('/home/rlopez/projects/raphiia-openai')
try:
    from raphiia_openai.notifications import evolution_client
    from raphiia_openai.memory import agent_messages
    HAS_RAPHIIA_INTEGRATION = True
except ImportError:
    HAS_RAPHIIA_INTEGRATION = False

# Cargar variables de entorno
load_dotenv(dotenv_path="/home/rlopez/projects/sovereign-multi-agent-devos/.env")

# Configurar logs
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("sovereign-multi-agent-devos")

app = FastAPI(
    title="Sovereign Multi-Agent DevOps (Qwen)",
    description="Track 3 - Mesh A2A de Alto Rendimiento operando sobre Qwen Cloud API"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servir static y templates
static_dir = "/home/rlopez/projects/sovereign-multi-agent-devos/static"
templates_dir = "/home/rlopez/projects/sovereign-multi-agent-devos/templates"
os.makedirs(static_dir, exist_ok=True)
os.makedirs(templates_dir, exist_ok=True)

app.mount("/static", StaticFiles(directory=static_dir), name="static")
templates = Jinja2Templates(directory=templates_dir)
# Deshabilitar la caché de plantillas para evitar colisiones con el request dict de starlette/fastapi
templates.env.cache = None

# Conectores WebSocket para logs y streams de agentes en vivo
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: Dict[str, Any]):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass

manager = ConnectionManager()

# Registrar el router de misiones multi-agente
from routes import router as mission_router
app.include_router(mission_router, prefix="/api/v1")

class CommandPayload(BaseModel):
    command: str
    target_agents: Optional[List[str]] = ["all"]
    use_mock: Optional[bool] = True

from fastapi import Request

@app.get("/")
async def root(request: Request):
    # Renderizar index.html pasando el diccionario de contexto correcto de Starlette
    try:
        qwen_cloud_enabled = os.getenv("QWEN_CLOUD_ENABLED", "false").lower() == "true"
        active_engine = "Qwen Cloud (Alibaba)" if qwen_cloud_enabled else "Ollama Local (GPU)"
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "active_engine": active_engine,
                "qwen_cloud_enabled": qwen_cloud_enabled
            }
        )
    except Exception as e:
        import traceback
        logger.error(traceback.format_exc())
        return {
            "status": "online",
            "service": "Sovereign Multi-Agent DevOps",
            "engine": "Qwen Cloud Multi-Agent Mesh",
            "has_raphiia_integration": HAS_RAPHIIA_INTEGRATION,
            "port": int(os.getenv("PORT", 8230)),
            "error_rendering": str(e)
        }

@app.get("/status")
async def status():
    return {
        "status": "healthy",
        "has_raphiia_integration": HAS_RAPHIIA_INTEGRATION,
        "qwen_config": {
            "api_base": os.getenv("QWEN_API_BASE"),
            "models": {
                "dashboard": os.getenv("QWEN_MODEL_DASHBOARD"),
                "agent": os.getenv("QWEN_MODEL_AGENT"),
                "coder": os.getenv("QWEN_MODEL_CODER")
            }
        }
    }

@app.websocket("/ws/logs")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Enviar mensaje de bienvenida
        await websocket.send_json({
            "type": "system",
            "message": "Enjambre Multi-Agente Qwen conectado y listo para dialogar.",
            "timestamp": "CONNECT"
        })
        while True:
            data = await websocket.receive_text()
            # Escuchar posibles comandos del cliente si es necesario
    except WebSocketDisconnect:
        manager.disconnect(websocket)
