AI-Web-8GB - Agente Strategico EvolutoBenvenuto in AI-Web-8GB, un'applicazione web potenziata da un agente AI strategico progettato per l'analisi e la comprensione approfondita dei dati web. Questa versione rappresenta un'evoluzione significativa, con un'architettura software più pulita, prestazioni ottimizzate e una maggiore sicurezza, pronta per essere messa sul mercato.PanoramicaL'applicazione consente agli utenti di interagire con un'intelligenza artificiale in grado di eseguire ricerche web complesse, analizzare trend di mercato e fornire risposte basate su dati concreti. Il sistema è stato progettato per essere modulare, efficiente e facilmente estensibile.Caratteristiche PrincipaliAgente Pianificatore Multi-Step: L'AI scompone le richieste complesse in un piano di azioni sequenziali, utilizzando gli strumenti più adatti per ogni fase.RAG (Retrieval-Augmented Generation): Il sistema arricchisce la conoscenza del modello linguistico con informazioni in tempo reale recuperate dal web, garantendo risposte aggiornate e pertinenti.Memoria Conversazionale Persistente: Le conversazioni vengono salvate in un database, permettendo all'AI di mantenere il contesto tra le interazioni.Architettura Modulare: Il codice è organizzato in moduli funzionali (configurazione, servizi, strumenti, agenti), rendendo la manutenzione e l'espansione più semplici.Interfaccia Utente Moderna: L'interfaccia è stata completamente ridisegnata per essere più intuitiva, reattiva e gradevole.Configurazione Centralizzata: Tutte le impostazioni dell'applicazione sono gestite tramite variabili d'ambiente per una maggiore sicurezza e flessibilità.Struttura del Progetto/
├── .env.example        # Esempio di file per le variabili d'ambiente
├── run.py              # Launcher principale dell'applicazione
├── start_ai.ps1        # Script per avviare tutti i servizi
├── stop_ai.ps1         # Script per fermare tutti i servizi
├── README.md           # Questo file
│
├── server/
│   ├── __init__.py
│   ├── app.py          # Entry point dell'API FastAPI
│   ├── config.py       # Configurazione centralizzata
│   ├── models.py       # Modelli di dati SQLAlchemy
│   ├── policy.py       # Logica per il filtraggio di contenuti
│   ├── repo.py         # Gestione del database (sessioni, query)
│   ├── services.py     # Interazioni con API esterne (Ollama, Tavily)
│   │
│   ├── agents/         # Logica degli agenti AI
│   │   ├── orchestrator.py
│   │   └── planner_agent.py
│   │
│   ├── routers/        # Router dell'API FastAPI
│   │   └── sql.py
│   │
│   └── tools/          # Strumenti a disposizione dell'agente
│       ├── analysis.py
│       ├── browse.py
│       ├── marketing.py
│       ├── rag.py
│       └── search.py
│
└── web/
    └── index.html      # Frontend dell'applicazione
Setup e AvvioPrerequisitiPython 3.10+Ollama: Assicurati che il servizio Ollama sia in esecuzione.InstallazioneCrea un ambiente virtuale:python -m venv .venv
# Windows (PowerShell)
. .\.venv\Scripts\Activate.ps1
Installa le dipendenze:pip install -r server/requirements.txt
Configura le variabili d'ambiente:Crea un file .env copiando da .env.example.Inserisci la tua TAVILY_API_KEY.AvvioEsegui lo script per avviare tutti i servizi:./start_ai.ps1
ArrestoPer fermare tutti i processi:./stop_ai.ps1
