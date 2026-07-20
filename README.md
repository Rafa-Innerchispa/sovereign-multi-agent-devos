# 🏛️ Sovereign DevOps Swarm (Qwen Agent Society)

> **Winning Submission for Qwen Cloud Hackathon 2026 — Track 3: Agent Society**  
> A Local-First, Cyber-Physical SRE Swarm executing real host diagnostics under Human-in-the-Loop (HITL) WhatsApp and Web supervision.

---

## 🌌 Project Overview

**Sovereign DevOps Swarm** is a multi-agent society built using Qwen and Ollama models that acts as a secure, cooperative SRE (Site Reliability Engineer) control plane. Rather than running in an isolated sandbox, this swarm is physically integrated with the host server, scanning network sockets, identifying conflicts, and executing safe diagnostics—all under strict human supervision (HITL) via a real-time WebSocket dashboard and Evolution WhatsApp API.

```mermaid
graph TD
    A[Human Request / Voice Command] -->|HTTPS / WebSocket| B(Orchestrator Qwen-Max)
    B -->|Analyzes SRE Host Evidence| C{Agent Debate Area}
    C -->|High Containment Policy| D[NetExpert Qwen-Coder]
    C -->|High Availability Policy| E[DBExpert Qwen-Plus]
    D & E -->|Architectural Conflict| F(Arbitrator Ollama / Qwen-Plus)
    F -->|Consolidated SRE Recipe| G[Human-in-the-Loop HITL Gate]
    G -->|Approve via WhatsApp / Web| H[Real Host Command Executed: ss -tulpn]
    H -->|Live Terminal Broadcast| I[WebSocket Frontend Console]
```

---

## 🌟 Key Innovations

### 1. Agent-to-Agent (A2A) Cooperative Conflict Resolution
The swarm features specialised agents with diametrically opposed operating philosophies to replicate real engineering trade-offs:
*   **Orchestrator (`qwen-max` / `qwen2.5:14b`):** Decouples user requests and gathers system port facts from MongoDB and network sockets.
*   **NetExpert (`qwen-turbo` / `qwen2.5-coder:7b`):** Advocates for high-security isolation, firewalling inactive ports, and immediate service teardown to prevent intrusions.
*   **DBExpert (`qwen-plus` / `qwen2.5:14b`):** Prioritizes database high-availability, protesting connection timeouts, and insisting on open network bridges.
*   **Arbitrator (`qwen-plus` / `Ollama local`):** Weighs both arguments and generates a balanced **Hybrid SRE deployment recipe** (e.g., local secure socket bindings or Cloudflare Tunnels).

### 2. Dual-Node Local GPU-Accelerated Architecture (Cost $0)
*   **Local-First Efficiency:** While development and diagnostic loops run locally, the coordinator utilizes local GPU-accelerated Ollama models (`127.0.0.1:11434`) on the host server, resulting in **100% cloud cost avoidance (cost $0)** and sub-11s execution times.
*   **Transparent Hybrid Switch:** A simple toggle in the `.env` configuration file seamlessly switches inference between local GPU models and Alibaba Cloud’s official paid DashScope API (`qwen-max` and `qwen-plus`).

### 3. Cyber-Physical SRE Hardware Execution
Once a DevOps recipe is consolidated by the Arbitrator, it enters a locked state (`pending_approval`). The human operator (Rafael) can approve or reject the plan via:
*   An interactive dark-mode dashboard running on **WebSockets**.
*   A secure WhatsApp message dispatched via **Evolution API**.

Upon approval, the backend executes a real, safe diagnostic command on the physical server (`ss -tulpn`) and streams the terminal output live to the web console, proving that the agents are physically integrated with the hardware.

---

## 🛠️ Technology Stack
*   **Core Backend:** FastAPI, WebSockets, Python 3.12
*   **Agent Models:** Qwen Cloud API (DashScope) & Ollama Local (qwen2.5:14b, qwen2.5-coder:7b)
*   **Persistence & Coordination:** MongoDB (`pcdoctor_swarm`)
*   **Networking & Gateway:** Cloudflare Tunnels (`cloudflared` CNAME routing), ngrok
*   **Integrations:** Evolution API (WhatsApp notifications)

---

## ⚙️ Quick Start

### 1. Configuration (`.env`)
Create a `.env` file in the root directory:
```env
# Cloud Integration (Alibaba DashScope)
QWEN_CLOUD_ENABLED=false
QWEN_API_KEY="your_api_key"
QWEN_API_BASE="https://dashscope-intl.aliyuncs.com/compatible-mode/v1"

# Local GPU Inference (Ollama)
OLLAMA_AMD_URL="http://127.0.0.1:11434"
LOCAL_LLM_MODEL="qwen2.5:14b-instruct-q4_K_M"
LOCAL_LLM_CODER="qwen2.5-coder:7b"
LOCAL_LLM_ROUTER="qwen2.5:7b"

# Host Port
PORT=8230
```

### 2. Start the Swarm Server
```bash
source venv/bin/activate
python3 -m uvicorn app:app --app-dir ./src --host 0.0.0.0 --port 8230 --reload
```

---

## 🏆 Hackathon Submission Notes
*   **Code Quality:** Highly modular architecture separating the agent coordinator (`qwen_mesh.py`), routing controllers (`routes.py`), and real-time frontend interfaces (`templates/index.html`).
*   **Bilingual Localization:** Fully localized dashboard. Changing the language toggle between English and Spanish instantly translates UI labels, the swarm flowchart, and even the backend-generated agent logs.
