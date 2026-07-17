#!/bin/bash
# Script de arranque para Sovereign Multi-Agent DevOps (Qwen Swarm)
# Operando bajo el puerto canónico :8230

PROJECT_DIR="/home/rlopez/projects/sovereign-multi-agent-devos"
VENV_DIR="$PROJECT_DIR/venv"

echo "🏛️ Iniciando Sovereign Multi-Agent DevOps..."
cd "$PROJECT_DIR"

if [ -f "$VENV_DIR/bin/activate" ]; then
    source "$VENV_DIR/bin/activate"
else
    echo "⚠️ Entorno virtual no encontrado en $VENV_DIR. Iniciando con Python del sistema..."
fi

# Iniciar Uvicorn con recarga automática para desarrollo escuchando en la IP del servidor Ralphi IA
python3 -m uvicorn app:app --app-dir "$PROJECT_DIR/src" --host 192.168.1.4 --port 8230 --reload
