# =================================================================
# AI-Web-8GB - Router per Query SQL (Placeholder)
# Definisce un endpoint per eseguire query SQL dirette, se necessario in futuro.
# =================================================================

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any

# Importa il nostro gestore del database
from server import repo

router = APIRouter(prefix="/sql", tags=["SQL"])

class SQLBody(BaseModel):
    sql: str
    params: Optional[Dict[str, Any]] = None
    limit: int = 1000

@router.post("/query")
async def sql_query(body: SQLBody):
    """
    Endpoint segnaposto per future funzionalità di query SQL.
    Attualmente disabilitato per sicurezza.
    """
    # Questa funzione è volutamente non implementata.
    # L'esecuzione di SQL arbitrario da un'API è un rischio per la sicurezza
    # e richiede un'attenta implementazione (es. query in sola lettura, permessi, etc.)
    raise HTTPException(
        status_code=501, 
        detail="Endpoint SQL non ancora implementato."
    )


