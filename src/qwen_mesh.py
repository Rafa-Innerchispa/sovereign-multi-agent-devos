import os
import json
import asyncio
from typing import Dict, Any, List, Optional
import httpx
import logging
from openai import AsyncOpenAI

logger = logging.getLogger("sovereign-multi-agent-devos")

class QwenMeshCoordinator:
    """
    Orquestador principal y Gateway del enjambre de agentes.
    Soporta inferencia 100% local en Ollama (Costo $0) y switch transparente a Qwen Cloud.
    """
    def __init__(self):
        # Configuración Cloud (Alibaba DashScope)
        self.cloud_enabled = os.getenv("QWEN_CLOUD_ENABLED", "false").lower() == "true"
        self.api_key = os.getenv("QWEN_API_KEY", "")
        self.api_base = os.getenv("QWEN_API_BASE", "https://dashscope-intl.aliyuncs.com/compatible-mode/v1")
        self.cloud_max = os.getenv("QWEN_MODEL_DASHBOARD", "qwen-max-latest")
        self.cloud_plus = os.getenv("QWEN_MODEL_AGENT", "qwen-plus")
        self.cloud_coder = os.getenv("QWEN_MODEL_CODER", "qwen-turbo")
        
        # Configuración Local (Ollama Ryzene .5)
        self.ollama_url = os.getenv("OLLAMA_AMD_URL", "http://192.168.1.5:11434")
        self.local_max = os.getenv("LOCAL_LLM_MODEL", "qwen2.5:14b-instruct-q4_K_M")
        self.local_coder = os.getenv("LOCAL_LLM_CODER", "qwen2.5-coder:7b")
        self.local_router = os.getenv("LOCAL_LLM_ROUTER", "qwen2.5:7b")

        # Inicializar cliente OpenAI compatible si se autoriza cloud
        if self.cloud_enabled and self.api_key:
            self.client = AsyncOpenAI(api_key=self.api_key, base_url=self.api_base)
            logger.info("📡 Qwen Cloud API habilitada y lista para producción.")
        else:
            self.client = None
            logger.info("🖥️ Modo local-first activo: derivando toda la inferencia a Ollama.")

    async def get_agent_response(self, agent_name: str, system_prompt: str, prompt: str, use_mock: bool = False) -> str:
        """
        Obtiene la respuesta del modelo correspondiente de manera asíncrona y real (local/nube).
        """
        if use_mock:
            await asyncio.sleep(1.5)
            return self._generate_mock_debate_turn(agent_name, prompt)

        if self.cloud_enabled and self.client:
            # Flujo Cloud (API Oficial de Alibaba Cloud)
            model = self.cloud_plus
            if agent_name in ("Orchestrator", "Orchestrator_Resolution", "Arbitrator"):
                model = self.cloud_max
            elif "coder" in agent_name.lower() or "sandbox" in agent_name.lower():
                model = self.cloud_coder

            try:
                response = await self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.6,
                    max_tokens=2000
                )
                return response.choices[0].message.content
            except Exception as e:
                logger.error(f"Fallo en Qwen Cloud API para {agent_name}: {str(e)}. Intentando fallback local...")

        # Flujo Local (Ollama Inferencia SRE Real a Coste $0)
        local_model = self.local_max
        if agent_name in ("Router", "Triage"):
            local_model = self.local_router
        elif "coder" in agent_name.lower() or "sandbox" in agent_name.lower():
            local_model = self.local_coder

        payload = {
            "model": local_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            "options": {
                "temperature": 0.5,
                "num_predict": 1500
            },
            "stream": False
        }

        try:
            async with httpx.AsyncClient(timeout=45.0) as client:
                r = await client.post(f"{self.ollama_url}/api/chat", json=payload)
                if r.status_code == 200:
                    data = r.json()
                    return data.get("message", {}).get("content", "")
                else:
                    return f"[Ollama Error {r.status_code}]: No se pudo procesar la inferencia local."
        except Exception as e:
            logger.error(f"Error de conexión con Ollama en {self.ollama_url}: {str(e)}")
            return f"[Offline Exception]: Ollama local no responde en {self.ollama_url}. Verifique la máquina .5."

    def _generate_mock_debate_turn(self, agent_name: str, prompt: str) -> str:
        """Generador de debate sintético para testeo rápido a costo $0."""
        prompt_lower = prompt.lower()
        if "red" in prompt_lower or "network" in prompt_lower or "port" in prompt_lower:
            if agent_name == "Orchestrator":
                return "🏛️ [Orquestador Qwen-Max]: He analizado la colisión de subredes propuesta. Procederemos a abrir un debate síncrono entre el Experto de Red y el Experto de Base de Datos para encontrar el equilibrio entre latencia y consistencia."
            elif "net" in agent_name.lower() or "red" in agent_name.lower():
                return "🌐 [NetExpert Qwen-Plus]: Recomiendo implementar un túnel IPSec redundante entre los nodos del servidor. La topología de red actual requiere segmentación estricta y aislamiento de los puertos :8100 y :8230."
            elif "database" in agent_name.lower() or "db" in agent_name.lower():
                return "🗄️ [DBExpert Qwen-Plus]: Desde la perspectiva de base de datos, el túnel IPSec es aceptable siempre que mantengamos el pool de conexiones Mongo activo con un heartbeat de 5 segundos para evitar timeouts de red síncronos."
        
        # Respuesta genérica de simulación inteligente
        return f"🤖 [{agent_name} - Qwen Simulator]: Analizando el comando '{prompt}'. Todo el ecosistema opera bajo estándares DevOps SRE soberanos."

