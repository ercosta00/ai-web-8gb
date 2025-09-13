# File: server/repo.py
# =================================================================
# AI-Web Truth Engine - Gestore della Memoria (Repository)
# Questo modulo è l'unico punto di contatto con il database.
# =================================================================

import os
import asyncio
from contextlib import contextmanager
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session

# Importiamo la planimetria e le impostazioni
from server.models import Base, ChatLog
# Per ora non abbiamo una config centralizzata, la inseriremo dopo.
# Per semplicità, definiamo qui l'URL del database.
DATABASE_URL = "sqlite:///./data/ai_consciousness.db"

# L'engine è il "motore" che parla con il database
engine = create_engine(
    DATABASE_URL,
    future=True,
    connect_args={"check_same_thread": False} # Necessario per SQLite
)

# La SessionLocal è una "fabbrica" di connessioni al database
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, future=True)

def init_db() -> None:
    """
    Inizializza il database. Crea la cartella dei dati e le tabelle.
    """
    # Assicura che la cartella per il file del database esista
    db_dir = os.path.dirname(DATABASE_URL.split("sqlite:///")[-1])
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
        print(f"[Database] Cartella dati assicurata: {db_dir}")

    # Crea tutte le tabelle definite in models.py
    Base.metadata.create_all(engine)
    print(f"[Database] Memoria inizializzata e pronta.")

@contextmanager
def get_db_session() -> Session:
    """
    Un modo sicuro per ottenere e chiudere una sessione del database.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def add_chat_log(session_id: str, role: str, content: str) -> None:
    """
    Salva un messaggio nella memoria (database) in modo asincrono.
    """
    new_log = ChatLog(session_id=session_id, role=role, content=content)
    
    def _save_to_db():
        """Funzione sincrona che esegue l'operazione sul DB."""
        with get_db_session() as db:
            db.add(new_log)
            db.commit()

    try:
        # Eseguiamo l'operazione di salvataggio in un thread separato
        # per non bloccare il server principale.
        await asyncio.to_thread(_save_to_db)
    except Exception as e:
        print(f"ATTENZIONE: Impossibile salvare il messaggio nella memoria. Errore: {e}")

