"""Configurazione dell'applicazione, caricata dal file .env"""

# ----------------------------------------
# Metadati dell'applicazione

__version__ = "2.1.0"
__app_name__ = "Meteo App"
__author__ = "Mizu"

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

# ----------------------------------------
# Cache e retry per le chiamate HTTP

CACHE_EXPIRATION = int(os.getenv("CACHE_EXPIRATION", 3600))
RETRY_COUNT = int(os.getenv("RETRY_COUNT", 3))
BACKOFF_FACTOR = float(os.getenv("BACKOFF_FACTOR", 0.3))

# ----------------------------------------
# Aspetto della finestra

DEFAULT_THEME = os.getenv("DEFAULT_THEME", "chiaro")
WINDOW_WIDTH = int(os.getenv("WINDOW_WIDTH", 1100))
WINDOW_HEIGHT = int(os.getenv("WINDOW_HEIGHT", 750))

# ----------------------------------------
# Dati meteo

FORECAST_DAYS = int(os.getenv("FORECAST_DAYS", 6))
HOURLY_HOURS_SHOWN = int(os.getenv("HOURLY_HOURS_SHOWN", 8))
GEOCODING_RESULTS_LIMIT = int(os.getenv("GEOCODING_RESULTS_LIMIT", 8))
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
