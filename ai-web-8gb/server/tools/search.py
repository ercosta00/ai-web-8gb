# =================================================================
# AI-Web-8GB - Strumento di Ricerca Web (Asincrono)
# Esegue ricerche web utilizzando l'API di Tavily tramite il nostro gestore di servizi.
# =================================================================

from typing import List, Dict

# Importiamo la funzione asincrona dal nostro gestore di servizi centralizzato
from server import services

async def search_web(query: str, max_results: int = 8) -> List[Dict[str, str]]:
    """
    Esegue una ricerca web asincrona e formatta i risultati.
    """
    print(f"[SEARCH] Eseguo ricerca asincrona per: '{query}'")
    
    # Delega la chiamata di rete al modulo dei servizi
    results = await services.tavily_search(query, max_results=max_results)
    
    if not results:
        return []
    
    # Formatta i risultati in un formato pulito e standardizzato per il resto dell'app
    formatted_results = [
        {
            "title": x.get("title", "Nessun titolo"),
            "url": x.get("url"),
            "published_date": x.get("published_date"),
            "snippet": x.get("content") or x.get("snippet", ""),
        }
        for x in results
    ]
    
    print(f"[SEARCH] Ricerca completata, trovati {len(formatted_results)} risultati.")
    return formatted_results


