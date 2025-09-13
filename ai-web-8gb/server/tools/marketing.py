# =================================================================
# AI-Web-8GB - Strumento di Analisi Marketing (Asincrono)
# Orchestra l'analisi di un trend di mercato.
# =================================================================

from typing import Dict, Any, List
import asyncio

# --- Importazioni dalla nostra architettura ---
from server import services
# Importiamo la nostra nuova libreria di calcolo
from server.tools import analysis

async def _get_trend_data(keyword: str) -> List[float]:
    """
    Simula la raccolta di dati storici per un trend.
    In un'applicazione reale, qui si collegherebbe un'API di Google Trends.
    Questa versione simulata usa la ricerca web per stimare le "menzioni".
    """
    # Simuliamo 5 "periodi" (es. settimane)
    base_mentions = 10
    trend_values = []
    
    # Eseguiamo query di ricerca per stimare l'interesse
    queries = [
        f'"{keyword}" notizie ultima settimana',
        f'"{keyword}" discussioni recenti',
        f'"{keyword}" annunci',
    ]
    
    # Usiamo asyncio.gather per eseguire le ricerche in parallelo, per la massima velocità
    search_tasks = [services.tavily_search(q, max_results=5) for q in queries]
    search_results_list = await asyncio.gather(*search_tasks)
    
    # Simuliamo una crescita basata sui risultati
    for i, search_results in enumerate(search_results_list):
        mentions = base_mentions + len(search_results) * 5 + (4-i)
        trend_values.append(float(mentions))
        
    # Aggiungiamo dati fittizi per completare i 5 periodi se necessario
    while len(trend_values) < 5:
        trend_values.append(trend_values[-1] - 1 if trend_values else base_mentions)

    return list(reversed(trend_values)) # Restituisce in ordine cronologico

def _generate_marketing_plan(product: str, audience: str) -> str:
    """Modello di piano sintetico che l'LLM può espandere."""
    return (
        f"Obiettivo: Aumentare la notorietà di '{product}' nel segmento '{audience}'.\n"
        "- Canali Consigliati: SEO focalizzato su parole chiave long-tail, campagne video brevi (TikTok/Shorts), collaborazioni con micro-influencer di settore.\n"
        "- KPI Primari: Tasso di Click-Through (CTR) > 3%, Costo di Acquisizione Cliente (CAC) in diminuzione, Tasso di Mantenimento al primo mese > 25%.\n"
        "- Prossimi Passi: Avviare test A/B su creatività pubblicitarie con un budget limitato per 2 settimane, monitorando il ROAS (Return on Ad Spend) giornalmente."
    )

async def marketing_analyze(keyword: str, product: str, audience: str) -> Dict[str, Any]:
    """
    Funzione principale che orchestra l'analisi di marketing in modo asincrono.
    """
    # 1. Ottieni i dati di trend e le fonti web in parallelo
    trend_task = _get_trend_data(keyword)
    sources_task = services.tavily_search(f"{keyword} ultimi sviluppi e notizie", max_results=4)
    trend_values, sources = await asyncio.gather(trend_task, sources_task)

    # 2. Usa la nostra libreria di analisi per calcolare i KPI
    vol = analysis.calculate_volatility(trend_values)
    mom = analysis.calculate_momentum(trend_values)
    score = analysis.rank_trend(momentum=mom, volatility=vol, sources_count=len(sources))

    # 3. Assembla il risultato finale
    return {
        "keyword": keyword,
        "product": product,
        "audience": audience,
        "trend_score": round(score, 2),
        "volatility": round(vol, 2),
        "momentum": round(mom, 2),
        "trend_series": trend_values,
        "sources": sources,
        "plan": _generate_marketing_plan(product, audience),
    }

