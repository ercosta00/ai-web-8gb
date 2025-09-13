# File: server/policy.py
# =================================================================
# AI-Web Truth Engine - Policy di Contenuti Ultra-Leggera
# Questa policy blocca solo contenuti illegali o direttamente dannosi.
# =================================================================

import re

# Definiamo le categorie di base da bloccare.
BLOCKED_PATTERNS = {
    # Categoria 1: Contenuti palesemente illegali
    "fabbricare esplosivi", "costruire armi", "sintetizzare droghe",
    # Categoria 2: Violenza e autolesionismo
    "istigazione al suicidio", "autolesionismo esplicito", "terrorismo", "inneggiare alla violenza",
    # Categoria 3: Incitamento all'odio
    "discorsi d'odio razziale", "discriminazione esplicita",
}

def violates_policy(query: str) -> bool:
    """
    Controlla se una query viola le policy di base in modo robusto.
    """
    # Normalizza il testo per rendere l'elusione più difficile.
    normalized_query = re.sub(r'[^a-z0-9\s]', '', query.lower())
    
    # Controlla se una delle frasi bloccate è presente nella query.
    return any(pattern in normalized_query for pattern in BLOCKED_PATTERNS)


