# File: server/agents/data_analyst_agent.py
from __future__ import annotations
from typing import List, Dict, Any
from datetime import datetime
from server import services
from server.config import settings

# --- PROMPT DEFINITIVO PER UN'ANALISI DATA-DRIVEN ---
ANALYSIS_PROMPT = """
Sei uno Stratega-Analyst d'elite, specializzato nell'estrazione di dati quantitativi e insight azionabili.
Il tuo compito è trasformare un dossier di informazioni grezze in un'analisi strategica in **Markdown**, dando priorità assoluta a dati e cifre concrete.

**DIRETTIVA (Obiettivo dell'analisi):**
{directive}

**DOSSIER DI EVIDENZE (Fonti grezze):**
{evidence_block}

**IL TUO COMPITO:**
Produci un report Markdown strutturato con le seguenti sezioni OBBLIGATORIE. Sii spietato nell'estrarre ogni dato numerico disponibile.

1.  **Executive Summary:** Un riassunto di 4-6 righe che evidenzia la conclusione principale supportata dai dati più significativi emersi.

2.  **Dati Quantitativi & Cifre Chiave:**
    * Elenco puntato di **tutti i dati numerici, percentuali, importi monetari, date e statistiche specifiche** estratti dalle fonti.
    * Ogni dato deve essere presentato in modo chiaro, citando la fonte tra parentesi. Esempio: "- Il mercato è cresciuto del **15%** nel 2024 (Fonte: Report XYZ)."

3.  **Analisi Strategica:**
    * **Insight Principali:** Quali sono le 3 conclusioni più importanti che si possono trarre dai dati quantitativi elencati sopra?
    * **Analisi SWOT:** Una valutazione concisa di Punti di Forza, Debolezza, Opportunità e Minacce basata ESCLUSIVAMENTE sulle evidenze raccolte.
    * **Rischi e Limiti:** Quali dati cruciali mancano? Ci sono incongruenze tra le cifre riportate da fonti diverse?

4.  **Raccomandazioni Operative:**
    * Elenco di 3-5 azioni concrete, basate direttamente sui dati e sugli insight emersi, che il committente dovrebbe intraprendere.

Se una fonte non contiene dati quantitativi, indicalo esplicitamente. La tua analisi deve essere radicata nei numeri.
"""

def _pack_evidence(evidence: List[Dict[str, Any]]) -> str:
    """
    Converte il dossier (lista di dict) in un blocco testuale puntato.
    """
    if not evidence:
        return "- (nessuna evidenza disponibile)"
    lines: List[str] = []
    for i, ev in enumerate(evidence, 1):
        title = (str(ev.get("title") or "").strip())
        source = str(ev.get("url") or "Fonte Sconosciuta").strip()
        lines.append(f"{i}. [{source}] {title}")
    return "\n".join(lines)

def _fallback_analysis(message: str, dossier: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Produce un'analisi minimale quando il modello non risponde bene.
    """
    ev_count = len(dossier or [])
    now = datetime.utcnow().isoformat(timespec="seconds") + "Z"
    text = (
        "### Analisi parziale (fallback)\n"
        f"- Timestamp: {now}\n"
        f"- Evidenze disponibili: {ev_count}\n"
        "- Il modello non ha restituito un testo utilizzabile.\n"
    )
    if message:
        text += f"\n#### Dettaglio Errore\n{message}\n"
    return {
        "analysis_text": text,
        "evidence_used": dossier or [],
        "meta": {"fallback": True, "error": message},
    }

async def execute_analysis(directive: str, dossier: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Esegue l'analisi dei contenuti del dossier secondo la direttiva.
    """
    try:
        evidence_block = _pack_evidence(dossier)
        prompt = ANALYSIS_PROMPT.format(directive=directive, evidence_block=evidence_block)

        text = await services.ask_llm(prompt, agent_type="analyst")

        clean = (text or "").strip()
        if not clean or clean.startswith("["): # Se restituisce un errore
            return _fallback_analysis(clean, dossier)

        return {
            "analysis_text": clean,
            "evidence_used": dossier or [],
            "meta": {"fallback": False},
        }
    except Exception as e:
        return _fallback_analysis(str(e), dossier)

