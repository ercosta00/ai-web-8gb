# File: server/agents/investigator_agent.py
import json
import asyncio
from typing import List, Dict

from server import services
from server.config import settings
from server.tools import browse

# --- PROMPT FINALE: DA RICERCATORE A SPECIALISTA OSINT ---
QUERY_GENERATION_PROMPT = """
Sei un analista OSINT specializzato in data-gathering. La tua missione è scomporre una DIRETTIVA complessa in un massimo di 4 query di ricerca web chirurgiche e fattuali.

**PROCESSO DI PENSIERO:**
1.  **Isola le Entità Chiave:** Identifica i concetti fondamentali nella direttiva (es. "PMI italiane", "Consulenza AI", "mercato potenziale", "rischi GDPR").
2.  **Crea Query Quantitative:** Se la direttiva richiede dati, formula query specifiche per trovare numeri, statistiche, report e dati. Usa operatori di ricerca avanzati (es. "filetype:pdf", "site:.gov").
3.  **Crea Query Qualitative:** Se la direttiva richiede opinioni o notizie, formula query per trovare articoli, interviste e analisi di settore.
4.  **Diversifica gli Angoli:** Ogni query deve investigare un aspetto diverso della direttiva.

**DIRETTIVA:**
"{directive}"

**Esempio per "Analisi mercato AI per PMI in Italia":**
```json
{{
  "queries": [
    "mercato software AI per PMI in Italia dimensioni 2025 filetype:pdf",
    "principali piattaforme AI per automazione aziendale PMI competitor",
    "report osservatorio intelligenza artificiale politecnico di milano 2025",
    "costi implementazione AI per piccole e medie imprese GDPR compliance"
  ]
}}
```

**LA TUA RISPOSTA DEVE ESSERE SOLO IL CODICE JSON CON LA CHIAVE "queries".**
"""

async def _generate_search_queries(directive: str) -> List[str]:
    """
    Usa un LLM per generare una lista di query di ricerca strategiche.
    """
    prompt = QUERY_GENERATION_PROMPT.format(directive=directive)
    try:
        response_str = await services.ask_llm(prompt, agent_type="planner", use_json=True)
        clean_response = response_str.strip().replace("```json", "").replace("```", "").strip()
        
        data = json.loads(clean_response)
        
        queries = data.get("queries", [])
        
        if queries and isinstance(queries, list) and all(isinstance(q, str) for q in queries):
            print(f"[Investigatore OSINT] Query chirurgiche generate: {queries}")
            return queries
        
        print(f"[Investigatore OSINT] ATTENZIONE: JSON non valido. Uso la direttiva originale.")
        return [directive]

    except Exception as e:
        print(f"[Investigatore OSINT] ATTENZIONE: Fallimento generazione query. Errore: {e}. Uso la direttiva originale.")
        return [directive]

async def execute_investigation(directive: str) -> List[Dict]:
    """
    Esegue un'intera fase di investigazione basata su una direttiva del Blueprint.
    """
    print(f"[Investigatore OSINT] Avvio investigazione per: '{directive}'")

    queries = await _generate_search_queries(directive)
    # Esegue ricerche mirate, 3 risultati per query sono sufficienti se le query sono buone
    search_tasks = [services.tavily_search(q, max_results=3) for q in queries]
    search_results_lists = await asyncio.gather(*search_tasks)

    unique_urls = {}
    for result_list in search_results_lists:
        for result in result_list:
            if result.get("url"):
                unique_urls[result["url"]] = result.get("title", "Nessun Titolo")

    if not unique_urls:
        print("[Investigatore OSINT] Nessuna fonte trovata. Investigazione terminata.")
        return []

    print(f"[Investigatore OSINT] Trovate {len(unique_urls)} fonti uniche da esaminare.")

    browse_tasks = [browse.fetch_page_text(url) for url in unique_urls.keys()]
    page_contents = await asyncio.gather(*browse_tasks)

    evidence_dossier = [
        {"url": c["url"], "title": c["title"], "raw_text": c["text"]}
        for c in page_contents if c and c.get("text")
    ]

    print(f"[Investigatore OSINT] Investigazione completata. {len(evidence_dossier)} documenti raccolti nel dossier.")
    return evidence_dossier


