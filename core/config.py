"""Configurazione dell'applicazione, caricata dal file .env"""

# ----------------------------------------
# Metadati dell'applicazione

# Unico punto in cui aggiornare la versione: pyproject.toml la legge da qui.
__version__ = "2.2.0"
__app_name__ = "Meteo App"
__author__ = "Mizu"

import logging
import os
import sys
from pathlib import Path

from dotenv import load_dotenv, set_key

# Cartella in cui cercare/scrivere il file .env: quella dell'eseguibile quando
# l'app è pacchettizzata con PyInstaller (sys.frozen), altrimenti la root del
# progetto (così il salvataggio del tema funziona sia in sviluppo che da .exe).
if getattr(sys, "frozen", False):
    _BASE_DIR = Path(sys.executable).parent
else:
    _BASE_DIR = Path(__file__).resolve().parent.parent

DOTENV_PATH = _BASE_DIR / ".env"
load_dotenv(DOTENV_PATH)


def _env_number(name, default, cast=int, minimum=0):
    """Legge un numero dall'ambiente; se manca o non è valido usa `default`."""
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = cast(raw)
        if value >= minimum:
            return value
    except ValueError:
        pass
    logging.getLogger(__name__).warning(
        "Valore non valido per %s: %r. Uso il default %s.", name, raw, default
    )
    return default


# ----------------------------------------
# Cache e retry per le chiamate HTTP

# Percorso assoluto: la cache non deve dipendere dalla cartella di avvio.
CACHE_PATH = _BASE_DIR / ".cache"
# -1 è ammesso: per requests-cache significa "nessuna scadenza".
CACHE_EXPIRATION = _env_number("CACHE_EXPIRATION", 3600, minimum=-1)
RETRY_COUNT = _env_number("RETRY_COUNT", 3)
BACKOFF_FACTOR = _env_number("BACKOFF_FACTOR", 0.3, cast=float)

# ----------------------------------------
# Aspetto della finestra

DEFAULT_THEME = os.getenv("DEFAULT_THEME", "chiaro")
WINDOW_WIDTH = _env_number("WINDOW_WIDTH", 1100, minimum=1)
WINDOW_HEIGHT = _env_number("WINDOW_HEIGHT", 750, minimum=1)

# ----------------------------------------
# Dati meteo

FORECAST_DAYS = _env_number("FORECAST_DAYS", 6, minimum=1)
HOURLY_HOURS_SHOWN = _env_number("HOURLY_HOURS_SHOWN", 8, minimum=1)
GEOCODING_RESULTS_LIMIT = _env_number("GEOCODING_RESULTS_LIMIT", 8, minimum=1)
GEOCODING_LANGUAGE = os.getenv("GEOCODING_LANGUAGE", "it")

# ----------------------------------------
# Città preferite: (nome, lat, lon, paese)

FAVORITE_CITIES = [
    ("Roma", 41.9028, 12.4964, "Italia"),
    ("Tokyo", 35.6895, 139.6917, "Giappone"),
    ("New York", 40.7128, -74.0060, "USA"),
]

# ----------------------------------------
# Endpoint API Open-Meteo

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def save_default_theme(theme_name):
    """Salva `theme_name` come DEFAULT_THEME in .env, per riproporlo al prossimo avvio."""
    global DEFAULT_THEME
    set_key(str(DOTENV_PATH), "DEFAULT_THEME", theme_name)
    DEFAULT_THEME = theme_name
