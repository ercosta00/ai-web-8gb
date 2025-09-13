# File: C:/Users/Utente/Documents/ai-web-8gb/run.py
# ================================================================
# Avvio backend GENESIS (FastAPI + Uvicorn)
# ================================================================

import uvicorn
import os
import sys
from dotenv import load_dotenv

# Carica le variabili dal file .env PRIMA di ogni altra cosa
load_dotenv()

if __name__ == "__main__":
    # Imposta il PYTHONPATH per permettere l'import di "server"
    project_root = os.path.dirname(os.path.abspath(__file__))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    # Avvia Uvicorn
    uvicorn.run(
        "server.app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
