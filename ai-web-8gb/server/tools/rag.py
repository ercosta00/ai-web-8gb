# =================================================================
# AI-Web-8GB - Strumento RAG (Retrieval-Augmented Generation)
# Gestisce la memoria vettoriale persistente dell'applicazione.
# =================================================================

import chromadb
import asyncio
from typing import List, Dict, Any

# --- Configurazione del Client ChromaDB Persistente ---

# Creiamo un client che salva i dati su disco nella cartella specificata.
# Questo garantisce che la memoria dell'AI sopravviva ai riavvii del server.
persistent_client = chromadb.PersistentClient(path="./data/chroma_db")

# Otteniamo o creiamo la "collezione", che è come una tabella in un database.
# Usiamo un nome specifico per la nostra memoria web.
_store = persistent_client.get_or_create_collection("web_content_memory")

# --- Funzioni Asincrone per Interagire con la Memoria ---

async def add_docs(docs: List[Dict[str, Any]]) -> None:
    """
    Aggiunge una lista di documenti (testo e metadati) alla memoria persistente.
    Esegue l'operazione in un thread separato per non bloccare l'app.
    """
    if not docs:
        return

    # ChromaDB richiede ID unici per ogni documento. Li generiamo.
    ids = [f"{doc['meta']['url']}_{i}" for i, doc in enumerate(docs)]
    
    def _add():
        _store.add(
            documents=[d["text"] for d in docs],
            metadatas=[d["meta"] for d in docs],
            ids=ids
        )
    
    try:
        await asyncio.to_thread(_add)
        print(f"[RAG] Aggiunti {len(docs)} documenti alla memoria.")
    except Exception as e:
        print(f"ERRORE [RAG]: Impossibile aggiungere documenti. Errore: {e}")


async def clear_memory() -> None:
    """
    Svuota la collezione della memoria. Invece di cancellarla,
    la svuotiamo per mantenere l'indice.
    """
    def _clear():
        # Ottiene tutti gli ID e li cancella. È più efficiente di delete_collection.
        existing_ids = _store.get(include=[])['ids']
        if existing_ids:
            _store.delete(ids=existing_ids)

    try:
        await asyncio.to_thread(_clear)
        print("[RAG] Memoria della sessione di ricerca azzerata.")
    except Exception as e:
        print(f"ERRORE [RAG]: Impossibile azzerare la memoria. Errore: {e}")

async def similarity_search(query: str, k: int = 5) -> List[Dict[str, Any]]:
    """
    Esegue una ricerca di similarità nella memoria per trovare i 'k' documenti più rilevanti.
    """
    def _search():
        if _store.count() == 0:
            return []
            
        results = _store.query(query_texts=[query], n_results=min(k, _store.count()))
        
        # Estrai e formatta i risultati in modo robusto
        if not results or not results.get("ids") or not results["ids"][0]:
            return []
        
        formatted_results = []
        for i in range(len(results["ids"][0])):
            formatted_results.append({
                "text": results["documents"][0][i],
                "meta": results["metadatas"][0][i] if results["metadatas"] else {}
            })
        return formatted_results

    try:
        results = await asyncio.to_thread(_search)
        print(f"[RAG] Ricerca di similarità ha prodotto {len(results)} risultati.")
        return results
    except Exception as e:
        print(f"ERRORE [RAG]: Impossibile eseguire la ricerca di similarità. Errore: {e}")
        return []

