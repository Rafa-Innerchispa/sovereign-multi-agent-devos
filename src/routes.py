import os
import sys
import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from qwen_mesh import QwenMeshCoordinator

# Rutas de raphiia-openai
sys.path.append('/home/rlopez/projects/raphiia-openai')
try:
    from raphiia_openai.notifications import evolution_client
    from raphiia_openai.memory import agent_messages
    HAS_RAPHIIA = True
except ImportError:
    HAS_RAPHIIA = False

router = APIRouter()
coordinator = QwenMeshCoordinator()
logger = logging.getLogger("sovereign-multi-agent-devos")

class MissionPayload(BaseModel):
    command: str
    use_mock: Optional[bool] = True
    lang: Optional[str] = "en"

@router.post("/mission")
async def execute_mission(payload: MissionPayload):
    from app import manager  # Evitar importaciones circulares para el ConnectionManager
    
    command = payload.command
    use_mock = payload.use_mock
    lang = payload.lang or "en"
    
    timestamp = datetime.now().strftime("%H:%M:%S")
    
    # Validaciones críticas de seguridad SRE para evitar inyección de código/comandos maliciosos en el prompt
    forbidden_tokens = [";", "&&", "||", "|", "`", "$", "rm ", "sudo", "chmod", "chown", "/etc/passwd"]
    for token in forbidden_tokens:
        if token in command:
            await manager.broadcast({
                "type": "error",
                "message": f"🔒 <b>SECURITY ALARM</b>: Forbidden pattern '{token}' detected in query. Command execution blocked.",
                "timestamp": timestamp
            })
            raise HTTPException(status_code=400, detail="Security validation failed. Dangerous patterns detected.")

    # 1. Orquestación Inicial (Qwen Max)
    orch_system = (
        f"You are the Master Orchestrator (Qwen-Max) in a Sovereign Multi-Agent DevOps Society. "
        f"Your task is to analyze the user's DevOps/SRE command: '{command}'. "
        f"You must dynamically coordinate a specialized group of agents to solve this. "
        f"Explain your master SRE plan and call NetExpert and DBExpert to negotiate and refine the solution. "
        f"Respond strictly in {lang}."
    )
    orch_prompt = f"Analyze and propose the master deployment/monitoring/debugging strategy for the following request: '{command}'"
    
    orch_response = await coordinator.get_agent_response(
        agent_name="Orchestrator",
        system_prompt=orch_system,
        prompt=orch_prompt,
        use_mock=use_mock
    )
    
    await manager.broadcast({
        "type": "system",
        "message": f"🏛️ <b>Orquestador (Qwen-Max)</b>:<br>{orch_response}",
        "timestamp": timestamp
    })

    # 2. Agente Experto de Red (Qwen Plus)
    net_system = (
        f"You are the Network and Infrastructure Expert (NetExpert - Qwen-Plus).\n"
        f"You must analyze the Orchestrator's plan and the user's command: '{command}'.\n"
        f"Provide the exact network layout, port configurations, routing, security (IPSec/SSL), and proxy configurations.\n"
        f"Respond strictly in {lang}."
    )
    net_prompt = f"Analyze the Orchestrator's strategy and propose the concrete networking blueprint for: '{command}'"
    
    net_response = await coordinator.get_agent_response(
        agent_name="NetExpert",
        system_prompt=net_system,
        prompt=net_prompt,
        use_mock=use_mock
    )
    
    await manager.broadcast({
        "type": "agent_turn",
        "message": f"🌐 <b>NetExpert (Qwen-Plus)</b>:<br>{net_response}",
        "timestamp": timestamp
    })

    # 3. Agente Experto de Base de Datos (Qwen Plus)
    db_system = (
        f"You are the Database & Persistence Expert (DBExpert - Qwen-Plus).\n"
        f"Analyze the Orchestrator's strategy, NetExpert's network proposal, and the user's command: '{command}'.\n"
        f"Propose the optimal storage, indexing, scaling, and database recovery plans.\n"
        f"Respond strictly in {lang}."
    )
    db_prompt = f"Propose the complete data persistence strategy considering NetExpert's layout: '{net_response[:500]}'"
    
    db_response = await coordinator.get_agent_response(
        agent_name="DBExpert",
        system_prompt=db_system,
        prompt=db_prompt,
        use_mock=use_mock
    )
    
    await manager.broadcast({
        "type": "agent_turn",
        "message": f"🗄️ <b>DBExpert (Qwen-Plus)</b>:<br>{db_response}",
        "timestamp": timestamp
    })

    # 4. Consolidación y Resolución (Qwen Max)
    res_system = (
        f"You are the Orchestrator (Qwen-Max) consolidating the final resolution.\n"
        f"Synthesize the proposals of NetExpert and DBExpert into a final, highly secure, production-ready DevOps recipe.\n"
        f"Respond strictly in {lang}."
    )
    res_prompt = f"Consolidate the final actionable DevOps recipe combining networking ({net_response[:500]}) and database ({db_response[:500]})."
    
    res_response = await coordinator.get_agent_response(
        agent_name="Orchestrator_Resolution",
        system_prompt=res_system,
        prompt=res_prompt,
        use_mock=use_mock
    )
    
    await manager.broadcast({
        "type": "success",
        "message": f"🏆 <b>Mesa Redonda Consolidada (Qwen-Max)</b>:<br>{res_response}",
        "timestamp": timestamp
    })

    # 5. Notificación Inteligente a WhatsApp de Rafael (Reutilizando raphiia-openai)
    if HAS_RAPHIIA:
        try:
            # Crear mensaje unificado para canalizar el Handoff
            agent_messages.create_agent_message(
                from_agent="GEMINI",
                target_agent="rafael",
                title=f"🚀 Enjambre Qwen: {command[:40]}...",
                body=f"Misión Multi-Agente completada de forma dinámica en {lang.upper()}.\n\n*Orden*: {command}\n\n*Receta consolidada*:\n{res_response[:400]}...",
                priority="high",
                related_project="sovereign-multi-agent-devos"
            )
            
            # Enviar mensaje a WhatsApp directo por Evolution API
            evolution_client.send_whatsapp(
                text=f"🏛️ *Sovereign DevOS (Qwen Swarm)*\n\nMisión Multi-Agente Dinámica Completada.\n\n*Orden*: {command}\n\n*Resultado final*:\n{res_response[:300]}...\n\nConsola en vivo: https://sovereign-devos.pcdoctor.ai"
            )
            logger.info("Notificación de WhatsApp e Inbox de Rafael despachada con éxito.")
        except Exception as ex:
            logger.error(f"Error despachando notificaciones síncronas reutilizadas: {str(ex)}")

    return {"status": "completed", "orchestrator_decision": res_response}
