# 🏛️ Sovereign Multi-Agent DevOps (Qwen Agent Society)

**Proyecto:** Qwen Agent Society — Track 3 (Mesh A2A de Alto Rendimiento)  
**Entidad Principal:** PC Doctor S.A.  
**Ruta del Repositorio:** `/home/rlopez/projects/sovereign-multi-agent-devos`

---

## 🧭 1. Matriz de Reutilización: KEEP / ADAPT / REWRITE

Basándonos en la auditoría del proyecto histórico `amd-ralfiia-hybrid-ops-copilot`, hemos diseñado esta matriz para acelerar la construcción y evitar duplicidades:

| Componente | Origen | Estado SRE | Acción y Justificación |
| :--- | :--- | :--- | :--- |
| **Consola UI (Nginx/HTML)** | `innerspark-swarm-os-cursor-local` | **KEEP** | Mantener la hermosa interfaz de consola oscura con toggle ES/EN, pero adaptada para pintar los logs del enjambre Qwen en tiempo real. |
| **Conector Evolution API** | `raphiia-openai/notifications` | **KEEP** | Utilizar tu Evolution API unificada del servidor para despachar las notificaciones directas al WhatsApp de Rafael. |
| **Routing Híbrido** | `amd-ralfiia-hybrid-ops-copilot` | **ADAPT** | Adaptar el enrutador local-vs-nube para que derive las tareas a **Qwen Cloud API (Alibaba)** para análisis complejos, y a **Ollama Local (Ryzen 5700G en .5)** para tareas repetitivas a coste $0. |
| **Arquitectura de Agentes** | `hackathon_band` | **REWRITE** | Reescribir el flujo multi-agente para centrarlo estrictamente en el **Track 3 de Qwen**: Agents dialogando, negociando, resolviendo conflictos técnicos de red, y demostrando eficiencia measurable vs Single-Agent. |

---

## 🤖 2. ¿Qué modelo de Qwen escoger en Alibaba Cloud (Qwen Cloud)?

Para el desarrollo del Hackatón, Alibaba Cloud ofrece una excelente variedad de modelos a través de su API compatible con OpenAI (`https://dashscope-intl.aliyuncs.com/compatible-mode/v1`). Estos son los modelos que dejaremos parametrizados para cada rol:

1.  **`qwen-max-latest` (Qwen Max):**
    *   *Uso:* El cerebro estratégico. Lo usaremos para el agente orquestador principal que planifica las misiones, resuelve conflictos de red complejos y toma las decisiones ejecutivas.
2.  **`qwen-plus` (Qwen Plus):**
    *   *Uso:* Agentes de diálogo y negociación. Es extremadamente rápido y balanceado, ideal para que los agentes debatan y argumenten sobre configuraciones de red y bases de datos.
3.  **`qwen-turbo` / `qwen2.5-coder:7b` (Qwen Coder):**
    *   *Uso:* Generación y corrección de código de forma modular en el Sandbox local.

---

## 🌐 3. Publicación Externa y Despliegue (Bypass de ngrok a Cloudflare pcdoctor.ai)

En lugar de usar el túnel de ngrok tradicional (que puede ser inestable o lento), **utilizaremos el túnel de Cloudflare (`cloudflared`)** que ya tienes configurado en tu servidor. 
*   Mapearemos y expondremos el nuevo puerto del servicio (**`:8230`**) bajo tu dominio canónico oficial:
    `https://sovereign-devos.pcdoctor.ai` (o el subdominio que elijas dentro de `pcdoctor.ai`).
*   Esto resolverá el problema de los micrófonos bloqueados por HTTPS en LAN, garantizándote un entorno seguro, rápido y bajo tu soberanía absoluta.
