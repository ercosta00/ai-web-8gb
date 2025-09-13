# File: server/agents/synthesizer_agent.py
# =============================================================================
# GENESIS Engine - Maestro Assemblatore (Synthesizer)
# - Riceve: una direttiva e il risultato dell'analisi (dict con "analysis_text")
# - Obiettivo: generare un report FINALE in *HTML*
# - Robusto: non si affida a JSON del modello; usa sempre fallback leggibili
# =============================================================================

from __future__ import annotations

import html
from typing import Dict, Any, Optional

from server import services
from server.config import settings


# -----------------------------------------------------------------------------
# Configurazione
# -----------------------------------------------------------------------------
SYNTH_MODEL: str = getattr(settings, "SYNTH_MODEL", "qwen2:1.5b")  # modello locale Ollama
SYNTH_ENGINE: str = getattr(settings, "SYNTH_ENGINE", "auto").lower()  # "auto" | "ollama" | "gemini"

# Se esiste una chiave GEMINI nel settings, consideriamo disponibile il cloud
_CLOUD_AVAILABLE = bool(getattr(settings, "GEMINI_API_KEY", None))


# -----------------------------------------------------------------------------
# Prompt base per il sintetizzatore
# -----------------------------------------------------------------------------
SYNTH_PROMPT_HTML = """Sei un Assistente Redazionale Senior.
Ti fornirò:
- una DIRETTIVA operativa (obiettivo del documento)
- un TESTO DI ANALISI (già redatto da un analista: potrebbe contenere sezioni, bullet, rischi, ecc.)

Trasforma il tutto in un *report finale in HTML*, pronto da mostrare in un browser.
Vincoli di formattazione:
- Restituisci *SOLO* HTML valido (nessun markdown, nessun testo sciolto).
- Usa una struttura chiara con <article>, titoli <h1-3>, paragrafi <p>, liste <ul><li>.
- Inserisci una sezione *"Limiti & Affidabilità"* se il testo analitico è parziale o incerto.
- Chiudi sempre tutti i tag.

Linee guida di contenuto:
- Mantieni un tono professionale e conciso.
- Evidenzia evidenze chiave, incongruenze, rischi e raccomandazioni operative (3–5).
- Non inventare dati non presenti: se mancano informazioni, dichiaralo esplicitamente.

Se il testo analitico è povero o poco strutturato, costruisci comunque un sommario utile e note di “Prossimi passi”.
"""

# -----------------------------------------------------------------------------
# Helpers
# -----------------------------------------------------------------------------
def _escape_to_html(text: str) -> str:
    """Minimal escape + para-ize (fallback se il modello NON produce HTML)."""
    if not text:
        return "<p>(nessun contenuto)</p>"
    # Escape e spezzatura in paragrafi
    esc = html.escape(text)
    blocks = [b.strip() for b in esc.split("\n\n") if b.strip()]
    if not blocks:
        return "<p>(vuoto)</p>"
    return "<p>" + "</p><p>".join(b.replace("\n", "<br>") for b in blocks) + "</p>"


def _wrap_html(title: str, body_html: str) -> str:
    """Involucro HTML coerente con la UI."""
    return f"""<article>
  <h1>{html.escape(title)}</h1>
  {body_html}
</article>"""


def _compose_prompt(directive: str, analysis_text: str) -> str:
    return (
        f"{SYNTH_PROMPT_HTML}\n\n"
        f"---\n"
        f"DIRETTIVA:\n{directive}\n\n"
        f"---\n"
        f"TESTO DI ANALISI (può essere markdown o testo libero):\n{analysis_text}\n"
    )


# -----------------------------------------------------------------------------
# Entry point
# -----------------------------------------------------------------------------
async def execute_synthesis(directive: str, analysis_result: Dict[str, Any]) -> str:
    """
    Genera SEMPRE HTML.
    - Prova a usare il motore preferito (SYNTH_ENGINE) o 'auto'
    - Se il modello restituisce qualcosa che NON è HTML, esegue un fallback di wrapping
    """
    analysis_text: str = (analysis_result or {}).get("analysis_text") or ""
    if not analysis_text.strip():
        analysis_text = "(nessuna analisi strutturata disponibile — generazione su evidenze grezze)"

    prompt = _compose_prompt(directive or "Sintesi del lavoro svolto.", analysis_text)

    # Strategia motore
    engine_order = []
    if SYNTH_ENGINE == "ollama":
        engine_order = ["ollama", "gemini"]
    elif SYNTH_ENGINE == "gemini":
        engine_order = ["gemini", "ollama"]
    else:  # auto
        engine_order = ["ollama", "gemini"] if _CLOUD_AVAILABLE else ["ollama"]

    last_text: Optional[str] = None

    for engine in engine_order:
        try:
            if engine == "ollama":
                print("[Assemblatore] Cervello Locale (Ollama) selezionato per l'assemblaggio finale.")
                text = await services.ask_llm(prompt, agent_type="synthesizer")
            else:  # gemini
                print("[Assemblatore] Cervello Cloud (Gemini) selezionato per l'assemblaggio finale.")
                text = await services.ask_gemini(prompt)

            clean = (text or "").strip()
            if not clean:
                last_text = "(risposta vuota)"
                continue

            # Se sembra HTML (ha <html> o <article> o <h1>), lo usiamo così com'è
            sample = clean[:200].lower()
            if ("<html" in sample) or ("<article" in sample) or ("<h1" in sample) or ("<p>" in sample):
                return clean

            # Altrimenti: fallo diventare HTML “decente”
            safe_html = _escape_to_html(clean)
            return _wrap_html("Report Finale (assemblaggio)", safe_html)

        except Exception as e:
            last_text = f"Errore {engine}: {e}"
            # Continua al prossimo engine

    # Se tutti i motori falliscono: fallback deterministico
    fallback_html = _escape_to_html(
        f"Sintesi non generata dai modelli. Fallback automatico.\n\n"
        f"Direttiva: {directive}\n\n"
        f"Analisi disponibile (estratto):\n{analysis_text[:2000]}\n\n"
        f"Log ultimo tentativo: {last_text or 'n/d'}"
    )
    return _wrap_html("Report Finale (fallback)", fallback_html)