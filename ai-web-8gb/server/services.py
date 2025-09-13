# File: server/services.py
from __future__ import annotations
import asyncio
from typing import Any, Dict, Optional, List
import httpx
from server.config import settings

# --- Client HTTP Condiviso ---
_http_client: Optional[httpx.AsyncClient] = None

def _get_client() -> httpx.AsyncClient:
    global _http_client
    if _http_client is None:
        _http_client = httpx.AsyncClient(timeout=settings.CLIENT_TIMEOUT)
    return _http_client

# --- Logica API Remota (Groq) ---
async def ask_remote_api(prompt: str, model: str, use_json: bool = False) -> str:
    client = _get_client()
    if not settings.GROQ_API_KEY:
        return "[REMOTE_API_ERROR] La chiave GROQ_API_KEY non è configurata nel file .env."

    headers = {"Authorization": f"Bearer {settings.GROQ_API_KEY}", "Content-Type": "application/json"}
    json_payload: Dict[str, Any] = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    if use_json:
        json_payload["response_format"] = {"type": "json_object"}

    try:
        resp = await client.post(settings.REMOTE_API_URL, headers=headers, json=json_payload)
        resp.raise_for_status() # Solleva un'eccezione per errori HTTP (4xx, 5xx)
        data = resp.json()
        return data["choices"][0]["message"]["content"]
    except httpx.HTTPStatusError as e:
        # LA CORREZIONE È QUI: Log del dettaglio dell'errore
        error_details = e.response.json()
        print(f"ERRORE [Remote API] HTTP Status {e.response.status_code}: {error_details}")
        return f"[REMOTE_API_ERROR] Errore HTTP: {e.response.status_code} - {error_details}"
    except Exception as e:
        print(f"ERRORE [Remote API Imprevisto]: {e}")
        return f"[REMOTE_API_ERROR] Errore imprevisto: {e}"

# --- Logica API Locale (Ollama) ---
async def ask_ollama(prompt: str, model: str, use_json: bool = False) -> str:
    client = _get_client()
    url = settings.OLLAMA_URL.rstrip("/") + "/api/generate"
    payload: Dict[str, Any] = {"model": model, "prompt": prompt, "stream": False}
    if use_json:
        payload["format"] = "json"
    
    try:
        resp = await client.post(url, json=payload)
        resp.raise_for_status()
        data = resp.json()
        return (data.get("response") or "").strip()
    except Exception as e:
        print(f"ERRORE [Ollama]: {e}")
        return f"[OLLAMA_ERROR] Errore imprevisto: {e}"

# --- Dispatcher LLM ---
async def ask_llm(prompt: str, agent_type: str, use_json: bool = False) -> str:
    if settings.EXECUTION_MODE == "remote":
        print(f"[LLM Dispatcher] Routing '{agent_type}' a API Remota ({settings.REMOTE_MODEL})")
        return await ask_remote_api(prompt, settings.REMOTE_MODEL, use_json=use_json)
    
    model_map = {"planner": settings.PLANNER_MODEL, "analyst": settings.ANALYST_MODEL, "synthesizer": settings.SYNTHESIZER_MODEL_LOCAL}
    local_model = model_map.get(agent_type, settings.PLANNER_MODEL)
    print(f"[LLM Dispatcher] Routing '{agent_type}' a API Locale ({local_model})")
    return await ask_ollama(prompt, local_model, use_json=use_json)

# --- Servizi Esterni (Tavily) ---
async def tavily_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    client = _get_client()
    if not settings.TAVILY_API_KEY:
        print("[WARN] TAVILY_API_KEY non impostata. Ricerca web disabilitata.")
        return []
    payload = {"api_key": settings.TAVILY_API_KEY, "query": query, "search_depth": "advanced", "max_results": max_results}
    try:
        resp = await client.post(settings.TAVILY_ENDPOINT, json=payload)
        resp.raise_for_status()
        return resp.json().get("results", [])
    except Exception as e:
        print(f"ERRORE [Tavily]: {e}")
        return []

# --- Funzioni Placeholder e Utility HTTP ---

async def ask_gemini(prompt: str, model: Optional[str] = None) -> str:
    if not settings.GEMINI_API_KEY:
        return "### Sintesi (fallback cloud non configurato)\nGEMINI_API_KEY non trovata."
    return "### Sintesi Cloud (mock)\nChiamata a Gemini non implementata."

async def http_get_text(url: str, headers: Optional[Dict[str, str]] = None, *, timeout: Optional[float] = None) -> str:
    client = _get_client()
    try:
        resp = await client.get(url, headers=headers, timeout=timeout or settings.CLIENT_TIMEOUT, follow_redirects=True)
        resp.raise_for_status()
        return resp.text or ""
    except Exception:
        return ""

async def http_head_ok(url: str, *, timeout: Optional[float] = None) -> bool:
    client = _get_client()
    try:
        resp = await client.head(url, timeout=timeout or settings.CLIENT_TIMEOUT, follow_redirects=True)
        return 200 <= resp.status_code < 400
    except Exception:
        return False

# Inizializza il client per essere usato globalmente
client = _get_client()