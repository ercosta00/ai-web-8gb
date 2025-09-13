# =================================================================
# AI-Web-8GB - Strumento di Navigazione Web (Asincrono)
# Scarica ed estrae il contenuto testuale da una pagina web.
# =================================================================

from bs4 import BeautifulSoup
from typing import Dict, Any
import asyncio

# Usiamo il client http asincrono condiviso dal nostro modulo di servizi
from server.services import client

async def fetch_page_text(url: str, timeout: int = 15) -> Dict[str, Any]:
    """
    Scarica e processa una pagina web in modo asincrono.
    Rimuove i tag non necessari e restituisce il testo pulito.
    """
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    }
    
    try:
        print(f"[BROWSE] Tentativo di fetch asincrono: {url}")
        response = await client.get(url, headers=headers, timeout=timeout, follow_redirects=True)
        response.raise_for_status()
        
        # L'analisi dell'HTML (parsing) può essere un'operazione intensiva per la CPU.
        # La eseguiamo in un thread separato per non bloccare il loop di eventi.
        def _parse_html():
            soup = BeautifulSoup(response.text, "html.parser")

            # Rimuovi tag inutili che introducono "rumore"
            for element in soup(["script", "style", "nav", "footer", "aside", "form"]):
                element.extract()
            
            title = soup.title.string.strip() if soup.title else url
            
            # Estrai il testo, unendo le righe e rimuovendo spazi in eccesso
            text = soup.get_text(separator=' ', strip=True)
            return {"url": url, "title": title, "text": text}

        loop = asyncio.get_running_loop()
        result = await loop.run_in_executor(None, _parse_html)

        print(f"[BROWSE] Fetch completato per '{result['title']}', testo: {len(result['text'])} caratteri.")
        return result

    except Exception as e:
        print(f"[BROWSE] Errore durante il fetch di {url}: {e}")
        # In caso di errore, ritorna un dizionario con testo vuoto ma valido
        return {"url": url, "title": "Fetch Fallito", "text": ""}

