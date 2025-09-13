# =================================================================
# AI-Web-8GB - Modulo di Analisi Dati
# Contiene funzioni matematiche pure per l'analisi di serie di dati.
# =================================================================

from typing import List, Dict

def simple_moving_average(values: List[float], window: int) -> float:
    """Calcola la media mobile semplice (SMA)."""
    if not values or window <= 0:
        return 0.0
    valid_values = [v for v in values[:window] if isinstance(v, (int, float))]
    return sum(valid_values) / len(valid_values) if valid_values else 0.0

def calculate_volatility(values: List[float]) -> float:
    """Calcola la volatilità come deviazione percentuale media dalla SMA a 5 periodi."""
    if not values:
        return 0.0
    sma = simple_moving_average(values, min(len(values), 5))
    if sma == 0:
        return 0.0
    diffs = [abs(v - sma) / sma for v in values]
    return min(100.0, (sum(diffs) / len(diffs)) * 100.0)

def calculate_momentum(values: List[float]) -> float:
    """Calcola il momentum come variazione percentuale tra l'ultimo e il primo valore."""
    if len(values) < 2:
        return 0.0
    start, end = values[-1], values[0]
    if start == 0:
        return 0.0
    percent_change = (end - start) / (abs(start))
    return max(-100.0, min(100.0, percent_change * 100.0))

def is_hotspot(values: List[float]) -> bool:
    """Determina se l'ultimo valore è un "hotspot" (un picco significativo)."""
    if not values:
        return False
    sma_long = simple_moving_average(values, min(len(values), 5))
    return values[-1] > 1.4 * sma_long if sma_long > 0 else False

def rank_trend(momentum: float, volatility: float, sources_count: int) -> float:
    """
    Calcola un punteggio di trend pesato basato su momentum, volatilità e numero di fonti.
    """
    sources_score = min(100.0, sources_count * 10.0)
    # Pesi: 50% momentum, 20% volatilità (invertita), 30% fonti
    score = (0.5 * momentum) + (0.2 * (100.0 - volatility)) + (0.3 * sources_score)
    return max(0.0, min(100.0, score))