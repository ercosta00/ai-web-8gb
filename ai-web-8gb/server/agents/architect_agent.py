# File: server/agents/architect_agent.py
import json
import re
from typing import List, Dict, Any, Optional

from server import services
from server.config import settings

ALLOWED_TOOLS = {"INVESTIGATE", "ANALYZE_DATA", "SYNTHESIZE"}

# --- PROMPT MASTER V5: PIANIFICAZIONE SPECIALIZZATA ---
MASTER_ARCHITECT_PROMPT = """
Sei un Direttore di Intelligence. La tua missione è trasformare una Richiesta Utente in un piano d'azione (Blueprint) JSON che simuli un team di analisti specialisti.

**PROCESSO DI PENSIERO:**
1.  **Decomposizione Specialistica:** Analizza la Richiesta e scomponila in aree di indagine distinte (es. Analisi Quantitativa di Mercato, Rassegna Stampa e Opinione Pubblica, Analisi Tecnica/Normativa).
2.  **Costruzione del Blueprint:** Per ogni area, crea una fase di `INVESTIGATE` con una direttiva chirurgica. Poi, crea una fase di `ANALYZE_DATA` per analizzare i risultati di TUTTE le indagini. Termina sempre con `SYNTHESIZE`.

**ESEMPIO PER "Analisi mercato AI per PMI in Italia":**
```json
{{
  "blueprint": [
    {{
      "tool": "INVESTIGATE",
      "step": "Ricerca Dati Quantitativi e Report",
      "directive": "Trovare report di settore, statistiche e dati quantitativi sul mercato AI per le PMI in Italia. Usare query come 'mercato AI PMI Italia 2025 filetype:pdf', 'report Osservatorio AI Politecnico di Milano'."
    }},
    {{
      "tool": "INVESTIGATE",
      "step": "Analisi Stampa e Opinione dei Competitor",
      "directive": "Raccogliere articoli di news, comunicati stampa e analisi di blog sui principali fornitori di servizi AI per PMI in Italia per capire il loro posizionamento e la percezione del mercato."
    }},
    {{
      "tool": "ANALYZE_DATA",
      "step": "Analisi Strategica Integrata",
      "directive": "Analizzare TUTTI i dati raccolti (quantitativi e qualitativi) per produrre un'analisi SWOT, stimare il market size, identificare i KPI e valutare i rischi normativi (GDPR)."
    }},
    {{
      "tool": "SYNTHESIZE",
      "step": "Creazione Dossier Finale",
      "directive": "Produrre un report HTML completo con executive summary, sezione Dati Quantitativi, analisi strategica e raccomandazioni operative concrete."
    }}
  ]
}}
```

**LA TUA RISPOSTA DEVE ESSERE SOLO IL CODICE JSON.**

**Richiesta Utente:**
"{user_request}"
"""

async def generate_blueprint(user_request: str,
                             domain_override: Optional[str] = None,
                             scope_override: Optional[str] = None) -> Dict[str, Any]:
    """
    Genera un piano d'azione (Blueprint) impeccabile e autonomo.
    """
    prompt = MASTER_ARCHITECT_PROMPT.format(user_request=user_request)

    try:
        print("[Architetto-Stratega] Avvio pianificazione specializzata...")
        response_str = await services.ask_llm(prompt, agent_type="planner", use_json=True)
        
        clean_response = response_str.strip().replace("```json", "").replace("```", "").strip()
        data = json.loads(clean_response)
        
        if "blueprint" not in data or not isinstance(data["blueprint"], list) or not data["blueprint"]:
            raise ValueError("La risposta JSON non contiene una lista 'blueprint' valida o è vuota.")
        
        blueprint = data["blueprint"]
        for i, step in enumerate(blueprint, start=1):
            step['phase'] = i
            step['tool'] = step.get('tool', 'SYNTHESIZE').upper()
            if step['tool'] not in ALLOWED_TOOLS:
                print(f"[Architetto] ATTENZIONE: Strumento non valido '{step['tool']}' nella fase {i}. Sostituito con SYNTHESIZE.")
                step['tool'] = 'SYNTHESIZE'
        
        print(f"[Architetto-Stratega] Blueprint specializzato generato con {len(blueprint)} fasi.")
        return {"blueprint": blueprint}

    except Exception as e:
        print(f"ERRORE CRITICO [Architetto]: {e}. Costruisco un piano di emergenza specifico.")
        return {"blueprint": [
            {"phase": 1, "step": "Ricerca Fonti Specifiche", "tool": "INVESTIGATE", "directive": f"Raccogli 5-8 fonti autorevoli e dati quantitativi specifici sulla richiesta: '{user_request}'."},
            {"phase": 2, "step": "Analisi Dati Approfondita", "tool": "ANALYZE_DATA", "directive": f"Analizza in profondità le fonti raccolte per estrarre insight, pattern, cifre e dati chiave relativi a: '{user_request}'."},
            {"phase": 3, "step": "Sintesi Esecutiva del Report", "tool": "SYNTHESIZE", "directive": f"Produci un report HTML completo e professionale con executive summary, analisi dettagliata e raccomandazioni strategiche basate sull'analisi di: '{user_request}'."}
        ]}



