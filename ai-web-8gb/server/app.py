# File: server/app.py
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from server import repo
from server.agents import architect_agent, investigator_agent, data_analyst_agent, synthesizer_agent

repo.init_db()
app = FastAPI(title="GENESIS Engine 2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # frontend su :3000
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health", include_in_schema=False)
async def health():
    return {"status": "ok"}

class BlueprintRequest(BaseModel):
    request: str
    mode: Optional[str] = None   # "bi" | "crime" | "tech" | "generic"
    scope: Optional[str] = None  # "narrow" | "wide" | "auto"

class ReportRequest(BaseModel):
    request: str
    blueprint: List[Dict[str, Any]]

@app.post("/v1/generate-blueprint")
async def generate_blueprint_endpoint(body: BlueprintRequest):
    req = (body.request or "").strip()
    if not req:
        raise HTTPException(status_code=400, detail="La richiesta non può essere vuota.")
    return await architect_agent.generate_blueprint(
        req, domain_override=body.mode, scope_override=body.scope
    )

@app.post("/v1/execute-report")
async def execute_report_endpoint(body: ReportRequest):
    if not body.blueprint:
        raise HTTPException(status_code=400, detail="Il Piano d'Azione è vuoto.")

    print(f"\n--- ESECUZIONE PIANO PER: '{body.request}' ---")
    evidence_dossier: list = []
    analysis_result: Dict[str, Any] = {}
    final_report = ""

    for phase in body.blueprint:
        tool = str(phase.get("tool", "")).upper()
        step = phase.get("step") or "Fase"
        directive = phase.get("directive") or ""
        print(f"--> Fase: {step} (Strumento: {tool})")

        try:
            if tool == "INVESTIGATE":
                res = await investigator_agent.execute_investigation(directive)
                if isinstance(res, list): evidence_dossier.extend(res)
                elif res: evidence_dossier.append(res)

            elif tool == "ANALYZE_DATA":
                if not evidence_dossier:
                    try:
                        emerg = await investigator_agent.execute_investigation(
                            f"Raccogli 3-6 fonti attendibili pertinenti a: {body.request}"
                        )
                        if isinstance(emerg, list): evidence_dossier.extend(emerg)
                        elif emerg: evidence_dossier.append(emerg)
                    except Exception as e:
                        print(f"[WARN] Investigazione d’emergenza fallita: {e}")
                analysis_result = await data_analyst_agent.execute_analysis(
                    directive, evidence_dossier
                )

            elif tool == "SYNTHESIZE":
                if not analysis_result and evidence_dossier:
                    try:
                        analysis_result = await data_analyst_agent.execute_analysis(
                            "Analisi sintetica delle evidenze raccolte.", evidence_dossier
                        )
                    except Exception as e:
                        print(f"[WARN] Analisi d'emergenza fallita: {e}")

                final_report = await synthesizer_agent.execute_synthesis(
                    directive or "Redigi un Executive Summary con evidenze, limiti e 3–5 raccomandazioni.",
                    analysis_result,
                )
                try:
                    await repo.add_chat_log("sessione_cliente", "richiesta", body.request)
                    await repo.add_chat_log("sessione_cliente", "report", final_report)
                except Exception as e:
                    print(f"[WARN] Persistenza non essenziale: {e}")

                print("--- COMPLETATO ---")
                return {"final_report": final_report}

            else:
                print(f"[WARN] Strumento non gestito: {tool}. Salto.")
        except Exception as e:
            print(f"[ERRORE] Fase '{step}' fallita: {e}")
            raise HTTPException(status_code=500, detail=f"Esecuzione fallita durante: {step}")

    # se manca la fase SYNTHESIZE
    final_report = await synthesizer_agent.execute_synthesis(
        "Sintesi automatica del lavoro svolto.", analysis_result
    )
    return {"final_report": final_report}