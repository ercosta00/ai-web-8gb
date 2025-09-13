# =================================================================
# File: server/models.py
# =================================================================
# AI-Web Truth Engine - Planimetria del Database
# Definisce la struttura della memoria a lungo termine (coscienza).
# =================================================================

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import declarative_base

# Base da cui tutti i nostri modelli erediteranno
Base = declarative_base()

class ChatLog(Base):
    """
    Modello per la tabella 'chat_logs'.
    Ogni riga rappresenta un singolo messaggio in una conversazione.
    """
    __tablename__ = "chat_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), index=True, nullable=False)
    role = Column(String(16), nullable=False)  # es. "user" o "assistant"
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    def __repr__(self) -> str:
        return f"<ChatLog id={self.id} session='{self.session_id}' role='{self.role}'>"


